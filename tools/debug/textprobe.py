"""textprobe.py: run debug-tool scenes and log every text object the game draws glyphs with, plus shots.

Breakpoints (docs/re/vwf.md):
  0x08850CC0  message / string renderer, a0 = text object: +0x44 pitch, +0x50/+0x54 pen x/y, +0x58 line start x,
              +0x60 wrap width (px; the renderer breaks the line when the next glyph would pass it), +0x6C scale,
              +0x68 -> current glyph.
  0x088C3224  second text object (s0): +0x15C/+0x160 pen x/y, +0x164/+0x168 line start x/y, +0x180 pitch, +0x174 scale, s1 -> current glyph.
  0x08852690  (obj, count): an R1 object's glyph capacity; logged per object as its call site (the jal) and count.
Each object is logged once per (renderer, line start x, wrap width, y) with the line it was drawing, decoded with the
English codec (marker builds show `<id> The quick...`), to work/qa/probe/<scene>/objects.tsv.

    python -X utf8 tools/debug/textprobe.py SCENE.. [--iso build/marker.iso] [--shot-every 60] [--frames N]
"""
import argparse
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import warp  # noqa: E402
import text  # noqa: E402

R1, R3 = 0x08850CC0, 0x088C3224
CAP = 0x08852690   # (obj, glyph count): builds an R1 object's sprite pool; logged as site (the jal) + glyphs
CODEC = text.Codec(lang='en')


def line_at(s, ptr):
    """Decode from the start of the line holding ptr to its end (scan back to a break or a 0x0001/op word)."""
    raw = s.mem(ptr - 0x100, 0x200)
    vals = list(struct.unpack('<256H', raw))
    i = 128
    while i > 0 and (vals[i - 1] & 0x8000 or vals[i - 1] == 0):
        i -= 1
    j = 128
    while j < 256 and (vals[j] & 0x8000 or vals[j] == 0):
        j += 1
    return CODEC.decode([v for v in vals[i:j] if v]).replace('\n', '/')


def probe(scene, iso, out, shot_every, frames):
    seen, rows = set(), []

    def f32(b, o):
        return struct.unpack_from('<f', b, o)[0]

    def on_r1(s, r):
        o = r['a0']
        b = s.mem(o, 0x80)
        # once per object, position and line (one object can draw several strings: the pause help bar also shows
        # the item description); only the line's first glyph call is decoded
        if f32(b, 0x50) != f32(b, 0x58):
            return
        ptr = struct.unpack_from('<I', b, 0x68)[0]
        line = line_at(s, ptr)
        key = ('R1', o, round(f32(b, 0x58)), round(f32(b, 0x60)), round(f32(b, 0x54)), line)
        if key not in seen:
            seen.add(key)
            rows.append([s.f, 'R1', f'{o:08x}', f'{f32(b, 0x58):.1f}', f'{f32(b, 0x54):.1f}', f'{f32(b, 0x60):.1f}',
                         f'{f32(b, 0x44):.2f}', f'{f32(b, 0x6C):.2f}', line])

    def on_r3(s, r):
        o = r['s0']
        b = s.mem(o + 0x150, 0x40)
        key = ('R3', o, round(f32(b, 0x14)), round(f32(b, 0x18)))
        if key not in seen:
            seen.add(key)
            rows.append([s.f, 'R3', f'{o:08x}', f'{f32(b, 0x14):.1f}', f'{f32(b, 0x18):.1f}', '-',
                         f'{f32(b, 0x30):.2f}', f'{f32(b, 0x24):.2f}', '(one glyph per call)'])

    cap = {}   # text object -> (call site, glyph capacity) from its last pool build

    def on_cap(s, r):
        cap[r['a0']] = (f"{r['ra'] - 8:08x}", r['a1'] & 0xFFFF)

    kw = warp.scene_args(scene, warp.load_scenes())
    if frames:
        kw['frames'] = frames
    code, msg = warp.run_scene(iso, out, shot_every=shot_every,
                               hooks=[(R1, on_r1), (R3, on_r3), (CAP, on_cap)], **kw)
    for row in rows:
        site, n = cap.get(int(row[2], 16), ('-', '-'))
        row[8:8] = [site, n]
    with open(os.path.join(out, 'objects.tsv'), 'w', encoding='utf-8') as f:
        f.write('frame\trenderer\tobject\tx0\ty\twrap_px\tpitch\tscale\tsite\tglyphs\tline\n')
        for row in rows:
            f.write('\t'.join(map(str, row)) + '\n')
    return code, msg, rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('scenes', nargs='+')
    ap.add_argument('--iso', default=os.path.join(ROOT, 'build', 'marker.iso'))
    ap.add_argument('--out', default=os.path.join(ROOT, 'work', 'qa', 'probe'))
    ap.add_argument('--shot-every', type=int, default=60)
    ap.add_argument('--frames', type=int)
    a = ap.parse_args(argv)
    worst = 0
    for sc in a.scenes:
        code, msg, rows = probe(sc, a.iso, os.path.join(a.out, sc), a.shot_every, a.frames)
        print(f'{sc}: {msg}; {len(rows)} text objects')
        for row in rows:
            print('  ' + '\t'.join(map(str, row[1:])))
        worst = max(worst, code)
    return worst


if __name__ == '__main__':
    sys.exit(main())
