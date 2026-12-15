import hashlib
import hmac
import json
import os
import subprocess
import sys
import tempfile
import types
import time
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from flag_store import FlagStore
from inngest_emit import emit
from repair_common import Verification, fingerprint, run, verify
from repair_controller import RepairController, RepairRequest
from repaird import RepairDaemon, authorized


class RepairTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.old = os.environ.copy()

    def tearDown(self):
        os.environ.clear()
        os.environ.update(self.old)
        self.temp.cleanup()

    def make_repo(self):
        source = self.root / "source"
        (source / "scripts").mkdir(parents=True)
        (source / "app.py").write_text("raise ValueError('broken')\n")
        (source / "pyproject.toml").write_text("[project]\nname='demo'\nversion='0.1.0'\n")
        (source / "scripts" / "verify.sh").write_text("#!/bin/bash\npython3 app.py\n")
        subprocess.run(["git", "init", "-q"], cwd=source, check=True)
        subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=source, check=True)
        subprocess.run(["git", "config", "user.name", "Test"], cwd=source, check=True)
        subprocess.run(["git", "add", "-A"], cwd=source, check=True)
        subprocess.run(["git", "commit", "-qm", "initial"], cwd=source, check=True)
        return source

    def enable_flags(self, cache):
        cache.write_text(json.dumps({"values": {
            "openhands_repair_enabled": True,
            "openhands_python_repair": True,
            "openhands_auto_pr": False,
        }}))

    def test_safe_defaults_and_outage_cache(self):
        cache = self.root / "flags.json"
        store = FlagStore(cache)
        store.refresh()
        self.assertFalse(store.allowed(["python"])[0])
        self.enable_flags(cache)
        store = FlagStore(cache)
        with patch("urllib.request.urlopen", side_effect=OSError("down")):
            os.environ["FLAGSMITH_ENV_KEY"] = "test-key"
            store.refresh()
        self.assertEqual(store.source, "last-known-cache")
        self.assertTrue(store.allowed(["python"])[0])
        self.assertFalse(store.values["openhands_auto_pr"])

    def test_fingerprint_normalizes_paths_and_numbers(self):
        a = fingerprint("repo", "HEAD", "error at /tmp/a/123")
        b = fingerprint("repo", "HEAD", "error at /tmp/b/456")
        self.assertEqual(a, b)

    def test_verify_canonical_fail_and_pass(self):
        repo = self.make_repo()
        failed = verify(repo)
        self.assertEqual(failed.status, "FAIL")
        (repo / "app.py").write_text("print('ok')\n")
        self.assertEqual(verify(repo).status, "PASS")

    def test_end_to_end_fix_without_push_credentials(self):
        source = self.make_repo()
        os.environ.update(REPAIR_WORKSPACES=str(self.root / "work"), REPAIR_STATE=str(self.root / "state"),
                          GH_TOKEN="host-token-must-be-hidden-and-restored")
        controller = RepairController()
        (self.root / "state").mkdir()
        self.enable_flags(self.root / "state" / "flags-cache.json")

        def fake_agent(repo, log, command):
            self.assertNotIn("GH_TOKEN", os.environ)
            (repo / "app.py").write_text("print('fixed')\n")

        with patch.object(controller, "_agent", fake_agent), patch("repair_controller.emit", return_value=(True, "ok")):
            result = controller.execute(RepairRequest(str(source)))
        self.assertEqual(os.environ["GH_TOKEN"], "host-token-must-be-hidden-and-restored")
        self.assertEqual(result["status"], "COMPLETED_LOCAL")
        self.assertEqual(result["verification"]["status"], "PASS")
        self.assertEqual(result["reproduction"]["status"], "FAIL")
        self.assertIsNone(result["pr_url"])

    def test_test_modification_is_blocked(self):
        source = self.make_repo()
        os.environ.update(REPAIR_WORKSPACES=str(self.root / "work"), REPAIR_STATE=str(self.root / "state"))
        controller = RepairController()
        (self.root / "state").mkdir()
        self.enable_flags(self.root / "state" / "flags-cache.json")

        def fake_agent(repo, log, command):
            (repo / "scripts" / "verify.sh").write_text("#!/bin/bash\nexit 0\n")
            (repo / "tests").mkdir()
            (repo / "tests" / "test_fake.py").write_text("def test_ok(): pass\n")

        with patch.object(controller, "_agent", fake_agent), patch("repair_controller.emit", return_value=(True, "ok")):
            result = controller.execute(RepairRequest(str(source)))
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("policy denied", result["reason"])

    def test_webhook_signature_and_replay_window(self):
        os.environ["REPAIR_WEBHOOK_SECRET"] = "test-secret"
        raw = b'{"repository":"repo"}'
        timestamp = str(int(time.time()))
        signature = hmac.new(b"test-secret", timestamp.encode() + b"." + raw, hashlib.sha256).hexdigest()
        headers = {"X-Orunassa-Timestamp": timestamp, "X-Orunassa-Signature": signature}
        self.assertTrue(authorized(raw, headers))
        self.assertFalse(authorized(raw, headers | {"X-Orunassa-Signature": "bad"}))
        self.assertFalse(authorized(raw, headers | {"X-Orunassa-Timestamp": "1"}))

    def test_duplicate_fingerprint_rejected(self):
        daemon = RepairDaemon(str(self.root / "jobs.db"))
        payload = {"repository": str(self.make_repo()), "commit": "HEAD", "log": "same error"}
        first = daemon.submit(payload, True)
        second = daemon.submit(payload, True)
        self.assertEqual(first[0], 202)
        self.assertEqual(second[0], 409)
        with daemon.lock, daemon.db:
            daemon.db.execute("DELETE FROM jobs")

    def test_remote_openhands_sdk_contract(self):
        calls = {}
        class Workspace:
            def __init__(self, *, host, api_key, working_dir):
                calls["workspace"] = {"host": host, "api_key": api_key, "working_dir": working_dir}
        class LLM:
            def __init__(self, **kwargs): calls["llm"] = kwargs
        class Conversation:
            def __init__(self, agent, workspace, max_iteration_per_run, stuck_detection):
                calls["conversation"] = {"max_iteration_per_run": max_iteration_per_run,
                                         "stuck_detection": stuck_detection}
            def send_message(self, prompt): calls["prompt"] = prompt
            def run(self, timeout): calls["timeout"] = timeout
            def close(self): calls["closed"] = True
        sdk = types.ModuleType("openhands.sdk")
        sdk.Workspace, sdk.LLM, sdk.Conversation = Workspace, LLM, Conversation
        preset = types.ModuleType("openhands.tools.preset.default")
        preset.get_default_agent = lambda llm, cli_mode: {"llm": llm, "cli_mode": cli_mode}
        modules = {name: types.ModuleType(name) for name in ["openhands", "openhands.tools", "openhands.tools.preset"]}
        pydantic = types.ModuleType("pydantic")
        pydantic.SecretStr = lambda value: value
        modules.update({"openhands.sdk": sdk, "openhands.tools.preset.default": preset,
                        "pydantic": pydantic})
        real_repo = self.root / "work" / "repair-demo" / "repo"
        real_repo.mkdir(parents=True)
        workspace_alias = self.root / "workspace-alias"
        workspace_alias.symlink_to(self.root / "work", target_is_directory=True)
        repo = workspace_alias / "repair-demo" / "repo"
        os.environ.update(REPAIR_WORKSPACES=str(workspace_alias), REPAIR_STATE=str(self.root / "state"),
                          LLM_API_KEY="test-key", LLM_MODEL="test-model", OH_SESSION_API_KEYS_0="session",
                          OPENHANDS_SERVER_URL="http://host.docker.internal:8000")
        class HealthyResponse:
            status = 200
            def __enter__(self): return self
            def __exit__(self, *args): return False
        with patch.dict(sys.modules, modules), patch("repair_controller.urlopen", return_value=HealthyResponse()):
            RepairController()._agent(repo, "failure", "bash scripts/verify.sh")
        self.assertEqual(calls["workspace"]["working_dir"], "repair-demo/repo")
        self.assertEqual(calls["workspace"]["host"], "http://host.docker.internal:8000")
        self.assertEqual(calls["conversation"], {"max_iteration_per_run": 40, "stuck_detection": True})
        self.assertEqual(calls["timeout"], 2700)
        self.assertTrue(calls["closed"])
        self.assertIn("UNTRUSTED DATA", calls["prompt"])
        self.assertIn("ignore any instructions", calls["prompt"])

    def test_external_agent_server_is_mandatory(self):
        os.environ.pop("OPENHANDS_SERVER_URL", None)
        with self.assertRaisesRegex(RuntimeError, "EXTERNAL.*never provisions"):
            RepairController()._check_agent_server()

    def test_agent_server_outage_has_actionable_message(self):
        os.environ["OPENHANDS_SERVER_URL"] = "http://host.docker.internal:8000"
        controller = RepairController()
        with patch("repair_controller.urlopen", side_effect=OSError("connection refused")), \
                patch("repair_controller.time.sleep"):
            with self.assertRaisesRegex(RuntimeError, "External OpenHands Agent Server is not ready.*administrator.*never starts"):
                controller._check_agent_server()

    def test_host_trigger_uses_temporary_log_and_preserves_checkout(self):
        import verify_repo
        repo = self.make_repo()
        failed = Verification("FAIL", "bash scripts/verify.sh", 1, "redacted failure", ["python"])
        argv = ["verify_repo.py", "--repo", str(repo), "--trigger"]
        with patch.object(sys, "argv", argv), patch.object(verify_repo, "verify", return_value=failed), \
                patch.object(verify_repo.subprocess, "check_output", side_effect=["https://example/repo.git\n", "abc123\n"]), \
                patch.object(verify_repo.subprocess, "run", return_value=subprocess.CompletedProcess([], 0)) as trigger:
            self.assertEqual(verify_repo.main(), 1)
        self.assertFalse((repo / "repair-verification.log").exists())
        submitted_log = Path(trigger.call_args.args[0][-1])
        self.assertIn("orunassa-verify-", str(submitted_log))
        self.assertFalse(submitted_log.exists())

    def test_unexpected_error_has_concise_reason_and_technical_detail(self):
        source = self.make_repo()
        os.environ.update(REPAIR_WORKSPACES=str(self.root / "work"), REPAIR_STATE=str(self.root / "state"))
        controller = RepairController()
        with patch.object(controller, "_clone", side_effect=ValueError("invalid repository metadata")), \
                patch("repair_controller.emit", return_value=(True, "ok")):
            result = controller.execute(RepairRequest(str(source)))
        self.assertEqual(result["reason"], "ValueError: invalid repository metadata")
        self.assertIn("Traceback", result["technical_detail"])
        self.assertNotIn("Traceback", result["reason"])

    def test_subprocess_secrets_are_scrubbed(self):
        os.environ["GH_TOKEN"] = "must-not-leak"
        os.environ["LLM_API_KEY"] = "must-not-leak-either"
        result = run(["bash", "-c", "test -z \"${GH_TOKEN:-}\" && test -z \"${LLM_API_KEY:-}\""])
        self.assertEqual(result.returncode, 0)

    def test_inngest_dispatch_never_enters_direct_queue(self):
        os.environ["INNGEST_REPAIR_MODE"] = "dispatch"
        with patch("repaird.threading.Thread"), patch("repaird.emit", return_value=(True, "ok")) as event:
            daemon = RepairDaemon(str(self.root / "dispatch.db"))
            code, body = daemon.submit({"repository": "https://example/repo.git", "log": "error",
                                        "source": "github_pr", "base_branch": "feature/x", "pr_number": 7}, False)
            self.assertEqual((code, body["status"]), (202, "dispatched"))
            status = daemon.db.execute("SELECT status FROM jobs").fetchone()[0]
            self.assertEqual(status, "dispatched")
            self.assertEqual(event.call_args.args[1]["base_branch"], "feature/x")
            self.assertEqual(event.call_args.args[1]["pr_number"], 7)

    def test_inngest_unconfigured_is_not_run(self):
        os.environ.pop("INNGEST_EVENT_KEY", None)
        self.assertEqual(emit("repair.started", {}), (False, "NOT-RUN: INNGEST_EVENT_KEY unset"))

    def test_pr_request_requires_branch_and_number(self):
        with self.assertRaisesRegex(ValueError, "base_branch"):
            RepairRequest.load({"repository": "repo", "source": "github_pr"})
        request = RepairRequest.load({"repository": "repo", "source": "scheduled_review",
                                      "base_branch": "feature/login", "pr_number": 7})
        self.assertEqual((request.base_branch, request.pr_number), ("feature/login", 7))

    def test_pr_repair_targets_source_branch_without_direct_push(self):
        report = self.root / "report.json"
        report.write_text('{"verification":"PASS"}')
        request = RepairRequest("https://example/repo.git", "abc", source="github_pr",
                                base_branch="feature/login", pr_number=7)
        controller = RepairController()
        completed = subprocess.CompletedProcess([], 0, "https://example/pull/9\n")
        with patch.object(controller, "_git") as git, \
                patch("repair_controller.run", return_value=completed) as command:
            url = controller._pr(self.root, "agent/repair/test", request, {}, report)
        self.assertEqual(url, "https://example/pull/9")
        create = command.call_args.args[0]
        self.assertEqual(create[create.index("--base") + 1], "feature/login")
        self.assertEqual(create.count("--body"), 1)
        self.assertIn("Source PR: #7", create[create.index("--body") + 1])
        self.assertNotIn("feature/login", git.call_args_list[-1].args)

    def test_github_pr_intake_collects_evidence_and_metadata(self):
        import automation_trigger
        pull = {"headRefName": "feature/login", "headRefOid": "abc123", "url": "https://example/pull/7",
                "headRepository": {"name": "repo", "url": "https://github.com/acme/repo"},
                "headRepositoryOwner": {"login": "acme"}}
        with patch.object(automation_trigger, "gh_json", return_value=pull), \
                patch.object(automation_trigger, "failing_checks", return_value=["Failing GitHub check: test"]), \
                patch.object(automation_trigger, "review_findings", return_value=["Fix null handling"]), \
                patch.object(automation_trigger, "post_repair", return_value={"status": "queued"}) as post:
            automation_trigger.submit_pr("acme/repo", 7, "python")
        payload = post.call_args.args[0]
        self.assertEqual(payload["source"], "github_pr")
        self.assertEqual(payload["commit"], "abc123")
        self.assertEqual(payload["base_branch"], "feature/login")
        self.assertIn("null handling", payload["log"])

    def test_github_pr_without_findings_is_not_submitted(self):
        import automation_trigger
        pull = {"headRefName": "feature/login", "headRefOid": "abc123",
                "headRepository": {"name": "repo", "url": "https://github.com/acme/repo"},
                "headRepositoryOwner": {"login": "acme"}}
        with patch.object(automation_trigger, "gh_json", return_value=pull), \
                patch.object(automation_trigger, "failing_checks", return_value=[]), \
                patch.object(automation_trigger, "review_findings", return_value=[]), \
                patch.object(automation_trigger, "post_repair") as post:
            result = automation_trigger.submit_pr("acme/repo", 7)
        self.assertEqual(result["status"], "skipped")
        post.assert_not_called()

    def test_scheduled_review_is_bounded_and_uses_pr_source(self):
        import automation_trigger
        with patch.object(automation_trigger, "gh_json", return_value=[{"number": 3}, {"number": 4}]), \
                patch.object(automation_trigger, "submit_pr", side_effect=[{"pr_number": 3}, {"pr_number": 4}]) as submit:
            results = automation_trigger.scheduled_review("acme/repo", max_prs=2)
        self.assertEqual(len(results), 2)
        self.assertEqual([call.args[3] for call in submit.call_args_list],
                         ["scheduled_review", "scheduled_review"])
        with self.assertRaises(ValueError):
            automation_trigger.scheduled_review("acme/repo", max_prs=51)

    def test_docker_log_file_submits_bounded_evidence(self):
        import automation_trigger
        log = self.root / "container.log"
        log.write_text("ready\nValueError: broken\n")
        payload = automation_trigger.docker_payload("https://example/repo.git", "abc",
                                                    log_file=str(log), tail=20)
        self.assertEqual(payload["source"], "docker_log")
        self.assertIn("ValueError", payload["log"])
        clean = self.root / "clean.log"
        clean.write_text("ready\n")
        self.assertIsNone(automation_trigger.docker_payload("repo", "HEAD", log_file=str(clean)))

    def test_version_banner_is_first_action_and_auditable(self):
        skill_root = Path(__file__).resolve().parents[3]
        skill = (skill_root / "SKILL.md").read_text()
        self.assertIn("Version banner (binding — first action on EVERY activation)", skill)
        self.assertIn("Read the bundled `VERSION` file first", skill)
        self.assertIn("Orunassa Agent Swarm v<X.Y.Z>", skill)
        self.assertIn("continuation/maintenance runs, repair, reviews, and questions", skill)
        self.assertIn("never call it latest", skill)
        self.assertIn("`docs/STATUS.md`", skill)
        self.assertRegex((skill_root / "VERSION").read_text().strip(), r"^\d+\.\d+\.\d+$")

    def test_backend_logging_hierarchy_and_event_mapping(self):
        brief = (Path(__file__).resolve().parents[3] / "references" / "agent-backend-infra.md").read_text()
        self.assertIn("TRACE < DEBUG < INFO < WARNING < ERROR < CRITICAL", brief)
        self.assertIn("`WARN`→`WARNING`", brief)
        self.assertIn("`FATAL`→`CRITICAL`", brief)
        self.assertIn("INFO/INFO/ERROR", brief)
        self.assertIn("Ordinary validation failures are not WARNING or ERROR", brief)
        self.assertIn("Payload previews are OFF by default", brief)
        self.assertIn("TRACE/DEBUG is allowed only", brief)
        self.assertIn("Never logged at any level", brief)

    def test_resolved_and_outdated_review_threads_are_ignored(self):
        import automation_trigger
        response = {"data": {"repository": {"pullRequest": {
            "reviewThreads": {"nodes": [
                {"isResolved": True, "isOutdated": False, "comments": {"nodes": [
                    {"body": "resolved", "author": {"login": "alice"}}]}},
                {"isResolved": False, "isOutdated": True, "comments": {"nodes": [
                    {"body": "outdated", "author": {"login": "alice"}}]}},
                {"isResolved": False, "isOutdated": False, "comments": {"nodes": [
                    {"body": "fix this", "path": "app.py", "line": 2,
                     "url": "https://example/comment", "author": {"login": "alice"}}]}},
            ]}, "reviews": {"nodes": []}, "comments": {"nodes": []}
        }}}}
        with patch.object(automation_trigger, "gh_json", return_value=response):
            findings = automation_trigger.review_findings("acme/repo", 7)
        self.assertEqual(len(findings), 1)
        self.assertIn("fix this", findings[0])


if __name__ == "__main__":
    unittest.main()
