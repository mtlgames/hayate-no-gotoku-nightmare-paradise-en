"""Identity build: unpack and repack every archive and cmn.bin with no edits; the image must equal the dump byte
for byte. Skipped when rom/hayate_np.iso is absent (clones without the dump)."""
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import lba  # noqa: E402


class PackUnits(unittest.TestCase):
    def test_pac_roundtrip(self):
        entries = [b"HED\0" + b"x" * 0x1c, b"abc", b"", b"y" * 0x41]
        joined = lba.pac_join(entries)
        self.assertEqual(lba.pac_split(joined), [lba.pad(e, 0x20) for e in entries[:-1]] + entries[-1:])

    def test_lba_join(self):
        blob, tab = lba.lba_join([b"a", b"b" * 0x800, b"c" * 0x801])
        self.assertEqual(tab, [0, 0x800, 0x1000, 0x2000])
        self.assertEqual(len(blob), tab[-1])


@unittest.skipUnless(build.ORIG.is_file(), "no dump at rom/hayate_np.iso")
class Identity(unittest.TestCase):
    def test_repack_all_is_identical(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "work" if (ROOT / "work").is_dir() else None) as d:
            out = Path(d) / "identity.iso"
            swapped = build.build(out, repack_all=True, edits=False)
            self.assertEqual(len(swapped), 5)  # cmn.bin + 4 archives
            want = (ROOT / "rom.sha1").read_text(encoding="utf-8").split()[-2]
            self.assertEqual(build.sha1(out), want)

    def test_cmn_and_archives_repack_exact(self):
        read = build.reader(build.ORIG)
        cmn = read("cmn.bin")
        archives = lba.files(read=read, names=["data", "data3"])
        for path, data in lba.pack(cmn, archives).items():
            self.assertEqual(hashlib.sha1(data).digest(), hashlib.sha1(read(path.rsplit("/", 1)[1])).digest(), path)

    def test_grown_file_reparses(self):
        read = build.reader(build.ORIG)
        cmn = read("cmn.bin")
        archives = lba.files(read=read, names=["data"])
        old = archives["data"]
        new = old[:5] + [old[5] + b"\1" * 0x900] + old[6:]
        repl = {p.rsplit("/", 1)[1]: d for p, d in lba.pack(cmn, {"data": new}).items()}
        back = lba.files(read=lambda fn: repl.get(fn) or read(fn), names=["data"])["data"]
        self.assertEqual(back, [lba.pad(f, 0x800) for f in new])


if __name__ == "__main__":
    unittest.main()
