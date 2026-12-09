#!/usr/bin/env python3
"""Prints the register (design/07-register.md): every assumption, decision and open question, with its status.

    python tools/assumptions.py            all entries
    python tools/assumptions.py open       only entries with that status (assumed, agreed, open, resolved, deferred, withdrawn)
    python tools/assumptions.py --check    confirm that every id mentioned in the design documents is in the register
"""
import re
import sys
from pathlib import Path

from common import read

REGISTER = "design/07-register.md"


def entries():
    for line in read(REGISTER).splitlines():
        m = re.match(r"^\| ([AO]\d+) \|([^|]*)\|([^|]*)\|", line)
        if m:
            yield m.group(1), m.group(2).strip(), m.group(3).strip()


def check():
    ids = {i for i, _, _ in entries()}
    docs = [*sorted(Path("design").glob("0[1-6]-*.md")), Path("design/README.md")]
    mentioned = {m for d in docs for m in re.findall(r"\b[AO]\d+\b", read(d))}
    missing = sorted(mentioned - ids, key=lambda s: (s[0], int(s[1:])))
    for m in missing:
        print(f"FAIL {m} is mentioned in the design but not in the register")
    if not missing:
        print(f"ok   register: every id mentioned in the design is listed ({len(ids)} entries)")
    return 1 if missing else 0


def main():
    args = sys.argv[1:]
    if args[:1] == ["--check"]:
        return check()
    for i, status, text in entries():
        if not args or status == args[0]:
            print(f"{i}\t{status}\t{text}"[:170])
    return 0


if __name__ == "__main__":
    sys.exit(main())
