#!/usr/bin/env python3
"""Validate knowledge/voice/gold-set.json: files exist, sha256 pins match,
ranks 1..10 are contiguous, roles are known, no holdout list. Exit 0 pass, 1 fail."""
import hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ROLES = {'gold', 'gold-quality-only', 'gold-unranked', 'excluded', 'register-dont'}


def check(manifest_path=None, root=ROOT):
    mp = Path(manifest_path) if manifest_path else root / 'knowledge/voice/gold-set.json'
    m = json.loads(mp.read_text())
    errs = []
    if m.get('holdout'):
        errs.append('holdout must be empty (owner decision 2026-11-30)')
    ranks = []
    for e in m.get('entries', []):
        if e.get('role') not in ROLES:
            errs.append(f"{e.get('title')}: unknown role {e.get('role')}")
        if (e.get('rank') is None) != (e.get('role') in {'gold-unranked', 'excluded', 'register-dont'}):
            errs.append(f"{e.get('title')}: rank and role disagree")
        if e.get('rank') is not None:
            ranks.append(e['rank'])
        p = root / e.get('path', '')
        if not p.is_file():
            errs.append(f"{e.get('title')}: missing file {e.get('path')}")
        elif hashlib.sha256(p.read_bytes()).hexdigest() != e.get('sha256'):
            errs.append(f"{e.get('title')}: sha256 mismatch")
    if sorted(ranks) != list(range(1, 11)):
        errs.append(f'ranks must be 1..10 once each, got {sorted(ranks)}')
    return errs


if __name__ == '__main__':
    errs = check(sys.argv[1] if len(sys.argv) > 1 else None)
    print('\n'.join(errs) if errs else 'gold set ok')
    sys.exit(1 if errs else 0)
