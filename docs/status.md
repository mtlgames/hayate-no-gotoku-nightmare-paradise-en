# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 5. Engine spike done (English glyphs + VWF + dialogue pool in game); marker build boots; width gate in
  progress (R1 field capacities, boxes.tsv). Last build: `build/marker.iso` (marker text, `build.py --marker`).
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
  - Phase 5 so far (notes `docs/re/vwf.md`):
    - English glyphs: `tools/engfont.py` draws ASCII + — – é from M+ Rounded 1c (OFL, `fonts/`, docs/fonts.md) into
      the free page-2 cells 1797+ of all 7 font styles (palette-matched, outlined or not). `text.Codec(lang="en")`
      adds them (… ’ “ ” -> ASCII; untranslated JP inside a table stays byte-identical via `text.Jp`).
    - `tools/eboot.py`: VWF hooks in both renderers (R1 strings 0x08850E94, R3 dialogue 0x088C331C; width table in a
      cave at the end of .eh_frame), dialogue glyph pool 96 -> 160. Build writes the patched **plain ELF** as
      EBOOT.BIN (PPSSPP only; signing is phase 7). `build.py`: `--marker [FACTOR]`, `--qa ID=TEXT`, env HNP_ONLY
      (bisect by id prefix), HNP_POOL; `build(edits=False)` = identity (test).
    - Fixed a phase-4 insert bug: sce header entry offsets now move with grown text (`text.sce_rebuild`; test
      `test_grown_sce_keeps_entry_points`); the marker build hung the hub 0087 on Now Loading before.
    - Dialogue window measured (ruler build, `work/qa/ruler`): x0 = 75 px, 360 px budget, 3 lines, 160 glyphs per
      message (pool; a space is a glyph), no auto-wrap.
    - `tools/debug/textprobe.py SCENE..` logs every R1/R3 text object (x, y, wrap, pitch, marker id) + shots to
      `work/qa/probe/<scene>/`; `warp.run_scene(hooks=...)` takes exec breakpoints. Probed: title, options, extras
      (CG, story, map, anime, sound voice/BGM), pause menu + items/map/options/title, save, prologue, dream 1/4 intro,
      0116, FA battle 1, ending 81. `tools/fit.py export|check`: text groups (msg, place, item_name/item_desc/
      kw_name/kw_desc, tab.<table>) and the px lint against docs/boxes.tsv (not written yet).
- **Next (phase 5, finish the width gate; `references/pipeline.md` §Width gate):**
  - R1 field capacities: each R1 text object has a glyph capacity set by `0x08852690(obj, count)` from a constant at
    41 call sites (docs/re/vwf.md); the marker shows cuts (list rows 10 glyphs, option values 3). Hook 0x08852690 in
    textprobe (log ra, a1, a0), map every probed R1 object to its call site and capacity, then raise the ones English
    needs by patching `addiu $a1, $zero, N` in `tools/eboot.py` (672 heap bytes per glyph: retest heavy scenes —
    hub pause menu, FA battles, dreams — after each raise). Record per group `glyphs=N` in docs/boxes.tsv.
  - Write docs/boxes.tsv (group, px, line_max px, shot, `lines= glyphs=`) for every group `fit.py export` lists;
    split mixed tables in `fit.SPLIT` by index (d0022-8: pause list 0-7, help 9+; d0043-3: labels 0-6, help 7-15,
    values 16-24; cmn5: button bars c001.., book list c010-c015, notices). Button bars (cmn5 c001.., d0058-13,
    d0059-3, d0061-10) align labels to icon graphics with full-width spaces: budget each label between icons.
    Help bars at y=98 x0=-220 (pause help 0x011 at x=270: a scrolling ticker? check). Measure each from the probe
    shots (`work/qa/probe/*/final.png`, crops with sheet.py --zoom).
  - Place names (sce form `place`, ops 0x80C/0x804): not drawn by R1/R3 in s0116; find where they show (map screen?).
  - Scenes that miss their proof on the marker build (route timing with longer text): items_book1/3/5 (s0096+book),
    credits_72 (staff roll). Lengthen waits or mash in scenes.tsv; dream 2/3/5/6 windows still to probe.
  - Torture line in game (all ASCII, double spaces) on both renderers; check thin styles (0008/0011) spacing.
  - Then `boxes.py work/text.tsv docs/boxes.tsv` exit 0 = phase 5 done.
  - Phase 6 notes: punctuation-only lines (~300, ………, ！？) need English punctuation (batches.py `needs_english`
    skips them); copy `assets/batches.py` into tools/ and fit its ADAPTER (NEWLINE is a real "\n"; TOKEN `[XXXX]`);
    translators get px budgets from docs/boxes.tsv and `fit.py check` as the fit lint.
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
