# Text renderers, VWF, glyph pools (phase 5)

Addresses are runtime (module base 0x08804000, every boot; file offset = addr - 0x08804000 + 0xC0 in
`work/elf/eboot.elf`). Disassemble `work/re/mod_0089.bin` with `disasm.py --base 08804000`.

## Glyphs (verified)

Every glyph is its own sprite object (0x2A0 bytes). `0x0881F154(sprite, cell)` sets its UVs: page = cell / 784,
col/row = (cell % 784) % 28, / 28, 18 px cells (sprite+0x284 keeps the cell). Nothing else limits the cell number,
so the free page-2 cells 1797-2351 work as new glyphs: `tools/engfont.py` draws ASCII + — – é there in all 7 styles
(verified in game: proportional English in the dialogue window and menus, `work/qa/ruler`, `work/qa/probe`).

## Renderer R1: strings (menus, help bars, lists, item texts) (verified)

- Driver ~0x08851058: walks the string at obj+0x68 one code at a time; 0x0001 ends it, 0x0000 is skipped, 0x000F
  breaks the line; every other code takes the next sprite from the object's sprite list (obj+0x18) and calls
  0x08850CC0. **When the list runs out the rest of the string is silently dropped**: each R1 object has a glyph
  capacity.
- 0x08850CC0 draws one glyph at pen (+0x50, +0x54) and advances x by pitch (+0x44, 16.0 in every menu seen) x scale
  (+0x6C). Auto-wrap when +0x60 > 0 (pixel width, kinsoku checks 0x08850AE4); every object seen has +0x60 = -1
  (no wrap) except the FA answer panel's description (160) and the obtained banner (256): word wrap below. VWF hook
  at 0x08850E94.
- **Capacity:** `0x08852690(obj, count, ?)` builds the object's pool: count x 0x2A0 bytes from the game heap. 41 call
  sites pass constants: 0x40 x7, 0xC x6, 0x1E x4, 0xF x3, 3 x3, 0xA x2, 7 x2, 0x28 x2, 0x18 x2, 0xB x2, 0x10, 0x14,
  9, 0x11, 0x48, and three from registers. Marker build shows the cut: list rows stop at 10 glyphs ("d0061-2.00"),
  option values at 3 ("d00"). Raising a field = patching its call site's `addiu $a1, $zero, N` (heap cost 672 bytes
  per extra glyph). Mapping call site -> field: below.
- **Capacity map (verified, phase 5):** `tools/debug/textprobe.py` hooks 0x08852690 and logs each object's call site
  (the jal, from $ra - 8) and count; `tools/debug/capmap.py` lists site -> count -> strings. The table with what each
  site draws is `CAPS` in `tools/eboot.py`. Raised by one hook at 0x088526A0 (the builder's `seh $s4, $a1`, kept as
  sll/sra in the cave): a (return address, count) table overrides the count, so register-passed counts (anime and
  sound lists: 10, 20 .. 60 by row) are covered. Marker build: every raised field draws its marker in full.
- **Tickers (verified):** help bars and the item/keyword description scroll sideways when longer than the screen (JP
  item descriptions of 55 chars scroll; work/qa/x_desc_long). They come from the wrapper 0x088967EC(obj, count),
  which builds two copies of the object (jal at 0x08896810 and a tail call, so the probe sees site 0x08896810 and the
  wrapper's caller). Raise the caller's immediate (`TICKERS` in eboot.py). Raising 0x08896810 for every wrapper
  object to 128 hung the extras screens (CPU stuck in the destructor loop 0x088967CC): heap. 128 for the pause help
  bar only, 96 for the others.
- **One-glyph drawer 0x088516AC(obj, code) (verified):** draws one code into an R1-style object (count +0x3C, used
  +0x3E), pen += pitch (+0x44) x scale (+0x6C) at 0x088517A8 (VWF hook there; the sprite is in $s3). Callers
  0x0889E6BC and 0x088C2304; objects built at 0x0889E898 and 0x088C2EA4 (11 glyphs each). One of them is the dungeon
  place-name banner (top left, sce `place` entries).
- Number fields: 0x08851530 draws a value digit by digit with cells 1-10 (full-width ０-９), same pitch: not hooked.
- **Word wrap (verified, phase 5):** the one object family with a wrap width is the FA answer panel's description
  (+0x60 = 160; obj+0x30 & 0x8000 set). 0x08850CF8.. checks kinsoku (0x08850AE4) and at 0x08850D7C breaks the line
  (0x08850A6C) when (pen - line start) + pitch x scale > wrap: glyph by glyph, so English broke mid-word ("The q|uick").
  `tools/eboot.py` hooks 0x08850D7C: an English glyph after a space adds its whole word's width, other English
  glyphs their own, a space 0 (it hangs at the line end), JP cells the pitch. The banner's objects (wrap 256) go
  through it too. `tools/fit.py word_wrap` is the same layout for the lint (test_fit pins one in-game layout).

## Where cmn5 (cmn.bin sub 5) strings are drawn (verified, phase 5)

The table loads at boot (0x08D81F20 in JP RAM; an sce-format string file). 0x0880B190(cmn, k) returns sub k of cmn.bin
(cmn = *(*0x089FBDE8)+0x40); 0x0880B1F0(table, i) returns string i. Callers by index:
- 001-004 button bars: 0x0889F7D4(obj, i) and others (marker build shows them).
- 005/006 the obtained banner title, 0x088987E8(banner, kind 0/1, item index) at (-126, -44); its second line is the
  item / keyword **name** from the item tables (kw: index + 0x3E) at (-126, -28). Both wrap at 256 px. 007
  (を取得しました) is not drawn there: no caller found (dead?). Objects built at boot in every scene: 0x088986C8 (9),
  0x088986D8 (17). Getting a real item: op 0x0807 \getItem(kind, id) (handler 0x088B2C80; 0x0808 is another op).
- 008/009 "no items / keywords" in the pause item list: index 8 + list kind (+0x3C8), site 0x08897F28 (24), x 40.
- 010-015 book select rows (0x0888952C: 0xA + book).
- 016-023 room select (cRealRoom, square in the real-world free roam): 0x088799C4 sets the label from index
  0x10 + room (+0xD00), site 0x0887CFA0 (7), bottom-left ribbon at x 22, ribbon solid to x 185. Its state init
  0x0887CE08 is reached from the free-roam update when the pad has 0x8000 (square).

## FA answer panel (cSceFAInput, verified, phase 5)

Triangle while the light bulb shows in an FA battle opens a panel top left: the item / keyword picture, its name
(site 0x08895AB0, 15, x 26 to the panel edge at 287) and its description (site 0x08895AC4, 40, x0 -120, wrap 160,
4 lines show; a 5th is hidden). JP descriptions are <= 43 glyphs, 10 per line. Constructor 0x08895910 (called from
0x0889196C, heap label cSceFAInput); 0x08895630 is a twin nothing calls.

## Renderer R3: the dialogue window (verified)

- The script op handler 0x088B1168 feeds the message one code per call (thread PC +0x28 walks the text) to
  0x088C30DC(window, &code, ...), which draws one glyph at pen (+0x15C, +0x160) and advances x by pitch (+0x180,
  17.0) x scale (+0x174); line start (+0x164, +0x168) = (-165, 79) from screen centre, i.e. x0 = 75 px. Same in the
  real world and every dream window seen (book 1, 4). **No auto-wrap**: English is pre-wrapped. A 4th line draws below
  the box (ruler test): 3 lines max. VWF hook at 0x088C331C.
- Glyph pool: window+0x48 pool, count 0x60 (96) set by the constructor at 0x088C448C, bytes 0xFC00 at 0x088C44B0 /
  0x088C44C8, bitmap 12 bytes at 0x088C4508, drawn-list reserve 0x60 at 0x088C4590. R3 returns -1 when no sprite is
  free and the script retries the code every frame: a message with more glyphs than the pool would hang. JP uses at
  most 63 codes; full English pages need ~130, so `tools/eboot.py` raises it to POOL = 160 (alloc/memset through
  cave trampolines). Verified: a 150-glyph message draws in full; hub, pause menus, FA battle, ending ran with it.
- Width budget: 360 px from x0 (the right-hand moon decoration starts ~x 430-445; JP's common 21-22-cell lines end
  at x 432-449). Real-world window and dream-1 window checked; other dream frames to confirm.
- Mode +0x260 = 1 of the same handler stores the codes into thread+0x150 instead (max 127 codes, `slti 0x7f`): what
  uses it is unknown (choices? names?). Check before translating whatever goes there.

## Code patches (tools/eboot.py)

- Cave: last 0x1000 bytes of `.eh_frame` (frame list cut with a zero terminator at a record boundary, 0x0011CF50;
  relocations into the cut set to type 0). Width table (u8 per cell, 2352 bytes; 0 = keep the window's pitch) then
  hook code.
- Hooks replace one `lwc1` (the pitch load) with `j cave`; the cave reloads the pitch, looks up WIDTH[cell] and, when
  non-zero, uses it as the advance (before the scale multiply), then `j` back. English glyphs keep their own width
  in 16/17/18-px windows.
- `jal` slots in the plain ELF carry R_MIPS_26 relocations: the file holds target - 0x08804000 and the loader adds the
  base. A patched `jal` must be written that way; a `j` written into a slot with no relocation is absolute.

## Script arena (verified, phase 5)

The script manager (u32 0x089FBDF4) keeps a linear arena at +0x1350: base, capacity (+0x1354), used (+0x1358). A
script load (0x088AC248) takes the file size plus 0x44 from it and fails when it doesn't fit (0x088AC2E8): the load is
never issued and New Game sits on Now Loading. The arena is 64 KB in JP (alloc `lui $a2, 1` at 0x088A43EC, capacity
`lui $v1, 1` at 0x088A43F8); used = 0 at each load (one script at a time). English text roughly doubles the bytes
of a message, so the biggest scripts (0074, 0077, 0078, 0089: 38 KB in JP) pass 64 KB: 0089 at 2x JP width is
65,176 bytes and hung (bisected with HNP_ONLY). `tools/eboot.py` SCE_ARENA = 128 KB; `build.py` asserts every sce
file + 0x44 fits.

## Script entry points (verified, fixed in phase 5)

The sce header list at +0x20 (count at +8) holds entry offsets: at an instruction (481), 2 below one on a 0x0000
argument word (1773), or inside the previous instruction's arguments (27). Growing text must move them:
`text.sce_rebuild` shifts each by the growth before it (test `test_grown_sce_keeps_entry_points`). Before the fix the
marker build hung the hub (0087) on "Now Loading" after the room load.
