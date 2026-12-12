"""fit.py: the word-wrap model matches the FA answer panel in game, and every string gets a row per box it shows in."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import engfont  # noqa: E402
import fit  # noqa: E402


class WordWrap(unittest.TestCase):
    def test_matches_the_fa_panel(self):
        # work/qa/boxes/fa_panel.png (build --qa d0050-0.032=...): the panel shows these four lines at 160 px
        text = ("An old picture book with a golden cover. Its pages smell of dust, ink and faraway dreams, "
                "and one page is missing.")
        w = engfont.char_widths()
        px, n = fit.word_wrap(text, w, 160)
        self.assertEqual(len(px), 7)
        # each line's width includes the space it ends with (the space hangs at the line end)
        want = ["An old picture book", "with a golden", "cover. Its pages", "smell of dust, ink"]
        self.assertEqual(px[:4], [fit.measure(s + " ", w)[0][0] for s in want])
        self.assertEqual(n, len(text))

    def test_long_word_breaks_inside(self):
        px, _ = fit.word_wrap("W" * 40, engfont.char_widths(), 160)
        self.assertGreater(len(px), 1)
        self.assertTrue(all(w <= 160 for w in px))


class Groups(unittest.TestCase):
    def test_item_texts_have_their_extra_boxes(self):
        e = {"jp": "x", "id": "d0050-0.032"}
        self.assertEqual(fit.groups("tab/d0050-0.json", 32, e), ["item_desc", "fa_desc"])
        self.assertEqual(fit.groups("tab/d0050-0.json", 70, e), ["kw_name", "fa_name", "get_name"])
        self.assertEqual(fit.groups("tab/cmn5.json", 8, e), ["empty_list"])
        self.assertEqual(fit.groups("tab/cmn5.json", 17, e), ["room"])


if __name__ == "__main__":
    unittest.main()
