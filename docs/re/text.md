# Text engine

## Encoding (verified)

Script text is a stream of u16 LE codes:
- `0x8000 | n` draws font cell n (0 <= n <= 1796). Readings: `tbl/cells.txt` (`tools/cells.py load`).
- `0x000F` = line break.
- Text ends at the first u16 that is neither (the next opcode's `0x0010`, or a `0x0000` pad); the string is padded
  with `0x0000` to a 4-byte boundary, so an even-length string has no terminator.

Verified by rendering decoded runs of data.lba 0074.sce with the game font (`tools/font.py render`): they read as
natural dialogue (ここがあの子の夢の中？ / でも、とくに何も変わらないような……。 ...).

Not yet seen: other control codes (names, colours, waits) inside text. Phase 4 must list any u16 < 0x8000 other
than 0x000F that sits between text codes.

## Font (verified)

data.lba 0005-0011.TTH: 7 styles (outline / colour variants) of the same 1797-cell layout; 0012 = copy of 0005 page 0.
Each: 3 swizzled 4bpp 512x512 pages, 18x18 cells, 28x28 per page (783 + 784 + 229 used; cell 0 blank).
Cells 0-116 symbols, full-width digits and Latin, small kana and brackets; 117-189 hiragana; 190-261 katakana
(Shift-JIS order without small kana, ヰ, ヱ, ヵ, ヶ); 262-1796 kanji in the game's own order (first use).

The table was read by eye from labelled sheets (`tools/cellsheet.py`, guesses from `tools/glyphmatch.py`), then every
duplicate reading was settled on a 6x zoom and by script context (惑/感, 聞/問, 葉/菓, 曰/日, 卑/専, 墓/幕, 塞/寒,
睨, 赦, 裾, 臼). Bars: 23 ー (chōon), 390 一, 468 ― (dash in キャアアア―！), 1342 ─ (paired ──), 757 － (used as
a chōon in マシ－ン, エンドロ－ル: the game's own inconsistency). Risk: a look-alike misread (e.g. 末/未, 士/土)
in a rarely used cell; phase 4 should skim the decoded script for words that don't read.

The game's own dialogue renderer: fixed 18 px cells? (guess; measure in the marker build). English needs either a new
Latin glyph set in these cells (one letter per code) or digraphs; decide in phase 5.

## Scripts: `sce` files (data.lba 0072-0420; 349 files) (partly verified)

Header (`tools/sce.py`): `sce\0`, `u32 0x1000`, `u32 a` (list length), `u32 message count` (= number of 0xF3 ops,
verified on 0072/0074), `u32 first global message number` (running total over the files in order: 0x1f, 0x125 =
0x1f + 0x106, ...), then zeros; at 0x20 a list of `a` u32: the first is the bytecode start (0x30 or 0x50), the rest are
unaligned values (0x136 in 0073-0078, 0x1b82.. in 0080) that match no instruction offset, index or scaled offset:
**guess** they are ids (entry points / flags), not offsets. Bytecode: instructions `u16 0x0010, u16 op`, then
op-specific u32 args, all 4-byte aligned (`python -X utf8 tools/sce.py ops` lists 115 ops with their arg lengths).

- op `0x36` (8 bytes args): portrait / speaker setup before a line (guess).
- op `0xF3` = message: `u32 voice id` (sequential per file, e.g. 0x27C..), `u32 speaker`, `u16 0`, `u16 6`,
  `u16 line index` (0,1,2.. per file), `u16 0`, then the text (verified on 0072/0074). Some 0xF3 carry no text
  (`ffffffff 4`, 8 bytes): a different message form, phase 4.
- **No byte offsets in the bytecode (verified):** across all 349 files no op argument slot holds values that land on
  instruction starts (checked absolute, from 0x20, from the bytecode start, from the instruction itself and from the
  next one, `tools/sce.py jumps`); the old 0xA2 "jump" guess is wrong (arg0 is always 4). Control flow must be
  structured (paired ops such as 0xA4/0xA5, 0xB4/0xB5, 0x23/0x24/0x26) or by id.
- **Growth test (verified):** 0089.sce (first story scene after New Game) with its first line doubled (+8 bytes,
  every later instruction shifted) shows `どこ……。どこ……。` and the next four lines and the scene play frame-identical to
  the original (`work/qa/growsce` vs `work/qa/grow_hayate_np`). So longer English needs no fixups inside a script;
  the file only has to stay inside its HED entry (docs/re/files.md).
- Messages also appear twice in some files (backlog/replay copies?): 0420.sce holds the same 18-code line at 0x100 and
  0x1B8. Translate both (same id key).

## Other text

Text ranges outside the scripts (`python -X utf8 tools/pactext.py scan data cmn data2 data3`; `show ARCH FILE SUB`
prints every run). Same glyph code; strings are addressed by u32 offset tables in the same sub-file (ptr = how many
run starts appear as u32 values in it). data2/data3 have none.

| File (PAC sub) | Strings | Addressing | Content |
|---|---|---|---|
| cmn.bin sub 5 | 29 | ptr 20/29 | てすとめせーじ (debug), アイテム取得 / キーワード取得 notices |
| data 0003, 0004 sub 8 | 4 | ptr 4/4 | title-menu help lines (初めから遊びます ...) |
| data 0022-0028 sub 8 | 18 | ptr 18/18 | pause menu list and help lines (7 copies, one per HUD colour) |
| data 0043-0049 sub 3 | 22 | ptr 22/22 | options labels and help (ＢＧＭ音量 ...; 7 copies) |
| data 0050-0056 (whole file) | 36-70 each | `sce`-headed string table: at +0x10 `sce\0`, `u32 0x1000`, `u32 count`; u32 offsets at +0x30 (relative to +0x10); each string = `u16 0x0001` then codes, `u16 0` end | item and keyword names and descriptions |
| data 0057 sub 3 | 5 | ptr 5/5 | extras menu help |
| data 0058 subs 3-13 | 5-50 | ptr (13: 2/16) | sound test: voice titles per character, BGM titles, help |
| data 0059 subs 4-5 | 6 | ptr | story gallery titles and help |
| data 0061 subs 2-9 | 6-10 | ptr | animation gallery (motion names, help) |
| data 0062 sub 2 | 7 | ptr | CG gallery help |

Phase 4 extracts these with their offset tables and checks for strings no table points at (the `?` rows).
- EBOOT (plain ELF): ~73 UTF-8 strings at 0x12FA5C-0x1306xx: save/load and memory-stick messages, shown by the
  system dialog (firmware font). Patch in place within each NUL slot, then re-sign (platform-psp.md).
- The autosave notice at boot is one of those EBOOT strings (system dialog).
