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

Each dream is split into parts of about 100 KB for the story pass (one reviewer reads one part); the intro/outro
script around entering the dream (0090-0095) opens part 1.

**Nagi's dream: the Demon Lord's dungeon.** A fantasy-RPG parody (Dragon Quest jokes the narrator disowns): Nagi is
the Lady Hero raiding the Demon Lord's four-floor dungeon with Hayate; traps, monsters, mid-bosses, a thief, an orb;
Nagi transforms ("Busou Shinki" figure parody, "Sieg Nagin").

## Nagi's dream, part 1 (0094, 0096-0111)
scripts: sce/0094.json sce/0096.json sce/0097.json sce/0098.json sce/0099.json sce/010[0-9].json sce/0110.json sce/0111.json

## Nagi's dream, part 2 (0112-0147)
scripts: sce/0112.json sce/0113.json sce/0114.json sce/0115.json sce/0116.json sce/0117.json sce/0118.json sce/0119.json sce/012[0-9].json sce/013[0-9].json sce/0140.json sce/0141.json sce/0142.json sce/0143.json sce/0144.json sce/0145.json sce/0146.json sce/0147.json

## Nagi's dream, part 3 (0148-0160)
scripts: sce/0148.json sce/0149.json sce/015[0-9].json sce/0160.json

**Maria's dream: the castle.** The Sanzenin party visits a castle Nagi just bought abroad; Hinagiku greets them as
staff; a ghost, towers, dungeon, portraits, a hidden treasure and a "real culprit" mystery (the caped culprit is
Klaus, unmasked in 0216); Maria prepares a surprise party.

## Maria's dream, part 1 (0093, 0161-0167)
scripts: sce/0093.json sce/0161.json sce/0162.json sce/0163.json sce/0164.json sce/0165.json sce/0166.json sce/0167.json

## Maria's dream, part 2 (0168-0184)
scripts: sce/0168.json sce/0169.json sce/017[0-9].json sce/0180.json sce/0181.json sce/0182.json sce/0183.json sce/0184.json

## Maria's dream, part 3 (0185-0203)
scripts: sce/0185.json sce/0186.json sce/0187.json sce/0188.json sce/0189.json sce/019[0-9].json sce/0200.json sce/0201.json sce/0202.json sce/0203.json

## Maria's dream, part 4 (0204-0218)
scripts: sce/0204.json sce/0205.json sce/0206.json sce/0207.json sce/0208.json sce/0209.json sce/0210.json sce/0211.json sce/0212.json sce/0213.json sce/0214.json sce/0215.json sce/0216.json sce/0217.json sce/0218.json

**Hinagiku's dream: the tennis tournament.** At Hakuo Academy, Hinagiku enters a tennis tournament with a lavish
prize; practice, doubles partners, an injured wrist, the final.

## Hinagiku's dream, part 1 (0091, 0219-0235)
scripts: sce/0091.json sce/0219.json sce/022[0-9].json sce/0230.json sce/0231.json sce/0232.json sce/0233.json sce/0234.json sce/0235.json

## Hinagiku's dream, part 2 (0236-0256)
scripts: sce/0236.json sce/0237.json sce/0238.json sce/0239.json sce/024[0-9].json sce/0250.json sce/0251.json sce/0252.json sce/0253.json sce/0254.json sce/0255.json sce/0256.json

**Sakuya's dream: the Phantom Thieves.** An escape-and-heist comedy: Sakuya leads the Phantom Thieves (怪盗義賊団, a
Robin Hood-style gang; by day the Phantom Thief Club) breaking out of a building (rooftop, elevators, conference
rooms), with gags, harisen paper fans and robots.

## Sakuya's dream, part 1 (0095, 0257-0270)
scripts: sce/0095.json sce/0257.json sce/0258.json sce/0259.json sce/026[0-9].json sce/0270.json

## Sakuya's dream, part 2 (0271-0296)
scripts: sce/0271.json sce/0272.json sce/0273.json sce/0274.json sce/0275.json sce/0276.json sce/0277.json sce/0278.json sce/0279.json sce/028[0-9].json sce/0290.json sce/0291.json sce/0292.json sce/0293.json sce/0294.json sce/0295.json sce/0296.json

## Sakuya's dream, part 3 (0297-0316)
scripts: sce/0297.json sce/0298.json sce/0299.json sce/030[0-9].json sce/0310.json sce/0311.json sce/0312.json sce/0313.json sce/0314.json sce/0315.json sce/0316.json

**Isumi's dream: the great detective at the World's Fair.** Paris, a World's Fair with the Eiffel Tower still being
built; Isumi is a great detective and Hayate her assistant; pavilions, the Nagi Fair, robots, "over-technology", a
culprit to catch.

## Isumi's dream, part 1 (0092, 0317-0329)
scripts: sce/0092.json sce/0317.json sce/0318.json sce/0319.json sce/032[0-9].json

## Isumi's dream, part 2 (0330-0349)
scripts: sce/033[0-9].json sce/034[0-9].json

## Isumi's dream, part 3 (0350-0365)
scripts: sce/035[0-9].json sce/0360.json sce/0361.json sce/0362.json sce/0363.json sce/0364.json sce/0365.json

**Ayumu's dream: the jungle treasure.** It starts as an ordinary school life (Hayate is back at Ayumu's school,
shopping for the culture festival) and turns into a jungle adventure: ruins, a treasure (the "Romantic Stone"), the
Sanzenin Family mafia, Maria as sniper Code Name 0017, a happy end.

## Ayumu's dream, part 1 (0090, 0366-0376)
scripts: sce/0090.json sce/0366.json sce/0367.json sce/0368.json sce/0369.json sce/0370.json sce/0371.json sce/0372.json sce/0373.json sce/0374.json sce/0375.json sce/0376.json

## Ayumu's dream, part 2 (0377-0398)
scripts: sce/0377.json sce/0378.json sce/0379.json sce/038[0-9].json sce/0390.json sce/0391.json sce/0392.json sce/0393.json sce/0394.json sce/0395.json sce/0396.json sce/0397.json sce/0398.json

## Ayumu's dream, part 3 (0399-0415)
scripts: sce/0399.json sce/040[0-9].json sce/0410.json sce/0411.json sce/0412.json sce/0413.json sce/0414.json sce/0415.json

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
