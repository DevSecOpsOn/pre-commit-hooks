#!/usr/bin/env python3
"""selfcheck.py — mechanical pre-report honesty gate for every agent.

Run BEFORE writing your report. Catches the common hallucination modes:
claimed files that don't exist, empty deliverables, leftover placeholder
markers, and missing report sections.

Usage:
  python3 scripts/selfcheck.py --paths backend/ docs/db/ \
      --required backend/db/schema.sql docs/db/SCHEMA-CONTRACT.md \
      --report .agent-report.md

Exit 0 = clean. Exit 1 = violations listed on stdout (fix them, don't
report around them).
"""
import argparse, os, re, sys

# NOTE: the word "placeholder" is NOT scanned — placeholder skeleton screens
# are a mandated deliverable of this swarm, not unfinished work.
MARKER = re.compile(r'\b(TODO|FIXME|XXX|HACK)\b|lorem ipsum', re.I)
TEXT_EXT = {'.py','.go','.ts','.tsx','.js','.jsx','.dart','.sql','.yaml','.yml',
            '.json','.md','.sh','.toml','.env.example','.html','.css'}
REQUIRED_SECTIONS = ['STATUS', 'FILES', 'CHOICES', 'VERIFY', 'GAPS', 'NEXT']

def scan_markers(paths):
    hits = []
    for base in paths:
        for root, _, files in os.walk(base):
            if any(s in root for s in ('/node_modules', '/.git', '/build/', '/.dart_tool')):
                continue
            for f in files:
                p = os.path.join(root, f)
                ext = os.path.splitext(f)[1] or os.path.splitext(p)[1]
                if f == '.env.example' or ext in TEXT_EXT:
                    try:
                        for i, line in enumerate(open(p, encoding='utf-8', errors='ignore'), 1):
                            if MARKER.search(line) and 'selfcheck' not in p:
                                hits.append(f'{p}:{i}: {line.strip()[:80]}')
                    except OSError:
                        pass
    return hits

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--paths', nargs='+', required=True, help='owned directories to scan')
    ap.add_argument('--required', nargs='*', default=[], help='files that MUST exist and be non-empty')
    ap.add_argument('--report', help='draft report file to validate sections')
    a = ap.parse_args()
    fails = []

    for p in a.paths:
        if not os.path.isdir(p):
            fails.append(f'owned path missing: {p}')
    for f in a.required:
        if not os.path.isfile(f):
            fails.append(f'required file missing: {f}')
        elif os.path.getsize(f) == 0:
            fails.append(f'required file empty: {f}')
    for h in scan_markers([p for p in a.paths if os.path.isdir(p)]):
        fails.append(f'placeholder marker: {h}')
    if a.report:
        if not os.path.isfile(a.report):
            fails.append(f'report file missing: {a.report}')
        else:
            body = open(a.report, encoding='utf-8', errors='ignore').read()
            for s in REQUIRED_SECTIONS:
                if not re.search(rf'(^|\n)\s*#*\s*{s}\s*:', body):
                    fails.append(f'report missing section: {s}')
            if len(body.splitlines()) > 40:
                fails.append(f'report over 40 lines ({len(body.splitlines())})')

    if fails:
        print('SELFCHECK FAIL — fix before reporting:')
        print('\n'.join(f'  - {f}' for f in fails))
        sys.exit(1)
    print('SELFCHECK PASS')

if __name__ == '__main__':
    main()
