"""Pixel width of candidate strings in the game's English font (fit.measure, engfont widths), one per argument.

    python -X utf8 tools/pxw.py "Missy's Warm Scent" "Hide It from Maria-san" ..."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import engfont  # noqa: E402
import fit  # noqa: E402

if __name__ == "__main__":
    w = engfont.char_widths()
    for s in sys.argv[1:]:
        print(f"{max(fit.measure(s.replace(chr(92) + 'n', chr(10)), w)[0]):4d}  {s}")
