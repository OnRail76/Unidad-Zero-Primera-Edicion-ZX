#!/usr/bin/env python3
"""Unidad Zero ZX Spectrum 48K: genera src/zx_data.inc (y src/zx_sound.inc) desde el formato neutro.
Comparte mapas, oleadas, textos y tablas de jefes con la versión MSX (tools/uz_data.py)."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'neutral'))
import uz_data as U
import art
import sprites as SPR

OUT = []
def emit(s): OUT.append(s)
def dbs(label, data, per=24):
    emit(f'{label}:')
    data = list(data)
    for k in range(0, len(data), per):
        emit('  db ' + ','.join(str(int(x) & 255) for x in data[k:k + per]))
    if not data:
        emit('  ; vacio')


# ------------------------------------------------------------------ tiles 1 bit
def zx_phase_tile(rows):
    """Tiles de escenario: macizo con huecos (se lee mejor en monocromo que el tramado)."""
    out = []
    for y in range(8):
        b = 0
        for x in range(8):
            ch = rows[y][x]
            on = ch in 'mlwhg' or (ch == 'a' and (x + y) % 2 == 0)
            if on:
                b |= 0x80 >> x
        out.append(b)
    return out


def zx_art_cell(blk):
    """Celdas de arte vectorial (jefes): reglas del atlas ZX (medio tramado, acento a rayas)."""
    out = []
    red = False
    for y in range(8):
        b = 0
        for x in range(8):
            ch = art.CODES[blk[y][x]]
            if ch == 'g':
                red = True
            on = (ch in 'lwhgs') or (ch == 'a' and x % 2 == 0) or (ch == 'm' and (x + y) % 2 == 0) \
                or (ch == 'k' and x % 4 == 0 and y % 4 == 0)
            if on:
                b |= 0x80 >> x
        out.append(b)
    return out, red


class ZXTiles:
    def __init__(self, base, cap):
        self.base, self.cap, self.tiles, self.idx, self.red = base, cap, [], {}, []

    def add(self, bm, red=False):
        if not any(bm):
            return 0
        k = (tuple(bm), red)
        if k not in self.idx:
            self.idx[k] = self.base + len(self.tiles)
            self.tiles.append(list(bm)); self.red.append(red)
        return self.idx[k]

    merged = 0

    def quantize(self):
        """Si hay más tiles que hueco, funde los pares más parecidos (distancia de Hamming, mismo color).
        Devuelve una función que traduce ids antiguos a nuevos."""
        n = len(self.tiles)
        if n <= self.cap:
            self.merged = 0
            return lambda t: t
        alive = list(range(n)); rep = list(range(n))
        bits = [sum(bin(b).count('1') for b in t) for t in self.tiles]
        def ham(a, b):
            return sum(bin(x ^ y).count('1') for x, y in zip(self.tiles[a], self.tiles[b]))
        while len(alive) > self.cap:
            best = None
            for i in range(len(alive)):
                for j in range(i + 1, len(alive)):
                    a, b = alive[i], alive[j]
                    if self.red[a] != self.red[b]:
                        continue
                    d = ham(a, b)
                    if best is None or d < best[0]:
                        best = (d, a, b)
            _, a, b = best
            keep, drop = (a, b) if bits[a] >= bits[b] else (b, a)
            alive.remove(drop)
            for k in range(n):
                if rep[k] == drop:
                    rep[k] = keep
        newid = {old: self.base + i for i, old in enumerate(alive)}
        self.tiles = [self.tiles[o] for o in alive]; self.red = [self.red[o] for o in alive]
        self.merged = n - len(alive)
        return lambda t: 0 if t == 0 else newid[rep[t - self.base]]


def art_map(arr, ts):
    h, w = arr.shape
    out = []
    for ty in range(0, h, 8):
        for tx in range(0, w, 8):
            bm, red = zx_art_cell(arr[ty:ty + 8, tx:tx + 8])
            out.append(ts.add(bm, red))
    return out


# ------------------------------------------------------------------ sprites preshifted
def grid_bits(rows, w):
    """Devuelve (tinta, máscara-de-forma) por línea como enteros de w bits (MSB = izquierda)."""
    g = [r.ljust(w, '.')[:w] for r in rows]
    h = len(g)
    shape = [[c != '.' for c in r] for r in g]
    ring = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if shape[y][x]:
                continue
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if (dx or dy) and abs(dx) + abs(dy) == 1 and 0 <= yy < h and 0 <= xx < w and shape[yy][xx]:
                        ring[y][x] = True
    ink, cover = [], []
    for y in range(h):
        iv = cv = 0
        for x in range(w):
            bit = 1 << (w - 1 - x)
            if g[y][x] in 'mlwa':
                iv |= bit
            if shape[y][x] or ring[y][x]:
                cv |= bit
        ink.append(iv); cover.append(cv)
    return ink, cover


def preshift(rows, w, ring=True):
    """4 desplazamientos (0,2,4,6 px) de las líneas con algo (incluido el contorno).
    Por línea: (máscara, dato) x (w/8+1) bytes. Devuelve (datos, primera línea, nº de líneas)."""
    ink, cover = grid_bits(rows, w)
    used = [i for i, c in enumerate(cover) if c]
    top, bot = (used[0], used[-1] + 1) if used else (0, 1)
    allc = 0
    for c in cover:
        allc |= c
    xs = [x for x in range(w) if allc & (1 << (w - 1 - x))] or [0]
    preshift.xb = (xs[0], xs[-1])
    nb = w // 8 + 1
    out = []
    for s_ in range(4):
        sh = 2 * s_
        for iv, cv in list(zip(ink, cover))[top:bot]:
            d = (iv << 8) >> sh
            m = (cv << 8) >> sh
            for k in range(nb - 1, -1, -1):
                db = (d >> (8 * k)) & 255
                mb = (~(m >> (8 * k))) & 255
                out += [mb, db]
    return out, top, bot - top


def mirror(rows):
    return [r[::-1] for r in rows]


# ------------------------------------------------------------------ sonido de beeper troceado
T_TICK = 2 * 69888          # un tick de juego = 2 cuadros
CHUNK_T = 5200          # tiempo máximo de sonido por tick (T-states, ~1,5 ms)


def tone_n(P):
    half = 15.65 * P        # semiperiodo del PSG en T-states
    return max(1, min(65535, int((half - 42) / 26)))


def sfx_chunks(frames):
    """Frames del PSG (50 Hz) -> trozos de beeper (25 Hz): [(n_semiciclos|ruido, N)]."""
    out = []
    for i in range(0, len(frames), 2):
        lo, hi, vol = frames[i]
        if vol == 0:
            out.append((0, 1)); continue
        if hi & 0x80:                          # ruido
            N = max(4, lo * 6)
            half = 26 * N + 42
            cnt = max(2, min(127, int(CHUNK_T * vol / 15 / half)))
            out.append((0x80 | cnt, N))
        else:
            P = lo | (hi << 8)
            N = tone_n(P)
            half = 26 * N + 42
            cnt = max(4, min(127, int(CHUNK_T * (0.5 + 0.5 * vol / 15) / half)))
            out.append((cnt, N))
    return out


def song_chunks(name, max_ticks=40):
    """Melodía de una canción como trozos (un trozo de nota por tick) para los jingles en juego."""
    import music as M
    s = [x for x in M.SONGS if x[0] == name][0]
    ev, _ = M.seq(s[4], s[1])
    per = M.periods()
    out = []
    for n, d in ev:
        ticks = max(1, d // 2)
        for t in range(ticks):
            if n == 0x60 or t == ticks - 1 and ticks > 1:
                out.append((0, 1))
            else:
                N = tone_n(per[n]); half = 26 * N + 42
                out.append((max(2, min(127, int(CHUNK_T / half))), N))
        if len(out) >= max_ticks:
            break
    return out[:max_ticks]


def song_blocking(name):
    """Canción entera (solo melodía) para el título y la victoria: (N, semiciclos) por nota; N=0 silencio."""
    import music as M
    s = [x for x in M.SONGS if x[0] == name][0]
    ev, _ = M.seq(s[4], s[1])
    per = M.periods()
    out = []
    for n, d in ev:
        T = d * 69888 * 0.85
        if n == 0x60:
            out.append((0, max(1, int(T / 2000))))       # silencio: bucles de ~2000 T
        else:
            N = tone_n(per[n]); half = 26 * N + 42
            out.append((N, max(2, min(65535, int(T / half)))))
            out.append((0, max(1, int(d * 69888 * 0.15 / 2000))))   # separación entre notas
    return out


HOT_PH = {}
# geometría, zonas y compuertas de los jefes: las mismas que en MSX (tools/uz_data.py)
ZX_GEO = U.BOSS_GEO
GATE_TILE, GATE_COLS = U.GATE_TILE, U.GATE_COLS
CEN_ZONES, TIT_ZONES = U.CEN_ZONES, U.TIT_ZONES
ARTE = U.ARTE


def png_cells(name, shift_x=0):
    """Dibujo de 1 bit -> lista de celdas 8x8 (filas de bytes), fila a fila. shift_x lo pega a la derecha."""
    from PIL import Image
    import numpy as np
    a = (np.array(Image.open(os.path.join(ARTE, name)).convert('L')) > 127).astype(int)
    if shift_x:
        a = np.concatenate([np.zeros((a.shape[0], shift_x), int), a[:, :-shift_x]], axis=1)
    h, w = a.shape
    cells = []
    for ty in range(0, h, 8):
        for tx in range(0, w, 8):
            cells.append([int(''.join(str(v) for v in a[ty + y, tx:tx + 8]), 2) for y in range(8)])
    return cells, w // 8, h // 8


# ------------------------------------------------------------------ jefes del GDD (rama «jefes GDD»)
# Centinela 88x64 (11x8 celdas) y Titanio Alfa 96x144 entero (12x18), dibujados por
# tools/../neutral/art.py, con sus estados animados: núcleo abierto/cerrado, compuertas que caen,
# ojo, mandíbula y emisores. Geometría: la de la versión MSX original con esos mismos dibujos.
ZX_GEO = dict(U.BOSS_GEO)
ZX_GEO.update(CEN_W=11, CEN_H=8, CEN_ROW0=5, CEN_STOP=21, CEN_AIM=4, CEN_RMIN=1, CEN_RMAX=9,
              CEN_LY0=8, CEN_LY1=48, CEN_TY0=12, CEN_TY1=42, CEN_TX=62, CEN_CY=26, CEN_CX=48,
              CEN_CH0=3, CEN_CH1=4, CORE_COL=6, CEN_WY0=4, CEN_WY1=44,
              TIT_W=12, TIT_H=18, TIT_ROW=0, TIT_STOP=20, TIT_FX=0, TIT_FY=80, TIT_EY0=10, TIT_EY1=122,
              TIT_EX=62, TIT_RX=10, TIT_EYE0=5, TIT_EYE1=6, TIT_EYEC=6, TIT_EMC0=4, TIT_EMC1=9,
              TIT_EM0R0=1, TIT_EM0R1=2, TIT_EM1R0=15, TIT_EM1R1=16, TIT_WALLC=9)
TIT_CROP = (0, 144)                 # el león entero, 18 filas: los remates del muro llegan a las líneas de la sala


def gdd_cells(arr):
    """Arte del GDD -> celdas de 1 bit del Spectrum (las reglas de la maqueta ZX del GDD):
    claro y blanco llenos, acento a rayas, medio tramado, oscuro a puntos; las celdas con rojo
    (núcleo, ojo) solo llevan el rojo y el brillo blanco. Devuelve (celdas, celdas con rojo)."""
    import numpy as np
    h, w = arr.shape
    cells, red = [], []
    for ty in range(0, h, 8):
        for tx in range(0, w, 8):
            blk = arr[ty:ty + 8, tx:tx + 8]
            has_g = any(art.CODES[v] == 'g' for v in blk.flatten())
            rows = []
            for y in range(8):
                b = 0
                for x in range(8):
                    ch = art.CODES[blk[y, x]]
                    X, Y = tx + x, ty + y
                    if has_g:
                        on = ch in 'gw'
                    else:
                        on = (ch in 'lwhgs') or (ch == 'a' and X % 2 == 0) or (ch == 'm' and (X + Y) % 2 == 0) \
                            or (ch == 'k' and X % 4 == 0 and Y % 4 == 0)
                    if on:
                        b |= 0x80 >> x
                rows.append(b)
            cells.append(tuple(rows))
            red.append(has_g)
    return cells, red


def boxes(cells_idx, w, zone):
    """Celdas (índices) -> cajas por filas (zona, fila0, fila1, col0, col1), una por tramo de fila."""
    out = []
    rows = {}
    for i in cells_idx:
        rows.setdefault(i // w, []).append(i % w)
    for r in sorted(rows):
        cs = sorted(rows[r])
        start = prev = cs[0]
        for c in cs[1:] + [None]:
            if c is not None and c == prev + 1:
                prev = c
                continue
            out.append((zone, r, r, start, prev))
            if c is not None:
                start = prev = c
    # junta cajas iguales en filas seguidas
    merged = []
    for z in out:
        if merged and merged[-1][0] == z[0] and merged[-1][2] + 1 == z[1] and merged[-1][3:] == z[3:]:
            merged[-1] = (z[0], merged[-1][1], z[2], z[3], z[4])
        else:
            merged.append(z)
    return merged


def boss_zx():
    """Centinela Mk I-IV y Titanio Alfa del GDD, con animación por parches de celdas."""
    G = ZX_GEO
    with open(os.path.join(ROOT, 'src', 'zx_boss_geo.inc'), 'w') as f:
        f.write('; generado por tools/uz_data_zx.py - geometría de los jefes del Spectrum (jefes del GDD)\n')
        for k, v in G.items():
            f.write(f'{k:<12}equ {v}\n')
    cw, chh = G['CEN_W'], G['CEN_H']
    # ---- Centinela: estados de cada Mk
    cts = ZXTiles(128, 127)
    cen = {}
    red_cells = set()
    for mk in range(1, 5):
        ng = {1: 2, 2: 3, 3: 4, 4: 4}[mk]
        st = {}
        for gl in range(ng + 1):
            for op in (False, True):
                cells, red = gdd_cells(art.centinela(mk, 88, 64, core_open=op, gates_left=gl))
                st[(gl, op)] = [cts.add(list(c), r) for c, r in zip(cells, red)]
                if op:
                    red_cells |= {i for i, r in enumerate(red) if r}
        cen[mk] = (ng, st)
    crm = cts.quantize()
    def diff(a, b):
        return [(i, crm(y)) for i, (x, y) in enumerate(zip(a, b)) if crm(x) != crm(y)]
    def plist(d):
        return [len(d)] + [v for p in d for v in p]
    for mk in range(1, 5):
        ng, st = cen[mk]
        base = st[(ng, False)]
        dbs(f'cen{mk}_map', [crm(t) for t in base])
        o = diff(base, st[(ng, True)])
        s_ = diff(st[(ng, True)], base)
        dbs(f'cen{mk}_open', plist(o))
        dbs(f'cen{mk}_shut', plist(s_))
        core = {i for i, _ in o}
        gc = []
        for g in range(ng):
            d = diff(st[(ng - g, False)], st[(ng - g - 1, False)])
            assert d and not ({i for i, _ in d} & core), (mk, g)
            assert all(chh * 0 <= i // cw and G['CEN_CH0'] <= i // cw <= G['CEN_CH1'] for i, _ in d), (mk, g, d)
            dbs(f'cen{mk}_g{g}', plist(d))
            gc.append(min(i % cw for i, _ in d))
        assert gc == sorted(gc)
        emit(f'cen{mk}_gates: dw ' + ','.join(f'cen{mk}_g{g}' for g in range(ng)))
        dbs(f'cen{mk}_gc', gc + [0] * (4 - len(gc)))
    emit('cen_tab: dw ' + ','.join(f'cen{mk}_map,cen{mk}_open,cen{mk}_shut,cen{mk}_gates,cen{mk}_gc' for mk in range(1, 5)))
    emit(f'CEN_NT equ {len(cts.tiles)}')
    emit('  align 8')
    dbs('cen_gfx', [b for t in cts.tiles for b in t])
    # zonas: 1 = núcleo (solo las celdas rojas), 2 = compuertas (canal, de la primera a la última)
    gcols = set()
    for mk in range(1, 5):
        ng, st = cen[mk]
        for g in range(ng):
            d = diff(st[(ng - g, False)], st[(ng - g - 1, False)])
            gcols |= {i % cw for i, _ in d}
    cz = boxes(sorted(red_cells), cw, 1) + [(2, G['CEN_CH0'], G['CEN_CH1'], min(gcols), max(gcols))]
    # ---- Titanio Alfa
    tts = ZXTiles(128, 127)
    y0, y1 = TIT_CROP
    def tit(**kw):
        cells, red = gdd_cells(art.titanio(96, 144, **kw)[y0:y1])
        return [tts.add(list(c), r) for c, r in zip(cells, red)], red
    base, _ = tit()
    eye, ered = tit(eye_open=True)
    jaw, _ = tit(jaw_open=True)
    em0, _ = tit(emitters=(False, True))
    em1, _ = tit(emitters=(True, False))
    trm = tts.quantize()
    def tdiff(a, b):
        return [(i, trm(y)) for i, (x, y) in enumerate(zip(a, b)) if trm(x) != trm(y)]
    tw = G['TIT_W']
    d_eye, d_jaw, d_e0, d_e1 = tdiff(base, eye), tdiff(base, jaw), tdiff(base, em0), tdiff(base, em1)
    sets = [{i for i, _ in d} for d in (d_eye, d_jaw, d_e0, d_e1)]
    for i in range(4):
        for j in range(i + 1, 4):
            assert not (sets[i] & sets[j]), ('parches de Titanio que se pisan', i, j)
    print('ZX jefes GDD: centinela', len(cts.tiles), 'tiles (fundidos', cts.merged, '); titanio',
          len(tts.tiles), 'tiles (fundidos', tts.merged, '); parches ojo/boca/em', [len(x) for x in sets])
    dbs('tit_map', [trm(t) for t in base])
    dbs('tit_eye_on', plist(d_eye))
    dbs('tit_eye_off', plist(tdiff(eye, base)))
    dbs('tit_jaw_on', plist(d_jaw))
    dbs('tit_jaw_off', plist(tdiff(jaw, base)))
    dbs('tit_em0_on', plist(d_e0))
    dbs('tit_em1_on', plist(d_e1))
    for k in ('em0', 'em1'):
        dbs(f'tit_{k}_off', [0])
    emit(f'TIT_NT equ {len(tts.tiles)}')
    emit('  align 8')
    dbs('tit_gfx', [b for t in tts.tiles for b in t])
    # zonas: 1 ojo (celdas rojas), 2 boca (lo que cambia al abrirla), 3 y 4 emisores
    eye_red = [i for i, r in enumerate(ered) if r]
    # boca: solo las celdas de la mandíbula abierta con hueco oscuro o lengua (no el casco de alrededor)
    jarr = art.titanio(96, 144, jaw_open=True)[y0:y1]
    mouth = [i for i in sorted(sets[1])
             if any(art.CODES[v] in 'kh' for v in jarr[(i // tw) * 8:(i // tw) * 8 + 8, (i % tw) * 8:(i % tw) * 8 + 8].flatten())]
    tz = boxes(eye_red, tw, 1) + boxes(mouth, tw, 2) + boxes(sorted(sets[2]), tw, 3) + boxes(sorted(sets[3]), tw, 4)
    print('zonas centinela', cz, '\nzonas titanio', tz)
    dbs('cen_zones', [b for z in cz for b in z] + [0])
    dbs('tit_zones', [b for z in tz for b in z] + [0])


def packbits(flags):
    """Una marca por tile, 8 por byte (bit 7 = primer tile)."""
    out = [0] * ((len(flags) + 7) // 8)
    for i, f in enumerate(flags):
        if f:
            out[i >> 3] |= 0x80 >> (i & 7)
    return out
PAIRS_N = {}
MSX2ZX = {1: 0, 2: 4, 3: 4, 4: 5, 5: 5, 6: 2, 7: 5, 8: 2, 9: 2, 10: 6, 11: 6, 12: 4, 13: 3, 14: 7, 15: 7}


def phase_extras(ph, ts, cols, tid, bms):
    """Atributos por fila, tabla k de tiles rápidos y lista de pares (tile izq., tile der.) del escenario."""
    from collections import Counter
    # color de cada fila: el color de tinta MSX más frecuente de los tiles de esa fila
    attrs = []
    for r in range(18):
        cnt = Counter()
        for c in cols:
            t = c[r]
            if 64 <= t < 64 + len(ts.tiles):
                col = ts.tiles[t - 64][1]
                pat = ts.tiles[t - 64][0]
                for pb, cb in zip(pat, col):
                    cnt[cb >> 4] += bin(pb).count('1')
                    cnt[cb & 15] += 8 - bin(pb).count('1') if (cb & 15) > 1 else 0
        ink = 7
        if cnt:
            fg = cnt.most_common(1)[0][0]
            ink = MSX2ZX.get(fg, 7) or 7
        attrs.append(0x40 | ink)
    emit(f'ph{ph}_attr:')
    emit('  db ' + ','.join(str(a) for a in attrs))
    # tiles rápidos: los 14 más frecuentes del mapa (el resto va por la vía lenta)
    freq = Counter(t for c in cols for t in c if t >= 64)
    gey = {tid.get('gey', -1), tid.get('geyt', -1)}
    fast = [t for t in gey if t in freq] + [t for t, _ in freq.most_common() if t not in gey]
    fast = fast[:14]
    k = {0: 0}
    for i, t in enumerate(fast):
        k[t] = i + 1
    pairs = {(0, 0)}
    n = len(cols)
    for x in range(n - 1):
        for r in range(18):
            a, b = cols[x][r], cols[x + 1][r]
            a = a if a in k else None
            b = b if b in k else None
            if a is not None and b is not None:
                pairs.add((a, b))
    pairs = sorted(pairs, key=lambda p: (p != (0, 0), p))
    assert len(pairs) <= 62, (ph, len(pairs))
    PAIRS_N[ph] = len(pairs)
    def g(t):
        return [0] * 8 if t == 0 else bms[t - 64]
    pl = []
    for a, b in pairs:
        vs = [tuple(((g(a)[l] << sh) | (g(b)[l] >> (8 - sh))) & 255 if sh else g(a)[l] for l in range(8)) for sh in (0, 2, 4, 6, 8)]
        static = all(v == vs[0] for v in vs) and not (a in gey or b in gey)   # 8 = el tile derecho: no cambia al avanzar
        pl += [(k[a] << 4) | k[b], a, b, (1 if static else 0) | (2 if (a in gey or b in gey) else 0)]
    emit(f'ph{ph}_ktab:')
    emit('  db ' + ','.join(str(x) for x in [len(fast)] + fast))
    emit(f'ph{ph}_pairs:')
    for i in range(0, len(pl), 24):
        emit('  db ' + ','.join(str(x) for x in pl[i:i + 24]))
    emit('  db 0FFh')
    print(f'ZX fase {ph}: {len(fast)} tiles rápidos de {len(freq)}, {len(pairs)} pares, color filas',
          ''.join(str(a & 7) for a in attrs))


def main():
    emit('; generado por tools/uz_data_zx.py - no editar')
    emit(f'FONT_BASE equ {U.FONT_BASE}')
    # ---- fuente e ids comunes (0-63): solo nos interesan los glifos
    com = [list(t) for t in U.common_pat]
    for i in (1, 2, 3):
        com[i] = [0] * 8                     # en el Spectrum no hay estrellas
    emit('  align 8')
    dbs('zx_common', [b for t in com for b in t])
    emit('T_SHOT_THIN equ 4')
    emit('T_SHOT_THICK equ 11')
    # ---- fases: mismos mapas, columnas y oleadas que en MSX
    for ph in range(1, 6):
        ts, cols, ground, ceilr, tid = U.build_phase(ph, U.NCOLS[ph], 100 + ph)
        waves = U.build_waves(ph, U.NCOLS[ph], ground, cols, ph)
        bms = [[0] * 8 for _ in range(len(ts.tiles))]
        for name, rows in U.T[f'p{ph}'].items():
            i = tid[name]
            if i:
                bms[i - 64] = zx_phase_tile(rows)
        # las dos líneas de la sala del jefe (las pone build_phase)
        bms[tid['ltop'] - 64] = zx_phase_tile(U.LINE_TOP)
        bms[tid['lbot'] - 64] = zx_phase_tile(U.LINE_BOT)
        uniq, seq = U.rle_cols(cols)
        HOT_PH[ph] = None
        emit(f'PH{ph}_NT equ {len(bms)}')
        emit(f'PH{ph}_LEN equ {U.NCOLS[ph]}')
        phase_extras(ph, ts, cols, tid, bms)
        dbs(f'ph{ph}_pat', [b for t in bms for b in t])
        emit(f'ph{ph}_col equ ph{ph}_pat')
        dbs(f'ph{ph}_cols', [b for c in uniq for b in c])
        dbs(f'ph{ph}_map', seq)
        wb = []
        for (c, f, y, n, g, fl) in waves:
            wb += [c & 255, c >> 8, f, y, n, g, fl]
        dbs(f'ph{ph}_waves', wb + [0xFF, 0xFF])
        if ph == 3:
            emit(f'T_GEY equ {tid["gey"]}')
            emit(f'T_GEYT equ {tid["geyt"]}')
    emit('phase_tab:')
    for ph in range(1, 6):
        emit(f'  dw ph{ph}_pat,ph{ph}_col,ph{ph}_cols,ph{ph}_map,ph{ph}_waves,PH{ph}_LEN')
        emit(f'  db PH{ph}_NT,0')
    emit(f'MAX_PAIRS equ {max(PAIRS_N.values())}')
    emit('zph_tab: dw ' + ','.join(f'ph{ph}_attr,ph{ph}_ktab,ph{ph}_pairs' for ph in range(1, 6)))
    boss_zx()
    # ---- logotipo (2x) del título: bitmaps de los tiles del logo MSX
    lts, lrows = U.logo_tiles()
    emit(f'LOGO_NT equ {len(lts.tiles)}')
    emit('  align 8')
    dbs('logo_gfx', [b for p, c in lts.tiles for b in p])
    for w, names in enumerate(lrows):
        emit(f'LOGO{w}_W equ {len(names[0])}')
        dbs(f'logo{w}_map', [t for row in names for t in row])
    # ---- sprites (4 desplazamientos, máscara con anillo de contorno) -> zx_hot.inc
    hot = []
    def hdbs(label, data):
        hot.append(f'{label}:')
        data = list(data)
        for k in range(0, len(data), 24):
            hot.append('  db ' + ','.join(str(x) for x in data[k:k + 24]))
    s16, s8, where = [], [], {}
    def add(name, rows, w):
        lst = s16 if w == 16 else s8
        d, top, h = preshift(rows, w)
        where[name] = ('zx_spr16' if w == 16 else 'zx_spr8', sum(len(x) for x in lst), w, top, h, len(d) // 4) + preshift.xb
        lst.append(d)
    for k, nm in (('robot_a', 'R1'), ('robot_c', 'R2'), ('robot_b', 'R3')):
        add('ROBOT_' + nm, SPR.H[k], 16)
    for k, nm in (('robot_a', 'L1'), ('robot_c', 'L2'), ('robot_b', 'L3')):
        add('ROBOT_' + nm, mirror(SPR.H[k]), 16)
    for f in ('bat', 'wasp', 'wolf', 'scorpion', 'serpent', 'lion', 'flower'):
        add(f.upper() + '_A', SPR.H[f + '_a'], 16); add(f.upper() + '_B', SPR.H[f + '_b'], 16)
    for k in range(3):
        add(f'EXPL{k}', U.explosion(k), 16)
    add('EBULLET', SPR.H['ebullet'], 8)
    for k in ('capP', 'capS'):
        add(k.upper(), SPR.H[k], 8)
    add('MISF', SPR.H['misF'], 8); add('MISD', SPR.H['misD'], 8)
    add('MISFL', mirror(SPR.H['misF']), 8); add('MISDL', mirror(SPR.H['misD']), 8)
    alias = {'ROBOT_RA': 'ROBOT_R1', 'ROBOT_RB': 'ROBOT_R1', 'ROBOT_LA': 'ROBOT_L1', 'ROBOT_LB': 'ROBOT_L1'}
    hot.append('; por número de sprite MSX (SP_x/4), 8 bytes: dirección, primera línea, líneas (+80h si 16 de ancho),')
    hot.append('; bytes por desplazamiento, primera y última columna de píxeles con algo')
    hot.append('zspr_tab:')
    for k, (nm, rows) in enumerate(U.SPRITES):
        emit(f'SP_{nm} equ {k * 4}')
        z = where.get(alias.get(nm, nm), where['EBULLET'])
        hot.append(f'  dw {z[0]}+{z[1]}')
        hot.append(f'  db {z[3]},{z[4] | (0x80 if z[2] == 16 else 0)}')
        hot.append(f'  dw {z[5]}')
        hot.append(f'  db {z[6]},{z[7]}')
    emit(f'SPR_COUNT equ {len(U.SPRITES)}')
    r1, r2, r3 = where['ROBOT_R1'], where['ROBOT_R2'], where['ROBOT_R3']
    assert r1[3:5] == r2[3:5] == r3[3:5], 'los fotogramas del robot deben medir lo mismo'
    emit(f'ROBOT_FRAME equ {r2[1] - r1[1]}')
    assert r3[1] - r1[1] == 2 * (r2[1] - r1[1])
    hdbs('zx_spr16', [b for d in s16 for b in d])
    hdbs('zx_spr8', [b for d in s8 for b in d])
    open(os.path.join(ROOT, 'src', 'zx_hot.inc'), 'w').write('; generado por tools/uz_data_zx.py\n' + '\n'.join(hot) + '\n')
    spr = [(0, 16, d) for d in s16] + [(0, 8, d) for d in s8]
    # ---- textos (los mismos que MSX + controles del Spectrum)
    strs = dict(U.STR)
    strs.update({'ctrl1': 'QAOP O JOYSTICK: MOVER', 'fd1': 'ESPACIO O FUEGO JOYSTICK', 'fi1': 'TECLA M',
                 'ctrl4': 'H: PAUSA'})
    open(os.path.join(ROOT, 'src', 'zx_data.inc'), 'w').write('\n'.join(OUT) + '\n')
    OUT.clear()
    emit('; generado por tools/uz_data_zx.py - textos')
    for k in ('nopause', 'ready', 'blank16'):
        strs.pop(k, None)             # no se usan en el Spectrum
    for k, s in strs.items():
        assert len(s) <= 30, s
        dbs(f'str_{k}', U.text(s) + [0xFF])
    emit('phase_names: dw str_ph1,str_ph2,str_ph3,str_ph4,str_ph5')
    emit('mk_names: dw str_mk1,str_mk2,str_mk3,str_mk4')
    open(os.path.join(ROOT, 'src', 'zx_text.inc'), 'w').write('\n'.join(OUT) + '\n')
    print('ZX: sprites', sum(len(d) for n, w, d in spr), 'bytes')
    zx_sound()


def zx_sound():
    import uz_music  # noqa: registra canciones y efectos
    import music as M
    L = ['; generado por tools/uz_data_zx.py - sonido de beeper troceado']
    names = [n for n, p, f in M.SFX] + ['CLEAR', 'GAMEOVER']
    prios = [p for n, p, f in M.SFX] + [6, 7]
    data = []
    for n, p, f in M.SFX:
        data.append(sfx_chunks(f))
    data.append(song_chunks('CLEAR', 50))
    data.append(song_chunks('GAMEOVER', 60))
    for i, n in enumerate(names):
        L.append(f'SFX_{n} equ {i}')
    L.append('sfx_prio: db ' + ','.join(str(p) for p in prios))
    L.append('sfx_table: dw ' + ','.join(f'zsfx_{n}' for n in names))
    for n, ch in zip(names, data):
        L.append(f'zsfx_{n}:')
        b = []
        for c, N in ch:
            b += [c, N & 255, N >> 8]
        b += [0xFF]
        for k in range(0, len(b), 24):
            L.append('  db ' + ','.join(str(x) for x in b[k:k + 24]))
    for nm in ('TITLE', 'VICTORY'):
        L.append(f'ztune_{nm}:')
        b = []
        for N, cnt in song_blocking(nm):
            b += [N & 255, N >> 8, cnt & 255, cnt >> 8]
        b += [0xFF, 0xFF]
        for k in range(0, len(b), 24):
            L.append('  db ' + ','.join(str(x) for x in b[k:k + 24]))
    L.append('MUS_TITLE equ 0')
    L.append('MUS_STAGE equ 1')
    L.append('MUS_DARK equ 2')
    L.append('MUS_BOSS equ 3')
    L.append('MUS_CLEAR equ 4')
    L.append('MUS_GAMEOVER equ 5')
    L.append('MUS_VICTORY equ 6')
    open(os.path.join(ROOT, 'src', 'zx_sound.inc'), 'w').write('\n'.join(L) + '\n')
    print('ZX sonido:', len(names), 'efectos')


if __name__ == '__main__':
    main()
