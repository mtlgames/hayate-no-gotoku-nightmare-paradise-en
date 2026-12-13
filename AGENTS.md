# Hayate no Gotoku!! Nightmare Paradise (PSP) English translation

Skill: translate-retro-game; `python tools/skill.py` prints its folder. Read its SKILL.md (and `references/platform-psp.md`) before ROM, text or QA work. `"$(python tools/skill.py)"` works in bash and PowerShell; never paste a `plugins/cache/<hash>` path.

## Commands (run from repo root)
- Hooks:    `git config core.hooksPath tools/hooks` (once per clone; pre-commit runs the check)
- Build:    `python -X utf8 build.py` -> build/hayate_np_en.iso + `.eboot_writes.txt` (checks the dump against `rom.sha1` first; decrypts and re-signs EBOOT.BIN with pyeboot; `--marker` marker text, `--qa ID=TEXT` one-line overrides; edits go in `apply_edits`: font `tools/engfont.py`, code + EBOOT strings `tools/eboot.py` (every write through `eboot.put`), text, SFO title)
- ROM check: `python -X utf8 tools/romcheck.py [ISO]` (file set, EBOOT write log via romdiff, archive leaves, SFO; tests/test_build.py runs it on a temp build)
- Probe:    `python -X utf8 tools/debug/textprobe.py SCENE.. [--iso build/marker.iso]` (every text object drawn, + shots); fit lint `python -X utf8 tools/fit.py check`
- Check:    `python -X utf8 tools/check.py`  (tests + lint; the pre-commit hook runs this)
- Text:     `python -X utf8 tools/text.py dump|check|speakers` (script/ JSON from the dump, never overwrites without `--force`; build inserts every non-empty `en`)
- Smoke:    `python -X utf8 "$(python tools/skill.py)/scripts/emu.py" build/hayate_np_en.iso --out work/qa/smoke --route tools/routes/boot.txt --smoke`
- Warp:     `python -X utf8 tools/debug/warp.py <scene|0072-0420> [--iso build/hayate_np_en.iso] [--shot-every N] [--mash N]` (cold boot to any scene: `tools/debug/scenes.tsv` names, or sNNNN = data.lba sce file; `docs/re/debug.md`; never ask the user to play to a scene)
- States:   `python -X utf8 tools/debug/regen.py [--iso ...] [--jobs 4]` -> `work/states/<scene>.ppst` + `work/qa/shots/<scene>.png`, exit 1 on any miss; then `emu.py ISO --state-in work/states/<scene>.ppst ...` (rerun after code/font/graphics changes)
- Release:  `python -X utf8 tools/release.py --version X.Y` (patch + verify; never publish without the user)
- Clean:    `python -X utf8 tools/clean.py` (lists rebuildable/downloadable files; `--yes` deletes)

## Paths
- Original ISO: `rom/hayate_np.iso` (renamed from `Hayate no Gotoku!! Nightmare Paradise (Japan).iso`; gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`). Emulator: PPSSPP v2.0 in `tools/ppsspp/` (gitignored; `SOURCE.txt`), xdelta3 in `tools/xdelta3/`. Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/` (JSON). Tables: `tbl/`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the plugin's agent types (`translate-retro-game:<type>`), never general-purpose.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- Boot: an autosave notice needs `circle` (Japanese confirm) at ~frame 900; `--mash` did not clear it, use explicit route steps.

## Status
`docs/status.md`: done, next, open bugs. Update it at the end of every session.
