"""Hayate NP debug-tool core: boot PPSSPPHeadless through the skill's psp.py and drive it from Python
(PPSSPP has no Lua). Import it from repo scripts: `sys.path.append('tools/debug'); import hnp`.

    s = hnp.Session('rom/hayate_np.iso', 'work/qa/x')        # cold boot, CPU stopped at frame 0
    s.route('900 -;10 circle;...')                            # same route syntax as emu.py
    s.r32(addr) / s.w32(addr, v) / s.mem(addr, n)            # RAM over the WebSocket debugger
    s.shot('name.png'); s.save_state('work/states/x.ppst'); s.close()
"""
import base64, os, re, struct, sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from skill import SKILL  # noqa: E402

sys.path.append(os.path.join(SKILL, 'scripts'))
import psp  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BOOT_ROUTE = os.path.join(ROOT, 'tools', 'routes', 'boot.txt')


class GameCrash(RuntimeError):
    """The emulated CPU stopped for good (memory exception, or no thread can run)."""


class Session:
    def __init__(self, iso, out, state=None, sav=None, extra=()):
        os.makedirs(out, exist_ok=True)
        ms = os.path.join(out, 'memstick')
        if sav:
            psp.seed_saves(ms, sav)
        self.run = psp.Run(psp.find_emu(None), iso, out, state=state, memstick=ms, extra=extra)
        self.ws = self.run.ws
        self.f = 0
        self.bps = {}

    # ---- time and input ----
    def wait(self, frames):
        """Run FRAMES more frames. psp.Run.run_to waits for one more cpu.stepping when the CPU stops short of the
        target (it does during this game's script loads), which never comes: re-issue runUntilTime instead."""
        self.f += frames
        r = self.run
        target = r.base + round(self.f * psp.FRAME_US)
        last = None; ev = None
        for _ in range(100000):
            st = r.ws.call('cpu.status')
            if st['us'] >= target - 100:
                if not st['stepping']:
                    r.wait_stop(target)
                return
            if not st['stepping']:   # a stale stop event (the entry-point break) answered the last wait
                ev = r.wait_stop(target)
                continue
            hit = ev and ev.get('reason') == 'cpu.breakpoint' and ev.get('pc') in self.bps
            if last is not None and st['us'] == last['us'] and not hit:
                raise GameCrash(f'CPU stuck before frame {self.f}: {st} {ev}')
            last = st
            if hit:
                self.bps[ev['pc']](self, self.regs())
            r.ws.call('cpu.runUntilTime', us=target)
            ev = r.wait_stop(target)
        raise RuntimeError(f'frame {self.f} never reached')

    # ---- breakpoints: FN(session, regs) runs when the CPU reaches ADDR ----
    def on_exec(self, addr, fn):
        self.bps[addr] = fn
        self.ws.call('cpu.breakpoint.add', address=addr)

    def off_exec(self, addr):
        self.bps.pop(addr, None)
        self.ws.call('cpu.breakpoint.remove', address=addr)

    def regs(self):
        r = self.ws.call('cpu.getAllRegs')
        gpr = next(c for c in r['categories'] if c['name'] == 'GPR')
        return dict(zip(gpr['registerNames'], gpr['uintValues']))

    def set_reg(self, name, value):
        self.ws.call('cpu.setReg', category=0, name=name, value=value & 0xFFFFFFFF)

    def press(self, keys, frames=10):
        self.run.press(set(k for k in keys.split('+') if k and k != '-'))
        self.wait(frames)
        self.run.press(set())

    def route(self, text):
        """Play an emu.py-style route (FRAMES KEYS per step: hold KEYS for FRAMES frames)."""
        for frames, keys in psp.parse_route(text):
            self.run.press(set(keys))
            self.wait(frames)
        self.run.press(set())

    def boot_to_title(self):
        self.route(open(BOOT_ROUTE, encoding='utf-8').read())

    # ---- memory ----
    def mem(self, addr, size):
        out = b''
        while size:
            n = min(size, 0x100000)
            out += self.ws.mem(addr, n)
            addr += n; size -= n
        return out

    def r32(self, addr): return struct.unpack('<I', self.mem(addr, 4))[0]
    def r16(self, addr): return struct.unpack('<H', self.mem(addr, 2))[0]
    def r8(self, addr): return self.mem(addr, 1)[0]

    def write(self, addr, data):
        self.ws.call('memory.write', address=addr, base64=base64.b64encode(data).decode())

    def w32(self, addr, v): self.write(addr, struct.pack('<I', v & 0xFFFFFFFF))
    def w16(self, addr, v): self.write(addr, struct.pack('<H', v & 0xFFFF))
    def w8(self, addr, v): self.write(addr, bytes([v & 0xFF]))

    def heap_labels(self):
        """Names of the game's live heap blocks ('omake menu', 'sce mgr-value', ...): each block is
        {prev, next, size, flags, char name[16]}; a block counts when its next block's prev points back."""
        lo = 0x08A00000
        ram = self.mem(lo, 0x0A000000 - lo)
        out = set()
        for m in re.finditer(rb'[a-zA-Z][ -~]{2,14}\x00', ram):
            h = m.start() - 0x10
            if h < 0 or h % 4: continue
            prev, nxt, size, flags = struct.unpack_from('<4I', ram, h)
            if not size or size & 0xF: continue
            ok_next = nxt == 0 or (lo <= nxt < 0x0A000000 and struct.unpack_from('<I', ram, nxt - lo)[0] == lo + h)
            ok_prev = prev == 0 or (lo <= prev < 0x0A000000 and struct.unpack_from('<I', ram, prev - lo + 4)[0] == lo + h)
            if ok_next and ok_prev and (nxt or prev):
                out.add(m.group()[:-1].decode('ascii'))
        return out

    # ---- output ----
    def shot(self, name): return self.run.shot(name)
    def save_state(self, path): self.run.save_state(path)
    def close(self): self.run.close()
