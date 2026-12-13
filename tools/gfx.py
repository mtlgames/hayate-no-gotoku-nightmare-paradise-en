"""gfx.py: graphics text (D5): English lettering drawn into the game's TTH textures at build time.

A texture is named as tools/texdump.py names it: <archive>_<file>[_<sub>]_<image> (data_0013_000_0 = data.lba file
13, PAC sub 0, image 0). Each SPECS entry clears rectangles of a texture and letters English there with M+ Rounded 1c
(fonts/, docs/fonts.md): fill plus an outline ring, colours sampled from the Japanese lettering it replaces (the
brightest and the darkest opaque palette colours inside the rect), each pixel mapped to the nearest colour of the
texture's own palette (premultiplied RGBA), so the palette and the file size never change and colour variants of one
texture (the 7 per-dream copies of a HUD strip) each keep their own look. Pixels outside the rects stay byte-identical.

    python -X utf8 tools/gfx.py show NAME.. [--out DIR]   # before | after PNGs at 2x (work/gfx/show by default)
    python -X utf8 tools/gfx.py list                      # every texture SPECS edits
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import lba  # noqa: E402
import tth  # noqa: E402

FONT = {"bold": ROOT / "fonts" / "MPLUSRounded1c-Bold.ttf", "medium": ROOT / "fonts" / "MPLUSRounded1c-Medium.ttf"}
OVER = 4

# Speaker name plates (HUD strip, one copy per window style: data.lba 0013-0019): 19 rows of 24 px, centred.
PLATE_NAMES = ["Hayate", "Nagi", "Maria", "Hinagiku", "Sakuya", "Isumi", "Ayumu", "Mikage", "Klaus", "Tama",
               "Wataru", "Saki", "Izumi", "Miki", "Risa", "Yukiji", "Eight", "Heavenly Voice", "???"]
PLATE = [{"rect": (0, 24 * i, 128, 24), "text": t, "size": 16 if len(t) < 10 else 14} for i, t in enumerate(PLATE_NAMES)]

SPECS = {f"data_{n:04d}_000_0": PLATE for n in range(13, 20)}

# Title menu (data 0003 sub 0 image 0, layout in sub 1). Grey labels: one 88x24 rect each. Yellow (selected) labels:
# one 24x24 cell per JP glyph, drawn 17 px apart (layout x -160 + 17k); つづきから reused はじめから's か/ら cells,
# so PATCHES points Continue's か/ら records (static, selected, and the selected bounce frames: layout sub 1 offsets
# below) at free cells (328,112) and (328,160).
TITLE_MENU = [("New Game", (0, 144), [(208, 112), (232, 112), (256, 112), (280, 112), (304, 112)]),
              ("Continue", (0, 168), [(208, 136), (232, 136), (256, 136), (328, 112), (328, 160)]),
              ("Options", (88, 144), [(208, 160), (232, 160), (256, 160), (280, 160), (304, 160)]),
              ("Extras", (88, 168), [(280, 136), (304, 136), (328, 136)])]
for _n in (3, 4):  # data 0004 = the same title PAC (subs 0-8 identical)
    SPECS[f"data_{_n:04d}_000_0"] = (
        [{"rect": (x, y, 88, 24), "text": t, "size": 15, "align": "left"} for t, (x, y), _ in TITLE_MENU]
        + [{"cells": c, "text": t, "size": 16, "pitch": 17, "start": 4} for t, _, c in TITLE_MENU])


def _uv_rect(x, y, w=24, h=24, tw=512, th=256):
    """A layout record's 8 UV floats (4 corners) for a texture rect."""
    import struct
    u0, u1, v0, v1 = x / tw, (x + w) / tw, y / th, (y + h) / th
    return struct.pack("<8f", u0, v0, u1, v0, u0, v1, u1, v1)


# Layout patches: name archive_file_sub -> [(offset in the sub, old bytes, new bytes)].
_CONT_KA = [0x8e0, 0x16d0] + list(range(0x2eb0, 0x3e71, 0x240))
PATCHES = {f"data_{_n:04d}_001": [(o + d, _uv_rect(*old), _uv_rect(*new)) for o in _CONT_KA
                                  for d, old, new in ((0, (280, 112), (328, 112)), (0x70, (304, 112), (328, 160)))]
           for _n in (3, 4)}


def targets():
    """Every (archive, file, sub or None) the build changes here: SPECS textures and PATCHES layouts."""
    out = {locate(n)[:3] for n in SPECS}
    for n in PATCHES:
        a, f, s = n.split("_")
        out.add((a, int(f), int(s)))
    return sorted(out, key=str)


def locate(name):
    """-> (archive, file index, PAC sub or None, image index)."""
    a, f, *rest = name.split("_")
    return (a, int(f), int(rest[0]), int(rest[1])) if len(rest) == 2 else (a, int(f), None, int(rest[0]))


def get_tth(archives, name):
    a, f, sub, _ = locate(name)
    d = archives[a][f]
    return lba.pac_split(d)[sub] if sub is not None else d


def put_tth(archives, name, new):
    import text
    a, f, sub, _ = locate(name)
    d = archives[a][f]
    if sub is None:
        archives[a][f] = new
        return
    subs = lba.pac_split(d)
    assert len(subs[sub]) == len(new)
    subs[sub] = new
    archives[a][f] = text.data_pac_join(d, subs)


def _coverage(size, text, weight, w, h, align="center", dx=0, dy=0):
    """-> fill coverage (h x w floats) of text centred in a w x h box (OVER-sampled, then averaged down)."""
    font = ImageFont.truetype(str(FONT[weight]), size * OVER)
    im = Image.new("L", (w * OVER, h * OVER), 0)
    x = {"center": w * OVER / 2, "left": 2 * OVER, "right": (w - 2) * OVER}[align] + dx * OVER
    anchor = {"center": "mm", "left": "lm", "right": "rm"}[align]
    ImageDraw.Draw(im).text((x, h * OVER / 2 + dy * OVER), text, font=font, fill=255, anchor=anchor)
    return np.asarray(im, dtype=np.float32).reshape(h, OVER, w, OVER).mean(axis=(1, 3)) / 255, font


def _ring(cov_hi_shape_cov, r):
    a = cov_hi_shape_cov
    out = a.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r + 0.5 and (dx or dy):
                out = np.maximum(out, np.roll(np.roll(a, dy, 0), dx, 1))
    return out


def _cell_layout(spec, ch):
    """Glyph cells drawn `pitch` px apart: give each letter to the one cell whose window holds its whole ink
    (+ the outline ring), moving a letter right to the next cell start when none does. -> per cell coverage."""
    size, text, pitch, n = spec["size"], spec["text"], spec["pitch"], len(spec["cells"])
    cw, r = spec.get("cw", 24), spec.get("ring", 1)
    font = ImageFont.truetype(str(FONT[spec.get("weight", "bold")]), size * OVER)

    def place(start, track):
        x, placed = float(start), [[] for _ in range(n)]
        for c in text:
            if c != " ":
                l, _, rr, _ = (v / OVER for v in font.getbbox(c))
                a, b = x + l - r, x + rr + r
                k = next((k for k in range(n) if pitch * k <= a and b <= pitch * k + cw), None)
                if k is None:
                    return None
                placed[k].append((c, x - pitch * k))
            x += font.getlength(c) / OVER + track
        return placed

    # the smallest even letter spacing change (then the start nearest the wanted one) that fits every letter
    tries = sorted(((abs(t), abs(s - spec.get("start", 2)), s, t) for t in np.arange(-1.5, 4.01, 0.25)
                    for s in np.arange(0, 9, 0.5)))
    placed = next((p for *_, s, t in tries if (p := place(s, t))), None)
    if placed is None:
        raise ValueError(f"{text!r} does not fit {n} cells at {size} px")
    out = []
    for chars in placed:
        im = Image.new("L", (cw * OVER, ch * OVER), 0)
        for c, cx in chars:
            ImageDraw.Draw(im).text((cx * OVER, ch * OVER / 2 + spec.get("dy", 0) * OVER), c, font=font, fill=255,
                                    anchor="lm")
        out.append(np.asarray(im, dtype=np.float32).reshape(ch, OVER, cw, OVER).mean(axis=(1, 3)) / 255)
    return out


def letter(pal, idx, w, spec):
    """Letter spec's rect, or each of its glyph cells (`cells`: see _cell_layout)."""
    if not spec.get("cells"):
        return _letter_rect(pal, idx, w, spec)
    cw, ch = spec.get("cw", 24), spec.get("ch", 24)
    full = np.frombuffer(bytes(idx), dtype=np.uint8).reshape(-1, w)
    used = np.unique(np.concatenate([full[y:y + ch, x:x + cw].reshape(-1) for x, y in spec["cells"]]))
    lum = {i: sum(pal[i][:3]) for i in used if pal[i][3] > 200}     # colours from the JP cells, not per cell
    fill, edge = pal[max(lum, key=lum.get)], pal[min(lum, key=lum.get)]
    for (cx, cy), cov in zip(spec["cells"], _cell_layout(spec, ch)):
        idx = _letter_rect(pal, idx, w, dict(spec, rect=(cx, cy, cw, ch), cov=cov, cells=None,
                                             fill=spec.get("fill") or fill, outline=spec.get("outline") or edge))
    return idx


def _letter_rect(pal, idx, w, spec):
    """Clear spec's rect (the background index: the rect's most common index at its border) and letter its text."""
    x0, y0, rw, rh = spec["rect"]
    full = np.frombuffer(bytes(idx), dtype=np.uint8).reshape(-1, w).copy()
    box = full[y0:y0 + rh, x0:x0 + rw]
    colours = np.array(pal, dtype=np.float32)
    used = np.unique(box)
    opaque = [i for i in used if pal[i][3] > 200]
    lum = {i: sum(pal[i][:3]) for i in opaque}
    fill = np.array(spec.get("fill") or pal[max(lum, key=lum.get)], dtype=np.float32)
    edge = np.array(spec.get("outline") or pal[min(lum, key=lum.get)], dtype=np.float32)
    border =np.concatenate([box[0], box[-1], box[:, 0], box[:, -1]])
    bg = np.bincount(border).argmax()
    cov = spec.get("cov")
    if cov is None:
        cov, _ = _coverage(spec["size"], spec["text"], spec.get("weight", "bold"), rw, rh,
                           spec.get("align", "center"), spec.get("dx", 0), spec.get("dy", 0))
    ring = _ring(cov, spec.get("ring", 1)) if spec.get("ring", 1) else cov
    a_fill, a_ring = cov, ring * (1 - cov)
    alpha = a_fill + a_ring
    rgb = (fill[None, None, :3] * a_fill[..., None] + edge[None, None, :3] * a_ring[..., None])
    bgc = colours[bg]
    # composite over the background colour (premultiplied), then nearest palette entry
    out_a = alpha * 255 + bgc[3] * (1 - alpha)
    out_rgb = rgb + bgc[:3] * (bgc[3] / 255) * (1 - alpha[..., None])
    want = np.concatenate([out_rgb, out_a[..., None]], axis=-1)
    pv = np.concatenate([colours[:, :3] * colours[:, 3:4] / 255, colours[:, 3:4]], axis=-1)
    d = ((want.reshape(-1, 1, 4) - pv[None]) ** 2).sum(-1)
    full[y0:y0 + rh, x0:x0 + rw] = d.argmin(1).astype(np.uint8).reshape(rh, rw)
    return full.reshape(-1).tobytes()


def edit(tth_bytes, image, specs):
    d = bytearray(tth_bytes)
    ents, base, _ = tth.parse(d)
    _, off, fmt, w, h = ents[image]
    bpp = tth.BPP[fmt]
    assert bpp in (4, 8), f"fmt {fmt:#x}: only paletted textures"
    pal_len, pix_len = tth.image_span(fmt, w, h)
    p = base + off
    pal = [tuple(d[p + 4 * i:p + 4 * i + 4]) for i in range(pal_len // 4)]
    idx = tth.decode(bytes(d))[image][5]
    for spec in specs:
        idx = letter(pal, idx, w, spec)
    idx = bytes(idx)
    lin = bytes(idx[i] | idx[i + 1] << 4 for i in range(0, len(idx), 2)) if bpp == 4 else idx
    d[p + pal_len:p + pal_len + pix_len] = tth.swizzle(lin, w, h, bpp)
    return bytes(d)


def apply(archives):
    """Letter every SPECS texture in the unpacked archives (edited in place). -> set of archive names changed."""
    changed = set()
    for name, specs in SPECS.items():
        put_tth(archives, name, edit(get_tth(archives, name), locate(name)[3], specs))
        changed.add(locate(name)[0])
    for name, edits in PATCHES.items():
        a, f, s = name.split("_")
        tex = f"{name}_0"                               # locate() form: archive_file_sub_image
        d = bytearray(get_tth(archives, tex))
        for off, old, new in edits:
            assert d[off:off + len(old)] == old, f"{name} +{off:#x}: not the expected bytes"
            d[off:off + len(new)] = new
        put_tth(archives, tex, bytes(d))
        changed.add(a)
    return changed


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["show", "list"])
    ap.add_argument("names", nargs="*")
    ap.add_argument("--out", type=Path, default=ROOT / "work" / "gfx" / "show")
    a = ap.parse_args(argv)
    if a.cmd == "list":
        print("\n".join(SPECS))
        return 0
    sys.path.insert(0, str(ROOT))
    import build
    read = build.reader(build.ORIG)
    archives = lba.files(read=read)
    a.out.mkdir(parents=True, exist_ok=True)
    for name in a.names or list(SPECS):
        old = get_tth(archives, name)
        new = edit(old, locate(name)[3], SPECS[name])
        ims = []
        for d in (old, new):
            _, _, w, h, pal, idx = tth.decode(d)[locate(name)[3]]
            im = Image.new("RGBA", (w, h))
            im.putdata([pal[i] for i in idx])
            ims.append(im)
        w, h = ims[0].size
        both = Image.new("RGBA", (2 * w + 4, h), (255, 0, 255, 255))
        both.paste(ims[0], (0, 0))
        both.paste(ims[1], (w + 4, 0))
        bg = Image.new("RGBA", both.size, (40, 40, 40, 255))
        bg.alpha_composite(both)
        bg.resize((both.width * 2, both.height * 2), Image.NEAREST).save(a.out / f"{name}.png")
        print(a.out / f"{name}.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
