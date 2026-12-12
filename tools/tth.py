"""tth.py: the game's TTH texture container.

Layout (verified by decoding data.lba fonts and title art):
  0x00 b'TTH\\0', u32 0x110, u32 count, u32 0
  0x10 count x {u32 hash, u32 offset (from the data start), u32 fmt, u16 w, u16 h}
  then {u32 0xFFFFFFFF, u32 data size, 8 bytes 0}; data starts right after.
  Each image: palette (RGBA8888) then pixels, PSP-swizzled, always (no flag; see decode).
  fmt 2, 3 = 4bpp (16-entry palette, low nibble first), fmt 4, 5 = 8bpp (256-entry palette),
  fmt 0x80000008 = 16bpp direct colour, no palette (decoded as RGBA5551: guess).

    python -X utf8 tools/tth.py png FILE.TTH OUTDIR      # one PNG per image
"""
import struct
import sys
from pathlib import Path

DIRECT16 = 0x80000008  # 16 bpp direct colour, no palette (data3 0029-0154, paired with a fmt 4 image)
BPP = {2: 4, 3: 4, 4: 8, 5: 8, DIRECT16: 16}


def parse(d):
    assert d[:4] == b"TTH\0", d[:4]
    cnt = struct.unpack_from("<I", d, 8)[0]
    ents = [struct.unpack_from("<IIIHH", d, 0x10 + 16 * i) for i in range(cnt)]
    term = 0x10 + 16 * cnt
    assert struct.unpack_from("<I", d, term)[0] == 0xFFFFFFFF
    size = struct.unpack_from("<I", d, term + 4)[0]
    base = term + 16
    return ents, base, size


def image_span(fmt, w, h):
    bpp = BPP[fmt]
    return (0 if bpp == 16 else 4 * (1 << bpp)), w * h * bpp // 8


def rgba5551(v):
    return ((v & 31) * 255 // 31, (v >> 5 & 31) * 255 // 31, (v >> 10 & 31) * 255 // 31, 255 if v >> 15 else 0)


def _blocks(w, h, bpp):
    """Linear byte offsets of the 16-byte rows in PSP swizzle order: 16-byte x 8-row blocks, left to right, then
    the next 8 rows (a last block row of fewer than 8 rows holds just those rows). None if a row is under 16 bytes."""
    stride = w * bpp // 8
    if stride < 16 or stride % 16:
        return None
    return [(by + r) * stride + bx * 16
            for by in range(0, h, 8) for bx in range(stride // 16) for r in range(min(8, h - by))]


def unswizzle(raw, w, h, bpp):
    offs = _blocks(w, h, bpp)
    if offs is None:
        return raw
    out = bytearray(len(raw))
    for i, o in enumerate(offs):
        out[o:o + 16] = raw[16 * i:16 * i + 16]
    return bytes(out)


def swizzle(lin, w, h, bpp):
    offs = _blocks(w, h, bpp)
    if offs is None:
        return lin
    return b"".join(lin[o:o + 16] for o in offs)


def decode(d, swizzled=True):
    """-> list of (hash, fmt, w, h, palette[list of RGBA tuples], indices[bytes, one per pixel]).
    Every TTH image in the game is swizzled (checked 2026-12-13: all 2214 images a colour metric was sure about, and
    every 'linear' pick looked at was a misjudged or near-empty image); swizzled=False shows the raw layout."""
    ents, base, _ = parse(d)
    out = []
    for hsh, off, fmt, w, h in ents:
        pal_len, pix_len = image_span(fmt, w, h)
        p = base + off
        pal = [tuple(d[p + 4 * i:p + 4 * i + 4]) for i in range(pal_len // 4)]
        raw = d[p + pal_len:p + pal_len + pix_len]
        if swizzled:
            raw = unswizzle(raw, w, h, BPP[fmt])
        if BPP[fmt] == 16:  # pal None, idx = one RGBA tuple per pixel
            out.append((hsh, fmt, w, h, None, [rgba5551(v) for v in struct.unpack("<%dH" % (w * h), raw)]))
            continue
        if BPP[fmt] == 4:
            idx = bytearray(w * h)
            idx[0::2] = bytes(b & 15 for b in raw)
            idx[1::2] = bytes(b >> 4 for b in raw)
        else:
            idx = bytearray(raw)
        out.append((hsh, fmt, w, h, pal, bytes(idx)))
    return out


def to_png(img, path):
    from PIL import Image
    hsh, fmt, w, h, pal, idx = img
    im = Image.new("RGBA", (w, h))
    im.putdata(idx if pal is None else [pal[i] for i in idx])
    im.save(path)


def main(argv):
    sw = "--linear" not in argv
    argv = [a for a in argv if a != "--linear"]
    if argv[:1] == ["png"] and len(argv) == 3:
        d = Path(argv[1]).read_bytes()
        out = Path(argv[2])
        out.mkdir(parents=True, exist_ok=True)
        for i, img in enumerate(decode(d, sw)):
            p = out / f"{Path(argv[1]).stem}_{i}_{img[0]:08x}.png"
            to_png(img, p)
            print(p, img[1], img[2], img[3])
        return 0
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
