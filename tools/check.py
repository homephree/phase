#!/usr/bin/env python3
"""Checks the whole repository, as CI does: the version, the register, every schema and model, every test, and that the generated
views and problem pages are up to date. Run it before you open a pull request:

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
        if own.is_file():
            test(target, own.as_posix())


def main():
    check_version()
    global failures
    failures += assumptions.check()
    check_files()
    run_tests()
    sys.argv = [sys.argv[0], "--check"]
    failures += gen_views.main()
    failures += gen_problems.main()
    print(f"\n{'FAILED' if failures else 'ok'}: {failures} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
