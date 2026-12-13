"""uvscan.py: find sprite layout records in PAC subs (read-only).

    python -X utf8 tools/uvscan.py work/lba/data/0057.pac [--tw 256 --th 64] [--sub N]

A layout record (docs/status.md, gfx.py PATCHES) is 8 little-endian floats, the 4 UV corners of a texture rect
(u0 v0, u1 v0, u0 v1, u1 v1) over a power-of-two texture size, usually followed by the sprite's x, y floats.
Prints sub, offset, the rect in texels (x, y, w, h) and the two floats after it."""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lba  # noqa: E402


def scan(b, tw, th):
    out = []
    for o in range(0, len(b) - 40, 4):
        f = struct.unpack_from("<10f", b, o)
        u0, v0, u1, v0b, u0b, v1, u1b, v1b = f[:8]
        if not (u0 == u0b and u1 == u1b and v0 == v0b and v1 == v1b and 0 <= u0 < u1 <= 1 and 0 <= v0 < v1 <= 1):
            continue
        r = (u0 * tw, v0 * th, (u1 - u0) * tw, (v1 - v0) * th)
        if all(abs(x - round(x)) < 1e-3 for x in r):
            out.append((o, tuple(round(x) for x in r), f[8], f[9]))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pac")
    ap.add_argument("--tw", type=int, default=256)
    ap.add_argument("--th", type=int, default=64)
    ap.add_argument("--sub", type=int)
    a = ap.parse_args(argv)
    subs = lba.pac_split(Path(a.pac).read_bytes())
    for i, s in enumerate(subs):
        if a.sub is not None and i != a.sub:
            continue
        for o, r, x, y in scan(s, a.tw, a.th):
            print(i, hex(o), *r, f"{x:g}", f"{y:g}", sep="\t")


if __name__ == "__main__":
    sys.exit(main())
