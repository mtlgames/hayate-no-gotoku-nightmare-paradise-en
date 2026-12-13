"""Dialogue tour (phase 8 visual QA): warp to each sce script, mash circle through it, shoot the frame just before each
press, then one contact sheet of zoomed dialogue-box crops per script (identical crops dropped).

    python -X utf8 tools/debug/tour.py [NNNN|NNNN-NNNN ..] [--iso build/hayate_np_en.iso] [--out work/qa/tour]
                                       [--jobs 3] [--mash 90] [--sheets-only]

Default: every sce file 0072-0420. Writes work/qa/tour/<NNNN>/ (frames f<frame>.png, final.png),
work/qa/tour/sheets/<NNNN>/sheet.png (sheet_2.png ... for long scripts) and work/qa/tour/tour.tsv (file, exit code,
message, frames, tiles). Frame budget per script: (its messages + 8) x mash; a script that ends in free roam or look
mode just stalls there until the budget runs out. A press while a page is still typing finishes it, so the next shot
shows the page whole; --mash must be longer than the slowest page types (90 frames at the default text speed).

The JP reference tour is the same command with --iso rom/hayate_np.iso --out work/qa/tour_jp_dlg (sheet.py --compare
pairs them by name). Exit 1 if any script crashed."""
import argparse
import concurrent.futures as cf
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(HERE)
import warp  # noqa: E402
import cover  # noqa: E402

ROOT = warp.ROOT
sys.path.append(os.path.join(ROOT, 'tools'))
from skill import SKILL  # noqa: E402

BOX = '0,172,480,100'     # dialogue window: name plate + 3 lines (480x272 frame)


def messages(n):
    with open(os.path.join(ROOT, 'script', 'sce', f'{n:04d}.json'), encoding='utf-8') as f:
        return sum(1 for e in json.load(f)['entries'] if e.get('form') != 'place')


# A tile is kept when more than this fraction of the box crop differs from the last kept one. 0.01 (480 px of the
# 48,000-px box) dropped 0085.002 "...I see." after 0085.001 "...": a short line that extends the last one's text.
CHANGED = '0.002'


def sheets(out, n):
    src, dst = os.path.join(out, f'{n:04d}'), os.path.join(out, 'sheets', f'{n:04d}')
    os.makedirs(dst, exist_ok=True)
    for old in os.listdir(dst):
        os.remove(os.path.join(dst, old))
    r = subprocess.run([sys.executable, '-X', 'utf8', os.path.join(SKILL, 'scripts', 'sheet.py'), src, '--crop', BOX,
                        '--zoom', '2', '--cols', '2', '--max', '24', '--changed', CHANGED,
                        '--out', os.path.join(dst, 'sheet.png')], capture_output=True, text=True)
    return len(os.listdir(dst)) if r.returncode == 0 else f'sheet.py failed: {r.stderr.strip()[-200:]}'


def one(iso, out, n, mash, sheets_only, strings=None):
    frames = (messages(n) + 8) * mash
    code, msg = 0, 'sheets only'
    if not sheets_only:
        d = os.path.join(out, f'{n:04d}')
        for attempt in range(3):   # PPSSPPHeadless can fail to start under load (0xC0000142)
            lg = None
            if strings:            # --cover: text coverage log (tools/debug/cover.py)
                if os.path.exists(os.path.join(d, 'log.txt')):
                    os.remove(os.path.join(d, 'log.txt'))
                lg = cover.Logger(strings, os.path.join(d, 'log.txt'))
            try:
                code, msg = warp.run_scene(iso, d, f'fast,sce:{n}', frames=frames, mash=mash, shot_every=mash,
                                           hooks=lg.hooks() if lg else ())
                break
            except Exception as e:  # noqa: BLE001
                code, msg = 3, f'driver error: {e!r}'
            finally:
                if lg:
                    lg.close()
    return n, code, msg, frames, sheets(out, n)


def parse(specs):
    out = []
    for s in specs or ['72-420']:
        lo, _, hi = s.partition('-')
        out += range(int(lo), int(hi or lo) + 1)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('files', nargs='*')
    ap.add_argument('--iso', default=os.path.join(ROOT, 'build', 'hayate_np_en.iso'))
    ap.add_argument('--out', default=os.path.join(ROOT, 'work', 'qa', 'tour'))
    ap.add_argument('--jobs', type=int, default=3)
    ap.add_argument('--mash', type=int, default=90)
    ap.add_argument('--sheets-only', action='store_true')
    ap.add_argument('--cover', action='store_true',
                    help='log text coverage to <out>/<NNNN>/log.txt + <out>/strings.tsv (tools/debug/cover.py)')
    a = ap.parse_args(argv)
    print('tour of', os.path.abspath(a.iso), flush=True)
    os.makedirs(a.out, exist_ok=True)
    strings = None
    if a.cover:
        strings = cover.Strings(a.iso)
        strings.write(os.path.join(a.out, 'strings.tsv'))
    rows = []
    with cf.ThreadPoolExecutor(a.jobs) as ex:
        futs = [ex.submit(one, a.iso, a.out, n, a.mash, a.sheets_only, strings) for n in parse(a.files)]
        for f in cf.as_completed(futs):
            r = f.result()
            rows.append(r)
            print(f'{r[0]:04d}\t{r[1]}\t{r[2]}\t{r[3]}\t{r[4]}', flush=True)
    rows.sort()
    with open(os.path.join(a.out, 'tour.tsv'), 'a', encoding='utf-8') as f:
        for r in rows:
            f.write('\t'.join(f'{x:04d}' if i == 0 else str(x) for i, x in enumerate(r)) + '\n')
    bad = [r for r in rows if r[1] == 2 or r[1] == 3 or isinstance(r[4], str)]
    print(f'tour: {len(rows)} scripts, {len(bad)} failed')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
