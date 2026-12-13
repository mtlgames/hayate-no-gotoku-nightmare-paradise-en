"""loadlog.py: every archive load (archive, file) a warp makes, with the frame: which files a screen reads.

    python -X utf8 tools/debug/loadlog.py SCENE [--iso ISO] [--frames N] [--out DIR]
    python -X utf8 tools/debug/loadlog.py --setup title --route "6000 -" --out work/qa/loadlog/idle

Archive numbers are the loader's (docs/re/debug.md): 1 data.lba, 2 data2.lba, 3 data3.lba, 4 bgm.lba.
Writes DIR/loads.tsv (frame, archive name, file) and prints the distinct files per archive.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import warp  # noqa: E402

NAMES = {1: "data", 2: "data2", 3: "data3", 4: "bgm"}


def find(spec):
    num = {v: k for k, v in NAMES.items()}
    want = {(num[x.split(":")[0]], int(x.split(":")[1])) for x in spec.split(",")}
    logs = sorted((Path(warp.ROOT) / "work" / "qa" / "regen").glob("*/loads.tsv"))
    hits = {w: [] for w in want}
    for p in logs:
        got = {(int(a), int(i)) for _, a, i in (ln.split("\t") for ln in p.read_text(encoding="utf-8").split("\n") if ln)}
        for w in want & got:
            hits[w].append(p.parent.name)
    print(f"{len(logs)} scene logs")
    for (a, i), scenes in sorted(hits.items()):
        print(f"{NAMES[a]}:{i}\t{len(scenes)} scenes\t{' '.join(scenes[:12])}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scene", nargs="?")
    ap.add_argument("--iso", default=str(Path(warp.ROOT) / "rom" / "hayate_np.iso"))
    ap.add_argument("--setup")
    ap.add_argument("--route")
    ap.add_argument("--frames", type=int)
    ap.add_argument("--mash", type=int)
    ap.add_argument("--out", type=Path, default=Path("work/qa/loadlog"))
    ap.add_argument("--find", help="instead of a run: which regen scenes (work/qa/regen/*/loads.tsv) load these "
                                   "files, e.g. data2:372,data2:373,data:2")
    a = ap.parse_args(argv)
    if a.find:
        return find(a.find)
    kw = warp.scene_args(a.scene, warp.load_scenes()) if a.scene else dict(setup="", route="", frames=60, mash=0)
    kw.pop("proof", None)
    for k in ("setup", "route", "frames", "mash"):
        if getattr(a, k) is not None:
            kw[k] = getattr(a, k)
    a.out.mkdir(parents=True, exist_ok=True)
    log = []

    def on_load(s, r):
        log.append((s.f, NAMES.get(r["a2"], str(r["a2"])), r["a3"]))

    code, msg = warp.run_scene(a.iso, str(a.out), hooks=[(warp.LOADER, on_load)], **kw)
    (a.out / "loads.tsv").write_text("".join(f"{f}\t{n}\t{i}\n" for f, n, i in log), encoding="utf-8")
    print(msg)
    for n in NAMES.values():
        got = sorted({i for _, m, i in log if m == n})
        if got:
            print(f"{n}: {len(got)} files: {' '.join(map(str, got))}")
    return code


if __name__ == "__main__":
    sys.exit(main())
