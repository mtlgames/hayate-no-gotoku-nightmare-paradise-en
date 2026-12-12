"""texdump.py: every TTH texture in the .lba archives (top level and one PAC level down) to PNG, for the graphics survey.

    python -X utf8 tools/texdump.py OUTDIR      # OUTDIR/<archive>_<file>[_<sub>]_<img>.png + index.tsv

Swizzle is guessed per image (tth.decode swizzled=None); a noisy PNG may need the other mode.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import lba  # noqa: E402
import tth  # noqa: E402


def main(argv):
    if len(argv) != 1:
        print(__doc__)
        return 1
    out = Path(argv[0])
    out.mkdir(parents=True, exist_ok=True)
    rows = ["png\tarchive\tfile\tsub\timg\tfmt\tw\th"]
    for arch, fl in lba.files().items():
        if arch == "bgm":
            continue
        for i, f in enumerate(fl):
            items = [(None, f)]
            if f[:3] != b"TTH":
                subs = lba.pac_split(f) or []
                items = [(k, s) for k, s in enumerate(subs) if s[:3] == b"TTH"]
            for sub, blob in items:
                try:
                    imgs = tth.decode(blob)
                except Exception as e:  # noqa: BLE001
                    print("skip", arch, i, sub, e)
                    continue
                for k, img in enumerate(imgs):
                    name = f"{arch}_{i:04d}" + (f"_{sub:03d}" if sub is not None else "") + f"_{k}.png"
                    tth.to_png(img, out / name)
                    rows.append(f"{name}\t{arch}\t{i}\t{'' if sub is None else sub}\t{k}\t{img[1]}\t{img[2]}\t{img[3]}")
    (out / "index.tsv").write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(len(rows) - 1, "images in", out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
