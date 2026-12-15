import os
import shutil
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


class SetupScriptTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name).resolve()
        self.skill = self.base / "skill"
        shutil.copytree(ROOT, self.skill, ignore=shutil.ignore_patterns(".env", "__pycache__", "*.pyc", "tests"))
        tests = self.skill / "assets" / "repair-runtime" / "tests"
        tests.mkdir(parents=True)
        shutil.copy2(ROOT / "assets" / "repair-runtime" / "tests" / "test_repair.py", tests / "test_repair.py")
        self.repo = self.base / "repo"
        (self.repo / "scripts").mkdir(parents=True)
        (self.repo / "scripts" / "verify.sh").write_text("#!/usr/bin/env bash\nexit 0\n")
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)
        self.bin = self.base / "bin"
        self.bin.mkdir()
        self.docker_log = self.base / "docker.log"
        fake = self.bin / "docker"
        fake.write_text("#!/usr/bin/env bash\nprintf '%s\\n' \"$*\" >> \"$DOCKER_LOG\"\nif [[ \"$1\" == info ]]; then echo test; fi\nexit 0\n")
        fake.chmod(fake.stat().st_mode | stat.S_IXUSR)
        uname = self.bin / "uname"
        uname.write_text("#!/usr/bin/env bash\nif [[ \"$1\" == -s ]]; then echo \"${FAKE_UNAME_S:-$(/usr/bin/uname -s)}\"; else echo \"${FAKE_UNAME_M:-$(/usr/bin/uname -m)}\"; fi\n")
        uname.chmod(uname.stat().st_mode | stat.S_IXUSR)
        self.env = os.environ.copy()
        self.env.update(PATH=str(self.bin) + os.pathsep + self.env["PATH"], DOCKER_LOG=str(self.docker_log))

    def tearDown(self):
        self.temp.cleanup()

    def setup(self, *args, ok=True):
        result = subprocess.run(
            ["bash", str(self.skill / "setup.sh"), "--repo", str(self.repo), *args],
            cwd=self.skill, env=self.env, text=True, capture_output=True, timeout=120,
        )
        if ok and result.returncode:
            self.fail(result.stdout + result.stderr)
        return result

    def test_skip_build_preserves_secrets_and_is_idempotent_with_ci(self):
        env_file = self.skill / "assets" / "repair-runtime" / ".env"
        self.setup("--skip-build", "--install-ci")
        first = env_file.read_text()
        self.assertEqual(stat.S_IMODE(env_file.stat().st_mode), 0o600)
        configured = dict(
            line.split("=", 1) for line in first.splitlines()
            if line and not line.startswith("#") and "=" in line
        )
        self.assertEqual(configured["REPO_HOST_PATH"], str(self.repo))
        self.assertNotIn("replace_with_long_random_value", first)
        self.assertNotIn("docker build", self.docker_log.read_text())
        self.setup("--skip-build", "--install-ci")
        self.assertTrue(env_file.read_text() == first, "idempotent setup changed the protected .env")
        workflow = self.repo / ".github" / "workflows" / "orunassa-repair.yml"
        self.assertTrue(workflow.is_file())
        self.assertTrue((self.repo / ".orunassa" / "ci_trigger.py").is_file())

    def test_build_uses_selected_target_and_version(self):
        self.setup("--target", "runtime")
        log = self.docker_log.read_text()
        version = (self.skill / "VERSION").read_text().strip()
        self.assertIn(f"build -f {self.skill}/assets/repair-runtime/Dockerfile --target runtime -t orunassa-repair:{version} {self.skill}", log)

    def test_apple_silicon_automatically_selects_portable_runtime(self):
        self.env.update(FAKE_UNAME_S="Darwin", FAKE_UNAME_M="arm64")
        result = self.setup()
        self.assertIn("selected the portable runtime image automatically for Darwin:arm64", result.stdout)
        self.assertIn("--target runtime", self.docker_log.read_text())

    def test_explicit_full_image_on_apple_silicon_fails_with_guidance(self):
        self.env.update(FAKE_UNAME_S="Darwin", FAKE_UNAME_M="arm64")
        result = self.setup("--target", "full", ok=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("full Flutter/Android image requires Linux x86-64", result.stderr)

    def test_start_fails_closed_with_placeholder_credentials(self):
        result = self.setup("--skip-build", "--start", ok=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("configure these .env values before --start", result.stderr)
        self.assertNotIn("up -d", self.docker_log.read_text())

    def test_missing_canonical_verification_uses_fallback_and_completes_setup(self):
        (self.repo / "scripts" / "verify.sh").unlink()
        (self.repo / "pyproject.toml").write_text("[project]\nname='demo'\nversion='0.1.0'\n")
        result = self.setup("--skip-build")
        self.assertIn("repair will use a detected Python, Go, Flutter, or React Native fallback profile", result.stdout)
        self.assertIn("Setup complete.", result.stdout)

    def test_write_verify_creates_reviewable_fallback_and_enables_ci(self):
        canonical = self.repo / "scripts" / "verify.sh"
        canonical.unlink()
        (self.repo / "pyproject.toml").write_text("[project]\nname='demo'\nversion='0.1.0'\n")
        result = self.setup("--skip-build", "--write-verify", "--install-ci")
        self.assertIn("Created", result.stdout)
        self.assertIn("python3 -m compileall -q .", canonical.read_text())
        self.assertTrue((self.repo / ".github" / "workflows" / "orunassa-repair.yml").is_file())
        before = canonical.read_text()
        self.setup("--skip-build", "--write-verify")
        self.assertEqual(canonical.read_text(), before)

    def test_ci_install_still_requires_canonical_verification(self):
        (self.repo / "scripts" / "verify.sh").unlink()
        result = self.setup("--skip-build", "--install-ci", ok=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--install-ci requires scripts/verify.sh", result.stderr)

    def test_repository_path_with_spaces_is_preserved(self):
        self.repo = self.repo.rename(self.base / "repo with spaces")
        self.setup("--skip-build")
        env_file = self.skill / "assets" / "repair-runtime" / ".env"
        configured = dict(
            line.split("=", 1) for line in env_file.read_text().splitlines()
            if line and not line.startswith("#") and "=" in line
        )
        self.assertEqual(configured["REPO_HOST_PATH"], str(self.repo))

    def test_compose_never_provisions_agent_server(self):
        compose = (self.skill / "assets" / "repair-runtime" / "docker-compose.yml").read_text()
        self.assertNotIn("  agent-server:", compose)
        self.assertNotIn("depends_on:", compose)
        self.assertIn("EXTERNAL Docker container", compose)
        self.assertEqual(compose.count("host.docker.internal:host-gateway"), 2)

    def test_makefile_auto_selects_runtime_on_apple_silicon(self):
        self.env.update(FAKE_UNAME_S="Darwin", FAKE_UNAME_M="arm64")
        result = subprocess.run(
            ["make", "-n", "build"], cwd=self.skill / "assets" / "repair-runtime",
            env=self.env, text=True, capture_output=True, timeout=20,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--target runtime", result.stdout)

    def test_different_existing_ci_workflow_is_never_overwritten(self):
        workflow = self.repo / ".github" / "workflows" / "orunassa-repair.yml"
        workflow.parent.mkdir(parents=True)
        workflow.write_text("custom: true\n")
        result = self.setup("--skip-build", "--install-ci", ok=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(workflow.read_text(), "custom: true\n")
        self.assertIn("Refusing to overwrite", result.stderr)


if __name__ == "__main__":
    unittest.main()
