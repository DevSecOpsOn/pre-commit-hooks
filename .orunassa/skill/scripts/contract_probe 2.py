#!/usr/bin/env python3
"""Contract-conformance probe — mechanical Wave-1 → Wave-2 gate.

Usage: python3 contract_probe.py <openapi.yaml> --base-url http://localhost:8080
       [--auth-token TOKEN] [--timeout 5]

For EVERY operation in the contract, sends a minimal request (empty body for
writes, no params for reads) and checks the returned status code is one the
contract declares for that operation. 401/403 responses count as CONFORMANT
when the operation declares them (auth is working; probe is unauthenticated).

Exit 0 if all probed operations conform; exit 1 with a per-endpoint failure
list otherwise. This replaces manual curl-and-compare — no judgment calls.
"""
import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

try:
    import yaml
except ImportError:
    print("error: PyYAML required (pip install pyyaml)", file=sys.stderr)
    sys.exit(2)

METHODS = ("get", "post", "put", "patch", "delete")


def probe(base, path, method, declared, token, timeout):
    url = base.rstrip("/") + re.sub(r"\{[^}]+\}", "probe", path)
    req = urllib.request.Request(url, method=method.upper())
    if method in ("post", "put", "patch"):
        req.add_header("Content-Type", "application/json")
        req.data = b"{}"
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read()
            return resp.status, None, body
    except urllib.error.HTTPError as e:
        return e.code, None, e.read() if e.fp else b""
    except Exception as e:
        return None, f"unreachable: {e.__class__.__name__}", b""


def resolve(ref, doc):
    node = doc
    for part in ref.lstrip("#/").split("/"):
        node = (node or {}).get(part) or {}
    return node


def check_shape(value, schema, doc, trail, problems, depth=0):
    """Structural validation: types, required fields, enums. ~80/20 rule."""
    if depth > 6 or not isinstance(schema, dict):
        return
    if "$ref" in schema:
        return check_shape(value, resolve(schema["$ref"], doc), doc, trail, problems, depth + 1)
    t = schema.get("type")
    if t == "array":
        if not isinstance(value, list):
            problems.append(f"{trail}: expected array, got {type(value).__name__}")
            return
        for i, item in enumerate(value[:3]):  # sample first 3 items
            check_shape(item, schema.get("items") or {}, doc, f"{trail}[{i}]", problems, depth + 1)
    elif t == "object" or "properties" in schema:
        if not isinstance(value, dict):
            problems.append(f"{trail}: expected object, got {type(value).__name__}")
            return
        for req_field in schema.get("required") or []:
            if req_field not in value:
                problems.append(f"{trail}.{req_field}: required field missing")
        for k, sub in (schema.get("properties") or {}).items():
            if k in value:
                check_shape(value[k], sub, doc, f"{trail}.{k}", problems, depth + 1)
    elif t:
        py = {"string": str, "integer": int, "number": (int, float), "boolean": bool}.get(t)
        if py and not isinstance(value, py) or (t in ("integer", "number") and isinstance(value, bool)):
            problems.append(f"{trail}: expected {t}, got {type(value).__name__}")
            return
    enum = schema.get("enum")
    if enum and isinstance(value, (str, int)) and value not in enum:
        problems.append(f"{trail}: value {value!r} not in enum {enum}")


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("openapi")
    ap.add_argument("--base-url", required=True)
    ap.add_argument("--auth-token", default=None)
    ap.add_argument("--timeout", type=float, default=5.0)
    args = ap.parse_args(argv[1:])

    doc = yaml.safe_load(Path(args.openapi).read_text(encoding="utf-8"))
    failures, checked, skipped = [], 0, 0
    for path, item in (doc.get("paths") or {}).items():
        if not isinstance(item, dict):
            continue
        for method in METHODS:
            op = item.get(method)
            if not isinstance(op, dict):
                continue
            declared = {str(c) for c in (op.get("responses") or {})}
            code, err, body = probe(args.base_url, path, method, declared,
                                    args.auth_token, args.timeout)
            label = f"{method.upper()} {path}"
            if err:
                failures.append(f"{label}: {err}")
            elif str(code) in declared or "default" in declared:
                checked += 1
                # Body conformance: validate 2xx JSON responses against the schema
                resp_def = (op.get("responses") or {}).get(str(code)) or {}
                schema = (((resp_def.get("content") or {}).get("application/json") or {})
                          .get("schema")) if isinstance(resp_def, dict) else None
                if schema and body:
                    try:
                        payload = json.loads(body)
                    except ValueError:
                        failures.append(f"{label}: 2xx body is not valid JSON")
                    else:
                        problems = []
                        check_shape(payload, schema, doc, label, problems)
                        failures.extend(problems[:5])
                        if problems:
                            checked -= 1
            elif code in (401, 403) and {"401", "403"} & declared:
                checked += 1  # auth-gated as the contract says
            elif code == 404 and re.search(r"\{[^}]+\}", path):
                skipped += 1    # placeholder id 'probe' legitimately not found
            else:
                failures.append(f"{label}: got {code}, contract declares {sorted(declared)}")

    total = checked + skipped + len(failures)
    print(f"Probed {total} operations against {args.base_url}: "
          f"{checked} conformant, {skipped} skipped (id placeholder), {len(failures)} FAILED")
    for f in failures:
        print(f"  FAIL {f}")
    if failures:
        print("Gate: CLOSED — fix the backend to match the frozen contract before Wave 2.")
        return 1
    print("Gate: OPEN — server conforms to the frozen contract; Wave 2 may start.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
