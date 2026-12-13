"""review.py: per-batch translation review with the review agent (docs/decisions.md D12: antigravity), for a
harness that has no reviewer subagents. Writes the pairs file, runs tools/agent_cli.py read-only, saves the report.

    python -X utf8 tools/review.py NAME bNNN [bNNN ..] [--spec antigravity:gemini-4-neon-high] [--report FILE]
    python -X utf8 tools/review.py story work/qa/story/chapters/NN_x.txt [SPEC]   story pass of one chapter ->
                                          work/qa/story/reports/NN_x.md (then qa_gate.py verdict)
    python -X utf8 tools/review.py minors NAME ..   file a batch report's Minors in docs/polish.md
    python -X utf8 tools/review.py visual work/qa/chunks/chunk_X.txt [SPEC]   visual QA of one qa_gate todo chunk
                                          (brief docs/visual-qa-brief.md, JP twins named) -> work/qa/vqa/<chunk>.md
                                          -> work/qa/verdicts/<chunk>.tsv

-> work/review/NAME.txt (pairs), work/review/NAME.md (the reviewer's report). --report: the translator's report
(unverified claims) to show the reviewer. Exit 1 when the reviewer returned nothing.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

SPEC = "antigravity:gemini-4-neon-high"  # docs/decisions.md D12 (harness setting; was claude, D7)
AGENT = str(ROOT / "tools/agent_cli.py")  # review_agent.py + the Antigravity CLI

PROMPT = """You are the read-only translation reviewer for this repo ({root}).
Read docs/reviewer-brief.md and follow it. Inputs:
- pairs file: {pairs} ({n} entries; read it ALL, in parts with offset/limit of about 80 lines: a plugin cuts whole
  reads of files over ~4 KB; stop at its last line `## END - N entries`)
- glossary.md (rulings, voice table, names), docs/style-reference.md, docs/synopsis.md (who is who)
{report}
Return only the report in the brief's format as your final message.
"""


STORY = """You are the read-only story reviewer for this repo ({root}).
Read docs/story-reviewer-brief.md and follow it. Inputs:
- chapter file: {chapter} (read ALL of it, in parts with offset/limit of about 80 lines: a plugin cuts whole reads of
  files over ~4 KB; stop at its last line `## END - N entries`)
- docs/synopsis.md, docs/style-reference.md, glossary.md
Return only the report in the brief's format as your final message.
"""


def story(chapter, spec):
    """One story-pass review of a chapter file -> work/qa/story/reports/<chapter>.md (then qa_gate.py verdict)."""
    path = (ROOT / chapter).resolve()
    out = ROOT / "work/qa/story/reports"
    out.mkdir(parents=True, exist_ok=True)
    prompt = STORY.format(root=ROOT.as_posix(), chapter=path.relative_to(ROOT).as_posix())
    return subprocess.run([sys.executable, "-X", "utf8", AGENT, spec,
                           "--out", str(out / f"{path.stem}.md")], input=prompt, text=True, encoding="utf-8",
                          cwd=ROOT).returncode


VISUAL = """You are the read-only visual-QA reviewer for this repo ({root}).
Read docs/visual-qa-brief.md and follow it; glossary.md has the names. Your chunk ({n} sheets, id<TAB>path, then the
original ISO's twin of each sheet when one exists: compare against it whenever something looks wrong; a twin may
have a different page count, since English pages break differently):
{rows}
Read every sheet with your Read tool (one image per call). Return as your final message only the verdict lines
`id<TAB>ok|issue<TAB>note`, one per id above, then the brief's short summary.
"""


def twin(path):
    """The original ISO's twin of a QA sheet: dialogue tour -> work/qa/tour_jp_dlg, menu pairs hold their own."""
    p = Path(path).as_posix()
    for tour in ("work/qa/tour/sheets/", "work/qa/tour/sheets_m70/"):  # m70: the same scenes, mashed every 70 frames
        if tour in p:
            jp = ROOT / p.replace(tour, "work/qa/tour_jp_dlg/sheets/")
            return jp.relative_to(ROOT).as_posix() if jp.exists() else "(no twin)"
    return "(left | right = English | original in the sheet itself)"


def visual(chunk, spec):
    """One visual-QA chunk (qa_gate.py todo --out-dir) -> work/qa/vqa/<chunk>.md -> work/qa/verdicts/<chunk>.tsv."""
    chunk = (ROOT / chunk).resolve()
    rows = []
    for line in chunk.read_text(encoding="utf-8").splitlines():
        if line.strip():
            sid, path = line.split("\t")[:2]
            rel = Path(path).resolve().relative_to(ROOT).as_posix() if Path(path).is_absolute() else path
            rows.append(f"{sid}\t{rel}\ttwin: {twin(rel)}")
    out = ROOT / "work/qa/vqa"
    out.mkdir(parents=True, exist_ok=True)
    md = out / f"{chunk.stem}.md"
    prompt = VISUAL.format(root=ROOT.as_posix(), n=len(rows), rows="\n".join(rows))
    rc = subprocess.run([sys.executable, "-X", "utf8", AGENT, spec,
                         "--out", str(md)], input=prompt, text=True, encoding="utf-8", cwd=ROOT).returncode
    if rc:
        return rc
    return subprocess.call([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/qa_gate.py"), "verdict", str(md),
                            str(ROOT / "work/qa/verdicts" / f"{chunk.stem}.tsv")], cwd=ROOT)


def minors(name):
    """Append the report's Minor items to docs/polish.md as `- [ ] id - note (review NAME)`, once per report."""
    md = (ROOT / f"work/review/{name}.md").read_text(encoding="utf-8")
    sec = md.split("#### Minor", 1)[1].split("### ", 1)[0] if "#### Minor" in md else ""
    items = [line[2:].strip() for line in sec.splitlines() if line.startswith("- ")]
    polish = ROOT / "docs/polish.md"
    text = polish.read_text(encoding="utf-8") if polish.exists() else (
        "# Polish pass\n\nReviewer Minors, fixed in one pass at the end of phase 6 (`batches.py fix`); tick each "
        "`[x]` fixed or `waived: reason`.\n")
    if f"(review {name})" in text:
        print(f"{name}: already filed")
        return 0
    text = text.rstrip("\n") + "\n" + "".join(f"- [ ] {i} (review {name})\n" for i in items)
    polish.write_text(text, encoding="utf-8", newline="\n")
    print(f"{name}: {len(items)} minors filed in docs/polish.md")
    return 0


def main(argv):
    args = list(argv)
    if args[:1] == ["minors"]:
        return max(minors(n) for n in args[1:])
    if args[:1] == ["story"]:
        return story(args[1], args[2] if len(args) > 2 else SPEC)
    if args[:1] == ["visual"]:
        return visual(args[1], args[2] if len(args) > 2 else SPEC)
    spec = SPEC
    report = ""
    if "--spec" in args:
        i = args.index("--spec")
        spec = args[i + 1]
        del args[i:i + 2]
    if "--report" in args:
        i = args.index("--report")
        report = f"- the translator's report (unverified claims): {args[i + 1]}"
        del args[i:i + 2]
    if len(args) < 2:
        sys.exit(__doc__)
    name, batches = args[0], args[1:]
    out = ROOT / "work/review"
    out.mkdir(parents=True, exist_ok=True)
    pairs = out / f"{name}.txt"
    rc = subprocess.call([sys.executable, "-X", "utf8", str(ROOT / "tools/batches.py"), "pairs", *batches,
                          "--out", str(pairs.relative_to(ROOT))], cwd=ROOT)
    if rc:
        return rc
    n = pairs.read_text(encoding="utf-8").rstrip().rsplit("## END - ", 1)[-1]
    prompt = PROMPT.format(root=ROOT.as_posix(), pairs=pairs.relative_to(ROOT).as_posix(), n=n, report=report)
    md = out / f"{name}.md"
    return subprocess.run([sys.executable, "-X", "utf8", AGENT, spec,
                           "--out", str(md)], input=prompt, text=True, encoding="utf-8", cwd=ROOT).returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
