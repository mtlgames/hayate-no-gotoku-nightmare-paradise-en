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
import credits  # noqa: E402
import lba  # noqa: E402
import tth  # noqa: E402

FONT = {"bold": ROOT / "fonts" / "MPLUSRounded1c-Bold.ttf", "medium": ROOT / "fonts" / "MPLUSRounded1c-Medium.ttf"}
OVER = 4

# Speaker name plates (HUD strip, one copy per window style: data.lba 0013-0019): 19 rows of 24 px, centred.
PLATE_NAMES = ["Hayate", "Nagi", "Maria", "Hinagiku", "Sakuya", "Isumi", "Ayumu", "Mikage", "Klaus", "Tama",
               "Wataru", "Saki", "Izumi", "Miki", "Risa", "Yukiji", "Eight", "Heavenly Voice", "???"]
PLATE = [{"rect": (0, 24 * i, 128, 24), "text": t, "size": 16 if len(t) < 10 else 14, "sample": "lum"} for i, t in enumerate(PLATE_NAMES)]

SPECS = {f"data_{n:04d}_000_0": PLATE for n in range(13, 20)}

# Title menu (data 0003 sub 0 image 0, layout in sub 1). Grey labels: one 88x24 rect each. Yellow (selected) labels:
# one 24x24 cell per JP glyph, drawn 17 px apart (layout x -160 + 17k); つづきから reused はじめから's か/ら cells,
# so PATCHES points Continue's か/ら records (static, selected, and the selected bounce frames: layout sub 1 offsets
# below) at free cells (328,112) and (328,160).
TITLE_MENU = [("New Game", (0, 144), [(208, 112), (232, 112), (256, 112), (280, 112), (304, 112)]),
              ("Continue", (0, 168), [(208, 136), (232, 136), (256, 136), (328, 112), (328, 160)]),
              ("Options", (88, 144), [(208, 160), (232, 160), (256, 160), (280, 160), (304, 160)]),
              ("Extras", (88, 168), [(280, 136), (304, 136), (328, 136)])]
# HUD labels キーワード / アイテム: field HUD (one per window style, 96x24 layout rects) and data 0021's small copy.
for _n in range(13, 20):
    SPECS[f"data_{_n:04d}_000_1"] = [{"rect": (336, 104, 96, 24), "text": "Keywords", "size": 16, "align": "left"},
                                     {"rect": (336, 128, 96, 24), "text": "Items", "size": 16, "align": "left"}]
SPECS["data_0021_000_2"] = [{"rect": (57, 81, 66, 14), "text": "Keywords", "size": 12, "align": "left"},
                            {"rect": (57, 97, 66, 14), "text": "Items", "size": 12, "align": "left"}]
# FA panel tab titles キーワード / アイテム (big, right-aligned at the tab's right end; JP ink x 4-85).
SPECS["data_0021_000_3"] = [{"rect": (0, 256, 88, 23), "text": "Keywords", "size": 16, "align": "right"},
                            {"rect": (0, 279, 88, 23), "text": "Items", "size": 16, "align": "right"}]

# Map select frame title 場所選択 (one frame per window style): text on art, so inpainted.
# Rects = the JP glyphs (measured) + 3 px, widened on the band; 0013's sits in a gap of the frame line. 0014 (dream
# 1, Nagi) has the same art as 0013 (found by the phase-9 playtest: it had been left in Japanese).
MAP_TITLE = {13: (37, 15, 74, 21), 14: (37, 15, 74, 21), 15: (92, 18, 84, 21), 16: (85, 11, 84, 24),
             17: (27, 18, 84, 21), 18: (86, 17, 84, 21)}
for _n, _r in MAP_TITLE.items():
    SPECS[f"data_{_n:04d}_000_3"] = [{"rect": _r, "text": "Destination", "size": 12 if _n in (13, 14) else 13,
                                      "inpaint": True, "sample": "lum", "swap": _n == 16}]

# Map select screen (data3 0303 image 1): title banner on art; ○決定 ×戻る strip (words only, icons kept).
SPECS["data3_0303_000_1"] = [{"rect": (184, 3, 112, 30), "text": "Destination", "size": 17, "inpaint": True,
                              "sample": "lum"},
                             {"rect": (151, 97, 36, 22), "text": "OK", "size": 14, "align": "left"},
                             {"rect": (214, 97, 38, 22), "text": "Back", "size": 14, "align": "left"}]

# Pause item list label 所持アイテム (bottom left of the list frame).
SPECS["data_0022_000_0"] = [{"rect": (18, 181, 90, 19), "text": "Inventory", "size": 13, "weight": "medium", "align": "left",
                             "inpaint": True, "sample": "lum"}]

# Pause menu headers (one per window style, data 0022-0028 sub 3 image 1; layout sub 4 rects).
PAUSE_HDR = [((248, 48, 80, 24), "Menu"), ((248, 72, 80, 24), "Items"), ((152, 88, 96, 24), "Keywords"),
             ((344, 48, 96, 24), "Options"), ((342, 72, 152, 24), "Story Map")]
for _n in range(22, 29):
    SPECS[f"data_{_n:04d}_003_1"] = [{"rect": r, "text": t, "size": 16, "align": "left"} for r, t in PAUSE_HDR]

# Title logo (data 0001 sub 0, tools/logo.py). Image 5 = the whole logo after the intro; the intro's pieces: 6 =
# ハヤテの / ごとく / ! / ! chunks (layout records in sub 1 cut exactly these rects), 10 = their white flash shapes,
# 9 = navy line-2 silhouette under the castle, white line 2 and a white !!, 11-13 = one sprite per letter of
# ナイトメアパラダイス (rects = each letter's ink), relettered with a piece of "Nightmare Paradise" each.
_CLR = {"under": "clear"}
# image 5's rows 104+ are opaque sky (drawn under the logo's last line): letters there are painted over with the
# sky's own row colours (columns 0-78 hold no lettering).
SPECS["data_0001_000_5"] = [dict(_CLR, rect=(0, 0, 512, 104), art="none"),
                            dict(rect=(78, 104, 402, 64), art="none", under="rows", ref=(0, 78)),
                            dict(rect=(48, 2, 384, 164), art="full")]
# image 7: the JP logo's "Hayate the combat butler" / "2nd season" sprites: the English title says it already.
SPECS["data_0001_000_7"] = [dict(_CLR, rect=(0, 0, 256, 32), art="none")]
# image 14: the title screen's legal lines; line 1 ©畑健二郎/小学館・白皇学院生徒会・テレビ東京 (Konami line kept).
COPYRIGHT = "©Kenjiro Hata/Shogakukan, Hakuo Academy Student Council, TV Tokyo"
# Boot splash (data 0000 images 1 and 2): the same line in red on white; image 2 has the short form.
SPECS["data_0000_1"] = [{"rect": (82, 114, 346, 21), "text": COPYRIGHT, "size": 12, "weight": "medium",
                         "align": "left", "squeeze": True, "sample": "lum", "swap": True, "ring": 0}]
SPECS["data_0000_2"] = [{"rect": (115, 114, 160, 21), "text": "©Kenjiro Hata/Shogakukan", "size": 12,
                         "weight": "medium", "align": "left", "sample": "lum", "swap": True, "ring": 0}]
SPECS["data_0001_000_14"] = [{"rect": (0, 2, 256, 17), "text": COPYRIGHT, "size": 10, "weight": "medium",
                              "squeeze": True}]
SPECS["data_0001_000_6"] = [dict(_CLR, rect=(1, 1, 222, 78), art="line1a"),
                            dict(_CLR, rect=(1, 81, 150, 70), art="line1b_stack"),
                            dict(_CLR, rect=(153, 81, 46, 70), art="bang"),
                            dict(_CLR, rect=(201, 81, 46, 70), art="bang")]
SPECS["data_0001_000_10"] = [dict(_CLR, rect=(0, 0, 256, 54), art="line1a_white"),
                             dict(_CLR, rect=(0, 54, 124, 50), art="none"),
                             dict(_CLR, rect=(124, 54, 132, 50), art="line1b_white")]
SPECS["data_0001_000_9"] = [dict(_CLR, rect=(0, 30, 314, 50), art="line2_navy"),
                            dict(_CLR, rect=(0, 81, 306, 55), art="line2_white")]
_PIECES = {11: [((2, 1, 44, 46), "Ni"), ((51, 1, 33, 31), "gh"), ((51, 33, 35, 31), "tm"), ((90, 2, 36, 38), "ar")],
           12: [((60, 5, 33, 32), "e"), ((0, 4, 56, 49), "Pa"), ((97, 3, 30, 28), "ra")],
           13: [((2, 3, 37, 43), "di"), ((40, 32, 15, 16), ""), ((43, 2, 33, 30), "s"), ((81, 4, 39, 42), "e")]}
# Extras screen titles on the swirl banner (image 1 or 2 of data 0057-0062, top centre) and the sound/anime list tab
# labels キャラクター / アニメーション (BGM, VOICE are English already).
EXTRAS_TITLE = {"data_0057_000_2": ((164, 3, 152, 30), "Extras"), "data_0058_000_1": ((172, 3, 140, 30), "Sound Gallery"),
                "data_0059_000_1": ((166, 3, 150, 30), "Story Gallery"),
                "data_0061_000_1": ((154, 3, 176, 30), "Animation Gallery"),
                "data_0062_000_1": ((166, 3, 150, 30), "CG Gallery")}
for _k, (_r, _t) in EXTRAS_TITLE.items():
    SPECS[_k] = [{"rect": _r, "text": _t, "size": 17 if len(_t) < 16 else 16, "inpaint": True, "smooth": 300,
                  "sample": "lum"}]
for _k in ("data_0058_000_1", "data_0061_000_1"):
    SPECS[_k] += [{"rect": (0, 96, 86, 15), "text": "Characters", "size": 11, "weight": "medium", "align": "left"},
                  {"rect": (0, 112, 86, 15), "text": "Animation", "size": 11, "weight": "medium", "align": "left"}]
SPECS["data_0058_000_6"] = [{"rect": (18, 1, 76, 18), "text": "Characters", "size": 11, "weight": "medium",
                             "inpaint": True, "smooth": 200, "sample": "lum"}]

# Story gag sign 見せられないよ！ (data 0020 sub 48 small, sub 50 large): red on the white card, two lines.
_SIGN = {"fill": (215, 60, 95, 255), "outline": (215, 60, 95, 255), "ring": 0}   # flat card white under
SPECS["data_0020_050_0"] = [dict(_SIGN, rect=(121, 83, 115, 38), text="Can't show", size=20),  # between the hands
                            dict(_SIGN, rect=(121, 121, 115, 38), text="you this!", size=20),
                            dict(_SIGN, rect=(236, 84, 5, 16), text=" ", size=20),     # れ's tail, ！ by the hand
                            dict(_SIGN, rect=(236, 124, 8, 36), text=" ", size=20)]
SPECS["data_0020_048_0"] = [dict(_SIGN, rect=(60, 39, 57, 20), text="Can't show", size=10),
                            dict(_SIGN, rect=(60, 59, 57, 21), text="you this!", size=10)]

# The logo on art: title menu background, the 8 tinted loading screens (data2 0374-0381; each palette is one tint,
# so the palette map tints the logo too), the save-slot pictures' banner (data 0064-0069 image 1, y 80+).
SPECS["data_0003_000_1"] = [dict(rect=(22, 8, 186, 100), art="full", under="inpaint")]
for _n in range(374, 382):
    SPECS[f"data2_{_n:04d}_0"] = [dict(rect=(304, 148, 168, 98), art="full", under="inpaint", opacity=0.8)]
for _n in range(64, 70):
    SPECS[f"data_{_n:04d}_000_1"] = [dict(rect=(4, 82, 120, 68), art="full", under="inpaint", opacity=0.85)]
for _n, _ps in _PIECES.items():
    SPECS[f"data_0001_000_{_n}"] = [dict(_CLR, rect=r, letters=t) if t else dict(_CLR, rect=r, art="none")
                                    for r, t in _ps]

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

# Extras carousel label (★CG鑑賞★ under the film strip, extras_menu): the code draws each JP glyph as its own
# 24x24 sprite (ANM records in data 0057 sub 1, one per cell of strip data_0057_000_11; texture 256x64) at a pitch
# of ~17.5 px, centred on the label (work/qa/carousel_jp2). 鑑賞 and ー are shared between labels, so the strip is
# redrawn as one whole English phrase per label, and each label's middle sprite gets a quad as wide as its phrase,
# centred on the label (dx: that sprite's slot from the centre, in pitches); every other sprite gets an empty quad.
_PITCH = 17.5
_CAR_REC = {"C": 0xa50, "G": 0xad0, "鑑": 0xb50, "賞": 0xbd0, "ス": 0xc50, "ト": 0xcd0, "ー": 0xd50, "リ": 0xdd0,
            "ア": 0xe50, "ニ": 0xed0, "メ": 0xf50, "シ": 0xfd0, "ョ": 0x1050, "ン": 0x10d0, "ム": 0x1150,
            "ビ": 0x11d0, "サ": 0x1250, "ウ": 0x12d0, "ン2": 0x1350, "ド": 0x13d0}
_CAR_CELL = dict(zip(_CAR_REC, [(96, 1), (120, 1), (144, 1), (168, 1), (0, 1), (24, 1), (48, 1), (72, 1),
                                (0, 24), (24, 24), (48, 24), (72, 24), (96, 24), (120, 24), (144, 24), (168, 24),
                                (192, 1), (216, 1), (192, 24), (216, 24)]))
# rect widths: the gap between the label's two stars (they sit at the JP label's ends); CG and Sound are squeezed
_CAR = [("Animation Gallery", (0, 0, 160, 24), "シ", 0), ("CG Gallery", (160, 0, 66, 24), "G", -0.5),
        ("Story Gallery", (0, 24, 128, 24), "リ", 0), ("Sound Gallery", (128, 24, 98, 24), "ド", 0.5)]
SPECS["data_0057_000_11"] = [{"rect": r, "text": t, "size": 16, "weight": "medium", "squeeze": True, "dy": -1}
                             for t, r, _, _ in _CAR] + [dict(_CLR, rect=(226, 0, 30, 48), art="none")]


def _quad(x0, x1, y0=-12, y1=12):
    import struct
    return b"".join(struct.pack("<4f", x, y, 0, 1) for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)))


def _carousel():
    out = []
    shown = {k: (r, dx) for _, r, k, dx in _CAR}
    for k, off in _CAR_REC.items():
        cx, cy = _CAR_CELL[k]
        old = _uv_rect(cx, cy, 24, 24, 256, 64) + (_quad(-13, 11) if k == "C" else _quad(-12, 12))
        if k in shown:
            (x, y, w, h), dx = shown[k]
            c = -dx * _PITCH                              # the label centre, from this sprite's slot
            new = _uv_rect(x, y, w, h, 256, 64) + _quad(c - w / 2, c + w / 2)
        else:
            new = old[:32] + _quad(0, 0, 0, 0)
        out.append((off, old, new))
    return out


PATCHES["data_0057_001"] = _carousel()

# Staff roll (D3): every credit line of data_0071_002_5..14 (tools/credits.py); its layout patches need the
# archive's own bytes (record offsets are found by scanning), so PATCHES may hold a function of the archives.
SPECS.update(credits.specs())
PATCHES["data_0071_003"] = lambda archives: credits.patches(get_tth(archives, "data_0071_002_0"),
                                                            get_tth(archives, "data_0071_003_0"))


def textpic(lines, angle=0, shear=0, weight="bold", ring=1, stack=False, gap=0, dy=0):
    """-> a `pic` (w, h -> RGBA): lines [(text, size, fill RGB, outline RGB)] centred in the box, one under the other
    (`gap` px apart), each letter of a `stack` line on its own row (vertical labels), outlined by `ring` px, then
    sheared (`shear` = x shift per px up: a slant) and turned `angle` degrees anticlockwise about the box centre."""
    def pic(w, h):
        big = (w * OVER, h * OVER)
        rows = []                                   # (text, font, colour pair, height)
        for text, size, fill, edge in lines:
            font = ImageFont.truetype(str(FONT[weight]), size * OVER)
            for t in (list(text) if stack else [text]):
                rows.append((t, font, fill, edge, size * OVER * (1.0 if stack else 1.15)))
        total = sum(r[4] for r in rows) + gap * OVER * (len(rows) - 1)
        y = big[1] / 2 - total / 2 + dy * OVER
        layers = {}
        for t, font, fill, edge, rh in rows:
            key = (fill, edge)
            im = layers.setdefault(key, Image.new("L", big, 0))
            ImageDraw.Draw(im).text((big[0] / 2, y + rh / 2), t, font=font, fill=255, anchor="mm")
            y += rh + gap * OVER
        out = np.zeros((h, w, 4), np.float32)
        for (fill, edge), im in layers.items():
            if shear:
                im = im.transform(big, Image.AFFINE, (1, shear, -shear * big[1] / 2, 0, 1, 0), Image.BICUBIC)
            if angle:
                im = im.rotate(angle, Image.BICUBIC)
            cov = np.asarray(im, dtype=np.float32).reshape(h, OVER, w, OVER).mean(axis=(1, 3)) / 255
            rng = _ring(cov, ring) if ring else cov
            a_fill, a_ring = cov, rng * (1 - cov)
            alpha = np.clip(a_fill + a_ring, 0, 1)
            rgb = np.array(fill, np.float32) * a_fill[..., None] + np.array(edge, np.float32) * a_ring[..., None]
            col = np.where(alpha[..., None] > 0, rgb / np.maximum(alpha, 1e-6)[..., None], 0)
            # over the layers before (premultiplied)
            out[..., :3] = col * alpha[..., None] + out[..., :3] * (1 - alpha[..., None])
            out[..., 3] = alpha + out[..., 3] * (1 - alpha)
        rgb = np.where(out[..., 3:] > 0, out[..., :3] / np.maximum(out[..., 3:], 1e-6), 0)
        return Image.fromarray(np.concatenate([rgb, out[..., 3:] * 255], -1).clip(0, 255).astype(np.uint8), "RGBA")
    return pic


def _dark(lum):
    """erase mask: pixels darker than lum (0-255, mean of RGB) and opaque."""
    return lambda px: (px[..., :3].mean(-1) < lum) & (px[..., 3] > 128)


def _off(ref, tol):
    """erase mask: opaque pixels further than tol (RGB distance) from every colour in ref."""
    ref = np.array(ref, np.float32)
    return lambda px: (np.sqrt(((px[..., None, :3] - ref) ** 2).sum(-1)).min(-1) > tol) & (px[..., 3] > 128)


# Item pictures (data2 0002/0011/0021/0044, the pause item list and the FA answer panel) and the 3D props named in
# dialogue (data3: Romantic Stones 0216/0251, the charms 0230), lettered as the script names them (d0051-d0056).
def _grey(tol):
    """erase mask: opaque pixels with max-min RGB below tol (white / grey / black lettering on colour)."""
    return lambda px: (np.ptp(px[..., :3], -1) < tol) & (px[..., 3] > 128)


_INK = (24, 24, 24)
SPECS["data2_0002_0"] = [
    dict(rect=(18, 26, 82, 26), under="erase", erase=_grey(40),
         pic=textpic([("Monster Chow", 11, (250, 250, 250), _INK)], angle=4)),
    dict(rect=(44, 60, 50, 30), under="erase",
         erase=lambda px: (px[..., 1] > px[..., 0] + 15) & (px[..., :3].mean(-1) < 170),
         pic=textpic([("Consommé", 8, (52, 103, 72), (250, 250, 230))], angle=-18, ring=0)),
]
SPECS["data2_0011_0"] = [dict(rect=(30, 28, 66, 62), under="erase", erase=_dark(110), grow=1,
                              pic=textpic([("SEAL", 19, _INK, _INK)], ring=0))]
# おそろいのお守り: 御守護 on each charm -> LUCK, stacked like the JP column (each charm leans its own way).
SPECS["data2_0021_0"] = [
    dict(rect=(28, 55, 28, 40), under="erase", erase=lambda px: (px[..., 0] > 200) & (px[..., 1] > 55),
         pic=textpic([("LUCK", 8, (240, 128, 14), (240, 128, 14))], stack=True, angle=15, ring=0)),
    dict(rect=(72, 52, 24, 41), under="erase",
         erase=lambda px: (px[..., 0] > 120) & (px[..., 0] > px[..., 2] + 60),
         pic=textpic([("LUCK", 8, (195, 192, 47), (195, 192, 47))], stack=True, angle=4, ring=0)),
]
# the same charms in 3D (red and purple cloth, 128x128): 御守護 between the vines.
SPECS["data3_0230_000_0"] = [
    dict(rect=(20, 17, 26, 42), under="erase", erase=lambda px: (px[..., 1] > 60) & (px[..., 0] > px[..., 1] + 40),
         pic=textpic([("LUCK", 9, (158, 82, 20), (158, 82, 20))], stack=True, ring=0)),
    dict(rect=(20, 80, 26, 42), under="erase",
         erase=lambda px: (px[..., 2] > px[..., 0] + 5) & (px[..., :3].mean(-1) > 118),
         pic=textpic([("LUCK", 9, (150, 130, 175), (150, 130, 175))], stack=True, ring=0)),
]
# Romantic Stone 乙 / 甲 plates: the kanji -> B / A (the script's names), slanted like "Stone".
for _n, _t, _lum in ((216, "B", 60), (251, "A", 80)):
    SPECS[f"data3_{_n:04d}_000_0"] = [dict(rect=(66, 18, 20, 21), under="erase", erase=_dark(_lum), grow=1,
                                           pic=textpic([(_t, 15, (0, 0, 0), (0, 0, 0))], shear=0.25, ring=0))]
SPECS["data2_0044_0"] = [dict(rect=(15, 106, 58, 25), under="erase",
                              erase=_off([(250, 146, 146), (252, 162, 161), (253, 252, 161)], 30),
                              pic=textpic([("Mixed Doubles", 7, (60, 150, 210), (255, 255, 255)),
                                           ("Tennis Cup", 10, (150, 40, 110), (255, 230, 235))], gap=-1))]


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


def _coverage(size, text, weight, w, h, align="center", dx=0, dy=0, squeeze=False):
    """-> fill coverage (h x w floats) of text centred in a w x h box (OVER-sampled, then averaged down).
    squeeze: text wider than the box (less 4 px) is narrowed sideways to fit (legal lines)."""
    font = ImageFont.truetype(str(FONT[weight]), size * OVER)
    tw = font.getlength(text) / OVER
    if squeeze and tw > w - 4:
        wide, _ = _coverage(size, text, weight, int(tw) + 6, h, "center", 0, dy)
        im = Image.fromarray((wide * 255).astype(np.uint8)).resize((w - 2, h), Image.LANCZOS)
        out = np.zeros((h, w), np.float32)
        out[:, 1:w - 1] = np.asarray(im, dtype=np.float32) / 255
        return out, font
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


def _sample(pal, boxes):
    """(fill, outline) of the JP lettering in index boxes, by depth (4-neighbour erosion steps from see-through):
    outline = the commonest colour at depth 1, fill = the commonest colour of the deepest level holding at least
    10% of the deepest-but-one's pixels (strokes are thin: the core is a few pixels)."""
    op = np.array([p[3] > 200 for p in pal])
    levels = []                             # levels[k] = indices at depth k + 1
    for b in boxes:
        o, k = op[b], 0
        while o.any():
            pad = np.pad(o, 1, constant_values=False)
            inner = o & pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:]
            if len(levels) <= k:
                levels.append([])
            levels[k].append(b[o & ~inner])
            o, k = inner, k + 1
    levels = [np.concatenate(v) for v in levels]
    out = np.bincount(levels[0]).argmax()
    core = [v for v in levels[1:] if v.size] or levels
    deep = next((v for v in reversed(core) if v.size * 10 >= core[max(0, len(core) - 2)].size), core[-1])
    fill = np.bincount(deep).argmax()
    if fill == out and len(levels) > 1:
        rest = levels[0][levels[0] != fill]
        out = np.bincount(rest).argmax() if rest.size else out
    return pal[fill], pal[out]


def _art_rect(pal, idx, w, spec):
    """`art` spec: composite an RGBA picture (tools/logo.py ART[name](w, h), or logo.letters for `letters`) into
    spec's rect over: see-through (`under: clear`), diffusion from the rect border (`inpaint`), or the old pixels
    (`keep`, the default: the picture covers them only where it has ink)."""
    import logo
    x0, y0, rw, rh = spec["rect"]
    full = np.frombuffer(bytes(idx), dtype=np.uint8).reshape(-1, w).copy()
    box = full[y0:y0 + rh, x0:x0 + rw]
    colours = np.array(pal, dtype=np.float32)
    pv = np.concatenate([colours[:, :3] * colours[:, 3:4] / 255, colours[:, 3:4]], axis=-1)  # premultiplied
    if spec.get("letters"):
        colour = spec.get("colour")
        if colour is None:      # the JP sprite's commonest opaque colour
            ops = box[np.array([pal[i][3] > 200 for i in range(len(pal))])[box]]
            colour = pal[np.bincount(ops).argmax()][:3]
        pic = logo.letters(spec["letters"], tuple(int(c) for c in colour), rw, rh)
    else:
        pic = spec["pic"](rw, rh) if spec.get("pic") else logo.ART[spec["art"]](rw, rh)
    p = np.asarray(pic, dtype=np.float32)
    alpha = p[..., 3] / 255 * spec.get("opacity", 1)
    def rows():     # each row = its median colour over columns `ref` (x0, x1) of the texture: a vertical gradient
        ref = pv[full[y0:y0 + rh, spec["ref"][0]:spec["ref"][1]]]
        return np.broadcast_to(np.median(ref, axis=1)[:, None, :], (rh, rw, 4))
    def erase():    # repaint only the JP strokes (spec["erase"]: RGBA h x w x 4 -> mask, grown by `grow` px)
        hole = _ring(spec["erase"](colours[box]).astype(np.float32), spec.get("grow", 1)) > 0
        return _diffuse(pv[box], smooth=spec.get("smooth", 200), known=~hole)
    under = {"clear": lambda: np.zeros((rh, rw, 4)), "inpaint": lambda: _diffuse(pv[box], smooth=400),
             "keep": lambda: pv[box], "rows": rows, "erase": erase}[spec.get("under", "keep")]()
    want = np.concatenate([p[..., :3] * alpha[..., None] + under[..., :3] * (1 - alpha[..., None]),
                           (alpha * 255 + under[..., 3] * (1 - alpha))[..., None]], axis=-1)
    d = ((want.reshape(-1, 1, 4) - pv[None]) ** 2).sum(-1)
    full[y0:y0 + rh, x0:x0 + rw] = d.argmin(1).astype(np.uint8).reshape(rh, rw)
    return full.reshape(-1).tobytes()


def letter(pal, idx, w, spec):
    """Letter spec's rect, or each of its glyph cells (`cells`: see _cell_layout)."""
    if spec.get("art") or spec.get("letters") or spec.get("pic"):
        return _art_rect(pal, idx, w, spec)
    if not spec.get("cells"):
        return _letter_rect(pal, idx, w, spec)
    cw, ch = spec.get("cw", 24), spec.get("ch", 24)
    full = np.frombuffer(bytes(idx), dtype=np.uint8).reshape(-1, w)
    fill, edge = _sample(pal, [full[y:y + ch, x:x + cw] for x, y in spec["cells"]])  # from all JP cells
    for (cx, cy), cov in zip(spec["cells"], _cell_layout(spec, ch)):
        idx = _letter_rect(pal, idx, w, dict(spec, rect=(cx, cy, cw, ch), cov=cov, cells=None,
                                             fill=spec.get("fill") or fill, outline=spec.get("outline") or edge))
    return idx


def _diffuse(px, smooth=0, known=None):
    """Fill a box (h x w x 4) from its 1 px border inward: each unknown pixel takes the mean of its known
    4-neighbours, ring by ring (typeset.inpaint's diffusion, whole box); then `smooth` harmonic steps.
    known: a mask of the pixels to keep (the rest is filled from them) instead of the border."""
    h, w, _ = px.shape
    cur = px.astype(np.float64).copy()
    if known is None:
        known = np.zeros((h, w), bool)
        known[0], known[-1], known[:, 0], known[:, -1] = True, True, True, True
    known = known.copy()
    hole = ~known
    if not known.any():
        raise ValueError("inpaint: no known pixel in the rect")
    while not known.all():
        acc, n = np.zeros_like(cur), np.zeros((h, w))
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k = np.zeros((h, w), bool)
            v = np.zeros_like(cur)
            ys, yd = (slice(0, h - dy), slice(dy, h)) if dy >= 0 else (slice(-dy, h), slice(0, h + dy))
            xs, xd = (slice(0, w - dx), slice(dx, w)) if dx >= 0 else (slice(-dx, w), slice(0, w + dx))
            k[yd, xd], v[yd, xd] = known[ys, xs], cur[ys, xs]
            acc += v * k[..., None]
            n += k
        new = ~known & (n > 0)
        cur[new] = acc[new] / n[new][:, None]
        known |= new
    if smooth:      # harmonic fill (Jacobi steps on the inside): no streaks from bright border pixels (stars)
        inside = hole.copy()
        inside[0], inside[-1], inside[:, 0], inside[:, -1] = False, False, False, False
        for _ in range(smooth):
            avg = (np.roll(cur, 1, 0) + np.roll(cur, -1, 0) + np.roll(cur, 1, 1) + np.roll(cur, -1, 1)) / 4
            cur[inside] = avg[inside]
    return cur


def _letter_rect(pal, idx, w, spec):
    """Clear spec's rect (the background index: the rect's most common index at its border) and letter its text."""
    x0, y0, rw, rh = spec["rect"]
    full = np.frombuffer(bytes(idx), dtype=np.uint8).reshape(-1, w).copy()
    box = full[y0:y0 + rh, x0:x0 + rw]
    colours = np.array(pal, dtype=np.float32)
    if spec.get("fill") and spec.get("outline"):
        fill, edge = spec["fill"], spec["outline"]
    elif spec.get("sample") == "lum":       # text on an opaque plate: brightest = fill, darkest = outline
        lum = {i: sum(pal[i][:3]) for i in np.unique(box) if pal[i][3] > 200}
        fill, edge = pal[max(lum, key=lum.get)], pal[min(lum, key=lum.get)]
        if spec.get("swap"):                # dark lettering, light rim
            fill, edge = edge, fill
    else:                                  # text on see-through: _sample
        fill, edge = _sample(pal, [box])
    fill, edge = np.array(fill, dtype=np.float32), np.array(edge, dtype=np.float32)
    border = np.concatenate([box[0], box[-1], box[:, 0], box[:, -1]])
    bg = np.bincount(border).argmax()
    cov = spec.get("cov")
    if cov is None:
        cov, _ = _coverage(spec["size"], spec["text"], spec.get("weight", "bold"), rw, rh,
                           spec.get("align", "center"), spec.get("dx", 0), spec.get("dy", 0), spec.get("squeeze", False))
    ring = _ring(cov, spec.get("ring", 1)) if spec.get("ring", 1) else cov
    a_fill, a_ring = cov, ring * (1 - cov)
    alpha = a_fill + a_ring
    rgb = (fill[None, None, :3] * a_fill[..., None] + edge[None, None, :3] * a_ring[..., None])
    pv = np.concatenate([colours[:, :3] * colours[:, 3:4] / 255, colours[:, 3:4]], axis=-1)  # premultiplied
    if spec.get("inpaint"):     # text on art: diffuse the rect's border pixels inward (premultiplied RGBA)
        under = _diffuse(pv[box], smooth=spec.get("smooth", 0))
    else:                       # flat: the background index
        under = np.broadcast_to(pv[bg], (rh, rw, 4))
    # composite over the background (premultiplied), then nearest palette entry
    out_a = alpha * 255 + under[..., 3] * (1 - alpha)
    out_rgb = rgb + under[..., :3] * (1 - alpha[..., None])
    want = np.concatenate([out_rgb, out_a[..., None]], axis=-1)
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
    # one fill/outline per texture for its plain rect labels, sampled over all of them
    plain = [s for s in specs if not s.get("cells") and s.get("sample") != "lum" and not s.get("fill")
             and not s.get("art") and not s.get("letters") and not s.get("pic")]
    if plain:
        full = np.frombuffer(bytes(idx), dtype=np.uint8).reshape(-1, w)
        fill, edge = _sample(pal, [full[y:y + rh, x:x + rw] for x, y, rw, rh in (s["rect"] for s in plain)])
        specs = [dict(s, fill=fill, outline=edge) if s in plain else s for s in specs]
    for spec in specs:
        idx = letter(pal, idx, w, spec)
    idx = bytes(idx)
    lin = bytes(idx[i] | idx[i + 1] << 4 for i in range(0, len(idx), 2)) if bpp == 4 else idx
    d[p + pal_len:p + pal_len + pix_len] = tth.swizzle(lin, w, h, bpp)
    return bytes(d)


def apply(archives):
    """Letter every SPECS texture in the unpacked archives (edited in place). -> set of archive names changed."""
    changed = set()
    credits.prepare(get_tth(archives, "data_0071_002_0"))
    for name, specs in SPECS.items():
        put_tth(archives, name, edit(get_tth(archives, name), locate(name)[3], specs))
        changed.add(locate(name)[0])
    for name, edits in PATCHES.items():
        a, f, s = name.split("_")
        tex = f"{name}_0"                               # locate() form: archive_file_sub_image
        if callable(edits):
            edits = edits(archives)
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
    credits.prepare(get_tth(archives, "data_0071_002_0"))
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
