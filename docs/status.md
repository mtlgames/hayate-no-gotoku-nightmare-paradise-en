# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 5. Engine spike and marker build next (phase 4 extract done). Last build: identity (no `en` yet), SHA-1 = dump.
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
  - Phase 2 debug tool (`tools/debug/`, notes `docs/re/debug.md`): `warp.py <scene|NNNN>` cold-boots to any scene;
    `regen.py` rebuilds `work/states/<scene>.ppst` + proof shots `work/qa/shots/<scene>.png` for every
    `tools/debug/scenes.tsv` row plus sNNNN for every sce file 0072-0420, exit 1 on a miss. Last full run (original ISO, `--jobs 4`, ~35 min): 408 scenes, 408 ok.
    - Warp = exec breakpoint on the archive loader rewriting New Game's first script load (0089) to any file; all 349
      scripts run clean (`work/qa/survey/`). Setup pokes: `extras` (every extras entry open), `items` (every item),
      `book:N`, `books:HEX` (book select list), `booksel` (manager state 8), `pc:OFF` (script PC).
    - Named scenes: title menu/options/continue, extras (menu, CG list/view, story books/map/replay, animation, sound
      voice/BGM), pause menu and every submenu (items, story map, options, save, load, delete, return to title), item
      lists of all 7 books, book select, the six dream entries through book select (Nagi, Maria, Hinagiku, Sakuya,
      Isumi, Ayumu), FA battles of each dream + the lost-FA screen, ending selector + endings 0081-0086, the staff roll
      from each of 0072-0079, end card.
    - Proof per scene: loaded script = target (sce), live named heap block (`label:`), current book (`book:N`), final
      frame not blank. No save editor needed: everything is RAM pokes on a cold boot.
  - Decrypted EBOOT: `work/elf/eboot.elf` (regenerate: see docs/skill-gotchas.md line 1). Module RAM image for
    disassembly: `work/re/mod_0089.bin` (base 0x08804000). Unpacked archives: `python -X utf8 tools/lba.py x work/lba`
    (needs `work/iso` from `iso9660.py x rom/hayate_np.iso work/iso`); `warp.py` reads `work/lba/data/*.sce`.
  - Phase 3 identity build: `build.py` reads cmn.bin + the 4 .lba straight from the dump, `apply_edits(cmn, archives)`
    (empty), repacks changed archives (`lba.pack`: files padded to 0x800, HED tables rebuilt, cmn.bin PAC rejoined),
    `tools/iso9660.py` patch -> `build/hayate_np_en.iso`. `tests/test_identity.py` (runs in check, ~2 s): `--repack-all`
    image SHA-1 == `rom.sha1`, cmn.bin/data/data3 repack exact, a grown data file reparses.
  - Phase 4 extract (`tools/text.py`, formats in `docs/re/text.md`): `script/` = sce/NNNN.json (349), tab/*.json
    (36 unique string tables, `copies` for the 7x/2x duplicates), eboot.json (67 UTF-8 slots with `max`), sfo.json
    (XMB title). 17,223 entries: 14,845 messages (speaker + voice from the F3 op; speaker names 0-6 sure, 7+ `?`
    guesses), 665 place names, 1,645 table strings, 67 EBOOT, 1 SFO. 0x0000 inside text is only an alignment pad;
    no other control codes, no `[XXXX]` escapes. `tests/test_text.py` (in check, ~2 s): byte-exact roundtrip of
    every sce file and table, coverage (every 2+ code run in sce, data.lba PAC subs/files, cmn.bin is in a slot),
    message counts = headers, data-PAC rejoin identity, grown table reparses, apply(JP) = identity, script/ JP =
    dump, EBOOT slot roundtrip. `build.py apply_edits` now inserts every non-empty `en` (sce, tables incl. copies,
    cmn.bin sub 5; EBOOT/SFO wait for phase 7). In-game proof: a grown 0089 line and a grown title help string
    display in full (`work/qa/instest/`).
- **Next (phase 5, engine spike + marker build; `references/pipeline.md` §Marker):**
  - English glyphs: the font is 7 TTH styles of 1797 fixed 18x18 cells, encoded only by the cell table. Options:
    add Latin glyphs in free/reused cells (fullwidth Ａ-ｚ cells 72-116 exist but are 18 px wide), or VWF in the
    renderer (find the draw loop in `work/elf/eboot.elf`, MIPS). Measure the dialogue box (chars per line, lines)
    and every table's box first. `Codec` needs an English table (target language as a parameter).
  - Marker build: every entry's `en` = `[id]`-style marker through `build.py` (a pick function, not by writing
    script/), boot, warp scenes, `boxes.py` width gate per text group (msg, place, each table).
  - Punctuation-only lines (~300, e.g. ………, ！？) have no Japanese, so `batches.py needs_english` skips them: phase 6
    must give them English punctuation (a rule in the adapter, or translate them as normal entries).
  - Copy `assets/batches.py` into tools/ and fit its ADAPTER (NEWLINE is a real "\n" in this JSON; TOKEN `[XXXX]`).
- **Open bugs:** none.
- **Debug-tool limits:** a bare sNNNN warp keeps book 0, so dream scripts draw the real-world text window; each
  dream has its own window style (see dreamN_intro, items_bookN): add `book:N` to the setup when QA needs the real
  window width/style for a dream's text (phase 5 width gate). Script entries other than 0 only via `pc:` (one sceJump in the game uses entry 1: file 220);
  PSP system save/load/message dialogs are drawn by PPSSPP (English buttons), not game text; the script map in
  `docs/re/debug.md` (which file is which ending) is from op positions and shots, still to confirm against the
  extracted text (script/sce/0081-0086.json).
- **Waiting on the user:** none blocking (owner answers are in docs/decisions.md D1-D7). Non-blocking, defaults taken:
  - Background signage painted into 3D rooms and scenery (おでん lantern, 消火栓, talismans, grave, unreadable notices;
    graphics.md last row) stays Japanese by default (diegetic, mostly unreadable at game resolution); item pictures,
    puzzle props named in dialogue, logo, menus, HUD, credits are translated per D5.
  - The title logo will be redrawn in English ("Hayate the Combat Butler!! Nightmare Paradise"), D5.
