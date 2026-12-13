"""Regenerate the scene state library from a cold boot: every row of tools/debug/scenes.tsv plus one scene per sce
script file (sNNNN = data.lba NNNN, 0072-0420: setup sce:N, 360 frames, proof sce; a scenes.tsv row of the same
name overrides it). Each scene gets work/states/<name>.ppst and a proof shot work/qa/shots/<name>.png;
the run fails (exit 1) on any scene that crashes, fails its proof or ends on a blank frame.

    python -X utf8 tools/debug/regen.py [--iso build/hayate_np_en.iso] [--jobs 3] [--only 'pause_*,s0096'] [--no-files]
    JP reference shots without touching the English states: --iso rom/hayate_np.iso --shots work/qa/tour_jp
        --states work/states_jp --runs work/qa/regen_jp

Run it after engine, font or graphics changes (savestates carry old code and VRAM). Summary: work/qa/regen/regen.tsv.
Stop a run by killing this python first (its emulators die with it)."""
import argparse, concurrent.futures as cf, fnmatch, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(HERE)
import warp  # noqa: E402

ROOT = warp.ROOT
FILES = range(72, 421)


def all_scenes(no_files=False):
    named = warp.load_scenes()
    out = {}
    if not no_files:
        for n in FILES:
            out[f's{n:04d}'] = dict(setup=f'sce:{n}', route='', frames=360, proof='')
    for k in named:
        out[k] = warp.scene_args(k, named)
    return out


def one(iso, name, kw, root, states, shots):
    out = os.path.join(root, name)
    for attempt in range(3):   # PPSSPPHeadless can fail to start under load (0xC0000142): retry driver errors only
        t = time.time()
        loads = []             # every archive load: <out>/loads.tsv (frame, archive 1-4, file); loadlog.py reads it
        try:
            code, msg = warp.run_scene(iso, out, state_out=os.path.join(states, f'{name}.ppst'),
                                       shot_out=os.path.join(shots, f'{name}.png'),
                                       hooks=[(warp.LOADER, lambda s, r: loads.append((s.f, r['a2'], r['a3'])))],
                                       **kw)
            with open(os.path.join(out, 'loads.tsv'), 'w', encoding='utf-8') as fo:
                fo.writelines(f'{f}\t{a}\t{i}\n' for f, a, i in loads)
            return name, code, msg, time.time() - t
        except SystemExit as e:     # a setup the build can't take (warp.map_pc): this scene fails, the run goes on
            return name, 1, str(e), time.time() - t
        except Exception as e:  # noqa: BLE001
            code, msg = 3, f'driver error: {e!r}'
    return name, code, msg, time.time() - t


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--iso', default=os.path.join(ROOT, 'rom', 'hayate_np.iso'))
    ap.add_argument('--jobs', type=int, default=3)
    ap.add_argument('--only', help="comma list of names or globs")
    ap.add_argument('--no-files', action='store_true', help='skip the per-file sNNNN scenes')
    ap.add_argument('--states', default=os.path.join(ROOT, 'work', 'states'), help='state dir (default work/states)')
    ap.add_argument('--shots', default=os.path.join(ROOT, 'work', 'qa', 'shots'),
                    help='proof shot dir (default work/qa/shots; the JP reference: work/qa/tour_jp)')
    ap.add_argument('--runs', default=os.path.join(ROOT, 'work', 'qa', 'regen'),
                    help='per-scene run dirs + regen.tsv (default work/qa/regen)')
    a = ap.parse_args(argv)
    for d in (a.states, a.shots):
        os.makedirs(d, exist_ok=True)
    scenes = all_scenes(a.no_files)
    if a.only:
        pats = a.only.split(',')
        scenes = {k: v for k, v in scenes.items() if any(fnmatch.fnmatch(k, p) for p in pats)}
        if not scenes: sys.exit(f'--only {a.only}: no scene matches')
    root = a.runs
    os.makedirs(root, exist_ok=True)
    rows = []
    with cf.ThreadPoolExecutor(a.jobs) as ex:
        futs = [ex.submit(one, a.iso, k, v, root, a.states, a.shots) for k, v in scenes.items()]
        for f in cf.as_completed(futs):
            r = f.result(); rows.append(r)
            print(f'{"ok  " if r[1] == 0 else "FAIL"} {r[0]}\t{r[3]:.0f}s\t{r[2][:160]}', flush=True)
    order = list(scenes)
    rows.sort(key=lambda r: order.index(r[0]))
    tag = 'regen' if not a.only else 'regen_only'
    with open(os.path.join(root, f'{tag}.tsv'), 'w', encoding='utf-8') as fo:
        fo.write('scene\tcode\tseconds\tmessage\n')
        for name, code, msg, sec in rows:
            fo.write(f'{name}\t{code}\t{sec:.0f}\t{msg}\n')
    bad = [r for r in rows if r[1]]
    print(f'{len(rows)} scenes, {len(rows) - len(bad)} ok, {len(bad)} failed' +
          (': ' + ' '.join(r[0] for r in bad) if bad else ''))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
