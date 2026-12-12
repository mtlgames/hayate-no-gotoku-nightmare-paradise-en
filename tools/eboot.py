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

    python -X utf8 tools/eboot.py check      # assemble the patches against work/elf/eboot.elf, print the cave map
"""
import os
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ELF = ROOT / "work" / "elf" / "eboot.elf"
BASE = 0x08804000
SEG0_OFF = 0xC0          # file offset of segment 0 (vaddr 0)
NCELLS = 3 * 784
SPACE = 1797             # the English space cell: tools/engfont.py FIRST (its CHARS start at ' ')
CAVE_SIZE = 0x1000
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


def load():
    if not ELF.is_file():
        raise SystemExit(f"{ELF} missing: dump it with PPSSPP (docs/skill-gotchas.md, platform-psp.md EBOOT dump)")
    return ELF.read_bytes()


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
    elf = bytearray(elf)
    term, start, end = cave(elf)
    # cut the frame list and silence relocations into the cut part
    struct.pack_into("<I", elf, SEG0_OFF + term, 0)
    for o, r_off, info in relocs(elf):
        if term <= r_off < end and info & 0xFF:
            struct.pack_into("<I", elf, o + 4, info & ~0xFF)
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
        elf[so:so + 4] = asm(f"j {code_at:#x}", site)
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
    elf[so:so + 4] = asm(f"j {code_at:#x}", 0x08850D7C)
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
        elf[so:so + 4] = asm(f"j {code_at:#x}", 0x088526A0)
        blob += code
        code_at += len(code)
    # script arena (script manager +0x1350: base, capacity, used): one sce file + 0x44 must fit, 64 KB in JP. English
    # grows the big scripts past it (0089 at 2x JP width: 65,176 bytes) and New Game hangs on Now Loading.
    words += [(0x088A43EC, "lui $a2, 1", f"lui $a2, {SCE_ARENA >> 16:#x}"),     # alloc size
              (0x088A43F8, "lui $v1, 1", f"lui $v1, {SCE_ARENA >> 16:#x}")]     # capacity
    for site, n in TICKERS.items():
        if f"{site:08x}" not in CAPS_OFF and "all" not in CAPS_OFF:
            words.append((site, "addiu $a1, $zero, 0x40", f"addiu $a1, $zero, {n:#x}"))
    for site, old, new in words:
        so = SEG0_OFF + site - BASE
        at = site - BASE if old.startswith("jal") else site
        assert bytes(elf[so:so + 4]) == asm(old, at), (hex(site), old, elf[so:so + 4].hex())
        elf[so:so + 4] = asm(new, at)
    assert BASE + start + len(blob) <= BASE + end, "cave full"
    o = SEG0_OFF + start
    elf[o:o + len(blob)] = blob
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
