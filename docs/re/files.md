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
cmn.bin); entry i = `[off[i], off[i+1])`.

## HED tables -> .lba (verified: last offset == archive size for all four)

cmn.bin entries 0-3 are `HED\0`, `05 06 06 00`, `u32 count`, `u32 0`, then `count+1` u32 byte offsets starting at
0x10 (first = 0). Offsets are 0x800-aligned. HED0 -> data.lba, HED1 -> data2.lba, HED2 -> data3.lba, HED3 -> bgm.lba.
`tools/lba.py x work/lba` unpacks to `work/lba/<archive>/<nnnn>.<magic>`.

Free space / growth: none needed inside an archive. A grown file can be appended to the end of its .lba (update the
HED table in cmn.bin, keep 0x800 alignment), and `iso9660.patch` moves a grown .lba or cmn.bin to the end of the
image. Whether the EBOOT also holds archive sizes or sector counts: **guess no**, check in the identity build (phase 3)
by rebuilding data.lba with one file moved.

## TTH textures (verified: fonts and title art decode cleanly; `tools/tth.py`)

`TTH\0`, `u32 0x110`, `u32 count`, `u32 0`; `count` x {u32 hash, u32 offset from data start, u32 fmt, u16 w, u16 h};
then `u32 0xFFFFFFFF`, `u32 data size`, 8 zero bytes; data. Each image = RGBA8888 palette then pixels.
fmt 3 = 4bpp (16 colours), fmt 5 = 8bpp (256). Pixels are PSP-swizzled (16-byte x 8-row blocks) at least in the
fonts; title art (data 0000) decodes linear: the swizzle flag is **not found yet** (guess: a bit in the u32 at 0x04 or
the hash entry; check data2 images both ways).
