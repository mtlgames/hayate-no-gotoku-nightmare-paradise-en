"""text.py: every text slot in the game, its codec, and the script/ JSON (docs/re/text.md).

Glyph text is a stream of u16 LE codes: 0x8000|n = font cell n (tbl/cells.txt), 0x000F = line break. Layout pads
(0x0000) are not text: a line break always sits at byte offset 2 mod 4 (a 0 pad goes before it when needed) and a
slot ends 4-aligned (a trailing 0 pad). decode() drops them, encode_run() puts them back for the slot's offset.
Any other u16 decodes as [XXXX] (hex) and encodes back, so decode -> encode is byte-exact.

Sources:
  sce   data.lba 0072-0420 scripts. Message = 4-aligned `0000 0006 idx 0000` (idx 0,1,2.. per file, count in the
        header) + text up to the next instruction; an F3 op right before it carries voice and speaker. Place names:
        op 0x80C (text at +4) and op 0x804 (u32, text at +8).
  tab   sce-headed string tables (cmn.bin sub 5, data.lba PAC subs, 0050-0056 sub 0): `sce\\0`, 0x1000, u32 count,
        u32 0, u32 kind; count u32 offsets at 0x20; each string = codes, then u16 0x0001 at a 4-aligned offset.
  eboot UTF-8 strings in the decrypted EBOOT (work/elf/eboot.elf): system save/load dialogs, save-list titles.
        NUL-terminated, fixed slots (max = bytes before the next string).
  sfo   PSP_GAME/PARAM.SFO TITLE (the XMB title).

script/: sce/NNNN.json, tab/<table>.json (+ `copies`: identical tables elsewhere), eboot.json, sfo.json; entries
hold id, form (msg / place / str / utf8), speaker, voice, jp, en, max, notes. build.py inserts every non-empty en.

    python -X utf8 tools/text.py dump [--force]   script/*.json from the original (missing files only, else --force)
    python -X utf8 tools/text.py check            roundtrip + coverage on the original (also a test)
    python -X utf8 tools/text.py speakers         per F3 speaker id: lines and samples
"""
import collections
import hashlib
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import cells  # noqa: E402
import lba  # noqa: E402

SCRIPT = ROOT / "script"
ISO = ROOT / "rom" / "hayate_np.iso"
EBOOT = ROOT / "work" / "elf" / "eboot.elf"
NCELLS = 1797
BR, PAD, END = 0x000F, 0x0000, 0x0001
SCE_FILES = range(72, 421)
TOKEN = re.compile(r"\[([0-9A-F]{4})\]")
# EBOOT text ranges (file offsets in the plain ELF): dialog strings, save-list titles.
EBOOT_RANGES = [(0x12FA5C, 0x130CDC), (0x132520, 0x1326D0)]
JAPANESE = re.compile(r"[぀-ヿ一-鿿　-〿＀-￯]")
# F3 speaker id -> name, read from sample lines (tools/text.py speakers); "?" = a guess from speech style. The ids are
# actors: the same id plays a dream role (8 is also the castle villain, 16 every enemy grunt).
SPEAKERS = {0: "Hayate", 1: "Nagi", 2: "Maria", 3: "Hinagiku", 4: "Sakuya", 5: "Isumi", 6: "Ayumu",
            7: "Mikage?", 8: "Klaus?", 9: "Tama?", 10: "Wataru?", 11: "Saki?", 12: "Izumi?", 13: "Risa or Miki?",
            14: "Miki or Risa?", 15: "Yukiji?", 16: "(enemy)", 17: "(narrator/system)", 255: "(misc)"}


# ---- codec ----

class Jp(str):
    """Original Japanese text re-encoded next to English (an untranslated table entry): no English substitutions."""


class Codec:
    """JP cell table codec. lang="en" adds the English glyph cells (tools/engfont.py: ASCII and a few extras in
    free font cells) and draws typographic forms with ASCII (engfont.SUBST: … -> ...), so JP text still encodes to
    exactly its original codes."""

    def __init__(self, table=None, lang="jp"):
        self.dec = dict(table or cells.load())
        self.subst = {}
        if lang == "en":
            import engfont
            en = engfont.table()
            assert not set(en.values()) & set(self.dec.values()), "an English glyph shadows a JP reading"
            self.dec.update(en)
            self.subst = dict(engfont.SUBST)
        self.enc = {c: n for n, c in self.dec.items()}
        assert len(self.enc) == len(self.dec), "a reading is used twice"

    def is_text(self, v):
        return v == BR or (v & 0x8000 and (v & 0x7FFF) in self.dec)

    def decode(self, vals):
        out = []
        for v in vals:
            if v & 0x8000 and (v & 0x7FFF) in self.dec:
                out.append(self.dec[v & 0x7FFF])
            elif v == BR:
                out.append("\n")
            else:
                out.append(f"[{v:04X}]")
        return "".join(out)

    def codes(self, text):
        if self.subst and not isinstance(text, Jp):
            text = "".join(self.subst.get(ch, ch) for ch in text)
        out, i = [], 0
        while i < len(text):
            m = TOKEN.match(text, i)
            if m:
                out.append(int(m[1], 16))
                i = m.end()
                continue
            ch = text[i]
            if ch == "\n":
                out.append(BR)
            elif ch in self.enc:
                out.append(0x8000 | self.enc[ch])
            else:
                raise ValueError(f"no glyph for {ch!r} in {text!r}")
            i += 1
        return out


def encode_run(codec, text, pos, close=True):
    """Codes for `text` placed at byte offset `pos`, with the layout pads: every line break at 2 mod 4, and (close)
    padded to a 4-aligned end."""
    out = []
    for v in codec.codes(text):
        if v == BR and (pos + 2 * len(out)) % 4 == 0:
            out.append(PAD)
        out.append(v)
    if close and (pos + 2 * len(out)) % 4:
        out.append(PAD)
    return struct.pack("<%dH" % len(out), *out)


def u16(d, o):
    return struct.unpack_from("<H", d, o)[0]


def u32(d, o):
    return struct.unpack_from("<I", d, o)[0]


def scan_run(codec, d, p, stop=None):
    """End of the text run at p and its codes (pads dropped). A 0 is a pad when it sits at 0 mod 4 before a line
    break, or at 2 mod 4 closing the run. stop: a u16 that ends the run (string tables: 0x0001)."""
    vals, q = [], p
    while q + 2 <= len(d):
        v = u16(d, q)
        if v == stop and stop is not None:
            break
        if codec.is_text(v):
            vals.append(v)
            q += 2
        elif v == PAD and q % 4 == 0 and q + 4 <= len(d) and u16(d, q + 2) == BR:
            q += 2
        elif v == PAD and q % 4 == 2:
            q += 2
            break
        else:
            break
    return q, vals


# ---- sce scripts ----

def sce_slots(codec, d, name):
    """Text slots of one sce file in file order: dicts with id, form, start, end, jp (+ voice, speaker)."""
    assert d[:4] == b"sce\0", name
    count = u32(d, 0xC)
    out = []
    p = u32(d, 0x20)
    for idx in range(count):
        pat = struct.pack("<IHH", 0x00060000, idx, 0)
        q = d.find(pat, p)
        while q != -1 and q % 4:
            q = d.find(pat, q + 1)
        assert q != -1, (name, idx)
        end, vals = scan_run(codec, d, q + 8)
        e = {"id": f"{name}.{idx:03d}", "form": "msg", "start": q + 8, "end": end, "jp": codec.decode(vals)}
        if u16(d, q - 12) == 0x10 and u16(d, q - 10) == 0xF3:
            voice, spk = u32(d, q - 8), u32(d, q - 4)
            e["speaker"] = SPEAKERS.get(spk, spk)
            if voice != 0xFFFFFFFF:
                e["voice"] = voice
        out.append(e)
        p = end
    # an F3 op followed straight by text, with no message header (0073 at 0x79c0: not in the header's count)
    k = 0
    for o in range(u32(d, 0x20), len(d) - 14, 4):
        if u16(d, o) == 0x10 and u16(d, o + 2) == 0xF3 and codec.is_text(u16(d, o + 12)) and u16(d, o + 12) != BR:
            end, vals = scan_run(codec, d, o + 12)
            voice = u32(d, o + 4)
            e = {"id": f"{name}.h{k:02d}", "form": "msg", "start": o + 12, "end": end, "jp": codec.decode(vals),
                 "speaker": SPEAKERS.get(u32(d, o + 8), u32(d, o + 8)), "notes": "no message header (0000 0006 idx)"}
            if voice != 0xFFFFFFFF:
                e["voice"] = voice
            out.append(e)
            k += 1
    # place names: ops 0x80C / 0x804 (4-aligned `0010 op`)
    k = 0
    for o in range(u32(d, 0x20), len(d) - 8, 4):
        if u16(d, o) != 0x10 or u16(d, o + 2) not in (0x80C, 0x804):
            continue
        s = o + 4 if u16(d, o + 2) == 0x80C else o + 8
        if not codec.is_text(u16(d, s)):
            continue
        end, vals = scan_run(codec, d, s)
        out.append({"id": f"{name}.n{k:02d}", "form": "place", "start": s, "end": end, "jp": codec.decode(vals)})
        k += 1
    out.sort(key=lambda e: e["start"])
    return out


def sce_rebuild(codec, d, name, texts):
    """New sce bytes. Text slots shift freely: the bytecode holds no byte offsets (docs/re/text.md), but the header's
    entry list (u32 count at +8, offsets at +0x20, each 2 below its entry's instruction) does: each is moved by the
    growth of the text before its instruction."""
    slots = sce_slots(codec, d, name)
    out, p = bytearray(), 0
    moves = []                                  # (old end of a slot, new end): positions after it shift
    for e in slots:
        out += d[p:e["start"]]
        t = texts.get(e["id"])
        if t is not None and e["form"] == "place" and not t.endswith("\n"):
            t += "\n"       # a place name ends with its line break: the banner draws on past it (torture test)
        out += encode_run(codec, t, len(out)) if t is not None else d[e["start"]:e["end"]]
        p = e["end"]
        moves.append((p, len(out)))
    out += d[p:]

    def shift(pos):
        new = pos
        for old_end, new_end in moves:
            if old_end <= pos:
                new = pos - old_end + new_end
        return new
    for k in range(u32(d, 8)):
        v = u32(d, 0x20 + 4 * k)
        if 0x20 + 4 * u32(d, 8) <= v < len(d):
            struct.pack_into("<I", out, 0x20 + 4 * k, shift(v + 2) - 2)
    return bytes(out)


# ---- string tables ----

def is_table(b):
    """A string table, not a script: header with u32 0 at 0xC, first offset past the table, no opcode there."""
    if len(b) < 0x30 or b[:4] != b"sce\0" or u32(b, 4) != 0x1000 or u32(b, 0xC) != 0:
        return False
    n, first = u32(b, 8), u32(b, 0x20)
    return 0 < n and 0x20 + 4 * n <= first < len(b) and u16(b, first) != 0x10


def tab_strings(codec, b):
    """[(offset, end, codes)] per table entry (end = offset of its 0x0001)."""
    n = u32(b, 8)
    offs = struct.unpack_from("<%dI" % n, b, 0x20)
    out = []
    for o in offs:
        end, vals = scan_run(codec, b, o, stop=END)
        out.append((o, end, vals))
    return out


def tab_rebuild(codec, b, texts):
    """texts: list of strings (one per entry) -> new table bytes. Strings are laid out in entry order from the first
    one's offset, each closed by 0x0001 at a 4-aligned offset; the table is zero-padded to 16 like the originals."""
    n = u32(b, 8)
    offs = struct.unpack_from("<%dI" % n, b, 0x20)
    assert list(offs) == sorted(set(offs)), "offsets not increasing"
    out = bytearray(b[:offs[0]])
    new = []
    for t in texts:
        new.append(len(out))
        out += encode_run(codec, t, len(out))
        out += struct.pack("<H", END)
    out += b"\0" * (-len(out) % 16)
    struct.pack_into("<%dI" % n, out, 0x20, *new)
    return bytes(out)


def tables(cmn, archives):
    """[(key, bytes)] every string table: cmn-5, data/NNNN/K (PAC sub K, or '-' for a whole file)."""
    out = [("cmn/5", lba.pac_split(cmn)[5])]
    for i, f in enumerate(archives["data"]):
        if is_table(f):
            out.append((f"data/{i:04d}/-", f))
            continue
        if f[:3] in (b"TTH", b"RIF", b"sce"):
            continue
        subs = lba.pac_split(f) or []
        for k, s in enumerate(subs):
            if is_table(s):
                out.append((f"data/{i:04d}/{k}", s))
    return out


def tab_id(key):
    a, *rest = key.split("/")
    return ("cmn" if a == "cmn" else "d") + "-".join(rest)


# ---- data PACs inside data.lba ----

def data_pac_join(orig, subs):
    """Inverse of lba.pac_split for a data.lba PAC whose subs changed: keep the header size, pad each sub to the
    alignment all its original offsets share, keep the original tail after the last sub."""
    n = u32(orig, 0)
    offs = struct.unpack_from("<%dI" % (n + 1), orig, 4)
    align = 0x800
    while any(o % align for o in offs[:-1]):
        align //= 2
    head = bytearray(orig[:offs[0]])
    body = bytearray()
    new = [offs[0]]
    for k, s in enumerate(subs):
        body += s
        if k < n - 1:
            body += b"\0" * (-(offs[0] + len(body)) % align)
        new.append(offs[0] + len(body))
    struct.pack_into("<%dI" % (n + 1), head, 4, *new)
    return bytes(head + body + orig[offs[-1]:])


# ---- EBOOT ----

def eboot_slots(elf):
    """[(offset, slot bytes incl. NUL padding, text)] for the UTF-8 strings with Japanese in EBOOT_RANGES (the ASCII
    ones there are debug and device names: data)."""
    out = []
    for lo, hi in EBOOT_RANGES:
        for m in re.finditer(rb"[^\x00]+", elf[lo:hi]):
            s = m.group()
            t = s.decode("utf-8")
            if not JAPANESE.search(t):
                continue
            o = lo + m.start()
            end = o + len(s)
            while end < hi and elf[end] == 0:
                end += 1
            out.append((o, end - o, t))
    return out


# ---- reading the original ----

def original():
    """(cmn bytes, {archive: [files]}) read straight from rom/hayate_np.iso."""
    if str(ROOT) not in sys.path:
        sys.path.append(str(ROOT))
    import build
    read = build.reader(ISO)
    return read("cmn.bin"), lba.files(read=read, names=["data"])


def iso_file(path, iso=ISO):
    """Bytes of one file in the image, e.g. PSP_GAME/PARAM.SFO."""
    import iso9660
    with open(iso, "rb") as f:
        for p, sector, ln, _ in iso9660.listing(f):
            if p.lstrip("/") == path:
                f.seek(sector * 2048)
                return f.read(ln)
    raise KeyError(path)


def extract(cmn, archives, codec, elf=None, sfo=None):
    """{script file relative path: doc} for everything."""
    docs = {}
    data = archives["data"]
    for i in SCE_FILES:
        name = f"{i:04d}"
        slots = sce_slots(codec, data[i], name)
        docs[f"sce/{name}.json"] = {"source": f"data/{name}", "entries": [
            {k: e[k] for k in ("id", "form", "speaker", "voice") if k in e} | {"jp": e["jp"], "en": ""}
            | ({"notes": e["notes"]} if "notes" in e else {})
            for e in slots]}
    seen = {}
    for key, b in tables(cmn, archives):
        h = hashlib.sha1(b).hexdigest()
        if h in seen:
            docs[seen[h]]["copies"].append(key)
            continue
        tid = tab_id(key)
        path = f"tab/{tid}.json"
        seen[h] = path
        docs[path] = {"source": key, "copies": [], "entries": [
            {"id": f"{tid}.{n:03d}", "form": "str", "jp": codec.decode(v), "en": ""}
            for n, (_, _, v) in enumerate(tab_strings(codec, b))]}
    if elf is not None:
        docs["eboot.json"] = {"source": "EBOOT.BIN (plain ELF)", "entries": [
            {"id": f"eboot.{o:06x}", "form": "utf8", "max": n - 1, "jp": t, "en": ""}
            for o, n, t in eboot_slots(elf)]}
    if sfo is not None:
        import sfo as sfolib
        _, _, maxlen, _, title = sfolib.read(sfo)["TITLE"]
        docs["sfo.json"] = {"source": "PSP_GAME/PARAM.SFO", "entries": [
            {"id": "sfo.TITLE", "form": "utf8", "max": maxlen - 1, "jp": title, "en": "",
             "notes": "XMB game title (firmware font)"}]}
    return docs


def load_docs(root=SCRIPT):
    """{relative path: doc} for every script JSON."""
    return {p.relative_to(root).as_posix(): json.loads(p.read_text(encoding="utf-8"))
            for p in sorted(root.rglob("*.json"))}


def eboot_patch(elf, entries, orig=None, put=None, spill=None):
    """elf with each (id, text) written into its NUL slot. A text that outgrows its slot goes to
    spill(out, orig, slot offset, slot bytes, data, id) when given (tools/eboot.py: the string room), else
    ValueError. put(out, off, data, id, orig) does each write (default: plain). orig: the clean original ELF (its slots
    are the ids; default elf)."""
    orig = elf if orig is None else orig
    out = bytearray(elf)
    put = put or (lambda buf, off, data, by, _orig: buf.__setitem__(slice(off, off + len(data)), data))
    slots = {f"eboot.{o:06x}": (o, n) for o, n, _ in eboot_slots(orig)}
    for eid, t in entries:
        o, n = slots[eid]
        b = t.encode("utf-8")
        if len(b) >= n:
            if spill is None:
                raise ValueError(f"{eid}: {len(b)} bytes, slot holds {n - 1}")
            spill(out, orig, o, n, b, eid)
            continue
        put(out, o, b + b"\0" * (n - len(b)), eid, orig)
    return bytes(out)


def apply(cmn, archives, docs, pick, codec=None, elf=None):
    """Write text into the unpacked data. pick(entry) -> text, or None to keep the entry's original bytes.
    archives["data"] is edited in place. Returns (cmn bytes, names of changed archives plus "cmn" when cmn.bin's own
    text changed, elf bytes or None)."""
    codec = codec or Codec()
    data = archives["data"]
    changed = set()
    cmn_subs = lba.pac_split(cmn)
    cmn_changed = False
    for rel, doc in docs.items():
        texts = {e["id"]: t for e in doc["entries"] if (t := pick(e)) is not None}
        if not texts:
            continue
        if rel.startswith("sce/"):
            i = int(doc["source"].split("/")[1])
            new = sce_rebuild(codec, data[i], f"{i:04d}", texts)
            if new != data[i]:
                data[i] = new
                changed.add("data")
        elif rel.startswith("tab/"):
            strings = [texts.get(e["id"], Jp(e["jp"])) for e in doc["entries"]]
            for key in [doc["source"]] + doc["copies"]:
                arch, *rest = key.split("/")
                if arch == "cmn":
                    k = int(rest[0])
                    cmn_subs[k] = tab_rebuild(codec, cmn_subs[k], strings)
                    cmn_changed = True
                    continue
                i, k = int(rest[0]), rest[1]
                f = data[i]
                if k == "-":
                    new = tab_rebuild(codec, f, strings)
                else:
                    subs = lba.pac_split(f)
                    subs[int(k)] = tab_rebuild(codec, subs[int(k)], strings)
                    new = data_pac_join(f, subs)
                if new != f:
                    data[i] = new
                    changed.add("data")
        elif rel == "eboot.json" and elf is not None:
            elf = eboot_patch(elf, texts.items())
    if cmn_changed:
        new = lba.pac_join(cmn_subs)
        if lba.pac_split(new) != lba.pac_split(cmn):
            cmn = new
            changed.add("cmn")
    return cmn, changed, elf


def dump(force=False):
    codec = Codec()
    cmn, archives = original()
    elf = EBOOT.read_bytes() if EBOOT.is_file() else None
    if elf is None:
        print("no", EBOOT, "(see docs/skill-gotchas.md): eboot.json skipped")
    wrote = kept = 0
    for rel, doc in extract(cmn, archives, codec, elf, iso_file("PSP_GAME/PARAM.SFO")).items():
        path = SCRIPT / rel
        if path.exists() and not force:
            kept += 1
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        wrote += 1
    print(f"wrote {wrote}, kept {kept} existing (use --force to overwrite)")


# ---- checks (tests/test_text.py runs these) ----

def check_roundtrip(cmn, archives, codec):
    """Problems: every sce file and table rebuilt from its own decoded text must equal the original."""
    bad = []
    data = archives["data"]
    for i in SCE_FILES:
        name = f"{i:04d}"
        d = data[i]
        slots = sce_slots(codec, d, name)
        if sce_rebuild(codec, d, name, {e["id"]: e["jp"] for e in slots}) != d:
            bad.append(f"sce {name}: rebuild differs")
        for e in slots:
            if encode_run(codec, e["jp"], e["start"]) != d[e["start"]:e["end"]]:
                bad.append(f"sce {e['id']}: encode differs")
    for key, b in tables(cmn, archives):
        if tab_rebuild(codec, b, [codec.decode(v) for _, _, v in tab_strings(codec, b)]) != b:
            bad.append(f"tab {key}: rebuild differs")
    return bad


def text_runs(codec, b, start=0, minlen=1):
    """[(offset, end)] of glyph-code runs (cells only, at least one non-blank) from `start`, any alignment."""
    out, n, q = [], len(b) // 2, start // 2
    vals = struct.unpack_from("<%dH" % n, b)
    while q < n:
        if vals[q] & 0x8000 and (vals[q] & 0x7FFF) < NCELLS:
            r = q
            while r < n and (vals[r] == BR or (vals[r] & 0x8000 and (vals[r] & 0x7FFF) < NCELLS)):
                r += 1
            if r - q >= minlen and any(v & 0x7FFF for v in vals[q:r] if v != BR):
                out.append((2 * q, 2 * r))
            q = r
        else:
            q += 1
    return out


def check_coverage(cmn, archives, codec, minlen=2):
    """Problems: glyph-code runs (>= minlen codes) not inside an extracted slot, in every sce file, every PAC sub /
    file of data.lba and cmn.bin that is not a texture or sound. Explained non-text is listed in NOT_TEXT."""
    bad = []
    data = archives["data"]
    covered = collections.defaultdict(list)
    for i in SCE_FILES:
        covered[f"data/{i:04d}/-"] = [(e["start"], e["end"]) for e in sce_slots(codec, data[i], f"{i:04d}")]
    tabs = dict(tables(cmn, archives))
    for key, b in tabs.items():
        covered[key] = [(o, e) for o, e, _ in tab_strings(codec, b)]

    def check(key, b, start=0):
        spans = sorted(covered.get(key, []))
        for o, e in text_runs(codec, b, start, minlen):
            if not any(s <= o and e <= t + 2 for s, t in spans) and not not_text(key, o):
                bad.append(f"{key} {o:#x} {codec.decode(struct.unpack_from('<%dH' % ((e - o) // 2), b, o))[:30]}")

    pieces = [("cmn", -1, cmn)] + [("data", i, f) for i, f in enumerate(data)]
    for arch, i, f in pieces:
        if f[:3] in (b"TTH", b"RIF"):
            continue
        base = "cmn" if arch == "cmn" else f"data/{i:04d}"
        if f[:3] == b"sce" and not is_table(f):
            check(f"{base}/-", f, 0x20)
            continue
        subs = lba.pac_split(f)
        if subs:
            for k, s in enumerate(subs):
                if s[:3] != b"TTH" and (arch != "cmn" or k >= 4):
                    check(f"{base}/{k}", s)
        else:
            check(f"{base}/-", f)
    return bad


# Glyph-code-looking runs that are not text, with the reason (key, offset).
NOT_TEXT = {}


def not_text(key, off):
    return (key, off) in NOT_TEXT


def speakers():
    codec = Codec()
    _, archives = original()
    by = collections.defaultdict(list)
    for i in SCE_FILES:
        for e in sce_slots(codec, archives["data"][i], f"{i:04d}"):
            if e["form"] == "msg":
                by[e.get("speaker")].append(e["jp"].replace("\n", ""))
    for s in sorted(by, key=lambda s: (s is None, str(s))):
        lines = by[s]
        print(f"{s}: {len(lines)} | " + " | ".join(x[:24] for x in lines[:: max(1, len(lines) // 6)][:6]))


def main(argv):
    if argv[:1] == ["dump"]:
        dump("--force" in argv)
    elif argv[:1] == ["check"]:
        codec = Codec()
        cmn, archives = original()
        bad = check_roundtrip(cmn, archives, codec) + check_coverage(cmn, archives, codec)
        print("\n".join(bad[:100]))
        print("check:", f"{len(bad)} problems" if bad else "ok")
        return 1 if bad else 0
    elif argv[:1] == ["speakers"]:
        speakers()
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
