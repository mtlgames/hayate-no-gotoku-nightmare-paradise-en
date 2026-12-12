"""lba.py: the game's file tables (cmn.bin HED tables) and the .lba archives they index.

cmn.bin is a PAC (see pac_split): u32 count, then count+1 u32 offsets; entries 0-3 are HED tables.
HED: b'HED\\0', 05 06 06 00, u32 count, u32 0, then count+1 u32 byte offsets from 0x10 (file i = [t[i], t[i+1]));
offsets are 0x800-aligned. HED0 -> data.lba, HED1 -> data2.lba, HED2 -> data3.lba, HED3 -> bgm.lba.

    python -X utf8 tools/lba.py list            # per archive: count, magic histogram
    python -X utf8 tools/lba.py x OUTDIR        # unpack every archive to OUTDIR/<archive>/<nnnn>.<ext>
"""
import collections
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "work" / "iso" / "PSP_GAME" / "USRDIR" / "data"
ARCHIVES = ["data", "data2", "data3", "bgm"]


def pac_split(d):
    """u32 count, count+1 u32 offsets (relative to the PAC start) -> list of bytes. None if it doesn't parse."""
    if len(d) < 8:
        return None
    n = struct.unpack_from("<I", d, 0)[0]
    if not 0 < n < 4096 or 4 + 4 * (n + 1) > len(d):
        return None
    offs = struct.unpack_from("<%dI" % (n + 1), d, 4)
    if offs[0] != 4 + 4 * (n + 1) and offs[0] != ((4 + 4 * (n + 1) + 15) & ~15) and offs[0] != 0x20:
        return None
    if any(offs[i] > offs[i + 1] for i in range(n)) or offs[-1] > len(d):
        return None
    return [d[offs[i]:offs[i + 1]] for i in range(n)]


def hed_tables(cmn):
    subs = pac_split(cmn)
    out = []
    for sub in subs[:4]:
        assert sub[:4] == b"HED\0", sub[:8]
        cnt = struct.unpack_from("<I", sub, 8)[0]
        out.append(list(struct.unpack_from("<%dI" % (cnt + 1), sub, 0x10)))
    return out


def files(data_dir=DATA):
    """{archive: [bytes,...]} for every .lba."""
    tabs = hed_tables((data_dir / "cmn.bin").read_bytes())
    res = {}
    for name, tab in zip(ARCHIVES, tabs):
        blob = (data_dir / f"{name}.lba").read_bytes()
        assert tab[-1] == len(blob), (name, hex(tab[-1]), hex(len(blob)))
        res[name] = [blob[tab[i]:tab[i + 1]] for i in range(len(tab) - 1)]
    return res


def magic(b):
    m = b[:4]
    if m[:3] in (b"TTH", b"HED", b"sce", b"RIF"):
        return m[:3].decode()
    if pac_split(b):
        return "pac"
    if m.isascii() and m.strip(b"\0").isalnum():
        return m.strip(b"\0").decode().lower()
    return "bin"


def main(argv):
    if argv[:1] == ["list"]:
        for name, fl in files().items():
            h = collections.Counter(magic(f) for f in fl)
            print(name, len(fl), dict(h.most_common()))
    elif argv[:1] == ["x"] and len(argv) == 2:
        out = Path(argv[1])
        for name, fl in files().items():
            (out / name).mkdir(parents=True, exist_ok=True)
            for i, f in enumerate(fl):
                (out / name / f"{i:04d}.{magic(f)}").write_bytes(f)
        print("unpacked to", out)
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
