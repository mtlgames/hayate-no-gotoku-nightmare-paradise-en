"""Name the sce opcodes from the EBOOT: the dispatcher at 0x088B4000-0x088B4A00 (module base 0x08804000) compares
the opcode (a1) against constants and tail-jumps (`j`) to one handler per op; each handler prints a debug string
("\\storyJump %d %d") that names it. Needs a RAM image of the module: work/re/mod_0089.bin (dump RAM
0x08804000.. from any in-game state; tools/debug/hnp.py Session.mem).

    python -X utf8 tools/debug/opnames.py            # op -> handler -> name, TSV on stdout
"""
import os, re, struct, sys
from capstone import Cs, CS_ARCH_MIPS, CS_MODE_MIPS32, CS_MODE_LITTLE_ENDIAN

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
B = 0x08804000
LO, HI = 0x088B3F00, 0x088B5000


def main():
    mod = open(os.path.join(ROOT, 'work', 're', 'mod_0089.bin'), 'rb').read()
    md = Cs(CS_ARCH_MIPS, CS_MODE_MIPS32 + CS_MODE_LITTLE_ENDIAN)
    ins = list(md.disasm(mod[LO - B:HI - B], LO))
    at = {i.address: i for i in ins}

    def stub(a):   # `j handler` at a (or a branch chain into one)
        i = at.get(a)
        if i and i.mnemonic == 'j': return int(i.op_str, 16)
        return None
    ops = {}
    for k, i in enumerate(ins):
        if i.mnemonic not in ('beq', 'bne') or not i.op_str.startswith('$a1, $v0'): continue
        imm = None
        for p in reversed(ins[max(0, k - 3):k]):
            m = re.match(r'\$v0, \$zero, (-?0x[0-9a-f]+|-?\d+)$', p.op_str)
            if p.mnemonic in ('addiu', 'ori') and m: imm = int(m.group(1), 0); break
        if imm is None: continue
        tgt = int(i.op_str.split(',')[-1], 16)
        h = stub(tgt) if i.mnemonic == 'beq' else stub(i.address + 8)
        if h: ops[imm] = h
    # handler -> debug string: first lui/addiu pair in the handler body building an address of a '\\name' string
    names = {}
    for op, h in ops.items():
        code = list(md.disasm(mod[h - B:h - B + 0x400], h))
        hi = {}
        for i in code:
            m = re.match(r'\$(\w+), (0x[0-9a-f]+)$', i.op_str)
            if i.mnemonic == 'lui' and m: hi[m.group(1)] = int(m.group(2), 16) << 16
            m = re.match(r'\$(\w+), \$(\w+), (-?0x[0-9a-f]+|-?\d+)$', i.op_str)
            if i.mnemonic == 'addiu' and m and m.group(2) in hi:
                a = (hi[m.group(2)] + int(m.group(3), 0)) & 0xFFFFFFFF
                if B <= a < B + len(mod) and mod[a - B] == 0x5C:
                    names[op] = mod[a - B:mod.index(b'\0', a - B)].decode('ascii', 'replace').strip()
                    break
    for op in sorted(ops):
        print(f'{op:04x}\t{ops[op]:08x}\t{names.get(op, "")}')


if __name__ == '__main__':
    main()
