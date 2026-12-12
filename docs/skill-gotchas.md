# Skill gotchas (one line each: reference file, then the fact)

- platform-psp.md: the EBOOT dump via `--emu-arg=--appendconfig=F` worked only with an absolute path to F and one merged `[General]` section (`IgnoreBadMemAccess` + `DumpFileTypes = 7`) plus the rest of ppsspp-hw.ini; a relative path with a second `[General]` block dumped nothing, silently.
- emulator-qa.md: `emu.py --mash N --mash-key circle` did not clear this game's boot autosave notice (PSP); an explicit route step `10 circle` at frame 900 did (`--selfcheck --mash-key circle` passed).
- platform-psp.md: a game font can be a TTH texture (not GIM) with PSP swizzle; gim.py doesn't apply. Wrote tools/tth.py (swizzle guessed by row roughness).
- pipeline.md: context-mode trims any Bash/Read output over ~4 KB to a stub, including `--help`; redirect to a file and Read with limit, or print only summaries.
