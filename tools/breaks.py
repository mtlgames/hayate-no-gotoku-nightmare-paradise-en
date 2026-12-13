"""breaks.py: line-break quality for dialogue (box msg, pre-wrapped). Visual QA flags breaks that strand a word.

    python -X utf8 tools/breaks.py check [--early]  # entries whose breaks are weak (one line each)
    python -X utf8 tools/breaks.py fix OUT.tsv      # id<TAB>re-broken English for them (batches.py fix OUT.tsv)

A weak break: a line ends on a word that leans on the next one ("I", "a", "the", "of", "kind", "All", "What", ...),
splits two capitalised words (a name: "West / Tower"), splits "didn't / ya", or puts a new sentence's first word at a
line end ("then! Time / to"). The re-breaker tries every break set within the box (line 1 line_max, lines 2+ `rest`,
docs/boxes.tsv; at most `lines`) and keeps the cheapest: penalties for weak breaks, bonus for breaking after
sentence ends and commas, then raggedness; it never adds a line beyond the current count unless the text needs it.
"""
import itertools
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import fit  # noqa: E402

# Words that lean on the next one hard enough that the visual-QA reviewers flag a line ending on them. Kept short on
# purpose: prepositions and conjunctions at a line end are ordinary English and were not flagged.
WEAK = {"i", "a", "an", "the", "my", "your", "kind", "sort", "no", "all", "oh", "i'm", "i'll", "i've", "i'd",
        "mr.", "ms.", "mrs.", "dr."}
TITLES = {"mr.", "ms.", "mrs.", "dr.", "st."}
STUB = 6  # batches.STUB
END = re.compile(r"[.!?…~♪)」』]+[\"']?$")


def toks(word):
    return re.sub(r"^[\"'(「『\-–—]+|[\"',;:)」』]+$", "", word).lower()


def break_cost(prev, nxt):
    """Penalty for a break between word prev (ends a line) and nxt (starts the next)."""
    p = toks(prev)
    if p in TITLES:
        return 80                                  # "Ms. / Katsura": a title is not a sentence end
    if END.search(prev):
        return -40                                 # after a sentence end: best
    if prev.endswith((",", ";", ":", "—", "--")):
        return -15
    if p.startswith("...") or prev.endswith("..."):
        return -10
    cost = 0
    if p in WEAK or p.lstrip(".") in WEAK:
        cost += 60
    if prev[:1].isupper() and nxt[:1].isupper() and not END.search(prev) and toks(prev) not in WEAK:
        cost += 50                                 # a capitalised name pair
    if toks(nxt) in ("ya?", "ya", "you?", "it?", "one", "of"):
        cost += 30
    return cost


def early(a, b, k, box, widths):
    """Line k (text a) breaks mid-clause although the next line's first word would still fit on it."""
    if not a.split() or not b.split() or re.search(r"[.!?…~♪,;:—\-)\"'」』]$", a.rstrip()):
        return False
    return fit.measure(f"{a} {b.split()[0]}", widths)[0][0] <= fit.line_limit(box, k)


def weak_breaks(en, box=None, widths=None):
    lines = en.split("\n")
    out = []
    for k, (a, b) in enumerate(zip(lines, lines[1:])):
        if a.split() and b.split():
            c = break_cost(a.split()[-1], b.split()[0])
            if c > 0:
                out.append(f"{a.split()[-1]} / {b.split()[0]}")
            elif box and early(a, b, k, box, widths):
                out.append(f"{a.split()[-1]} / {b.split()[0]} (fits)")
    # a sentence's first word stranded at a line end: "then! Time / to"
    for a in lines[:-1]:
        w = a.split()
        if len(w) >= 2 and END.search(w[-2]) and not END.search(w[-1]):
            out.append(f"{w[-2]} {w[-1]} /")
    for a, b in zip(lines, lines[1:]):
        if stranded_end(a, b):
            out.append(f"/ {b.split()[0]} (sentence end)")
    if orphan(lines):
        out.append(f"/ {lines[-1].strip()} (one-word last line)")
    return out


def stranded_end(a, b):
    """A sentence's last word pushed to the start of the next line: "I beg / ye. Forever..." (round-3 visual QA)."""
    wa, wb = a.split(), b.split()
    return (len(wa) >= 1 and len(wb) >= 2 and END.search(wb[0]) and toks(wb[0]) not in TITLES
            and not END.search(wa[-1]) and not wa[-1].endswith((",", ";", ":", "—", "--")))


def orphan(lines):
    """One word alone on the last line under a fuller line: "...of the whole tennis / court..."."""
    return len(lines) >= 2 and len(lines[-1].split()) == 1 and len(lines[-2].split()) >= 3


def rebreak(en, box, widths):
    words = en.replace("\n", " ").split(" ")
    n = len(words)
    cur_lines = en.count("\n") + 1
    maxl = box["lines"] or 3
    best = None
    for k in range(1, maxl + 1):
        if k > max(cur_lines, 1) and best is not None:
            break
        for cuts in itertools.combinations(range(1, n), k - 1):
            bounds = (0,) + cuts + (n,)
            rows = [" ".join(words[bounds[i]:bounds[i + 1]]) for i in range(k)]
            px = [fit.measure(r, widths)[0][0] for r in rows]
            if any(p > fit.line_limit(box, i) for i, p in enumerate(px)):
                continue
            last = rows[-1].strip()                # batches.py stub(): an orphaned short last line
            if k > 1 and len(last) < STUB and last[:1].islower() and rows[-2].rstrip()[-1:] not in ".!?…‼:":
                continue
            cost = sum(break_cost(words[c - 1], words[c]) for c in cuts)
            cost += sum(((fit.line_limit(box, i) - p) / 40) ** 2 for i, p in enumerate(px[:-1])) * 0.5
            cost += 25 * (k - 1)
            for i in range(k - 1):                 # a sentence's first word stranded at a line end
                w = rows[i].split()
                if len(w) >= 2 and END.search(w[-2]) and not END.search(w[-1]):
                    cost += 60
                if early(rows[i], rows[i + 1], i, box, widths):
                    cost += 30
                if stranded_end(rows[i], rows[i + 1]):
                    cost += 70
            if orphan(rows):
                cost += 55
            if k > 1:                              # a one-word line anywhere ("me, / whenever...", "Hayate, / ...")
                cost += 55 * sum(len(r.split()) == 1 for r in rows[:-1])
            if best is None or cost < best[0]:
                best = (cost, "\n".join(rows))
    return best[1] if best else None


def entries():
    for f in sorted((ROOT / "script/sce").glob("*.json")):
        for e in json.loads(f.read_text(encoding="utf-8"))["entries"]:
            if e.get("form") == "msg" and e.get("en") and "\n" in e["en"]:
                yield e


def main(argv):
    if not argv or argv[0] not in ("check", "fix"):
        print(__doc__)
        return 2
    box, widths = fit.read_boxes()["msg"], fit.engfont.char_widths()
    rows, bad = [], 0
    for e in entries():
        # "(fits)" breaks (a clause line the next word would still fit on) only with --early: most mirror the JP
        # layout and read fine; re-breaking all 4,000 made lines worse. Hand-fix the ones visual QA flags.
        early_on = "--early" in argv
        w = weak_breaks(e["en"], box if early_on else None, widths)
        if not w:
            continue
        bad += 1
        if argv[0] == "check":
            print(f"{e['id']}\t{'; '.join(w)}")
            continue
        new = rebreak(e["en"], box, widths)
        if new and new != e["en"] and len(weak_breaks(new)) < len(w):
            rows.append((e["id"], new))
    if argv[0] == "fix":
        Path(argv[1]).write_text("".join(f"{i}\t{t}".replace("\n", "\\n") + "\n" for i, t in rows),
                                 encoding="utf-8", newline="\n")
        print(f"{bad} entries with weak breaks, {len(rows)} re-broken -> {argv[1]}")
    else:
        print(f"{bad} entries with weak breaks")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
