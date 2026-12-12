# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon in progress (Step 0 done). Last build: none yet.
- **Done:**
  - Step 0: template wired, hooks (`core.hooksPath tools/hooks`), `tools/check.py`, PPSSPP v2.0 + xdelta3 in `tools/`,
    selfcheck passes (`--mash-key circle`), `tools/routes/boot.txt` reaches the title menu, smoke passes, guard canary blocked.
    Dump renamed to `rom/hayate_np.iso`.
  - Recon (`docs/re/`): archive layout (cmn.bin HED tables -> 4 .lba), TTH texture format, font (7 styles, 1797
    cells), full eye-read cell table `tbl/cells.txt` (no duplicates; verified by rendering dialogue), `sce` script
    bytecode basics (message op 0xF3, inline text), other text sites (data.lba PACs ~23-61, EBOOT UTF-8 system strings).
  - Decrypted EBOOT: `work/elf/eboot.elf` (regenerate: see docs/skill-gotchas.md line 1). Unpacked archives:
    `python -X utf8 tools/lba.py x work/lba` (needs `work/iso` from `iso9660.py x rom/hayate_np.iso work/iso`).
- **Next (to finish phase 1):**
  1. Graphics survey: `tools/texdump.py work/tex/all` (1875 PNGs) -> contact sheets -> list every Japanese texture in
     `docs/re/graphics.md`; handle the 231 skipped data3 sub-files (`work/texdump.log`); find the swizzle flag in TTH.
  2. Tour menus in the emulator (title menu, options, a story scene, item screen) for anything the sweep misses.
  3. Text ranges: list which data.lba PACs carry glyph-coded text and their layout (pointer tables?).
  4. `sce` bytecode: confirm jump ops (0xA2 guess) and the header offset list; this decides how phase 4 re-assembles.
  5. Free space: confirm a grown file can be appended to a .lba with the HED table updated (no other size table in EBOOT).
- **Open bugs:** none.
- **Waiting on the user:** none (owner answers are in docs/decisions.md D1-D7). Non-blocking: the 6 `book_*.pmf`
  movies may have burned-in text; if so, ask the owner whether to re-mux (default: leave and note in README).
