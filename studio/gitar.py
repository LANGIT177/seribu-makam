# -*- coding: utf-8 -*-
"""Gitar: sinyal langsung (DI) per senar dari sampel CC0, lalu ampli dan kabinet hasil rekaman alat asli."""
import numpy as np, soundfile as sf, soxr, glob, re, os
from scipy.signal import oaconvolve, resample_poly
from dsp import SR, hp, lp, peq, shelf, db
from lokasi import SAMPEL
import ampli
FSBS = SAMPEL+'/fsbs/EGuitarFSBS-direct SFZ+FLAC-20220911/samples/bridge/'
BG = SAMPEL+'/bg/Samples/'
CAB = SAMPEL+'/cabs/'; NAM = SAMPEL+'/nam/'
NN = {'C':0,'DB':1,'C#':1,'D':2,'EB':3,'D#':3,'E':4,'F':5,'GB':6,'F#':6,'G':7,'AB':8,'G#':8,'A':9,'BB':10,'A#':10,'B':11}

# ---------- peta sampel: (gitar, kelas kuat) -> {midi: [file]} ----------
PETA = {}
def _isi():
    for p in sorted(glob.glob(FSBS+'*.flac')):
        m = re.match(r'([A-G]#?)(\d)_s\d(_soft)?_\d+', os.path.basename(p)); PETA.setdefault(('fsbs', 'mf' if m[3] else 'f'), {}).setdefault(NN[m[1]]+12*(int(m[2])+1), []).append(p)
    for g in ('black', 'green'):
        for p in sorted(glob.glob(BG+g+'/ord/*.wav')):
            m = re.match(r'twang_([a-g]b?)(\d)_(f|mf|p)_rr\d', os.path.basename(p)); PETA.setdefault((g, m[3]), {}).setdefault(NN[m[1].upper()]+12*int(m[2]), []).append(p)   # nama nada ditulis satu oktaf di atas bunyinya
        for p in sorted(glob.glob(BG+g+'/hammer/*.wav')):
            m = re.match(r'hammer\w*_([a-g]b?)(\d)(?:_\w+)?_rr\d', os.path.basename(p))
            if m: PETA.setdefault((g, 'ham'), {}).setdefault(NN[m[1].upper()]+12*int(m[2]), []).append(p)
_isi()

_MENTAH, _SIAP = {}, {}
def _nada(x, sr, g):                                       # nada dasar terukur, rata-rata berbobot empat harmonik pertama
    a = int(.25*sr); n = min(int(.6*sr), len(x)-a-1)
    if n < .15*sr: a = int(.06*sr); n = len(x)-a-1
    X = np.abs(np.fft.rfft(x[a:a+n]*np.hanning(n), 1 << 18)); f = np.fft.rfftfreq(1 << 18, 1/sr); e = []
    for h in (1, 2, 3, 4):
        m = (f > g*h*.965) & (f < g*h*1.035); i = int(np.argmax(np.where(m, X, 0))); e.append((f[i]/h, X[i]))
    return sum(a*b for a, b in e)/sum(b for a, b in e)
def _baca(p, midi):
    if p not in _MENTAH:
        x, sr = sf.read(p); x = x if x.ndim == 1 else x.mean(1); m = np.abs(x).max(); on = int(np.argmax(np.abs(x) > .12*m)); cents = 1200*np.log2(_nada(x[on:], sr, 440*2**((midi-69)/12))/(440*2**((midi-69)/12)))
        a = max(0, on-int(.004*sr)); x = x[a:a+int(9*sr)]; x = soxr.resample(x, sr, SR) if sr != SR else x; x = hp(x, 45, 1); k = int(.0015*SR); x[:k] *= np.linspace(0, 1, k); r = np.sqrt((x[int(.03*SR):int(.35*SR)]**2).mean()); _MENTAH[p] = (x/r*.12, float(np.clip(cents, -60, 60)))
    return _MENTAH[p]
ONSET = int(.004*SR)
def ambil(git, dyn, midi, urut, sen=0.0):
    """satu petikan senar: sampel terdekat, disetel ke nada yang diminta (sen = geseran kecil)"""
    d = PETA.get((git, dyn)) or PETA[(git, 'f')]; k = min(d, key=lambda m: (abs(m-midi)-(.3 if m < midi else 0), m)); p = d[k][urut % len(d[k])]; key = (p, midi, round(sen))
    if key not in _SIAP:
        x, c = _baca(p, k); s = midi-k+(sen-c)/100; _SIAP[key] = soxr.resample(x, SR*2**(s/12), SR).astype(np.float32) if abs(s) > .003 else x.astype(np.float32)
    return _SIAP[key]

# ---------- palm mute ----------
# Redaman per pita diukur dari petikan palm mute sungguhan (dB pada 10, 20, 40, 70, 100, 150, 200, 300, 400, 600 ms).
RT = np.array([0, 10, 20, 40, 70, 100, 150, 200, 300, 400, 600, 1200])/1000
RF = np.array([40, 110, 250, 520, 1050, 2100, 4200, 12000.])
RD = np.array([[0, 0, 0, -2, -3, -4, -6, -7, -9, -12, -18, -36], [0, 0, 0, -2, -3, -4, -6, -7, -9, -12, -18, -36], [-1, -3, -4, -6, -10, -13, -18, -19, -24, -30, -38, -60], [-1, -4, -5, -12, -21, -27, -34, -38, -45, -49, -56, -70],
               [-1, -2, -4, -12, -25, -33, -43, -47, -53, -57, -62, -75], [-1, -3, -7, -15, -31, -39, -45, -50, -53, -56, -60, -75], [-2, -5, -9, -18, -32, -39, -45, -49, -52, -55, -60, -75], [-2, -5, -9, -18, -32, -39, -45, -49, -52, -55, -60, -75]], float)
def redam(x, kuat=1.0):
    n = 1024; h = 128; x = np.concatenate([np.zeros(n//2), x[:int(.9*SR)].astype(float), np.zeros(n)]); w = np.hanning(n+1)[:-1]; m = (len(x)-n)//h; f = np.fft.rfftfreq(n, 1/SR); i = np.arange(m)[:, None]*h+np.arange(n)[None]
    X = np.fft.rfft(x[i]*w, axis=1); t = np.maximum(0, np.arange(m)*h/SR-.004); D = np.stack([np.interp(t, RT, r) for r in RD], 1); lf = np.log(np.maximum(f, 20)); j = np.clip(np.searchsorted(np.log(RF), lf)-1, 0, len(RF)-2); a = np.clip((lf-np.log(RF)[j])/(np.log(RF)[j+1]-np.log(RF)[j]), 0, 1)
    G = D[:, j]*(1-a)+D[:, j+1]*a; Y = np.fft.irfft(X*10**(G*kuat/20), axis=1)*w; y = np.zeros(len(x))
    for q in range(m): y[q*h:q*h+n] += Y[q]
    return (y[n//2:]/1.5/(n/h/4)).astype(np.float32)
_PM = {}
def ambil_pm(git, midi, urut, sen, kuat):
    k = (git, midi, urut % 4, round(sen), round(kuat, 1))
    if k not in _PM: _PM[k] = redam(ambil(git, 'f', midi, urut, sen), kuat)
    return _PM[k]

# ---------- memainkan kejadian ----------
BUKA = [38, 45, 50, 55, 59, 64]                            # senar terbuka, drop D
def _senar(nada, petik):
    if not petik: return list(range(len(nada)))
    if len(nada) == 1: return [max(i for i, b in enumerate(BUKA) if b <= nada[0]+.01)]
    return [5-(len(nada)-1-i) for i in range(len(nada))]
def main(ev, git, N, seed, jit=.0035, geser=0.0, pm=1.0, sen=2.2, petik=False):
    """ev: [(detik, lama, [nada], kuat, 'o' terbuka | 'm' palm mute)]. Tiap senar hanya bisa berbunyi satu nada pada satu saat."""
    r = np.random.default_rng(seed); out = np.zeros(N, np.float32); ev = sorted(ev, key=lambda e: e[0]); senar = [[] for _ in range(6)]; akhir = -9; naik = False
    tetap = r.normal(0, sen*.6, 6); urut = {}
    for t, d, nada, v, art in ev:
        rapat = t-akhir < .145; naik = (not naik) if rapat else False; akhir = t; t0 = t+geser+r.normal(0, jit); n = len(nada); jeda = (.0035 if d < .5 else .0065)*r.uniform(.7, 1.35); vv = v*r.uniform(.94, 1.05)*(.93 if naik else 1)
        for k, (m, s) in enumerate(zip(sorted(nada), _senar(sorted(nada), petik))):
            u = (n-1-k if naik else k)*jeda; senar[s].append((t0+u, d-u*.5, m, vv*(1.0 if k == 0 else .94), art, naik))
    for s, notes in enumerate(senar):
        for q, (t, d, m, v, art, up) in enumerate(notes):
            nx = notes[q+1][0] if q+1 < len(notes) else 1e9; urut[(m, art)] = urut.get((m, art), int(r.integers(4)))+1; dyn = 'f' if v > .55 or art == 'm' else 'mf'; c = tetap[s]+r.normal(0, sen)
            x = ambil_pm(git, m, urut[(m, art)], c, pm*r.uniform(.9, 1.1)) if art == 'm' else ambil(git, dyn, m, urut[(m, art)], c)
            L = min(len(x), int((min(d, nx-t)+.06)*SR)); x = x[:L].copy(); stop = min(d, nx-t-.0025); f = .006 if nx-t <= d+.03 else .028      # dipetik ulang: senar dipotong pick; dilepas: diredam jari
            i = max(1, int(stop*SR)); j = min(L, i+int(f*SR)); x[i:j] *= np.cos(np.linspace(0, np.pi/2, max(1, j-i)))**2; x[j:] = 0
            if up: x = x-.25*lp(x, 300, 1)
            g = (v**.9)*(1.25 if art == 'm' else 1); i = int(round(t*SR))-ONSET; a = max(0, -i); b = min(len(x), N-i)
            if b > a: out[i+a:i+b] += x[a:b]*g
    return out
def gerbang(ev, N, geser=0.0, buka=.006, tutup=.045):
    """membisukan dengung ampli saat gitar tidak dimainkan"""
    g = np.zeros(N, np.float32)
    for t, d, *_ in ev: g[max(0, int((t+geser-.012)*SR)):min(N, int((t+geser+d+.035)*SR))] = 1
    w = int(tutup*SR); k = np.hanning(w); return np.convolve(g, k/k.sum(), 'same').astype(np.float32)**.5

# ---------- kabinet ----------
_IR = {}
def ir(nama):
    if nama not in _IR:
        x, sr = sf.read(CAB+nama); x = x if x.ndim == 1 else x[:, 0]; x = soxr.resample(x, sr, SR); x = x[:int(.16*SR)]; on = int(np.argmax(np.abs(x) > .05*np.abs(x).max())); x = x[max(0, on-8):]; k = int(.02*SR); x[-k:] *= np.linspace(1, 0, k)
        X = np.abs(np.fft.rfft(x, 1 << 16)); f = np.fft.rfftfreq(1 << 16, 1/SR); _IR[nama] = x/np.sqrt((X[(f > 200) & (f < 4000)]**2).mean())
    return _IR[nama]
def kabinet(x, mik):
    """mik: [(file respons, dB)] mikrofon yang dicampur"""
    y = np.zeros(len(x))
    for n, g in mik: y += oaconvolve(x, ir(n))[:len(x)]*db(g)
    return y
def rig(di, amp, mik, masuk=0.0, tajam=0.0, hp_depan=70, boost=None):
    """DI -> (pedal) -> ampli -> kabinet. masuk: dB ke ampli"""
    x = hp(di.astype(float), hp_depan, 2)*db(masuk)
    if boost: x = ampli.jalankan(NAM+boost, x)
    y = ampli.jalankan(NAM+amp, x); y = hp(y, 25, 2); y = kabinet(y, mik); return y if not tajam else shelf(y, 3200, tajam)
