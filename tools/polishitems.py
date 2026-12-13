"""Open docs/polish.md items with the current English of every id they name, for the polish pass.

    python -X utf8 tools/polishitems.py [--from N] [--count M]
    python -X utf8 tools/polishitems.py tick LEDGER.tsv     # "L<line><TAB>fixed (...)|waived: reason" rows

Prints each open `- [ ]` item (its line number, then the item), then `  id  EN: ...` per named id (ranges like
0269.017-018 and lists like 0322.025 / 0322.026 expand). Fixes go in a work/tl/fix_polish*.tsv for `batches.py fix`;
tick items in docs/polish.md with the file-edit tool."""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ID = re.compile(r"\b(\d{4})\.(\d{3})(?:-(\d{3}))?")


def english():
    out = {}
    for p in (ROOT / "script").rglob("*.json"):
        doc = json.loads(p.read_text(encoding="utf-8"))
        for e in doc.get("entries", []):
            out[e["id"]] = (e.get("speaker", ""), e.get("en", ""))
    return out


def ids(head):
    out = []
    for m in ID.finditer(head):
        a = int(m[2])
        for k in range(a, int(m[3] or a) + 1):
            out.append(f"{m[1]}.{k:03d}")
    return out


def tick(ledger):
    """Tick docs/polish.md items from a ledger: "LINE<TAB>outcome" rows (outcome "fixed (work/tl/...)" or
    "waived: reason"). Only open `- [ ]` lines are touched; a line already ticked is an error."""
    path = ROOT / "docs" / "polish.md"
    lines = path.read_text(encoding="utf-8").split("\n")
    for row in Path(ledger).read_text(encoding="utf-8").splitlines():
        if not row.strip():
            continue
        no, note = row.split("\t")
        i = int(no.lstrip("L")) - 1
        if not lines[i].startswith("- [ ]"):
            raise SystemExit(f"line {no} is not an open item: {lines[i][:60]!r}")
        lines[i] = "- [x]" + lines[i][5:].rstrip() + f" -- {note}"
    path.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(f"{sum(1 for s in lines if s.startswith('- [ ]'))} open")


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    if argv[:1] == ["tick"]:
        return tick(argv[1]) or 0
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--from", dest="start", type=int, default=0, help="skip this many open items")
    ap.add_argument("--count", type=int, default=40)
    a = ap.parse_args(argv)
    en = english()
    lines = (ROOT / "docs" / "polish.md").read_text(encoding="utf-8").splitlines()
    items = [(i + 1, s) for i, s in enumerate(lines) if s.startswith("- [ ]")]
    print(f"{len(items)} open")
    for no, s in items[a.start:a.start + a.count]:
        print(f"L{no} {s[6:]}")
        head = s[6:].split(" - ")[0]
        rev = re.search(r"\(review (r_b\d+)\)\s*$", s)
        if " - " not in s and rev and (ROOT / "work" / "review" / f"{rev[1]}.md").exists():
            # a bare "**ids** (review r_bNNN)" item: its gist / problem / suggestion are in the review file
            rl = (ROOT / "work" / "review" / f"{rev[1]}.md").read_text(encoding="utf-8").splitlines()
            key = head.split(" (review")[0].strip()
            for i, r in enumerate(rl):
                if r.startswith("- ") and key in r:
                    for d in rl[i + 1:i + 5]:
                        if not d.startswith("  "):
                            break
                        print("   ", d.strip())
                    break
        for i in ids(head):
            spk, t = en.get(i, ("", "(no such id)"))
            print(f"  {i} [{spk}] EN: {t!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
