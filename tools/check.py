#!/usr/bin/env python3
"""Checks the whole repository, as CI does: the version, the register, the names, every schema and model, every test, and that the
generated views and problem pages are up to date. Run it before you open a pull request:

    python tools/check.py

Needs Gulliver on the PATH, or GULLIVER=/path/to/gulliver. The version CI uses is in tools/gulliver-version.
"""
import re
import sys
from pathlib import Path

import assumptions
import gen_problems
import gen_views
from common import examples, profiles, read, run

failures = 0


def report(ok, label, detail=""):
    global failures
    print(f"{'ok  ' if ok else 'FAIL'} {label}")
    if not ok:
        failures += 1
        if detail:
            print(detail.rstrip())


def check_version():
    v = read("VERSION").strip()
    if not re.fullmatch(r"\d+\.\d+\.\d+", v):
        return report(False, f"VERSION is not MAJOR.MINOR.PATCH: {v}")
    top = re.search(r"^## \[(\d+\.\d+\.\d+)\]", read("CHANGELOG.md"), re.M)
    if not top or top.group(1) != v:
        return report(False, f"the newest release in CHANGELOG.md is {top.group(1) if top else 'none'}, but VERSION is {v}")
    if f"version {v}" not in read("design/README.md"):
        return report(False, f'design/README.md does not state "version {v}"')
    report(True, f"version {v}")


WHOLE = "examples/brackenshire.model.yaml"   # imports every example, so it names every module


def check_names():
    """What Gulliver's graph cannot show a test: the name of a value list. No list shares a name with a class or with another list,
    in any module (a range written `Condition` must mean one thing). And the model the whole-scheme tests run against names every module."""
    classes, lists = {}, {}
    for f in sorted(Path("schemas").glob("**/*.schema.yaml")):
        text = read(f)
        body, _, enums = text.partition("\nenums:")
        for name in re.findall(r"^  - name: (\w+)", body, re.M):
            classes.setdefault(name, f.name)
        for name in re.findall(r"^  - \{name: (\w+)", enums, re.M):
            if name in lists:
                report(False, f"the value list {name} is declared in {lists[name]} and in {f.name}")
            lists[name] = f.name
    clashes = sorted(set(classes) & set(lists))
    report(not clashes, "no value list shares a name with a class", "\n".join(f"     {n}: a class in {classes[n]}, a value list in {lists[n]}" for n in clashes))
    named = re.findall(r":@(phase[\w-]*)", read(WHOLE))
    missing = [m for m in ["phase", "phase-abstraction", "phase-actual", "phase-time", *profiles()] if m not in named]
    report(not missing, f"{WHOLE} names every module", "     missing: " + ", ".join(missing))
    unread = [e for e in examples() if f":@example-{e}" not in read(WHOLE)]
    report(not unread, f"{WHOLE} imports every example", "     missing: " + ", ".join(unread))


def check_files():
    for pattern in ["schemas/**/*.schema.*", "examples/**/*.model.*", "design/problems_solved/**/*.schema.*", "design/problems_solved/**/*.model.*"]:
        code, out = run("check", pattern)
        report(code == 0, f"check {pattern}", out)


def test(target, tests, *extra):
    code, out = run("test", target, "--tests", tests, *extra, "--format", "text")
    summary = next((line for line in out.splitlines() if line.startswith(("ok:", "FAILED:"))), "")
    report(code == 0, f"test {target} {tests} {' '.join(extra)}".rstrip() + (f"  ({summary.split(' — ')[0]})" if summary else ""), out)


def run_tests():
    test("@phase", "tests/schema/core.test.yaml")
    for p in profiles():
        test(f"@{p}", "tests/schema/profiles.test.yaml")
    for e in examples():
        target = f"@example-{e}"
        test(target, "tests/model/any-model.test.yaml")
        test(target, "tests/model/coverage.test.yaml", "--tag", "core" if e == "core" else "profile")
        if e == "business-case":
            test(target, "tests/model/business-case.test.yaml")
        own = Path(f"examples/{e}/{e}.test.yaml")
        report(own.is_file(), f"{own.as_posix()} exists: every example answers a question")
        if own.is_file():
            test(target, own.as_posix())
    whole = "@example-brackenshire"
    test(whole, "tests/schema/all-modules.test.yaml")
    test(whole, "tests/model/any-model.test.yaml")
    test(whole, "examples/brackenshire.test.yaml")


def main():
    check_version()
    global failures
    failures += assumptions.check()
    check_names()
    check_files()
    run_tests()
    sys.argv = [sys.argv[0], "--check"]
    failures += gen_views.main()
    failures += gen_problems.main()
    print(f"\n{'FAILED' if failures else 'ok'}: {failures} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
