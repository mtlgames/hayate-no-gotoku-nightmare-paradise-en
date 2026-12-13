"""cover.py: text coverage logs for the skill's textcover.py (phase 8 gate; PPSSPP has no Lua, so the hooks live here).

Two sources, one id space (`strings.tsv` = id<TAB>hex address, written per build):
  msg    sce dialogue (form msg): the script op handler 0x088B1168, a3 = the message op `0000 0006 idx 0` (text
         start - 8; the thread PC +0x28 sat on an earlier op on every call seen). The loaded file is told by its header
         (first 0x20 bytes: not touched by the rebuild), the message by the range of its text in the *built* image's
         sce file. Address = file << 20 | text start.
  place  sce place names (ops 0x80C / 0x804): their op handlers 0x088B3234 / 0x088B2A90 (the banner is not drawn
         by R1), matched by text start in the built file to the place entry's R1-style address below.
  R1     every other string the game draws (string tables, cmn.bin sub 5): the R1 renderer 0x08850CC0 at
         a line's first glyph; the line is decoded and matched by its text (whitespace dropped) against the first
         line of each entry's English. Address = 0x80000000 + entry index. Duplicate first lines cover each other.
The EBOOT strings are drawn by the PSP system dialogs (PPSSPP), not by R1: list them in docs/text_unshown.tsv.

    python -X utf8 tools/debug/cover.py strings [--iso build/hayate_np_en.iso] [--out work/qa/cover/strings.tsv]
    python -X utf8 tools/debug/cover.py scenes SCENE.. [--iso ..] [--out work/qa/cover]   named scenes, one dir each
    (tools/debug/tour.py --cover logs the dialogue tour the same way)
then: python -X utf8 "$(python tools/skill.py)/scripts/textcover.py" work/qa/cover work/qa/cover/strings.tsv
      --waive docs/text_unshown.tsv
"""
import argparse
import bisect
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import warp  # noqa: E402

ROOT = warp.ROOT
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import lba  # noqa: E402
import text  # noqa: E402

MSG_OP = 0x088B1168
PLACE_80C = 0x088B3234   # script op handlers, a0 = script thread (dispatcher 0x088B4034 / 0x088B4370)
PLACE_804 = 0x088B2A90
R1 = 0x08850CC0
R1_BASE = 0x80000000
CODEC = text.Codec(lang='en')
WS = re.compile(r'[\s　]+')


def norm(s):
    return WS.sub('', s)


def first_line(s):
    for ln in s.split('\n'):
        if norm(ln):
            return norm(ln)
    return ''


class Strings:
    """The id space of one build: sce message ranges by header, R1 first lines."""

    def __init__(self, iso):
        sys.path.insert(0, ROOT)
        import build
        data = lba.files(read=build.reader(iso), names=['data'])['data']
        docs = text.load_docs()
        self.rows = []                     # (id, address)
        self.msgs = {}                     # header bytes -> (file, sorted starts, [(start, end, address)])
        for rel, doc in docs.items():
            if not rel.startswith('sce/'):
                continue
            i = int(doc['source'].split('/')[1])
            d = data[i]
            slots = [e for e in text.sce_slots(CODEC, d, f'{i:04d}') if e['form'] == 'msg']
            spans = []
            for e in slots:
                a = i << 20 | e['start']
                self.rows.append((e['id'], a))
                spans.append((e['start'], e['end'], a))
            spans.sort()
            self.msgs[bytes(d[:0x20])] = (i, [s[0] for s in spans], spans)
        self.lines = {}                    # normalized first line -> [address]
        addr = {}
        k = 0
        for rel, doc in docs.items():
            if rel in ('eboot.json', 'sfo.json'):
                continue
            for e in doc['entries']:
                if rel.startswith('sce/') and e.get('form') != 'place':
                    continue
                key = first_line(e.get('en') or e['jp'])
                if not key:
                    continue
                a = R1_BASE + k
                k += 1
                self.rows.append((e['id'], a))
                self.lines.setdefault(key, []).append(a)
                addr[e['id']] = a
        # place names (ops 0x80C / 0x804) by their text start in the built sce file: the banner is not drawn by R1
        self.places = {}                   # header bytes -> [(text start, address)]
        for rel, doc in docs.items():
            if rel.startswith('sce/'):
                i = int(doc['source'].split('/')[1])
                d = data[i]
                ps = [(e['start'], addr[e['id']]) for e in text.sce_slots(CODEC, d, f'{i:04d}')
                      if e['form'] == 'place' and e['id'] in addr]
                if ps:
                    self.places[bytes(d[:0x20])] = ps

    def write(self, path):
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            for i, a in self.rows:
                f.write(f'{i}\t{a:x}\n')


class Logger:
    """Exec hooks writing `TEXT <hex>` once per string to LOG."""

    def __init__(self, strings, log):
        self.s, self.seen = strings, set()
        os.makedirs(os.path.dirname(os.path.abspath(log)), exist_ok=True)
        self.f = open(log, 'a', encoding='utf-8')
        self.hdr = {}                      # loaded sce base -> its msgs entry (bases are reused: keyed with header)

    def emit(self, a):
        if a not in self.seen:
            self.seen.add(a)
            self.f.write(f'TEXT {a:x}\n')
            self.f.flush()

    def on_msg(self, s, r):
        th = s.r32(s.r32(warp.SCE_MGR) + 0x10)
        base, pc = s.r32(th + 0x18), s.r32(th + 0x28)
        hdr = s.mem(base, 0x20)
        m = self.s.msgs.get(bytes(hdr))
        if not m:
            return
        _, starts, spans = m
        for off in (r['a3'] - base, pc - base):    # a3 = the message op (text start - 8) on the calls seen
            j = bisect.bisect_right(starts, off + 12) - 1
            if j >= 0 and spans[j][0] - 12 <= off <= spans[j][1]:
                self.emit(spans[j][2])
                return

    def on_r1(self, s, r):
        b = s.mem(r['a0'], 0x6C)
        if struct.unpack_from('<f', b, 0x50)[0] != struct.unpack_from('<f', b, 0x58)[0]:
            return                         # not a line's first glyph
        ptr = struct.unpack_from('<I', b, 0x68)[0]
        for a in self.s.lines.get(norm(line_at(s, ptr)), ()):
            self.emit(a)

    def on_place(self, s, r):
        """Place-name op handlers (0x80C: text at the thread PC; 0x804: one word, then text): the entry whose text
        starts within 8 bytes after the PC."""
        th = r['a0']
        base, pc = s.r32(th + 0x18), s.r32(th + 0x28)
        for start, a in self.s.places.get(bytes(s.mem(base, 0x20)), ()):
            if 0 <= start - (pc - base) <= 8:
                self.emit(a)
                return

    def hooks(self):
        return [(MSG_OP, self.on_msg), (R1, self.on_r1), (PLACE_80C, self.on_place), (PLACE_804, self.on_place)]

    def close(self):
        self.f.close()


def line_at(s, ptr):
    """The line holding ptr (tools/debug/textprobe.py)."""
    raw = s.mem(ptr - 0x100, 0x200)
    vals = list(struct.unpack('<256H', raw))
    i = 128
    while i > 0 and (vals[i - 1] & 0x8000 or vals[i - 1] == 0):
        i -= 1
    j = 128
    while j < 256 and (vals[j] & 0x8000 or vals[j] == 0):
        j += 1
    return CODEC.decode([v for v in vals[i:j] if v])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['strings', 'scenes'])
    ap.add_argument('scenes', nargs='*')
    ap.add_argument('--iso', default=os.path.join(ROOT, 'build', 'hayate_np_en.iso'))
    ap.add_argument('--out', default=os.path.join(ROOT, 'work', 'qa', 'cover'))
    ap.add_argument('--jobs', type=int, default=4)
    ap.add_argument('--scenes', dest='scene_file', default=warp.SCENES,
                    help='scene list (default tools/debug/scenes.tsv; tools/debug/cover_scenes.tsv = list scrolls)')
    a = ap.parse_args(argv)
    st = Strings(a.iso)
    if a.cmd == 'strings':
        path = a.out if a.out.endswith('.tsv') else os.path.join(a.out, 'strings.tsv')
        st.write(path)
        print(f'{path}: {len(st.rows)} strings ({sum(len(m[2]) for m in st.msgs.values())} msg)')
        return 0
    st.write(os.path.join(a.out, 'strings.tsv'))
    scenes = warp.load_scenes(a.scene_file)
    names = a.scenes or list(scenes)
    import concurrent.futures as cf

    def one(name):
        d = os.path.join(a.out, 'scenes', name)
        if os.path.exists(os.path.join(d, 'log.txt')):
            os.remove(os.path.join(d, 'log.txt'))
        lg = Logger(st, os.path.join(d, 'log.txt'))
        try:
            return name, *warp.run_scene(a.iso, d, hooks=lg.hooks(), **warp.scene_args(name, scenes)), len(lg.seen)
        finally:
            lg.close()
    bad = 0
    with cf.ThreadPoolExecutor(a.jobs) as ex:
        for name, code, msg, n in ex.map(one, names):
            print(f'{name}\t{code}\t{n} strings\t{msg}', flush=True)
            bad += code != 0
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
