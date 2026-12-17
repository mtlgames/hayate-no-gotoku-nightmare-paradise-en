# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

All of D1-D7 came as pre-set answers in the owner's one-shot run brief (Orca dispatch, 2026-12-13).

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-13 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western name order (given name first). Owner's standing answer. |
| D2 | 2026-12-13 | Romanization source for names | official, earlier patch, Hepburn | Official English names where they exist (Hayate the Combat Butler English releases), else an earlier fan patch (none found), else Hepburn without macrons. |
| D3 | 2026-12-13 | Credits | stay Japanese, translate | English. |
| D4 | 2026-12-13 | Abbreviations | engine work first (default), abbreviate | Engine work first (default); abbreviate only as a flagged last resort. |
| D5 | 2026-12-13 | Graphics text left in Japanese | none (default), list | Translate all graphics text (titles, menus, banners, cards); keep the Japanese logo only if no official English logo exists. |
| D6 | 2026-12-13 | Specs and plans | need approval, pre-approved | Pre-approved: keep going through checkpoints, report at the end. |
| D7 | 2026-12-13 | Review agent / saves | agent:model; user saves | Review agent: claude (harness setting). No saves provided: build the debug tool as usual. |
| D8 | 2026-12-13 | (default taken, phase 6, not asked: run is pre-approved) Hayate's お嬢様 for Nagi | Milady, Young Lady, Mistress, keep "Ojou-sama" | "Milady": a form of address that reads naturally in English and is common in English renderings of the series; "Ojou-sama" would clash with the translated titles. Owner can overrule; a reviewer would only need the one glossary rule changed. |
| D9 | 2026-12-13 | (default taken, phase 6) Mikage's archaic わちき/じゃ speech; Sakuya's Kansai | archaic thee/thou, light archaic, plain; accent spelling or slang | Light archaic for Mikage ("ye", "'tis", "methinks", no thee/thou: readable in a 3-line box); Sakuya: casual slang, no phonetic accent spelling. glossary.md voice table. |
| D10 | 2026-12-13 | (default taken, phase 8, not asked) Title logo | keep JP logo, trace the official English series logo, new English lettering | New lettering (tools/logo.py, Lilita One OFL): "Hayate the Combat Butler!!" (official English title) in the JP logo's pink, "Nightmare Paradise" in its pastel letter colours; the JP subtitle sprite "Hayate the combat butler 2nd season" is cleared (the title says it). D5 asks for English; copying official logo artwork into a patch is not ours to redistribute. Owner can overrule. |
| D11 | 2026-12-14 | (default taken, phase 9, not asked) Release gates for this game | jp_left over the whole ISO, over text files only; textcover strings | `tools/jpscan.py`: jp_left.py (tbl/jp.tbl, --le16) over the build's sce scripts + string tables only. Whole ISO = 34,853 false runs, every non-texture data.lba file = 274, all binary data; text.py's coverage test proves all text sits in those files (original ISO: 26,878 runs, build: 0). Debug-off gate = romcheck.py (warp is emulator-side, never in the image). Version 1.0, patch xdelta3, zip README docs/release-readme.md. |
| D12 | 2026-12-14 | (harness setting, phase 9) Review agent | claude (D7), antigravity:gemini-4-neon-high | antigravity:gemini-4-neon-high: the run harness's setting wins over D7. The skill's review_agent.py has no Antigravity backend, so `tools/agent_cli.py` runs `agy --mode plan -p=...` (read-only) and hands other specs to review_agent.py; `tools/review.py` defaults to it. |
| D13 | 2026-12-17 | Old QA tour output in work/qa/cover (~12 GB a round) | keep all, delete at project end, delete before each tour | Before each new tour round, run the skill's `prune_runs.py` on past rounds: frames, sheets and states go; logs and paths cited in docs/status.md or verdicts stay; the last reviewed round stays whole as the baseline. Applied: r3-r5 and m-runs, 23.2 GiB freed. |
| D14 | 2026-12-17 | Publish v1.0 release | — (owner's instruction) | Publish the v1.0 GitHub release with `release/Hayate_NP_EN_v1.0.zip` attached, but keep the repository private (`visibility: PRIVATE`). |
