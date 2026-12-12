"""tth.py: the game's TTH texture container.

Layout (verified by decoding data.lba fonts and title art):
  0x00 b'TTH\\0', u32 0x110, u32 count, u32 0
  0x10 count x {u32 hash, u32 offset (from the data start), u32 fmt, u16 w, u16 h}
  then {u32 0xFFFFFFFF, u32 data size, 8 bytes 0}; data starts right after.
  Each image: palette (RGBA8888) then pixels, row-major, not swizzled.
  fmt 3 = 4bpp (16-entry palette, low nibble first), fmt 5 = 8bpp (256-entry palette).

    python -X utf8 tools/tth.py png FILE.TTH OUTDIR      # one PNG per image
"""
import struct
import sys
from pathlib import Path

BPP = {3: 4, 5: 8}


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
    return 4 * (1 << bpp), w * h * bpp // 8


def unswizzle(raw, w, h, bpp):
    """PSP swizzle: the image is stored as 16-byte x 8-row blocks, block rows left to right."""
    stride = w * bpp // 8
    out = bytearray(len(raw))
    bw = stride // 16
    i = 0
    for by in range(h // 8):
        for bx in range(bw):
            for r in range(8):
                o = (by * 8 + r) * stride + bx * 16
                out[o:o + 16] = raw[i:i + 16]
                i += 16
    return bytes(out)


def roughness(raw, w, h, bpp):
    """Bytes differing from the byte one row below: lower = more image-like (swizzle guess)."""
    stride = w * bpp // 8
    n = min(len(raw) - stride, stride * 64)
    return sum(1 for i in range(0, n, 3) if raw[i] != raw[i + stride])


def swizzle(lin, w, h, bpp):
    stride = w * bpp // 8
    out = bytearray(len(lin))
    i = 0
    for by in range(h // 8):
        for bx in range(stride // 16):
            for r in range(8):
                o = (by * 8 + r) * stride + bx * 16
                out[i:i + 16] = lin[o:o + 16]
                i += 16
    return bytes(out)


def decode(d, swizzled=None):
    """-> list of (hash, fmt, w, h, palette[list of RGBA tuples], indices[bytes, one per pixel]).
    swizzled: None = guess per image (TODO: find the flag), True/False = force."""
    ents, base, _ = parse(d)
    out = []
    for hsh, off, fmt, w, h in ents:
        pal_len, pix_len = image_span(fmt, w, h)
        p = base + off
        pal = [tuple(d[p + 4 * i:p + 4 * i + 4]) for i in range(pal_len // 4)]
        raw = d[p + pal_len:p + pal_len + pix_len]
        if swizzled is None:
            un = unswizzle(raw, w, h, BPP[fmt])
            raw = un if roughness(un, w, h, BPP[fmt]) < roughness(raw, w, h, BPP[fmt]) else raw
        elif swizzled:
            raw = unswizzle(raw, w, h, BPP[fmt])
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
    im.putdata([pal[i] for i in idx])
    im.save(path)


def main(argv):
    sw = True if "--swizzled" in argv else False if "--linear" in argv else None
    argv = [a for a in argv if a not in ("--swizzled", "--linear")]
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
