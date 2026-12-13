"""tools/debug/scenes.tsv stays well-formed: every row has every column, known setup and proof tokens, routes in
emu.py syntax. No emulator or ROM needed (the regen itself is tools/debug/regen.py)."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCENES = ROOT / 'tools' / 'debug' / 'scenes.tsv'
COLS = ['name', 'setup', 'route', 'frames', 'mash', 'proof', 'note']
BUTTONS = {'cross', 'circle', 'square', 'triangle', 'start', 'select', 'up', 'down', 'left', 'right',
           'ltrigger', 'rtrigger'}


def rows():
    lines = SCENES.read_text(encoding='utf-8').splitlines()
    assert lines[0].split('\t') == COLS, lines[0]
    for n, ln in enumerate(lines[1:], 2):
        if ln.strip() and not ln.startswith('#'):
            yield n, ln.split('\t')


class ScenesTsv(unittest.TestCase):
    def test_columns(self):
        names = set()
        for n, f in rows():
            self.assertEqual(len(f), len(COLS), f'line {n}: {f}')
            self.assertNotIn(f[0], names, f'line {n}: duplicate {f[0]}')
            names.add(f[0])
            int(f[3]); int(f[4])

    def test_setup_tokens(self):
        for n, f in rows():
            for t in f[1].split(','):
                ok = (t in ('title', 'extras', 'items', 'booksel', 'fast')
                      or re.fullmatch(r'sce:\d+', t) and 72 <= int(t[4:]) <= 420
                      or re.fullmatch(r'(pc|pclate):[0-9a-f]+', t) or re.fullmatch(r'book:[0-6]', t)
                      or re.fullmatch(r'jumplate:\d+:\d+', t) or re.fullmatch(r'premash:\d+', t)
                      or re.fullmatch(r'books:[0-9a-f]{1,6}', t))
                self.assertTrue(ok, f'line {n}: setup token {t!r}')

    def test_proof_tokens(self):
        for n, f in rows():
            for t in filter(None, f[5].split(',')):
                self.assertTrue(re.fullmatch(r'label:[ -~]{3,15}|book:[0-6]|sce', t), f'line {n}: proof {t!r}')

    def test_routes(self):
        for n, f in rows():
            if f[2] == '-': continue
            for part in f[2].split('|'):
                for step in filter(None, (s.strip() for s in part.split(';'))):
                    m = re.fullmatch(r'(\d+) (\S+)', step)
                    self.assertTrue(m, f'line {n}: step {step!r}')
                    keys = set() if m.group(2) == '-' else set(m.group(2).split('+'))
                    self.assertLessEqual(keys, BUTTONS, f'line {n}: step {step!r}')


if __name__ == '__main__':
    unittest.main()
