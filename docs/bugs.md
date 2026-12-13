# Bugs

Tick `- [x] (fixed in <build>)` once re-checked from the cited state.

## 2026-12-14 playtest - hayate_np_en.iso sha1 dc2d04813639
Evidence: `work/playtest/pt_dream2_intro-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [ ] step 0011 - wording - garden tea party, Sakuya/Isumi - Sakuya's malapropism doesn't land in English: "accessory" isn't a plausible slip for "luxury", so the correction reads like a non sequitur - "Tea time in an old castle garden... Now that's what ya call accessory!" / "Sakuya, the word is luxury."

## 2026-12-14 playtest - hayate_np_en.iso sha1 dc2d04813639
Evidence: `work/playtest/pt_dream4_intro-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [ ] step 0009-0010 - wording - rooftop, Yukiji after "I'll get my pay cut again..." - mixed construction, "bad for society" and "for the good of the people" don't parallel; reads like a half-edited line - "I mean, it's bad for society and for the good of the people!"
- [ ] step 0016 - wording - rooftop, Hayate to Yukiji about the bar - literal calque of それ以前に; "Besides," / "More importantly," reads naturally - "And before that, I'm still underage!"

## 2026-12-14 playtest - hayate_np_en.iso sha1 dc2d04813639
Evidence: `work/playtest/pt_ending_dispatch-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [ ] step 0000-0004 - blocker - ending selector (script 0080) "Now Loading..." - the warp start never leaves the loading screen: ~4000 frames (over a minute) of animated "Now Loading..." with circle pressed once; the regen proof shot work/qa/shots/ending_dispatch.png also shows only "Now Loading...". Probably a warp artifact (0080 picks the ending from story flags a warped state lacks) rather than a player bug; needs a real-path check - "Now Loading..."
- [ ] step 0007-0008 (session pt_ending_e81) - blocker? - after ending 0081's last line "Yes, yes." - black screen for 2100+ frames, circle does nothing; from a warp state (work/states/ending_81.ppst) so the scene may simply have no caller to return to; check on the real path - (black)

## 2026-12-14 playtest - rc1.iso sha1 dc2d04813639
Evidence: `work/playtest/pt_end81-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [ ] pt_end85 step 0002 - wording - Isumi ending (0085) - "very much a great detective" unidiomatic; "Why is that..." reads like a question to someone - "Why is that... I have a feeling I was very much a great detective." / "(...Actually, I have a feeling I was very much an assistant, too...)"
- [ ] pt_end86 step 0001 - wording - Ayumu ending opening (0086.000) - trailing "I wonder? Hayate-kun?" reads oddly - "Is it really okay to leave Nagi-chan and the others and hang out with me, I wonder? Hayate-kun?"
- [ ] pt_end82 step 0002 - wording - Maria ending, Hayate - page ends on a bare comma, looks cut off - "Ah...! I-I'm sorry,"
- [ ] pt_end86 step 0002 - wording - Ayumu ending (0086.008) - name stranded after the exclamation - "A snack tour, of course! Hayate-kun!"

## 2026-12-14 playtest - rc1.iso sha1 dc2d04813639
Evidence: `work/playtest/pt_dream1-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [ ] step 0050 - text - dream room-select box (square in look mode) - box header still Japanese - "場所選択"
- [ ] step 0095-0096 - text - pause menu > Options - "High" on the volume rows runs past the frame's right edge - "Low ✗✗✗✗✗✗✗✗ High"
- [ ] step 0055 - wording - Fork in the Path, well hotspot - the object is a stone well, Hayate calls it a hole - "I wonder what this hole is..."

## 2026-12-14 playtest - rc1.iso sha1 dc2d04813639
Evidence: `work/playtest/pt_dream2-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [ ] step 0013 - wording - garden tea time - Sakuya's malapropism doesn't land - "Now that's what ya call accessory!" / "Sakuya, the word is luxury."

## 2026-12-14 playtest - rc1.iso sha1 dc2d04813639
Evidence: `work/playtest/pt_dream3-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [ ] step 0008-0014 - wording - dream 3 opening, Isumi's nod written two ways - "...*nod nod*" vs "*Nod, nod.*"
- [ ] step 0061 vs 0066 - wording - keyword Fire Up with Anime quotes Sakuya without her dialect - "Sakuya-san said, "How 'bout showing her a sports anime?""

## 2026-12-14 playtest - rc1.iso sha1 dc2d04813639
Evidence: `work/playtest/pt_dream5-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [ ] step 0052-0088 - blocker (not confirmed) - Fairgrounds: By the Robot - Hayate says Klaus is there but no Klaus is drawn and no talk hotspot found - "Hm, there's Klaus-san... I wonder if he's seen Isumi-san..."
- [ ] step 0050 - wording - Fairgrounds: Entrance - lowercase "milady" - "Ah, that's milady and Maria-san..."
- [ ] step 0017 - wording - office, Hayate's aside - stiff - "(Is that a reason or isn't it...?)"
- [ ] step 0029 - wording - Heavenly Voice - "deja vu" without accent - "Talk about deja vu."

## 2026-12-14 playtest - rc1.iso sha1 dc2d04813639
Evidence: `work/playtest/pt_dream4-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [ ] step 0058, 0075 - text - pause menu Story Map help line / item description ticker - the scrolling line seems to draw two copies over each other at the wrap - "Chstory has progressed." / "Nacst a game console."
