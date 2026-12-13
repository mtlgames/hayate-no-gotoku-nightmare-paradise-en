# Hayate no Gotoku!! Nightmare Paradise English translation v{VERSION}

Unofficial English fan translation of **Hayate no Gotoku!! Nightmare Paradise** (PSP, Konami, 2009; ULJM-05416).
Source and bug reports: https://github.com/mtlgames/hayate-no-gotoku-nightmare-paradise-en

This zip holds only a patch. No game data is included and no pre-patched ISOs will be provided: you need your own
dump of the Japanese UMD.

## What you need

The Japanese ISO, matching this exactly
([Redump: Hayate no Gotoku!! Nightmare Paradise (Japan)](http://redump.org/discs/quicksearch/ULJM-05416/)):

    Hayate no Gotoku!! Nightmare Paradise (Japan).iso
    {BASE}

A CSO or other compressed image has to be decompressed to a plain ISO first (for example `maxcso --decompress`).

## Patching

The patch is an xdelta3 file (`Hayate_NP_EN_v{VERSION}.xdelta`).

- Windows: [xdelta UI](https://www.romhacking.net/utilities/598/) or Delta Patcher: original file = your Japanese
  ISO, patch = the .xdelta file, output = a new .iso.
- Any system with xdelta3: `xdelta3 -d -B 534577152 -s "Hayate no Gotoku!! Nightmare Paradise (Japan).iso" Hayate_NP_EN_v{VERSION}.xdelta Hayate_NP_EN.iso`
  (with `-B` the patch applies with far less memory churn; it works without it too).
- Online: https://www.marcrobledo.com/RomPatcher.js/ also reads xdelta.

The patched ISO should be:

    {PATCHED}

## Playing

Tested in PPSSPP v2.0 (Windows). Not yet tested on real hardware; a PSP with custom firmware should run the patched
ISO like any other (reports welcome).

- **Cold boot the patched ISO**: start a new game or load an in-game save. Emulator savestates from the Japanese game
  (or an earlier patch version) keep pointers into the old text and can show garbled or Japanese text.
- Voices and songs stay in Japanese; every voiced line is subtitled in English.
- The confirm button stays **circle** and cancel **cross**, as in the Japanese release.

## Translation status

| Part | Status |
|---|---|
| Story dialogue (every script, every ending), narration, place names | Translated |
| Menus, items, keywords, FA battle panels, options, save/load and system messages | Translated |
| Title logo, menu and loading screens, HUD, item pictures, chapter cards, save icons | Translated (new English logo) |
| Staff credits | Translated |
| Voice acting, songs | Japanese audio, English subtitles |
| Signs painted into the 3D rooms and scenery | Left in Japanese |

Known issues: none known. Report bugs at the GitHub link above (a savestate or save file helps).

## Credits

- Translation, hacking and tools: Minh-Nhat Ton-That (mtlgames).
- Fonts: M PLUS Rounded 1c (the M+ Fonts Project) and Lilita One (Juan Montoreano), SIL Open Font License 1.1.
- PPSSPP and xdelta3 were used for testing and patching.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.

This is an unofficial fan work, not affiliated with Konami, Shogakukan or Kenjiro Hata. Hayate no Gotoku!! Nightmare
Paradise is (c) Kenjiro Hata / Shogakukan and Konami. Do not sell this patch or distribute patched ISOs.
