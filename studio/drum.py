# -*- coding: utf-8 -*-
"""Drum: Naked Drums (Yamaha Recording Custom, snare Pearl 13x6,5, simbal Sabian), 10 variasi pukulan, tiap mikrofon dirender terpisah."""
import numpy as np, soundfile as sf, soxr
from dsp import SR, taruh, db
import kit
P = kit.peta()
UTAMA = {'Kick': 'kin', 'Snare1': 'st1', 'Snare2': 'st1', 'Tom1': 'tom', 'Tom2': 'tom', 'Tom3': 'tom', 'Tom4': 'tom', 'Tom5': 'tom'}
REF = {}
def _lev(nama, lay):                                       # keras rata-rata satu lapisan, dipakai untuk menyamakan antar lapisan
    k = (nama, lay)
    if k not in REF:
        m = UTAMA.get(nama.split('/')[0], 'oh'); e = []
        for r in list(P[nama][lay])[:5]: x, sr = sf.read(P[nama][lay][r][m][0], always_2d=True); e.append((x[:int(.09*sr)]**2).mean())
        REF[k] = 10*np.log10(np.mean(e)+1e-12)
    return REF[k]
def kurva(v): return 30*np.log10(max(v, .03))              # kuat 0..1 menjadi dB
def nyatakan(ev, seed=7):
    """Ubah huruf aransemen menjadi pukulan nyata: [(detik, 'Kit/Artikulasi', lapisan, variasi, dB, potong)]"""
    r = np.random.default_rng(seed); out = []; last = {}; rr = {}; ev = sorted(ev); hat = [t for t, p, v in ev if p in 'HJO']; tangan = 0; ts = -9
    for t, p, v in ev:
        if p in 'TF':                                      # rol tom turun: tom tinggi ke rendah, floor bergantian
            dekat = t-last.get(p, -9) < .34; last[p] = t; tangan = (1-tangan) if dekat else 0
            nama = ('Tom2' if tangan == 0 else 'Tom3') if p == 'T' else ('Tom5' if tangan == 0 else 'Tom4'); nama += '/Center'
        else:
            nama = {'K':'Kick/Center','S':'Snare2/Center','R':'Snare2/Center','H':'Hats/Closed','J':'Hats/Half','O':'Hats/Open','C':'Crash1/Edge','D':'Crash2/Edge','Y':'Ride/Bow'}[p]
            if p == 'S': tangan = (1-tangan) if t-ts < .2 else 0; ts = t
        vv = float(np.clip(v*(1+r.normal(0, .035))*(.90 if (p in 'STF' and tangan) else 1), .04, 1.0)); mid = int(np.clip(vv*127, 1, 127))
        lay = next(l for l in sorted(P[nama]) if l[0] <= mid <= l[1]); pil = [q for q in P[nama][lay] if q not in rr.get(nama, [])]; q = pil[int(r.integers(len(pil)))]; rr[nama] = (rr.get(nama, [])+[q])[-4:]
        g = kurva(vv)+float(r.normal(0, .35)); tt = t+float(np.clip(r.normal(0, .0024), -.006, .006))+(.0015 if p == 'S' else 0); pot = None
        if p in 'JO': nx = next((h for h in hat if h > t+.03), None); pot = (nx-t) if nx and nx-t < 2.5 else None
        out.append((tt, nama, lay, q, g, pot))
        if p == 'R': out.append((tt, 'Snare1/Sidestick', (1, 127), 1+int(r.integers(10)), g-10, None))         # klik rim seperti pahat
    return out
def render(ev, N, mic, pilih=None, ekor=6.0):
    """satu mikrofon untuk semua pukulan. pilih: awalan nama kit yang dipakai"""
    st = mic in ('oh', 'fr', 'ms', 'chn'); buf = np.zeros((N, 2) if st else N, np.float32); ch = {}
    for t, nama, lay, q, g, pot in ev:
        if pilih and not nama.startswith(pilih): continue
        d = P[nama][lay].get(q, {}).get(mic)
        if d is None: continue
        f, vol, sen = d; k = f
        if k not in ch:
            x, sr = sf.read(f, dtype='float32', always_2d=True); x = soxr.resample(x, sr*2**(sen/1200), SR)[:int(ekor*SR)]; m = min(len(x), int(.25*SR)); x[-m:] *= np.linspace(1, 0, m)[:, None]; a = int(.0004*SR); x[:a] *= np.linspace(0, 1, a)[:, None]; ch[k] = x if st else x[:, 0]
        x = ch[k]; G = g+(_lev(nama, sorted(P[nama])[-1])-_lev(nama, lay))+(0 if nama.startswith('Kick') and mic in ('oh', 'cr', 'fr', 'ms') else 0)
        if nama.startswith('Hats') : G += P[nama][lay][q][mic][1]
        if pot: L = min(len(x), int((pot+.012)*SR)); x = x[:L].copy(); m = min(L, int(.014*SR)); x[-m:] *= (np.linspace(1, 0, m)**1.5)[:, None] if st else np.linspace(1, 0, m)**1.5
        taruh(buf, x, round(t*SR), db(G))
    return buf
