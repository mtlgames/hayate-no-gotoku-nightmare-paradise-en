# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool next (phase 1 research and recon done). Last build: none yet.
- **Done:**
  - Step 0: template wired, hooks (`core.hooksPath tools/hooks`), `tools/check.py`, PPSSPP v2.0 + xdelta3 in `tools/`,
    selfcheck passes (`--mash-key circle`), `tools/routes/boot.txt` reaches the title menu, smoke passes, guard canary blocked.
    Dump renamed to `rom/hayate_np.iso`.
  - Phase 1 recon (`docs/re/`, index in `docs/re/README.md`):
    - archives (cmn.bin HED tables -> 4 .lba), TTH textures (all swizzled; fmt 2/3/4/5/0x80000008), font (7 styles,
      1797 cells), eye-read cell table `tbl/cells.txt`, glyph-code encoding.
    - `sce` scripts: header = message count + running message number; **no byte offsets in the bytecode** (static scan
      of all 349 files + boot test with a lengthened line in 0089.sce): longer English needs no fixups in a script.
    - free space: a grown file shifts the rest of its .lba and the HED offsets; boot test frame-identical, so nothing
      else holds archive offsets.
    - text ranges: `docs/re/text.md` table (cmn.bin sub 5, data.lba 0003/0004, 0022-0028, 0043-0049, 0050-0056
      string tables, 0057-0062 extras); EBOOT UTF-8 system strings.
    - graphics survey: `docs/re/graphics.md` + `graphics_survey.tsv` (every texture read by the review agent; tour of
      title, options, pause menu, story map; XMB; movies have no Japanese).
  - Decrypted EBOOT: `work/elf/eboot.elf` (regenerate: see docs/skill-gotchas.md line 1). Unpacked archives:
    `python -X utf8 tools/lba.py x work/lba` (needs `work/iso` from `iso9660.py x rom/hayate_np.iso work/iso`).
  - Useful routes: boot -> title menu = `tools/routes/boot.txt`; then `10 circle;1300 -` starts New Game (first line of
    0089.sce at ~frame 3300); `start` in a story scene opens the pause menu (アイテム, ストーリーマップ, オプション, セーブ...).
- **Next (phase 2, debug tool):** reach every scene, menu and ending from a cold boot without a user save.
  Ideas: the story map (ストーリーマップ) and the extras galleries (story/CG/animation viewers in data 0057-0062) may
  replay scenes; a save editor (PPSSPP memstick save, the game autosaves) or a RAM poke via the PPSSPP WebSocket
  debugger (`emu.py --debugger`) for story flags; `cmn.bin` sub 5 has a debug test message (てすとめせーじ), so look for
  a leftover debug menu in the EBOOT. Then `tools/debug/scenes.tsv` + `scene_states.py regen`.
- **Open bugs:** none.
- **Waiting on the user:** none blocking (owner answers are in docs/decisions.md D1-D7). Non-blocking, defaults taken:
  - Background signage painted into 3D rooms and scenery (おでん lantern, 消火栓, talismans, grave, unreadable notices;
    graphics.md last row) stays Japanese by default (diegetic, mostly unreadable at game resolution); item pictures,
    puzzle props named in dialogue, logo, menus, HUD, credits are translated per D5.
  - The title logo will be redrawn in English ("Hayate the Combat Butler!! Nightmare Paradise"), D5.
