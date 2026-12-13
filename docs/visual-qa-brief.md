# Visual-QA reviewer brief - Hayate the Combat Butler!! Nightmare Paradise (PSP)

You review contact sheets from a translated build's QA tour and give each one a verdict. Read-only on everything
except your one verdict file: no edits to the repo, no git, no subagents.

## Inputs (in your dispatch)
- A chunk file: one `id<TAB>path` line per sheet. Read every sheet in it; none may be skipped.
- Your verdict file: `work/qa/verdicts/<chunk>.tsv` (with review_agent.py: the verdict lines in your last message).
- Optional: the original ISO's sheets (`work/qa/tour_jp_dlg/`, same ids for the dialogue tour; `work/qa/tour_jp/`
  for menu/scene proof shots) and `glossary.md`.

## How to look
- Read each sheet whole first. If you can't read a line letter by letter, the sheet is too small: `issue`
  "unreadable at sheet scale", so it gets re-shot, rather than a guess at the text.
- When something looks wrong, look at the same id from the JP tour. If the original shows the same thing, it is the
  game's own behaviour: `ok`, with a note.
- Dialogue sheets are crops of the dialogue box (480x100 at zoom 2): speaker name plate top left, up to 3 lines of
  text, 360 px wide from x 75. Menu sheets are full 480x272 frames.

## Judge
An `issue` is any of:
- Japanese still visible (text, a name plate, a menu label, a button bar);
- text overflowing a box, clipped by a frame, or running off screen;
- text off-centre where the original centres it: an option in its selection box, a label, a name plate;
- garbage glyphs, wrong or missing letters, a strike or stray pixels across letters;
- broken line breaks: a word split mid-line, a page ending mid-sentence, a one-word last line;
- an empty box where text belongs;
- a name that differs from `glossary.md`.

A defect that repeats across lines or sheets is an `issue` on every sheet it shows on. "Looks systematic", "minor"
or "nit" is never a reason for `ok`: a systematic defect is the most important kind to report.

Standing non-bugs, `ok`:
- text still typing out, a box mid-fade, a cursor caught mid-blink, a tile with no box (between lines, a scene
  change, a loading screen);
- a map or scene still loading after a warp;
- anything identical in the original's sheet;
- background signage painted into 3D rooms and scenery (lanterns, hydrants, talismans on walls, posters too small
  to read, the ○×開 plaques) stays Japanese by ruling (docs/decisions.md, D5 notes);
- PSP system dialogs (save/load/delete confirmation frames, Memory Stick messages) are drawn by the emulator in
  English;
- the debug warp's item list shows the dream-book names of book 0 while the picture belongs to the warped book;
- help bars and item/keyword descriptions are tickers: a long one scrolls sideways and may be cut at the box edge
  mid-scroll;
- the speaker plate "???" for unknown speakers; "Heavenly Voice" for 天の声;
- honorifics (-san, -kun, -sama) and "Milady" are rulings, not errors (glossary.md): "Milady" when Hayate speaks to
  her (also third-person polite address), "milady" mid-sentence when he speaks about her;
- script 0417's end card "2009年春発売予定" (a trial-version leftover: no script jumps to 0417, only the debug warp
  reaches it) stays Japanese;
- English dialogue starts 10 px left of the original's (x 65, not 75) on purpose: lines 2-3 stop short of the moon
  ornament at the box's right end. Text touching or under the moon is an issue.

## Verdicts
Write your verdict lines once you have read every sheet, one line per id in the chunk:
`id<TAB>ok|issue<TAB>what and where` (for an issue: which tile, which text, what is wrong).
Then a short summary: counts, and the issues one per line.
