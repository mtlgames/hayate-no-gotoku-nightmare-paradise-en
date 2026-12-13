"""Debug tool: reach any scene, menu or ending from a cold boot, no save and no playthrough.

    python -X utf8 tools/debug/warp.py SCENE [--out DIR] [--iso ISO] [--state-out S] [--shot-every N] [--mash N]
    python -X utf8 tools/debug/warp.py s0096                  # scenes.tsv name
    python -X utf8 tools/debug/warp.py 0096 --frames 900 --mash 30   # any data.lba sce file by number (72-420)
    python -X utf8 tools/debug/warp.py --setup extras --route "10 down;30 -;10 circle;240 -" --proof "label:omakeCG task" --out work/qa/x

A scene (tools/debug/scenes.tsv row) is: setup, route, frames, proof.
  setup  comma list, applied in order on a cold boot:
           title      boot to the title menu (tools/routes/boot.txt); every setup starts with it
           extras     during boot, set the system data's clear flag (+0x80) and every open flag (+0x28..+0x7F):
                      title menu gets おまけ, every CG / story / animation / sound entry is open
           fast       text speed Fast (system data +0x18: 0 Slow, 1 Mid, 2 Fast; options > Text Speed)
           sce:N      はじめから, and the game's first script load (data.lba 0089, the prologue) becomes file N:
                      the game sets N up as it does the prologue (room, then the script from entry 0)
           items      every item of every book owned (pause menu > アイテム lists them all)
           tab:N      the item/keyword table load (data.lba 0050) becomes file N (51-56: dream books 1-6)
           pc:OFF     continue the script at file offset OFF (hex, an instruction start) right after the load
           msg:IDX    continue at message IDX's op (header 0000 0006 IDX 0000) in the loaded script (any build)
           entry:K    continue at the script's entry K, read from the loaded script's own header (works on any
                      build: pc: maps JP offsets by their bytes, which fails where English moved the code's operands)
           pclate:OFF the same at the route's '|' (after its first part: the room has loaded by then)
           jumplate:F:E  at the route's '|', queue a script jump to file F entry E (manager +0x1538/+0x1534, state
                      2, what sceJump 0x088A1608 does): takes in a dungeon's look mode (pointer), not in the
                      real-world free roam
           premash:N  before the route, N frames pressing circle every 8: plays a story stretch for real (sce:89
                      premash:15600 = prologue + 0087 to the real-world free roam; warped states crash on its
                      room select)
  route  emu.py route syntax (';' between steps), played after the setup
  frames frames to run after the route (default 60); --mash presses circle every N of them
  proof  comma list, all must hold: sce (the script thread runs file N; implied by sce:N, checked on load),
         label:NAME (a live heap block with that name: each screen allocates its own, e.g. 'omake menu',
         'system menu', 'storymap task'; hnp.Session.heap_labels). The final frame must not be blank.
Exit: 0 ok, 1 proof failed, 2 game crashed.

RAM (docs/re/debug.md): loader 0x0884E934 (a2 archive, 1 = data.lba; a3 file); u32 0x089FBDF4 -> script
manager, +0x10 -> script thread, thread+0x18 -> loaded sce; u32 0x089FBDE0 -> system/game data (+0x80 clear flag,
+0x28.. open-flag bits, +0x484 game data: +0x10 current book, +0x1338 item bits, 8 bytes per (kind 0-1, book 0-6)).
"""
import argparse, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(HERE)
import hnp  # noqa: E402

ROOT = hnp.ROOT
LOADER = 0x0884E934
# The script manager's load (0x088AC258..): s1 = a2 = the data.lba file; it sizes the script's arena slot and the
# read from that index, so the warp swaps the file here. Swapping only at LOADER (the path builder) read the target
# with 0089's size: English 0074/0077/0078 (longer than 0089) came in cut at 0xC000.
SCE_LOAD = 0x088AC2B8
SCE_MGR = 0x089FBDF4
SYS_DATA = 0x089FBDE0
PROLOGUE = 89
TABLES = 50     # data.lba 0050: the real world's item/keyword table; 0051-0056 = dream books 1-6
SCE_DIR = os.path.join(ROOT, 'work', 'lba', 'data')
SCENES = os.path.join(HERE, 'scenes.tsv')
BOOT_A = '900 -;10 circle;590 -'          # boot.txt up to the logo (system data is loaded by then)
BOOT_B = '10 start;290 -;10 start;600 -'   # the rest of boot.txt


def sce_header(n):
    p = os.path.join(SCE_DIR, f'{n:04d}.sce')
    if not os.path.exists(p):
        raise SystemExit(f'{p} missing: unpack with `python -X utf8 tools/lba.py x work/lba`')
    return open(p, 'rb').read(0x20)


def map_pc(s, n, off, base):
    """A JP file offset of sce file n -> the same instruction's offset in the loaded script at base. English text
    grows the file, so the offset moves: find the k-th 4-aligned copy of the 24 bytecode bytes at off, as in JP."""
    jp = open(os.path.join(SCE_DIR, f'{n:04d}.sce'), 'rb').read()
    pat = jp[off:off + 24]

    def hits(d):
        out, q = [], d.find(pat)
        while q != -1:
            if q % 4 == 0:
                out.append(q)
            q = d.find(pat, q + 1)
        return out
    k = hits(jp).index(off)
    for _ in range(60):     # the header is in RAM before the tail of a long (English) script: wait for the tail
        got = hits(s.mem(base, 2 * len(jp)))
        if len(got) > k:
            return got[k]
        s.wait(10)
    d = s.mem(base, 2 * len(jp))
    raise SystemExit(f'pc:{off:x}: instruction not found in the loaded {n:04d} (JP size {len(jp):#x}, k {k}, '
                     f'unaligned hits {[hex(q) for q in range(len(d)) if d.startswith(pat, q)][:4]})')


def msg_pc(s, n, base, idx):
    """Offset of message idx's instruction in the script loaded at base: its 4-aligned header `u16 0, u16 6, u16 idx,
    u16 0` (docs/re/text.md), from the `0010 00F3` speaker op 12 bytes before it when there is one."""
    pat = struct.pack('<IHH', 0x00060000, idx, 0)
    size = 2 * os.path.getsize(os.path.join(SCE_DIR, f'{n:04d}.sce')) + 0x1000
    for _ in range(60):     # a long (English) script's tail can still be loading
        d = s.mem(base, size)
        q = d.find(pat, struct.unpack_from('<I', d, 0x20)[0])
        while q != -1 and q % 4:
            q = d.find(pat, q + 1)
        if q != -1:
            return q - 12 if d[q - 12:q - 8] == b'\x10\x00\xf3\x00' else q
        s.wait(10)
    raise SystemExit(f'msg:{idx}: no message header in the loaded {n:04d}')


def loaded_sce(s):
    """Header bytes of the script the script thread is running, or None."""
    p = SCE_MGR
    for off in (0, 0x10, 0x18):
        p = s.r32(p + off)
        if not 0x08800000 <= p < 0x0A000000: return None
    return s.mem(p, 0x20)


def load_scenes(path=SCENES):
    """scenes.tsv -> {name: row dict}, in file order."""
    out = {}
    if not os.path.exists(path): return out
    lines = open(path, encoding='utf-8').read().splitlines()
    cols = lines[0].split('\t')
    for ln in lines[1:]:
        if not ln.strip() or ln.startswith('#'): continue
        f = ln.split('\t')
        if len(f) != len(cols): raise SystemExit(f'{path}: {len(f)} columns, want {len(cols)}: {ln!r}')
        out[f[0]] = dict(zip(cols, f))
    return out


def run_scene(iso, out, setup, route='', frames=60, proof='', mash=0, mash_key='circle', shot_every=0,
              state_out=None, shot_out=None, hooks=()):
    """Cold boot, apply SETUP, play ROUTE, run FRAMES, check PROOF. Returns (code, message).
    hooks: [(address, fn(session, regs))] exec breakpoints set from boot (tools/debug/textprobe.py)."""
    setup = [x.strip() for x in setup.split(',') if x.strip()]
    proof = [x.strip() for x in proof.split(',') if x.strip()]
    target = next((int(x[4:]) for x in setup if x.startswith('sce:')), None)
    s = hnp.Session(iso, out)
    for addr, fn in hooks:
        s.on_exec(addr, fn)
    swapped = []
    tab = next((int(x[4:]) for x in setup if x.startswith('tab:')), None)
    if tab is not None:     # tab:N: the item/keyword table load (data.lba 0050, the real world's) becomes file N
        def on_tab(s, r):   # (51-56 = the dream books' tables, loaded otherwise only on entering that dream)
            if r['a2'] == 1 and r['a3'] == TABLES:
                s.set_reg('a3', tab)
        s.on_exec(LOADER, on_tab)

    def on_load(s, r):      # at SCE_LOAD: s1 = a2 = the data.lba file the script manager loads
        if r['s1'] == PROLOGUE and not swapped:
            s.set_reg('s1', target); s.set_reg('a2', target); swapped.append(s.f)
    try:
        s.route(BOOT_A)
        if 'extras' in setup:
            d = s.r32(SYS_DATA)
            s.write(d + 0x28, b'\xff' * 0x58)
            s.w32(d + 0x80, 1)
        if 'fast' in setup:
            s.w8(s.r32(SYS_DATA) + 0x18, 2)
        s.route(BOOT_B)
        if target is not None:
            want = sce_header(target)
            s.on_exec(SCE_LOAD, on_load)
            s.press('circle', 10)            # はじめから (New Game)
            t = s.f
            while not swapped and s.f - t < 4000:
                s.wait(60)
            if not swapped:
                return 1, 'the prologue load never came'
            s.off_exec(SCE_LOAD)
            t = s.f
            # msg: must land before the script runs into a blocking op (look mode): poll every 2 frames. Everything
            # else keeps 20: an entry:/pc: write that early comes before the room has loaded and hangs on Now Loading
            # (visual QA round 5: 0121e07, 0182e04, ...), and plain runs shift their first line against the mash.
            poll = 2 if any(x.startswith('msg:') for x in setup) else 20
            poll = next((int(x[5:]) for x in setup if x.startswith('poll:')), poll)   # poll:N overrides
            while (got := loaded_sce(s)) != want and s.f - t < 1200:
                s.wait(poll)
            if got != want:
                return 1, f'loaded script {got[:0x14].hex() if got else None} is not {target:04d}'
        for x in setup:
            if x.startswith('pc:'):   # continue the script at this JP file offset (an instruction start)
                th = s.r32(s.r32(SCE_MGR) + 0x10)
                base = s.r32(th + 0x18)
                s.w32(th + 0x28, base + map_pc(s, target, int(x[3:], 16), base))
            if x.startswith('entry:'):   # continue at script entry K: table[K] + 2 of the loaded script's header
                th = s.r32(s.r32(SCE_MGR) + 0x10)   # (header +8 entry count, table at 0x20; the build relocates it)
                base = s.r32(th + 0x18)
                k = int(x[6:])
                if not k < s.r32(base + 8):
                    raise SystemExit(f'entry:{k}: the loaded script has {s.r32(base + 8)} entries')
                s.w32(th + 0x28, base + s.r32(base + 0x20 + 4 * k) + 2)
            if x.startswith('poke:'):   # OFF:HEX: overwrite the loaded script at OFF (hex, an offset before any
                th = s.r32(s.r32(SCE_MGR) + 0x10)   # text, so the same on every build) with the bytes HEX
                off, hx = x[5:].split(':')
                s.write(s.r32(th + 0x18) + int(off, 16), bytes.fromhex(hx))
            if x.startswith('msg:'):   # continue at message IDX's op in the loaded script (any build)
                th = s.r32(s.r32(SCE_MGR) + 0x10)
                base = s.r32(th + 0x18)
                s.w32(th + 0x28, base + msg_pc(s, target, base, int(x[4:])))
        g = s.r32(SYS_DATA) + 0x484
        for x in setup:
            if x.startswith('book:'):   # current book (0 = the real world, 1-6 the dreams)
                s.w32(g + 0x10, int(x[5:]))
            if x.startswith('books:'):  # book states, one nibble per book 1-6 (0 = not open): system data +0x1BCC
                s.w32(s.r32(SYS_DATA) + 0x1BCC, int(x[6:], 16))
        if 'items' in setup:
            s.write(g + 0x1338, b'\xff' * 0x70)
        for x in setup:
            if x.startswith('premash:'):   # play a story stretch: circle every 8 frames
                for _ in range(int(x[8:]) // 8):
                    s.press('circle', 4); s.wait(4)
        t0 = s.f
        before, _, after = route.partition('|')

        def play(r):
            if r.strip():
                for n, keys in hnp.psp.parse_route(r):
                    s.run.press(set(keys)); s.wait(n)
                s.run.press(set())
        play(before)
        if 'booksel' in setup:   # between the route's two parts: what the \booksel op does (manager state 8)
            m = s.r32(SCE_MGR)
            s.w8(m + 5, 0); s.w8(m + 4, 8)
        for x in setup:
            if x.startswith('pclate:'):   # pc: after the route's first part (the room is loaded by then)
                th = s.r32(s.r32(SCE_MGR) + 0x10)
                base = s.r32(th + 0x18)
                s.w32(th + 0x28, base + map_pc(s, target, int(x[7:], 16), base))
            if x.startswith('jumplate:'):   # FILE:ENTRY: queue a script jump (manager state 2) at the route's '|'
                f_, e_ = (int(v) for v in x[9:].split(':'))
                m = s.r32(SCE_MGR)
                s.w32(m + 0x1538, f_); s.w32(m + 0x1534, e_); s.w8(m + 5, 0); s.w8(m + 4, 2)
        play(after)
        t = 0
        while t < frames:
            step = min(x for x in (shot_every and shot_every - t % shot_every, mash and mash - t % mash,
                                   frames - t) if x)
            if mash and t and t % mash == 0:
                hold = min(4, step)
                s.press(mash_key, hold)
                if step > hold: s.wait(step - hold)
            else:
                s.wait(step)
            t += step
            if shot_every and t % shot_every == 0:
                s.shot(f'f{s.f - t0:06d}.png')
        fin = s.shot('final.png')
        have = s.heap_labels()
        with open(os.path.join(out, 'labels.txt'), 'w', encoding='utf-8') as f:
            f.write('\n'.join(sorted(have)) + '\n')
        missing = [p[6:] for p in proof if p.startswith('label:') and p[6:] not in have]
        if missing:
            return 1, f'no live heap block {missing}; have {sorted(have)}'
        for p in proof:
            if p.startswith('book:'):   # the current book is N (a dream entered through book select)
                cur = s.r32(s.r32(SYS_DATA) + 0x484 + 0x10)
                if cur != int(p[5:]):
                    return 1, f'current book is {cur}, not {p[5:]}'
        if hnp.psp.blank(fin):
            return 1, 'final frame is blank'
        if shot_out:
            os.makedirs(os.path.dirname(os.path.abspath(shot_out)), exist_ok=True)
            with open(fin, 'rb') as f, open(shot_out, 'wb') as g: g.write(f.read())
        if state_out:
            s.save_state(state_out)
        where = f'{target:04d} loaded at frame {swapped[0]}, ' if target is not None else ''
        return 0, f'ok: {where}route + {frames} frames, ends at frame {s.f}'
    except hnp.GameCrash as e:
        try: s.shot('crash.png')
        except Exception: pass
        return 2, f'crash: {e}'
    finally:
        s.close()


def scene_args(name, scenes):
    if name in scenes:
        sc = scenes[name]
        return dict(setup=sc['setup'], route=sc['route'] if sc['route'] != '-' else '',
                    frames=int(sc['frames'] or 60), mash=int(sc.get('mash') or 0),
                    proof=sc['proof'] if sc['proof'] != '-' else '')
    if name.isdigit():
        return dict(setup=f'sce:{int(name)}', route='', frames=600, mash=0, proof='')
    raise SystemExit(f'{name}: not in {SCENES} and not a file number')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('scene', nargs='?', help='scenes.tsv name, or a data.lba sce file number (72-420)')
    ap.add_argument('--iso', default=os.path.join(ROOT, 'rom', 'hayate_np.iso'))
    ap.add_argument('--out')
    ap.add_argument('--setup'); ap.add_argument('--route'); ap.add_argument('--proof')
    ap.add_argument('--frames', type=int)
    ap.add_argument('--shot-every', type=int, default=0)
    ap.add_argument('--mash', type=int)
    ap.add_argument('--mash-key', default='circle')
    ap.add_argument('--state-out')
    a = ap.parse_args(argv)
    kw = scene_args(a.scene, load_scenes()) if a.scene else dict(setup='', route='', frames=60, mash=0, proof='')
    for k in ('setup', 'route', 'proof', 'frames', 'mash'):
        if getattr(a, k) is not None: kw[k] = getattr(a, k)
    out = a.out or os.path.join(ROOT, 'work', 'qa', 'warp', a.scene or 'custom')
    code, msg = run_scene(a.iso, out, mash_key=a.mash_key, shot_every=a.shot_every, state_out=a.state_out, **kw)
    print(msg)
    return code


if __name__ == '__main__':
    sys.exit(main())
