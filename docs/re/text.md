# Text engine

## Encoding (verified)

Script text is a stream of u16 LE codes:
- `0x8000 | n` draws font cell n (0 <= n <= 1796). Readings: `tbl/cells.txt` (`tools/cells.py load`).
- `0x000F` = line break.
- `0x0000` = layout pad, not text (verified on all 14,844 messages): every line break sits at byte offset 2 mod 4
  (a pad goes before it when it would land at 0 mod 4), and a text slot ends 4-aligned (one trailing pad when
  needed). So each line starts 4-aligned. The pad before a break looked like a control code (5,471 of them, after
  、 and particles as often as after 。): it is only alignment.
- No other control codes: no u16 < 0x8000 besides 0x000F and pads appears in any extracted text (no names,
  colours or waits inline). Phase 4 decoded everything with no `[XXXX]` escape.

`tools/text.py` is the codec (`Codec`, `encode_run` re-inserts the pads for the slot's offset). Verified in game:
a lengthened 0089 line and a lengthened title help string (data 0003/0004 sub 8) display in full
(`work/qa/instest/`, phase 4).

Verified by rendering decoded runs of data.lba 0074.sce with the game font (`tools/font.py render`): they read as
natural dialogue (ここがあの子の夢の中？ / でも、とくに何も変わらないような……。 ...).

The JP font has only the kanji the game uses: a JP edit with another kanji (挿) fails to encode (`no glyph`).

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

English (phase 5): a Latin set in the free page-2 cells 1797+ with a VWF hook (docs/re/vwf.md, tools/engfont.py).

## Scripts: `sce` files (data.lba 0072-0420; 349 files) (partly verified)

Header (`tools/sce.py`): `sce\0`, `u32 0x1000`, `u32 a` (list length), `u32 message count` (= number of 0xF3 ops,
verified on 0072/0074), `u32 first global message number` (running total over the files in order: 0x1f, 0x125 =
0x1f + 0x106, ...), then zeros; at 0x20 a list of `a` u32: the first is the bytecode start (0x30 or 0x50), the rest are
unaligned values (0x136 in 0073-0078, 0x1b82.. in 0080) that match no instruction offset, index or scaled offset:
**guess** they are ids (entry points / flags), not offsets. Bytecode: instructions `u16 0x0010, u16 op`, then
op-specific u32 args, all 4-byte aligned (`python -X utf8 tools/sce.py ops` lists 115 ops with their arg lengths).

- op `0x36` (8 bytes args): portrait / speaker setup before a line (guess).
- **Message (verified, all 349 files):** a 4-aligned `u16 0, u16 6, u16 line index, u16 0` (an instruction of
  type 0, op 6: `sce.py tokens` only splits at `0x0010` so it shows inside the previous op), then the text up to the
  next instruction. Line indexes run 0,1,2.. per file and their count is the header's message count in every file.
- op `0xF3` (`u32 voice id` or `ffffffff` = no voice, `u32 speaker`) usually sits right before a message; 1018
  messages follow an `0x36` directly (no voice, no speaker: mostly Hayate's thoughts in （）), and 14 F3 carry no
  message at all. One F3 is followed by text with no message header: 0073 at 0x79c0 (だってだってだって！...,
  speaker 7, not in the header count); extracted as `0073.h00`, may never display.
- F3 speaker ids, read from sample lines (`tools/text.py speakers`; `text.SPEAKERS`): 0 Hayate (5722), 1 Nagi,
  2 Maria, 3 Hinagiku, 4 Sakuya, 5 Isumi, 6 Ayumu; guesses: 7 Mikage (わちき), 8 Klaus (also the castle villain),
  9 Tama, 10 Wataru, 11 Saki, 12 Izumi, 13/14 Risa and Miki, 15 Yukiji, 16 enemy grunts, 17 narrator/system
  (battle messages), 255 misc crowd. Ids are actors: one id plays several dream roles.
- **Place names (verified):** op `0x80C` (text at +4) and op `0x804` (`u32` id, text at +8), text ends with a line
  break, same pads. Dungeon map files (0116..).
- **No byte offsets in the bytecode (verified):** across all 349 files no op argument slot holds values that land on
  instruction starts (checked absolute, from 0x20, from the bytecode start, from the instruction itself and from the
  next one, `tools/sce.py jumps`); the old 0xA2 "jump" guess is wrong (arg0 is always 4). Control flow must be
  structured (paired ops such as 0xA4/0xA5, 0xB4/0xB5, 0x23/0x24/0x26) or by id.
- **Entry points (verified, phase 5):** the header list at +0x20 holds entry offsets after all: growing text must
  move them (`text.sce_rebuild` does; docs/re/vwf.md). The growth test below grew a line before no entry.
- **Growth test (verified):** 0089.sce (first story scene after New Game) with its first line doubled (+8 bytes,
  every later instruction shifted) shows `どこ……。どこ……。` and the next four lines and the scene play frame-identical to
  the original (`work/qa/growsce` vs `work/qa/grow_hayate_np`). So longer English needs no fixups inside a script;
  the file only has to stay inside its HED entry (docs/re/files.md).
- Messages also appear twice in some files (backlog/replay copies?): 0420.sce holds the same 18-code line at 0x100 and
  0x1B8. Translate both (same id key).

## String tables (verified)

Every non-script text range is one format, a `sce`-headed string table (a PAC sub, or sub 0 of a one-entry PAC for
0050-0056): `sce\0`, `u32 0x1000`, `u32 count`, `u32 0`, `u32 kind` (0x0E, 0x1E or 0x3A0A), zeros to 0x20, then
`count` u32 offsets (from the table start) in increasing order. Each string = codes (same pads), then `u16 0x0001` at
a 4-aligned offset; the next string starts right after it. Empty strings are just the `0x0001` (0050-0056 end
with dozens). The table is zero-padded to 16. Rebuilt by laying the strings out again and rewriting the offsets
(`text.tab_rebuild`); a data PAC whose sub grew is rejoined by `text.data_pac_join` (sub alignment from the
original offsets; identity-tested on every PAC with a table). Identical copies (0003/0004, 0022-0028, 0043-0049)
are one script file with a `copies` list.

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
| data 0050-0056 sub 0 (one-entry PAC) | 154 entries (36-70 non-empty) | string table above | item and keyword names and descriptions |
| data 0057 sub 3 | 5 | ptr 5/5 | extras menu help |
| data 0058 subs 3-13 | 5-50 | ptr (13: 2/16) | sound test: voice titles per character, BGM titles, help |
| data 0059 subs 4-5 | 6 | ptr | story gallery titles and help |
| data 0061 subs 2-9 | 6-10 | ptr | animation gallery (motion names, help) |
| data 0062 sub 2 | 7 | ptr | CG gallery help |
| data 0059 sub 3, 0061 sub 10, 0058 sub 11 | 1-7 | ptr | button bars (選択, キャラ変更), character list |

All rows are string tables (above); `tools/text.py` finds them by header, so the list is whatever the scan finds:
36 unique tables, 1,645 entries. Coverage (`text.py check`, also `tests/test_text.py`): every run of 2+ glyph codes
in every sce file, every non-texture PAC sub and file of data.lba and cmn.bin lies inside an extracted slot; no
exceptions needed. Single-code "runs" outside slots are float/arg noise (164, e.g. 0089 0x28c is an op 0x1201 arg).
- EBOOT (plain ELF): 67 UTF-8 strings with Japanese (`script/eboot.json`, `max` = slot bytes - 1): 0x12FA5C-0x130CDC
  save/load and memory-stick messages shown by the system dialog (firmware font), and 0x132520-0x1326D0 the
  save-list texts (game title, ゲームデータ, the location names, プレイ時間 %s：%s, システムデータ) that go into the
  save's PARAM.SFO. The ASCII strings in those ranges (CASH, UMD, Singleton::RefInstance()) are data. Patch in place
  within each NUL slot (`text.eboot_patch`), then re-sign (platform-psp.md); no SJIS text anywhere in the EBOOT.
- The autosave notice at boot is one of those EBOOT strings (system dialog).
