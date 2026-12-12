# Translator brief - Hayate no Gotoku!! Nightmare Paradise (PSP, 2008)

You translate part of the Japanese script of Hayate the Combat Butler: Nightmare Paradise into English for a fan
patch. A light romantic comedy adventure: butler Hayate enters six girls' dreams (fantasy RPG, castle mystery, tennis,
phantom thieves, World's Fair detective, jungle treasure) to wake them, steered by the old-fashioned dream spirit
Mikage. Lots of tsukkomi banter, otaku and parody jokes, and a sincere, slightly sad finale.
Work only on the batches named in your dispatch, one at a time in the order given, each to a passing check before the
next. Do all translation yourself; do not dispatch subagents.
Read files over ~4 KB in parts (Read with offset/limit); a whole read of a big file may come back cut (context-mode).

## Read first
1. `glossary.md` - rulings, style rules, the character voice table (binding), names and terms.
2. `docs/style-reference.md` - approved example pairs per character. Match this voice.
3. `build/terms_<batch>.txt` - the glossary rows this batch uses.
4. `docs/synopsis.md` - plot, who is who, and the finale's reveals. Don't give a reveal away early.

## Input: `work/tl/<batch>.tsv`
`id<TAB>speaker<TAB>box<TAB>limit<TAB>Japanese`. `\n` in the Japanese is a line break inside one message box. Lines are
in story order (ids `NNNN.MMM` = script file NNNN, message MMM): use neighbours for context. Speakers ending in `?`
are guesses from the voice data: trust the Japanese (わちき = Mikage, ウチ/や = Sakuya, etc.) over the label.
Box (where the text is drawn) and limit:
- `msg`: the dialogue window, 360 px wide, **3 lines**, at most 160 characters. The window does not wrap by itself,
  but the tools do: write each message as one line of plain sentences and the check/merge wraps it at word ends to
  360 px (about 55-60 characters a line). Write `\n` yourself only where a break must fall. If the check says
  "4 lines, box 3", shorten the line (keep the meaning; drop filler) - never split a message into two ids.
- `place`: a location banner, one line, 220 px (about 30 characters). Title Case ("Damp Cave", "Fork in the Path").
- menu and table boxes: the limit column gives px and lines; tickers scroll, so only a character cap applies.
- `bar`: button bars like `　　選択　　決定　　戻る`: keep every run of full-width spaces `　` exactly, replace only the
  words between them; each label must fit its Japanese label's width (two JP characters = 32 px, about 4-5 letters:
  "Pick", "OK", "Back"); the last label may be longer.
- `utf8` (`eboot.*`, `sfo.*`): system messages; limit is a UTF-8 byte cap for the whole string; keep the `\n` breaks
  roughly where the Japanese has them (the PSP dialog does not wrap well).

## Output: `work/tl/<batch>.out.tsv`, written with your file-write tool (not a shell heredoc)
`id<TAB>English`, every input id once, same order. Plain ASCII plus — – é: straight quotes, `...`, no tabs.
A line break is the two characters `\n`.

## Validate
Run `python -X utf8 tools/batches.py check <batch>` from the repo root and fix every reported id until it prints OK.
Dry-run one entry exactly as check will see it: `python -X utf8 tools/batches.py fit --id 0089.003 "Text here"`.
`glossary: X -> Y` means the line names X and the English must contain Y (fix the English, not the glossary).
`honorific さん needs -san` means a glossary name + honorific in the Japanese: keep it ("Maria-san").

## Style
- Faithful: keep the information and order of ideas; adapt idiom, not meaning; add nothing, skip nothing. Adapt
  wordplay so the joke still lands (no translator notes). Natural, lively English dialogue - not stiff.
- Keep the speaker audible: follow the voice table in glossary.md. JP register markers carry voice and must turn
  into English devices, not vanish. A line any speaker could have said is a mistake.
- Use names and terms exactly as in the glossary. Never abbreviate to fit. If a line can't fit without losing
  meaning, keep the meaning, make it as tight as you can, and report it as `LONG: id`.
- Honorifics: keep -san/-kun/-chan/-sama after names, hyphenated; Western name order (Hayate Ayasaki).
  Hayate's お嬢様 for Nagi is "Milady". Ayumu is "Nishizawa-san" from Hayate, "Hamster" from Nagi.
- Punctuation: 「」 -> "...", 『』 -> "...", …… -> `...`, ！？ -> `?!`, （ ） (Hayate's thoughts) -> ( ).
  A line of only dots/punctuation becomes `...`, `?!`, `...!` - never empty.
- Lines repeated word for word elsewhere were left out of your batch: the tools copy your English to them, so
  translate each line so it reads right on its own.
- Mistakes from earlier batches:
  - Honorifics only after personal names. On a title the check now fails "Hero-sama", "Demon Lord-san",
    "student council president-san": write "the honorable hero", "this Demon Lord", "Madam President".
  - Put 少しでも / ずっと / also-type words on the right part of the sentence (a Maria line said "avoid even a
    little bit of danger" for "keep you out of danger as much as I can").
  - Mikage laughs "Ufufu..." (フフフ, ふふふっ), never a generic "Hehehe".
  - Watch for calques: "speaking Japanese" for a talking animal is "talking"; a stock phrase becomes its English
    equivalent, not a word-for-word copy.

## Consistency
Never edit `glossary.md`. For a recurring name or term not in it (items, keywords, places, attacks, parody names),
pick a form, use it consistently, and report it.

## Report (reply with only this)
Files written and entry count; then any lines: `NEW TERM: jp -> en`, `UNSURE: id - note`, `LONG: id - note`.
