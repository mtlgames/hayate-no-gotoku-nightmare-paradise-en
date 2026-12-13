"""eboot.py: code patches to the plain EBOOT ELF (work/elf/eboot.elf), notes in docs/re/vwf.md.

The module is relocatable but always loads at BASE (hle.module.list, every boot; standard for a game EBOOT), so the
patches use absolute addresses with no relocation of their own.

Code cave: the last CAVE_SIZE bytes of .eh_frame (C++ unwind tables, read only when an exception is thrown). The
frame list is cut with a zero terminator at a record boundary and the relocations aimed into the cut part are set to
R_MIPS_NONE, so the loader leaves the cave alone.

VWF: every glyph is its own sprite; the text objects advance the pen by a fixed pitch (16-18 px) times a scale. Each
hook replaces the pitch with WIDTH[cell] when that is not 0 (English cells; JP cells are 0 and keep the pitch), WIDTH a
byte per font cell at the cave start.
  - message / string renderer 0x08850CC0: pen x (+0x50) += pitch (+0x44) * scale (+0x6C), at 0x08850E94; the glyph
    is at *(+0x68).
  - second text object 0x088C3xxx: x (+0x15C) += pitch (+0x180) * scale (+0x174), at 0x088C331C; the glyph's sprite
    is at (sp) and keeps the cell at +0x284 (set by 0x0881F154).

Strings (phase 7): text.eboot_patch writes each UTF-8 string into its NUL slot through put(); a string longer than its
slot goes to the string room at the cave's end (STR_ROOM bytes) by spill(), which repoints every R_MIPS_32 word that
held the slot's address and fails if code reaches the slot any other way (a LO16 immediate). The vacated slot is zeroed.

Every byte the build changes goes through put(), which logs (file offset, original bytes, new bytes, writer) in WRITES;
tools/romcheck.py hands the log to romdiff.check against the original ELF.

The shipped EBOOT.BIN is a `~PSP` encrypted ELF: load() decrypts the dump's copy (pyeboot; the same bytes as PPSSPP's
dump work/elf/eboot.elf without its 340 trailing bytes) and sign() re-encrypts the patched ELF (tag D91605F0, as
sign_np does). A PSP or Vita boots only the signed file.

    python -X utf8 tools/eboot.py check      # assemble the patches against the original ELF, print the cave map
"""
import os
import struct
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ELF = ROOT / "work" / "elf" / "eboot.elf"
BASE = 0x08804000
SEG0_OFF = 0xC0          # file offset of segment 0 (vaddr 0)
NCELLS = 3 * 784
SPACE = 1797             # the English space cell: tools/engfont.py FIRST (its CHARS start at ' ')
CAVE_SIZE = 0x1000
STR_ROOM = 0x100         # the cave's last bytes: strings that outgrew their slot (spill)
ISO = ROOT / "rom" / "hayate_np.iso"
EBOOT_PATH = "PSP_GAME/SYSDIR/EBOOT.BIN"
POOL = int(os.environ.get("HNP_POOL", 160))   # dialogue window glyph sprites (JP: 96; a 3-line English page ~130)
REL_TYPE = 0x700000A0
SCE_ARENA = 0x20000      # script arena bytes (JP 0x10000); build checks every sce file + 0x44 fits
# R1 text object glyph capacities, by the jal to 0x08852690 that builds the object (textprobe.py logs site + count;
# docs/re/vwf.md has the field each one is). 672 heap bytes per glyph: retest heavy screens after a raise.
# Tickers (help bars that scroll sideways) come from the wrapper 0x088967EC(obj, count), which builds two copies of the
# object (the scroll wraps around): one by jal at 0x08896810, one by tail call. Its callers pass the count as an
# immediate; raising it there raises both copies of that bar only (raising 0x08896810 for all hung the extras: heap).
TICKERS = {
    0x088A05AC: 128,  # pause help bar = item / keyword description (JP up to 55 chars): 64
    0x088772A0: 96,   # title help (d0003-8): 64
    0x08877038: 96,   # title help, second one: 64
    0x08868E20: 96,   # extras / options help: 64
    0x08861A50: 96,   # anime help (d0061-9, delay slot): 64
}
CAPS_OFF = set(os.environ.get("HNP_CAPS_OFF", "").lower().split(","))   # bisect: sites (hex) left as is, or all
CAPS = {
    0x0885E074: 40,   # button bar (cmn5 c001-c004) in extras: 12
    0x088A05C0: 40,   # button bar in the pause screens: 12
    0x08868E38: 40,   # button bar (cmn5 c001) in the CG gallery: 12 (lost "Back")
    0x088619C0: 40,   # button bar (cmn5 c001) in the animation gallery: 16 ("Bac")
    0x08861A14: 24,   # anime: キャラ変更 button label (d0061-10): 20
    0x08861ACC: 24,   # anime list rows (d0061-2..8): 10
    0x08861B14: 24,   # anime: character name label (d0061-2..8 .000): 7
    0x08869FF0: 32,   # sound: header labels (d0058-3/10/11): 10, 20, 30
    0x0886CD10: 48,   # sound: button bar (d0058-13): 30
    0x0886CE10: 32,   # sound: voice / BGM list rows (d0058-3..10): 10, 20 .. 60 by row
    0x08872364: 48,   # story extras: button bar (d0059-3): 30
    0x088894F8: 32,   # book select rows (cmn5 c010-c015): 10
    0x08897F0C: 32,   # item list rows (d005N-0 item names): 12
    0x08898198: 32,   # keyword list rows (d005N-0 keyword names): 12
    0x0889CFD0: 24,   # pause menu rows (d0022-8 0-8): 12
    0x088AA4B0: 32,   # options labels (d0043-3 0-6): 15
    0x088AA504: 10,   # options values, left (d0043-3 16-24): 3
    0x088AA52C: 10,   # options values, middle: 3
    0x088AA554: 10,   # options values, right: 3
    0x0885E084: 96,   # extras help (d0057-3, d0058-12, d0061-9, d0062-2): 64
    0x088723F4: 96,   # story extras title (d0059-5): 64
    0x0889E898: 32,   # place-name banner (sce place entries; one-glyph drawer 0x088516AC): 11
    0x088C2EA4: 32,   # the other 0x088516AC object (11): to identify
    # FA answer panel (cSceFAInput, triangle in an FA battle): item / keyword name, and its description in a box that
    # wraps by itself at 160 px (word wrap hook below), 4 lines. 0x088957D0/E4: the same pair in 0x08895630, which
    # nothing calls (dead code).
    0x08895AB0: 32, 0x08895AC4: 96,   # 15, 40
    0x088957D0: 32, 0x088957E4: 96,   # 15, 40
    # item / keyword obtained banner (0x088987E8; built in every scene, so these stay on the heap): title cmn5 005/006
    # and the item / keyword name (the item tables; cmn5 007 is not used there)
    0x088986C8: 24, 0x088986D8: 32,   # 9, 17
    0x0887CFA0: 32,   # room select (square in the real world): current room name, cmn5 016-023: 7
}


def _pyeboot(fn, data, *args):
    import pyeboot
    with tempfile.TemporaryDirectory() as d:
        src, dst = os.path.join(d, "in.bin"), os.path.join(d, "out.bin")
        with open(src, "wb") as f:
            f.write(data)
        # pyeboot prints progress ("Initializing KIRK engine...") from C: silence fd 1, keep the check output quiet
        sys.stdout.flush()
        saved = os.dup(1)
        try:
            with open(os.devnull, "w") as null:
                os.dup2(null.fileno(), 1)
                fn(src, dst, *args)
        finally:
            os.dup2(saved, 1)
            os.close(saved)
        with open(dst, "rb") as f:
            return f.read()


def decrypt(signed):
    import pyeboot
    return _pyeboot(pyeboot.decrypt, signed)


def sign(elf):
    """Plain ELF -> `~PSP` EBOOT.BIN; checked by decrypting it back."""
    import pyeboot
    out = _pyeboot(pyeboot.sign, elf, "1")
    if out[:4] != b"~PSP" or decrypt(out) != bytes(elf):
        raise RuntimeError("pyeboot.sign: not a ~PSP file that decrypts back to the ELF")
    return out


def load(iso=ISO):
    """The original plain ELF, decrypted from the dump's EBOOT.BIN."""
    import iso9660
    with open(iso, "rb") as f:
        sector, ln = {p.lstrip("/"): (s, n) for p, s, n, _ in iso9660.listing(f)}[EBOOT_PATH]
        f.seek(sector * 2048)
        signed = f.read(ln)
    return decrypt(signed)


WRITES = []      # (file offset, original bytes, new bytes, writer): every change the build makes to the ELF


def put(elf, off, data, by, orig):
    """elf[off:] = data, logged with orig's bytes there (orig: the clean original ELF, never the work buffer)."""
    data = bytes(data)
    WRITES.append((off, bytes(orig[off:off + len(data)]), data, by))
    elf[off:off + len(data)] = data


def writes_text():
    return "".join(f"{o:X} {a.hex()} {b.hex()} {by}\n" for o, a, b, by in WRITES)


def seg_vaddrs(elf):
    phoff, = struct.unpack_from("<I", elf, 0x1C)
    n, = struct.unpack_from("<H", elf, 0x2C)
    return [struct.unpack_from("<8I", elf, phoff + 32 * k)[2] for k in range(n)]


def pointer_words(elf, vaddr):
    """File offsets of the R_MIPS_32 words that hold vaddr (relative to segment 0). Fails if a LO16 immediate
    reaches it too (code that builds the address would bypass a repointed word)."""
    segs = seg_vaddrs(elf)
    out = []
    lo = hi_lo(vaddr)[1] & 0xFFFF
    for _, r_off, info in relocs(elf):
        t, ofs_base, addr_base = info & 0xFF, info >> 8 & 0xFF, info >> 16 & 0xFF
        at = SEG0_OFF + segs[ofs_base] + r_off
        w, = struct.unpack_from("<I", elf, at)
        if t == 2 and addr_base == 0 and w == vaddr:
            out.append(at)
        # any LO16 user (addiu/ori, or a load/store such as lbu rt, %lo(slot)(rt)) would bypass the repointed word
        assert not (t == 6 and addr_base == 0 and w & 0xFFFF == lo), \
            f"code at {at:#x} builds {vaddr:#x} with a lo16 immediate: cannot spill"
    return out


# Dialogue window (R3) line start x, from screen centre: the constructor loads -165.0 (.rodata 0x0893A4FC, read only
# there) into window+0x164 at 0x088C45BC. English lines reached the moon ornament at the box's right end (visual QA
# round 1), so the load points at the pool's -175.0 (0x0893A1D8, same lui): x0 75 -> 65; the left swirl ends ~x 55.
MSG_X0_SITE = 0x088C45BC
MSG_X0 = ("lwc1 $f3, 0x64fc($v0)", "lwc1 $f3, 0x61d8($v0)")

# Book select (booksel): the six "Enter X's Dream" rows start at x -65.0 from centre (.rodata 0x08939F2C, shared), a
# left-aligned list the JP centred on screen (ink 167-310). English rows are ~50 px wider (ink to 359): the row x load
# at 0x08889540 points at .rodata's -90.0 (0x089391D0) instead, so the block centres again. ELF words hold the
# offsets before relocation (RAM = 0x08934000 + lo16, as MSG_X0): 0x5f2c -> 0x51d0.
BOOKSEL_X_SITE = 0x08889540
BOOKSEL_X = ("lwc1 $f12, 0x5f2c($s5)", "lwc1 $f12, 0x51d0($s5)")

# Dialogue reveal speed: R3 (0x088C30DC) gets the frames to wait after each glyph from 0x088B4900(window+4, speed):
# Slow 6, Mid 3, Fast 0 (system data +0x18; R3 turns Fast into Mid while window state 7, the FA debate, is on). English
# runs ~2x the JP glyph count, so FA lines (which advance on their own) typed late and stayed whole only a few frames
# (visual QA round 4: 0211-0214, 0413, 0415). Halved: Slow 3, Mid 1, the JP reading pace again.
TYPE_DELAY = [(0x088B4918, "addiu $v0, $zero, 6", "addiu $v0, $zero, 3"),     # Slow
              (0x088B492C, "addiu $v0, $zero, 3", "addiu $v0, $zero, 1")]     # Mid (and Fast in FA debates)


# Instruction words the build may rewrite, by runtime address. Written out here on purpose, apart from patch(): romcheck
# checks every logged write against allowed_ranges(), so a write at a wrong address fails even when its original bytes
# match. A new hook or word patch goes in both places.
CODE_SITES = [
    0x08850E94, 0x088C331C, 0x088517A8,          # VWF hooks (j to the cave)
    0x08850D7C,                                  # R1 word-wrap hook
    0x088526A0,                                  # R1 glyph capacity (CAPS) hook
    0x088C448C, 0x088C4508, 0x088C4590,          # dialogue glyph pool: count, bitmap, drawn list
    0x088C44B4, 0x088C44CC,                      # dialogue glyph pool: alloc / memset jal to a trampoline
    0x088A43EC, 0x088A43F8,                      # script arena size, capacity
    0x088AA5A4, 0x088AA608, 0x088AA65C,          # options: the volume rows' "Low" x (OPT_LOW_SITES)
    MSG_X0_SITE,                                 # dialogue window line start x (MSG_X0)
    BOOKSEL_X_SITE,                              # book select rows' x (BOOKSEL_X)
    0x088B4918, 0x088B492C,                      # dialogue reveal delay per glyph (TYPE_DELAY)
]
OPT_LOW_SITES = (0x088AA5A4, 0x088AA608, 0x088AA65C)
OPT_LOW_X = 0x089398B8   # .rodata float -10.0


# Save-data icons: 144x80 PNGs in .rodata that the game hands to the save utility (the Japanese logo; seen in the
# PPSSPP save dialog). File offset -> (PNG length, file offsets of the `li a2, LENGTH` words that pass it, grey). The
# address is built by lui/addiu, so the English PNG goes in place, no longer than the JP one, and the li words get its
# length. 0x148B40 (480x272 save background) is art without text: left alone.
SAVE_ICONS = {0x13A600: (0x31F1, (0x527A0, 0x5288C), True),
              0x13D800: (0x6802, (0x52844,), False),
              0x144040: (0x4ADF, (0x52804,), False)}
LI_A2 = 0x24060000       # addiu a2, zero, imm


def save_icons(elf, orig, make):
    """Write the English save icons: make(jp_png, grey, limit) -> PNG bytes (logo.save_icon). -> the ELF (bytes)."""
    elf = bytearray(elf)
    for off, (n, lis, grey) in SAVE_ICONS.items():
        jp = bytes(orig[off:off + n])
        assert jp.startswith(b"\x89PNG\r\n\x1a\n") and jp.endswith(b"IEND\xaeB`\x82"), f"save icon {off:#x} moved"
        png = make(jp, grey, n)
        assert len(png) <= n
        put(elf, off, png + bytes(n - len(png)), "save_icon", orig)
        for at in lis:
            assert struct.unpack_from("<I", orig, at)[0] == LI_A2 | n, f"save icon length word {at:#x}"
            put(elf, at, struct.pack("<I", LI_A2 | len(png)), "save_icon", orig)
    return bytes(elf)


def string_pointer_words(elf, ranges):
    """File offsets of the R_MIPS_32 words (segment-0 relative) that point into the string ranges (file offsets)."""
    segs = seg_vaddrs(elf)
    out = []
    for _, r_off, info in relocs(elf):
        if info & 0xFF == 2 and info >> 16 & 0xFF == 0:
            at = SEG0_OFF + segs[info >> 8 & 0xFF] + r_off
            w, = struct.unpack_from("<I", elf, at)
            if any(lo <= SEG0_OFF + w < hi for lo, hi in ranges):
                out.append(at)
    return out


def allowed_ranges(elf, string_ranges):
    """[range of file offsets] the build may write in the original ELF, worked out from the ELF itself (not from the
    write log): CODE_SITES and TICKERS words, the cave (code, width table, string room) and its frame-list terminator,
    the relocation entries silenced by the cave cut, the UTF-8 string ranges (text.EBOOT_RANGES) and the pointer words
    into them (a spilled string is repointed there), the save icons and their length words (SAVE_ICONS)."""
    term, start, end = cave(elf)
    spans = [(SEG0_OFF + s - BASE, 4) for s in CODE_SITES + sorted(TICKERS)]
    spans += [(SEG0_OFF + term, 4), (SEG0_OFF + start, end - start)]
    spans += [(o + 4, 4) for o, r_off, info in relocs(elf) if term <= r_off < end and info & 0xFF]
    spans += [(lo, hi - lo) for lo, hi in string_ranges]
    spans += [(at, 4) for at in string_pointer_words(elf, string_ranges)]
    spans += [(off, n) for off, (n, _, _) in SAVE_ICONS.items()]
    spans += [(at, 4) for _, lis, _ in SAVE_ICONS.values() for at in lis]
    return [range(a, a + n) for a, n in spans]


SPILL = {}       # patch() sets {"at": next free vaddr, "end": room end vaddr}


def spill(elf, orig, slot, n, data, by):
    """Move the string at file offset slot (n bytes with its NUL padding) to the string room: write data + NUL there,
    repoint every word that held the slot's address, zero the slot."""
    old = slot - SEG0_OFF
    words = pointer_words(orig, old)
    assert words, f"{slot:#x}: no R_MIPS_32 word points at it"
    at = SPILL["at"]
    blob = data + b"\0"
    assert at + len(blob) <= SPILL["end"], f"{by}: string room full"
    put(elf, SEG0_OFF + at, blob, by, orig)
    SPILL["at"] = at + len(blob)
    for w in words:
        put(elf, w, struct.pack("<I", at), by + " ptr", orig)
    put(elf, slot, b"\0" * n, by + " slot", orig)


def sections(elf):
    shoff, = struct.unpack_from("<I", elf, 0x20)
    shn, shstr = struct.unpack_from("<HH", elf, 0x30)
    sh = [struct.unpack_from("<10I", elf, shoff + 40 * k) for k in range(shn)]
    so = sh[shstr][4]
    out = {}
    for s in sh:
        name = elf[so + s[0]:elf.index(b"\0", so + s[0])].decode()
        out[name] = {"type": s[1], "addr": s[3], "off": s[4], "size": s[5]}
    return out


def relocs(elf):
    """-> [(file offset of the entry, r_offset, r_info)] for every PSP relocation section."""
    out = []
    for s in sections(elf).values():
        if s["type"] == REL_TYPE:
            for j in range(s["size"] // 8):
                o = s["off"] + 8 * j
                out.append((o,) + struct.unpack_from("<II", elf, o))
    return out


def cave(elf):
    """-> (terminator vaddr, cave start vaddr, cave end vaddr) in .eh_frame's tail, at a record boundary."""
    eh = sections(elf)[".eh_frame"]
    lo, hi = eh["addr"], eh["addr"] + eh["size"]
    v = lo
    while True:
        ln, = struct.unpack_from("<I", elf, SEG0_OFF + v)
        assert ln and ln != 0xFFFFFFFF, hex(v)
        nxt = v + 4 + ln
        if nxt >= hi - CAVE_SIZE:
            return v, (v + 4 + 15) & ~15, hi
        v = nxt


def asm(src, addr):
    """Assemble MIPS at runtime address addr; one instruction per source line (asserted)."""
    from keystone import KS_ARCH_MIPS, KS_MODE_LITTLE_ENDIAN, KS_MODE_MIPS32, Ks
    lines = [ln.split("#")[0].strip() for ln in src.strip().splitlines()]
    lines = [ln for ln in lines if ln]
    n = sum(1 for ln in lines if not ln.endswith(":") and not ln.startswith("."))
    enc, _ = Ks(KS_ARCH_MIPS, KS_MODE_MIPS32 | KS_MODE_LITTLE_ENDIAN).asm(
        "\n".join([".set noreorder"] + lines), addr)
    assert enc is not None and len(enc) == 4 * n, (len(enc or []), n, src)
    return bytes(enc)


def hi_lo(a):
    lo = a & 0xFFFF
    lo = lo - 0x10000 if lo >= 0x8000 else lo
    return (a - lo) >> 16 & 0xFFFF, lo


def width_lookup(code_reg, out_freg, tmp):
    """MIPS lines: out_freg (the pitch, multiplied by the scale after the hook) = WIDTH[code_reg] when that is not 0
    (code_reg = cell; clobbers code_reg, tmp). English glyphs advance by their own width whatever the window's
    pitch (16-18 px), so they never squeeze into each other; JP cells (0) keep the pitch."""
    th, tl = hi_lo(TABLE_ADDR)
    return f"""
        sltiu {tmp}, {code_reg}, {NCELLS}
        beq {tmp}, $zero, {{done}}
        lui {tmp}, {th:#x}
        addu {tmp}, {tmp}, {code_reg}
        lbu {tmp}, {tl}({tmp})
        beq {tmp}, $zero, {{done}}
        nop
        mtc1 {tmp}, {out_freg}
        cvt.s.w {out_freg}, {out_freg}
    """


TABLE_ADDR = None


def patch(elf, widths):
    """-> patched ELF bytes. widths: {cell: advance px} for the English cells (other cells keep the window's pitch)."""
    global TABLE_ADDR
    clean = bytes(elf)
    elf = bytearray(elf)
    WRITES.clear()
    term, start, end = cave(elf)
    SPILL.update(at=end - STR_ROOM, end=end)
    # cut the frame list and silence relocations into the cut part
    put(elf, SEG0_OFF + term, bytes(4), "cave terminator", clean)
    for o, r_off, info in relocs(elf):
        if term <= r_off < end and info & 0xFF:
            put(elf, o + 4, struct.pack("<I", info & ~0xFF), "cave reloc off", clean)
    TABLE_ADDR = BASE + start
    table = bytearray(NCELLS)            # 0 = keep the window's pitch (JP cells)
    for c, w in widths.items():
        assert 0 < w <= 255
        table[c] = w
    blob = bytearray(table)
    while len(blob) % 4:
        blob.append(0)
    code_at = BASE + start + len(blob)
    hooks = [
        # (site, the instruction we replace (re-executed first in the cave), lines loading the cell into $v1, back)
        (0x08850E94, "lwc1 $f1, 0x44($s0)", ["lw $v1, 0x68($s0)", "lhu $v1, 0($v1)", "andi $v1, $v1, 0x7fff"],
         "$f1", 0x08850E9C),
        (0x088C331C, "lwc1 $f0, 0x180($s0)", ["lw $v1, 0($sp)", "lhu $v1, 0x284($v1)"], "$f0", 0x088C3324),
        # one-glyph-per-call drawer 0x088516AC (place-name banner): sprite in $s3, pitch +0x44 into $f1
        (0x088517A8, "lwc1 $f1, 0x44($s0)", ["lhu $v1, 0x284($s3)"], "$f1", 0x088517B0),
    ]
    for site, orig, load_cell, freg, back in hooks:
        so = SEG0_OFF + site - BASE
        assert bytes(elf[so:so + 4]) == asm(orig, site), (hex(site), elf[so:so + 4].hex())
        body = "\n".join([orig] + load_cell) + width_lookup("$v1", freg, "$v0")
        body = body.replace("{done}", "done") + f"\ndone:\n j {back:#x}\n nop"
        code = asm(body, code_at)
        blob += code
        put(elf, so, asm(f"j {code_at:#x}", site), f"vwf hook {site:#x}", clean)
        code_at += len(code)
    # R1 word wrap (docs/re/vwf.md): an object with a wrap width (+0x60 > 0; the FA answer panel's description) breaks
    # the line at 0x08850D7C when (pen - line start) + pitch x scale passes it, glyph by glyph, mid-word in English.
    # The hook puts the English width there instead: a word's first glyph (after a space) adds the whole word, any
    # other English glyph its own width, a space 0 (it may hang past the edge: invisible, and the next word breaks
    # instead of starting its line with the space); JP cells keep the pitch. The j's delay slot (the original add.s at D80) runs
    # first; its result is recomputed here.
    th, tl = hi_lo(TABLE_ADDR)
    so = SEG0_OFF + 0x08850D7C - BASE
    assert bytes(elf[so:so + 4]) == asm("sub.s $f0, $f4, $f2", 0x08850D7C), elf[so:so + 4].hex()
    code = asm(f"""
        sub.s $f0, $f4, $f2
        lw $t0, 0x68($s0)
        lhu $t1, 0($t0)
        andi $t1, $t1, 0x7fff
        lui $t3, {th:#x}
        addiu $t3, $t3, {tl}
        sltiu $t2, $t1, {NCELLS}
        beq $t2, $zero, jp
        addu $t5, $t3, $t1
        lbu $t2, 0($t5)
        beq $t2, $zero, jp
        addiu $t4, $zero, {SPACE}
        beq $t1, $t4, own
        move $t6, $zero
        move $t6, $t2
        lhu $t5, -2($t0)
        andi $t5, $t5, 0x7fff
        bne $t5, $t4, own
        nop
        move $t6, $zero
    loop:
        lhu $t1, 0($t0)
        andi $t1, $t1, 0x7fff
        beq $t1, $t4, own
        sltiu $t2, $t1, {NCELLS}
        beq $t2, $zero, own
        addu $t5, $t3, $t1
        lbu $t2, 0($t5)
        beq $t2, $zero, own
        addu $t6, $t6, $t2
        b loop
        addiu $t0, $t0, 2
    own:
        mtc1 $t6, $f6
        cvt.s.w $f6, $f6
        lwc1 $f7, 0x6c($s0)
        mul.s $f6, $f6, $f7
        j 0x08850D84
        add.s $f0, $f0, $f6
    jp:
        j 0x08850D84
        add.s $f0, $f20, $f0
    """, code_at)
    put(elf, so, asm(f"j {code_at:#x}", 0x08850D7C), "word wrap hook", clean)
    blob += code
    code_at += len(code)
    # dialogue window glyph pool (constructor 0x088C43xx): POOL sprites of 0x2A0 bytes instead of 0x60
    words = [(0x088C448C, "addiu $v0, $zero, 0x60", f"addiu $v0, $zero, {POOL:#x}"),       # pool count
             (0x088C4508, "addiu $a2, $zero, 0xc", f"addiu $a2, $zero, {(POOL + 31) // 32 * 4:#x}"),  # bitmap
             (0x088C4590, "addiu $a1, $zero, 0x60", f"addiu $a1, $zero, {POOL:#x}")]       # drawn list
    for site, call in ((0x088C44B4, 0x08808290), (0x088C44CC, 0x088DBBD0)):   # alloc, memset: a2 = bytes
        if POOL == 0x60:
            break
        hi_, lo_ = hi_lo(POOL * 0x2A0)
        tramp = asm(f"lui $a2, {hi_:#x}\naddiu $a2, $a2, {lo_}\nj {call:#x}\nnop", code_at)
        # a jal slot carries an R_MIPS_26 relocation: the file holds the target minus BASE, the loader adds it
        words.append((site, f"jal {call - BASE:#x}", f"jal {code_at - BASE:#x}"))
        blob += tramp
        code_at += len(tramp)
    # R1 glyph capacity (docs/re/vwf.md): the pool builder 0x08852690(obj, count) keeps count in $s4 (seh at
    # 0x088526A0). The hook looks the caller's return address up in a (ra, count) table and replaces the count, so
    # sites that pass the count in a register are covered too.
    if CAPS:
        tab = bytearray()
        for jal, n in sorted(CAPS.items()):
            if f"{jal:08x}" in CAPS_OFF or "all" in CAPS_OFF:
                continue
            tab += struct.pack("<Ii", jal + 8, n)
        tab += bytes(8)
        tab_at = code_at
        blob += tab
        code_at += len(tab)
        th, tl = hi_lo(tab_at)
        code = asm(f"""
            sll $s4, $a1, 16
            sra $s4, $s4, 16
            lui $v0, {th:#x}
            addiu $v0, $v0, {tl}
        loop:
            lw $v1, 0($v0)
            beq $v1, $zero, out
            nop
            bne $v1, $ra, next
            nop
            b out
            lw $s4, 4($v0)
        next:
            b loop
            addiu $v0, $v0, 8
        out:
            j 0x088526A8
            nop
        """, code_at)
        so = SEG0_OFF + 0x088526A0 - BASE        # seh $s4, $a1 (MIPS32r2: keystone can't assemble it)
        assert bytes(elf[so:so + 4]) == struct.pack("<I", 0x7C05A620), elf[so:so + 4].hex()
        put(elf, so, asm(f"j {code_at:#x}", 0x088526A0), "caps hook", clean)
        blob += code
        code_at += len(code)
    # script arena (script manager +0x1350: base, capacity, used): one sce file + 0x44 must fit, 64 KB in JP. English
    # grows the big scripts past it (0089 at 2x JP width: 65,176 bytes) and New Game hangs on Now Loading.
    words += [(0x088A43EC, "lui $a2, 1", f"lui $a2, {SCE_ARENA >> 16:#x}"),     # alloc size
              (0x088A43F8, "lui $v1, 1", f"lui $v1, {SCE_ARENA >> 16:#x}")]     # capacity
    # options screen: the volume rows' 小 label sits at x 0.0, 31 px before the stars; "Low" filled it and touched the
    # first star (visual QA, title_options). x = -10.0 from .rodata's float pool (0x089398B8; $s4 = 0x08940000 from
    # 0x088AA59C on), one lwc1 in place of each row's mtc1 $zero.
    words += [(site, "mtc1 $zero, $f12", f"lwc1 $f12, {OPT_LOW_X - 0x08940000:#x}($s4)") for site in OPT_LOW_SITES]
    words.append((MSG_X0_SITE, *MSG_X0))
    words.append((BOOKSEL_X_SITE, *BOOKSEL_X))
    words += TYPE_DELAY
    for site, n in TICKERS.items():
        if f"{site:08x}" not in CAPS_OFF and "all" not in CAPS_OFF:
            words.append((site, "addiu $a1, $zero, 0x40", f"addiu $a1, $zero, {n:#x}"))
    for site, old, new in words:
        so = SEG0_OFF + site - BASE
        at = site - BASE if old.startswith("jal") else site
        assert bytes(elf[so:so + 4]) == asm(old, at), (hex(site), old, elf[so:so + 4].hex())
        put(elf, so, asm(new, at), f"word {site:#x}", clean)
    assert start + len(blob) <= end - STR_ROOM, "cave full"
    put(elf, SEG0_OFF + start, blob, "cave code", clean)
    return bytes(elf)


def main(argv):
    if argv[:1] == ["check"]:
        elf = load()
        term, start, end = cave(elf)
        print(f"cave: terminator {term:#x}, {start:#x}-{end:#x} (runtime {BASE + start:#x})")
        new = patch(elf, {1797: 5})
        print("patched,", sum(a != b for a, b in zip(elf, new)), "bytes differ")
        return 0
    print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
