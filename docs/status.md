# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. Release, done (v1.0 zip built and verified; publishing is the owner's step). Done this session (build e81603d8): story pass 2 over all 27 chapters with
  the harness's review agent (antigravity:gemini-4-neon-high via `tools/agent_cli.py`, D12; reports
  work/qa/story/reports, Critical/Important judged against the JP: ~70 fixed in work/tl/fix_p9s_*.tsv, the rest
  rejected; story manifest re-inited on the final text, verdicts work/qa/story/verdicts/zz_p9.tsv; `qa_gate.py check`
  on it exits 0); 163 new polish Minors ticked (128 fixed work/tl/fix_p9_minors.tsv, 35 waived with reasons);
  agent playtest on rc1 (dc2d0481) of the prologue (cold boot, title Options, New Game to free roam), all six
  dreams (to or through the first FA in dreams 3, 4, 6) and all six endings: every report line fixed or ruled in
  docs/bugs.md (fixes work/tl/fix_p9_play.tsv; real bugs found: dream-1 map-select title still 場所選択 (gfx data
  0014, now Destination), Options "High" past the frame (now Lo/Hi), autosave notice breaks).
  Round-6 visual QA: full re-tour done on e81603d8 (`work/qa/cover/missing/r6.sh`: regen 434/434, tour_r6 entries,
  r6m1..m6, tour_m70r6, menupairs 85/85), synced into work/qa/tour with `work/rel/sync.py` (whole dirs per job);
  hotfix b97a6400 = e81603d8 + 0089.082 only (round-6 review: "Alooone..." broke the ひとーり/ふたーり count), jobs
  0089 + 0089e05 (the only ones showing it) re-toured into cover/tour_r6h and synced. Round-6 review finished: all
  2,749 sheets have a current verdict (chunks_r6/b1..b5); 6 reviewer flags looked at and overridden with reasons in
  verdicts/zz_r6_overrides.tsv (0076 "cold...!", 0413 and 0373e01 moon gaps, Items header, Options Slow/Mid/Fast
  fixed columns). `tools/review.py` twin(): sheets_m70 now point at their JP twins (without it the reviewer went
  looking with a shell command and plan mode refused). Hotfix staleness waived in the manifest (one string; 0089.082
  checked on b97a6400 via work/qa/hot0089). `qa_gate.py check ... --polish docs/polish.md` exit 0.
  **Release done:** `python -X utf8 tools/release.py --version 1.0` exit 0 on b97a6400: build, tests, smoke, jpscan 0,
  both gates, textcover 16,370/16,400 (30 waived), boxes 0, polish all ticked, romcheck ok, patch re-applied and
  audited (no original data) -> `release/Hayate_NP_EN_v1.0.zip` (Hayate_NP_EN_v1.0.xdelta + release-readme.md).
  Published 2026-12-17: GitHub release v1.0 (tag at 6a91845) with `Hayate_NP_EN_v1.0.zip` attached; repo kept private
  (visibility PRIVATE, owner's call, D14). Tour stops noted, not bugs: 0089e05 and 0330 end on a
  blank frame (timing; same sheet counts; 0330 also ends blank on the JP).
  Earlier: phase 8 done (visual-QA rounds 1-5, `qa_gate.py check` exit 0 on dc2d0481); polish pass done (a2e6dfc); graphics text done incl. FA tabs + save icons; phase 7 done: full build with every script/ entry, EBOOT strings, SFO
  title, padded button bars, signed EBOOT; `tools/check.py` green: 32 tests incl. tests/test_build.py (temp build +
  `romcheck.py`: EBOOT write log through romdiff 0 problems, only cmn.bin HED0/sub 5 and script/table/font leaves of
  data.lba changed), `batches.py lint` 17,223 entries 0 problems, `fit.py check` 0. Phase 6: story pass 27/27, 410
  Minor items open in docs/polish.md). Last builds: `build/hayate_np_en.iso` (full English, signed, smoke ok),
  `build/marker.iso` (factor 1), `build/stress.iso` (`--marker 2.5`), `build/wrap.iso` (FA panel test): the last three
  predate phase 7 (unsigned plain-ELF EBOOT).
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
  - Phase 5 width gate (this session; notes docs/re/vwf.md, rows docs/boxes.tsv):
    - textprobe logs each R1 object's capacity site + count (hook 0x08852690); `tools/debug/capmap.py` lists them.
      `tools/eboot.py` CAPS (one hook at 0x088526A0 overrides the count by return address) raises list rows, option
      labels/values, book select, anime/sound lists, button bars, labels; TICKERS raises the help bars per caller
      (pause help = item/keyword description: 128; others 96). Raising the shared wrapper site for all tickers hung
      the extras (heap). Marker build: every raised field draws in full.
    - Help bars and descriptions are tickers (scroll sideways when long): no px limit, glyph cap only.
    - Place names: dungeon banner top left, drawn by the one-glyph drawer 0x088516AC (VWF hook 0x088517A8, cap 32);
      `text.sce_rebuild` appends the line break a place name must end with (without it the banner drew garbage).
    - Script arena: scripts load into a 64 KB arena in the script manager; the 2.5x stress build hung New Game.
      SCE_ARENA = 128 KB (eboot.py), build.py asserts every sce + 0x44 fits.
    - `fit.py`: groups msg, place, room, item_name/kw_name, item_desc/kw_desc, help, pause_list, opt_label,
      opt_value, bar, notice, book_list, sound_list, anime_list, char_label, story_title (SPLIT/SAME); `bar` lint:
      button-bar labels keep the JP 　 runs and fit their JP label's width.
    - Torture line (all ASCII, double spaces, é – — quotes …) correct on R3, R1 ticker, R1 list, place banner
      (`work/qa/torture/`). Dream windows 1-6 put text at the same x0; JP lines reach the same edge: 360 px holds.
    - warp.py `pclate:OFF` (pc jump at the route's `|`); new scenes place_116, pause_items_desc, pause_keywords,
      dpause_bN / ditems_bN / dkw_bN (dream-book pause frames; the item list there still shows book 0's items).
  - Phase 5 finish (this session; docs/re/vwf.md "Where cmn5 strings are drawn", "FA answer panel", "Word wrap"):
    - Room names (cmn5 016-023): the real-world room select (square in the free roam), label bottom left, 160 px.
      Warped states crash on square (original ISO too): scene `room_select` plays the real story path
      (`sce:89,premash:15600`, ~25 min). Proof shot work/qa/boxes/room.png (ruler poked into RAM).
    - Obtained banner: title cmn5 005/006 + the item / keyword **name** (not cmn5 007, which no code draws), 250 px
      each; caps 0x088986C8 24, 0x088986D8 32 (built in every scene). Real getItem is op 0x0807 (0x0808 is
      another op). Scenes notice_item / notice_kw (`jumplate:116:N`, manager jump from the dungeon look mode).
    - cmn5 008/009 (no items / keywords) in the empty pause item list, 200 px (scene pause_items_none).
    - FA answer panel (triangle in an FA battle, scenes fa_input / fa_input_kw): item / keyword name 250 px, and the
      description in a box that wraps by itself at 160 px, 4 lines. New R1 word-wrap hook (tools/eboot.py, 0x08850D7C)
      so English breaks at word ends; fit.py `wordwrap` groups lint the line count with the same layout
      (tests/test_fit.py). Caps 0x08895AB0 32, 0x08895AC4 96.
    - fit.py: a string shown in several boxes is exported/linted once per box (`ALSO`: item/kw names -> fa_name,
      get_name; descriptions -> fa_desc), id#2 rows for boxes.py.
- **Phase 6 progress** (work/ is gitignored: batch files live only on this machine; merged English is in script/):
  - `tools/batches.py` fitted: script/ JSON real "\n" <-> `\n` in batches; box = fit.py group, width = fit.box_problems
    (px), eboot/sfo = UTF-8 bytes; `autowrap` pre-wraps msg to 360 px, balanced; dup_key: a msg/place line repeated by
    the same speaker is batched once and merge copies it (5,487 copies); `split [GLOB..]` limits to script paths.
  - glossary.md (rulings, voice table, names), docs/synopsis.md (17 chapters, `chapters` covers every entry),
    translator/reviewer/story briefs filled, docs/style-reference.md from the pilot; D8 Milady, D9 Mikage/Sakuya voice.
  - b001-b002: prologue 0089 pilot (controller), merged, checked in game (work/qa/pilot/sheet_2.png).
  - b003-b009: wave 0 (tab/*, eboot, sfo), merged (voice lists "<Name> Line N", "Dream Book: <Name>", "<Name>'s
    Tale", bars Pick/OK/Back/Play/Stop); item names in glossary; fit.py note tags fixed (`wordwrap:`), BAR_SLACK 12.
  - b010-b077: all dialogue, split in story order (hub 0087-0088 b010-b011, Nagi b011-b021, Maria b021-b033,
    Hinagiku b033-b039, Sakuya b039-b047, Isumi b047-b056, Ayumu b056-b068, finale b069-b077).
    Merged: b010-b015, b022-b062 except b016-b021 (Nagi 2) and b063-b077 (Ayumu 2, finale), still with translators.
    Reviewed and fixed (work/review/r_bNNN.md, fixes work/tl/fix_*.tsv): r_b001 r_b010 r_b022 r_b034 r_b040 r_b044
    r_b048; running r_b028 r_b053 r_b057. Minors filed in docs/polish.md (`tools/review.py minors NAME`).
    `tools/outfix.py FIX.tsv` patches unmerged out files.
  - Per-batch review: `tools/review.py NAME bNNN..` (pairs + review_agent.py claude) -> work/review/NAME.md; fixes via
    `batches.py fix`, Minors to docs/polish.md; then story pass per chapter (qa_gate.py).
  - All 77 batches translated and merged; `batches.py lint` 0 problems, no empty `en`. Every batch review done
    (last r_b074b: 主 "the hero" -> "a master" in 0076.267/0077.283/0078.277); Critical/Important fixed
    (work/tl/fix_*.tsv), Minors in docs/polish.md. Story pass: 27 chapters (dreams split ~100 KB, docs/synopsis.md);
    `tools/review.py story CHAPTER` -> work/qa/story/reports/, then `qa_gate.py verdict REPORT
    work/qa/story/verdicts/<chapter>.tsv --polish docs/polish.md`; a misparsed verdict gets a later line in
    verdicts/zz_overrides.tsv. Story pass done: 27/27 ok or fixed (fixes work/tl/fix_s*.tsv: Hayate's
    "Y-Yes, Milady!" copied by dup_key onto は、はい！ answers to Maria/Isumi/Hinagiku, 0220.020, 0225.018, 0072.239,
    0074.210, 0380.031); sheets regenerated after review got `fixed` lines in verdicts/zz_regen.tsv.
    Lesson: a dup_key copy carries its first copy's address term into other scenes; check copies' context.
  - eboot.132588 / 0076.220 keep a trailing 　 (edit tools strip it, so write it with `batches.py fix`).
  - Phase 7 (insert and check):
    - EBOOT: `eboot.load()` decrypts the dump's EBOOT.BIN with pyeboot (= work/elf/eboot.elf minus its 340 trailing
      bytes; the build no longer needs the dumped ELF), `eboot.sign()` re-signs (`~PSP`, decrypt-back checked). The
      67 UTF-8 strings go in through `text.eboot_patch(..., put=eboot.put, spill=eboot.spill)`. Every ELF write goes
      through `eboot.put` -> `build/<stem>.eboot_writes.txt`.
    - String room: the last 0x100 bytes of the .eh_frame cave (`eboot.STR_ROOM`). eboot.132684 "Ayumu's Dream" (slot
      11 bytes) lives there: its one reader is the save-title pointer table at file 0x13A5A8 (R_MIPS_32 words, segment
      1 relative); `pointer_words` repoints them and fails if a LO16 immediate builds the address. The entry's `max` in
      script/eboot.json is now the room budget (31) so lint measures it.
    - PARAM.SFO TITLE from script/sfo.json. Button bars: `fit.bar_pad` pads each label but the last to its JP width
      (spaces, then 　 for whole 16 px: the bar glyph cap is 40; d0058-13.002 pads to 38). In game:
      work/qa/warp/extras_sound_bgm/final.png, every label next to its icon.
    - `tools/romcheck.py` + `tools/romdiff.py` (copied from the skill); `tools/check.py` now always runs
      `batches.py lint` and `fit.py check`. Not covered by romcheck: what the sce/table edits do inside a changed file
      (test_text roundtrips cover the format) and the archives' unchanged files only through the ISO file compare.
    - Phase 7 review fixes (.harness review): `eboot.allowed_ranges(elf, text.EBOOT_RANGES)` (CODE_SITES + TICKERS
      words, cave + terminator, silenced relocs, string ranges and their R_MIPS_32 pointer words, worked out from the
      ELF, not the log); romcheck fails any logged write outside them (`writes_outside`). test_build: a stray logged
      write fails; `test_text_all_written` re-extracts the temp image and compares every sce entry and every table
      copy with en/jp (bars padded), per-table counts. `pointer_words` fails on any LO16 user. pyeboot output
      silenced (fd 1); romdiff closes its log (also a skill fix: scripts/romdiff.py).
- **Phase 8 progress:**
  - JP reference proof shots copied to `work/qa/tour_jp/` (from the original-ISO regen). English regen
    (`regen.py --iso build/hayate_np_en.iso --jobs 4`) exit 0, all scenes ok (states now English; rerun after gfx
    changes: the build changed since, plates only).
  - `tools/debug/tour.py [NNNN|A-B..]`: dialogue tour, warp `fast,sce:N` (new warp setup `fast` = text speed Fast,
    system data +0x18), mash circle every 90 frames with a shot just before each press, budget (messages + 8) x 90;
    sheets `work/qa/tour/sheets/<NNNN>/sheet*.png` = dialogue-box crops (BOX 0,172,480,100) at zoom 2, `--changed
    0.01`. 0089 alone: ~3.5 min, 15 sheets; whole run est. ~1 h at --jobs 4. Not run in full yet. JP reference tour:
    same with `--iso rom/hayate_np.iso --out work/qa/tour_jp_dlg`.
  - `tools/gfx.py` (graphics text, D5): SPECS = texture name -> rects with English lettering (M+ Rounded, fill +
    outline sampled from the JP lettering, mapped to the texture's own palette; size unchanged); build.py calls
    `gfx.apply`, romcheck allows exactly those files/subs (and their archive: `ARCHES`). `gfx.py show NAME` writes a
    before|after PNG to work/gfx/show. Done: speaker name plates data_0013-0019_000_0 (19 names, checked in game in
    the 0089 tour: English, centred). 天の声 = "Heavenly Voice", 泉 Izumi (glossary note).
  - gfx.py grew (this session): `cells` specs (a label built from per-glyph sprites at a fixed pitch: each letter
    goes whole into one cell, even tracking searched), `PATCHES` (layout UV records in a PAC sub, old bytes asserted;
    `targets()` feeds romcheck), `inpaint` (text on art: the rect is filled by diffusion from its border, then
    lettered), colour sampling per texture over all its labels (`_sample`: outline = depth-1 colour, fill = the
    stroke core; `sample: lum` + `swap` for text on opaque bands). Layout records: 8 floats = 4 UV corners over a
    power-of-two texture size, then x, y; scratch finder idea: scan PAC subs for that pattern.
  - Done and seen in game (cold boot, build/hayate_np_en.iso): title menu data_0003/0004_000_0 (New Game /
    Continue / Options / Extras; the selected label is per-glyph cells, Continue's か/ら records repointed to free
    cells; shots work/qa/gfx/title_sheet*.png); pause headers data_0022-0028_003_1 (Menu, Items, Keywords, Options,
    Story Map; shots work/qa/gfx/hud_sheet.png, dream styles 2/4/5/6).
  - Done, checked only in `gfx.py show` (not yet seen in game): HUD Keywords/Items data_0013-0019_000_1 +
    data_0021_000_2 (layout rects 336,104/128 96x24; which screen draws them is unknown: dungeon look HUD?), map
    select frame title "Destination" data_0013/15-18_000_3, map select screen data3_0303_000_1 (Destination + OK/Back;
    likely the real-world room select: scene room_select, ~25 min premash, run it in the background), pause item
    list label 所持アイテム -> "Inventory" data_0022_000_0 (not visible in pause_items' final frame).
  - English title logo (this session, commit 80dc7e3): `tools/logo.py` draws "Hayate the / Combat Butler!! /
    Nightmare Paradise" with Lilita One (fonts/, OFL, docs/fonts.md); gfx.py `art` specs composite it (under
    clear / inpaint (harmonic-smoothed) / rows (sky band) / keep, `opacity`). Done: data_0001_000_5 (whole logo),
    intro pieces 6 (chunks), 9, 10 (flash shapes), 11-13 (one sprite per JP letter -> Ni|gh|tm|ar|e|Pa|ra|di|s|e),
    7 ("2nd season" sprites cleared), 14 (legal line, squeezed); title menu bg data_0003_000_1; loading screens
    data2_0374-0381 (tinted by their palettes); save pictures data_0064-0069_000_1; `PSP_GAME/ICON0.PNG`
    (build.ICON_PATH, romcheck allows it). Boot splash legal line data_0000_1/2. Seen in game: logo intro + title
    (work/qa/logo_en/sheet*.png), title menu (work/qa/gfx/extras_en_sheet.png).
  - Extras: titles data_0057/0058/0059/0061/0062 (Extras, Sound/Story/Animation/CG Gallery) and the Characters /
    Animation tab labels (0058_000_1, 0061_000_1, 0058_000_6); seen in game (extras_sound, extras_anime).
    Gag sign data_0020_048/050 "Can't show / you this!" (gfx show only; scene not located).
  - Extras carousel label (this session): strip data_0057_000_11 redrawn as four whole phrases (Animation / CG /
    Story / Sound Gallery); the 20 per-glyph sprite records (ANM, data 0057 sub 1, found with `tools/uvscan.py`)
    patched: each label's middle sprite gets a phrase-wide quad centred on the label (JP pitch 17.5 px), the rest
    empty quads (gfx.py `_carousel`). Seen in game: work/qa/carousel_en2 vs carousel_jp2 (only 4 labels exist; the
    ム/ビ cells are unused). States: work/states/xm_en.ppst / xm_jp.ppst (extras menu).
  - Button bars (this session): `fit.bar_pad` pads against the running pen, so every label starts at its JP x (the
    extras bars had drifted 7 px right and cut "Back"); caps raised for the CG (0x08868E38) and animation
    (0x088619C0) bars ("Back" was missing / "Bac"); lint: the bar may end at most 8 px past the JP one (`LAST_SLACK`;
    cmn5.004 exempt, drawn nowhere found). Seen: work/qa/warp/extras_{anime,cg,sound,sound_bgm,story}/final.png.
    textprobe over 27 menu scenes on the English build (work/qa/probe_en): no other R1 object at its glyph cap.
  - Staff roll (this session, D3): `tools/credits.py` = every line of data_0071_002_5-14 in English (headers,
    roles, companies, cast with the actors' romaji, ~200 staff names in Hepburn; unsure readings in docs/polish.md
    "Credits") + the layout patch of data 0071 sub 3 (ANM records found by scanning, texture by name hash): each
    record gets its English line's width, kept centred / flush left (role labels) / flush right (company lists) as
    the JP list was, centred lines never past the JP right end + 4 (cast brushes reach the screen edge). The header
    stars are drawn by code at fixed JP offsets, so the star sprite (tex 5) is cleared and drawn into each header
    sprite around its text. gfx.py: PATCHES values may be functions of the archives; `pic` art specs.
    `warp.py` `pc:`/`pclate:` now take JP offsets and map them to the loaded (grown English) script, so
    credits_72-79 warp on English builds. Seen in game: work/qa/credits_en (credits_72, 150 frames, sheets2/),
    JP twin work/qa/credits_jp.
  - Item art (this session): gfx.py `textpic(lines, angle, shear, stack, ring)` = a `pic` of lettering (rotated,
    slanted, one letter per row), `under: "erase"` = repaint only the JP strokes (`erase` mask fn of RGBA: `_dark`,
    `_grey`, `_off`; grown by `grow`) by diffusion from the rest of the rect. Done: data2_0002 (Monster Chow /
    Consommé), 0011 (封 -> SEAL), 0021 (御守護 -> stacked LUCK), 0044 (Mixed Doubles / Tennis Cup); data3_0230 (3D
    charms, LUCK), data3_0216/0251 Romantic Stone 乙/甲 -> B/A (the script's names). Seen in game: the item list
    picture, work/qa/items_en/sheet.png (setup `fast,sce:96,book:N,items`, Start at 320: plain 200 misses the pause
    on English text). data3 plates only in `gfx.py show` (3D rooms not located). data3_0228_000_1 ○×開/○×? plaques
    stay JP (no dialogue names them, the second kanji is unreadable: background signage default).
  - Load logs (this session): regen.py writes `work/qa/regen/<scene>/loads.tsv` (frame, archive 1-4, file) from a
    loader hook; `tools/debug/loadlog.py SCENE|--setup/--route` logs one run, `loadlog.py --find data2:372,...` lists
    the regen scenes that load given files. Boot + 9000 frames idle on the title loads only data 0/1/3/5 (no attract
    demo, no data 2 trial title). No `li 0x174/0x175` (data2 372/373) in the code. Over the whole regen: data 2 and
    data2 372 never load; data2 373 ("2009年春発売予定" ad) loads only in end_card = s0417, and no sceJump in any
    script targets 0417 (targets end at 0415): trial leftovers, reachable only by the warp, left Japanese.
  - warp.py fix: the warp swapped the file only in the path builder, so the script manager read the target with
    0089's size; English 0074/0077/0078 (> 0xC000) came in cut and credits_74/77/78 failed. Now swapped at
    0x088AC2B8 (docs/re/debug.md). regen: a scene's SystemExit fails that scene, not the run. items_bookN rows:
    `fast` + Start at 320.
  - docs/visual-qa-brief.md written (standing non-bugs for this game).
  - Visual-QA gate (this session): manifest work/qa/manifest.tsv = work/qa/tour (`--glob "*sheet*.png"`): the 946
    dialogue sheets + work/qa/tour/menus/<scene>/sheet.png (English | original pairs of every named scene's proof
    shot, `sheet.py SHOT --compare work/qa/tour_jp/SHOT --div 1`). Reviews: `tools/review.py visual CHUNK` (review
    agent claude, JP twins named in the prompt) -> work/qa/vqa/<chunk>.md -> work/qa/verdicts/<chunk>.tsv.
    `regen.py --iso rom/hayate_np.iso --shots work/qa/tour_jp --states work/states_jp --runs work/qa/regen_jp`
    makes JP reference shots without touching English states (work/qa/tour_jp had stale marker-build shots: all
    named scenes regenerated from the original ISO).
  - Menu round 1 (84 sheets, 18 issues) fixed in 58384c3: FA panel tab titles (data_0021_000_3), save-data icons
    in the EBOOT (3 PNGs + their li length words, eboot.SAVE_ICONS; PPSSPP's save dialog showed the JP logo),
    cast credit lines (one size, <= 206 px: they ran off their brush strokes), bar icon gaps (fit.BAR_LEAD),
    volume "Low" x -10 (eboot OPT_LOW_SITES), capture misses (pause_keywords row dropped: duplicate of
    pause_storymap; notice_item 220 frames; dream4_intro 1800: only timing, the scene goes on).
  - Done since: JP twin tour complete (work/qa/tour_jp_dlg, 349 scripts, the same 30 known stops); named scenes
    regenerated on build 370166e5 (85/85) and their menu pairs re-reviewed: all 40 changed sheets ok. Dialogue
    review round 1 done: 32 chunks, 40 issues, list in work/qa/vqa/round1_dialogue_issues.txt (one chunk wrote ids
    without the `sheets/` prefix, 0138-0146...: those sheets show up again in `qa_gate.py todo`).
  - tour.py sheets now keep a tile at 0.2% changed pixels (CHANGED; was 1%): 0085.002 "...I see." after "..." was
    dropped from the sheet although drawn. All sheets need `--sheets-only` again (EN and JP twin).
  - Round-1 dialogue fixes (d8e1e0d): dialogue window line start x 75 -> 65 (eboot.MSG_X0: the constructor's lwc1
    points at the pool's -175.0); boxes.tsv `rest=340` = lines 2-3 budget (moon ornament x 409-437, bobs y ~219-254),
    read by fit.line_limit and batches.autowrap; 292 entries reflowed (breaks kept only after sentence ends; "Demon
    Lord", "Breakdown Wrench", "awfully creepy" kept on one line), 31 four-line entries shortened, 173 "Milady" ->
    "milady" when referred to (kept: vocatives 0229.014 / 0412.019 / 0375.012, title-case choice labels d0051/d0055,
    "Demon Lord Milady"). Fix files work/tl/fix_vqa1*.tsv. Seen in game: work/qa/tour_x0 (0089, 0317). Dream
    windows' left frames all end before x 65 (JP shots, work/qa/scratch_dreamboxes.png). 0417 end card + moved text
    start added to docs/visual-qa-brief.md standing non-bugs. Regen on d8e1e0d: 434/434 ok.
  - `tools/debug/menupairs.py`: rebuilds work/qa/tour/menus/<scene>/sheet.png (EN | JP pair) for every named scene.
  - Round 2 (build d8e1e0d): full tour work/qa/tour_d8 (same stops as the JP twin, plus 0085: an ending, final
    frame blank after its dialogue like 0081-0084/0086; "...I see." now shown), JP twin sheets re-cut at 0.2% (949),
    menu pairs: 26 changed, 25 ok. Dialogue: 31 chunks, 868 ok, 43 issues (work/qa/vqa/round2_issues.txt), fixed
    in the working tree after it:
    - `tools/breaks.py` (new): line-break lint + re-breaker (weak line ends "I / a / the / kind / no / all / Oh",
      capitalised name pairs, "didn't / ya", a sentence's first word stranded at a line end); 1,476 entries
      re-broken, 97 left with no better break. `--early` lists clause lines the next word would still fit on
      (~4,000, most mirror the JP layout: report only; re-breaking them all made lines worse).
    - Hand breaks: 0096.036, 0098.029, 0157.030, 0162.032/0163.041, 0257.007, 0259.019, 0317.095, 0327.055.
      Cause: batches.autowrap balances a paragraph wider than the box into narrow lines ("please stand / back"):
      give rows whose lines fit, or autowrap re-breaks them.
    - milady after "..." (12: "That's... milady and", "I'm taking... milady back", "Could it be... milady's",
      "Is that... milady?"); 0309.001 back to "Milady" (addressed); "Yes, Milady?" -> "." where JP is はい、お嬢様。;
      dots-only "......" lines -> "..." (glossary rule), 72 rows in work/tl/fix_vqa2b.tsv.
    - 0368.034: my round-1 shortening hit the wrong id (meant 0368.044) and gave Hayate the narration: restored.
    - Not issues: 0257 line 3 ends at x ~380 in the frame (reviewer guessed 444); fit's widths run ~5% wide.
  - Round 3 (this session): full tour on build 18d655d (work/qa/tour_r3; same 30 known stops + 0085), sheets copied
    to work/qa/tour/sheets, the capture-timing scripts re-toured with `--mash 70` (work/qa/tour_m70r3, copied to
    work/qa/tour/sheets_m70), `qa_gate.py init --build`: 700 sheets to review, chunks chunk_1b01ecc5f3f0_000-023,
    reviews via `tools/review.py visual` (log work/qa/vqa_r3.log).
  - Book select centred (code, after the round-3 tour: needs the round-4 tour): English rows ran 23 px right of
    centre; eboot.BOOKSEL_X points the row x load at .rodata -90.0; inkbox margins 42/46 vs JP 67/71 (same 2 px).
  - Text coverage (new, this session): `tools/debug/cover.py` (msg = op handler 0x088B1168 a3 + the built image's
    message ranges; tables/place names = R1 line text match; `strings.tsv` per build), `tour.py --cover`,
    `cover.py scenes [--scenes tools/debug/cover_scenes.tsv]` (list scrolls, generated by
    tools/debug/cover_scenes.py). Runs: work/qa/cover/scenes (85 named + list scrolls), work/qa/cover/tour (full
    tour with --cover). Then `textcover.py work/qa/cover work/qa/cover/strings.tsv --waive docs/text_unshown.tsv`.
    Named scenes alone: 625/16,400; still unseen tables: dream item/keyword tables d0051-0056 (fixed route: sce:96),
    voice lists d0058-3..10 (route fixed: 2nd circle + rtrigger), a few extras rows (d0058-11..13, d0059-4/5,
    d0061-3..9), cmn5 (11), d0043-3 (7), d0022-8 (2).
  - Graphics rows now seen in game: map select "Destination" + OK/Back (work/qa/shots/room_select.png), FA panel
    Keywords/Items tabs (fa_input, fa_input_kw). Still unseen: dream HUD Keywords/Items strip data_0013-0019_000_1,
    Inventory label data_0022_000_0 (template search of 17,829 tour frames: no hit), gag sign, data3 plates.
  - Round-3 review done: 24 chunks (chunk_1b01ecc5f3f0_*), 605 ok, 101 issue (work/qa/vqa/round3_issues.txt), almost
    all line breaks. Fixed in 88049d9: breaks.py now flags a sentence's last word pushed to the next line ("I beg /
    ye."), one-word last lines, and Ms./Mr. before a line break (TITLES); the rebreaker penalises one-word lines
    anywhere; 410 entries re-broken (work/tl/fix_vqa3a.tsv), hand fixes fix_vqa3b/3c (phrase splits "put off",
    "off chance", "get lost", "Isumi & Nagi", quotes; "What doesn't?" in 0198/0203/0208 (JP 何がですか？ after
    腑に落ちません), 0089.128 milady, 0257.008 line 3 shortened). Not changed: 0166/0167 "What is?" (after "That's
    weird"), ellipsis-only tiles.
  - Polish pass done (a2e6dfc): all 414 docs/polish.md items ticked (`tools/polishitems.py` lists open items with
    the current English and the review file's detail; `tick LEDGER`); fixes work/tl/fix_polish1-13.tsv + a breaks.py
    re-break (fix_polish_breaks.tsv); waivers name the reason (px budgets, honorific/glossary lint, passed checks).
    `tools/pxw.py "text" ..` = px width in the game font.
  - Script entries (new): `tour.py NNNN:K | NNNN:e | --entries` warps `fast,sce:N,pc:<table[k]+2>` (header +8 =
    entry count, table at 0x20) into dirs NNNNeKK; `--list` prints the jobs. 1,187 entry jobs hold 9,070 messages
    that the entry-0 tour never shows (hub talks 0087/0090-0095, look-mode branches). Test (0087:31, 0091:e, 0120:2):
    all ran, 62/64 .. all target messages shown (cover log). These messages have had no visual QA yet.
  - **Round 4 tour** (build 167e3b14): `tour.py --entries --cover` into work/qa/cover/tour_r4 (logs
    work/qa/tour_r4.log, r4c.log; r4b died on a locked log.txt, its jobs ran unprinted: judge by final.png). JP twin
    of the entries done (work/qa/tour_jp_dlg, 221 stops = the same \clearbook/ending stops). 258 English entry jobs
    failed `pc:` (map_pc finds the JP bytes only where English didn't move the operands): new warp setup
    `entry:K` reads entry K from the loaded script's own header; tour.py uses it. `tour.py --skip LOG` resumes.
    Dream item/keyword tables: new warp setup `tab:N` swaps the table load (data 0050 -> 005N; `book:N` alone kept
    the real-world table), cover_scenes rows use it: d0051-0056 all shown (work/qa/cover/scenes_r5).
    Place names now count: cover.py hooks the 0x80C/0x804 op handlers (test 0116: n00-n03 logged).
  - **Coverage 16,223/16,400 + 93 waived** (work/qa/cover: tour_r4, tour_m1-m6, scenes_r5-r11): left only the voice
    list lines d0058-8/9 (runs cov_voice / cov_voice_ayumu / cov_voice_mikage were still logging; rerun
    `cover.py scenes --scenes <those rows>` if they died). Message-jump tour: `tour.py --missing TEXTCOVER_OUT
    [--split N]` warps `msg:IDX` (dirs NNNNmIII; JP twins in work/qa/tour_jp_dlg). Waived: 24 dream-3 destination names (same text shown
    elsewhere), cmn5.023, d0058-12.004/13.001/13.003 (docs/text_unshown.tsv). inkbox: booksel centred
    (work/qa/inkbox.txt).
  - **Round 5 (done, phase 8 passes):** 47 chunks, 1,326 ok, 59 issues, all handled: reshots clean (load-poll fix:
    poll 20 frames except `msg:` jumps), 4 lines fixed (work/tl/fix_vqa5.tsv, fix_vqa5b.tsv), re-toured and reviewed
    on ce7e7b95/dc2d0481 (chunks_r5b/r5c); manual rechecks in work/qa/verdicts/recheck_r5.tsv (0417 end card is the
    2009 trial leftover, standing non-bug). Final gate: `qa_gate.py check work/qa/manifest.tsv work/qa/verdicts`
    exit 0 (2,763 sheets, build dc2d0481 waived as a text-only hotfix over the toured 7a13f3b9); textcover
    16,370/16,400 shown, 30 waived, 0 failing (the 63 0080 waivers dropped: entry jobs show 0080 now).
    Tour stops left as the game's own: 0080e02 and 0085 final frame blank, CPU-stuck FA/clearbook jobs (same on JP).
    History of the round: build 7a13f3b9 (TYPE_DELAY, fix_vqa4, CAST_CAP 190; smoke ok). Driver
    work/qa/cover/missing/r5.sh (log work/qa/r5_driver.log): regen, `tour.py --entries --cover` -> cover/tour_r5,
    the six `--missing` lists (work/qa/cover/missing/miss*.txt; miss5s `--split 3`, miss6s `--split 1`) ->
    cover/tour_r5m1..m6, mash-70 set -> work/qa/tour_m70r5, menupairs. Then: copy each key dir whole into
    work/qa/tour/sheets (tour_r5, then r5m1..m6 in order; m70 into sheets_m70), `qa_gate.py init work/qa/manifest.tsv
    work/qa/tour --glob "*sheet*.png" --build build/hayate_np_en.iso`, `todo --size 30 --out-dir work/qa/chunks_r5`,
    review (`xargs -P 6 -n 1 tools/review.py visual`), fix, `qa_gate.py check` exit 0. Textcover already passes
    (`textcover.py work/qa/cover work/qa/cover/tour_r4/strings.tsv --waive docs/text_unshown.tsv`: 0 failing).
    Round-4 results: 2,185 ok, 19 issues, all handled (8 FA timing -> TYPE_DELAY, 5 lines fix_vqa4, credits cap,
    0236/0239 breaks, story viewer margin accepted in work/qa/verdicts/recheck_r4.tsv).
  - **Round-4 visual QA** (manifest re-inited on 167e3b14: 2,724 sheets, chunks work/qa/chunks_r4, 74 chunks,
    `ls work/qa/chunks_r4/*.txt | xargs -P 6 -n 1 python -X utf8 tools/review.py visual`, log work/qa/vqa_r4.log).
    Issues so far: FA-debate lines (they advance on their own) shown whole only briefly / cut in the capture:
    **fixed in the working tree** by eboot.TYPE_DELAY (reveal delay per glyph Slow 6->3, Mid 3->1; FA forces Mid);
    seen in work/qa/scratch_t90 (0212 "I'm sorry..." now whole). That is a code change: after all round-4 fixes,
    rebuild, regen, full re-tour (`tour.py --entries --cover` + the m-rounds' `--missing` lists, or a fresh
    textcover + `--missing`), re-init, review changed sheets. Other issues: 0222 one-word last line, 0270 Tama
    break, extras_story_play text x 45 vs JP 70 (story viewer window: MSG_X0 moved all windows 10 px left),
    0073m286 credits banner line wider than its brush.
  - **Next:** after it: the JP twin of the entry jobs (`tour.py 72-420:e --iso rom/hayate_np.iso --out
    work/qa/tour_jp_dlg --jobs 6`: `A-B:e` runs only the entries), copy tour_r4 sheets into work/qa/tour/sheets, `--mash 70` set into sheets_m70,
    `qa_gate.py init ... --build`, review changed sheets (`tools/review.py visual`), recheck_r3.tsv for round-3
    issues fixed elsewhere, `qa_gate.py check` exit 0; regen + menupairs.py (booksel x changed); coverage:
    `textcover.py work/qa/cover work/qa/cover/tour_r4/strings.tsv --waive docs/text_unshown.tsv`.
  - **Coverage now** (work/qa/cover: full tour --cover on 18d655d + 85 named scenes + list scrolls): 9,700/16,400.
    Missing: 5,432 msg (script entries other than 0: hub talks 0087/0090-0095, look-mode branches; needs a per-entry
    run: warp `sce:N` + `pc:<entry offset>` from the header entry list, mash, `--cover`; or step the message op over
    each slot), all 665 place names (the R1 hook never matched them although place_116 shows 0116.n00: find the
    banner's renderer/line form with textprobe place_116), dream item/keyword tables d0051-0056 (cov_items_bN now
    use sce:96; rerun `cover.py scenes --scenes tools/debug/cover_scenes.tsv`), voice lists d0058-5..10 (rtrigger
    route: check), small extras rows, cmn5 x11 (000 test message, 007 dead: waive with reasons in
    docs/text_unshown.tsv).
  - (old plan, done above) Round 3 (build b2a45b2c = working tree after the fixes above, smoke ok, check ok): full tour
    (`tour.py --iso build/hayate_np_en.iso --out work/qa/tour_r3 --jobs 4`, ~1 h), replace work/qa/tour/sheets with
    its sheets, `menupairs.py` after a regen (names scenes; text-only change, so regen only if menus show dialogue:
    fa_block*), `qa_gate.py init ... --build build/hayate_np_en.iso`, `todo --out-dir work/qa/chunks`, review with
    `ls chunks | xargs -P 4 tools/review.py visual`, mark round-2 issues fixed in work/qa/verdicts/recheck_*.tsv
    after looking at the new sheets. Capture timing: 0408 sheet / 0409 sheet_2 (round 2), 0211, 0215, 0413 sheet_5,
    0415 sheets 2-4 (round 1): `tour.py THOSE --mash 70 --out work/qa/tour_m70`, look, verdict.
  - Round-1 dialogue issues (done in d8e1e0d, kept for reference; work/qa/vqa/round1_dialogue_issues.txt):
    - **Page-advance moon** (0089 sheet_7, 0223, 0224, 0239, 0243, 0317 x3, 0319 x2): the box's moon ornament
      sits at screen x 409-437, y 226-254 (lines 2-3; work/qa/scratch_moon.png from work/qa/tour/0317/f000450.png);
      msg lines run to x 435 (360 px from x0 75). Estimate (work/qa/vqa/moon_estimate.py, full greedy reflow):
      limits line 1 <= 340 / lines 2-3 <= 330 px -> 1145 entries rewrap, 88 need > 3 lines; with the text start
      moved 10 px left (R3 line start +0x164 = -165 -> -175: the left swirl ends ~x 55) -> 647 rewrap, 47 over 3
      lines (shorten those). Plan: move x0 (eboot, a CODE_SITES word; check every window style's left edge in the
      book:N dream shots), set per-line limits in fit/batches (boxes.tsv msg + a lines-2-3 limit), reflow via
      `batches.py fix`, rewrite the >3-line ones, lint, rebuild, re-tour.
    - **"Milady" referring, not addressing** (glossary: lowercase mid-sentence): 0196, 0198, 0201, 0203, 0206,
      0330, 0334, 0365, 0368, 0369 and the rest: work/qa/vqa/milady_candidates.txt (256 hits not set off by
      punctuation; lowercase only where the previous word is a letter-word, keep sentence-initial, stutters
      "M-Milady", "Milady'yy"). Write id<TAB>English rows (\n as backslash-n) to work/tl/fix_vqa1.tsv,
      `batches.py fix work/tl/fix_vqa1.tsv`.
    - Line breaks: 0140/0144/0148 .033 "awfully / creepy" (drop the \n), 0145/0149 "Demon / Lord", 0152 .230/.354
      "Breakdown / Wrench" (keep names on one line).
    - Capture timing, not bugs (re-tour with `--mash 70`, work/qa/tour_m70, shows the full lines): 0211 sheet/
      sheet_3, 0215, 0085 (with the new threshold). 0413 sheet_5 / 0415 sheet_4 last lines missing and 0415
      sheet_2/3 mid-typing: re-check with --mash 70 (budget or timing). Mark with `id<TAB>fixed<TAB>note` in
      work/qa/verdicts/recheck_<n>.tsv after looking at the new sheet.
    - 0417 end card 2009年春発売予定: unreachable trial leftover (no sceJump to 0417), stays JP: add it to the
      standing non-bugs in docs/visual-qa-brief.md and mark ok.
  - Then: `qa_gate.py check work/qa/manifest.tsv work/qa/verdicts` exit 0 on the final build.
  - Graphics text left (any gfx change makes every tour sheet stale for `qa_gate.py scope`):
    - Find where the "not yet seen" rows above are drawn (HUD Keywords/Items, map select, Inventory, gag sign,
      the data3 Romantic Stone plates / 3D charms): `loadlog.py --find data:21,data3:303,data3:216,...` over the
      regen logs names the scenes that load them (data3 216/228/230/251 loaded in no regen scene).
  - work/tex/all PNGs of data_0023_003_1 / data_0026_003_1 are stale noise; `tth.decode` reads them fine.
  - Regen on build e0eb8a1+ done (435/435). Full English `tour.py --iso build/hayate_np_en.iso --out work/qa/tour
    --jobs 4` done: 349 scripts, 946 sheets (work/qa/tour/sheets/<NNNN>/sheet*.png). 30 scripts "fail" the same way
    on the original ISO (`tour.py <those> --iso rom/hayate_np.iso --out work/qa/tour_jp_dlg`, same exit codes and
    crash frames): endings 0081-0084/0086 and 0330 end on a blank frame; the \clearbook / chapter-end scripts
    (0107-0115, 0169-0174, 0229-0234, 0269-0274, 0326-0332, 0362, 0376, 0380) hit a memory exception at the same PC
    after their dialogue (warp context: the book state a real playthrough has). Not translation bugs; their sheets
    hold the dialogue before the stop. work/qa/tour_jp_dlg so far holds only those 36 scripts.
  - Then: full JP twin tour (`tour.py --iso rom/hayate_np.iso --out work/qa/tour_jp_dlg --jobs 4`, ~1 h), `qa_gate.py init work/qa/manifest.tsv work/qa/tour --glob
    "*sheet*.png" --build build/hayate_np_en.iso`, plus menu/scene proof shots (work/qa/shots, full frames, div 1)
    in the manifest; review chunks with the skill's `scripts/review_agent.py` (agent claude) and
    docs/visual-qa-brief.md (written); `qa_gate.py check` exits 0.
  - `inkbox.py` on choice/centred boxes, stress saves, `textcover.py`.
  - Polish pass over docs/polish.md (410 Minor items) alongside.
  - System dialogs with line breaks the JP lacks (eboot.12fdc4, 12fec0, 130518, 1305f8): add the no-Memory-Stick
    boot, autosave notice and changed-stick prompts to the QA tour and look at them; real-hardware checklist item.
  - `opt_value` budgets differ per row (45 px is the smallest).
  - Pause scenes' routes press Start at a fixed frame: on long text (stress build) they land mid-typing and miss the
    proof. Mash circle before Start in scenes.tsv when QA needs them on English builds.
  - Phase 6 notes: punctuation-only lines (~300, ………, ！？) need English punctuation (batches.py `needs_english`
    skips them); copy `assets/batches.py` into tools/ and fit its ADAPTER (NEWLINE is a real "\n"; TOKEN `[XXXX]`);
    translators get px budgets from docs/boxes.tsv and `fit.py check` as the fit lint (item/keyword names must fit
    the item list, 180 px; descriptions 4 word-wrapped lines of 160 px for the FA panel, and also scroll in the
    pause ticker, 128 glyphs). cmn5 007 (を取得しました) is drawn nowhere found: translate it plainly ("obtained").
- **Open bugs:** none.
- **Debug-tool limits:** a bare sNNNN warp keeps book 0, so dream scripts draw the real-world text window; each
  dream has its own window style (see dreamN_intro, items_bookN): add `book:N` to the setup when QA needs the real
  window width/style for a dream's text (phase 5 width gate). Script entries other than 0: `pc:` at load, or
  `jumplate:F:E` from a dungeon's look mode (not the real-world free roam); the real-world room select only through
  `premash` (warped states crash on square), docs/re/debug.md;
  PSP system save/load/message dialogs are drawn by PPSSPP (English buttons), not game text; the script map in
  `docs/re/debug.md` (which file is which ending) is from op positions and shots, still to confirm against the
  extracted text (script/sce/0081-0086.json).
- **Waiting on the user:** none blocking (owner answers are in docs/decisions.md D1-D12). Non-blocking, defaults taken:
  - Publishing v1.0: done (GitHub release v1.0, zip attached). Repo stays private per the owner (D14); making the
    repo public later is the owner's call.
  - Title logo: a new English logo (D10), not a copy of the official US series logo art; "2nd season" dropped.
  - Background signage painted into 3D rooms and scenery (おでん lantern, 消火栓, talismans, grave, unreadable notices;
    graphics.md last row) stays Japanese by default (diegetic, mostly unreadable at game resolution); item pictures,
    puzzle props named in dialogue, logo, menus, HUD, credits are translated per D5.
  - The title logo will be redrawn in English ("Hayate the Combat Butler!! Nightmare Paradise"), D5.
