"""romcheck.py: ROM-level checks of a built image against the pinned dump (skill references/pipeline.md §Checks).

    python -X utf8 tools/romcheck.py [build/hayate_np_en.iso]

- ISO: the same file set; only CHANGED_OK files differ (the image is relaid: a grown file moves, so this compares
  files, not sectors).
- EBOOT.BIN: signed (`~PSP`), decrypts to an ELF of the original's length, and romdiff.check against the original
  plain ELF passes with the build's write log (build/<stem>.eboot_writes.txt, from eboot.put): every changed byte has
  a write, every write's original bytes match the dump, no write overwrote or overlapped another, and every write
  lies inside eboot.allowed_ranges (hook and patch sites, cave, silenced relocations, string ranges and their
  pointer words), worked out from the original ELF rather than the log.
- cmn.bin: the same PAC entries; only HED0 (data.lba's table) and sub 5 (cmn5 strings) changed.
- data.lba: the same file count; only script files (script/sce/*.json sources), string-table files
  (script/tab/*.json source + copies; inside a PAC only the table's own sub) and the font TTHs (engfont.STYLES)
  changed, plus the lettered textures (tools/gfx.py SPECS: that file, or only its PAC sub). data2/data3 likewise
  when SPECS letters a texture there. The other archives are untouched (their bytes are compared through the ISO
  check).
- PARAM.SFO: only TITLE differs.
Exit 1 on any problem."""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import eboot  # noqa: E402
import engfont  # noqa: E402
import gfx  # noqa: E402
import iso9660  # noqa: E402
import lba  # noqa: E402
import romdiff  # noqa: E402
import sfo  # noqa: E402
import text  # noqa: E402

ARCHES = sorted({"data"} | {gfx.locate(n)[0] for n in gfx.SPECS})    # archives the build may change
CHANGED_OK = {build.EBOOT_PATH, build.SFO_PATH, lba.ISO_DATA + "cmn.bin"} | {lba.ISO_DATA + a + ".lba" for a in ARCHES}


def iso_files(path):
    with open(path, "rb") as f:
        return {p.lstrip("/"): (sector, size) for p, sector, size, _ in iso9660.listing(f)}


def read_file(path, where):
    sector, size = where
    with open(path, "rb") as f:
        f.seek(sector * 2048)
        return f.read(size)


def allowed_gfx(arch):
    """{file index: None or set of PAC subs} the lettered textures (gfx.SPECS) of one archive."""
    out = {}
    for name in gfx.SPECS:
        a, f, sub, _ = gfx.locate(name)
        if a != arch:
            continue
        if sub is None:
            out[f] = None
        elif out.get(f, set()) is not None:
            out.setdefault(f, set()).add(sub)
    return out


def allowed_data():
    """{data.lba index: None (any change) or set of PAC sub indices that may change}."""
    out = {int(i): None for i in engfont.STYLES}
    for f, subs in allowed_gfx("data").items():
        out[f] = None if subs is None or out.get(f, set()) is None else out.get(f, set()) | subs
    for rel, doc in text.load_docs().items():
        if rel.startswith("sce/"):
            out[int(doc["source"].split("/")[1])] = None
        elif rel.startswith("tab/"):
            for key in [doc["source"]] + doc["copies"]:
                arch, *rest = key.split("/")
                if arch != "data":
                    continue
                i, k = int(rest[0]), rest[1]
                if k == "-":
                    out[i] = None
                elif out.get(i, set()) is not None:
                    out.setdefault(i, set()).add(int(k))
    return out


def check_iso(orig, new):
    errs = []
    a, b = iso_files(orig), iso_files(new)
    if set(a) != set(b):
        errs.append(f"ISO file set differs: only orig {sorted(set(a) - set(b))}, only new {sorted(set(b) - set(a))}")
    changed = sorted(p for p in set(a) & set(b) if read_file(orig, a[p]) != read_file(new, b[p]))
    errs += [f"ISO: {p} changed (not in CHANGED_OK)" for p in changed if p not in CHANGED_OK]
    print("ISO: changed", ", ".join(changed))
    return errs, a, b


def check_eboot(signed, log):
    if signed[:4] != b"~PSP":
        return ["EBOOT.BIN is not signed (~PSP)"]
    old, new = eboot.load(), eboot.decrypt(signed)
    if len(new) != len(old):
        return [f"EBOOT ELF length {len(new)} != {len(old)}"]
    if not log.is_file():
        return [f"{log}: no write log (build.py writes it next to the image)"]
    writes = romdiff.load_writes(str(log))
    allowed = eboot.allowed_ranges(old, text.EBOOT_RANGES)
    errs, _ = romdiff.check(old, new, allowed, writes)
    errs += writes_outside(writes, allowed)
    print(f"EBOOT: {sum(x != y for x, y in zip(old, new))} bytes changed, {len(errs)} problems")
    return [f"EBOOT: {e}" for e in errs]


def writes_outside(writes, allowed):
    """Errors for logged writes not wholly inside the allowed ranges (romdiff.check counts a write as allowed by
    itself, so a hook at a wrong address would pass it)."""
    spans = []
    for lo, hi in sorted((r.start, r.stop) for r in allowed):
        if spans and lo <= spans[-1][1]:
            spans[-1][1] = max(spans[-1][1], hi)
        else:
            spans.append([lo, hi])
    return [f"0x{off:06X}: {by} writes {len(a)} bytes outside the allowed ranges" for off, a, _, by in writes
            if not any(lo <= off and off + len(a) <= hi for lo, hi in spans)]


def check_cmn(old, new):
    a, b = lba.pac_split(old), lba.pac_split(new)
    if a is None or b is None or len(a) != len(b):
        return ["cmn.bin: PAC entry count differs or does not parse"]
    changed = [k for k in range(len(a)) if a[k] != b[k]]
    print("cmn.bin: changed subs", changed)
    return [f"cmn.bin: sub {k} changed" for k in changed if k not in (0, 5)]


def check_data(old_cmn, old, new_cmn, new, arch="data"):
    fn = arch + ".lba"
    a = lba.files(read=lambda n: {"cmn.bin": old_cmn, fn: old}[n], names=[arch])[arch]
    b = lba.files(read=lambda n: {"cmn.bin": new_cmn, fn: new}[n], names=[arch])[arch]
    if len(a) != len(b):
        return [f"{fn}: {len(b)} files, original {len(a)}"]
    ok = allowed_data() if arch == "data" else allowed_gfx(arch)
    errs, changed = [], []
    for i, (x, y) in enumerate(zip(a, b)):
        if x == y:
            continue
        changed.append(i)
        if i not in ok:
            errs.append(f"{fn} file {i:04d} changed (no script, table, font or lettered texture there)")
        elif ok[i] is not None:
            sx, sy = lba.pac_split(x), lba.pac_split(y)
            if sx is None or sy is None or len(sx) != len(sy):
                errs.append(f"{fn} file {i:04d}: PAC entry count differs or does not parse")
                continue
            errs += [f"{fn} file {i:04d} sub {k} changed (not a table or lettered texture sub)"
                     for k in range(len(sx)) if sx[k] != sy[k] and k not in ok[i]]
    print(f"{fn}: {len(changed)} of {len(a)} files changed")
    return errs


def check_sfo(old, new):
    a, b = sfo.read(old), sfo.read(new)
    errs = [f"PARAM.SFO: {k} changed" for k in set(a) | set(b) if k != "TITLE" and a.get(k) != b.get(k)]
    print("PARAM.SFO: TITLE", repr(b["TITLE"][4]))
    return errs


def check(new=build.OUT, orig=build.ORIG):
    errs, a, b = check_iso(orig, new)

    def both(p):
        return read_file(orig, a[p]), read_file(new, b[p])
    errs += check_eboot(both(build.EBOOT_PATH)[1], build.writes_log(Path(new)))
    old_cmn, new_cmn = both(lba.ISO_DATA + "cmn.bin")
    errs += check_cmn(old_cmn, new_cmn)
    for arch in ARCHES:
        errs += check_data(old_cmn, both(lba.ISO_DATA + arch + ".lba")[0], new_cmn,
                           both(lba.ISO_DATA + arch + ".lba")[1], arch)
    errs += check_sfo(*both(build.SFO_PATH))
    return errs


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("iso", nargs="?", type=Path, default=build.OUT)
    a = ap.parse_args()
    errs = check(a.iso)
    for e in errs[:50]:
        print(e)
    print("romcheck:", f"{len(errs)} problems" if errs else "ok")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
