"""font.py: the game's dialogue fonts (data.lba 0005-0011.TTH; 0012 = copy of 0005 page 0).

Each font is 3 swizzled 4bpp 512x512 pages, 18x18 px cells, 28 per row, 28 rows (784 per page); pages 0-2 hold
783 + 784 + 229 glyphs. Text code 0x8000|n draws glyph n: page n // 784, cell n % 784 (cell 0 = blank).

    python -X utf8 tools/font.py sheet OUT.png [--from N --to M] [--font 0005]   # labelled cell sheet
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import tth  # noqa: E402

CELL, PER_ROW, PER_PAGE = 18, 28, 784
FONT_FILES = ["0005", "0006", "0007", "0008", "0009", "0010", "0011"]


def load(font="0005", lba_dir=ROOT / "work" / "lba" / "data"):
    return tth.decode((Path(lba_dir) / f"{font}.TTH").read_bytes(), True)


def glyph(pages, n):
    """-> 18x18 list of rows of palette indices."""
    page = pages[n // PER_PAGE]
    c = n % PER_PAGE
    x0, y0 = (c % PER_ROW) * CELL, (c // PER_ROW) * CELL
    w, idx = page[2], page[5]
    return [list(idx[(y0 + y) * w + x0:(y0 + y) * w + x0 + CELL]) for y in range(CELL)]


def count(pages):
    return PER_PAGE * (len(pages) - 1) + 229


def render(pages, codes, scale=2, cols=40):
    """codes: list of glyph numbers (None = line break) -> PIL image, white-on-dark."""
    from PIL import Image
    lines, cur = [], []
    for c in codes:
        if c is None or len(cur) >= cols:
            lines.append(cur)
            cur = []
            if c is None:
                continue
        cur.append(c)
    lines.append(cur)
    W = max(1, max(len(l) for l in lines)) * CELL
    im = Image.new("L", (W, len(lines) * CELL), 32)
    px = im.load()
    for ly, l in enumerate(lines):
        for lx, n in enumerate(l):
            g = glyph(pages, n)
            for y in range(CELL):
                for x in range(CELL):
                    v = g[y][x]
                    if v:
                        px[lx * CELL + x, ly * CELL + y] = min(255, 32 + v * 15)
    return im.resize((im.width * scale, im.height * scale), Image.NEAREST)


def sheet(pages, lo, hi, out, per_row=16, scale=3):
    """Labelled sheet: each cell drawn at `scale` with its number above it."""
    from PIL import Image, ImageDraw
    n = hi - lo
    rows = (n + per_row - 1) // per_row
    cw, ch = CELL * scale + 8, CELL * scale + 14
    im = Image.new("L", (per_row * cw, rows * ch), 255)
    dr = ImageDraw.Draw(im)
    for i in range(n):
        k = lo + i
        x0, y0 = (i % per_row) * cw, (i // per_row) * ch
        dr.text((x0 + 2, y0), str(k), fill=0)
        g = glyph(pages, k)
        for y in range(CELL):
            for x in range(CELL):
                v = g[y][x]
                if v:
                    dr.rectangle([x0 + 4 + x * scale, y0 + 12 + y * scale,
                                  x0 + 4 + x * scale + scale - 1, y0 + 12 + y * scale + scale - 1],
                                 fill=max(0, 255 - v * 17))
    im.save(out)


def main(argv):
    if argv[:1] == ["sheet"] and len(argv) >= 2:
        def opt(name, default):
            return argv[argv.index(name) + 1] if name in argv else default
        pages = load(opt("--font", "0005"))
        sheet(pages, int(opt("--from", 0)), int(opt("--to", count(pages))), argv[1])
        return 0
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
