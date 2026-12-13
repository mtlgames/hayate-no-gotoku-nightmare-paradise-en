# Graphics-text survey (phase 1: done)

Every TTH texture in data/data2/data3.lba (top level and one PAC level down) was dumped and read:
`python -X utf8 tools/texdump.py work/tex/all` -> 2389 PNGs + `index.tsv`, nothing skipped. Unique images (md5) were
contact-sheeted (`sheet.py`, 6 columns, half size) and read by the review agent in chunks
(`tools/survey_prompts.py` -> `review_agent.py claude`). Per-texture rows: `docs/re/graphics_survey.tsv`
(texture, JP/EN/FONT, reading, kind; `?` = reviewer unsure). Texture name = `<archive>_<file>[_<sub>]_<image>`.

Decoder facts this relied on (verified by eye on the sheets): all TTH images are PSP-swizzled (no flag; a
per-image guess misread the boot splash and skies); fmt 2/3 = 4bpp, 4/5 = 8bpp, 0x80000008 = 16bpp
(data3 0029-0204 image 1: smooth 0-8399 values, the depth maps of the pre-rendered rooms, no text).

## Japanese on screen, by group (in scope per D5 unless marked)

| Group | Textures | Text | Notes |
|---|---|---|---|
| Boot splash | data_0000_1, _2 | ©畑健二郎/小学館・白皇学院生徒会・テレビ東京 | legal line: English romanized copyright (D3/D5) |
| Title logo | data_0001_000_5,6,9-13; data_0003_000_1; data_0064-0069_000_1; data2_0374-0381 | ハヤテのごとく!! ナイトメアパラダイス | official English series logo exists ("Hayate the Combat Butler"); "Nightmare Paradise" has none: redraw both in English (D5) |
| Trial-version title | data_0002_000_0 | …体験版 | probably unused leftover; translate if reached |
| Title menu | data_0003_000_0 | はじめから / つづきから / オプション / おまけ | help line under it is font text (data 0003/0004 PAC) |
| Field HUD | data_0013-0019_000_0 (7 colour variants) | ハヤテ ナギ マリア ヒナギク 咲夜 伊澄 歩 ミカゲ クラウス タマ… | name strip |
| Field HUD | data_0013-0019_000_1, data_0021_000_2 | キーワード / アイテム | |
| Map select | data_0013/15-18_000_3, data3_0303_000_1 | 場所選択; ○決定 ×戻る | |
| Pause menu | data_0022-0028_003_1 | メニュー オプション アイテム ストーリーマップ キーワード | headers; the list items are font text (PACs 0022-0028) |
| Item screen | data_0022_000_0 | ?隠しアイテム | tiny label |
| Extras | data_0057_000_2,11; 0058_000_1,6; 0059_000_1; 0061_000_1; 0062_000_1 | おまけメニュー, サウンド鑑賞, ストーリー鑑賞, アニメーション鑑賞, CG鑑賞, キャラクター; glyph strip ストーリCG鑑賞サウ… | 0057_000_11 is a glyph strip the game composes titles from |
| Credits | data_0071_002_5-14 | roles, cast and staff names | D3: English |
| Story gag sign | data_0020_048_0, 050_0 | 見せられないよ! | sign held by a character |
| Demo end card | data2_0372_0, 0373_0 | 夢物語の全貌は遊んで(み/から)てのお楽しみ(！/だ！) + logo | |
| Item art | data2_0002 (魔物のエサ / コンソメ味), data2_0011 (封), data2_0021, data3_0230 (御守護), data2_0044 (テニス大会) | | item pictures; translate the labels |
| Puzzle props (3D) | data3_0216, 0251 (Romantic Stone 乙/甲); data3_0228_000_1 (○×開 / ○×閉) | | probably named in dialogue: match the script's English in phase 8 |
| Background signage (diegetic) | data2_0282-0313, 0370 (石やきいも), 0294/0416 (おでん), 0288 (消火栓), 0399, 0411; data3_0213 (grave), 0236 (talisman), 0239, 0249 (仮); data2_0041/0050/0051 (unreadable book/card covers) | | default: leave (painted scenery, mostly unreadable at game resolution); see status "Waiting on the user" |

Not Japanese: data3_0254-0295 locker plates carry Latin letters (Z, M, S, A); data3_0296/0297 book covers carry mirrored
Latin; data2_0004 KEY, data2_0020 MEDICAL BOX, data_0036 BAD/NORMAL/TRUE, data_0013_007 Auto/Skip, PRESS START BUTTON.
Fonts: data_0005-0011 (dialogue font, docs/re/text.md), data_0062_000_2 (digits).

## From the tour (font text and system text, not textures)

`work/qa/tour_opt`, `work/qa/tour_menu` (start in a story scene opens the pause menu): menu lists, option labels
(BGM音量, 遅い/普通/早い, 既読/全文, ON/OFF, デフォルトに戻す), help lines and the `？？？` speaker plate are drawn with the
dialogue font from the data.lba PACs (docs/re/text.md §Other text). Footer button hints (◎選択 ○決定 ×戻る) sit in the
pause-menu textures above. The boot autosave notice is an EBOOT string in the system dialog.

## Other picture sources

| Source | Finding |
|---|---|
| XMB: ICON0.PNG, PIC1.PNG, PARAM.SFO | ICON0 carries the logo: redraw with the title logo; SFO title -> English (`sfo.py`) |
| book_*.pmf (6 movies, 9.7 s each) | no Japanese: a book opens on pseudo-Latin cursive pages (sampled at 2 fps, `work/pmf/all.png`) |

## Sprite layout records (ANM subs)

A PAC sub starting `ANM\0` holds sprite records, 0x80 apart: 8 floats = the UV corners of a texture rect (u0 v0,
u1 v0, u0 v1, u1 v1, over the power-of-two texture size), then 4 vertices (x, y, z=0, w=1) = the quad around the
sprite's position, then `01 00 00 00` and the marker `53 66 9d 7f`. `tools/uvscan.py PAC --tw W --th H` lists them.
A sprite can show any rect of its texture at any quad size, so a label drawn one JP glyph per sprite can be redrawn
as one phrase in one sprite and the others given empty quads (extras carousel, data 0057 sub 1, gfx.py `_carousel`).
`LAY\0` subs place whole layers; label glyph sequences for the carousel live in code, not in the PAC.

ANM layout (data 0071 sub 3, the staff roll): u32 count at +8, entry offsets from +0x10; an entry = u32 part count,
then per part 0x10 bytes (the texture's name hash from the TTH table, i.e. which image of the PAC's TTH sub) and the
0x60-byte UV + quad record. Name lines on brushes are 2-part entries (brush of tex 5 + name). The quad is the UV
size, centred on the line's anchor; the anchors (x, y from screen centre) come from the roll script in sub 5 (`sce`
ops 0x1801 header, 0x1802/0x1803 lines). The header stars are not in the ANM: one star record, placed by code at
offsets fixed for the JP header widths (widening a header quad left them in place). tools/credits.py.
