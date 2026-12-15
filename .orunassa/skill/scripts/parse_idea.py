#!/usr/bin/env python3
"""Parse a project-idea markdown file into a compact JSON brief.

Usage: python3 parse_idea.py <idea.md> [--out brief.json]

Extracts: app name (first H1), section headings with their text, bullet lists,
and detected stack hints (flutter, react native, backend languages, databases,
auth, cloud providers). Output is deterministic and small so it can be pasted
into agent briefs instead of the whole file when the spec is long.
"""
import json
import re
import sys
from pathlib import Path

HINTS = {
    "flutter": r"\bflutter\b|\bdart\b",
    "react_native": r"\breact[ -]?native\b|\bexpo\b",
    "backend_go": r"\bgolang\b|\bgo\b(?!al)",
    "backend_python": r"\bpython\b|\bfastapi\b|\bdjango\b",
    "backend_node": r"\bnode(\.?js)?\b|\btypescript\b|\bnestjs\b",
    "postgres": r"\bpostgres(ql)?\b",
    "mysql": r"\bmysql\b|\bmariadb\b",
    "redis": r"\bredis\b",
    "minio_s3": r"\bminio\b|\bs3\b|object storage",
    "kafka_nats": r"\bkafka\b|\bnats\b|message queue|pub/?sub",
    "oidc_auth": r"\boidc\b|\boauth\b|\bkeycloak\b|\bcognito\b|\bauth0\b|pkce",
    "firebase": r"\bfirebase\b",
    "aws": r"\baws\b|\bamazon\b",
    "azure": r"\bazure\b|\bentra\b",
    "gcp": r"\bgcp\b|google cloud",
    "kubernetes": r"\bkubernetes\b|\bk8s\b|\bhelm\b",
    "terraform": r"\bterraform\b|\biac\b",
    "payments": r"\bstripe\b|\bpayment|\bcheckout\b",
    "maps": r"\bmaps?\b|\bgeolocation\b",
    "push_notifications": r"\bpush\b|notification",
    "offline_first": r"\boffline\b|local[- ]first|sync",
}


def parse(md_text: str) -> dict:
    lines = md_text.splitlines()
    app_name = None
    sections = {}
    current = "_preamble"
    for ln in lines:
        m = re.match(r"^(#{1,3})\s+(.*)", ln)
        if m:
            title = m.group(2).strip().strip("#").strip()
            if app_name is None and len(m.group(1)) == 1:
                app_name = title
            current = title
            sections.setdefault(current, [])
        else:
            sections.setdefault(current, []).append(ln)
    hints = [k for k, pat in HINTS.items() if re.search(pat, md_text, re.I)]
    summary = {k: " ".join(v).strip()[:400] for k, v in sections.items() if " ".join(v).strip()}
    return {
        "app_name": app_name or "UnnamedApp",
        "stack_hints": hints,
        "sections": summary,
        "word_count": len(md_text.split()),
    }


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    path = Path(argv[1])
    if not path.is_file():
        print(f"error: not a file: {path}", file=sys.stderr)
        return 2
    brief = parse(path.read_text(encoding="utf-8"))
    out = json.dumps(brief, indent=2, ensure_ascii=False)
    if "--out" in argv:
        dest = Path(argv[argv.index("--out") + 1])
        dest.write_text(out + "\n", encoding="utf-8")
        print(f"wrote {dest}")
    else:
        print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
