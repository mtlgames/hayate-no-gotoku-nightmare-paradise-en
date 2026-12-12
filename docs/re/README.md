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
| files.md | ISO, cmn.bin PAC, HED tables, .lba archives, free space, TTH textures | verified (growth by boot test) |
| text.md | glyph-code encoding and pads, font, cell table (`tbl/cells.txt`), `sce` bytecode, messages, place names, string tables, EBOOT/SFO strings, speaker ids | verified (roundtrip + coverage tests `tests/test_text.py`; growth boot tests); header list values and speakers 7-255 guessed |
| debug.md | debug tool: script loader warp, script manager, system/game data flags, items, book select, screen proofs | verified (regen of every scene from a cold boot) |
| vwf.md | renderers R1 (strings) / R3 (dialogue), English glyph cells, VWF hooks, glyph pools and capacities, code cave, sce entry points | verified in game (marker, ruler, probe builds); R1 capacity per call site not yet mapped |
| graphics.md (+ graphics_survey.tsv) | graphics-text survey: every texture, the tour, XMB, movies | done |

Tools: `tools/lba.py` (archives), `tools/tth.py` (textures), `tools/font.py` (font cells, render), `tools/cells.py`
(table), `tools/cellsheet.py` (check sheets), `tools/glyphmatch.py` (first-guess OCR), `tools/texdump.py` (survey),
`tools/survey_prompts.py` (review prompts from sheets), `tools/sce.py` (script ops, jump scan, dump),
`tools/pactext.py` (text runs and their addressing in non-script files), `tools/text.py` (codec, every text slot,
`script/` dump, insert, roundtrip/coverage check, speakers).
