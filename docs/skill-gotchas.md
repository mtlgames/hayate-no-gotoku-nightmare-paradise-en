# Skill gotchas (one line each: reference file, then the fact)

- platform-psp.md: the EBOOT dump via `--emu-arg=--appendconfig=F` worked only with an absolute path to F and one merged `[General]` section (`IgnoreBadMemAccess` + `DumpFileTypes = 7`) plus the rest of ppsspp-hw.ini; a relative path with a second `[General]` block dumped nothing, silently.
- emulator-qa.md: `emu.py --mash N --mash-key circle` did not clear this game's boot autosave notice (PSP); an explicit route step `10 circle` at frame 900 did (`--selfcheck --mash-key circle` passed).
- platform-psp.md: a game font can be a TTH texture (not GIM) with PSP swizzle; gim.py doesn't apply. Wrote tools/tth.py (swizzle guessed by row roughness).
- pipeline.md: context-mode trims any Bash/Read output over ~4 KB to a stub, including `--help`; redirect to a file and Read with limit, or print only summaries.
- platform-psp.md: a per-image swizzle guess (row roughness, colour difference, block-seam score) each misread a different set of textures (flat-topped splash, skies, striped card frames); in this game every texture was swizzled. Test "always swizzled" on a compare sheet before writing a guesser.
- graphics.md: a decoder that aborts a whole texture container on one unknown format hides images from the survey (377 fmt-4 images here); count skipped formats per archive before calling the survey done.
- graphics.md: `review_agent.py claude` with 8 contact sheets per prompt (tile names listed per sheet, TSV reply) surveyed 2389 textures in ~10 runs; ask for EN/FONT rows too and zoom any `?` row yourself (locker "kanji" were Latin letters).
