# -*- coding: utf-8 -*-
"""Bas, organ, piano, kotak musik, dan simbal yang membesar. Semuanya dari rekaman instrumen asli."""
import numpy as np, soundfile as sf, soxr, glob, re, os
from dsp import SR, hp, lp, peq, shelf, taruh, db
from lokasi import SAMPEL
from gitar import _nada
V = SAMPEL+'/vcsl/'
PC = {'C':0,'DB':1,'C#':1,'D':2,'EB':3,'D#':3,'E':4,'F':5,'GB':6,'F#':6,'G':7,'AB':8,'G#':8,'A':9,'BB':10,'A#':10,'B':11}

# ---------- bas: Growlybass (Squier Jazz Bass, senar roundwound) ----------
def bas(ev, N, seed=3):
    idx = {}; r = np.random.default_rng(seed)
    for p in glob.glob(SAMPEL+'/growly/sustain/*.wav'):
        m = re.match(r'([a-g]b?)(\d)_(pp|p|f|ff)_rr(\d)', os.path.basename(p)); idx.setdefault(m[3], {}).setdefault(PC[m[1].upper()]+12*int(m[2]), []).append(p)   # nama nada satu oktaf di atas bunyinya
    siap, out, urut = {}, np.zeros(N, np.float32), {}; ev = sorted(ev, key=lambda e: e[0])
    for i, (t, d, n, v, a) in enumerate(ev):
        D = idx['ff' if v > .8 else 'f']; k = min(D, key=lambda q: (abs(q-n), q > n)); urut[n] = urut.get(n, int(r.integers(4)))+1; p = sorted(D[k])[urut[n] % len(D[k])]
        if (p, n) not in siap:
            x, sr = sf.read(p); x = x if x.ndim == 1 else x.mean(1); on = int(np.argmax(np.abs(x) > .1*np.abs(x).max())); g = 440*2**((k-69)/12); c = float(np.clip(1200*np.log2(_nada(x[on:], sr, g)/g), -40, 40)); x = x[max(0, on-int(.003*sr)):]; x = soxr.resample(x, sr*2**((n-k-c/100)/12), SR); q = int(.0012*SR); x[:q] *= np.linspace(0, 1, q); siap[(p, n)] = (x/np.sqrt((x[int(.04*SR):int(.4*SR)]**2).mean())*.12).astype(np.float32)
        x = siap[(p, n)]; nx = ev[i+1][0]-t if i+1 < len(ev) else 9; s = min(d, nx-.003); f = .007 if nx <= d+.03 else .045; L = min(len(x), int((s+f)*SR)); x = x[:L].copy(); j = min(L-1, max(1, int(s*SR))); x[j:] *= np.cos(np.linspace(0, np.pi/2, L-j))**2
        taruh(out, x, round((t+r.normal(0, .0022))*SR)-int(.003*SR), v**.8*r.uniform(.95, 1.05))
    return out

# ---------- organ pipa gereja (VCSL) ----------
def organ(ev, N, stop):
    """nada yang diulang tanpa jeda disambung, dan ekor ruangannya diambil dari rekaman pelepasan tuts yang asli"""
    fd, pat = {'l': ('Loud', 'Rode_Man3Open'), 'q': ('Quiet', 'NT5_Man3Quiet'), 'p': ('Loud Pedal', 'Rode_Pedal')}[stop]; idx = {}
    for p in glob.glob(V+'Aerophones/Edge-blown Aerophones/Pipe Organ/'+fd+'/*.wav'): m = re.search(r'_([A-G]#?)(\d)(?:_rr1)?\.wav', p); idx[PC[m[1]]+12*(int(m[2])+2)] = p
    nada = {}
    for t, d, n, v, s in ev:
        if s != stop: continue
        while n < min(idx)-2: n += 12
        while n > max(idx)+2: n -= 12
        nada.setdefault(n, []).append([t, t+d, v])
    out = np.zeros((N, 2), np.float32); mentah = {}
    for n, L in nada.items():
        L.sort(); ikat = []
        for t0, t1, v in L:
            if ikat and t0-ikat[-1][1] < .05: ikat[-1][1] = max(ikat[-1][1], t1); ikat[-1][2].append((t0, v))
            else: ikat.append([t0, t1, [(t0, v)]])
        k = min(idx, key=lambda q: (abs(q-n), q > n))
        if n not in mentah:
            x, sr = sf.read(idx[k], dtype='float32', always_2d=True); x = soxr.resample(x, sr*2**((n-k)/12), SR); m = np.abs(x).max(1); on = int(np.argmax(m > m.max()*.12)); x = x[max(0, on-int(.05*SR)):]
            e = np.sqrt(np.convolve((x**2).sum(1), np.ones(4800)/4800, 'same')); md = np.median(e[SR:5*SR]); lep = int(np.where(e > md*.5)[0][-1])-int(.06*SR); mentah[n] = (x/np.sqrt((x[SR:5*SR]**2).sum(1).mean()), lep)
        x, lep = mentah[n]
        for t0, t1, vs in ikat:
            L0 = int((t1-t0)*SR); tahan = min(lep-int(.3*SR), 9*SR)
            if L0 <= tahan: y = x[:L0].copy()
            else:                                          # nada panjang: disambung mulus dari bagian tengah sampel
                y = x[:tahan].copy(); f = int(.8*SR); a = int(2.0*SR)
                while len(y) < L0: z = x[a:tahan].copy(); w = np.linspace(0, 1, f)[:, None]; y[-f:] = y[-f:]*np.sqrt(1-w)+z[:f]*np.sqrt(w); y = np.concatenate([y, z[f:]])
                y = y[:L0]
            g = np.interp(np.arange(len(y))/SR+t0, [q[0]+.05 for q in vs]+[t1], [q[1] for q in vs]+[vs[-1][1]])[:, None]; y *= g; ek = x[lep:lep+int(1.6*SR)].copy(); f = min(int(.035*SR), len(y), len(ek)); w = np.linspace(0, 1, f)[:, None]
            z = np.zeros((len(y)+len(ek)-f, 2), np.float32); z[:len(y)] = y; z[len(y)-f:len(y)] *= np.sqrt(1-w); ek[:f] *= np.sqrt(w); z[len(y)-f:] += ek*vs[-1][1]; taruh(out, z, round(t0*SR)-int(.05*SR), .06)
    return out

# ---------- piano: Salamander Grand Piano (Yamaha C5, 16 lapis kekuatan) ----------
LAPIS = [26, 34, 36, 43, 46, 50, 56, 64, 72, 80, 88, 96, 104, 112, 120, 127]
def piano(ev, N, seed=5):
    D = SAMPEL+'/sala/Samples/'; idx = {}; r = np.random.default_rng(seed)
    for p in glob.glob(D+'*v1.flac'):
        m = re.match(r'([A-G]#?)(\d)v1\.flac', os.path.basename(p))
        if m: idx[PC[m[1]]+12*(int(m[2])+1)] = m[1]+m[2]
    out = np.zeros((N, 2), np.float32); mentah = {}; ev = sorted(ev); dasar = sorted({round(e[0], 2) for e in ev if e[2] < 58})
    for t, d, n, v in ev:
        ve = float(np.clip(26+112*v*r.uniform(.96, 1.04), 8, 127)); l = next(i for i, b in enumerate(LAPIS) if ve <= b); k = min(idx, key=lambda q: (abs(q-n), q > n))
        if (k, l, n) not in mentah:
            x, sr = sf.read(D+f'{idx[k]}v{l+1}.flac', dtype='float32', always_2d=True); m = np.abs(x).max(1); on = int(np.argmax(m > m.max()*.08)); x = x[max(0, on-int(.004*sr)):]; x = soxr.resample(x, sr*2**((n-k)/12), SR) if n != k or sr != SR else x; x = x.copy(); x[:96] *= np.linspace(0, 1, 96)[:, None]; mentah[(k, l, n)] = x
        x = mentah[(k, l, n)]; nx = next((q for q in dasar if q > t+.25), t+d+1.2); s = max(d, min(nx-t+.10, d+1.6)); f = .32; L = min(len(x), int((s+f*3)*SR)); y = x[:L].copy(); j = min(L-1, int(s*SR)); y[j:] *= np.exp(-np.arange(L-j)/SR/(f*.55))[:, None]      # pedal ditahan sampai bas berikutnya
        y[-240:] *= np.linspace(1, 0, 240)[:, None]; tengah = (LAPIS[l]+(LAPIS[l-1] if l else 1))/2; taruh(out, y, round((t+r.normal(0, .004))*SR)-int(.004*SR), (ve/tengah)**.8)
    return out
def pedal(waktu, N):
    """bunyi pedal piano yang sangat pelan, supaya bagian akhir terasa ada orangnya"""
    out = np.zeros((N, 2), np.float32)
    for i, t in enumerate(waktu):
        x, sr = sf.read(SAMPEL+'/sala/Samples/pedal%s%d.flac' % ('D' if i % 2 == 0 else 'U', 1+i//2 % 2), dtype='float32', always_2d=True); taruh(out, x[:int(1.2*sr)]*np.linspace(1, 0, min(len(x), int(1.2*sr)))[:, None], round(t*SR))
    return out

# ---------- kotak musik: bilah logam dipetik (mbira) + glockenspiel lembut ----------
def kotak(ev, N, seed=9):
    """bilah lain yang ikut bergetar di rekaman mbira dihilangkan, supaya nadanya sejernih kotak musik"""
    r = np.random.default_rng(seed); K = V+'Idiophones/Plucked Idiophones/Kalimba, Kenya/Mbira6_Normal_MainSpirit_'; G = V+'Idiophones/Struck Idiophones/Glockenspiel/glock_'; A = {}; semua = [246, 281, 310, 371, 424, 499, 561, 632, 757, 808, 862, 922, 998, 1017]
    for n, f0 in [('B2_k8', 246), ('C#3_k7', 280), ('D#3_k6', 310), ('G#3_k11', 426), ('B3_k12', 499), ('C#4_k2', 561), ('F#4_k14', 755), ('A4_k1', 862)]:
        x, sr = sf.read(K+n+'_vl3_rr2.wav', always_2d=True); assert sr == SR
        for f in semua:
            if abs(f/f0-1) > .03 and abs(f/f0-2) > .03: x = peq(x, f, 9, -28)
        x = hp(x, f0*.8, 4); X = np.abs(np.fft.rfft(x[:SR].mean(1)*np.hanning(SR), 1 << 18)); f = np.fft.rfftfreq(1 << 18, 1/SR); m = (f > f0*.97) & (f < f0*1.03); A[69+12*np.log2(f[m][np.argmax(X[m])]/440)] = x.astype(np.float32)
    GL = {79.08: 'soft_G4_01', 84.12: 'soft_C5_02', 91.12: 'soft_G5_01', 96.15: 'soft_C6_01'}; out = np.zeros((N, 2), np.float32); siap = {}
    for t, n, v in sorted(ev):
        if n not in siap:
            s = r.normal(0, .035); k = min(A, key=lambda q: abs(q-n+2)); a = soxr.resample(A[k], SR*2**((n+s-k)/12), SR)[:int(2.6*SR)]; a = a/np.sqrt((a[:int(.10*SR)]**2).mean()); k = min(GL, key=lambda q: abs(q-n)); x, sr = sf.read(G+GL[k]+'.wav', dtype='float32', always_2d=True); x = hp(x, 300, 2).astype(np.float32); m = np.abs(x).max(1); on = int(np.argmax(m > m.max()*.2)); b = soxr.resample(x[max(0, on-30):], sr*2**((n+s-k)/12), SR)[:int(2.6*SR)]; b = b/np.sqrt((b[:int(.3*SR)]**2).mean())
            y = np.zeros((int(2.6*SR), 2), np.float32); y[:len(a)] += a*.72; y[:len(b)] += b*.62; y *= np.exp(-np.arange(len(y))/SR/.95)[:, None]; y[:90] *= (np.sin(np.linspace(0, np.pi/2, 90))**2)[:, None]; siap[n] = y
        p = .5+.16*np.sin(n*1.7); taruh(out, siap[n]*np.array([1.5-p, .5+p], np.float32), round((t+r.normal(0, .0055))*SR), .06*v**1.1*r.uniform(.9, 1.08))
    return hp(out, 260, 1).astype(np.float32)

# ---------- simbal membesar (crescendo mallet asli) ----------
def mengembang(ev, N):
    C = V+'Idiophones/Struck Idiophones/Suspended Cymbal '; F = ['1/susCymb1_cresc_2s', '2/susCymb2_cresc_2.5s2', '2/susCymb2_cresc_4s']; out = np.zeros((N, 2), np.float32)
    for i, (t, d, v) in enumerate(ev):
        x, sr = sf.read(C+F[2 if d > 2.2 else i % 2]+'.wav', dtype='float32', always_2d=True); x = soxr.resample(x, sr, SR); e = np.sqrt(np.convolve((x**2).mean(1), np.ones(4800)/4800, 'same')); pk = int(np.argmax(e)); a = max(0, pk-int(d*SR)); y = x[a:pk+int(.35*SR)].copy()/np.abs(x).max(); L = pk-a; y[:L] *= (np.linspace(0, 1, L)**1.4)[:, None]; m = len(y)-L; y[L:] *= np.cos(np.linspace(0, np.pi/2, m))[:, None]**2
        taruh(out, y, round(t*SR)-L, v)
    return hp(out, 300, 1).astype(np.float32)
