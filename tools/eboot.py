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
CAVE_SIZE = 0x1000
POOL = int(os.environ.get("HNP_POOL", 160))   # dialogue window glyph sprites (JP: 96; a 3-line English page ~130)
REL_TYPE = 0x700000A0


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
