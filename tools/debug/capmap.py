"""capmap.py: R1 glyph-capacity map from textprobe output: one line per pool-builder call site (the jal), its glyph
count, and the text objects it built (first id of the line, x, y, scene).

    python -X utf8 tools/debug/capmap.py [work/qa/probe]
"""
import collections
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main(argv):
    base = argv[0] if argv else os.path.join(ROOT, 'work', 'qa', 'probe')
    sites = collections.defaultdict(dict)
    for sc in sorted(os.listdir(base)):
        p = os.path.join(base, sc, 'objects.tsv')
        if not os.path.isfile(p):
            continue
        lines = open(p, encoding='utf-8').read().splitlines()
        cols = lines[0].split('\t')
        if 'site' not in cols:
            continue
        for ln in lines[1:]:
            r = dict(zip(cols, ln.split('\t')))
            if r['renderer'] != 'R1':
                continue
            text = r['line'].strip('　 ').split(' ')[0]
            key = (r['site'], r['glyphs'])
            sites[key].setdefault(text, f"({float(r['x0']):.0f},{float(r['y']):.0f}) {sc}")
    for (site, n), objs in sorted(sites.items()):
        print(f'{site} glyphs={n}: ' + '; '.join(f'{t} {w}' for t, w in objs.items()))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
