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


def entries(n):
    """Script entries of JP sce file n: {k: (pc, [message ids])} for k >= 1. Entry k's first instruction is
    table[k] + 2 (header +8 count, table at 0x20; docs/re/debug.md). A message belongs to the entry with the highest
    start at or before it (a file-order guess: entries can jump elsewhere). Entries sharing a start, or holding no
    message, are left out (entry 0 is the plain tour run)."""
    import struct
    import text
    d = open(os.path.join(warp.SCE_DIR, f'{n:04d}.sce'), 'rb').read()
    count = struct.unpack_from('<I', d, 8)[0]
    starts = {k: struct.unpack_from('<I', d, 0x20 + 4 * k)[0] for k in range(count)}
    firsts = {}
    for k in sorted(starts, key=lambda k: (starts[k], k)):
        firsts.setdefault(starts[k], k)
    owner = sorted((s, k) for s, k in firsts.items())
    msgs = {k: [] for k in firsts.values()}
    for e in text.sce_slots(text.Codec(), d, f'{n:04d}'):
        if e['form'] == 'place':
            continue
        own = [k for s, k in owner if s <= e['start']]
        if own:
            msgs[own[-1]].append(e['id'])
    return {k: (starts[k] + 2, m) for k, m in msgs.items() if k and m}


def name(n, k):
    if isinstance(k, str):      # 'mIII': a message jump job (--missing)
        return f'{n:04d}{k}'
    return f'{n:04d}' if k is None else f'{n:04d}e{k:02d}'


def missing_jobs(path, split=0):
    """--missing: textcover output (or bare ids). Every run of consecutive unseen message ids of one script becomes
    a job that warps straight to its first message (warp msg:IDX) and mashes through the run."""
    import re
    ids = {}
    for ln in open(path, encoding='utf-8'):
        for m in re.finditer(r'\b(\d{4})\.(\d{3})\b', ln):
            ids.setdefault(int(m[1]), set()).add(int(m[2]))
    out = []
    for n in sorted(ids):
        run = []
        for i in sorted(ids[n]) + [None]:
            if run and (i is None or i != run[-1] + 1 or len(run) == split):
                out.append((n, f'm{run[0]:03d}', (None, [f'{n:04d}.{j:03d}' for j in run])))
                run = []
            if i is not None:
                run.append(i)
    return out


# A tile is kept when more than this fraction of the box crop differs from the last kept one. 0.01 (480 px of the
# 48,000-px box) dropped 0085.002 "...I see." after 0085.001 "...": a short line that extends the last one's text.
CHANGED = '0.002'


def sheets(out, key):
    src, dst = os.path.join(out, key), os.path.join(out, 'sheets', key)
    os.makedirs(dst, exist_ok=True)
    for old in os.listdir(dst):
        os.remove(os.path.join(dst, old))
    r = subprocess.run([sys.executable, '-X', 'utf8', os.path.join(SKILL, 'scripts', 'sheet.py'), src, '--crop', BOX,
                        '--zoom', '2', '--cols', '2', '--max', '24', '--changed', CHANGED,
                        '--out', os.path.join(dst, 'sheet.png')], capture_output=True, text=True)
    return len(os.listdir(dst)) if r.returncode == 0 else f'sheet.py failed: {r.stderr.strip()[-200:]}'


def one(iso, out, job, mash, sheets_only, strings=None, poll=0):
    n, k = job[:2]
    key = name(n, k)
    if k is None:
        frames, setup = (messages(n) + 8) * mash, f'fast,sce:{n}'
    elif isinstance(k, str):
        ids = job[2][1]
        frames, setup = (len(ids) + 8) * mash, f'fast,sce:{n},msg:{int(k[1:])}'
    else:
        pc, ids = job[2]
        frames, setup = (len(ids) + 8) * mash, f'fast,sce:{n},entry:{k}'
    if poll:
        setup += f',poll:{poll}'
    code, msg = 0, 'sheets only'
    if not sheets_only:
        d = os.path.join(out, key)
        for attempt in range(3):   # PPSSPPHeadless can fail to start under load (0xC0000142)
            lg = None
            if strings:            # --cover: text coverage log (tools/debug/cover.py)
                try:
                    if os.path.exists(os.path.join(d, 'log.txt')):
                        os.remove(os.path.join(d, 'log.txt'))
                    lg = cover.Logger(strings, os.path.join(d, 'log.txt'))
                except OSError as e:   # a log still held open (an earlier run's process): this job fails
                    code, msg = 3, f'cover log: {e}'
                    break
            try:
                code, msg = warp.run_scene(iso, d, setup, frames=frames, mash=mash, shot_every=mash,
                                           hooks=lg.hooks() if lg else ())
                break
            except SystemExit as e:  # warp.py refuses (e.g. pc: not found): this job fails, not the tour
                code, msg = 3, f'warp: {e}'
                break
            except Exception as e:  # noqa: BLE001
                code, msg = 3, f'driver error: {e!r}'
            finally:
                if lg:
                    lg.close()
    return key, code, msg, frames, sheets(out, key)


def parse(specs, with_entries=False):
    """NNNN, NNNN-NNNN (entry 0 runs), NNNN:K or NNNN:e (entry K / every entry >= 1 holding a message). With
    with_entries, every file named also gets all its entries."""
    out = []
    for s in specs or ['72-420']:
        s, _, ent = s.partition(':')
        lo, _, hi = s.partition('-')
        for n in range(int(lo), int(hi or lo) + 1):
            if not ent:
                out.append((n, None))
            if ent or with_entries:
                es = entries(n)
                for k in sorted(es) if ent in ('', 'e') else [int(ent)]:
                    if k not in es:
                        raise SystemExit(f'{n:04d}: entry {k} holds no message of its own')
                    out.append((n, k, es[k]))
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
    ap.add_argument('--entries', action='store_true',
                    help='also run every script entry >= 1 that holds messages (dirs NNNNeKK: warp sce:N,pc:<entry>)')
    ap.add_argument('--list', action='store_true', help='print the jobs (file, entry, pc, messages) and stop')
    ap.add_argument('--skip', metavar='LOG', action='append', default=[],
                    help='skip jobs a tour log already lists as finished (resume an interrupted tour)')
    ap.add_argument('--missing', metavar='FILE',
                    help='instead: one job per run of unseen message ids in FILE (textcover output), dirs NNNNmIII')
    ap.add_argument('--split', type=int, default=0,
                    help='--missing: also start a new job every N ids of a run (runs crossing scene jumps)')
    ap.add_argument('--poll', type=int, default=0,
                    help='frames between load checks before the pc write (warp poll:N; default 2 for msg:, 20 else)')
    a = ap.parse_args(argv)
    jobs = missing_jobs(a.missing, a.split) if a.missing else parse(a.files, a.entries)
    done = set()
    for p in a.skip:
        with open(p, encoding='utf-8') as f:
            done |= {ln.split('\t', 1)[0] for ln in f if '\t' in ln}
    if done:
        jobs = [j for j in jobs if name(*j[:2]) not in done]
    if a.list:
        for j in jobs:
            pc = f'{j[2][0]:x}' if len(j) > 2 and j[2][0] is not None else '-'
            print(name(*j[:2]), f'{pc}\t{len(j[2][1])}\t{j[2][1][0]}' if len(j) > 2 else 'entry 0', sep='\t')
        print(len(jobs), 'jobs')
        return 0
    print('tour of', os.path.abspath(a.iso), flush=True)
    os.makedirs(a.out, exist_ok=True)
    strings = None
    if a.cover:
        strings = cover.Strings(a.iso)
        strings.write(os.path.join(a.out, 'strings.tsv'))
    rows = []
    with cf.ThreadPoolExecutor(a.jobs) as ex:
        futs = [ex.submit(one, a.iso, a.out, j, a.mash, a.sheets_only, strings, a.poll) for j in jobs]
        for f in cf.as_completed(futs):
            r = f.result()
            rows.append(r)
            print('\t'.join(map(str, r)), flush=True)
    rows.sort()
    with open(os.path.join(a.out, 'tour.tsv'), 'a', encoding='utf-8') as f:
        for r in rows:
            f.write('\t'.join(map(str, r)) + '\n')
    bad = [r for r in rows if r[1] == 2 or r[1] == 3 or isinstance(r[4], str)]
    print(f'tour: {len(rows)} scripts, {len(bad)} failed')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
