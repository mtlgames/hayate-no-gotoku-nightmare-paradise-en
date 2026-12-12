"""Warp to every sce file (or a range) and record what happens: tools/debug/survey.py [--jobs 3] [--from 72 --to 420]
Writes work/qa/survey/<NNNN>/ (shots every 150 frames, final.png) and work/qa/survey/survey.tsv
(file, exit code, blank final frame?, message). Mashes circle every 30 frames for 900 frames."""
import argparse, concurrent.futures as cf, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(HERE)
import warp  # noqa: E402
import hnp  # noqa: E402


def one(iso, root, n, frames):
    out = os.path.join(root, f'{n:04d}')
    for attempt in range(3):   # PPSSPPHeadless can fail to start under load (0xC0000142)
        try:
            code, msg = warp.run_scene(iso, out, f'sce:{n}', frames=frames, mash=30, shot_every=150)
            break
        except Exception as e:  # noqa: BLE001
            code, msg = 3, f'driver error: {e!r}'
    fin = os.path.join(out, 'final.png')
    blank = hnp.psp.blank(fin) if os.path.exists(fin) else True
    return n, code, blank, msg


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--iso', default=os.path.join(warp.ROOT, 'rom', 'hayate_np.iso'))
    ap.add_argument('--out', default=os.path.join(warp.ROOT, 'work', 'qa', 'survey'))
    ap.add_argument('--from', dest='lo', type=int, default=72)
    ap.add_argument('--to', dest='hi', type=int, default=420)
    ap.add_argument('--frames', type=int, default=900)
    ap.add_argument('--jobs', type=int, default=3)
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    rows = []
    with cf.ThreadPoolExecutor(a.jobs) as ex:
        futs = [ex.submit(one, a.iso, a.out, n, a.frames) for n in range(a.lo, a.hi + 1)]
        for f in cf.as_completed(futs):
            r = f.result(); rows.append(r)
            print(f'{r[0]:04d}\t{r[1]}\t{int(r[2])}\t{r[3]}', flush=True)
    rows.sort()
    with open(os.path.join(a.out, f'survey_{a.lo}_{a.hi}.tsv'), 'w', encoding='utf-8') as fo:
        fo.write('file\tcode\tblank\tmsg\n')
        for n, code, blank, msg in rows:
            fo.write(f'{n:04d}\t{code}\t{int(blank)}\t{msg}\n')
    bad = [r for r in rows if r[1] or r[2]]
    print(f'{len(rows)} files, {len(bad)} not ok')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
