"""jpscan.py: leftover-Japanese scan of a build's text files (release gate), through the skill's jp_left.py.

Scanning the whole ISO gives ~35,000 false runs (textures, audio, BOOT.BIN read as glyph codes), and every
non-texture data.lba file 274, all binary data (けけけけ...). text.py's coverage check (tests/test_text.py) proves
every 2+ glyph-code run of the original sits in an sce script or a string table, so this joins exactly those files of
the build (data.lba 0072-0420, text.tables()) into one blob, runs jp_left.py on it (tbl/jp.tbl, u16 LE codes; English
glyphs are cells 1797+ and not in the table) and names the file each run lands in. EBOOT and SFO strings are
checked by batches.py (every slot has an `en`).

    python -X utf8 tools/jpscan.py [ISO] [--min 4] [--kanji-runs] [--known docs/jp_kept.txt]

Exit 0 when clean (or every run is listed in --known by "cmn.bin+OFF" / "data/NNNN+OFF"), 1 otherwise.
"""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.append(str(ROOT))
import lba  # noqa: E402
from skill import SCRIPTS  # noqa: E402


def blob(iso):
    """(bytes, [(start, name)]) every text file of the build: the sce scripts and the string tables, 4-aligned."""
    import build
    import text
    read = build.reader(iso)
    cmn = read("cmn.bin")
    archives = lba.files(read=read, names=["data"])
    parts = [(f"data/{i:04d}", archives["data"][i]) for i in text.SCE_FILES]
    parts += text.tables(cmn, archives)
    out, where = bytearray(), []
    for name, b in parts:
        out += b"\0" * (-len(out) % 4)
        where.append((len(out), name))
        out += b
    return bytes(out), where


def locate(where, off):
    name, start = where[0][1], 0
    for s, n in where:
        if s > off:
            break
        name, start = n, s
    return f"{name}+{off - start:X}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("iso", nargs="?", default=str(ROOT / "build" / "hayate_np_en.iso"))
    ap.add_argument("--min", default="4")
    ap.add_argument("--kanji-runs", action="store_true")
    ap.add_argument("--known", default=str(ROOT / "docs" / "jp_kept.txt"))
    a = ap.parse_args(argv)
    data, where = blob(a.iso)
    known = {}
    if Path(a.known).exists():
        for line in Path(a.known).read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.startswith("#"):
                known[line.split()[0]] = line
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp, "text.bin")
        p.write_bytes(data)
        cmd = [sys.executable, "-X", "utf8", f"{SCRIPTS}/jp_left.py", str(p), "--tbl", str(ROOT / "tbl" / "jp.tbl"),
               "--le16", "--min", a.min, "--limit", "0"] + (["--kanji-runs"] if a.kanji_runs else [])
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    if r.returncode not in (0, 1):
        print(r.stdout, r.stderr)
        return 2
    left = 0
    for line in r.stdout.splitlines():
        head = line.split()
        if not head or not head[0].startswith("0x"):
            continue
        loc = locate(where, int(head[0], 16))
        if loc in known:
            continue
        left += 1
        print(loc, line)
    print(f"jpscan: {left} Japanese runs not in {Path(a.known).name} ({len(where)} files scanned)")
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main())
