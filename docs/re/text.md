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

Header: `sce\0`, `u32 0x1000`, `u32 a`, `u32 b`, ..., at 0x20 a list of `a` u32 offsets/sizes; bytecode starts at
0x30 (a = 1..3) or 0x40 (a = 7, 8). Bytecode: instructions `u16 0x0010, u16 op`, then op-specific u32 args, all
4-byte aligned. Text is inline, so English text changes the size of every later instruction.

- op `0x36` (8 bytes args): portrait / speaker setup before a line (guess).
- op `0xF3` = message: `u32 voice id` (sequential per file, e.g. 0x27C..), `u32 speaker`, `u16 0`, `u16 6`,
  `u16 line index` (0,1,2.. per file), `u16 0`, then the text (verified on 0072/0074).
- op `0xA2` arg0 is a jump target relative to the bytecode start (**guess**: 115 of 135 values land on an instruction
  start). Phase 4 must find every offset-carrying op (also check `0xA4`, `0xB0`, `0xB1`, `0xB6`, `0xF0`, `0xF2`) and
  the header's offset list before re-assembling scripts with longer text.
- Messages also appear twice in some files (backlog/replay copies?): 0420.sce holds the same 18-code line at 0x100 and
  0x1B8. Translate both (same id key).

## Other text

- data.lba PACs ~0023-0061: menus and tables in the same glyph code (アイテム, メッセージスピード, item names in
  0050-0056 like ナギの夢の本, 十字架のペンダント). Format per PAC: phase 4. (`work/re/textscan.txt` lists hits;
  data2/data3 hits are image noise.)
- EBOOT (plain ELF): ~73 UTF-8 strings at 0x12FA5C-0x1306xx: save/load and memory-stick messages, shown by the
  system dialog (firmware font). Patch in place within each NUL slot, then re-sign (platform-psp.md).
- The autosave notice at boot is one of those EBOOT strings (system dialog).
