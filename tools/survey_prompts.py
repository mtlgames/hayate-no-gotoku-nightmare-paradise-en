"""Split the texture contact sheets into review chunks and write one prompt per chunk.

    python -X utf8 tools/survey_prompts.py work/tex/sheets --per 10 --out work/tex/review

Reads the `<name>.log` files sheet.py wrote (one line per page: "<png> tiles (row-major): a b c ...").
Each prompt lists its pages with their tile names and asks a read-only reviewer for every tile that shows
Japanese text. Run each prompt through the skill's review_agent.py.
"""
import argparse
import os
import re

BRIEF = """You are a read-only reviewer for a PSP fan translation (Hayate no Gotoku!! Nightmare Paradise, JP -> EN).
Task: a graphics-text survey. Each image below is a contact sheet of game textures, 6 columns, tiles in
row-major order, each tile at half size. The tile names for each sheet are listed in order. Open every sheet
with your Read tool (they are PNG images) and look at every tile.

Report EVERY tile that shows Japanese text (kana, kanji, Japanese punctuation such as 「」), whether it is a
logo, menu label, button, banner, sign, sound effect, number with a kanji unit, or any lettering painted into
the art. Also report tiles whose text is English or romaji (mark them EN) and font/glyph atlases (mark FONT).
Ignore tiles with no lettering (character art, backgrounds, effects). If a tile is too small to read, still
report it with your best reading and mark it '?'. Do not guess file contents beyond what you see.

Reply ONLY with TSV lines, no header and no prose, one line per reported tile:
<tile name>\t<JP|EN|FONT>\t<the text you read, or a short description>\t<what it is: logo, menu, button, banner, sign, sfx, other>
If a whole sheet has no lettering, write one line: <sheet file>\tNONE\t\t
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sheets")
    ap.add_argument("--per", type=int, default=10)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    pages = []
    for log in sorted(f for f in os.listdir(a.sheets) if f.endswith(".log")):
        for line in open(os.path.join(a.sheets, log), encoding="utf-8"):
            m = re.match(r"(\S+\.png) tiles \(row-major\): (.*)", line.strip())
            if m:
                pages.append((os.path.abspath(m.group(1)).replace("\\", "/"), m.group(2).split()))
    os.makedirs(a.out, exist_ok=True)
    n = 0
    for i in range(0, len(pages), a.per):
        chunk = pages[i:i + a.per]
        body = [BRIEF]
        for png, tiles in chunk:
            body.append(f"\nSheet {png}\nTiles: {' '.join(tiles)}\n")
        with open(os.path.join(a.out, f"chunk{n:02d}.md"), "w", encoding="utf-8") as f:
            f.write("".join(body))
        n += 1
    print(f"{len(pages)} pages -> {n} prompts in {a.out}")


if __name__ == "__main__":
    main()
