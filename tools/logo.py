"""logo.py: the English title logo (D5), drawn with Lilita One (fonts/, OFL, docs/fonts.md).

"Hayate the / Combat Butler!!" in the JP logo's pink with a white rim and a deep-magenta edge, "Nightmare Paradise"
in the pastel letter colours of ナイトメアパラダイス with a white rim and a navy edge. gfx.py `art` specs ask ART for
an RGBA picture of a given size and composite it into a texture (palette-mapped there).

    python -X utf8 tools/logo.py [--out work/gfx/logo.png]     # the full logo at 2x, on grey
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONT = ROOT / "fonts" / "LilitaOne-Regular.ttf"
OVER = 4

PINK = ((255, 110, 170), (225, 20, 95))          # fill gradient, top -> bottom
PINK_EDGE = [((110, 10, 60), 5), ((255, 255, 255), 3)]
PASTEL = [(70, 200, 240), (90, 150, 240), (150, 120, 235), (200, 120, 230), (245, 120, 190), (250, 140, 160),
          (250, 170, 120), (250, 200, 110), (240, 215, 120)]
NAVY_EDGE = [((40, 40, 120), 5), ((255, 255, 255), 3)]
WHITE = ((255, 255, 255), (255, 255, 255))


def _fill_holes(m):
    """Rim masks fill the letters' counters (else an outer rim shows as a dark dot inside a small 'e')."""
    b = m.point(lambda v: 255 if v > 0 else 0)
    ImageDraw.floodfill(b, (0, 0), 128)
    holes = b.point(lambda v: 255 if v == 0 else 0)
    return Image.fromarray(np.maximum(np.asarray(m), np.asarray(holes)))


def styled(text, px, fill=PINK, edge=PINK_EDGE, shear=0.12, track=0, flat=None, crop="xy"):
    """-> RGBA image (tight) of text: outer edges first (colour, stroke px at 1x), then the fill (a top->bottom
    gradient pair, or a list of colours one per letter); `flat` = one colour for everything (silhouettes).
    crop "x": tight sideways only, a fixed line band vertically (pieces of one word keep one letter size)."""
    font = ImageFont.truetype(str(FONT), px * OVER)
    pad = (max((s for _, s in edge), default=0) + 2) * OVER
    width = int(sum(font.getlength(c) + track * OVER for c in text)) + 2 * pad
    height = int(px * OVER * 1.4) + 2 * pad
    out = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    for colour, stroke in edge:
        m = Image.new("L", out.size, 0)
        x = pad
        for c in text:
            ImageDraw.Draw(m).text((x, pad), c, font=font, fill=255, stroke_width=stroke * OVER, stroke_fill=255)
            x += font.getlength(c) + track * OVER
        out.paste(Image.new("RGBA", out.size, flat or colour), (0, 0), _fill_holes(m))
    m = Image.new("L", out.size, 0)
    cols = Image.new("RGBA", out.size, (0, 0, 0, 0))
    x, k = pad, 0
    for c in text:
        one = Image.new("L", out.size, 0)
        ImageDraw.Draw(one).text((x, pad), c, font=font, fill=255)
        col = flat or (fill[k % len(fill)] if isinstance(fill, list) else None)   # None: gradient below
        if col is not None:
            cols.paste(Image.new("RGBA", out.size, tuple(col)), (0, 0), one)
        m.paste(255, (0, 0), one)
        if c != " ":
            k += 1
        x += font.getlength(c) + track * OVER
    if isinstance(fill, tuple) and not flat:      # vertical gradient over the text's ink rows
        ys = np.nonzero(np.asarray(m).any(1))[0]
        t = np.clip((np.arange(height) - ys[0]) / max(1, ys[-1] - ys[0]), 0, 1)[:, None]
        g = (np.array(fill[0])[None] * (1 - t) + np.array(fill[1])[None] * t).astype(np.uint8)
        grad = np.concatenate([np.repeat(g[:, None, :], width, 1), np.full((height, width, 1), 255, np.uint8)], 2)
        cols = Image.fromarray(grad, "RGBA")
    out.paste(cols, (0, 0), m)
    if shear:
        out = out.transform((out.width + int(shear * height), height), Image.AFFINE,
                            (1, shear, -shear * height, 0, 1, 0), Image.BICUBIC)
    l, t, r, b = out.getbbox()
    out = out.crop((l, t, r, b) if crop == "xy" else (l, pad + int(0.15 * px * OVER), r, pad + int(1.25 * px * OVER)))
    return out.resize((max(1, out.width // OVER), max(1, out.height // OVER)), Image.LANCZOS)


def fit(im, w, h, align="center"):
    """Scale im to fit w x h (aspect kept) and place it on a clear w x h canvas."""
    s = min(w / im.width, h / im.height)
    im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    x = {"center": (w - im.width) // 2, "left": 0, "right": w - im.width}[align]
    out.alpha_composite(im, (x, (h - im.height) // 2))
    return out


def stack(*rows, gap=0):
    """rows = (image, x offset fraction of the widest) -> one image, rows top to bottom (gap may be negative)."""
    w = max(int(r.width + f * max(i.width for i, _ in rows)) for r, f in rows)
    h = sum(r.height for r, _ in rows) + gap * (len(rows) - 1)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    y = 0
    for r, f in rows:
        out.alpha_composite(r, (int(f * max(i.width for i, _ in rows)), max(0, y)))
        y += r.height + gap
    return out


def line1a(**kw):
    return styled("Hayate the", 40, **kw)


def line1b(**kw):
    return styled("Combat Butler!!", 40, **kw)


def line2(**kw):
    kw.setdefault("fill", PASTEL)
    kw.setdefault("edge", NAVY_EDGE)
    return styled("Nightmare Paradise", 34, **kw)


def full():
    """The whole logo, three rows staggered like the JP one."""
    return stack((line1a(), 0.0), (line1b(), 0.08), (line2(), 0.02), gap=-6)


# name -> f(w, h): RGBA w x h. gfx.py `art` specs name these.
ART = {
    "none": lambda w, h: Image.new("RGBA", (w, h), (0, 0, 0, 0)),
    "full": lambda w, h: fit(full(), w, h),
    "line1a": lambda w, h: fit(line1a(), w, h),
    "line1b_stack": lambda w, h: fit(stack((styled("Combat", 40), 0.0), (styled("Butler", 40), 0.1), gap=-4), w, h),
    "bang": lambda w, h: fit(styled("!", 40), w, h),
    "line1a_white": lambda w, h: fit(line1a(flat=(255, 255, 255), edge=[]), w, h),
    "line1b_white": lambda w, h: fit(stack((styled("Combat", 40, flat=(255, 255, 255), edge=[]), 0.0),
                                           (styled("Butler", 40, flat=(255, 255, 255), edge=[]), 0.1), gap=-2),
                                     w, h, align="right"),
    "line2_navy": lambda w, h: fit(line2(flat=(40, 40, 120)), w, h),
    "line2_white": lambda w, h: fit(styled("Nightmare Paradise", 34, edge=[], flat=(255, 255, 255)), w, h),
}


def letters(text, colour, w, h):
    """One intro letter sprite: text in one pastel colour, no rim (the JP sprites have none)."""
    return fit(styled(text, 40, fill=[colour], edge=[], crop="x"), w, h)


def icon0(png):
    """XMB icon PSP_GAME/ICON0.PNG (144x80, the JP logo on a lilac wash): the wash blurred, the English logo over
    it. -> PNG bytes."""
    import io
    from PIL import ImageFilter
    im = Image.open(io.BytesIO(png)).convert("RGBA")
    bg = im.filter(ImageFilter.GaussianBlur(16))
    bg.alpha_composite(fit(full(), im.width - 6, im.height - 4), (3, 2))
    out = io.BytesIO()
    bg.convert("RGB").save(out, "PNG", optimize=True)
    return out.getvalue()


def save_icon(png, grey=False, limit=None):
    """A 144x80 save-data icon embedded in the EBOOT (eboot.SAVE_ICONS): like icon0, greyscale for the grey one, and
    no longer than `limit` bytes (fewer palette colours until it fits). -> PNG bytes."""
    import io
    from PIL import ImageFilter
    im = Image.open(io.BytesIO(png)).convert("RGBA")
    bg = im.filter(ImageFilter.GaussianBlur(16))
    bg.alpha_composite(fit(full(), im.width - 6, im.height - 4), (3, 2))
    rgb = bg.convert("L").convert("RGB") if grey else bg.convert("RGB")
    for colours in (None, 256, 128, 64, 32):
        out = io.BytesIO()
        (rgb if colours is None else rgb.quantize(colours, dither=Image.Dither.NONE)).save(out, "PNG", optimize=True)
        if limit is None or len(out.getvalue()) <= limit:
            return out.getvalue()
    raise ValueError(f"save icon over {limit} bytes even at 32 colours")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=ROOT / "work" / "gfx" / "logo.png")
    a = ap.parse_args(argv)
    im = full()
    bg = Image.new("RGBA", im.size, (120, 100, 170, 255))
    bg.alpha_composite(im)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    bg.resize((im.width * 2, im.height * 2), Image.NEAREST).save(a.out)
    print(a.out, im.size)
    return 0


if __name__ == "__main__":
    sys.exit(main())
