# Hayate no Gotoku!! Nightmare Paradise English translation

Unofficial English fan translation of **Hayate no Gotoku!! Nightmare Paradise** (PSP, Konami, 2009; ULJM-05416), a
visual-novel adventure based on *Hayate the Combat Butler*: the source text and tools that build the patch.

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository holds
no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Translation status

| Part | Status |
|---|---|
| Story dialogue (all 349 scripts, every ending), narration, place names | Translated |
| Menus, items, keywords, FA battle panels, options, save/load and system messages, XMB title | Translated |
| Title logo, menu and loading screens, HUD, item pictures, chapter cards, save icons | Translated (new English logo) |
| Staff credits | Translated |
| Voice acting, songs | Japanese audio (every voiced line is subtitled in English) |
| Signs painted into the 3D rooms and scenery (lanterns, notices, talismans) | Left in Japanese (mostly unreadable at PSP resolution) |

The game has no name entry. Names follow the official English *Hayate the Combat Butler* releases; honorifics are kept
(-san, -kun) and names are in Western order.

Known issues: none known. See [Issues](../../issues).

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `glossary.md` | Binding names, terms and style rules. |
| `build.py`, `tools/` | Python build chain: extract, insert, font, graphics, EBOOT code, lint, release. |
| `tests/` | pytest suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md` | Rulings with their reasons; current progress and open bugs. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched ISO

Needs Python 3.12+ (`pip install pyeboot numpy pillow pytest`) and your own dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/hayate-no-gotoku-nightmare-paradise-en
cd hayate-no-gotoku-nightmare-paradise-en
# copy your dump to: rom/hayate_np.iso
#   (534,577,152 bytes, SHA-1 0280243586f0fa9446da1212e6ed959d4afdb247; the build refuses any other dump, see rom.sha1)
python -X utf8 build.py                                # -> build/hayate_np_en.iso
python -X utf8 tools/check.py                          # tests + text lint
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is Konami's and is included only so the
translation can be checked against it. Hayate no Gotoku!! Nightmare Paradise is (c) Kenjiro Hata / Shogakukan and
Konami; this project is not affiliated with them. Do not share patched ISOs.

Fonts: M PLUS Rounded 1c and Lilita One, both under the SIL Open Font License 1.1 (`docs/fonts.md`).

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
