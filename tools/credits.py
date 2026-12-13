"""credits.py: the staff roll in English (D3), for gfx.py.

The staff roll (data.lba 0071) draws each credit line as its own sprite: an ANM record in PAC sub 3 shows one rect of
one texture of sub 2 (data_0071_002_5..14, picked by the texture's name hash 0x10 bytes before the UV floats) at a
quad as big as the rect, centred on the line's anchor (records: tools/uvscan.py, docs/re/graphics.md). Lines are
centred on screen, so each English line is drawn centred in a whole row slot of its texture and every record that
showed a JP line of that slot gets the slot's width: UV u0..u1 = the slot, quad x = the old quad's centre +- w/2.
The V range and quad y stay as they were. Rows no record shows (cut staff) are redrawn too.

Headers (yellow, textures 5 and 6) had a star sprite on each side, placed by the game at fixed offsets made for the
JP widths (not from the quad: widening the quad left them in place), so the English headers would run under them.
The star (tex 5 at 233,57) is cleared and drawn into each header sprite instead, on both sides of its English text.

Names: Western order (D1); cast = the actors' usual romaji; staff in Hepburn without macrons (D2); readings that
are guesses are listed in docs/polish.md (Credits).
"""
import struct
from pathlib import Path

from PIL import ImageFont

FONT = Path(__file__).resolve().parents[1] / "fonts" / "MPLUSRounded1c-Medium.ttf"
# texture -> (width, power-of-two height, size, rows); a row = (y, h, [(x0, x1, English[, src x]), ...])
_W = {5: (256, 128), 6: (256, 512), 7: (256, 512), 8: (512, 128), 9: (256, 512), 10: (128, 512), 11: (256, 512),
      12: (256, 512), 13: (128, 512), 14: (256, 512)}
_H = {5: 128, 6: 504, 7: 512, 8: 120, 9: 504, 10: 384, 11: 504, 12: 264, 13: 360, 14: 384}   # real heights
SIZE = {5: 16, 6: 16, 7: 13, 8: 15, 9: 15, 10: 15, 11: 15, 12: 15, 13: 15, 14: 15}
HEADERS = (5, 6)
STAR = (233, 57, 22, 22)        # tex 5 rect of the header star
_STAR_GAP = 3                   # px between the text and each star
_star = {}                      # "rgba": the star picture, set by prepare()


def _col(texw, y0, pitch, h, names, x0=1):
    return [(y0 + pitch * i, h, [(x0, texw - 1, n)]) for i, n in enumerate(names) if n is not None]


def _two(y0, pitch, h, left, right):
    rows = []
    for i in range(max(len(left), len(right))):
        slots = []
        if i < len(left) and left[i]:
            slots.append((1, 128, left[i]))
        if i < len(right) and right[i]:
            slots.append((129, 255, right[i]))
        rows.append((y0 + pitch * i, h, slots))
    return rows


ROLES = ["Original Story", None, "Staff", "Production & Copyright", "Planning Unit", "Programming Unit",
         "Design Unit", "Sound Unit", "Product Design", "Promotion", "Web Production", "Debugging",
         "Production Support", "Special Thanks", "Supervision", "Production Manager", "Director", "Chief Director",
         "Assistant Producer", "Producer", "Executive Producer"]
_ROLE_Y = [2, 26, 49, 72, 97, 121, 145, 169, 193, 217, 241, 265, 289, 313, 337, 361, 385, 409, 433, 457, 481]

ROWS = {
    5: [(81, 23, [(1, 255, "Assistant Producer")]), (105, 22, [(1, 255, "Chief Producer")])],
    6: [(y, 23, [(1, 255, t)]) for y, t in zip(_ROLE_Y, ROLES) if t]
       + [(26, 23, [(1, 96, "Cast", 1), (96, 255, "General Manager", 81)])],
    7: [(1, 16, [(1, 159, "Planning"), (159, 255, "J.C.STAFF")]),
        (17, 16, [(1, 159, "Scenario"), (159, 255, "Defa")])]
       + _col(256, 33, 16, 16, [
           "Main Programming", "System Programming", "Designer Management", "2D Chief Designer", "2D Designer",
           "Background Designer", "3D Chief Designer", "3D Designer", "Motion Designer", "Motion Capture Direction",
           "Motion Capture Engineer", "Motion Actor", "Chief Sound Producer", "Sound Producer", "Sound Director",
           "Sound Engineer", "Sound Composer", "Shogakukan Inc.", "Shogakukan-Shueisha Productions Co., Ltd.",
           "81 Produce Co., Ltd.", "J.C.STAFF Co., Ltd.", "Bic Studio Ltd."])
       + [(385, 16, [(1, 104, "REMIC"), (104, 255, "mode-Duo Ltd.")])]
       + _col(256, 401, 16, 16, ["ATELIER MUSA", "Edge Works Co., Ltd.", "Plaza Anoppo", "Studio Ibuki Co., Ltd.",
                                 "Stardus 21 Ltd.", "Flare Wave Ltd.", "HuneX Co., Ltd."]),
    8: [(1, 23, [(1, 300, "Kenjiro Hata (Weekly Shonen Sunday)"),
                 (300, 404, "Key Animation"), (404, 511, "Masaki Sakai")]),
        (25, 23, [(1, 300, "Konami Digital Entertainment Co., Ltd."), (300, 404, "In-Betweens"),
                  (404, 511, "Yuko Okura")]),
        (49, 23, [(1, 300, "Takashi Kumagai (Shonen Sunday Editors)"), (300, 404, "Color Design"),
                  (404, 511, "Shinya Nakazato")]),
        (73, 23, [(1, 300, "Animation & Event CG Production"), (300, 404, "Ink & Paint")]),
        (97, 23, [(1, 125, "Animation Director", 1), (125, 300, "Weekly Shonen Sunday Editors", 80),
                  (300, 511, "Background Art")])],
    9: _col(256, 1, 24, 24, [
        "Hayate Ayasaki … Ryoko Shiraishi", "Nagi Sanzenin … Rie Kugimiya", "Maria … Rie Tanaka",
        "Hinagiku Katsura … Shizuka Ito", "Isumi Saginomiya … Miyu Matsuki", "Sakuya Aizawa … Kana Ueda",
        "Wataru Tachibana … Marina Inoue", "Saki Kijima … Saki Nakajima", "Ayumu Nishizawa … Mikako Takahashi",
        "Yukiji Katsura … Hitomi Nabatame", "Izumi Segawa … Sayuri Yahagi", "Miki Hanabishi … Eri Nakao",
        "Risa Asakaze … Masumi Asano", "Klaus … Kenta Miyake", "Tama … Jurota Kosugi",
        "Heavenly Voice … Norio Wakamoto", "Mikage Watarase … Megumi Nakajima"])
       + _col(256, 417, 16, 16, ["Basiscape Ltd.", "KDE-J Monitoring Group", "Digital Hearts Co., Ltd.",
                                 "Winds Co., Ltd."])
       + [(481, 23, [(1, 255, "Eight … Rina Sato")])],
    10: _col(128, 1, 24, 24, [
        "Madoka Kusunoki", "Munehiro Tada", "Tomohiro Kaneko", "Hajime Utashima", "Tatsuya Ota", "Kai Kurokawa",
        "Seiko Takagi", "Kazuhisa Okamoto", "Yasuyuki Hatto", "Minoru Takamuku", "Yoichiro Tanno", "Mie Toda",
        "Masakatsu Endo", "Taku Katayama", "Yutaro Takamiya", "Tomoki Matsui"]),
    11: _two(1, 24, 24, [
        "Yoichiro Shimazaki", "Takashi Nakayama", "Eri Kikuchi", "Daisuke Nakagawa", "Shigemi Ikeda",
        "Yukiko Maruyama", "Takuya Ebisawa", "Shuichi Okubo", "Yahiro Takayama", "Masaki Kato", "Yoshimi Mineta",
        "Shizuko Kojima", "Hashira Yamazaki", "Miki Omori", "Seok-gang Song", "Masami Ota", "Chiharu Kono",
        "Yuko Doi", "Mai Hamako", "Shohei Kato", "Teruko Takekoshi"], [
        "Kayoko Tomono", "Masataka Nakashima", "Kaoru Inoue", "Jun Takano", "Mana Ashida", "Natsuki Kato",
        "Hikaru Samejima", "Ken Hatsumi", "Masahiro Miura", "Shinsaku Hashimoto", "Keigo Nakamura",
        "Akira Yamaguchi", "Yumiko Okuda", "Ryuichi Kunisue", "Masato Matsuzaki", "Ayumu Imanishi",
        "Asako Takeuchi", "Tomomi Takemura", "Kana Tsuyuki", "Masanobu Kanno"]),
    12: _two(1, 24, 24, [
        "Hideyuki Suzuki", "Ayumu Kashiwazaki", "Nobuyuki Agena", "Tsutomu Watanabe", "Hideaki Miyamoto",
        "Barbara Aki", "Masatoshi Moriwaki", "Tomohisa Kuraya", "Atsushi Sato", "Kiyoko Kumasaka",
        "Kenko Yonedo"], [
        "Takashi Komori", "Naohiko Furuichi", "Asako Takano", "Ryosuke Toriyama", "Ken Ogawara", "Takashi Komori",
        "Katsuhiro Nakayama", "Hidenobu Takahashi", "Takafumi Ueno", "Takumi Yukawa", "Momoyo Fujii"]),
    13: _col(128, 1, 24, 24, [
        "Fumihiko Ariizumi", "Daisuke Iwasaki", "Kazuki Yamanobe", "Tetsuya Katsuzawa", "Yuji Matsukura",
        "Shinichiro Kashiwada", "Jiro Nakagawa", "Katsuhiko Nozawa", "Takashi Kumagai", "Tomomi Osawa",
        "Kazunobu Uchida", "Takuro Eiga", "Hideki Hayakawa", "Katsunori Okita", "Riko Fujisawa"]),
    14: _two(1, 24, 24, [
        "Makoto Tahara", "Mi-jeong Yu", "Minako Yokoigawa", "Yukie Yamazaki", "Naruko Kezuka", "Takahiro Saito",
        "Hiroyuki Hinata", "Fumihiro Okada", "Daisuke Nakayama", "Masayuki Sanada", "Keisuke Sudo"], [
        "Masahiro Fujii", "Yu-sik Jang", "Nobuko Ogino", "Tomoko Kameyama", "Kaori Yamada", "Masanobu Uchida",
        "Ruka Sawano", "Chisa Shibata", "Shiori Shirasaki", "Yuu Suzuki", "Hiromi Takada", "Takae Yamaguchi",
        "Yukiko Ito", "Beom-seon Lee", "Natsumi Sakamoto", "Ayako Minagawa"])
        + [(265, 16, [(1, 128, "Marketing")]), (281, 17, [(1, 128, "Promotion")]), (298, 15, [(1, 128, "Sales")])]
        + _two(313, 24, 24, ["Makoto Murato", "Tomoya Negishi", "Dai Hisamoto"], []),
}


# Widest line drawn: the roll's column is centred near screen x 365 (work/qa/credits_en), so a line wider than this
# runs off the right edge (seen: the cast lines at 254 px). Wider slots are cleared whole and lettered in their middle.
CAP = 220
RIGHT_SLACK = 4
# tex 9's cast lines (24 px rows) sit on brush strokes about 215 px wide: a wider line ran off the stroke onto the
# film strip (visual QA, work/qa/tour/menus/credits_72). They get at most CAST_CAP, all in one smaller size (the two
# longest are squeezed a little: Ayumu 224 -> 190 px). 206 still put Ayumu's "A" on the stroke's left tip beside the
# film strip (visual QA round 4, 0073m286): the line is centred on the JP line's centre, ~9 px left of the stroke's.
CAST_CAP = 190
CAST_SIZE = 12


def _is_cast(n, h):
    return n == 9 and h == 24


def _fit_size(n, h, t):
    return CAST_SIZE if _is_cast(n, h) else _size(n, h)


def _slots():
    """-> [(texture, x0, y, w, h, text, src, clear x0, clear w)], one per slot. x0, w = where the line is lettered
    (and the records' new UV); clear = the whole slot. A slot's records are those whose UV rect starts in the slot,
    or at x = src when the slot was moved (tex 8's last row: the JP role there is only 79 px wide)."""
    out = []
    for n, rows in ROWS.items():
        for y, h, slots in rows:
            for x0, x1, t, *src in slots:
                # the text's own width (so the line stays centred where the JP one was), at most the slot and CAP;
                # headers: + a star and a gap on each side
                w = min(x1 - x0, CAST_CAP if _is_cast(n, h) else CAP,
                        _text_w(t, _fit_size(n, h, t)) + (2 * (STAR[2] + _STAR_GAP) if n in HEADERS else 0))
                out.append((n, x0 + (x1 - x0 - w) // 2, y, w, min(h, _H[n] - y), t, src[0] if src else None,
                            x0, x1 - x0))
    return out


def _align(n, y, x0):
    """How the JP lines of a list line up on screen (work/qa/credits_jp): the company lists (tex 7 from row 305,
    tex 9's small rows) are flush right, the role labels above the names (tex 7, tex 8's role column and 作画監督)
    flush left, the rest centred."""
    if (n == 7 and y >= 300) or (n == 9 and 410 <= y < 478):
        return "right"
    if n == 7 or (n == 8 and (x0 == 300 or (y == 97 and x0 == 1))):
        return "left"
    return "center"


def _size(n, h):
    return SIZE[n] if h > 17 else min(SIZE[n], 12)


def _text_w(text, size):
    return int(ImageFont.truetype(str(FONT), size * 4).getlength(text) / 4) + 6


def prepare(tth_sub):
    """Keep the header star (RGBA) from the original texture before tex 5 is edited."""
    import numpy as np
    from PIL import Image
    import tth
    _, _, w, h, pal, idx = tth.decode(tth_sub)[5]
    x, y, sw, sh = STAR
    a = np.array([pal[i] for i in idx], dtype=np.uint8).reshape(h, w, 4)
    _star["rgba"] = Image.fromarray(a[y:y + sh, x:x + sw].copy(), "RGBA")


def star(w, h):
    from PIL import Image
    im = Image.new("RGBA", (w, h))
    im.paste(_star["rgba"], (0, (h - STAR[3]) // 2))
    return im


def specs():
    """gfx.SPECS entries: texture name -> rect specs (clear each slot, then letter the English centred; headers
    get a star on each side)."""
    out = {}
    for n, x, y, w, h, t, _, cx, cw in _slots():
        size = _fit_size(n, h, t)
        name = f"data_0071_002_{n}"
        out.setdefault(name, []).append({"rect": (cx, y, cw, h), "under": "clear", "art": "none"})
        if n in HEADERS:
            s = STAR[2] + _STAR_GAP
            out[name] += [{"rect": (x + s, y, w - 2 * s, h), "text": t, "size": size, "weight": "medium",
                           "squeeze": True},
                          {"rect": (x, y, STAR[2], h), "pic": star}, {"rect": (x + w - STAR[2], y, STAR[2], h),
                                                                     "pic": star}]
        else:
            out[name].append({"rect": (x, y, w, h), "text": t, "size": size, "weight": "medium", "squeeze": True})
    out["data_0071_002_5"].append({"rect": STAR, "under": "clear", "art": "none"})
    for v in out.values():
        v.sort(key=lambda s: "text" in s or "pic" in s)        # every clear before any lettering
    return out


def _records(anm, hashes):
    """Every sprite record in the ANM sub: (offset of its UV floats, texture index, uv[8], quad[16])."""
    out = []
    for o in range(0x10, len(anm) - 0x60, 4):
        uv = struct.unpack_from("<8f", anm, o)
        if not (uv[1] == uv[3] and uv[0] == uv[4] and uv[2] == uv[6] and uv[5] == uv[7]):
            continue
        if not all(0 <= v <= 1 for v in uv) or uv[2] <= uv[0] or uv[5] <= uv[1]:
            continue
        q = struct.unpack_from("<16f", anm, o + 32)
        if q[2] != 0 or q[3] != 1 or q[7] != 1:
            continue
        h = anm[o - 0x10:o - 0xc]
        if h in hashes:
            out.append((o, hashes[h], uv, q))
    return out


def patches(tth_sub, anm):
    """[(offset, old bytes, new bytes)] for the ANM sub: each record of a credit line gets its slot's width."""
    n = struct.unpack_from("<I", tth_sub, 8)[0]
    hashes = {tth_sub[0x10 + 16 * i:0x14 + 16 * i]: i for i in range(n)}
    slots = _slots()
    out = []
    for o, i, uv, q in _records(anm, hashes):
        if i not in ROWS:
            continue
        tw, th = _W[i]
        ux, vy, vh = uv[0] * tw, uv[1] * th, (uv[5] - uv[1]) * th
        row = [s for s in slots if s[0] == i and s[2] - 3 <= vy < s[2] + s[4] - vh / 2]
        if not row:                 # not a credit line (tex 5's brush strokes and star)
            continue
        hit = [s for s in row if (abs(ux - s[6]) < 2 if s[6] is not None else s[7] <= ux + 1 < s[7] + s[8])]
        assert len(hit) == 1, f"tex {i} record {o:#x} at ({ux:.0f}, {vy:.0f}): {len(hit)} slots"
        x, w = hit[0][1], hit[0][3]
        # centred on the JP line, but never more than RIGHT_SLACK past its right end: the cast lines sit on
        # brushes staggered up to the screen's right edge (work/qa/credits_en), so a wider line grows leftward
        align = _align(i, hit[0][2], hit[0][7])
        c = {"left": q[0] + w / 2, "right": q[4] - w / 2}.get(align, (q[0] + q[4]) / 2)
        if align == "center" and i not in HEADERS:     # headers: their column is centred, with room both sides
            c = min(c, q[4] + RIGHT_SLACK - w / 2)
        new_uv = (x / tw, uv[1], (x + w) / tw, uv[3], x / tw, uv[5], (x + w) / tw, uv[7])
        new_q = list(q)
        for k in (0, 8):
            new_q[k] = c - w / 2
        for k in (4, 12):
            new_q[k] = c + w / 2
        old = anm[o:o + 0x60]
        new = struct.pack("<8f", *new_uv) + struct.pack("<16f", *new_q)
        if new != old:
            out.append((o, old, new))
    return out
