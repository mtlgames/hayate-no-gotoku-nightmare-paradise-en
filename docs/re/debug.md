# Debug tool (phase 2)

`tools/debug/warp.py` reaches any scene, menu or ending from a cold boot; `tools/debug/regen.py` rebuilds the whole
state library (`work/states/<scene>.ppst`, proof shots `work/qa/shots/<scene>.png`). PPSSPP has no Lua, so the tool
drives PPSSPPHeadless over its WebSocket debugger from Python (`tools/debug/hnp.py`, on top of the skill's `psp.py`):
RAM reads/writes, exec breakpoints with Python callbacks, register writes.

Addresses: the EBOOT module loads at 0x08804000 (`hle.module.list`), every boot. RAM image of the module:
`work/re/mod_0089.bin` (dump of 0x08804000.. from any state; disassemble with the skill's `disasm.py --base 08804000`).

## Script engine (verified by warps: every one of the 349 sce files runs, `work/qa/survey/survey_*.tsv`)

- Archive loader 0x0884E934 (a0 ?, a1 out path buffer, **a2 archive** 1-4 = data/data2/data3/bgm.lba, **a3 file
  index**) only builds the read path (`disc0:/sce_lbn0x%x_size0x%x`). New Game loads data.lba 0089 (the prologue)
  ~120 frames after はじめから, after the prologue room's data3 files. The script manager's load 0x088AC258 takes the
  file in a1 (s1), sizes the arena slot with 0x0884E760 (file size) and reads at arena + used + 0x40. **The warp:** an
  exec breakpoint at 0x088AC2B8 (`warp.SCE_LOAD`) rewrites s1/a2 from 89 to the target, so size and read follow the
  target (rewriting only the loader's a3 read the target with 0089's size: English 0074/0077/0078 came in cut at
  0xC000 and their `pc:` warps failed); the game then sets the target up
  exactly as it does the prologue (room, then the script from entry 0). Poking a jump mid-scene instead crashed (heap
  exhausted by the prologue room: an NPC alloc returned 0).
- u32 0x089FBDF4 -> script manager. Manager +4 state byte (1 running, 2 jump pending, 8 book select, ...; dispatched by
  the jump table at 0x089313D8 in 0x088A483C), +5 sub-state, +0x10 -> script thread, +0x1534 jump entry, +0x1538 jump
  file (data.lba index), +0x1528 book-select object.
- Script thread: +0x18 loaded sce, +0x1C entry table, +0x20 entry count, +0x28 PC (absolute). Entry k starts at
  `sce + table[k]` (the header list at 0x20; values are 2 below the instruction's `0010` word, i.e. entry 5 of 0088 =
  0x21E -> instruction 0x220). `warp.py` `pc:OFF` moves the PC after the warp.
- Opcodes: the dispatcher 0x088B3F00-0x088B5000 compares the op and tail-jumps to one handler per op; each handler
  prints a debug name. `tools/debug/opnames.py` maps the ones reached by a plain compare (`work/re/opnames.tsv`);
  others found by hand: 0x0025 \sceJump (file, entry), 0x0904 \ending/\epilogue, 0x0906 \staff (last op of 0072-0079),
  0x0900 \clearbook, 0x0902 \retRealRoom, 0x0910 \storyJump (unused), 0x0b00 \faInit, 0x1008 \booksel, 0x1009
  \intodream.
- sceJump targets are data.lba indices (81-415). Script map: 0072-0079 epilogue + staff roll (one per heroine + 2),
  0080 ending selector -> 0081-0086, 0087 real-world room (hub), 0088 library (book select), 0089 prologue, 0090-0095
  per-dream library intros, 0096-0415 the six dreams (FA battles open 0152-0160, 0211-0218, 0250-0256, 0309-0316,
  0357-0365, 0408-0415; \clearbook in 0107-0115, 0169-0174, 0229-0234, 0269-0274, 0326-0332, 0375-0380), 0416
  book select again, 0417 end card, 0418-0420 short scripts not identified yet (0420 has \intodream 2). This map is
  from op positions and proof shots: phase 4 should confirm it against the text.

## System / game data (u32 0x089FBDE0 -> object; verified by the extras and item scenes)

- +0x80 nonzero: the title menu gets a 4th item, おまけ (0x08877060).
- +0x28.. (bits, MSB first, tested by 0x08856348 with base +8): open flags for CG / story / animation / sound; writing
  0xFF over +0x28..+0x7F opens every extras entry.
- +0x484 game data: +0x10 current book (0 real world, 1-6 the dreams: Nagi, Maria, Hinagiku, Sakuya, Isumi, Ayumu);
  +0x1338 item bits, 8 bytes per (kind 0-1, book 0-6), MSB first (getItem handler 0x088B2C84).
- +0x1BCC book states, a nibble per book 1-6 from bit 0 (0 = not open): the book-select list (0x08889384). With none
  open the selector closes at once (+0x338 count 0).

## Screens and their proof

Each screen allocates named heap blocks (`{prev, next, size, flags, char name[16]}`, a live block's neighbours link
back): title `title menu task`, options `option task` / `sce option`, extras `omake menu`, CG `omakeCG task`, story
viewer `omake book` / `storymap task`, animation `omakeAnime task`, sound `omake sound`, pause menu `system menu`,
items `sce item`, book select `book sel`, staff roll `staff`. `warp.py` proofs: `sce` (the script thread runs the
target, checked on load), `label:NAME`, `book:N`; the final frame must not be blank.

Script entries other than 0 (phase 5): sceJump is 0x088A1608(mgr, file, entry): needs state 1, starts the wipe
(0x088817C4), sets state 2 and the jump. In a dungeon's look mode (the pointer that clicks hotspots, what each click
does is a jump to an entry), poking the manager the same way works (`jumplate:F:E`, scenes notice_item / notice_kw).
`pc:` / `pclate:` don't take in look mode or free roam (the thread waits in an op). In the real-world free roam
neither works (state goes back to 1; calling 0x088A1608 from a hook started the wipe and stalled on it), and warped
states crash on square (room select: 0x0884FE7C called with a garbage object, original ISO too): the room select
needs the real story path, `sce:89,premash:15600` (New Game, prologue, 0087, ~25 min).

The PSP system save/load dialogs are the emulator's own (English in PPSSPP), not game text. The save's
SAVEDATA_DETAIL is "プレイ時間 HH：MM　N" (UTF-8 in the EBOOT, phase 7); it has no room name.
