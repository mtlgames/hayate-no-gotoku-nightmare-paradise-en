"""glyphmatch.py: first-guess character for every font cell by matching against system fonts (recon helper).

A guess only: every cell is then checked by eye on labelled sheets (tools/font.py sheet) and by script context.

    python -X utf8 tools/glyphmatch.py OUT.tsv      # n, best, score, 2nd, score2
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import font  # noqa: E402

N = 24  # normalised size


def candidates():
    chars = set()
    for hi in range(0x81, 0xA0):
        for lo in range(0x40, 0xFD):
            try:
                chars.add(bytes([hi, lo]).decode("cp932"))
            except UnicodeDecodeError:
                pass
    for hi in range(0xE0, 0xEB):
        for lo in range(0x40, 0xFD):
            try:
                chars.add(bytes([hi, lo]).decode("cp932"))
            except UnicodeDecodeError:
                pass
    for c in range(0x21, 0x7F):
        chars.add(chr(c))
    chars.update("♪♥☆★…〜～")
    return sorted(c for c in chars if len(c) == 1)


def norm(a):
    """2D float array -> bbox-cropped, resized NxN, zero-mean unit-norm vector (None if blank)."""
    ys, xs = np.nonzero(a > 0.25)
    if len(ys) == 0:
        return None, None
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    crop = a[y0:y1, x0:x1]
    im = Image.fromarray((crop * 255).astype(np.uint8)).resize((N, N), Image.BILINEAR)
    v = np.asarray(im, dtype=np.float32).ravel()
    v -= v.mean()
    n = np.linalg.norm(v)
    aspect = (x1 - x0) / max(1, (y1 - y0))
    return (v / n if n else None), (aspect, (x1 - x0), (y1 - y0))


def render_char(ch, fnt):
    im = Image.new("L", (64, 64), 0)
    ImageDraw.Draw(im).text((8, 4), ch, font=fnt, fill=255)
    return np.asarray(im, dtype=np.float32) / 255


def main(argv):
    if len(argv) != 1:
        print(__doc__)
        return 1
    pages = font.load()
    cells = []
    for n in range(font.count(pages)):
        g = np.array(font.glyph(pages, n), dtype=np.float32)
        fill = np.clip((g - 6) / 9, 0, 1)  # bright fill, not the dark outline (indices 0-5 are black)
        cells.append(norm(fill))
    chars = candidates()
    fonts = [ImageFont.truetype("C:/Windows/Fonts/msgothic.ttc", 40), ImageFont.truetype("C:/Windows/Fonts/YuGothM.ttc", 40)]
    mats, metas = [], []
    for fnt in fonts:
        vs, ms = [], []
        for ch in chars:
            v, m = norm(render_char(ch, fnt))
            vs.append(v if v is not None else np.zeros(N * N, np.float32))
            ms.append(m)
        mats.append(np.stack(vs))
        metas.append(ms)
    with open(argv[0], "w", encoding="utf-8", newline="\n") as f:
        f.write("n\tbest\tscore\tsecond\tscore2\n")
        for n, (v, m) in enumerate(cells):
            if v is None:
                f.write(f"{n}\t \t1\t\t\n")
                continue
            score = np.maximum(mats[0] @ v, mats[1] @ v)
            # penalise aspect mismatch (punctuation and small kana)
            asp = np.array([abs(np.log((mm[0] if mm else 1) / m[0])) if mm else 9 for mm in metas[0]])
            score = score - 0.15 * asp
            # size: small glyphs (dots, small kana) vs full
            order = np.argsort(-score)[:2]
            f.write(f"{n}\t{chars[order[0]]}\t{score[order[0]]:.3f}\t{chars[order[1]]}\t{score[order[1]]:.3f}\n")
    print("wrote", argv[0])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
