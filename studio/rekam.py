# -*- coding: utf-8 -*-
"""Render stem dari sampel CC0 (Virtuosity Drums, Black And Green Guitars, Black And Blue Basses, VSCO 2 CE)."""
import numpy as np, soundfile as sf, soxr, json, glob, os, re, sys, time
from scipy.signal import butter, sosfilt, resample_poly, oaconvolve
import lagu as S, aransemen as A
from lagu import B, at

from lokasi import KERJA, SAMPEL, STEM
SR = 44100; N = int((S.TOTAL+1.2)*SR); OUT = STEM+'/'; SMP = SAMPEL+'/'; rng = np.random.default_rng(1231)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'hp', fs=SR, output='sos'), x, axis=0)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'lp', fs=SR, output='sos'), x, axis=0)
def bp(x, a, b, o=1): return sosfilt(butter(o, [a, b], 'bp', fs=SR, output='sos'), x, axis=0)
def peq(x, f, q, db, fs=SR):
    a = 10**(db/40); w = 2*np.pi*f/fs; al = np.sin(w)/(2*q); c = np.cos(w)
    b = np.array([1+al*a, -2*c, 1-al*a]); d = np.array([1+al/a, -2*c, 1-al/a]); return sosfilt(np.concatenate([b/d[0], d/d[0]])[None], x, axis=0)
def shelf(x, f, db, hi=True, fs=SR):
    a = 10**(db/40); w = 2*np.pi*f/fs; al = np.sin(w)/2*np.sqrt(2); c = np.cos(w); s = 1 if hi else -1; r = 2*np.sqrt(a)*al
    b = np.array([a*((a+1)+s*(a-1)*c+r), -2*s*a*((a-1)+s*(a+1)*c), a*((a+1)+s*(a-1)*c-r)]); d = np.array([(a+1)-s*(a-1)*c+r, 2*s*((a-1)-s*(a+1)*c), (a+1)-s*(a-1)*c-r])
    return sosfilt(np.concatenate([b/d[0], d/d[0]])[None], x, axis=0)
def put(buf, x, t, g=1.0):
    i = int(round(t*SR));
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), len(buf)-i)
    if n > 0: buf[i:i+n] += x[:n]*g
def save(n, x): np.save(OUT+n+'.npy', x.astype(np.float32)); print('  %-6s puncak %.3f  rms %.4f' % (n, np.abs(x).max(), np.sqrt((x**2).mean())), flush=True)

# ---------- ruang ----------
def reverb_ir(rt, pre=.02, bright=5500, n_er=10, seed=0, wide=1.0):
    r = np.random.default_rng(seed); n = int((rt*1.25+pre)*SR); t = np.arange(n)/SR; o = np.zeros((n, 2))
    for c in range(2):
        w = r.standard_normal(n); lo = lp(w, 700, 1); mid = lp(hp(w, 700, 1), 3500, 1); hi = hp(w, 3500, 1)
        o[:, c] = lo*np.exp(-6.9*t/(rt*1.1)) + mid*np.exp(-6.9*t/rt) + .7*hi*np.exp(-6.9*t/(rt*.55))
        o[:, c] *= 1-np.exp(-t/.012)
    o = lp(o, bright, 1); o = np.vstack([np.zeros((int(pre*SR), 2)), o])[:n]
    for k in range(n_er):
        i = int((pre*.4+r.uniform(.004, .055))*SR); o[i, r.integers(2)] += r.uniform(.4, 1.1)*np.abs(o).max()*(1-k/n_er*.6)
    if wide < 1: m = o.mean(1, keepdims=True); o = m+(o-m)*wide
    return o/np.sqrt((o**2).sum(0).mean())
def wet(x, ir):
    if x.ndim == 1: x = np.stack([x, x], 1)
    return np.stack([oaconvolve(x[:, c], ir[:, c])[:len(x)] for c in range(2)], 1)

# ---------- ampli dan kabinet ----------
def minphase(points, n=2048, ripple=1.6, seed=0):
    f = np.fft.rfftfreq(n*4, 1/SR); lf = np.log(np.maximum(f, 12)); db = np.interp(lf, [np.log(p[0]) for p in points], [p[1] for p in points])
    r = np.random.default_rng(seed)
    for _ in range(26): c = np.log(r.uniform(180, 6500)); db += r.normal(0, ripple)*np.exp(-((lf-c)/r.uniform(.03, .09))**2)
    lm = db*np.log(10)/20; c = np.fft.irfft(lm); m = len(c); c[1:m//2] *= 2; c[m//2+1:] = 0; h = np.fft.irfft(np.exp(np.fft.rfft(c)))[:n]; h *= np.hanning(2*n)[n:]; return h
CAB = {
 'A': minphase([(20,-40),(60,-14),(85,-2),(115,3),(180,1),(320,-2),(480,-4),(800,-2.5),(1300,0),(2000,3),(2900,5.5),(3700,4),(4600,-1),(5400,-9),(6500,-20),(8500,-34),(12000,-50),(20000,-70)], seed=3),
 'B': minphase([(20,-40),(60,-13),(90,-1),(130,3),(200,0),(380,-4),(600,-3),(1000,0),(1700,3),(2500,4.5),(3300,5),(4200,2),(5000,-4),(6000,-14),(7500,-26),(9500,-38),(13000,-55),(20000,-70)], seed=8),
 'C': minphase([(20,-40),(70,-10),(100,0),(200,2),(400,0),(900,1),(1800,2),(3000,3),(4500,2),(6000,-2),(8000,-10),(11000,-22),(20000,-50)], ripple=1, seed=5),
}
def amp(x, d1, d2, cab, tight=110, push=1.1, bias=.14, warm=0):
    x = hp(x, tight, 2); x = x + push*bp(x, 480, 1500)
    u = resample_poly(x.astype(np.float32), 4, 1); sos = butter(1, 60, 'hp', fs=SR*4, output='sos').astype(np.float32)
    u = np.tanh(d1*u+bias)-np.tanh(bias); u = sosfilt(sos, u); u = np.tanh(d2*u); u = sosfilt(butter(2, 9500, 'lp', fs=SR*4, output='sos').astype(np.float32), u)
    y = resample_poly(u, 1, 4)[:len(x)].astype(np.float64); y = oaconvolve(y, CAB[cab])[:len(x)]
    if warm: y = shelf(y, 220, warm, hi=False)
    return y

# ---------- sampel gitar ----------
META = json.load(open(KERJA+'/gitar.json')); IDX = {}
for f, m in META.items():
    if m['burst'] == 0 and m['corr'] > .8 and abs(m['cents']) < 45: IDX.setdefault((m['g'], m['art'], 'f' if m['dyn'] in (None, 'f') else 'mf'), {}).setdefault(m['midi'], []).append(f)
RAW, CACHE, RR = {}, {}, {}
def gsample(g, art, dyn, note, det=0.0):
    d = IDX.get((g, art, dyn)) or IDX[(g, art, 'f')]; k = min(d, key=lambda m: (abs(m-note), m > note)); fs = sorted(d[k]); key = (g, art, dyn, note)
    j = RR.get(key, rng.integers(9)); RR[key] = j+1; f = fs[j % len(fs)]; ck = (f, note, round(det*2))
    if ck not in CACHE:
        if f not in RAW:
            x, sr = sf.read(SMP+'gitar-diperbaiki/'+f); on = META[f]['onset']; x = x[max(0, on-40):]; x = hp(x, 55, 1); x[:30] *= np.linspace(0, 1, 30); RAW[f] = x/np.sqrt((x[400:8000]**2).mean()+1e-9)*.11
        sh = note-k-META[f]['cents']/100+det/100; CACHE[ck] = soxr.resample(RAW[f], SR*2**(sh/12), SR).astype(np.float32) if abs(sh) > .005 else RAW[f].astype(np.float32)
    return CACHE[ck]
def env(n, dur, rel, damp=0):
    m = int(dur*SR); r = int(rel*SR); L = min(n, m+r); e = np.ones(L);
    if L > m: e[m:] = np.cos(np.linspace(0, np.pi/2, r))[:L-m]**2
    if damp: e *= np.exp(-np.arange(L)/SR/damp)
    return e
def strings(ev, g, jit, off=0.0, spread=.004, mute_lp=1500):
    x = np.zeros(N); mu = np.zeros(N); gate = np.zeros(N, np.float32)
    for t, d, notes, v, art in ev:
        t = t+off+rng.normal(0, jit); vv = v**1.25*rng.uniform(.93, 1.06)
        for k, n in enumerate(notes):
            s = gsample(g, 'stac' if art == 'm' else 'ord', 'f' if v > .55 or art == 'm' else 'mf', n, rng.normal(0, 3)); e = env(len(s), d, .018 if art == 'm' else .035, .10 if art == 'm' else 0)
            put(mu if art == 'm' else x, s[:len(e)]*e, t+k*spread*rng.uniform(.6, 1.3), vv*(1.35 if art == 'm' else 1)/np.sqrt(len(notes)))
        i, j = max(0, int((t-.004)*SR)), min(N, int((t+d+.05)*SR)); gate[i:j] = 1
    w = int(.012*SR); gate = np.convolve(gate, np.ones(w)/w, 'same')
    return x+lp(mu, mute_lp, 1)*1.5, gate

# ---------- drum ----------
VD = SMP+'virtuosity_drums/Samples/'; DC = {}
SHIFT = dict(K=-4, S=-2, R=-2, T=-4, F=-5, H=0, J=0, O=-1, C=-1, D=1, Y=0)
def dfile(p, v):
    r = 1+rng.integers(4)
    if p == 'K': return 'kick', 'kick_snon_vl%d_rr%d' % (4 if v > .78 else 3 if v > .5 else 2, r), ('kickmic','oh','room')
    if p == 'S': return 'snare', 'snare_center_vl%d' % int(np.clip(round(1+35*v**.75+rng.integers(-1, 2)), 1, 36)), ('snaremic','oh','room')
    if p == 'R': return 'snare', 'snare_rimshot_vl%d' % int(np.clip(round(12*v)-rng.integers(0, 2), 1, 12)), ('snaremic','oh','room')
    if p == 'T': return 'htom', 'htom_center_vl%d' % int(np.clip(round(1+15*v**.7-rng.integers(0, 2)), 1, 16)), ('snaremic','oh','room')
    if p == 'F': return 'ltom', 'ltom_center_vl%d' % int(np.clip(round(1+15*v**.7-rng.integers(0, 2)), 1, 16)), ('kickmic','oh','room')
    if p in 'HJO': return 'hh', 'hh_%s_vl%d_rr%d' % ({'H':'closed','J':'half','O':'open'}[p], int(np.clip(1+round(3.2*v), 1, 4)), r), ('oh','room')
    if p == 'C': return 'crash', 'crash_crash_vl%d_rr%d' % (3 if v > .45 else 2, r), ('oh','room')
    if p == 'D': return 'crash', 'crash_sizzle_vl%d_rr%d' % (3 if v > .45 else 2, r), ('oh','room')
    return 'ride', 'ride_ride_vl%d_rr%d' % (3 if v > .6 else 2, 1+rng.integers(4)), ('oh','room')
def dload(d, f, mic, sh):
    k = (f, mic, sh)
    if k not in DC:
        p = VD+'%s/%s/%s_%s.flac' % (mic, d, mic, f)
        try: x, sr = sf.read(p, always_2d=True)
        except Exception: DC[k] = None; return None
        x = x[:int(4.2*sr)]; x = soxr.resample(x, sr*2**(sh/12), SR); n = len(x); r = min(n, int(.4*SR)); x[-r:] *= np.linspace(1, 0, r)[:, None]; DC[k] = x.astype(np.float32)
    return DC[k]
ONS = {}
def onset(d, f, sh):
    if (f, sh) not in ONS:
        mic = {'kick':'kickmic','snare':'snaremic','htom':'snaremic','ltom':'kickmic'}.get(d, 'oh'); x = dload(d, f, mic, sh)
        if x is None: ONS[(f, sh)] = None
        else: m = np.abs(x).max(1); ONS[(f, sh)] = int(np.argmax(m > m.max()*.25))
    return ONS[(f, sh)]
LAY = {'K':(1.0,1.0),'S':(1.0,1.0),'R':(.9,.9),'T':(1.0,1.0),'F':(1.0,1.0),'H':(1.0,.5),'J':(.8,.5),'O':(.62,.45),'C':(1.0,.8),'D':(1.0,.8),'Y':(1.,.5)}
def drums():
    ev = sorted(A.DR); hats = [t for t, p, v in ev if p in 'HJO']; K = np.zeros(N); SN = np.zeros(N); TM = np.zeros((N, 2)); OH = np.zeros((N, 2)); RM = np.zeros((N, 2)); CY = np.zeros((N, 2)); miss = 0
    trig = {'K': [], 'S': []}
    for t, p, v in ev:
        v = float(np.clip(v*rng.uniform(.94, 1.04), .05, 1)); tt = t+rng.normal(0, .0025)+(.0 if p != 'S' else .002); sh = SHIFT[p]
        for _ in range(5):
            d, f, mics = dfile(p, v); on = onset(d, f, sh)
            if on is not None: break
        if on is None: miss += 1; continue
        if p in trig: trig[p].append((tt, v))
        o0 = tt-on/SR; go, gr = LAY[p]; cut = None
        if p in 'JO':
            nx = next((h for h in hats if h > t+.02), None); cut = (nx-t) if nx else None
        for mic in mics:
            x = dload(d, f, mic, sh)
            if x is None: continue
            if cut: m = min(len(x), on+int(cut*SR)+400); x = x[:m].copy(); r = min(m, 700); x[-r:] *= np.linspace(1, 0, r)[:, None]
            if p == 'D': x = x[:, ::-1]
            dynv = .55+.45*v if p in 'KSRTF' else .5+.5*v
            if p in 'HJOCDY': put(CY, x*(go if mic == 'oh' else gr*.35), o0, dynv)
            elif mic == 'oh': put(OH, x*go, o0, dynv)
            elif mic == 'room': put(RM, x*gr, o0, dynv)
            elif p == 'K': put(K, x[:, 0], o0, dynv)
            elif p in 'SR': put(SN, x[:, 0], o0, dynv)
            else: put(TM, x[:, :1]*np.array([[.8, .45]] if p == 'T' else [[.4, .85]]), o0, dynv*(3.2 if p == 'T' else 3.0))
    # lapisan tubuh: sub untuk kick, letupan untuk snare
    n = int(.2*SR); tm = np.arange(n)/SR; fq = 46+70*np.exp(-tm/.022); sub = np.sin(2*np.pi*np.cumsum(fq)/SR)*np.exp(-tm/.075)*(1-np.exp(-tm/.0012))
    nz = lp(hp(rng.standard_normal(int(.18*SR)), 1700, 2), 9000, 1); nz *= np.exp(-np.arange(len(nz))/SR/.052); nz /= np.abs(nz).max()
    KS = np.zeros(N); SS = np.zeros(N)
    for t, v in trig['K']: put(KS, sub, t, v)
    for t, v in trig['S']: put(SS, nz, t, v**1.4)
    print('  drum gagal dimuat:', miss); save('kick', K); save('ksub', KS); save('snare', SN); save('ssnap', SS); save('toms', TM); save('oh', OH); save('room', RM); save('cym', CY)

# ---------- bas ----------
def bass():
    D = SMP+'karoryfer.black-and-blue-basses/Samples/babyblue/reg/'; NN = {'c':0,'db':1,'d':2,'eb':3,'e':4,'f':5,'gb':6,'g':7,'ab':8,'a':9,'bb':10,'b':11}; idx = {}
    for p in glob.glob(D+'*_ff_*.wav'):
        m = re.match(r'babyblue_([a-g]b?)(\d)_ff_rr(\d)', os.path.basename(p)); idx.setdefault(NN[m[1]]+12*(int(m[2])+1)-12, []).append(p)
    raw = {}; x = np.zeros(N); last = {}
    for t, d, n, v, a in sorted(A.BS):
        k = min(idx, key=lambda q: abs(q-n)); fs = sorted(idx[k]); j = last.get(n, 0); last[n] = j+1; f = fs[(j*3) % len(fs)]
        if (f, n) not in raw:
            s, sr = sf.read(f); s = s if s.ndim == 1 else s.mean(1); on = int(np.argmax(np.abs(s) > np.abs(s).max()*.12)); s = s[max(0, on-60):]; s = soxr.resample(s, sr*2**((n-k)/12), SR); s[:40] *= np.linspace(0, 1, 40); raw[(f, n)] = s/np.sqrt((s[600:12000]**2).mean())*.14
        s = raw[(f, n)]; e = env(len(s), d, .04); put(x, s[:len(e)]*e, t+rng.normal(0, .003), v**1.1)
    x = hp(x, 30, 2); lvl = np.sqrt(lp(x**2, 12, 1).clip(1e-9)); x = x*np.minimum(1, (.10/np.maximum(lvl, 1e-4))**.62)       # kompresor
    gr = resample_poly(np.tanh(9*resample_poly(hp(x, 170, 2), 2, 1)), 1, 2)[:N]; gr = lp(peq(gr, 900, .8, 4), 3300, 2)
    save('bassd', lp(x, 2600, 1)); save('bassg', gr)

# ---------- organ, piano, kotak musik ----------
def load2(p):
    x, sr = sf.read(p, always_2d=True); return x if x.shape[1] == 2 else np.repeat(x, 2, 1)
def keys():
    O = SMP+'VSCO-2-CE/Keys/Organ/'; idx = {'l': {}, 'q': {}, 'p': {}}
    for p in glob.glob(O+'Loud/*.wav'):
        m = re.match(r'Rode_(\w+?)_(\d+)\.wav', os.path.basename(p)); idx['l' if m[1] == 'Man3Open' else 'p'][35+int(m[2])] = p
    for p in glob.glob(O+'Quiet/NT5_Man3Quiet_*'): idx['q'][int(re.search(r'_(\d+)_', p)[1])-86] = p
    print('  register organ:', {k: (min(v), max(v), len(v)) for k, v in idx.items()})
    raw = {}; x = np.zeros((N, 2))
    for t, d, n, v, st in A.OR:
        d0 = idx[st]; nn = n
        while nn < min(d0): nn += 12
        k = min(d0, key=lambda q: abs(q-nn)); key = (st, nn)
        if key not in raw:
            s = load2(d0[k]); m = np.abs(s).max(1); on = int(np.argmax(m > m.max()*.2)); s = s[max(0, on-int(.03*SR)):]; s = soxr.resample(s, SR*2**((nn-k)/12), SR); s /= np.sqrt((s[int(.5*SR):int(3*SR)]**2).mean()); raw[key] = s
        s = raw[key]; e = env(len(s), d+.02, .16); a = int(.03*SR); e[:a] *= np.linspace(0, 1, a); put(x, s[:len(e)]*e[:, None], t, .05*v*(1.25 if st == 'p' else 1))
    save('organ', hp(x, 32, 1))
    P = SMP+'VSCO-2-CE/Keys/Upright Piano/'; idx = {1: {}, 2: {}, 3: {}}
    for p in glob.glob(P+'Player*.wav'): m = re.search(r'dyn(\d)_rr1_(\d+)', p); k = int(m[2]); idx[int(m[1])][21+2*k if k < 44 else 108] = p
    raw = {}; x = np.zeros((N, 2)); G = {1: 9.5, 2: 2.6, 3: 1.5}
    for t, d, n, v in A.PN:
        dy = 1 if v < .27 else 2 if v < .52 else 3; k = min(idx[dy], key=lambda q: abs(q-n))
        if (dy, n) not in raw:
            s = load2(idx[dy][k]); m = np.abs(s).max(1); on = int(np.argmax(m > m.max()*.1)); s = s[max(0, on-50):int(8*SR)]; s = soxr.resample(s, SR*2**((n-k)/12), SR); s[:40] *= np.linspace(0, 1, 40)[:, None]; raw[(dy, n)] = s/np.sqrt((s[500:12000]**2).mean())
        s = raw[(dy, n)]; e = env(len(s), d, .25); put(x, s[:len(e)]*e[:, None], t+rng.normal(0, .004), .13*v**1.25)
    save('piano', hp(x, 38, 1))
    G0 = SMP+'VSCO-2-CE/Percussion/Glock/glock_medium_'; src = {84:('C5',12),79:('G4',8),91:('G5',12),96:('C6',15)}; raw = {}; x = np.zeros((N, 2)); tick = hp(rng.standard_normal(260), 2500, 1)*np.exp(-np.arange(260)/50)*.02
    for t, n, v in A.MB:
        k = min(src, key=lambda q: abs(q-n))
        if n not in raw:
            s = load2(G0+src[k][0]+'.wav'); m = np.abs(s).max(1); on = int(np.argmax(m > m.max()*.2)); s = s[max(0, on-30):int(3.5*SR)]; s = soxr.resample(s, SR*2**((n-k-src[k][1]/100)/12), SR); s *= np.exp(-np.arange(len(s))/SR/.75)[:, None]; raw[n] = s/np.sqrt((s[:9000]**2).mean())
        p = .5+.22*np.sin(n); s = raw[n]*np.array([1-p*.5, .5+p*.5]); tt = t+rng.normal(0, .004); put(x, s, tt, .045*v**1.2); put(x, np.stack([tick, tick], 1), tt-.012, v)
    save('mbox', hp(x, 250, 1))

# ---------- gitar pemandu melodi vokal (efek talk box) ----------
FORM = {'a':[(720,90,1),(1180,110,.62),(2600,160,.34)],'i':[(330,60,1),(2150,120,.42),(3000,170,.3)],'u':[(360,60,1),(800,90,.42),(2400,170,.12)],'e':[(460,80,1),(1850,120,.5),(2600,170,.34)],
        'o':[(480,80,1),(900,95,.6),(2500,170,.18)],'x':[(500,85,1),(1400,120,.45),(2450,170,.26)]}
def vox():
    from numba import njit
    @njit
    def reson(x, f, bw):                                   # resonator dengan frekuensi yang bergerak
        y = np.zeros_like(x); a = b = 0.0
        for i in range(len(x)):
            r = np.exp(-np.pi*bw[i]/44100.0); c = 2*r*np.cos(2*np.pi*f[i]/44100.0); g = (1-r*r)*.5
            v = g*x[i]+c*a-r*r*b; b = a; a = v; y[i] = v
        return y
    syl = [dict(y, sec=l['sec'], first=(k == 0), last=(k == len(l['syl'])-1)) for l in S.LINES for k, y in enumerate(l['syl'])]
    x = np.zeros(N); fb = np.zeros(N); ctl = {k: np.zeros(N) for k in ('f1','f2','f3','a1','a2','a3')}; drv = np.zeros(N); dry = np.zeros(N); prev = None
    G = {'':.80,'b':1.0,'s':1.12,'c':.66,'r':.46,'w':.20}; DR = {'':.5,'b':1.0,'s':1.6,'c':.6,'r':.18,'w':.08}
    for i, y in enumerate(syl):
        t0, t1 = y['t0'], y['t1']; nx = syl[i+1] if i+1 < len(syl) else None; leg = nx is not None and nx['t0']-t1 < .03; dur = t1-t0; hold = dur*(1 if leg else .94)
        n = int((hold+.09)*SR); tm = np.arange(n)/SR; p = np.full(n, float(y['n'])); f = y['f']
        if prev is not None and t0-prev['t1'] < .05 and prev['n'] != y['n']: p += (prev['n']-y['n'])*np.exp(-tm/.016)      # luncuran dari nada sebelumnya
        elif f in ('b','s'): p -= (1.1 if f == 'b' else 2.6)*np.exp(-tm/.045)
        dep = {'':.16,'b':.30,'s':.62,'c':.34,'r':.14,'w':.04}[f]; p += dep*np.sin(2*np.pi*(5.5 if f != 's' else 6.6)*tm+rng.uniform(0, 6))*np.clip((tm-.16)/.22, 0, 1)
        if f == 's': p += .22*np.interp(tm, np.arange(0, tm[-1]+.06, .03), rng.standard_normal(int((tm[-1]+.06)/.03)+2)[:len(np.arange(0, tm[-1]+.06, .03))])
        if f == 's' and dur > .7: p -= 3.2*np.clip((tm-hold*.78)/(hold*.22), 0, 1)**2                                     # teriakan jatuh di ujungnya
        if f == 'c' and dur > .3: q = np.abs(tm-min(.34, hold*.45)) < .055; p[q] += 12                                    # suara pecah
        soft = f in ('r','w'); d = IDX[('green','ord','mf' if soft and ('green','ord','mf') in IDX else 'f')]; k = min(d, key=lambda m: abs(m-y['n'])); fl = sorted(d[k])[i % len(d[k])]
        gsample('green', 'ord', 'mf' if soft else 'f', y['n']);
        if fl not in RAW: gsample('green','ord','mf' if soft else 'f', k);
        if fl not in RAW:
            q, _ = sf.read(SMP+'gitar-diperbaiki/'+fl); on = META[fl]['onset']; q = q[max(0, on-40):]; q = hp(q, 55, 1); RAW[fl] = q/np.sqrt((q[400:8000]**2).mean()+1e-9)*.11
        s = RAW[fl]; ph = np.cumsum(2**((p-k-META[fl]['cents']/100)/12)); ph = ph[ph < len(s)-2]; n = len(ph); j = ph.astype(int); fr = ph-j; o = s[j]*(1-fr)+s[j+1]*fr; tm = tm[:n]
        lv = np.sqrt(np.convolve(o**2, np.ones(1323)/1323, 'same'))+1e-3; o = o*np.minimum(4, (.11/lv)**.72)               # tahan nada: kompresi
        at0 = {'':.012,'b':.007,'s':.006,'c':.012,'r':.045,'w':.07}[f]; e = 1-np.exp(-tm/at0); m = int(hold*SR); r = n-m
        if r > 0: e[m:] *= np.cos(np.linspace(0, np.pi/2, r))**2
        if f == 's': e *= 1+.18*np.clip(tm/.5, 0, 1)
        if y['s'][0].lower() in 'ptkcsh' and not y['first']: e *= 1-.75*np.exp(-tm/.014)
        put(x, o*e, t0, G[f]); a, b = int(t0*SR), min(N, int(t0*SR)+n)
        vw = y['v'] if y['v'] in FORM else y['v'][0]; F = FORM[vw]; f0 = 440*2**((y['n']-69)/12)
        for q in range(3): ctl['f%d' % (q+1)][a:] = max(F[q][0], f0*1.04) if q == 0 else F[q][0]; ctl['a%d' % (q+1)][a:] = F[q][2]
        if y['v'] in ('au','ai'): m2 = a+int(dur*.45*SR); F = FORM[y['v'][1]]; [ctl['f%d' % (q+1)].__setitem__(slice(m2, None), max(F[q][0], f0*1.04) if q == 0 else F[q][0]) for q in range(3)]
        drv[a:] = DR[f]
        if f in ('s','b') and dur > .8:                    # umpan balik ampli pada nada panjang
            tf = np.arange(int((hold+.25)*SR))/SR; pf = y['n']+(19 if f == 's' else 12); w = np.sin(2*np.pi*np.cumsum(440*2**((pf-69+.18*np.sin(2*np.pi*5.7*tf))/12))/SR); w *= np.clip((tf-.35)/.6, 0, 1)**1.5*np.clip((hold+.25-tf)/.25, 0, 1); put(fb, w, t0, .05 if f == 's' else .022)
        prev = y
    for k in ctl: ctl[k] = lp(ctl[k], 14, 1)
    drv = lp(drv, 9, 1); w = np.full(N, 1.0)
    # sumber: gitar bersih + gitar terdistorsi, dicampur menurut intensitas
    g1 = x+fb; u = resample_poly(hp(g1, 130, 2).astype(np.float32), 4, 1); dd = np.repeat(np.clip(drv, .05, 2).astype(np.float32), 4)[:len(u)]
    u = np.tanh(u*(2.5+26*dd)+.1)-np.tanh(.1); u = np.tanh(1.6*u); dist = resample_poly(u, 1, 4)[:N]; k = np.clip(drv/1.0, 0, 1); src = x*2.6*(1-k)+dist*(.16+.34*k)
    y = np.zeros(N)
    for q in (1, 2, 3): y += ctl['a%d' % q]*reson(src, ctl['f%d' % q], w*([0,85,115,180][q]))*[0,2.1,3.0,3.4][q]
    out = .55*y+.45*src*.8; out = oaconvolve(out, CAB['C'])[:N]; out = peq(hp(out, 140, 2), 1900, .8, 2)
    save('vox', out)

def feedback():
    x = np.zeros(N)
    for bar, u, d, n, v in [(B['cho2']+18, 2, 12.5, 81, .8), (B['stop']-1, 5, 19, 81, 1.0), (B['v1a']+13, 0, 16, 74, .5), (B['build']+2, 0, 13, 88, .8)]:
        t0, t1 = at(bar, u), at(bar, u+d); m = int((t1-t0)*SR); tm = np.arange(m)/SR; L = t1-t0; p = n+.10*np.sin(2*np.pi*5.1*tm)+.5*np.exp(-tm/.4)
        w = np.sin(2*np.pi*np.cumsum(440*2**((p-69)/12))/SR); w = np.tanh(1.8*w+.35*np.sin(np.pi*np.cumsum(440*2**((p-69)/12))/SR)); put(x, w*np.clip(tm/(L*.35), 0, 1)**1.5*np.clip((L-tm)/(L*.45), 0, 1)**1.4, t0, v*.12)
    save('fb', oaconvolve(x, CAB['B'])[:N])
def swells():
    x = np.zeros((N, 2))
    for t1, d, v in A.SWELL:
        s = dload('crash', 'crash_crash_vl3_rr2', 'oh', -1)
        if s is None: s = dload('crash', 'crash_sizzle_vl3_rr1', 'oh', -1)
        s = s[:int(d*SR)][::-1].astype(float); tm = np.linspace(0, 1, len(s)); put(x, hp(s, 600, 1)*(tm**2.2)[:, None], t1-len(s)/SR, v*.6)
    save('swell', x)

if __name__ == '__main__':
    todo = sys.argv[1:] or ['drums','bass','keys','gtr','lead','vox','fx']; T0 = time.time()
    if 'drums' in todo: drums()
    if 'bass' in todo: bass()
    if 'keys' in todo: keys()
    if 'gtr' in todo:
        for nm, tr, g, jit, off, cab, d1, d2 in [('gL','L','black',.0035,0,'A',15,2.3),('gR','R','green',.004,.006,'B',15,2.3),('gL2','L','green',.005,.011,'B',9,1.8),('gR2','R','black',.005,.014,'A',9,1.8)]:
            x, ga = strings(A.GT[tr], g, jit, off); save(nm, amp(x, d1, d2, cab)*ga)
        x, ga = strings(A.GT['CL'], 'green', .004, .003, .006); cl = amp(x, 1.5, 1.0, 'C', tight=90, push=.2, bias=.03); lv = np.sqrt(lp(cl**2, 10, 1).clip(1e-10)); save('gC', cl*np.minimum(2.5, (.05/np.maximum(lv, 1e-3))**.4))
    if 'lead' in todo: x, ga = strings(A.GT['LD'], 'black', .003, .002, .002); save('gLD', amp(x, 17, 2.2, 'B', tight=180, push=1.4)*ga)
    if 'vox' in todo: vox()
    if 'fx' in todo: feedback(); swells()
    print('selesai %.0f dtk' % (time.time()-T0))
