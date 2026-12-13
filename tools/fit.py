"""fit.py: text groups (which box each entry is drawn in) and the pixel lint for the VWF boxes.

Every script/ entry belongs to one group; docs/boxes.tsv has one row per group (format: the skill's boxes.py). For
`px` rows the budget is: line_max = px per line, note `lines=N` (lines per box) and `glyphs=N` (sprites per message:
the dialogue window's glyph pool, tools/eboot.py POOL; a space is a glyph too); note `wordwrap`: the box breaks lines
at word ends by itself (word_wrap), line_max is its wrap width. A string drawn in more than one box is checked and
exported once per box (ALSO). Widths: tools/engfont.py.

    python -X utf8 tools/fit.py export [OUT.tsv] [--marker]  # id, group, jp, en (default work/text.tsv) for boxes.py
    python -X utf8 tools/fit.py check                        # every non-empty en against its group's px budget
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import engfont  # noqa: E402

SCRIPT = ROOT / "script"
BOXES = ROOT / "docs" / "boxes.tsv"
ITEM_TABLES = {f"d{n:04d}-0" for n in range(50, 57)}
ITEM_PARTS = [(0, "item_name"), (31, "item_desc"), (62, "kw_name"), (108, "kw_desc")]   # first index of each part
# tables that hold two kinds of string (index ranges found with the marker build, docs/boxes.tsv notes)
SPLIT = {
    "d0022-8": [(0, "pause_list"), (9, "help")],                                  # pause menu rows, help ticker
    "d0043-3": [(0, "opt_label"), (7, "help"), (16, "opt_value")],                # options screen
    "cmn5": [(0, "unused"), (1, "bar"), (5, "notice"), (8, "empty_list"), (10, "book_list"), (16, "room")],
    **{f"d0061-{n}": [(0, "char_label"), (1, "anime_list")] for n in range(2, 9)},    # name on the banner, rows
}
# whole tables that share a box with others (same object, same budget)
SAME = {
    "d0003-8": "help", "d0057-3": "help", "d0058-12": "help", "d0059-4": "help", "d0061-9": "help",
    "d0062-2": "help",
    "d0058-13": "bar", "d0059-3": "bar", "d0061-10": "bar",
    **{f"d0058-{n}": "sound_list" for n in range(3, 11)},
    "d0058-11": "char_label", "d0059-5": "story_title",
}


# groups drawn in more boxes than their own: the string is exported and linted once more per extra box (id#2, ..)
ALSO = {
    "item_name": ["fa_name", "get_name"], "kw_name": ["fa_name", "get_name"],   # FA answer panel, obtained banner
    "item_desc": ["fa_desc"], "kw_desc": ["fa_desc"],                         # FA answer panel (word wrap)
}


def groups(rel, i, e):
    """-> every group (box) the entry is drawn in, its own first."""
    g = group(rel, i, e)
    return [g] + ALSO.get(g, [])


def group(rel, i, e):
    if rel.startswith("sce/"):
        return e["form"]                      # msg (dialogue window) or place
    name = rel[4:-5]
    if name in ITEM_TABLES:
        return [g for k, g in ITEM_PARTS if i >= k][-1]
    parts = [g for lo, g in SPLIT.get(name, []) if i >= lo]
    return parts[-1] if parts else SAME.get(name, f"tab.{name}")


def entries():
    """-> [(rel, index, entry)] over script/ (sce, tab; EBOOT and SFO are not drawn by the game font)."""
    out = []
    for p in sorted(SCRIPT.rglob("*.json")):
        rel = p.relative_to(SCRIPT).as_posix()
        if not (rel.startswith("sce/") or rel.startswith("tab/")):
            continue
        for i, e in enumerate(json.loads(p.read_text(encoding="utf-8"))["entries"]):
            out.append((rel, i, e))
    return out


def read_boxes(path=BOXES):
    rows = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        f = line.split("\t")
        note = f[4] if len(f) > 4 else ""
        kv = dict(re.findall(r"(\w+)=(\d+)", note))
        rows[f[0]] = {"wrap": f[1], "line_max": f[2], "shot": f[3], "note": note,
                      "lines": int(kv["lines"]) if "lines" in kv else None,
                      "rest": int(kv["rest"]) if "rest" in kv else None,
                      "glyphs": int(kv["glyphs"]) if "glyphs" in kv else None}
    return rows


def measure(text, widths):
    """-> (px of each line, glyph count). A character with no English width counts as a JP cell (18 px)."""
    for k, v in engfont.SUBST.items():
        text = text.replace(k, v)
    lines = text.split("\n")
    return [sum(widths.get(c, 18) for c in ln) for ln in lines], sum(len(ln) for ln in lines)


def word_wrap(text, widths, wrap):
    """-> (px of each line, glyph count) as the R1 word-wrap hook (tools/eboot.py) lays TEXT out in a WRAP px box:
    a word moves to the next line when (pen - line start) + its width passes WRAP; the space before it stays on the
    line it ends (invisible). A word wider than the box breaks inside, glyph by glyph."""
    for k, v in engfont.SUBST.items():
        text = text.replace(k, v)
    out = []
    for para in text.split("\n"):
        pen = 0
        for k, word in enumerate(para.split(" ")):
            if k:
                pen += widths.get(" ", 18)
            if pen and pen + sum(widths.get(c, 18) for c in word) > wrap:
                out.append(pen)
                pen = 0
            for c in word:
                if pen and pen + widths.get(c, 18) > wrap:
                    out.append(pen)
                    pen = 0
                pen += widths.get(c, 18)
        out.append(pen)
    return out, len(text.replace("\n", ""))


def bar_labels(s):
    """Button-bar string -> [(full-width spaces before, label)]: the bar pads with 　 (16 px, the icon slots)."""
    return [(len(pad), lab) for pad, lab in re.findall(r"(　*)([^　]+)", s)]


# a bar icon (~14 px) sits at the right end of its 32 px 　　 pad, just before its label: a label may run into the
# empty start of the next pad (work/qa/barzoom.png, from work/qa/stress/extras_sound_bgm/final.png)
BAR_SLACK = 12
LAST_SLACK = 8   # JP 戻る ends at x 471 in extras_sound (work/qa/warp_jp/extras_sound/final.png)
BAR_LEAD = 3     # px between a bar icon and its English label (bar_pad)
# bars no probed scene draws (textprobe over the 27 menu scenes, work/qa/probe_en): cmn5.004 Pick/Play/Back ends
# 11 px past 戻る, which would cut 3 px of "k" if it is drawn at x 45 like cmn5.001; docs/status.md
BAR_UNSEEN = {"cmn5.004"}


def bar_problems(e, g, widths):
    """Button bars (note `bar`): icons are drawn at fixed x, the labels between them by 　 padding. English keeps the
    JP structure (same 　 runs) and each label fits its JP label's width (16 px a JP cell); the build pads it."""
    jp, en = bar_labels(e["jp"]), bar_labels(e["en"])
    if [p for p, _ in jp] != [p for p, _ in en]:
        return [f"{e['id']} ({g}): button bar needs the JP 　 runs {[p for p, _ in jp]}, has {[p for p, _ in en]}"]
    out = []
    padded = bar_labels(bar_pad(e["jp"], e["en"], widths))
    end = sum(16 * p + measure(t, widths)[0][0] for p, t in padded) - sum(16 * (p + len(j)) for p, j in jp)
    if end > LAST_SLACK and e["id"] not in BAR_UNSEEN:     # no icon after the last label, but the extras bars end ~9 px from the screen edge
        out.append(f"{e['id']} ({g}): the bar ends {end} px past the JP one (screen edge: {LAST_SLACK})")
    for k, ((_, j), (_, t)) in enumerate(zip(jp, en)):
        px = measure(t, widths)[0][0]
        if k == len(jp) - 1:
            continue
        if px > 16 * len(j) + BAR_SLACK:
            out.append(f"{e['id']} ({g}): label {t!r} is {px} px, slot {16 * len(j)} ({j})")
    return out


def bar_ids(boxes=None):
    """{entry id: glyph cap} of the button-bar strings (a group whose boxes.tsv note has `bar`)."""
    boxes = boxes or read_boxes()
    out = {}
    for rel, i, e in entries():
        for g in groups(rel, i, e):
            b = boxes.get(g)
            if b and "bar" in tags(b):
                out[e["id"]] = int(b["glyphs"] or 0)
    return out


def bar_pad(jp, en, widths):
    """The build's bar layout: each English label but the last gets padding to its JP label's width (16 px a JP
    cell; ASCII spaces, then 　 for whole 16 px), so the labels after it stay next to their icons (the icons are drawn
    at fixed x; VWF would pull them left).
    A label wider than its slot gets none (bar_problems allows BAR_SLACK). en unchanged if its 　 runs differ."""
    j, t = bar_labels(jp), bar_labels(en)
    if [p for p, _ in j] != [p for p, _ in t]:
        return en
    # pad against the running pen: a label wider than its slot (Pick 34 px > 選択 32) is paid back by the next pads,
    # so every label starts at its JP label's x (the extras bars ran 7 px right and cut "Back" at the screen edge),
    # plus BAR_LEAD: JP glyphs have ~3 px of bearing in their cells, the English ones none, so "Change" touched its
    # R icon (visual QA, extras_sound_bgm); not the last label (LAST_SLACK, the screen edge). A first label right at
    # the string start (an icon before it) gets a space.
    out, jp_x, en_x = [], 0, 0
    for k, ((p, jl), (_, tl)) in enumerate(zip(j, t)):
        if k == 0 and p == 0 and tl:
            tl = " " + tl
        jp_x, en_x = jp_x + 16 * p, en_x + 16 * p
        en_x += measure(tl, widths)[0][0]
        jp_x += 16 * len(jl)
        if k < len(j) - 1:
            lead = BAR_LEAD if k + 1 < len(j) - 1 else 0     # the last label keeps its JP x: screen edge
            gap = max(0, jp_x + lead - en_x)
            n_sp = round(gap % 16 / widths[" "])
            tl += " " * n_sp + "　" * (gap // 16)   # 　: 16 px in one glyph (bar glyph cap)
            en_x += n_sp * widths[" "] + 16 * (gap // 16)
        out.append("　" * p + tl)
    return "".join(out) + en[len(en.rstrip("　")):]


def problems(boxes=None):
    boxes = boxes or read_boxes()
    widths = {ch: w for ch, w in engfont.char_widths().items()}
    out = []
    for rel, i, e in entries():
        en = e.get("en") or ""
        if en:
            for g in groups(rel, i, e):
                out += box_problems(e, en, g, boxes.get(g), widths)
    return out


def tags(b):
    """The words of a boxes.tsv note, punctuation stripped ("wordwrap:" is the tag wordwrap)."""
    return set(re.findall(r"[A-Za-z_]+", b["note"]))


def line_limit(b, k):
    """px budget of line k (0-based) in box b: line_max for line 1, `rest=N` (if set) for the lines after it."""
    return b["rest"] if k and b.get("rest") else int(b["line_max"])


def box_problems(e, en, g, b, widths):
    out = []
    if b is None:
        return [f"{e['id']}: group {g} has no row in {BOXES.name}"]
    if b["wrap"] != "px":
        return []
    if "bar" in tags(b):
        return bar_problems(e, g, widths)
    lim = int(b["line_max"])
    if "wordwrap" in tags(b):       # the box breaks lines by itself, at word ends (tools/eboot.py)
        px, n = word_wrap(en.rstrip("\n"), widths, lim)
        out += [f"{e['id']} ({g}): word {w!r} is wider than the box ({lim} px)" for w in en.split()
                if measure(w, widths)[0][0] > lim]
    else:
        px, n = measure(en.rstrip("\n"), widths)
        for k, w in enumerate(px):
            cap = line_limit(b, k)
            if w > cap:
                out.append(f"{e['id']} ({g}): line {k + 1} is {w} px, box {cap}")
    if b["lines"] and len(px) > b["lines"]:
        out.append(f"{e['id']} ({g}): {len(px)} lines, box {b['lines']}")
    if b["glyphs"] and n > b["glyphs"]:
        out.append(f"{e['id']} ({g}): {n} glyphs, window pool {b['glyphs']}")
    return out


def export(out, marker=False):
    rows = []
    pick = None
    if marker:
        import marker as marker_mod
        import text
        pick = marker_mod.pick_factory(engfont.widths(), text.Codec(lang="en").enc)
    for rel, i, e in entries():
        if not e["jp"].strip("\n　") or group(rel, i, e) == "unused":    # cmn5.000: a debug test string
            continue
        en = (pick(e) if pick else e.get("en")) or ""
        for k, g in enumerate(groups(rel, i, e)):     # one row per box (boxes.py: id#2 for the second box)
            rows.append([e["id"] + (f"#{k + 1}" if k else ""), g, e["jp"].replace("\n", "\\n"),
                         en.replace("\n", "\\n")])
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="") as f:
        for r in rows:    # plain TSV, no quoting (csv's QUOTE_NONE refuses a '"' in a field on Python 3.12+)
            assert all("\t" not in x and "\n" not in x for x in r)
            f.write("\t".join(r) + "\n")
    names = sorted({r[1] for r in rows})
    print(f"{out}: {len(rows)} strings, {len(names)} groups: {' '.join(names)}")


def main(argv):
    if argv[:1] == ["export"]:
        rest = [a for a in argv[1:] if not a.startswith("--")]
        export(Path(rest[0]) if rest else ROOT / "work" / "text.tsv", "--marker" in argv)
        return 0
    if argv[:1] == ["check"]:
        probs = problems()
        for p in probs:
            print(p)
        print(f"{len(probs)} problems")
        return 1 if probs else 0
    print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
