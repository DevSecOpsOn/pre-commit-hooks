#!/usr/bin/env python3
"""Offline regressions for MiroFish deployment; no Docker or cluster required."""
import contextlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import mirofish_setup as setup


CREDS = {
    "LLM_API_KEY": "test-llm-secret",
    "LLM_BASE_URL": "https://llm.example.invalid/v1",
    "LLM_MODEL_NAME": "test-model",
    "ZEP_API_KEY": "test-zep-secret",
}


class CredentialTests(unittest.TestCase):
    def test_required_credentials_and_optional_values(self):
        values = dict(CREDS, LLM_BOOST_MODEL_NAME="boost-model")
        loaded = setup.load_credentials(environ=values)
        self.assertEqual(loaded["LLM_MODEL_NAME"], "test-model")
        self.assertEqual(loaded["LLM_BOOST_MODEL_NAME"], "boost-model")

    def test_missing_credentials_names_only(self):
        with self.assertRaises(setup.SetupError) as raised:
            setup.load_credentials(environ={})
        self.assertIn("LLM_API_KEY", str(raised.exception))
        self.assertNotIn("secret", str(raised.exception))

    def test_protected_env_file_and_process_precedence(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "mirofish.env"
            path.write_text("\n".join(f"{key}={value}" for key, value in CREDS.items()), encoding="utf-8")
            path.chmod(0o600)
            loaded = setup.load_credentials(str(path), environ={"LLM_MODEL_NAME": "override"})
            self.assertEqual(loaded["LLM_MODEL_NAME"], "override")
            self.assertEqual(loaded["ZEP_API_KEY"], CREDS["ZEP_API_KEY"])

    @unittest.skipIf(os.name == "nt", "POSIX permission check")
    def test_insecure_env_file_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "mirofish.env"
            path.write_text("LLM_API_KEY=do-not-read\n", encoding="utf-8")
            path.chmod(0o644)
            with self.assertRaisesRegex(setup.SetupError, "chmod 600"):
                setup.load_credentials(str(path), environ={})


class TargetTests(unittest.TestCase):
    def test_auto_prefers_external(self):
        self.assertEqual(setup.choose_target("auto", "http://localhost:5001", which=lambda _: "docker"), "external")

    def test_explicit_context_selects_kubernetes(self):
        self.assertEqual(setup.choose_target("auto", context="selected", which=lambda _: "docker"), "k8s")

    def test_auto_uses_docker(self):
        self.assertEqual(setup.choose_target("auto", which=lambda name: "/usr/bin/docker" if name == "docker" else None), "docker")

    def test_kubernetes_never_uses_implicit_context(self):
        with self.assertRaisesRegex(setup.SetupError, "explicit --context"):
            setup.choose_target("k8s")

    def test_no_target_fails_actionably(self):
        with self.assertRaisesRegex(setup.SetupError, "No deployment target"):
            setup.choose_target("auto", which=lambda _: None)


class CommandTests(unittest.TestCase):
    def test_docker_command_has_no_secret_values(self):
        command = setup.docker_run_command("managed", "uploads", CREDS)
        rendered = " ".join(command)
        self.assertIn("--env LLM_API_KEY", rendered)
        self.assertIn("127.0.0.1:3000:3000", rendered)
        self.assertIn("orunassa.managed=true", rendered)
        self.assertTrue(command[-1].startswith("ghcr.io/666ghj/mirofish@sha256:"))
        self.assertNotIn(CREDS["LLM_API_KEY"], rendered)
        self.assertNotIn(CREDS["ZEP_API_KEY"], rendered)

    def test_existing_unmanaged_container_is_never_replaced(self):
        args = setup.parser().parse_args(["setup", "--target", "docker"])
        existing = {"Config": {"Labels": {}}, "State": {"Running": True}}
        with mock.patch.dict(os.environ, CREDS, clear=True), \
             mock.patch.object(setup.shutil, "which", return_value="/usr/bin/docker"), \
             mock.patch.object(setup, "docker_inspect", return_value=existing), \
             mock.patch.object(setup, "run") as run:
            with self.assertRaisesRegex(setup.SetupError, "refusing to replace"):
                setup.setup_docker(args)
            run.assert_not_called()

    def test_stopped_managed_container_is_started_not_recreated(self):
        args = setup.parser().parse_args(["setup", "--target", "docker"])
        existing = {"Config": {"Labels": {"orunassa.managed": "true"}}, "State": {"Running": False}}
        with mock.patch.dict(os.environ, CREDS, clear=True), \
             mock.patch.object(setup.shutil, "which", return_value="/usr/bin/docker"), \
             mock.patch.object(setup, "docker_inspect", return_value=existing), \
             mock.patch.object(setup, "health_check"), \
             mock.patch.object(setup, "run") as run:
            setup.setup_docker(args)
            run.assert_called_once_with(["docker", "start", args.name])

    def test_secret_is_stdin_payload_not_command(self):
        manifest = setup.secret_manifest("mirofish", "validation", CREDS)
        self.assertEqual(manifest["metadata"]["name"], "mirofish-mirofish")
        self.assertEqual(manifest["stringData"], CREDS)
        self.assertNotIn("stringData", " ".join(setup.helm_command(Path("chart"), "mirofish", "validation", "selected")))

    def test_helm_uses_explicit_context_and_no_credentials(self):
        command = setup.helm_command(Path("/chart"), "mirofish", "validation", "selected")
        self.assertIn("--kube-context", command)
        self.assertIn("selected", command)
        self.assertNotIn(CREDS["LLM_API_KEY"], command)

    def test_external_url_rejects_embedded_credentials(self):
        with self.assertRaises(setup.SetupError):
            setup.external_url("https://user:password@example.invalid")
        self.assertEqual(setup.external_url("http://localhost:5001/"), "http://localhost:5001")

    def test_dry_run_never_prints_credentials(self):
        for target, extra in (("docker", []), ("k8s", ["--context", "selected"])):
            with self.subTest(target=target), mock.patch.dict(os.environ, CREDS, clear=True):
                output = io.StringIO()
                with contextlib.redirect_stdout(output):
                    result = setup.main(["setup", "--target", target, "--dry-run"] + extra)
                self.assertEqual(result, 0)
                self.assertNotIn(CREDS["LLM_API_KEY"], output.getvalue())
                self.assertNotIn(CREDS["ZEP_API_KEY"], output.getvalue())
                self.assertNotIn(json.dumps(CREDS), output.getvalue())


class ChartTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.chart = Path(__file__).resolve().parent.parent / "assets" / "mirofish-helm"

    def test_chart_has_private_service_persistent_storage_and_health(self):
        service = (self.chart / "templates" / "service.yaml").read_text(encoding="utf-8")
        deployment = (self.chart / "templates" / "deployment.yaml").read_text(encoding="utf-8")
        pvc = (self.chart / "templates" / "pvc.yaml").read_text(encoding="utf-8")
        self.assertIn("type: {{ .Values.service.type }}", service)
        self.assertNotIn("LoadBalancer", service)
        self.assertIn("path: /health", deployment)
        self.assertIn("secretRef:", deployment)
        self.assertIn("mountPath: /app/backend/uploads", deployment)
        self.assertIn("ReadWriteOnce", pvc)

    def test_image_is_digest_pinned(self):
        values = (self.chart / "values.yaml").read_text(encoding="utf-8")
        deployment = (self.chart / "templates" / "deployment.yaml").read_text(encoding="utf-8")
        self.assertIn("digest: sha256:", values)
        self.assertIn("@{{ .Values.image.digest }}", deployment)

    def test_chart_contains_no_secret_template_or_real_credentials(self):
        files = list(self.chart.rglob("*"))
        for key in CREDS:
            self.assertFalse((self.chart / "templates" / f"{key.lower()}.yaml").exists())
        combined = "\n".join(path.read_text(encoding="utf-8") for path in files if path.is_file())
        self.assertNotIn(CREDS["LLM_API_KEY"], combined)
        self.assertNotIn(CREDS["ZEP_API_KEY"], combined)


if __name__ == "__main__":
    unittest.main(verbosity=2)
