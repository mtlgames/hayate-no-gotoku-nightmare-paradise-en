"""menupairs.py: the visual-QA menu sheets, one English | original pair per named scene (tools/debug/scenes.tsv).

    python -X utf8 tools/debug/menupairs.py [--en work/qa/shots] [--jp work/qa/tour_jp] [--out work/qa/tour/menus]

Writes OUT/<scene>/sheet.png = sheet.py EN/<scene>.png --compare JP/<scene>.png --div 1 (full frames). Run it after
regen.py on the English build (EN) and on the original ISO (JP, --shots work/qa/tour_jp); then qa_gate.py init.
Exit 1 if a scene has no English or no JP shot.
"""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402


def scenes():
    rows = (ROOT / "tools/debug/scenes.tsv").read_text(encoding="utf-8").splitlines()[1:]
    return [r.split("\t")[0] for r in rows if r.strip() and not r.startswith("#")]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--en", default="work/qa/shots")
    ap.add_argument("--jp", default="work/qa/tour_jp")
    ap.add_argument("--out", default="work/qa/tour/menus")
    a = ap.parse_args(argv)
    missing = 0
    for name in scenes():
        en, jp = ROOT / a.en / f"{name}.png", ROOT / a.jp / f"{name}.png"
        if not (en.exists() and jp.exists()):
            print(f"{name}: missing {'EN' if not en.exists() else 'JP'} shot")
            missing += 1
            continue
        out = ROOT / a.out / name / "sheet.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        r = subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/sheet.py"), str(en),
                            "--compare", str(jp), "--div", "1", "--out", str(out)], capture_output=True, text=True)
        if r.returncode:
            print(f"{name}: sheet.py failed: {r.stderr.strip()[-200:]}")
            missing += 1
    print(f"{len(scenes()) - missing} pairs, {missing} missing")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
