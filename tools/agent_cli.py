"""agent_cli.py: run one read-only review, like the skill's scripts/review_agent.py, plus the Antigravity CLI.

    python -X utf8 tools/agent_cli.py SPEC --out FILE < prompt.md

SPEC antigravity:MODEL[:EFFORT] (e.g. antigravity:gemini-4-neon-high) runs `agy --mode plan -p=PROMPT` (plan mode:
reads files, makes no edits); any other SPEC is handed to the skill's review_agent.py unchanged. The prompt comes on
stdin (agy takes it as one argument: keep prompts short and name the files to read). --out is deleted first and
holds the reviewer's final message; exit 1 when it is empty.
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402


def cmd(spec, prompt):
    """The command line for one review (spec antigravity:...)."""
    parts = spec.split(":")
    agy = shutil.which("agy") or "agy"
    line = [agy, "--mode", "plan"]  # not --disable-slash-commands: agy then ignores --mode plan (no longer read-only)
    if len(parts) > 1 and parts[1]:
        line += ["--model", parts[1]]
    if len(parts) > 2 and parts[2]:
        line += ["--effort", parts[2]]
    return line + [f"-p={prompt}"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    ap.add_argument("--out", required=True)
    ap.add_argument("--image", action="append", default=[])
    a = ap.parse_args()
    prompt = sys.stdin.read()
    if not a.spec.startswith("antigravity"):
        img = [x for i in a.image for x in ("--image", i)]
        return subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/review_agent.py"), a.spec,
                               "--out", a.out, *img], input=prompt, text=True, encoding="utf-8").returncode
    if a.image:
        prompt += "\nImages to read with your Read tool:\n" + "\n".join(a.image) + "\n"
    out = Path(a.out)
    out.unlink(missing_ok=True)
    r = subprocess.run(cmd(a.spec, prompt), capture_output=True, text=True, encoding="utf-8", errors="replace",
                       cwd=ROOT)
    text = r.stdout.strip()
    if r.returncode or not text:
        sys.stderr.write(f"agent_cli: agy exit {r.returncode}\n{r.stderr[-2000:]}\n")
        if not text:
            return 1
    out.write_text(text + "\n", encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
