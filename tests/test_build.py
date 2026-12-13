"""The full build, into a temp image (never build/): romcheck passes, every EBOOT/SFO string with English is in the
image (in its slot, or spilled to the string room with its pointer repointed), every sce/table entry decodes back to
its English (table copies included), the EBOOT is signed, romdiff fails on a byte the write log doesn't cover and
romcheck on a logged write outside the allowed ranges. Skipped without rom/hayate_np.iso."""
import json
import re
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
import engfont  # noqa: E402
import fit  # noqa: E402
import lba  # noqa: E402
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

    def test_write_outside_allowed_ranges_fails(self):
        writes = romdiff.load_writes(str(build.writes_log(self.iso)))
        allowed = eboot.allowed_ranges(self.orig, text.EBOOT_RANGES)
        self.assertEqual(romcheck.writes_outside(writes, allowed), [])
        o = 0x1000                               # .text, not a hook site: logged, original bytes right, still fails
        bad = writes + [(o, bytes(self.orig[o:o + 4]), b"\0\0\0\0", "stray hook")]
        errs = romcheck.writes_outside(bad, allowed)
        self.assertEqual(len(errs), 1)
        self.assertIn("stray hook", errs[0])

    def test_text_all_written(self):
        """Re-extract the image with the English codec: every sce entry and every table, each copy included, holds
        en (bars padded as the build pads them) or, with no en, the JP."""
        read = build.reader(self.iso)
        cmn, archives = read("cmn.bin"), lba.files(read=read, names=["data"])
        codec = text.Codec(lang="en")
        bars, cw = fit.bar_ids(), engfont.char_widths()
        docs = text.load_docs()
        bad, counts = [], {}
        for i in text.SCE_FILES:
            got = {e["id"]: e["jp"] for e in text.sce_slots(codec, archives["data"][i], f"{i:04d}")}
            entries = docs[f"sce/{i:04d}.json"]["entries"]
            counts[f"sce/{i:04d}"] = (len(got), len(entries))
            for e in entries:
                want = e["en"] or e["jp"]
                g = got.get(e["id"])
                # a place name ends with the line break text.sce_rebuild adds
                if g != want and not (re.search(r"\.n\d+$", e["id"]) and g == want + "\n"):
                    bad.append((e["id"], want, g))
        built = dict(text.tables(cmn, archives))
        for rel, doc in docs.items():
            if not rel.startswith("tab/"):
                continue
            want = [fit.bar_pad(e["jp"], e["en"], cw) if e["en"] and e["id"] in bars else e["en"] or e["jp"]
                    for e in doc["entries"]]
            for key in [doc["source"]] + doc["copies"]:
                got = [codec.decode(v) for _, _, v in text.tab_strings(codec, built[key])]
                counts[key] = (len(got), len(want))
                bad += [(f"{key} #{n}", w, g) for n, (w, g) in enumerate(zip(want, got)) if w != g]
        self.assertEqual({k: v for k, v in counts.items() if v[0] != v[1]}, {})
        self.assertEqual(bad[:10], [])
        self.assertGreater(len(counts), 349 + 36)   # every sce file, every table and its copies


if __name__ == "__main__":
    unittest.main()
