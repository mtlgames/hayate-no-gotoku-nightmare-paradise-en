"""engfont.py: the English glyph set, drawn into the game's font textures, and its advance widths.

The font is 7 TTH styles (data.lba 0005-0011) of 18x18 cells, 784 per 512x512 page; page 2 uses only cells
1568-1796, so cells 1797-2351 are free. English glyphs go there (FIRST + i = CHARS[i]), drawn left-aligned in the cell;
the VWF hook (tools/eboot.py) advances the pen by WIDTHS[cell] instead of the fixed 18 px pitch.

Each style is a 16-entry palette of (grey, alpha) steps: white fill with a dark outline (0005-0007, 0009, 0010) or white
only (0008, 0011). A glyph is rendered 4x oversampled from an OFL font (fonts/, docs/fonts.md) as fill coverage plus
outline coverage, composited (white over black) and mapped to the nearest palette entry, so every style gets glyphs
in its own look.

    python -X utf8 tools/engfont.py sheet OUT.png [TEXT]     # every style: the English set, or TEXT, at 3x
"""
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import tth  # noqa: E402

CELL, PER_ROW, PER_PAGE = 18, 28, 784
FIRST = 2 * PER_PAGE + 229           # 1797: first free cell (page 2 holds 229 JP cells)
LAST = 3 * PER_PAGE - 1              # 2351
STYLES = ["0005", "0006", "0007", "0008", "0009", "0010", "0011"]   # data.lba indices of the font TTHs
EXTRA = "—–é"                        # non-ASCII glyphs the English script may use (not in the JP table)
CHARS = "".join(chr(c) for c in range(0x20, 0x7F)) + EXTRA
# typographic forms -> drawn ASCII (the full-width space stays: an 18 px space that menus align with)
SUBST = {"…": "...", "’": "'", "‘": "'", "“": '"', "”": '"'}
FONT_DIR = ROOT / "fonts"
FACE = {"bold": FONT_DIR / "MPLUSRounded1c-Bold.ttf", "medium": FONT_DIR / "MPLUSRounded1c-Medium.ttf"}
SIZE = 15            # px per em: cap height ~11 px, x-height ~8 px
BASELINE = 13        # baseline row in the cell (caps from row ~3, descenders to 16, outline to 17)
OVER = 4             # oversampling
OUTLINE = 1.0        # outline radius in px (outlined styles)
SPACE = 4            # advance of the space


def table():
    """cell -> character for the English set."""
    assert FIRST + len(CHARS) - 1 <= LAST
    return {FIRST + i: ch for i, ch in enumerate(CHARS)}


def _outlined(pal):
    return any(r < 128 and a > 100 for r, g, b, a in pal)


def _disc(r):
    y, x = np.mgrid[-r:r + 1, -r:r + 1]
    return (x * x + y * y) <= r * r + 0.5


def _dilate(mask, r):
    k = _disc(r)
    out = np.zeros_like(mask)
    h, w = mask.shape
    pad = np.pad(mask, r)
    for dy, dx in zip(*np.nonzero(k)):
        out = np.maximum(out, pad[dy:dy + h, dx:dx + w])
    return out


def _coverage(ch, face, size):
    """-> fill coverage (CELL x CELL floats 0..1) of `ch` with its pen at x=1, and its advance in px."""
    font = ImageFont.truetype(str(face), size * OVER)
    im = Image.new("L", (CELL * OVER, CELL * OVER), 0)
    ImageDraw.Draw(im).text((1 * OVER, BASELINE * OVER), ch, font=font, fill=255, anchor="ls")
    a = np.asarray(im, dtype=np.float32) / 255
    adv = font.getlength(ch) / OVER
    return a, adv


def _down(a):
    return a.reshape(CELL, OVER, CELL, OVER).mean(axis=(1, 3))


def glyph(ch, pal, weight):
    """-> (CELL*CELL palette indices, advance px) for one character in the style whose palette is `pal`."""
    hi, adv = _coverage(ch, FACE[weight], SIZE)
    fill = _down(hi)
    outlined = _outlined(pal)
    if outlined:
        ring = _down(_dilate(hi, int(round(OUTLINE * OVER))))
        alpha = fill + ring * (1 - fill)
        grey = np.divide(fill, alpha, out=np.zeros_like(fill), where=alpha > 0)
    else:
        alpha, grey = fill, np.ones_like(fill)
    # nearest palette entry in premultiplied (grey*alpha, alpha)
    pv = np.array([(r / 255 * a / 255, a / 255) for r, g, b, a in pal], dtype=np.float32)
    want = np.stack([grey * alpha, alpha], axis=-1).reshape(-1, 1, 2)
    idx = np.argmin(((want - pv[None]) ** 2).sum(-1), axis=1).astype(np.uint8)
    if ch == " ":
        return bytes(CELL * CELL), SPACE
    ink = np.nonzero(alpha.max(axis=0) > 0.15)[0]
    right = int(ink.max()) + 1 if len(ink) else 0
    # pen advance: the font's advance (from x=1), at least the ink's right edge minus the outline overlap
    step = max(int(round(1 + adv)), right - (1 if outlined else 0))
    assert right <= CELL, (ch, right)
    return bytes(idx), step


_DARK = [(0, 0, 0, 0)] + [(255 * k // 15, 255 * k // 15, 255 * k // 15, 255) for k in range(1, 16)] + [(0, 0, 0, 255)]


def widths():
    """{cell: advance px} of the English set: the table the VWF hook gets (bold outlined styles; apply() returns the
    same numbers from the real palettes)."""
    return {cell: glyph(ch, _DARK, "bold")[1] for cell, ch in table().items()}


def char_widths():
    """{char: advance px}, SUBST forms included (for the pixel lint)."""
    wc = widths()
    w = {ch: wc[cell] for cell, ch in table().items()}
    for k, v in SUBST.items():
        w[k] = sum(w[c] for c in v)
    w["　"] = 18
    return w


def weight_of(style):
    """The 2 white-only styles are thin; the outlined ones bold."""
    return "medium" if style in ("0008", "0011") else "bold"


def draw(tth_bytes, style):
    """-> (new TTH bytes with the English set drawn in page 2, {cell: advance px})."""
    d = bytearray(tth_bytes)
    ents, base, _ = tth.parse(d)
    hsh, off, fmt, w, h = ents[2]
    assert tth.BPP[fmt] == 4 and (w, h) == (512, 512)
    pal_len, pix_len = tth.image_span(fmt, w, h)
    p = base + off
    pal = [tuple(d[p + 4 * i:p + 4 * i + 4]) for i in range(16)]
    raw = tth.unswizzle(bytes(d[p + pal_len:p + pal_len + pix_len]), w, h, 4)
    idx = bytearray(w * h)
    idx[0::2] = bytes(b & 15 for b in raw)
    idx[1::2] = bytes(b >> 4 for b in raw)
    widths = {}
    for cell, ch in table().items():
        g, adv = glyph(ch, pal, weight_of(style))
        c = cell % PER_PAGE
        x0, y0 = (c % PER_ROW) * CELL, (c // PER_ROW) * CELL
        for y in range(CELL):
            row = (y0 + y) * w + x0
            assert not any(idx[row:row + CELL]), f"cell {cell} not free"
            idx[row:row + CELL] = g[y * CELL:(y + 1) * CELL]
        widths[cell] = adv
    lin = bytes(idx[i] | idx[i + 1] << 4 for i in range(0, len(idx), 2))
    d[p + pal_len:p + pal_len + pix_len] = tth.swizzle(lin, w, h, 4)
    return bytes(d), widths


def apply(data):
    """Draw the English set into every font style of data.lba (list of file bytes, edited in place).
    -> {cell: advance} (the bold styles' widths: every style shares one width table)."""
    widths = None
    for s in STYLES:
        data[int(s)], wd = draw(data[int(s)], s)
        if weight_of(s) == "bold":
            widths = widths or wd
    return widths


def sheet(out, text=None, scale=3):
    src = ROOT / "work" / "lba" / "data"
    text = text or CHARS
    enc = {ch: c for c, ch in table().items()}
    rows = []
    for s in STYLES:
        new, widths = draw((src / f"{s}.TTH").read_bytes(), s)
        img = tth.decode(new)[2]
        page = Image.new("RGBA", (512, 512))
        page.putdata([img[4][i] for i in img[5]])
        x, line = 2, Image.new("RGBA", (len(text) * CELL + 4, CELL + 4), (40, 90, 160, 255))
        for ch in text:
            ch = SUBST.get(ch, ch)
            for c in ch:
                cell = enc[c] % PER_PAGE
                g = page.crop(((cell % PER_ROW) * CELL, (cell // PER_ROW) * CELL,
                               (cell % PER_ROW) * CELL + CELL, (cell // PER_ROW) * CELL + CELL))
                line.alpha_composite(g, (x, 2))
                x += widths[enc[c]]
        rows.append(line.crop((0, 0, x + 2, CELL + 4)))
    W = max(r.width for r in rows)
    out_im = Image.new("RGBA", (W, len(rows) * (CELL + 4)), (40, 90, 160, 255))
    for i, r in enumerate(rows):
        out_im.paste(r, (0, i * (CELL + 4)))
    out_im = out_im.resize((out_im.width * scale, out_im.height * scale), Image.NEAREST)
    out_im.save(out)
    print(out, out_im.size)


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "sheet":
        sheet(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    else:
        print(__doc__)
