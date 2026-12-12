"""check.py: the repo's one-command check (the pre-commit hook runs it).

Runs every test under tests/ (unittest discovery) and, once script batches exist, `batches.py check`.
Exit non-zero on any failure."""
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
    if (ROOT / "tools" / "batches.py").is_file() and (ROOT / "work" / "tl").is_dir():
        rc |= run([sys.executable, "-X", "utf8", "tools/batches.py", "check"])
    print("check:", "FAIL" if rc else "ok")
    return 1 if rc else 0


if __name__ == "__main__":
    sys.exit(main())
