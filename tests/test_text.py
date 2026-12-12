"""Extraction (phase 4): codec units; on the original dump, every text slot roundtrips byte-exact, the text ranges are
fully covered, the data PACs rejoin exactly, and writing the script's own JP back changes nothing.
The dump-based tests skip when rom/hayate_np.iso is absent."""
import json
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import lba  # noqa: E402
import text  # noqa: E402

CODEC = text.Codec()


class CodecUnits(unittest.TestCase):
    def test_codes_and_escapes(self):
        self.assertEqual(CODEC.codes("あ\n[1234]"), [0x8000 | CODEC.enc["あ"], 0xF, 0x1234])
        self.assertEqual(CODEC.decode(CODEC.codes("ナギ\n[0001]")), "ナギ\n[0001]")

    def test_pads(self):
        a = 0x8000 | CODEC.enc["あ"]
        # a line break sits at 2 mod 4: pad before it when it would land at 0 mod 4; the run ends 4-aligned
        self.assertEqual(text.encode_run(CODEC, "あ\nあ", 0), struct.pack("<4H", a, 0xF, a, 0))
        self.assertEqual(text.encode_run(CODEC, "ああ\nあ", 0), struct.pack("<6H", a, a, 0, 0xF, a, 0))
        self.assertEqual(text.encode_run(CODEC, "あ", 2), struct.pack("<H", a))
        self.assertEqual(text.encode_run(CODEC, "", 2), struct.pack("<H", 0))

    def test_unknown_char(self):
        with self.assertRaises(ValueError):
            CODEC.codes("A")


@unittest.skipUnless(text.ISO.is_file(), "no dump at rom/hayate_np.iso")
class Original(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cmn, cls.archives = text.original()

    def test_roundtrip(self):
        self.assertEqual(text.check_roundtrip(self.cmn, self.archives, CODEC), [])

    def test_coverage(self):
        self.assertEqual(text.check_coverage(self.cmn, self.archives, CODEC), [])

    def test_message_count_matches_headers(self):
        data = self.archives["data"]
        for i in text.SCE_FILES:
            slots = text.sce_slots(CODEC, data[i], f"{i:04d}")
            n = sum(1 for e in slots if e["form"] == "msg" and ".h" not in e["id"])
            self.assertEqual(n, struct.unpack_from("<I", data[i], 0xC)[0], i)

    def test_data_pac_join(self):
        for key, _ in text.tables(self.cmn, self.archives):
            arch, *rest = key.split("/")
            if arch == "data" and rest[1] != "-":
                f = self.archives["data"][int(rest[0])]
                self.assertEqual(text.data_pac_join(f, lba.pac_split(f)), f, key)

    def test_grown_table_reparses(self):
        f = self.archives["data"][22]
        subs = lba.pac_split(f)
        strings = [CODEC.decode(v) for _, _, v in text.tab_strings(CODEC, subs[8])]
        strings[0] = "アイテム" * 20
        subs[8] = text.tab_rebuild(CODEC, subs[8], strings)
        back = lba.pac_split(text.data_pac_join(f, subs))
        self.assertEqual(back[:8], subs[:8])
        self.assertEqual([CODEC.decode(v) for _, _, v in text.tab_strings(CODEC, back[8])], strings)

    def test_grown_sce_keeps_entry_points(self):
        """Every header entry (2 below an instruction) still lands on the same instruction after every text grows
        (the hub 0087 hung on 'Now Loading' when the entries were left in place)."""
        data = self.archives["data"]
        for i in text.SCE_FILES:
            d = data[i]
            slots = text.sce_slots(CODEC, d, f"{i:04d}")
            texts = {e["id"]: e["jp"] * 2 for e in slots}
            new = text.sce_rebuild(CODEC, d, f"{i:04d}", texts)
            n = struct.unpack_from("<I", d, 8)[0]
            for k in range(n):
                v = struct.unpack_from("<I", d, 0x20 + 4 * k)[0]
                w = struct.unpack_from("<I", new, 0x20 + 4 * k)[0]
                if 0x20 + 4 * n <= v < len(d) and d[v + 2:v + 4] == b"\x10\x00":
                    self.assertEqual(new[w + 2:w + 10], d[v + 2:v + 10], f"{i:04d} entry {k}")

    def test_apply_jp_is_identity(self):
        archives = {"data": list(self.archives["data"])}
        docs = text.extract(self.cmn, self.archives, CODEC)
        cmn, changed, _ = text.apply(self.cmn, archives, docs, lambda e: e["jp"], CODEC)
        self.assertEqual(cmn, self.cmn)
        self.assertEqual(changed, set())
        self.assertEqual(archives["data"], self.archives["data"])

    def test_script_matches_dump(self):
        """script/ JP is what the extractor reads from the dump (no hand edits to jp, no stale files)."""
        if not text.SCRIPT.is_dir():
            self.skipTest("no script/")
        docs = text.extract(self.cmn, self.archives, CODEC)
        have = text.load_docs()
        for rel, doc in docs.items():
            self.assertIn(rel, have)
            got = [(e["id"], e["jp"]) for e in have[rel]["entries"]]
            self.assertEqual(got, [(e["id"], e["jp"]) for e in doc["entries"]], rel)


@unittest.skipUnless(text.EBOOT.is_file(), "no decrypted EBOOT at work/elf/eboot.elf")
class Eboot(unittest.TestCase):
    def test_slots_roundtrip(self):
        elf = text.EBOOT.read_bytes()
        slots = text.eboot_slots(elf)
        self.assertGreater(len(slots), 60)
        self.assertEqual(text.eboot_patch(elf, [(f"eboot.{o:06x}", t) for o, _, t in slots]), elf)
        with self.assertRaises(ValueError):
            o, n, _ = slots[0]
            text.eboot_patch(elf, [(f"eboot.{o:06x}", "x" * n)])

    def test_script_matches(self):
        path = text.SCRIPT / "eboot.json"
        if not path.is_file():
            self.skipTest("no script/eboot.json")
        doc = json.loads(path.read_text(encoding="utf-8"))
        want = [(f"eboot.{o:06x}", t) for o, _, t in text.eboot_slots(text.EBOOT.read_bytes())]
        self.assertEqual([(e["id"], e["jp"]) for e in doc["entries"]], want)


if __name__ == "__main__":
    unittest.main()
