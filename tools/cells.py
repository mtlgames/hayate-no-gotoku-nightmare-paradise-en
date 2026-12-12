"""cells.py: tbl/cells.txt (eye-read font cell readings) -> {cell: char}; merge with a guess TSV for sheets.

    python -X utf8 tools/cells.py merge GUESS.tsv OUT.tsv   # readings where known, else the guess (marked in col 3)
    python -X utf8 tools/cells.py stats                     # cells read, duplicates
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CELLS = ROOT / "tbl" / "cells.txt"


def load(path=CELLS):
    t = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#"):
            continue
        start, run = line.split("\t", 1)
        for i, ch in enumerate(run):
            n = int(start) + i
            assert n not in t, f"cell {n} read twice"
            t[n] = ch
    return t


def main(argv):
    t = load()
    if argv[:1] == ["merge"] and len(argv) == 3:
        out = ["n\tchar\tsrc"]
        for line in Path(argv[1]).read_text(encoding="utf-8").splitlines()[1:]:
            p = line.split("\t")
            n = int(p[0])
            out.append(f"{n}\t{t.get(n, p[1])}\t{'read' if n in t else 'guess'}")
        Path(argv[2]).write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
        return 0
    if argv[:1] == ["stats"]:
        from collections import Counter
        dup = {c: k for c, k in Counter(t.values()).items() if k > 1}
        print("cells read", len(t), "max", max(t), "duplicate chars", dup)
        return 0
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
