# -*- coding: utf-8 -*-
"""Aransemen: mengubah struktur di lagu.py menjadi peristiwa per instrumen."""
import lagu as S
from lagu import B, at, bars, CHORD, PC

DR, BS, OR, PN, MB = [], [], [], [], []
GT = {'L': [], 'R': [], 'CL': [], 'LD': []}
SWELL = []            # (akhir, lama, kuat): simbal dibalik

# ---------- bantu ----------
V = {'X': 1.0, 'x': .85, 'o': .62, 'g': .22, 's': .4}
def drums(bar, vel=1.0, **pat):
    """satu birama; tiap huruf = 1/16. K S R(rimshot) H(tutup) J(setengah) O(buka) C(crash kiri) D(crash kanan) Y(ride) T(tom tinggi) F(tom rendah)"""
    for p, s in pat.items():
        n = bars[bar]['beats']*4
        for k, c in enumerate(s.replace(' ', '')[:int(n)]):
            if c in V: DR.append((at(bar, k/2), p, V[c]*vel))
def roll(bar, u0, u1, step, v0, v1, p='S'):
    n = int(round((u1-u0)/step))
    for k in range(n): DR.append((at(bar, u0+k*step), p, v0+(v1-v0)*k/max(1, n-1)))
def crash(bar, u=0, v=1.0, side='C'): DR.append((at(bar, u), side, v))
def root(ch): return CHORD[ch][0]
GR = {'D':50,'C#':49,'C':48,'B':47,'Bb':46,'A':45,'Ab':44,'G':43,'F#':42,'F':41,'E':40,'Eb':39}
def pw(r, low=False):
    n = 38 if (r == 'D' and low) else (53 if r == 'Fh' else GR[r[:-1] if r.endswith('h') else r]); return [n, n+7, n+12]
def gv(c, r):                                               # Dm/C: gitar hanya oktaf C supaya kuint-nya tidak bentrok dengan akor Dm
    return [48, 60] if c == 'Dm/C' else pw(r)
def g(tr, bar, u, d, notes, v=.8, art='o'):
    t0, t1 = at(bar, u), at(bar, u+d); GT[tr].append((t0, t1-t0, notes, v, art))
def both(bar, u, d, notes, v=.8, art='o'):
    g('L', bar, u, d, notes, v, art); g('R', bar, u, d, notes, v, art)
BN = {'D':38,'C#':37,'C':36,'B':35,'Bb':34,'A':33,'Ab':32,'G':31,'F#':30,'F':29,'E':28,'Eb':27}
def ba(bar, u, d, n, v=.8, art='r'):
    n = BN[n] if isinstance(n, str) else n; t0, t1 = at(bar, u), at(bar, u+d); BS.append((t0, t1-t0, n, v, art))
def organ(bar, u, d, notes, v=.5, stop='q'):
    t0, t1 = at(bar, u), at(bar, u+d)
    for n in notes: OR.append((t0, t1-t0, S.midi(n) if isinstance(n, str) else n, v, stop))
def pn(bar, u, d, notes, v=.5):
    t0, t1 = at(bar, u), at(bar, u+d)
    for k, n in enumerate(notes): PN.append((t0+k*.006, t1-t0, S.midi(n) if isinstance(n, str) else n, v))
def mb(bar, u, n, v=.6): MB.append((at(bar, u), S.midi(n) if isinstance(n, str) else n, v))

ORGV = {'Dm':['D3','A3','D4','F4'],'Dm/C':['C3','A3','D4','F4'],'A/C#':['C#3','A3','C#4','E4'],'G/B':['B2','G3','B3','D4'],'Bb':['Bb2','F3','Bb3','D4'],
        'F/A':['A2','F3','A3','C4'],'Gm':['G2','D3','Bb3','D4'],'A':['A2','E3','A3','C#4'],'A7':['A2','E3','G3','C#4'],'F':['F2','F3','A3','C4'],'C':['C3','G3','C4','E4'],
        'C/E':['E3','G3','C4','E4'],'Eb':['Eb3','G3','Bb3','Eb4']}
ORGH = {'Dm':['D3','F4','A4','D5'],'F':['F3','F4','A4','C5'],'Bb':['Bb2','F4','Bb4','D5'],'C':['C3','G4','C5','E5'],'A':['A2','E4','A4','C#5'],'Gm':['G2','G4','Bb4','D5'],'Eb':['Eb3','G4','Bb4','Eb5']}

# ---------- PROLOG: organ + piano, hitungan tiga ----------
b = B['prolog']
organ(b, 0, 12, ['D2'], .55, 'p'); organ(b, 0, 12, ORGV['Dm'], .34); organ(b+2, 0, 12, ['C#2'], .5, 'p'); organ(b+2, 0, 12, ORGV['A/C#'], .34)
pn(b, 0, 7, ['D3','D4'], .62); pn(b+1, 0, 4, ['Bb3','Bb4'], .74); pn(b+1, 4, 6, ['A3','A4'], .56)      # motif "nama": D - Bb - A
pn(b+2, 2, 4, ['E4'], .4); pn(b+2, 4, 4, ['C#4'], .38); pn(b+3, 0, 6, ['A2','E3'], .46); pn(b+3, 4, 3, ['C#4'], .3)

# ---------- VERSE I a: pengakuan di depan cermin ----------
b = B['v1a']
for i in range(16):
    c = bars[b+i]['ch'][0][1]; v = ORGV[c]; k = i/15
    lo = S.midi(v[0]); w = [S.midi(n) for n in v[1:]]
    pn(b+i, 0, 5.5, [lo-12, lo] if i % 2 == 0 else [lo], .40+.16*k)
    pn(b+i, 2, 1.7, w[-2:], .25+.14*k); pn(b+i, 4, 1.7, w[-2:], .22+.14*k)
    if i % 2 == 0: organ(b+i, 0, 12, v, .30+.16*k); organ(b+i, 0, 12, [lo-12], .40+.2*k, 'p')
    if i >= 8 and i % 2 == 0: organ(b+i, 0, 12, [n+12 for n in w], .18+.30*(i-8)/7, 'l')
pn(b+3, 4, 3, ['A4'], .3); pn(b+3, 5, 3, ['E5'], .34); pn(b+7, 4, 4, ['G4'], .28)
for i in range(12, 16):                                   # gitar masuk dari jauh: tremolo yang membesar
    r = GR[root(bars[b+i]['ch'][0][1])]
    for k in range(24 if i < 15 else 21): g('L' if k % 2 else 'R', b+i, k*.25, .3, [r+12, r+19], .16+.44*((i-12)*24+k)/96, 'o')
roll(b+14, 0, 6, .5, .12, .3); roll(b+15, 0, 5, .5, .32, .78); roll(b+15, 5, 5.6, .25, .8, .95)
for k in range(6): DR.append((at(b+14, k), 'F', .2+.06*k))
for k in range(5): DR.append((at(b+15, k), 'F', .5+.09*k))
SWELL.append((at(B['riff1']), 2.6, .9))

# ---------- RIFF: motif nama jadi riff gitar ----------
def riff(b, v, lead=False, half=False):
    A = [(0,1,'D','o'),(1,1,'D','m'),(2,1,'D','m'),(3,1,'D','o'),(4,1,'D','m'),(5,1,'D','m'),(6,1,'Bb','o'),(7,1,'A','o')]
    C = A[:6] + [(6,1,'F','o'),(7,1,'C','o')]
    for i, pat in enumerate([A, A, C]):
        for u, d, r, a in pat:
            both(b+i, u, d*.92, pw(r, True) if a == 'o' else pw(r, True)[:2], v*(1 if a == 'o' else .8), a)
            ba(b+i, u, .9, 26 if (r == 'D' and u in (0, 3)) else BN[r]+(12 if r == 'F' else 0), v*(.95 if a == 'o' else .8))
        drums(b+i, v, K='X.....x. ..x.x...' if i < 2 else 'X.....x. ..x.x.x.', S='....X... ....X...', J='x...x...x...x...')
    both(b+3, 0, 3.6, pw('Bb'), v); both(b+3, 4, 3.4, pw('A'), v); ba(b+3, 0, 3.6, 'Bb', v); ba(b+3, 4, 3.4, 'A', v)
    drums(b+3, v, K='X.....x.X.......', S='....X.......', T='...........xx...', F='.............xXx')
    crash(b, 0, v); crash(b+2, 0, v*.7, 'D'); crash(b+3, 0, v*.75)
    if lead:
        for i, (u, d, n) in enumerate([(0,6,62),(6,2,70),(8,6,69),(14,2,65),(16,6,64),(22,2,65),(24,4,70),(28,4,69)]): g('LD', b, u, d*.97, [n, n+12], .8)
riff(B['riff1'], .84)

# ---------- VERSE I b ----------
b = B['v1b']
CLP = {'Dm':[50,57,62,65,69,65,62,57],'Dm/C':[48,57,62,65,69,65,62,57],'Bb':[46,53,58,62,65,62,58,53],'A':[45,52,57,61,64,61,57,52]}
for i in range(8):
    c = bars[b+i]['ch'][0][1]; r = root(c)
    if i == 7: break
    n = 8 if i != 6 else 6
    for k in range(n):
        g('CL', b+i, k, 3.0, [CLP[c][k]], .5 if k % 2 == 0 else .42)
        g('L', b+i, k, .9, gv(c, r)[:2], .52 if k in (0, 3, 6) else .42, 'm')
        if i >= 4: g('R', b+i, k, .9, gv(c, r)[:2], .5 if k in (0, 3, 6) else .4, 'm')
    ba(b+i, 0, 2.9, r, .66); ba(b+i, 3, 2.9, r, .6); ba(b+i, 6, 1.9, r, .6)
    if i == 6: drums(b+i, .72, K='X.....x...x.....', S='........X.......', H='x.o.x.o.x.o.....')
    else: drums(b+i, .72, K='X.....x...x.....' if i % 2 == 0 else 'X.....x.......x.', S='........X.......', H='x.o.x.o.x.o.x.o.')
# "tanpa suara": band berhenti di sini
both(b+7, 0, .5, pw('A')[:2], .5, 'm'); ba(b+7, 0, .6, 'A', .6); DR.append((at(b+7), 'K', .6))

# ---------- PRE-CHORUS ----------
def pre(b, heavy):
    ch = S.PRE; v = .9 if heavy else .74
    for i in range(8):
        c = ch[i]; r = root(c)
        if i < 6:
            for k in range(8): ba(b+i, k, .92, BN[r], (.66 if k % 2 else .78)*v+.05*(i//2))
            organ(b+i, 0, 8, ORGV[c], .30+.05*i, 'q' if i < 4 else 'l')
            if heavy:
                for k in range(8): both(b+i, k, .9, pw(r) if k in (0, 3, 6) else pw(r)[:2], .74 if k in (0, 3, 6) else .6, 'o' if k in (0, 3, 6) else 'm')
                drums(b+i, .8+.03*i, K='X.......X.......', F='x..x..x..x..x.x.', S='....x.......X...' if i < 4 else '....X.......X.xx')
            else:
                if i < 4:
                    for k in range(8): g('CL', b+i, k, 3, [[GR[r], GR[r]+7, GR[r]+12, GR[r]+15 if c == 'Gm' else GR[r]+16][[0,1,2,3,2,1,2,3][k]]], .5)
                both(b+i, 0, 7.8, pw(r), .34+.07*i, 'o')
                drums(b+i, .66+.04*i, K='X.......X.......', F='x..x..x..x..x...', S='................' if i < 2 else ('........x.......' if i < 4 else '....x.......X...'))
        else:                                              # baris 4: semua mundur, tinggal bas dan simbal tipis
            u1 = 8 if i == 6 else 5
            for k in range(u1): ba(b+i, k, .85, 'A', .6)
            if heavy:
                for k in range(u1): g('L', b+i, k, .9, pw('A')[:2], .42, 'm')
            organ(b+i, 0, u1, ['A2','E3','G3'], .26); drums(b+i, .5, H='x.o.x.o.x.o.x.o.' if i == 6 else 'x.o.x.o.x.......', K='X.......x.......' if i == 6 else 'X...............')
    crash(b, 0, .5 if heavy else .35)
    if heavy: roll(b+5, 4, 8, .5, .5, .95)
    else: roll(b+5, 6, 8, .5, .5, .85)
    SWELL.append((at(b+8), 1.7, .8))

# ---------- CHORUS ----------
CH3 = {'Bb':[58,62,65],'C':[60,64,67],'Dm':[62,65,69],'F':[60,65,69],'A':[61,64,69],'Gm':[58,62,67],'Eb':[58,63,67]}
def chorus(b, big):
    ch = S.CHO; v = 1.0
    for i in range(18):
        c = ch[i]; r = root(c); rr = 'Fh' if (c == 'F' and i in (3, 7)) else r
        n = pw(rr); organ(b+i, 0, 8, ORGH[c], .52, 'l'); organ(b+i, 0, 8, [S.midi(ORGH[c][0])-12 if S.midi(ORGH[c][0]) >= 48 else S.midi(ORGH[c][0])], .4, 'p')
        if i in (8, 9):                                    # "na-MA-ku": band menghantam lalu memberi ruang
            both(b+i, 0, 3.4, n, 1.0); both(b+i, 4, 3.6 if i == 8 else 1.6, n, .8); ba(b+i, 0, 3.4, r, 1); ba(b+i, 4, 3.4 if i == 8 else 1.6, r, .85)
            g('CL', b+i, 0, 7.5, CH3[c], .8)
            if i == 8: drums(b+i, v, K='X.....x.X.......', S='........X.......', F='............x.x.', T='..........x.....')
            else: drums(b+i, v, K='X.....x.x.......', S='....X.....xxX...', T='............. x..'.replace(' ', ''), F='..............Xx');
            crash(b+i, 0, 1.0, 'C' if i == 8 else 'D'); continue
        for k in range(8):
            acc = k in (0, 3, 6)
            g('L', b+i, k, .93, n, .95 if acc else .78); ba(b+i, k, .93, BN[r]+(12 if (r == 'F') else 0), .92 if acc else .78)
        g('R', b+i, 0, 2.9, n, .95); g('R', b+i, 3, 2.9, n, .88); g('R', b+i, 6, 1.9, n, .9)
        for k in range(0, 8, 2 if not big else 1): g('CL', b+i, k, 1.9, CH3[c], .62 if k % 4 == 0 else .5)
        if big and i < 8:                                  # chorus kedua: oktaf gitar menjawab vokal
            for u, nn in ([(0, CH3[c][-1]), (3, CH3[c][-1]), (6, CH3[c][1])]): g('LD', b+i, u, 2.8 if u < 6 else 1.9, [nn, nn+12], .6)
        if i == 7: drums(b+i, v, K='X.....x.X.......', S='....X.....xx....', T='............xx..', F='..............Xx', J='x...x...x.......')
        elif i == 17: drums(b+i, v, K='X...X...X...X...', S='x.x.x.x.xxxxXXXX', O='x...x...........')
        elif i == 16: drums(b+i, v, K='X...X...X...X...', S='....X...x.x.x.x.', O='x...x...x...x...')
        else: drums(b+i, v, K='X.....x.X.......' if i % 2 == 0 else 'X.....x...x...x.', S='....X.......X...', O='x...x...x...x...')
        if i in (0, 4, 10, 14) or (big and i in (2, 6, 12)): crash(b+i, 0, .95, 'C' if i % 4 == 0 else 'D')
        if i not in (7, 17):
            for u in (2, 4, 6): DR.append((at(b+i, u), 'D' if i % 2 else 'C', .5 if not big else .58))
pre(B['pre1'], False); chorus(B['cho1'], False)
riff(B['riff2'], .95, lead=True)

# ---------- VERSE II ----------
b = B['v2a']
for i in range(8):
    c = bars[b+i]['ch'][0][1]; r = root(c); hit = (0, 3) if i >= 6 else ()
    for k in range(8):
        a = 'o' if (k in hit or (i < 6 and k == 0)) else 'm'
        both(b+i, k, .92, gv(c, r) if a == 'o' else gv(c, r)[:2], .86 if a == 'o' else .64, a); ba(b+i, k, .9, r, .84 if a == 'o' else .72)
    if i >= 6: drums(b+i, .88, K='X.....X.........', R='X.....X.........', H='..x.x...x.x.x.x.', S='............x...')   # palu dan pahat
    elif i == 5: drums(b+i, .86, K='X.....x...x.....', S='....X.......X.xx', H='x.o.x.o.x.o.x...')
    else: drums(b+i, .86, K='X.....x...x.....' if i % 2 == 0 else 'X..x..x...x.....', S='....X.......X...', H='x.o.x.o.x.o.x.o.')
crash(b, 0, .7); crash(b+4, 0, .5, 'D')
roll(b+7, 6, 8, .5, .5, .8, 'F')

def candle(b, v, n=8, fade=False, stop_at=None):
    """motif lilin: kotak musik, hitungan tiga. Akor F - C/E - Dm - A/C# | Bb - F/A - Gm - A"""
    P = {'F':['F5','C6','A5','F6','A5','C6'],'C/E':['E5','C6','G5','E6','G5','C6'],'Dm':['D5','A5','F5','D6','F5','A5'],'A/C#':['C#5','A5','E5','C#6','E5','A5'],
         'Bb':['D5','Bb5','F5','D6','F5','Bb5'],'F/A':['C5','A5','F5','C6','F5','A5'],'Gm':['D5','Bb5','G5','D6','G5','Bb5'],'A':['C#5','A5','E5','C#6','E5','A5']}
    seq = ['F','C/E','Dm','A/C#','Bb','F/A','Gm','A']
    for i in range(n):
        for k, x in enumerate(P[seq[i]]):
            if stop_at is not None and i*6+k >= stop_at: return
            f = (1-.45*i/n) if fade else 1
            mb(b+i, k, x, v*f*(1 if k == 0 else (.8 if k == 3 else .58)))
candle(B['v2b'], .85)
b = B['v2b']
both(b, 0, .4, pw('F')[:2], .3, 'm'); crash(b, 0, .3)
for i, c in enumerate(['F','C/E','Dm','A/C#','Bb','F/A','Gm','A']): pn(b+i, 0, 5.6, [S.midi(ORGV[c][0])], .34); organ(b+i, 0, 6, ORGV[c][1:], .16)
SWELL.append((at(B['v2c']), 1.4, .55))

b = B['v2c']
for i, c in enumerate(['Bb','C','Gm','A']):
    r = root(c); vv = .7+.08*i
    for k in range(8): ba(b+i, k, .92, r, vv); g('L', b+i, k, .93, pw(r) if k in (0, 3, 6) else pw(r)[:2], vv if k in (0, 3, 6) else vv*.8, 'o' if k in (0, 3, 6) else 'm')
    g('R', b+i, 0, 7.8, pw(r), vv); organ(b+i, 0, 8, ORGV[c], .3+.07*i, 'l')
    drums(b+i, vv+.05, K='X.....x.X.......', F='x..x..x..x..x.x.' if i < 2 else '................', S='....x.......X...' if i < 2 else ('....X..x....X.x.' if i == 2 else '....X...x.x.xxxx'), J='................' if i < 2 else 'x...x...x...x...')
crash(b, 0, .8); crash(b+2, 0, .7, 'D')
both(b+4, 0, 2.6, pw('A'), 1.0); ba(b+4, 0, 2.6, 'A', 1); crash(b+4, 0, 1.0); DR.append((at(b+4), 'K', 1)); DR.append((at(b+4), 'S', .9)); organ(b+4, 0, 5, ORGV['A'], .4, 'l')

pre(B['pre2'], True); chorus(B['cho2'], True)
b = B['cho2']+18                                            # ekor: dibiarkan berdengung
both(b, 0, 13, pw('D', True), 1.0); ba(b, 0, 13, 26, 1); crash(b, 0, 1); crash(b, 0, .9, 'D'); DR.append((at(b), 'K', 1)); DR.append((at(b), 'S', 1)); organ(b, 0, 12, ORGH['Dm'], .5, 'l')
g('LD', b, 0, 12, [62, 74], .7)
roll(b+1, 5, 8, .5, .35, .95, 'F')

# ---------- BRIDGE a: mengaku ----------
b = B['bra']
for i, c in enumerate(['Dm','Dm','Eb','Eb','Gm','C','F','F']):
    r = root(c); n = pw(r, True) if r == 'D' else pw(r); low = {'D':26,'Eb':27,'G':31,'C':36,'F':29}[r]
    last = i == 7; e = 7 if last else 8
    g('R', b+i, 0, 5 if last else 7.8, n, 1.0); organ(b+i, 0, e-1 if last else 8, ORGH[c], .62, 'l'); organ(b+i, 0, 5 if last else 8, [n[0]-12 if n[0]-12 >= 36 else n[0]], .6, 'p')
    top = CH3[c][-1]
    g('L', b+i, 0, 2.9, n, 1.0); g('L', b+i, 3, 2.0, n, .85)
    if not last: g('L', b+i, 5, 2.8, n, .9)
    for k in range(16 if not last else 10): g('LD', b+i, k*.5, .55, [top], .74 if k % 4 == 0 else .6)        # tremolo
    ba(b+i, 0, 2.9, low, 1); ba(b+i, 3, 1.9, low, .85); ba(b+i, 5, 2.0 if not last else .5, low, .9)
    if last: drums(b+i, 1, K='X.........', S='........X.', O='x...x...'); continue
    drums(b+i, 1, K='X.x...x...X.x...' if i % 2 == 0 else 'X.x...x...X...xx', S='........X.......', O='x...x...x...x...')
    if i % 2 == 0: crash(b+i, 0, 1, 'C' if i % 4 == 0 else 'D')

# ---------- BRIDGE b: ulang tahun (kotak musik sendirian) ----------
candle(B['brb'], .95, fade=True)
b = B['brb']; pn(b, 0, 11, ['F2'], .3); pn(b+2, 0, 11, ['D2'], .3); pn(b+4, 0, 11, ['Bb1'], .28); pn(b+6, 0, 11, ['G1'], .26)

# ---------- BRIDGE c: "Namun" ----------
b = B['brc']
def slam(bar, u, r, d, v=1.0, low=True):
    both(bar, u, d, pw(r, low), v); ba(bar, u, d, 26 if r == 'D' else r, v); crash(bar, u, v, 'C'); crash(bar, u, v*.85, 'D'); DR.append((at(bar, u), 'K', v)); DR.append((at(bar, u), 'S', v)); DR.append((at(bar, u), 'F', v*.7))
slam(b, 0, 'D', 3.2); slam(b, 4, 'D', 3.0)
CL2 = ['Dm','Bb','Gm','A','Dm','C','Bb','A']
for i, c in enumerate(CL2):
    r = root(c); organ(b+i, 0, 8, ORGH[c], .5+.02*i, 'l')
    if i == 0: roll(b, 7, 8, .5, .6, .8, 'F'); continue
    v = .8+.028*i
    for k in range(8): ba(b+i, k, .93, r, v)
    if i < 7:
        for k in range(8): both(b+i, k, .93, pw(r) if k in (0, 3, 6) else pw(r)[:2], v if k in (0, 3, 6) else v*.85, 'o' if (k in (0, 3, 6) or i >= 4) else 'm')
    if i < 4: drums(b+i, v, K='X.......X.......', F='X.xx.xx.X.xx.xx.', S='....X.......X...')
    elif i < 6: drums(b+i, v, K='X...X...X...X...', S='X...X...X...X...', F='..x...x...x...xx', O='x...x...x...x...')
    elif i == 6: drums(b+i, v, K='X.x.X.x.X.x.X.x.', S='X.x.X.x.X.x.X.x.', O='x...x...x...x...')
    if i in (4, 6): crash(b+i, 0, 1)
    if i >= 4:                                             # gitar memanjat bersama vokal
        m = [69, 72, 74, 76][i-4]
        for k in range(16): g('LD', b+i, k*.5, .55, [m], .7+.02*k)
b7 = b+7; both(b7, 0, 7.8, pw('A'), 1); roll(b7, 0, 8, .5, .7, 1); roll(b7, 0, 8, .5, .5, .9, 'F'); crash(b7, 0, 1); crash(b7, 0, 1, 'D')
for k in range(8): DR.append((at(b7, k), 'K', .9))

# ---------- BUILD: tempo lepas dari kendali ----------
b = B['build']
for i in range(4):
    e = 8 if i < 3 else 6
    for k in range(e): both(b+i, k, .93, pw('A'), .8+.05*i, 'o' if i >= 2 else 'm' if k % 4 else 'o'); ba(b+i, k, .93, 'A', .9)
    roll(b+i, 0, e, .5, .45+.14*i, .58+.14*i)
    for k in range(0, e, 2 if i < 2 else 1): DR.append((at(b+i, k), 'K', .8))
    n = [69, 70, 72, 73][i]
    for k in range(e*2): g('LD', b+i, k*.5, .55, [n], .6+.1*i)
    organ(b+i, 0, e, ORGH['A'], .4+.06*i, 'l')
crash(b, 0, .9); crash(b+2, 0, .9, 'D')
SWELL.append((at(B['fin']), 1.4, .9))

# ---------- FINAL: punk ----------
DB = dict(K='X.....x...x.....', S='....X.......X...')                 # D-beat
SK = dict(K='X...X...X...X...', S='..X...X...X...X.')                 # skank: snare di setiap "dan"
def riffbar(bar, v=1.0, strum=1.0):
    for q, c in bars[bar]['ch']:
        r = root(c); u0 = int(q*2); u1 = int(u0+bars[bar]['beats']*2/len(bars[bar]['ch']))
        n = pw(r) if r != 'Eb' else [51, 58, 63]
        for k in range(u0, u1): both(bar, k, .93, n, v if (k-u0) % 2 == 0 else v*.88); ba(bar, k, .93, (BN[r] if r != 'Eb' else 39), v*.95)
b = B['fin']
for i in range(16):
    riffbar(b+i)
    if i < 12: drums(b+i, 1, **DB, O='x...x...x...x...' if i % 4 != 3 else 'x...x...x.......')
    else:
        drums(b+i, 1, **(SK if i < 15 else dict(K='X...X...X...X...', S='X.x.X.x.XxXxXxXx')), C='X.......X.......' if i % 2 == 0 else 'x.......x.......')
        for k in range(16):                               # motif nama diteriakkan gitar, tremolo
            n = [[74,74,82,81],[74,74,77,76],[82,82,81,81],[79,79,75,75]][i-12][k//4]; g('LD', b+i, k*.5, .55, [n], .85)
    if i < 12:
        for u in (0, 2, 4, 6): DR.append((at(b+i, u), 'C' if (i+u//4) % 2 == 0 else 'D', 1 if u == 0 and i % 2 == 0 else .62))
    if i in (3, 7): roll(b+i, 6, 8, .5, .7, 1)
    if i == 11: roll(b+i, 4, 8, .5, .6, 1);
both(B['fin2'], 0, 1.2, pw('A'), 1); ba(B['fin2'], 0, 1.2, 'A', 1); crash(B['fin2'], 0, 1); DR.append((at(B['fin2']), 'K', 1)); DR.append((at(B['fin2']), 'S', 1))

b = B['fin3']
for i in range(8):                                        # setengah tempo: jatuh sebentar sebelum lari terakhir
    c = bars[b+i]['ch'][0][1]; r = root(c); n = pw('Fh' if r == 'F' else r)
    both(b+i, 0, 7.8, n, .96 if i % 2 == 0 else .9); ba(b+i, 0, 2.9, r, .92); ba(b+i, 3, 2.9, r, .8); ba(b+i, 6, 1.9, r, .85); organ(b+i, 0, 8, ORGH[c], .5, 'l')
    g('CL', b+i, 0, 7.8, CH3[c], .66)
    if i < 6: drums(b+i, .95, K='X.....x.........', S='........X.......', O='x...x...x...x...')
    else: drums(b+i, .95, K='X...x...X...x...', S='x...x...x.x.x.x.' if i == 6 else 'x.x.x.x.xxxxXXXX', O='x...x...x...x...')
    if i in (0, 2, 4, 6): crash(b+i, 0, 1, 'C' if i % 4 == 0 else 'D')
for i in range(8, 12):
    riffbar(b+i); drums(b+i, 1, **SK, C='X.......x.......' if i % 2 == 0 else 'x.......x.......')
    n = [74, 72, 70, 69][i-8]
    for k in range(16): g('LD', b+i, k*.5, .55, [n, n+12], .7)
for u in (0, 3, 6): both(b+12, u, 2.7 if u < 6 else 1.8, pw('G'), 1); ba(b+12, u, 2.7 if u < 6 else 1.8, 'G', 1); DR.append((at(b+12, u), 'K', 1)); DR.append((at(b+12, u), 'S', 1)); crash(b+12, u, 1, 'C' if u != 3 else 'D')
both(b+13, 0, 7.7, pw('A'), 1); ba(b+13, 0, 7.7, 'A', 1); crash(b+13, 0, 1); crash(b+13, 0, 1, 'D'); DR.append((at(b+13), 'K', 1)); DR.append((at(b+13), 'S', 1)); organ(b+13, 0, 7.7, ORGH['A'], .6, 'l')
roll(b+13, 2, 7.5, .5, .5, 1); roll(b+13, 2, 7.5, 1, .6, 1, 'F')

# ---------- OUTRO: piano, makin jarang ----------
for part, i0 in (('out1', 0), ('out2', 8)):
    b = B[part]
    for i in range(8):
        c = bars[b+i]['ch'][0][1]; v = ORGV[c]; lo = S.midi(v[0]); w = [S.midi(n) for n in v[1:]]; k = (i0+i)/15
        pn(b+i, 0, 6.5, [lo-12, lo] if (i % 2 == 0 and i0 == 0) else [lo], .50-.20*k)
        if i0 == 0: pn(b+i, 2, 3, w[-2:], .30-.10*k); pn(b+i, 4, 3, w[-1:], .24-.08*k)
        elif i % 2 == 0: pn(b+i, 2, 4, w[-1:], .22-.06*k)
    if i0 == 0: organ(b, 0, 24, ['D2'], .3, 'p'); organ(b, 0, 24, ['A3'], .14)
b = B['out3']; candle(b, .62, fade=True, stop_at=43)
for i, c in enumerate(['F','C/E','Dm','A/C#','Bb','F/A','Gm']): pn(b+i, 0, 6.5, [S.midi(ORGV[c][0])], .26-.015*i)
b = B['end']; pn(b, 2, 14, ['D3','D4'], .34); pn(b+1, 2, 14, ['Bb3','Bb4'], .30)      # motif nama, nada terakhirnya (A) tidak pernah datang

if __name__ == '__main__':
    print('drum', len(DR), '| bas', len(BS), '| organ', len(OR), '| piano', len(PN), '| kotak musik', len(MB), '| gitar', {k: len(v) for k, v in GT.items()})
