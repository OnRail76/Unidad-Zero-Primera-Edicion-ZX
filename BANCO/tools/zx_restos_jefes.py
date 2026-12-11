#!/usr/bin/env python3
"""Restos en las peleas con jefes (rama jefes GDD): en varios cuadros de la pelea quita sprites,
disparos y mensajes, pausa y compara la pantalla con lo que debería verse: el fondo de la sala y,
encima, el jefe tal como está en boss_map (con sus compuertas, núcleo, ojo, boca y emisores).
Uso: zx_restos_jefes.py fase cuadro1,cuadro2,...  ->  (cuadro, estado, celdas con restos, primeras)"""
import subprocess, sys, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sym = {l.split()[1]: int(l.split()[0], 16) for l in open(os.path.join(ROOT, 'build/uzzx.sym'))}


def check(ph, frames, keys):
    lines = ['poke 5 dbg_inv=1\n', f'poke 5 dbg_phase={ph}\n', 'poke 5 dbg_fast=1\n', 'keys 70 F\n'] + keys
    res = []
    for N in frames:
        L = list(lines)
        for a in range(5): L.append(f'poke {N} enemies+{a*16}=ff\n')
        for a in range(6): L.append(f'poke {N} bullets+{a*10}=0\n')
        for a in range(3): L.append(f'poke {N} shots+{a*8}=0\n')
        for a in range(4): L.append(f'poke {N} expls+{a*4}=0\n')
        L += [f'poke {N} cap_act=0\n', f'poke {N} mis_act=0\n', f'poke {N} paused=1\n', f'poke {N} msg_ptr=0\n',
              f'poke {N} msg_ptr+1=0\n', f'poke {N} warn=0\n', f'ram {N+12} /tmp/dbj.bin\n', f'end {N+13}\n']
        L = [l for l in L if not (l.startswith('keys') and int(l.split()[1]) >= N)]
        open('/tmp/dbj.txt', 'w').write(''.join(L))
        subprocess.run([sys.executable, os.path.join(ROOT, 'tools/zxrun.py'), '/tmp/dbj.txt'], capture_output=True)
        m = open('/tmp/dbj.bin', 'rb').read()
        head = m[sym['zx_head']]; fine = m[sym['fine']]; nt = sym['nt_buf']
        st = m[sym['boss_state']]; kind = m[sym['boss_kind']]
        brow, bcol, bw, bh = (m[sym[k]] for k in ('boss_row', 'boss_col', 'boss_w', 'boss_h'))
        bmap = sym['boss_map']
        px = m[sym['px'] + 1]; py = m[sym['py'] + 1]
        tgl = sym['tgl_page']; tgh = tgl + 256
        bad = []
        for r in range(18):
            R = r + 3
            for c in range(0, 32):
                p = (head + c) & 31
                t = m[nt + r * 32 + p]
                if kind != 5 and brow <= r < brow + bh and bcol <= c < bcol + bw:
                    b = m[bmap + (r - brow) * bw + (c - bcol)]
                    if b:
                        t = b
                if c * 8 + 8 > px - 8 and c * 8 < px + 24 and r * 8 + 8 > py - 8 and r * 8 < py + 24:
                    continue
                g = m[tgl + t] | (m[tgh + t] << 8)
                for l in range(8):
                    y = R * 8 + l; a = 0x4000 | ((y & 0xC0) << 5) | ((y & 7) << 8) | ((y & 0x38) << 2) | c
                    if m[a] != m[g + l]:
                        bad.append((r, c)); break
        flags = dict(core=m[sym['core_open']], gates=m[sym['gates_gone']], jaw=m[sym['tit_jaw']],
                     em=(m[sym['em_hp']], m[sym['em_hp'] + 1]), hp=m[sym['boss_hp']])
        res.append((N, st, fine, flags, len(bad), bad[:10]))
    return res


if __name__ == '__main__':
    ph = int(sys.argv[1])
    frames = [int(x) for x in sys.argv[2].split(',')]
    keys = ['keys 75 F\n', 'keys 1300 UF\n', 'keys 1360 DF\n', 'keys 1440 F\n', 'keys 1500 UF\n', 'keys 1560 DMF\n', 'keys 1640 F\n']
    for r in check(ph, frames, keys):
        print(r)
