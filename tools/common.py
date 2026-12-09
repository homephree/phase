"""Shared helpers for the PHASe tools. Standard library only, so the tools run the same on Linux, macOS and Windows.

Every tool runs from the repository root, wherever it is started from, and finds Gulliver on the PATH (or in $GULLIVER)."""
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORE_CONCERNS = ["Interest", "Policy", "Planning and Investment", "Delivery", "Operations", "Control", "Evidence and Research"]

# Text in and out is UTF-8 on every platform (Windows consoles default to a code page that cannot print a pound sign).
for stream in (sys.stdout, sys.stderr):
    try:
        stream.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass
os.chdir(ROOT)


def gulliver():
    """The Gulliver executable: $GULLIVER if set, else `gulliver` on the PATH."""
    exe = os.environ.get("GULLIVER") or shutil.which("gulliver")
    if not exe:
        sys.exit("gulliver not found: put it on the PATH or set GULLIVER (see README.md)")
    return exe


def run(*args):
    """Run Gulliver with these arguments; return (exit code, combined output)."""
    p = subprocess.run([gulliver(), *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def read(path):
    return Path(path).read_text(encoding="utf-8")


def write(path, text):
    """Write with LF line endings on every platform, so generated files compare equal wherever they were made."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def profiles():
    """The profile ids, from schemas/profiles/phase-<name>.schema.yaml."""
    return sorted(p.name[: -len(".schema.yaml")] for p in (ROOT / "schemas" / "profiles").glob("phase-*.schema.yaml"))


def examples():
    """The example names: one folder each under examples/, holding <name>.model.yaml."""
    return sorted(d.name for d in (ROOT / "examples").iterdir() if (d / f"{d.name}.model.yaml").is_file())


def viewpoints():
    """The viewpoint ids, read from the `id:` line of each file in viewpoints/."""
    ids = []
    for f in sorted((ROOT / "viewpoints").glob("*.viewpoint.yaml")):
        for line in read(f).splitlines():
            if line.startswith("id:"):
                ids.append(line.split(":", 1)[1].strip())
                break
    return ids
