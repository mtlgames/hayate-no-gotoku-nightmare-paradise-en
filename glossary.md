# Glossary - Hayate no Gotoku!! Nightmare Paradise

Binding for every translator and reviewer. Agents propose additions in reports; only the controller edits this file.
`tools/batches.py check` enforces every table row (JP form in the line -> EN form in the English; Avoid forms fail).

## Rulings (asked of the user once; options and reasons in docs/decisions.md)
- Honorifics: kept, hyphenated, after a name (Hayate-kun, Maria-san, Hayate-sama, Nagi-chan). Name order: Western
  (given name first). Kept honorifics are only -san -kun -chan -sama -sensei -senpai; titles are translated.
- Hayate's お嬢様 / お嬢さま for Nagi: "Milady" (also Klaus and the household; capitalised as a form of address,
  "milady" mid-sentence when not addressing her: "Where did milady go?"). Not a table row, because お嬢様 also means
  "rich girl" (お嬢様学校). (D8) Tama's お嬢 = "Missy"; Saki's and Tama's ナギお嬢様 = "Lady Nagi"; Klaus's
  伊澄お嬢様 = "Lady Isumi".
- Romanisation source: official English names (Hayate the Combat Butler, Viz Media / Sentai), else Hepburn without
  macrons.
- Credits: English.
- Register / flavour: keep the series' light JP flavour; each character's voice (table below) matters.
- Abbreviations: full names and terms everywhere; prefer engine changes over shortening.

## Style rules
- Punctuation map: 「」 -> "...", 『』 -> "..." (titles and quoted phrases: italics unavailable), …… -> ..., ！？ -> ?!,
  ーーー (drawn-out vowel) -> repeat the letter ("Hayateee!"), 〜 at a line end -> a drawn-out word or "~" (the font
  has ~), ♪ -> drop it or "~". No curly quotes needed (the build maps ’ “ ” to ASCII); — and – and é are in the font.
- Hayate's inner thoughts are in （ ）: keep them in parentheses: "(Something feels off...)".
- Lines of only dots or punctuation (………, ！？, ……！) become "...", "?!", "...!" - never empty.
- Sound effects and laughs: English ones ("Hehe...", "Ufufu..." for Mikage's creepy laugh, "Zzz..." for sleep).
- Wordplay and the series' parody jokes (Gundam, Dragon Quest, Mario, Evangelion references the narrator dodges)
  keep their punch; a JP pun that can't survive becomes an English joke of the same kind.
- 757 (－) is the game's alternate chōon; treat as ー.

## Character voices (who says what; the devices that carry it into English)
| Character | JP markers | English |
|---|---|---|
| Hayate | polite です/ます to everyone, 僕, tsukkomi retorts, お嬢様 | polite, earnest, quick deadpan comebacks; "Milady"; never crude |
| Nagi | だ/のだ/ぞ, 私, bossy, otaku references | imperious little lady: "I", commands, "Hmph!", "fool"; geeky references kept |
| Maria | polite ですね/ますよ, 私, calls Nagi ナギ | gentle, polite, teasing elder-sister; "Hayate-kun" |
| Hinagiku | casual feminine わよ/のね, 私 | confident, brisk, a bit tsundere; "Hayate-kun" |
| Sakuya | Kansai: や, やん, あかん, ウチ, せや, ほんま | fast, slangy comic: "ya", "gonna", "ain't", "c'mon", "seriously?", light g-drops ("nothin'") fine - no regional dialect spelling (no "y'all", "fer", "dat") |
| Isumi | slow ultra-polite です, ハヤテさま | airy, soft, formal, slightly off-beat; "Hayate-sama" |
| Ayumu | かな？ tic, えへへ, ハヤテ君 | bubbly, self-aware "...I guess?", "...right?" for her かな; Nagi calls her "Hamster" |
| Mikage | わちき, おぬし, じゃ, のう, ぞえ, ～かえ (old-fashioned spirit) | archaic-lite and grand: "thou"/"thee" never; "ye", "'tis", "methinks", "I daresay", "dear boy"; calls Hayate "boy"/"you there" |
| Klaus | formal, stern old butler | stiff, pompous: "Hayate Ayasaki!" |
| Narrator | ナレーション, meta asides | wry, deadpan aside to the player |

## Characters (official English spellings)
Speaker plates (graphics, tools/gfx.py PLATE_NAMES) also show 泉 Izumi (Izumi Segawa; not a table row: 泉 is also
"spring" in dialogue) and 天の声 Heavenly Voice (dialogue: "the voice from the heavens").

| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 綾崎ハヤテ | Hayate Ayasaki | | protagonist, butler | |
| 綾崎 | Ayasaki | | | |
| ハヤテ | Hayate | | | |
| 三千院ナギ | Nagi Sanzenin | | | Sanzen'in |
| ナギ | Nagi | | | |
| マリア | Maria | | head maid | |
| 桂ヒナギク | Hinagiku Katsura | | | |
| ヒナギク | Hinagiku | | | |
| ヒナ | Hina | | Ayumu's and friends' short form (ヒナさん = Hina-san) | |
| 鷺ノ宮伊澄 | Isumi Saginomiya | | | |
| 伊澄 | Isumi | | | |
| 愛沢咲夜 | Sakuya Aizawa | | | |
| 咲夜 | Sakuya | | | |
| 西沢歩 | Ayumu Nishizawa | | | |
| 西沢 | Nishizawa | | Hayate calls her 西沢さん = Nishizawa-san | |
| ハムスター | Hamster | | Nagi's nickname for Ayumu (keep it even when she isn't one) | |
| 桂雪路 | Yukiji Katsura | | | |
| 雪路 | Yukiji | | | |
| 桂先生 | Ms. Katsura | | Yukiji as a teacher | |
| 渡良瀬ミカゲ | Mikage Watarase | | this game's original character, spirit of the dream books | |
| ミカゲ | Mikage | | | |
| クラウス | Klaus | | Sanzenin family's head butler | Claus |
| タマ | Tama | | Nagi's white tiger | |
| ワタル | Wataru | | Wataru Tachibana | |
| サキ | Saki | | Saki Kijima, Wataru's maid | |
| 瀬川 | Segawa | | Izumi Segawa | |
| 花菱 | Hanabishi | | Miki Hanabishi | |
| 朝風 | Asakaze | | Risa Asakaze | |

## Places
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 白皇学院 | Hakuo Academy | | | Hakuoh |
| 白皇 | Hakuo | | | Hakuoh |
| 三千院家 | Sanzenin | | "the Sanzenin family/household/mansion" | |
| 書庫 | library | | the mansion's forgotten book vault; 第一書庫 First Library, 第二書庫 Second Library | archive |

## Items / skills / terms
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 夢の本 | Dream Book | | item names: ナギの夢の本 = "Dream Book: Nagi" (the 180 px list); in dialogue "Nagi's Dream Book" | |
| 夢物語 | Tale | | story extras banner (130 px): ナギの夢物語 = "Nagi's Tale" | |
| 場所選択 | Destination | | map select title (graphics, tools/gfx.py) | |
| 所持アイテム | Inventory | | pause item list label (graphics) | || キーワード | keyword | | the second kind of collectible (pause menu) | |
| 執事 | butler | | | |
| 生徒会長 | student council president / President | | Hinagiku | |
| 生徒会長さん | Madam President / Miss President | | as a form of address (not "president-san") | |
| 魔王 | Demon Lord | | Nagi's dream (fantasy RPG) | Maou |
| 魔王さん | Demon Lord | | a title: no "-san" ("Mr. Demon Lord" if the politeness matters) | Demon Lord-san |
| クラウス司祭 | Father Klaus | | Nagi's dream | |
| メイド僧侶 | Maid Priest | | Maria's class in Nagi's dream | |
| 魔王四天王 | Four Heavenly Kings | | "the Demon Lord's Four Heavenly Kings" | |
| 勇者様 | hero | | a title: no "-sama" ("O Hero", "Lord Hero", "the honorable hero") | Hero-sama |
| 勇者 | hero | | | |
| お嬢様勇者 | Lady Hero | | Nagi's title in her RPG dream | |
| 武装神姫 | Busou Shinki / Shinki | | real figure line (Konami) Nagi parodies when she transforms; "Shinki" alone only in the 135 px anime list | |
| ジーク・ナギン | Sieg Nagin | | parody of "Sieg Zeon" | |
| 借金執事 | Debt Butler | | Hayate's nickname (his huge debt) | |
| 執事騎士 | Butler Knight | | | |
| エイト | Eight | | the robot from the series | |
| 美希 | Miki | | Miki Hanabishi (speaker plate) | |
| 理沙 | Risa | | Risa Asakaze (speaker plate) | |
| 怪盗義賊団 | Phantom Thieves | | Sakuya's dream: her gang of Robin Hood-style thieves ("noble" where the line stresses it) | |
| 怪盗 | phantom thief / phantom thieves | | | |
| 宝物庫 | Treasure Vault / vault | | 宝物安置所/安置室 too; "the vault" in dialogue | |
| 怪盗倶楽部 | Phantom Thief Club | | the girls' club by day (Sakuya's dream) | |
| 予告状 | calling card | | | |
| ハヤ太 | Hayata | | the student council trio's nickname for Hayate: ハヤ太くん = Hayata-kun | |
| 黄金のハリセン | Golden Harisen | | | |
| ナギスポ | Nagi Fair | | Nagi's own expo inside the World's Fair (Isumi's dream) | Nagi Expo |
| 伊澄・ナギ探偵団 | Isumi & Nagi Detective Squad | | | |
| マジカルデストロイ | Magical Destroy | | Nagi's manga title | |
| 名探偵 | great detective | | Isumi's dream | |
| 万博 | World's Fair | | Isumi's dream (Paris); 万博会場 = the fairgrounds | Expo |
| コードネーム００１７ | Code Name 0017 / code name like 0017 | | Maria's sniper alias (Ayumu's dream) | Codename 0017 |
| 三千院ファミリー | Sanzenin Family | | the mafia family in Ayumu's dream | |
| 花魁 | courtesan | | Mikage's わちき/ありんす speech is 花魁言葉 = "courtesan talk" (the finale's reveal depends on it) | |
| ロマンチックストーン | Romantic Stone | | Ayumu's dream treasure (also a 3D prop); 甲 = A, 乙 = B | |
| ナギお嬢様 | Lady Nagi | | how Saki and Tama say it | |
| 宝玉 | Orb | | 宝玉（小）Small Orb, 宝玉（大）Large Orb | |
| ビキニアーマー | Bikini Armor | | costume item | |
| 十二単 | junihitoe | | 呪いの十二単 = Cursed Junihitoe | |
| 虎縞 | tiger-stripe | | 虎縞ビキニ = Tiger-Stripe Bikini | |
| バラバラスパナ | Breakdown Wrench | | | |
| ロト５の剣 | Sword of Lotto | | parody of the Sword of Loto | |
| ゆきだおれ一郎 | Yukidaore Ichiro / Yukidaore | | "Yukidaore" alone in the 180 px item name; parody of Kuidaore Taro; his glasses are an item | |
| ハリセン | harisen | | the paper fan for comic smacks | |
| オーバーテクノロジー | over-technology | | | |
| 巻田 | Makita | | | |
| 国枝 | Kunieda | | | |

Item and keyword names: the wave-0 English is in script/tab/d0050-0..d0056-0.json (ids .000-.030 item names,
.031-.061 item descriptions, .062-.107 keyword names, .108- keyword descriptions). When dialogue names an item or
keyword, use the same English: Grep those files for the Japanese.

## Decisions from earlier batches
