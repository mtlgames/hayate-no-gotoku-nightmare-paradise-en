"""marker.py: marker text for the phase 5 marker build (`build.py --marker`).

Every entry becomes `<id> The quick brown fox...`, one English line per JP line, each filled to the JP line's pixel
width (18 px a JP cell; English widths from engfont), so the marker build pages and wraps like the original and every
box shows which entry it draws. Full-width spaces stay (menus align with them). `--stress` fills each line to
`factor` x the JP width instead, to find where a box clips or wraps.
"""
FILL = "The quick brown fox jumps over the lazy dog. "
JP_CELL = 18


def _fill(prefix, px, widths, enc):
    out, w = prefix, sum(widths[enc[c]] for c in prefix)
    i = 0
    while True:
        c = FILL[i % len(FILL)]
        cw = widths[enc[c]]
        if w + cw > px:
            break
        out += c
        w += cw
        i += 1
    return out.rstrip()


def pick_factory(widths, enc, factor=1.0):
    """-> pick(entry) for text.apply. widths: {cell: px}; enc: char -> cell (English codec)."""
    def pick(e):
        jp = e["jp"]
        if not jp.strip("\n　"):
            return None
        short = e["id"].replace("cmn5.", "c").lstrip("0") or "0"
        lines = jp.split("\n")
        out, first = [], True
        for ln in lines:
            body = ln.strip("　")
            if not body:
                out.append(ln)
                continue
            lead = ln[:len(ln) - len(ln.lstrip("　"))]
            tail = ln[len(ln.rstrip("　")):]
            px = int(len(body) * JP_CELL * factor)
            out.append(lead + _fill(f"{short} " if first else "", px, widths, enc) + tail)
            first = False
        return "\n".join(out)
    return pick
