"""cellsheet.py: font cells beside their current reading, for checking the table by eye.

    python -X utf8 tools/cellsheet.py TABLE.tsv OUT.png FROM TO [--per-row 20]

TABLE.tsv: n<TAB>char (header line allowed). Each cell: index, the game glyph (x3) and the reading drawn in Yu Gothic.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import font  # noqa: E402


def read_table(path):
    t = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        p = line.split("\t")
        if p and p[0].isdigit():
            t[int(p[0])] = p[1] if len(p) > 1 else ""
    return t


def main(argv):
    per_row = 20
    if "--per-row" in argv:
        i = argv.index("--per-row")
        per_row = int(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    if len(argv) != 4:
        print(__doc__)
        return 1
    table, out, lo, hi = read_table(argv[0]), argv[1], int(argv[2]), int(argv[3])
    pages = font.load()
    hi = min(hi, font.count(pages))
    S = 3
    cw, ch = font.CELL * S + 44, font.CELL * S + 14
    rows = (hi - lo + per_row - 1) // per_row
    im = Image.new("L", (per_row * cw, rows * ch), 255)
    dr = ImageDraw.Draw(im)
    jf = ImageFont.truetype("C:/Windows/Fonts/YuGothM.ttc", 36)
    small = ImageFont.truetype("C:/Windows/Fonts/YuGothM.ttc", 11)
    for k in range(lo, hi):
        i = k - lo
        x0, y0 = (i % per_row) * cw, (i // per_row) * ch
        dr.text((x0 + 2, y0), str(k), fill=0, font=small)
        g = font.glyph(pages, k)
        for y in range(font.CELL):
            for x in range(font.CELL):
                v = g[y][x]
                if v:
                    dr.rectangle([x0 + 2 + x * S, y0 + 13 + y * S, x0 + 2 + x * S + S - 1, y0 + 13 + y * S + S - 1],
                                 fill=max(0, 255 - v * 17))
        dr.text((x0 + font.CELL * S + 4, y0 + 14), table.get(k, "?"), fill=0, font=jf)
        dr.line([x0 + cw - 1, y0, x0 + cw - 1, y0 + ch], fill=180)
        dr.line([x0, y0 + ch - 1, x0 + cw, y0 + ch - 1], fill=180)
    im.save(out)
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
