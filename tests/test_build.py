"""The full build, into a temp image (never build/): romcheck passes, every EBOOT/SFO string with English is in the
image (in its slot, or spilled to the string room with its pointer repointed), the EBOOT is signed, and romdiff fails
on a byte the write log doesn't cover. Skipped without rom/hayate_np.iso."""
import json
import struct
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import eboot  # noqa: E402
import romcheck  # noqa: E402
import romdiff  # noqa: E402
import sfo  # noqa: E402
import text  # noqa: E402


@unittest.skipUnless(build.ORIG.is_file(), "no dump at rom/hayate_np.iso")
class FullBuild(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.iso = Path(cls.tmp.name) / "t.iso"
        build.build(cls.iso)
        files = romcheck.iso_files(cls.iso)
        cls.signed = romcheck.read_file(cls.iso, files[build.EBOOT_PATH])
        cls.sfo = romcheck.read_file(cls.iso, files[build.SFO_PATH])
        cls.orig = eboot.load()
        cls.elf = eboot.decrypt(cls.signed)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_romcheck(self):
        self.assertEqual(romcheck.check(self.iso), [])

    def test_eboot_strings_all_written(self):
        doc = json.loads((text.SCRIPT / "eboot.json").read_text(encoding="utf-8"))
        slots = {f"eboot.{o:06x}": (o, n) for o, n, _ in text.eboot_slots(self.orig)}
        spilled = 0
        for e in doc["entries"]:
            if not e["en"]:
                continue
            o, n = slots[e["id"]]
            want = e["en"].encode() + b"\0"
            if len(want) <= n:
                self.assertEqual(self.elf[o:o + len(want)], want, e["id"])
                continue
            spilled += 1
            words = eboot.pointer_words(self.orig, o - eboot.SEG0_OFF)
            self.assertTrue(words, e["id"])
            for w in words:
                at = eboot.SEG0_OFF + struct.unpack_from("<I", self.elf, w)[0]
                self.assertEqual(self.elf[at:at + len(want)], want, e["id"])
            self.assertEqual(self.elf[o:o + n], bytes(n), e["id"] + " vacated slot")
        self.assertGreaterEqual(spilled, 1)     # eboot.132684 "Ayumu's Dream"

    def test_sfo_title(self):
        doc = json.loads((text.SCRIPT / "sfo.json").read_text(encoding="utf-8"))
        self.assertEqual(sfo.read(self.sfo)["TITLE"][4], doc["entries"][0]["en"])

    def test_romdiff_catches_unlogged_write(self):
        writes = romdiff.load_writes(str(build.writes_log(self.iso)))
        bad = bytearray(self.elf)
        bad[0x1000] ^= 0xFF                      # .text, no write there
        errs, _ = romdiff.check(self.orig, bytes(bad), [], writes)
        self.assertTrue(errs)


if __name__ == "__main__":
    unittest.main()
