# Disc and archive layout

Game: ハヤテのごとく!! ナイトメアパラダイス, ULJM05416 (Konami, 2009). Dump `rom/hayate_np.iso`, SHA-1 in `rom.sha1`.
No earlier fan translation found (web search 2026-12-13).

## ISO (verified: `iso9660.py list`)

| Path | Size | What |
|---|---|---|
| PSP_GAME/PARAM.SFO, ICON0.PNG, PIC1.PNG | | XMB title and pictures (ICON0/PIC1 carry the logo as art) |
| PSP_GAME/SYSDIR/EBOOT.BIN | 2.0 MB | encrypted `~PSP`; plain ELF dumped with PPSSPP (`DumpFileTypes = 7`) to `work/elf/eboot.elf` |
| PSP_GAME/SYSDIR/UPDATE/* | | firmware updater, untouched |
| USRDIR/data/cmn.bin | 520 KB | PAC (below): HED file tables 0-3, then a 0x79380-byte table, then an `sce` block |
| USRDIR/data/data.lba | 19.5 MB | 421 files: 349 `sce` scripts, 63 PACs, 9 TTH (fonts, title art) |
| USRDIR/data/data2.lba | 99.8 MB | 457 files: 245 TTH, 212 PACs (character art, backgrounds, 3D?) |
| USRDIR/data/data3.lba | 73.5 MB | 307 files: TTH, PACs, `sat`/`hcp`/`cch` blocks |
| USRDIR/data/bgm.lba | 199.7 MB | 7468 RIFF WAVE (ATRAC3) voice/music + 1 other |
| USRDIR/data/book_*.pmf | ~1.4 MB each | 6 PSMF movies (character "book" intros; check for burned-in text in the graphics survey) |
| USRDIR/module/*.prx | | psmf player modules |

## PAC (verified: parses cmn.bin and data PACs; `tools/lba.py pac_split`)

`u32 count`, then `count+1` u32 offsets relative to the PAC start (first offset = header end, 0x20 aligned in
cmn.bin); entry i = `[off[i], off[i+1])`. In cmn.bin every entry but the last is zero-padded to 0x20; the last offset
is the end of the last entry's data, and the file is then zero-padded to 0x800 (verified: `lba.pac_join` rebuilds it
byte-identically, `tests/test_identity.py`). Data-archive PACs are not repacked yet: check their alignment first.

## HED tables -> .lba (verified: last offset == archive size for all four)

cmn.bin entries 0-3 are `HED\0`, `05 06 06 00`, `u32 count`, `u32 0`, then `count+1` u32 byte offsets starting at
0x10 (first = 0). Offsets are 0x800-aligned. HED0 -> data.lba, HED1 -> data2.lba, HED2 -> data3.lba, HED3 -> bgm.lba.
`tools/lba.py x work/lba` unpacks to `work/lba/<archive>/<nnnn>.<magic>`.

Free space / growth (**verified**): the HED list is contiguous (file i ends where file i+1 starts), so a grown file
is stored by rewriting the archive: every later file shifts and every later HED offset moves (0x800 steps). Test:
data.lba file 0005 grown by 0x800, all 415 later files shifted, HED0 rewritten, `iso9660.patch` moved data.lba to the
end of the image; boot -> title -> New Game -> first story scene was frame-identical to the original at every shot
(`work/qa/grow_growtest` vs `work/qa/grow_hayate_np`). So nothing else (EBOOT included) holds archive offsets or
sizes. A file that grows within its 0x800-padded slot moves nothing.

## TTH textures (verified: fonts and title art decode cleanly; `tools/tth.py`)

`TTH\0`, `u32 0x110`, `u32 count`, `u32 0`; `count` x {u32 hash, u32 offset from data start, u32 fmt, u16 w, u16 h};
then `u32 0xFFFFFFFF`, `u32 data size`, 8 zero bytes; data. Each image = RGBA8888 palette then pixels.
fmt 2, 3 = 4bpp (16 colours), fmt 4, 5 = 8bpp (256), fmt 0x80000008 = 16bpp direct, no palette (data3 room depth
maps). **Every image is PSP-swizzled** (16-byte x 8-row blocks; a last block row under 8 rows holds just those rows):
verified by eye on the whole survey; there is no flag. An earlier per-image guess picked "linear" for flat-topped or
smooth images (boot splash data 0000, skies, card frames) and showed them as noise. The TTH header u32 at 0x04 is
0x110 (top-level files) or 0x50610 (inside PACs), unrelated to swizzle.
