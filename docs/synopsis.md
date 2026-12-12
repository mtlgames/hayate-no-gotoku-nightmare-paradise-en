# Synopsis - Hayate no Gotoku!! Nightmare Paradise (PSP, 2008)

From a read of the extracted script (script/sce) and the script map in docs/re/debug.md. The script decides the
wording; this file gives order and who is who. Each `## chapter` has a `scripts:` line (story order) for
`batches.py chapters` (story pass).

**Premise and cast**

Hayate Ayasaki is the butler of Nagi Sanzenin, a rich, bossy shut-in otaku girl. Maria is the Sanzenin head maid.
Maria leads Nagi, Hayate and their friends Hinagiku Katsura (Hakuo Academy student council president), Sakuya Aizawa
(Nagi's Kansai-speaking cousin, a comedy fan), Isumi Saginomiya (soft-spoken, gets lost, has spiritual powers) and
Ayumu Nishizawa (an ordinary girl with a crush on Hayate; Nagi calls her "Hamster") into a forgotten library vault
under the Sanzenin mansion to clean and map it. A strange girl watches them, counting them one by one.

Mikage Watarase is the game's original character: a spirit who "spins dreams" into books. She speaks in an
old-fashioned way (わちき, おぬし, じゃ) - except in a few early lines in the dark (どこ……、私の、お友達), where she sounds
like a lonely little girl. She makes the six girls (Nagi, Maria, Hinagiku, Sakuya, Isumi, Ayumu) fall asleep: each
dreams her own story, written into a blank "dream book". To wake them, Hayate must enter each dream as a character
and bring its story to an end. Mikage calls them her playmates; she is bored and lonely. Supporting cast in the
dreams: Klaus (old head butler), Wataru Tachibana and his maid Saki, Tama (Nagi's tiger), Yukiji Katsura
(Hinagiku's sister, a teacher: 桂先生), Izumi/Miki/Risa (student council trio). The narrator makes meta jokes.

Gameplay: Hayate enters a dream through its book (the library's book select), explores rooms (look mode), collects
items and keywords, and finishes each dream with "FA" battles where he answers with an item or keyword.
Each girl's dream gives her a costume item (bikini armor, medieval dress, super-cute tennis wear, comedian maid
outfit, cursed jūnihitoe, tiger-stripe bikini).

## Prologue and the library
scripts: sce/0089.json sce/0087.json sce/0088.json sce/0418.json sce/0419.json sce/0420.json
0089: the library expedition; Mikage counts the girls ("one... two..."); Hayate finds a huge blank old book; everyone
falls asleep. 0087: Hayate meets Mikage in the real-world mansion (hub); she explains the rules. 0088: the library,
choosing a dream book. 0418-0420: small leftovers (destinations, "Meanwhile, in the 36th dimension...").

## Nagi's dream: the Demon Lord's dungeon
scripts: sce/0094.json sce/009[6-9].json sce/01[0-5][0-9].json sce/0160.json
A fantasy-RPG parody (Dragon Quest jokes the narrator disowns): Nagi is a heroine raiding the Demon Lord's four-floor
dungeon with Hayate; traps, monsters, mid-bosses, a thief, an orb; Nagi transforms ("Busou Shinki" figure parody,
"Sieg Nagin"). 0094 is the intro/outro around entering her dream.

## Maria's dream, part 1: the castle
scripts: sce/0093.json sce/016[1-9].json sce/01[7-8][0-9].json
The Sanzenin party visits a castle Nagi just bought abroad; Hinagiku greets them as staff; a ghost, towers, dungeon,
portraits, a hidden treasure and a "real culprit" mystery; Maria prepares a surprise party.

## Maria's dream, part 2
scripts: sce/019[0-9].json sce/020[0-9].json sce/021[0-8].json

## Hinagiku's dream: the tennis tournament
scripts: sce/0091.json sce/0219.json sce/02[2-4][0-9].json sce/025[0-6].json
At Hakuo Academy, Hinagiku enters a tennis tournament with a lavish prize; practice, doubles partners, an injured
wrist, the final.

## Sakuya's dream: the gentleman thieves
scripts: sce/0095.json sce/025[7-9].json sce/02[6-9][0-9].json sce/030[0-9].json sce/031[0-6].json
An escape-and-heist comedy: Sakuya leads a band of chivalrous phantom thieves (怪盗義賊) breaking out of a building
(rooftop, elevators, conference rooms), with gags, harisen paper fans and robots.

## Isumi's dream: the great detective at the World's Fair
scripts: sce/0092.json sce/031[7-9].json sce/03[2-5][0-9].json sce/036[0-5].json
Paris, a World's Fair with the Eiffel Tower still being built; Isumi is a great detective and Hayate her assistant;
pavilions, robots, "over-technology", a culprit to catch.

## Ayumu's dream: the jungle treasure
scripts: sce/0090.json sce/036[6-9].json sce/03[7-9][0-9].json sce/040[0-9].json sce/041[0-5].json
It starts as an ordinary school life (Hayate is back at Ayumu's school, shopping for the culture festival) and turns
into a jungle adventure: ruins, a treasure (the "Romantic Stone"), mafia, codenames, a happy end.

## Mikage's dream: the finale (common route)
scripts: sce/0080.json sce/0072.json sce/0079.json
After all six dreams, Hayate enters "that girl's" dream: Mikage's. She wants him to stay in the dream (he works too
hard, the girls push him around); she reveals she was a girl who loved stories and went into one and never came out.
0072 and the per-heroine scripts 0073-0078 share much of this text; which girl comes to his side decides the
finale. 0079 is a short variant; 0080 is the morning after (ending selector).

## Finale and ending: Nagi
scripts: sce/0073.json sce/0081.json

## Finale and ending: Maria
scripts: sce/0074.json sce/0082.json

## Finale and ending: Hinagiku
scripts: sce/0075.json sce/0083.json

## Finale and ending: Sakuya
scripts: sce/0076.json sce/0084.json

## Finale and ending: Isumi
scripts: sce/0077.json sce/0085.json

## Finale and ending: Ayumu
scripts: sce/0078.json sce/0086.json

## Menus, items and system text
scripts: tab/*.json eboot.json sfo.json
