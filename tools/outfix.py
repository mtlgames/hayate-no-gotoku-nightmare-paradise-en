"""outfix.py: replace rows of translator out files (work/tl/bNNN.out.tsv) before merge, by id.

    python -X utf8 tools/outfix.py FIX.tsv      # FIX.tsv: id<TAB>English rows; each id is replaced in the out file
                                               # that holds it; exit 1 if an id is in no out file
Merged English is fixed with `batches.py fix` instead; this is for batches that don't pass check yet.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main(argv):
    if len(argv) != 1:
        sys.exit(__doc__)
    fix = {}
    for line in Path(argv[0]).read_text(encoding="utf-8").splitlines():
        if line.strip():
            i, en = line.split("\t", 1)
            fix[i] = en
    left = dict(fix)
    for p in sorted((ROOT / "work/tl").glob("b[0-9][0-9][0-9].out.tsv")):
        rows = p.read_text(encoding="utf-8").splitlines()
        new = [f"{r.split(chr(9), 1)[0]}\t{fix[r.split(chr(9), 1)[0]]}" if r.split("\t", 1)[0] in fix else r for r in rows]
        if new != rows:
            p.write_text("\n".join(new) + "\n", encoding="utf-8", newline="\n")
            hit = [r.split("\t", 1)[0] for r in rows if r.split("\t", 1)[0] in fix]
            print(f"{p.name}: {len(hit)} rows")
            for i in hit:
                left.pop(i, None)
    for i in left:
        print(f"{i}: in no out file")
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
