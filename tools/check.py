"""check.py: the repo's one-command check (the pre-commit hook runs it).

Runs every test under tests/ (unittest discovery; tests/test_build.py builds a temp image and runs tools/romcheck.py
on it: file set, EBOOT write log through romdiff, archive leaves, SFO), then `batches.py lint` (text: control codes,
glossary, fit) and `fit.py check` (px against docs/boxes.tsv). Exit non-zero on any failure."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(cmd):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    return subprocess.call(cmd, cwd=ROOT)


def main():
    rc = 0
    if (ROOT / "tests").is_dir():
        rc |= run([sys.executable, "-X", "utf8", "-m", "unittest", "discover", "-s", "tests", "-t", "."])
    rc |= run([sys.executable, "-X", "utf8", "tools/batches.py", "lint"])   # script/: every entry, every box
    rc |= run([sys.executable, "-X", "utf8", "tools/fit.py", "check"])
    print("check:", "FAIL" if rc else "ok")
    return 1 if rc else 0


if __name__ == "__main__":
    sys.exit(main())
