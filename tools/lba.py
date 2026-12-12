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
ISO_DATA = "PSP_GAME/USRDIR/data/"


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


def files(data_dir=DATA, read=None, names=ARCHIVES):
    """{archive: [bytes,...]} for the named .lba archives. `read(filename)` -> bytes overrides reading data_dir
    (build.py reads straight from the ISO)."""
    read = read or (lambda fn: (data_dir / fn).read_bytes())
    tabs = hed_tables(read("cmn.bin"))
    res = {}
    for name, tab in zip(ARCHIVES, tabs):
        if name not in names:
            continue
        blob = read(f"{name}.lba")
        assert tab[-1] == len(blob), (name, hex(tab[-1]), hex(len(blob)))
        res[name] = [blob[tab[i]:tab[i + 1]] for i in range(len(tab) - 1)]
    return res


def pad(b, align):
    return b + b"\0" * (-len(b) % align)


def pac_join(entries, align=0x20):
    """Inverse of pac_split for cmn.bin: header and every entry but the last zero-padded to `align` (the last
    offset is the end of the last entry's data; cmn.bin's 0x800 tail padding comes after it)."""
    entries = [pad(e, align) for e in entries[:-1]] + entries[-1:]
    head = pad(struct.pack("<I", len(entries)) + b"\0" * 4 * (len(entries) + 1), align)
    offs = [len(head)]
    for e in entries:
        offs.append(offs[-1] + len(e))
    head = struct.pack("<I%dI" % len(offs), len(entries), *offs) + head[4 + 4 * len(offs):]
    return head + b"".join(entries)


def hed_build(tab):
    """HED table for a list of count+1 byte offsets; zero-padded to 0x20 like the originals."""
    cnt = len(tab) - 1
    return pad(b"HED\0" + bytes([5, 6, 6, 0]) + struct.pack("<II%dI" % len(tab), cnt, 0, *tab), 0x20)


def lba_join(fl):
    """Files -> (.lba bytes, HED offsets). Each file zero-padded to 0x800 (the originals' slots already are)."""
    fl = [pad(f, 0x800) for f in fl]
    tab = [0]
    for f in fl:
        tab.append(tab[-1] + len(f))
    return b"".join(fl), tab


def pack(cmn, archives):
    """Rebuild cmn.bin and the archives named in `archives` ({name: [file bytes]}).
    Returns {iso path: bytes}; archives not named keep their bytes and HED table."""
    subs = pac_split(cmn)
    out = {}
    for k, name in enumerate(ARCHIVES):
        if name in archives:
            blob, tab = lba_join(archives[name])
            subs[k] = hed_build(tab)
            out[ISO_DATA + f"{name}.lba"] = blob
    out[ISO_DATA + "cmn.bin"] = pad(pac_join(subs), 0x800)
    return out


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
