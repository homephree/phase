#!/usr/bin/env python3
"""Generates every view, as YAML and HTML:

  views/phase.view.*                 the whole core
  views/<viewpoint>.view.*           one per viewpoint in viewpoints/ (one per concern of the core)
  views/<profile>.view.*             one per profile in schemas/profiles/
  examples/<name>/<name>.view.*      one per example

    python tools/gen_views.py           write them
    python tools/gen_views.py --check   write nothing; fail if any is missing, stale or left over
"""
import sys
import tempfile
from pathlib import Path

from common import ROOT, examples, profiles, read, run, viewpoints, write


def wanted():
    """(path, gulliver view arguments) for every view."""
    views = [("views/phase", ["@phase"])]
    views += [(f"views/{v}", ["@phase", "--viewpoint", v]) for v in viewpoints()]
    views += [(f"views/{p}", [f"@{p}"]) for p in profiles()]
    views += [(f"examples/{e}/{e}", [f"@example-{e}", "--label-property", "name"]) for e in examples()]   # an example is drawn by its names
    return [(f"{stem}.view.{ext}", args + ["--format", fmt]) for stem, args in views for ext, fmt in (("yaml", "text"), ("html", "html"))]


def render(args, tmp):
    out = Path(tmp) / "view.out"
    code, text = run("view", *args, "--save-to", str(out))
    if code != 0:
        sys.exit(f"gulliver view {' '.join(args)} failed:\n{text}")
    return read(out).replace("\r\n", "\n")


def main():
    check = "--check" in sys.argv[1:]
    problems = []
    targets = wanted()
    with tempfile.TemporaryDirectory() as tmp:
        for path, args in targets:
            text = render(args, tmp)
            current = read(path).replace("\r\n", "\n") if Path(path).is_file() else None
            if check:
                if current is None:
                    problems.append(f"missing  {path}")
                elif current != text:
                    problems.append(f"stale    {path}")
            elif current != text:
                write(path, text)
                print(f"wrote {path}")
    made = {Path(p).as_posix() for p, _ in targets}
    for f in sorted([*ROOT.glob("views/*.view.*"), *ROOT.glob("examples/*/*.view.*")]):
        rel = f.relative_to(ROOT).as_posix()
        if rel not in made:
            if check:
                problems.append(f"leftover {rel}")
            else:
                f.unlink()
                print(f"removed {rel}")
    if check:
        for p in problems:
            print(f"FAIL view {p}")
        if problems:
            print("     run: python tools/gen_views.py")
            return 1
        print(f"ok   views: {len(targets)} up to date")
    return 0


if __name__ == "__main__":
    sys.exit(main())
