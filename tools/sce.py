"""sce.py: the game's `sce` script files (data.lba 0072-0420). Analysis helpers for recon; phase 4 builds on them.

Layout (see docs/re/text.md):
  0x00 b'sce\\0', u32 0x1000, u32 a, u32 b, ...; at 0x20 a list of `a` u32 offsets; bytecode follows.
  Instruction = u16 0x0010, u16 op, then u32 args (count depends on op); message text inline (u16 codes).

    python -X utf8 tools/sce.py ops               # per op: count, arg-length histogram
    python -X utf8 tools/sce.py jumps             # per op/arg slot: how many values land on an instruction start
    python -X utf8 tools/sce.py dump NNNN         # one file, one instruction per line
"""
import collections
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCE_DIR = ROOT / "work" / "lba" / "data"


def header(d):
    assert d[:4] == b"sce\0", d[:4]
    return struct.unpack_from("<8I", d, 0)


def tokens(d, start=0x20):
    """Split at every 4-aligned u16 0x0010 + nonzero u16 op -> [(offset, op, body bytes)].
    Heuristic: an argument word equal to 0x????0010 would split wrongly; `ops` shows how often lengths vary."""
    marks = [o for o in range(start, len(d) - 3, 4)
             if d[o] == 0x10 and d[o + 1] == 0 and (d[o + 2] or d[o + 3])]
    out = []
    for i, o in enumerate(marks):
        end = marks[i + 1] if i + 1 < len(marks) else len(d)
        out.append((o, struct.unpack_from("<H", d, o + 2)[0], d[o + 4:end]))
    return out


def files():
    for p in sorted(SCE_DIR.glob("*.sce")):
        yield p.stem, p.read_bytes()


def cmd_ops():
    lens = collections.defaultdict(collections.Counter)
    for _, d in files():
        for o, op, body in tokens(d):
            lens[op][len(body)] += 1
    for op in sorted(lens):
        c = lens[op]
        print(f"{op:04x} n={sum(c.values()):6d} lens={dict(c.most_common(6))}")


def cmd_jumps():
    """For each (op, arg index): values that equal an instruction offset, relative to 0, 0x20, or the first op."""
    hits = collections.defaultdict(collections.Counter)
    for _, d in files():
        toks = tokens(d)
        if not toks:
            continue
        starts = {o for o, _, _ in toks}
        first = toks[0][0]
        for o, op, body in toks:
            for k in range(min(len(body) // 4, 8)):
                v = struct.unpack_from("<I", body, 4 * k)[0]
                if v < 0x40 or v >= len(d):
                    hits[(op, k)]["small/out"] += 1
                    continue
                for base, name in ((0, "abs"), (first, "rel_first")):
                    if v + base in starts:
                        hits[(op, k)][name] += 1
                hits[(op, k)]["n"] += 1
    for (op, k), c in sorted(hits.items()):
        n = c["n"]
        best = max(c["abs"], c["rel_first"])
        if n >= 5 and best >= 0.5 * n:
            print(f"op {op:04x} arg{k}: n={n} abs={c['abs']} rel_first={c['rel_first']} small/out={c['small/out']}")


def cmd_dump(name):
    d = (SCE_DIR / f"{name}.sce").read_bytes()
    print("header", " ".join(f"{v:x}" for v in header(d)))
    for o, op, body in tokens(d):
        words = " ".join(f"{v:x}" for v in struct.unpack_from("<%dI" % (len(body) // 4), body))
        print(f"{o:06x} {op:04x} {words[:150]}")


def main(argv):
    if argv[:1] == ["ops"]:
        cmd_ops()
    elif argv[:1] == ["jumps"]:
        cmd_jumps()
    elif argv[:1] == ["dump"] and len(argv) == 2:
        cmd_dump(argv[1])
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
