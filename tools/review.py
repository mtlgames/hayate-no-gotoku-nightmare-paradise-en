"""review.py: per-batch translation review with the review agent (docs/decisions.md D7: claude), for an Orca worker
that has no reviewer subagents. Writes the pairs file, runs the skill's review_agent.py read-only, saves the report.

    python -X utf8 tools/review.py NAME bNNN [bNNN ..] [--spec claude:claude-opus-5-5:high] [--report FILE]

-> work/review/NAME.txt (pairs), work/review/NAME.md (the reviewer's report). --report: the translator's report
(unverified claims) to show the reviewer. Exit 1 when the reviewer returned nothing.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

PROMPT = """You are the read-only translation reviewer for this repo ({root}).
Read docs/reviewer-brief.md and follow it. Inputs:
- pairs file: {pairs} ({n} entries; read it ALL, in parts with offset/limit of about 80 lines: a plugin cuts whole
  reads of files over ~4 KB; stop at its last line `## END - N entries`)
- glossary.md (rulings, voice table, names), docs/style-reference.md, docs/synopsis.md (who is who)
{report}
Return only the report in the brief's format as your final message.
"""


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
    spec = "claude:claude-opus-5-5:high"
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
    return subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/review_agent.py"), spec,
                           "--out", str(md)], input=prompt, text=True, encoding="utf-8", cwd=ROOT).returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
