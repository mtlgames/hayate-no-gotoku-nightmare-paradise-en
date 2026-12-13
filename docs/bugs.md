# Bugs

Tick `- [x] (fixed in <build>)` once re-checked from the cited state.

## 2026-12-14 playtest - hayate_np_en.iso sha1 dc2d04813639
Evidence: `work/playtest/pt_dream2_intro-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] step 0011 - wording - garden tea party, Sakuya/Isumi - Sakuya's malapropism doesn't land in English: "accessory" isn't a plausible slip for "luxury", so the correction reads like a non sequitur - "Tea time in an old castle garden... Now that's what ya call accessory!" / "Sakuya, the word is luxury." (fixed in e81603d8: 0161.037-038 lugubrious/luxurious)

## 2026-12-14 playtest - hayate_np_en.iso sha1 dc2d04813639
Evidence: `work/playtest/pt_dream4_intro-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] step 0009-0010 - wording - rooftop, Yukiji after "I'll get my pay cut again..." - mixed construction, "bad for society" and "for the good of the people" don't parallel; reads like a half-edited line - "I mean, it's bad for society and for the good of the people!" (fixed in e81603d8: 0257.030)
- [x] step 0016 - wording - rooftop, Hayate to Yukiji about the bar - literal calque of それ以前に; "Besides," / "More importantly," reads naturally - "And before that, I'm still underage!" (fixed in e81603d8: 0257.055)

## 2026-12-14 playtest - hayate_np_en.iso sha1 dc2d04813639
Evidence: `work/playtest/pt_ending_dispatch-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] step 0000-0004 - blocker - ending selector (script 0080) "Now Loading..." - the warp start never leaves the loading screen: ~4000 frames (over a minute) of animated "Now Loading..." with circle pressed once; the regen proof shot work/qa/shots/ending_dispatch.png also shows only "Now Loading...". Probably a warp artifact (0080 picks the ending from story flags a warped state lacks) rather than a player bug; needs a real-path check - "Now Loading..." (ruled: warp artifact: the original ISO sticks on the same Now Loading from this warp (work/playtest/jp_dispatch))
- [x] step 0007-0008 (session pt_ending_e81) - blocker? - after ending 0081's last line "Yes, yes." - black screen for 2100+ frames, circle does nothing; from a warp state (work/states/ending_81.ppst) so the scene may simply have no caller to return to; check on the real path - (black) (ruled: warp artifact: an ending warped in has no caller; the original ends on the same black frame (tours))

## 2026-12-14 playtest - rc1.iso sha1 dc2d04813639
Evidence: `work/playtest/pt_end81-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] pt_end85 step 0002 - wording - Isumi ending (0085) - "very much a great detective" unidiomatic; "Why is that..." reads like a question to someone - "Why is that... I have a feeling I was very much a great detective." / "(...Actually, I have a feeling I was very much an assistant, too...)" (fixed in e81603d8: 0085.012-013)
- [x] pt_end86 step 0001 - wording - Ayumu ending opening (0086.000) - trailing "I wonder? Hayate-kun?" reads oddly - "Is it really okay to leave Nagi-chan and the others and hang out with me, I wonder? Hayate-kun?" (fixed in e81603d8: 0086.000)
- [x] pt_end82 step 0002 - wording - Maria ending, Hayate - page ends on a bare comma, looks cut off - "Ah...! I-I'm sorry," (fixed in e81603d8: 0082.016)
- [x] pt_end86 step 0002 - wording - Ayumu ending (0086.008) - name stranded after the exclamation - "A snack tour, of course! Hayate-kun!" (fixed in e81603d8: 0086.008)

## 2026-12-14 playtest - rc1.iso sha1 dc2d04813639
Evidence: `work/playtest/pt_dream1-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] step 0050 - text - dream room-select box (square in look mode) - box header still Japanese - "場所選択" (fixed in e81603d8: gfx data 0014 map title -> Destination)
- [x] step 0095-0096 - text - pause menu > Options - "High" on the volume rows runs past the frame's right edge - "Low ✗✗✗✗✗✗✗✗ High" (fixed in e81603d8: d0043-3.016/017 Lo/Hi)
- [x] step 0055 - wording - Fork in the Path, well hotspot - the object is a stone well, Hayate calls it a hole - "I wonder what this hole is..." (ruled: matches the JP (この穴はなんだろう); kept)

## 2026-12-14 playtest - rc1.iso sha1 dc2d04813639
Evidence: `work/playtest/pt_dream2-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] step 0013 - wording - garden tea time - Sakuya's malapropism doesn't land - "Now that's what ya call accessory!" / "Sakuya, the word is luxury." (fixed in e81603d8: 0161.037-038)

## 2026-12-14 playtest - rc1.iso sha1 dc2d04813639
Evidence: `work/playtest/pt_dream3-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] step 0008-0014 - wording - dream 3 opening, Isumi's nod written two ways - "...*nod nod*" vs "*Nod, nod.*" (fixed in e81603d8: 0219.041)
- [x] step 0061 vs 0066 - wording - keyword Fire Up with Anime quotes Sakuya without her dialect - "Sakuya-san said, "How 'bout showing her a sports anime?"" (fixed in e81603d8: d0053-0.109)

## 2026-12-14 playtest - rc1.iso sha1 dc2d04813639
Evidence: `work/playtest/pt_dream5-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] step 0052-0088 - blocker (not confirmed) - Fairgrounds: By the Robot - Hayate says Klaus is there but no Klaus is drawn and no talk hotspot found - "Hm, there's Klaus-san... I wonder if he's seen Isumi-san..." (ruled: the original does the same: Hayate says Klaus is there and none is drawn (work/qa/jp_d5, same route))
- [x] step 0050 - wording - Fairgrounds: Entrance - lowercase "milady" - "Ah, that's milady and Maria-san..." (ruled: glossary: lowercase milady when Hayate refers to her; correct)
- [x] step 0017 - wording - office, Hayate's aside - stiff - "(Is that a reason or isn't it...?)" (fixed in e81603d8: 0317.057)
- [x] step 0029 - wording - Heavenly Voice - "deja vu" without accent - "Talk about deja vu." (ruled: the font has no à; "deja vu" is a standard spelling; kept)

## 2026-12-14 playtest - rc1.iso sha1 dc2d04813639
Evidence: `work/playtest/pt_dream4-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] step 0058, 0075 - text - pause menu Story Map help line / item description ticker - the scrolling line seems to draw two copies over each other at the wrap - "Chstory has progressed." / "Nacst a game console." (ruled: not a bug: frame-by-frame capture (work/qa/tick) shows one clean marquee; "Chstory" was two contact-sheet cells side by side)

## 2026-12-14 playtest - rc1.iso sha1 dc2d04813639
Evidence: `work/playtest/pt_prologue_rc1-bugs/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] step 0063-0065 - text - end of the prologue (0089) - Mikage's three closing lines 0089.248-250 never appear before "Now Loading..." - "So far, all goes according to plan..." (ruled: not a bug: 0089.248-250 are script entry 6 ("three more books"), played later in the story; the tour's 0089e06 job shows them)
- [x] step 0075-0076 - text - pause menu > Items help ticker - two copies seem to draw over each other at the wrap - "Chyou have obtained." / "Check the items yned." (ruled: not a bug: same marquee as line 59 (contact-sheet cells side by side))
- [x] step 0000 - wording - autosave notice - fixed line breaks plus the dialog's own wrapping leave single words on lines - "While the Memory Stick Duo access lamp is / flashing, / do not remove the Memory Stick or turn off the / power." (fixed in e81603d8: eboot.12fdc4/130518: one break, as the JP)
- [x] step 0072 - wording - 0087.058 Hayate's sigh shown as "...I see." - "...I see." (fixed in e81603d8: 0087.058)
- [x] step 0039 - wording - dark room, 0089.082 (ひとーり, "alone") - reads like a typo for "One" - "Oooone..." (fixed: 0089.082 is a count, ひとーり/ふたーり/さんにーん = "Oneee..."/"Twooo..."/"Threeee..."; "Alooone..." in e81603d8 broke it, visual QA round 6, now "Oneee..." in work/tl/fix_vqa6.tsv)
- [x] step 0050 - wording - library, Nagi 0089.154 - her うん comes out as a stray "Yes." - "You really are hopeless without me, aren't you? Yes." (fixed in e81603d8: 0089.154)
