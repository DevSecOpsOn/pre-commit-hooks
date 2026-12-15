#!/usr/bin/env python3
"""Set up MiroFish on an existing Docker host or Kubernetes cluster.

Credentials are read from the process environment or a protected env file. They
are passed through Docker's environment or kubectl stdin, never command values.
"""
import argparse
import json
import os
from pathlib import Path
import shlex
import shutil
import stat
import subprocess
import sys
import time
from urllib import error, request
from urllib.parse import urlsplit

IMAGE = "ghcr.io/666ghj/mirofish@sha256:d236402eb35c5abfd68da63be9d19202d619da8803e173e8e34b97731180944a"
REQUIRED_KEYS = ("LLM_API_KEY", "LLM_BASE_URL", "LLM_MODEL_NAME", "ZEP_API_KEY")
OPTIONAL_KEYS = ("LLM_BOOST_API_KEY", "LLM_BOOST_BASE_URL", "LLM_BOOST_MODEL_NAME")
MANAGED_LABEL = "orunassa.managed=true"


class SetupError(RuntimeError):
    pass


def load_credentials(env_file=None, environ=None):
    source = dict(os.environ if environ is None else environ)
    if env_file:
        path = Path(env_file).expanduser().resolve()
        if not path.is_file():
            raise SetupError(f"Environment file not found: {path}")
        if os.name != "nt" and stat.S_IMODE(path.stat().st_mode) & 0o077:
            raise SetupError(f"Environment file must not be accessible by group/others; chmod 600 {path}")
        values = {}
        for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("export "):
                line = line[7:].lstrip()
            if "=" not in line:
                raise SetupError(f"Invalid environment file line {number}; expected KEY=VALUE")
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if not key.isidentifier():
                raise SetupError(f"Invalid environment variable on line {number}")
            values[key] = value
        values.update(source)  # Explicit process environment wins.
        source = values
    missing = [key for key in REQUIRED_KEYS if not source.get(key)]
    if missing:
        raise SetupError("Missing required MiroFish environment variables: " + ", ".join(missing))
    return {key: source[key] for key in REQUIRED_KEYS + OPTIONAL_KEYS if source.get(key)}


def external_url(value):
    if not value:
        raise SetupError("An external MiroFish URL is required for this target")
    parsed = urlsplit(value.rstrip("/"))
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise SetupError("MiroFish URL must be an absolute http(s) URL")
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise SetupError("MiroFish URL must not contain credentials, query parameters, or fragments")
    return value.rstrip("/")


def choose_target(requested, external=None, context=None, which=shutil.which):
    if requested != "auto":
        if requested == "k8s" and not context:
            raise SetupError("Kubernetes requires an explicit --context; never use an implicit current context")
        return requested
    if external:
        return "external"
    if context:
        return "k8s"
    if which("docker"):
        return "docker"
    raise SetupError("No deployment target found. Configure --external-url, install Docker, or supply --context with Helm and kubectl")


def docker_run_command(name, volume, credentials):
    command = [
        "docker", "run", "-d", "--name", name, "--restart", "unless-stopped",
        "--label", MANAGED_LABEL,
        "-p", "127.0.0.1:3000:3000", "-p", "127.0.0.1:5001:5001",
        "-v", f"{volume}:/app/backend/uploads",
    ]
    for key in credentials:
        command.extend(["--env", key])
    command.append(IMAGE)
    return command


def secret_manifest(name, namespace, credentials):
    return {
        "apiVersion": "v1",
        "kind": "Secret",
        "metadata": {"name": f"{name}-mirofish", "namespace": namespace},
        "type": "Opaque",
        "stringData": credentials,
    }


def helm_command(chart, release, namespace, context):
    return [
        "helm", "upgrade", "--install", release, str(chart),
        "--namespace", namespace, "--create-namespace", "--kube-context", context,
        "--wait", "--timeout", "5m",
    ]


def run(command, *, input_text=None, capture=False, dry_run=False, env=None):
    print("+ " + shlex.join(str(part) for part in command))
    if dry_run:
        return subprocess.CompletedProcess(command, 0, stdout="", stderr="")
    return subprocess.run(
        command, input=input_text, text=True, capture_output=capture,
        check=True, env=env,
    )


def health_check(base_url, timeout=30, dry_run=False):
    if dry_run:
        print(f"Health check (dry-run): {base_url}/health")
        return
    deadline = time.monotonic() + timeout
    last_error = None
    while time.monotonic() < deadline:
        try:
            with request.urlopen(f"{base_url}/health", timeout=5) as response:
                if 200 <= response.status < 300:
                    print(f"MiroFish is healthy at {base_url}")
                    return
                last_error = f"HTTP {response.status}"
        except (error.URLError, TimeoutError, OSError) as exc:
            last_error = str(exc)
        time.sleep(2)
    raise SetupError(f"MiroFish health check failed at {base_url}/health: {last_error}")


def docker_inspect(name):
    result = subprocess.run(["docker", "inspect", name], text=True, capture_output=True)
    if result.returncode:
        return None
    return json.loads(result.stdout)[0]


def setup_docker(args):
    for binary in ("docker",):
        if not shutil.which(binary) and not args.dry_run:
            raise SetupError("Docker is not installed or not on PATH")
    credentials = load_credentials(args.env_file)
    if not args.dry_run:
        existing = docker_inspect(args.name)
        if existing:
            labels = existing.get("Config", {}).get("Labels") or {}
            if labels.get("orunassa.managed") != "true":
                raise SetupError(f"Container {args.name} exists but is not managed by this skill; refusing to replace it")
            print(f"Reusing managed MiroFish container: {args.name}")
            if not existing.get("State", {}).get("Running", False):
                run(["docker", "start", args.name])
            health_check(args.health_url, args.wait_timeout)
            return
    run(["docker", "volume", "create", args.volume], dry_run=args.dry_run)
    command = docker_run_command(args.name, args.volume, credentials)
    run(command, dry_run=args.dry_run, env={**os.environ, **credentials})
    health_check(args.health_url, args.wait_timeout, args.dry_run)
    print("MiroFish UI: http://127.0.0.1:3000")


def setup_k8s(args, chart):
    if not args.context:
        raise SetupError("Kubernetes requires an explicit --context")
    for binary in ("kubectl", "helm"):
        if not shutil.which(binary) and not args.dry_run:
            raise SetupError(f"{binary} is not installed or not on PATH")
    credentials = load_credentials(args.env_file)
    base = ["kubectl", "--context", args.context]
    namespace = json.dumps({
        "apiVersion": "v1", "kind": "Namespace",
        "metadata": {"name": args.namespace},
    })
    run(base + ["apply", "-f", "-"], input_text=namespace, dry_run=args.dry_run)
    secret = json.dumps(secret_manifest(args.release, args.namespace, credentials))
    run(base + ["apply", "-f", "-"], input_text=secret, dry_run=args.dry_run)
    run(helm_command(chart, args.release, args.namespace, args.context), dry_run=args.dry_run)
    print(f"ClusterIP only. Open the UI with: kubectl --context {args.context} -n {args.namespace} port-forward svc/{args.release}-mirofish 3000:3000")


def setup_external(args):
    url = external_url(args.external_url or os.environ.get("MIROFISH_URL"))
    health_check(url, args.wait_timeout, args.dry_run)
    print(f"Using external MiroFish instance: {url}")


def status(args, chart):
    target = choose_target(args.target, args.external_url or os.environ.get("MIROFISH_URL"), args.context)
    if target == "external":
        setup_external(args)
    elif target == "docker":
        if args.dry_run:
            run(["docker", "inspect", args.name], dry_run=True)
            return
        existing = docker_inspect(args.name)
        if not existing:
            raise SetupError(f"Managed container not found: {args.name}")
        labels = existing.get("Config", {}).get("Labels") or {}
        if labels.get("orunassa.managed") != "true":
            raise SetupError("The named container is not managed by this skill")
        print("State: " + existing.get("State", {}).get("Status", "unknown"))
        health_check(args.health_url, args.wait_timeout)
    else:
        if not args.context:
            raise SetupError("Kubernetes status requires --context")
        run(["helm", "status", args.release, "-n", args.namespace, "--kube-context", args.context], dry_run=args.dry_run)


def teardown(args):
    target = choose_target(args.target, args.external_url or os.environ.get("MIROFISH_URL"), args.context)
    if target == "external":
        print("External instance is not modified")
        return
    if target == "docker":
        if not args.dry_run:
            existing = docker_inspect(args.name)
            if not existing:
                print(f"Container not found: {args.name}")
                return
            labels = existing.get("Config", {}).get("Labels") or {}
            if labels.get("orunassa.managed") != "true":
                raise SetupError(f"Refusing to remove unmanaged container: {args.name}")
        run(["docker", "rm", "-f", args.name], dry_run=args.dry_run)
        if args.delete_data:
            run(["docker", "volume", "rm", args.volume], dry_run=args.dry_run)
        else:
            print(f"Preserved Docker volume: {args.volume}")
        return
    if not args.context:
        raise SetupError("Kubernetes teardown requires --context")
    run(["helm", "uninstall", args.release, "-n", args.namespace, "--kube-context", args.context], dry_run=args.dry_run)
    run(["kubectl", "--context", args.context, "-n", args.namespace, "delete", "secret", f"{args.release}-mirofish", "--ignore-not-found"], dry_run=args.dry_run)
    if args.delete_data:
        run(["kubectl", "--context", args.context, "-n", args.namespace, "delete", "pvc", f"{args.release}-mirofish-uploads", "--ignore-not-found"], dry_run=args.dry_run)
    else:
        print("Preserved upload PVC and namespace")


def parser():
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument("action", choices=("setup", "status", "teardown"))
    result.add_argument("--target", choices=("auto", "external", "docker", "k8s"), default="auto")
    result.add_argument("--external-url", help="Existing approved MiroFish base URL, or set MIROFISH_URL")
    result.add_argument("--env-file", help="Protected KEY=VALUE file (mode 0600); process environment takes precedence")
    result.add_argument("--context", help="Required explicit Kubernetes context for k8s")
    result.add_argument("--namespace", default="mirofish")
    result.add_argument("--release", default="mirofish")
    result.add_argument("--name", default="orunassa-mirofish")
    result.add_argument("--volume", default="orunassa-mirofish-uploads")
    result.add_argument("--health-url", default="http://127.0.0.1:5001")
    result.add_argument("--wait-timeout", type=int, default=60)
    result.add_argument("--delete-data", action="store_true", help="Also delete uploads during teardown")
    result.add_argument("--dry-run", action="store_true", help="Print commands without executing them; secrets are never printed")
    return result


def main(argv=None):
    args = parser().parse_args(argv)
    chart = Path(__file__).resolve().parent.parent / "assets" / "mirofish-helm"
    try:
        if args.action == "setup":
            target = choose_target(args.target, args.external_url or os.environ.get("MIROFISH_URL"), args.context)
            if target == "external":
                setup_external(args)
            elif target == "docker":
                setup_docker(args)
            else:
                setup_k8s(args, chart)
        elif args.action == "status":
            status(args, chart)
        else:
            teardown(args)
        return 0
    except (SetupError, subprocess.CalledProcessError, json.JSONDecodeError, OSError) as exc:
        print(f"MiroFish setup failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
