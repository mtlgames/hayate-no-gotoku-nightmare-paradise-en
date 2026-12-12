# Reverse-engineering notes

One file per subsystem (text engine, pointers, compression, font, graphics). Mark every finding with how far it is
proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| files.md | ISO, cmn.bin PAC, HED tables, .lba archives, TTH textures | verified (swizzle flag unknown) |
| text.md | glyph-code encoding, font, cell table (`tbl/cells.txt`), `sce` bytecode, other text sites | encoding/font verified; bytecode jumps guessed |
| graphics.md | graphics-text survey | in progress |

Tools: `tools/lba.py` (archives), `tools/tth.py` (textures), `tools/font.py` (font cells, render), `tools/cells.py`
(table), `tools/cellsheet.py` (check sheets), `tools/glyphmatch.py` (first-guess OCR), `tools/texdump.py` (survey).
