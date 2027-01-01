# -*- coding: utf-8 -*-
"""Gitar pemandu melodi: satu petikan per suku kata, nada yang diteruskan digeser tanpa dipetik ulang, lalu lewat ampli sungguhan."""
import numpy as np
from numba import njit
from dsp import SR, hp, lp, peq, db
import gitar as G, lagu as S
@njit(cache=True)
def _baca(s, ph):                                          # interpolasi kubik
    n = len(ph); o = np.zeros(n, np.float32); L = len(s)
    for i in range(n):
        j = int(ph[i]); f = ph[i]-j
        if j < 1 or j+2 >= L: continue
        a, b, c, d = s[j-1], s[j], s[j+1], s[j+2]; o[i] = b+.5*f*(c-a+f*(2*a-5*b+4*c-d+f*(3*(b-c)+d-a)))
    return o
KUAT = {'': .78, 'b': 1.0, 's': 1.12, 'c': .66, 'r': .44, 'w': .26}      # keras petikan menurut warna suara
GAIN = {'': .55, 'b': .85, 's': 1.0, 'c': .5, 'r': .12, 'w': .04}        # seberapa kotor amplinya
VIB = {'': 13, 'b': 24, 's': 40, 'c': 22, 'r': 9, 'w': 3}                # getaran, sen
def render(bahasa, N, seed=21):
    r = np.random.default_rng(seed); x = np.zeros(N, np.float32); kotor = np.zeros(N, np.float32); ev = []
    suku = [dict(y, awal=(i == 0)) for l in S.BAHASA[bahasa] for w in l['words'] for i, y in enumerate(w)]; q = 0
    while q < len(suku):                                   # kumpulkan satu petikan beserta nada sambungannya
        k = q+1
        while k < len(suku) and suku[k]['sambung']: k += 1
        ev.append(suku[q:k]); q = k
    for i, g in enumerate(ev):
        y = g[0]; f = y['f']; fk = g[-1]['f']; t0, t1 = y['t0'], g[-1]['t1']; nx = ev[i+1][0]['t0'] if i+1 < len(ev) else t1+9; leg = nx-t1 < .03; tahan = (t1-t0) if leg else (t1-t0)*.97
        n = int((tahan+(.012 if leg else .11))*SR); tm = np.arange(n)/SR; p = np.full(n, float(y['n']))
        pv = ev[i-1][-1] if i else None
        if pv and t0-pv['t1'] < .04 and pv['n'] != y['n'] and not y['awal']: p += (pv['n']-y['n'])*np.exp(-tm/.014)
        elif f in 'bs' and f: p -= (.55 if f == 'b' else 1.8)*np.exp(-tm/(.035 if f == 'b' else .055))
        for a, b in zip(g, g[1:]): p += (b['n']-a['n'])/(1+np.exp(np.clip(-(tm-(b['t0']-t0))/.011, -50, 50)))      # geser
        dep = VIB[fk]/100; p += dep*(.5+.5*np.sin(2*np.pi*5.3*tm-1.57+r.uniform(-.4, .4)))*np.clip((tm-.17)/.25, 0, 1)
        if fk == 's' and tahan > .9: p -= 2.6*np.clip((tm-tahan*.80)/(tahan*.20), 0, 1)**2
        if f == 'c' and tahan > .35: p += 12*np.exp(-((tm-min(.30, tahan*.42))/.022)**2)*.5
        git = 'fsbs' if f in ('r', 'w') else 'black'; dyn = 'mf' if f in ('', 'r', 'w', 'c') else 'f'; d = G.PETA[(git, dyn)]; k = min(d, key=lambda m: (abs(m-y['n']), m)); s, sen = G._baca(d[k][i % len(d[k])], k)
        rate = 2**((p-k-sen/100)/12); o = _baca(s.astype(np.float32), np.cumsum(rate)+1); e = np.sqrt(np.convolve(o**2, np.ones(1440)/1440, 'same'))+1e-4; o = o*np.minimum(7, (.125/e)**(.62 if tahan > .4 else .35))      # sustain
        m = int(tahan*SR); env = np.ones(n, np.float32); env[m:] = np.cos(np.linspace(0, np.pi/2, n-m))**2; v = KUAT[f]*(1 if y['awal'] else .84)*r.uniform(.96, 1.04)
        if f in ('r', 'w'): env *= 1-np.exp(-tm/.006)
        if fk == 's': env *= 1+.12*np.clip(tm/.5, 0, 1)
        if g[-1]['f'] != f: env *= np.interp(tm, [0, g[-1]['t0']-t0, g[-1]['t0']-t0+.08], [1, 1, KUAT[fk]/KUAT[f]])
        a = int(round(t0*SR)); b = min(N, a+n); x[a:b] += (o*env)[:b-a]*v; kotor[a:] = GAIN[f]
        if g[-1]['f'] != f: kotor[int(g[-1]['t0']*SR):] = GAIN[fk]
    return x, lp(kotor, 7, 1).astype(np.float32)
MIK_A = [('Kalthallen/030c-SM7-V30-4x12.wav', 0), ('Kalthallen/006c-SM57-V30-4x12.wav', -5)]; MIK_B = [('Kalthallen/028c-SM7-V30-4x12.wav', 0), ('Kalthallen/015c-MD421-V30-4x12.wav', -4)]
def suara(bahasa, N):
    x, k = render(bahasa, N); k = np.clip(k, 0, 1)
    b = G.rig(x, 'Tim R Fender TwinVerb Vibrato Bright.nam', MIK_A, -4, hp_depan=90); c = G.rig(x, "Tim R JCM2000 L2 G6 805'd.nam", MIK_B, -6, hp_depan=120)
    nb = np.sqrt((b[x != 0]**2).mean()); nc = np.sqrt((c[x != 0]**2).mean()); w = np.clip((k-.08)/.5, 0, 1); lv = lp(np.abs(x), 6, 1); jaga = np.clip(lv/.004, 0, 1)      # bersih saat lembut, kotor saat memuncak
    y = b/nb*np.cos(w*np.pi/2)*(.55+.9*k)+c/nc*np.sin(w*np.pi/2)*(.62+.42*k)*jaga
    return peq(hp(y*.1, 170, 2), 1700, .8, 2.0).astype(np.float32)
