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
  (+0x6C). Auto-wrap when +0x60 > 0 (pixel width, kinsoku checks 0x08850AE4); every object seen has +0x60 = -1:
  no wrap. VWF hook at 0x08850E94.
- **Capacity:** `0x08852690(obj, count, ?)` builds the object's pool: count x 0x2A0 bytes from the game heap. 41 call
  sites pass constants: 0x40 x7, 0xC x6, 0x1E x4, 0xF x3, 3 x3, 0xA x2, 7 x2, 0x28 x2, 0x18 x2, 0xB x2, 0x10, 0x14,
  9, 0x11, 0x48, and three from registers. Marker build shows the cut: list rows stop at 10 glyphs ("d0061-2.00"),
  option values at 3 ("d00"). Raising a field = patching its call site's `addiu $a1, $zero, N` (heap cost 672 bytes
  per extra glyph). Mapping call site -> field: still to do (hook 0x08852690, log ra/a1/a0, match a0 to the probe's
  R1 objects).
- Number fields: 0x08851530 draws a value digit by digit with cells 1-10 (full-width ０-９), same pitch: not hooked.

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

## Script entry points (verified, fixed in phase 5)

The sce header list at +0x20 (count at +8) holds entry offsets: at an instruction (481), 2 below one on a 0x0000
argument word (1773), or inside the previous instruction's arguments (27). Growing text must move them:
`text.sce_rebuild` shifts each by the growth before it (test `test_grown_sce_keeps_entry_points`). Before the fix the
marker build hung the hub (0087) on "Now Loading" after the room load.
