#!/usr/bin/env python3
"""Structural validation of backend/openapi.yaml before the contract freeze.

Usage: python3 validate_openapi.py <openapi.yaml>

Checks (stdlib + PyYAML; no network):
  1. parses as YAML and declares openapi 3.x
  2. has a non-empty paths object
  3. every operation has a responses object with at least one status code
  4. every local $ref (#/components/...) resolves to an existing component
  5. every component schema has a type or composition keyword

Exit 0 + "OK" on success; exit 1 with numbered findings otherwise.
This is a structural gate, not a full OpenAPI linter — it catches the errors
that would poison downstream agents (broken refs, missing responses).
"""
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("error: PyYAML required (pip install pyyaml)", file=sys.stderr)
    sys.exit(2)

HTTP_METHODS = {"get", "put", "post", "delete", "patch", "head", "options", "trace"}
REF_RE = re.compile(r"\$ref:\s*['\"]?#/(components/[^\s'\"]+)")


def iter_operations(paths):
    for path, item in (paths or {}).items():
        if not isinstance(item, dict):
            continue
        for method, op in item.items():
            if method.lower() in HTTP_METHODS and isinstance(op, dict):
                yield path, method.lower(), op


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    p = Path(argv[1])
    if not p.is_file():
        print(f"error: not a file: {p}", file=sys.stderr)
        return 2
    raw = p.read_text(encoding="utf-8")
    findings = []

    try:
        doc = yaml.safe_load(raw)
    except yaml.YAMLError as e:
        print(f"FAIL: YAML parse error: {e}")
        return 1
    if not isinstance(doc, dict):
        print("FAIL: document is not a mapping")
        return 1

    version = str(doc.get("openapi", ""))
    if not version.startswith("3."):
        findings.append(f"openapi version missing or not 3.x (got {version!r})")

    paths = doc.get("paths")
    if not isinstance(paths, dict) or not paths:
        findings.append("paths object missing or empty")
    else:
        n_ops = 0
        for path, method, op in iter_operations(paths):
            n_ops += 1
            resp = op.get("responses")
            if not isinstance(resp, dict) or not resp:
                findings.append(f"{method.upper()} {path}: no responses defined")
            elif not any(re.match(r"^[1-5]\d\d$|^default$", str(c)) for c in resp):
                findings.append(f"{method.upper()} {path}: responses have no valid status codes")
        if n_ops == 0:
            findings.append("no operations found under paths")

    # $ref resolution against components (raw-text scan catches refs in nested YAML)
    components = doc.get("components") or {}
    for ref in sorted(set(REF_RE.findall(raw))):
        node = components
        ok = True
        for part in ref.split("/")[1:]:  # skip leading 'components'
            if isinstance(node, dict) and part in node:
                node = node[part]
            else:
                ok = False
                break
        if not ok:
            findings.append(f"unresolved $ref: #/{ref}")

    schemas = (components.get("schemas") or {}) if isinstance(components, dict) else {}
    for name, schema in schemas.items():
        if isinstance(schema, dict) and not any(
            k in schema for k in ("type", "allOf", "oneOf", "anyOf", "$ref", "enum")
        ):
            findings.append(f"component schema {name!r} has no type/composition")

    if findings:
        print("FAIL:")
        for i, f in enumerate(findings, 1):
            print(f"  {i}. {f}")
        return 1
    print(f"OK: {p.name} — {len(paths or {})} paths, {len(schemas)} schemas, all refs resolve")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
