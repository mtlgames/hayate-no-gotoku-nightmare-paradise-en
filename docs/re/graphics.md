# Graphics-text survey (phase 1: IN PROGRESS)

Static sweep source: `python -X utf8 tools/texdump.py work/tex/all` -> 1875 PNGs + `index.tsv` (423 data, 1442 data2,
10 data3; 231 sub-files skipped: data3 PACs whose entries are not TTH or have unknown fmt, see `work/texdump.log`).
Next: contact-sheet them (`sheet.py "work/tex/all/data_*.png" --max 25 ...`), read in chunks (read-only reviewer
subagents if allowed, else by eye), list every texture with Japanese below, and check the skipped formats.

Known so far (from the boot tour, `work/qa/explore2`):

| Screen | Element | Source | State |
|---|---|---|---|
| Title | ハヤテのごとく!! ナイトメアパラダイス logo | data.lba 0000.TTH? (512x272 x3, linear) | logo: official English logo exists ("Hayate the Combat Butler") -> D5 says translate |
| Title | PRESS START BUTTON | texture (already English) | none |
| Title menu | はじめから / つづきから / オプション | texture, file TBD | to find |
| Title menu | help line 初めから遊びます | font text? (looks like dialogue font) | to check: glyph code in a data PAC |
| Boot | ©畑健二郎/小学館・白皇学院生徒会・テレビ東京 | texture | copyright line: keep (legal), decide in phase 8 |
| Boot | autosave notice | EBOOT UTF-8 string, system dialog | text, not graphics |
| XMB | ICON0.PNG, PIC1.PNG, PARAM.SFO title | ISO | ICON0 carries the logo |
| Movies | book_*.pmf (6) | PSMF video | check for burned-in text; ask the owner before re-muxing (platform-psp.md) |
