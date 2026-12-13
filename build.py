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
import fit  # noqa: E402
import gfx  # noqa: E402
import iso9660  # noqa: E402
import lba  # noqa: E402
import logo  # noqa: E402
import marker as marker_mod  # noqa: E402
import sfo  # noqa: E402
import text  # noqa: E402

ORIG = ROOT / "rom" / "hayate_np.iso"
OUT = ROOT / "build" / "hayate_np_en.iso"
EBOOT_PATH = eboot.EBOOT_PATH
SFO_PATH = "PSP_GAME/PARAM.SFO"
ICON_PATH = "PSP_GAME/ICON0.PNG"    # XMB icon: the English logo (tools/logo.py)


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


def bar_padded(base):
    """pick wrapper: button-bar strings get their labels padded to the JP label widths (fit.bar_pad)."""
    bars, cw = fit.bar_ids(), engfont.char_widths()

    def pick(e):
        t = base(e)
        if t is None or e["id"] not in bars:
            return t
        t = fit.bar_pad(e["jp"], t, cw)
        cap = bars[e["id"]]
        assert not cap or len(t.replace("\n", "")) <= cap, f"{e['id']}: padded bar {len(t)} glyphs, cap {cap}"
        return t
    return pick


def apply_edits(cmn, archives, marker=None, qa=None):
    """Edit the unpacked files in place; return (cmn bytes, names of the archives changed, plain EBOOT ELF bytes,
    PARAM.SFO TITLE or None). Font: the English glyph set in every style (tools/engfont.py). EBOOT: the VWF hooks
    (tools/eboot.py) and the UTF-8 strings (script/eboot.json; too long for a slot: eboot.spill), every write logged in
    eboot.WRITES. Text: every script/ entry with a non-empty `en`, or with `marker` (a width factor) every game-text
    entry as marker text (tools/marker.py; EBOOT and SFO strings stay English there)."""
    widths = engfont.apply(archives["data"])
    gfx_changed = gfx.apply(archives)
    codec = text.Codec(lang="en")
    base = (lambda e: e.get("en") or None) if marker is None else marker_mod.pick_factory(widths, codec.enc, marker)
    if marker is None:
        base = bar_padded(base)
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
    sys_pick = lambda e: qa.get(e["id"], (e.get("en") or None) if keep(e) else None)  # noqa: E731
    orig_elf = eboot.load()
    elf = eboot.patch(orig_elf, widths)
    strings = [(e["id"], t) for e in docs["eboot.json"]["entries"] if (t := sys_pick(e)) is not None]
    elf = text.eboot_patch(elf, strings, orig=orig_elf, put=eboot.put, spill=eboot.spill)
    elf = eboot.save_icons(elf, orig_elf, logo.save_icon)
    title = sys_pick(docs["sfo.json"]["entries"][0])
    return cmn, changed | {"data"} | gfx_changed, elf, title


def build(out=OUT, repack_all=False, iso=ORIG, edits=True, marker=None, qa=None):
    """edits=False: no font, code or text edits at all (the identity test). qa: {entry id: text} overrides."""
    read = reader(iso)
    cmn = read("cmn.bin")
    archives = lba.files(read=read)
    elf = title = None
    if edits:
        cmn, changed, elf, title = apply_edits(cmn, archives, marker, qa)
    else:
        changed = set()
    names = set(lba.ARCHIVES) if repack_all else changed - {"cmn"}  # "cmn": only cmn.bin's own text changed
    repl = lba.pack(cmn, {n: archives[n] for n in names})
    if not repack_all and not changed:
        repl.pop(lba.ISO_DATA + "cmn.bin")
    out.parent.mkdir(parents=True, exist_ok=True)
    if elf is not None:
        repl[EBOOT_PATH] = eboot.sign(elf)
        writes_log(out).write_text(eboot.writes_text(), encoding="utf-8")
    if title is not None:
        repl[SFO_PATH] = sfo.set_str(text.iso_file(SFO_PATH, iso), "TITLE", title)
    if edits:
        repl[ICON_PATH] = logo.icon0(text.iso_file(ICON_PATH, iso))
    iso9660.patch(str(iso), str(out), repl)
    return sorted(repl)


def writes_log(out):
    """The EBOOT write log saved next to a built image (tools/romcheck.py reads it)."""
    return out.with_name(out.stem + ".eboot_writes.txt")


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
