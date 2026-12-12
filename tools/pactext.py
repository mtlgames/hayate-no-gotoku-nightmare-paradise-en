"""pactext.py: find glyph-coded text (u16 0x8000|cell, 0x000F breaks) in non-script files, and how it is addressed.

    python -X utf8 tools/pactext.py scan [ARCHIVE]     # per file/sub-file: runs, strings, addressing guess
    python -X utf8 tools/pactext.py show ARCHIVE FILE SUB   # every run in one sub-file, decoded

A run = 2+ consecutive u16 text codes starting at an even offset. Addressing guess per sub-file: 'ptr' when most
run starts appear as u32 values (offsets from the sub-file start) in the same sub-file, 'stride N' when runs start
at a fixed spacing, else '?'.
"""
import collections
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import cells  # noqa: E402
import lba  # noqa: E402

NCELLS = 1797


def is_code(v):
    return v == 0x000F or (v & 0x8000 and (v & 0x7FFF) < NCELLS and v != 0x8000)


def runs(b, minlen=2):
    out = []
    n = len(b) // 2
    vals = struct.unpack_from("<%dH" % n, b)
    i = 0
    while i < n:
        if is_code(vals[i]) and vals[i] != 0xF:
            j = i
            while j < n and is_code(vals[j]):
                j += 1
            if j - i >= minlen:
                out.append((2 * i, vals[i:j]))
            i = j
        else:
            i += 1
    return out


def decode(codes, T):
    return "".join("/" if v == 0xF else T.get(v & 0x7FFF, "?") for v in codes)


def addressing(b, rs):
    if not rs:
        return ""
    words = collections.Counter(struct.unpack_from("<%dI" % (len(b) // 4), b))
    hits = sum(1 for o, _ in rs if words.get(o))
    if hits >= 0.6 * len(rs):
        return f"ptr {hits}/{len(rs)}"
    gaps = collections.Counter(rs[i + 1][0] - rs[i][0] for i in range(len(rs) - 1))
    if gaps:
        g, c = gaps.most_common(1)[0]
        if c >= 0.6 * (len(rs) - 1):
            return f"stride {g:#x} ({c}/{len(rs) - 1})"
    return f"? ptr {hits}/{len(rs)}"


def items(arch):
    fl = [(lba.DATA / "cmn.bin").read_bytes()] if arch == "cmn" else lba.files()[arch]
    for i, f in enumerate(fl):
        if f[:3] in (b"sce", b"TTH", b"RIF"):
            continue
        subs = lba.pac_split(f)
        if subs and len(subs) > 1:
            for k, s in enumerate(subs):
                yield i, k, s
        else:
            yield i, None, f


def main(argv):
    T = cells.load()
    if argv[:1] == ["scan"]:
        for arch in argv[1:] or ["data"]:
            for i, k, b in items(arch):
                if b[:3] == b"TTH":
                    continue
                rs = runs(b)
                big = [r for r in rs if len(r[1]) >= 3]
                if len(big) < 2:
                    continue
                sample = " | ".join(decode(c, T) for _, c in big[:3])
                print(f"{arch} {i:04d} {'' if k is None else k:>3} len={len(b):#7x} runs={len(rs):4d} "
                      f"{addressing(b, rs):18s} {sample[:70]}")
    elif argv[:1] == ["show"] and len(argv) == 4:
        arch, i, k = argv[1], int(argv[2]), argv[3]
        f = lba.files()[arch][i]
        b = f if k == "-" else lba.pac_split(f)[int(k)]
        for o, c in runs(b):
            print(f"{o:#07x} {len(c):3d} {decode(c, T)}")
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
