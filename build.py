"""build.py: rom/hayate_np.iso -> build/hayate_np_en.iso.

Reads cmn.bin and the .lba archives straight from the dump (no work/ unpack needed), applies the edits, repacks the
archives that changed (tools/lba.py pack: files padded to 0x800, HED tables rebuilt in cmn.bin) and swaps them into a
copy of the image (tools/iso9660.py patch: a file that outgrows its sectors moves to the end of the image).

    python -X utf8 build.py                 # build
    python -X utf8 build.py --repack-all    # repack every archive even if unchanged (the identity test does this)

With no edits the output must be byte-identical to the dump: tests/test_identity.py."""
import argparse
import hashlib
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
import check_rom  # noqa: E402
import eboot  # noqa: E402
import engfont  # noqa: E402
import iso9660  # noqa: E402
import lba  # noqa: E402
import marker as marker_mod  # noqa: E402
import text  # noqa: E402

ORIG = ROOT / "rom" / "hayate_np.iso"
OUT = ROOT / "build" / "hayate_np_en.iso"
EBOOT_PATH = "PSP_GAME/SYSDIR/EBOOT.BIN"


def reader(iso):
    """filename in USRDIR/data -> bytes, read from the image."""
    with open(iso, "rb") as f:
        where = {p.lstrip("/"): (sector, ln) for p, sector, ln, _ in iso9660.listing(f)}

    def read(fn):
        sector, ln = where[lba.ISO_DATA + fn]
        with open(iso, "rb") as f:
            f.seek(sector * 2048)
            return f.read(ln)
    return read


def apply_edits(cmn, archives, marker=None, qa=None):
    """Edit the unpacked files in place; return (cmn bytes, names of the archives changed, EBOOT ELF bytes).
    Font: the English glyph set in every style (tools/engfont.py). EBOOT: the VWF hooks (tools/eboot.py), plain ELF
    for now (signing: phase 7). Text: every script/ entry with a non-empty `en`, or with `marker` (a width factor)
    every entry as marker text (tools/marker.py). The EBOOT strings wait for phase 7."""
    widths = engfont.apply(archives["data"])
    codec = text.Codec(lang="en")
    base = (lambda e: e.get("en") or None) if marker is None else marker_mod.pick_factory(widths, codec.enc, marker)
    qa = qa or {}
    only = os.environ.get("HNP_ONLY", "")     # bisecting: only entries whose id starts with one of these (comma list)
    keep = (lambda e: True) if not only else (lambda e: e["id"].startswith(tuple(only.split(","))))
    pick = (lambda e: qa.get(e["id"], base(e) if keep(e) else None))
    docs = text.load_docs()
    cmn, changed, _ = text.apply(cmn, archives, docs, pick, codec=codec)
    for rel, doc in docs.items():   # the script arena holds one sce file + 0x44 (docs/re/vwf.md)
        if rel.startswith("sce/"):
            n = len(archives["data"][int(doc["source"].split("/")[1])])
            assert n + 0x44 <= eboot.SCE_ARENA, f"{rel}: {n} bytes, script arena {eboot.SCE_ARENA:#x}"
    return cmn, changed | {"data"}, eboot.patch(eboot.load(), widths)


def build(out=OUT, repack_all=False, iso=ORIG, edits=True, marker=None, qa=None):
    """edits=False: no font, code or text edits at all (the identity test). qa: {entry id: text} overrides."""
    read = reader(iso)
    cmn = read("cmn.bin")
    archives = lba.files(read=read)
    elf = None
    if edits:
        cmn, changed, elf = apply_edits(cmn, archives, marker, qa)
    else:
        changed = set()
    names = set(lba.ARCHIVES) if repack_all else changed - {"cmn"}  # "cmn": only cmn.bin's own text changed
    repl = lba.pack(cmn, {n: archives[n] for n in names})
    if not repack_all and not changed:
        repl.pop(lba.ISO_DATA + "cmn.bin")
    if elf is not None:
        repl[EBOOT_PATH] = elf
    out.parent.mkdir(parents=True, exist_ok=True)
    iso9660.patch(str(iso), str(out), repl)
    return sorted(repl)


def sha1(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha1").hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repack-all", action="store_true", help="repack every archive, changed or not")
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--marker", type=float, nargs="?", const=1.0, default=None,
                    help="marker build: every entry as `<id> The quick brown fox...` at FACTOR x its JP line width")
    ap.add_argument("--qa", action="append", default=[], metavar="ID=TEXT",
                    help="override one entry's text for a test build (\\n = line break); repeatable")
    a = ap.parse_args()
    check_rom.check()
    qa = dict(x.split("=", 1) for x in a.qa)
    qa = {k: v.replace("\\n", "\n") for k, v in qa.items()}
    swapped = build(a.out, a.repack_all, marker=a.marker, qa=qa)
    print("swapped:", ", ".join(swapped) or "nothing")
    print(a.out, sha1(a.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
