#!/usr/bin/env python3
"""Writes design/problems_solved/<concern>.md from design/problems_solved/<concern>.problem.model.yaml, so the prose lives in one place, the problem model.

    python tools/gen_problems.py           write them
    python tools/gen_problems.py --check   write nothing; fail if any is stale
"""
import csv
import io
import re
import sys
from pathlib import Path

from common import read, run, write

CONCERNS = [("interest", "Interest"), ("policy", "Policy"), ("planning-investment", "Planning and Investment"), ("delivery", "Delivery"),
            ("operations", "Operations"), ("control", "Control"), ("evidence-research", "Evidence and Research")]


def rows(target, sparql):
    code, out = run("query", target, "--sparql", sparql, "--format", "csv")
    if code != 0:
        sys.exit(f"gulliver query {target} failed:\n{out}")
    return list(csv.DictReader(io.StringIO(out)))


def flat(s):
    return re.sub(r"\s*\n\s*", " ", s.strip())


def local(iri):
    return iri.split("#")[-1]


def render(slug, title):
    path = f"design/problems_solved/{slug}.problem.model.yaml"
    order = re.findall(r"^  - id: (\S+)", read(path), re.M)
    pos = {k: i for i, k in enumerate(order)}
    tgt = f"@{slug}-problem"
    sc = rows(tgt, "SELECT ?n ?d WHERE { ?e a default:Scenario ; default:name ?n ; default:description ?d }")[0]
    needs = sorted(rows(tgt, "SELECT ?e ?n ?d ?x WHERE { ?e a default:Need ; default:name ?n ; default:description ?d ; default:example ?x }"), key=lambda r: pos[local(r["e"])])
    qs = sorted(rows(tgt, "SELECT ?e ?n ?d ?x WHERE { ?e a default:Question ; default:name ?n ; default:description ?d ; default:expected ?x }"), key=lambda r: pos[local(r["e"])])
    needs_of = {}
    for r in rows(tgt, "SELECT ?q ?n WHERE { ?q a default:Question ; default:needs ?n }"):
        needs_of.setdefault(local(r["q"]), []).append(local(r["n"]))
    md = [f"# {sc['n']}", "",
          f"*The **{title}** problem. Generated from [`{slug}.problem.model.yaml`]({slug}.problem.model.yaml) by `tools/gen_problems.py`; "
          f"edit that, not this. Everything here is made up, and it is written for the core alone.*", "", sc["d"].strip(), "",
          "## What a model must be able to say", ""]
    for r in needs:
        md += [f"**{r['n']}** (`{local(r['e'])}`). {flat(r['d'])}", "", f"> Example: {flat(r['x'])}", ""]
    md += ["## Questions", ""]
    for i, r in enumerate(qs, 1):
        md += [f"{i}. **{r['n']}** (`{local(r['e'])}`) {flat(r['d'])}", f"   - Expected: {flat(r['x'])}",
               f"   - Leans on: {', '.join('`' + n + '`' for n in sorted(needs_of.get(local(r['e']), []), key=lambda n: pos.get(n, 0)))}", ""]
    return "\n".join(md)


def main():
    check = "--check" in sys.argv[1:]
    stale = []
    for slug, title in CONCERNS:
        out, text = f"design/problems_solved/{slug}.md", render(slug, title)
        current = read(out).replace("\r\n", "\n") if Path(out).is_file() else None
        if current != text:
            if check:
                stale.append(out)
            else:
                write(out, text)
                print(f"wrote {out}")
    if check:
        for s in stale:
            print(f"FAIL stale {s}  (run: python tools/gen_problems.py)")
        if not stale:
            print(f"ok   problems: {len(CONCERNS)} up to date")
        return 1 if stale else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
