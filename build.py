"""build.py: rom/hayate_np.iso -> build/hayate_np_en.iso.

Reads cmn.bin and the .lba archives straight from the dump (no work/ unpack needed), applies the edits, repacks the
archives that changed (tools/lba.py pack: files padded to 0x800, HED tables rebuilt in cmn.bin) and swaps them into a
copy of the image (tools/iso9660.py patch: a file that outgrows its sectors moves to the end of the image).

    python -X utf8 build.py                 # build
    python -X utf8 build.py --repack-all    # repack every archive even if unchanged (the identity test does this)

With no edits the output must be byte-identical to the dump: tests/test_identity.py."""
import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
import check_rom  # noqa: E402
import iso9660  # noqa: E402
import lba  # noqa: E402
import text  # noqa: E402

ORIG = ROOT / "rom" / "hayate_np.iso"
OUT = ROOT / "build" / "hayate_np_en.iso"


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


def apply_edits(cmn, archives):
    """Edit the unpacked files in place; return (cmn bytes, names of the archives changed).
    Text: every script/ entry with a non-empty `en` (tools/text.py apply). The EBOOT strings need the re-signed
    EBOOT (phase 7); English glyphs need the phase 5 font."""
    cmn, changed, _ = text.apply(cmn, archives, text.load_docs(), lambda e: e.get("en") or None)
    return cmn, changed


def build(out=OUT, repack_all=False, iso=ORIG):
    read = reader(iso)
    cmn = read("cmn.bin")
    archives = lba.files(read=read)
    cmn, changed = apply_edits(cmn, archives)
    names = set(lba.ARCHIVES) if repack_all else changed - {"cmn"}  # "cmn": only cmn.bin's own text changed
    repl = lba.pack(cmn, {n: archives[n] for n in names})
    if not repack_all and not changed:
        repl.pop(lba.ISO_DATA + "cmn.bin")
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
    a = ap.parse_args()
    check_rom.check()
    swapped = build(a.out, a.repack_all)
    print("swapped:", ", ".join(swapped) or "nothing")
    print(a.out, sha1(a.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
