# -*- coding: utf-8 -*-
"""Perkakas suara 48 kHz: filter, dinamika, gema, dan pembantu untuk menaruh sampel di garis waktu."""
import numpy as np
from numba import njit
from scipy.signal import butter, sosfilt, resample_poly, oaconvolve
SR = 48000
db = lambda d: 10**(d/20)

# ---------- filter ----------
def hp(x, f, o=2): return sosfilt(butter(o, f, 'hp', fs=SR, output='sos'), x, axis=0)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'lp', fs=SR, output='sos'), x, axis=0)
def bp(x, a, b, o=1): return sosfilt(butter(o, [a, b], 'bp', fs=SR, output='sos'), x, axis=0)
def _sos(b, a, x): return sosfilt(np.concatenate([b/a[0], a/a[0]])[None], x, axis=0)
def peq(x, f, q, g):
    """lonceng: f Hz, lebar q, g dB"""
    a = 10**(g/40); w = 2*np.pi*f/SR; al = np.sin(w)/(2*q); c = np.cos(w)
    return _sos(np.array([1+al*a, -2*c, 1-al*a]), np.array([1+al/a, -2*c, 1-al/a]), x)
def shelf(x, f, g, hi=True):
    a = 10**(g/40); w = 2*np.pi*f/SR; c = np.cos(w); r = np.sqrt(2*a)*np.sin(w); s = 1 if hi else -1
    return _sos(np.array([a*((a+1)+s*(a-1)*c+r), -2*s*a*((a-1)+s*(a+1)*c), a*((a+1)+s*(a-1)*c-r)]),
                np.array([(a+1)-s*(a-1)*c+r, 2*s*((a-1)-s*(a+1)*c), (a+1)-s*(a-1)*c-r]), x)

# ---------- menaruh bunyi ----------
def taruh(buf, x, i, g=1.0):
    """tambahkan x ke buf mulai sampel ke-i (boleh negatif)"""
    i = int(i)
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), len(buf)-i)
    if n > 0: buf[i:i+n] += (x[:n]*g).astype(buf.dtype)
def pan(x, p):
    """mono ke stereo, tenaga tetap. p -1 kiri .. 1 kanan"""
    a = (p+1)*np.pi/4; return np.stack([x*np.cos(a), x*np.sin(a)], 1)*np.sqrt(2)

# ---------- dinamika ----------
@njit(cache=True)
def _komp(k, thr, rasio, att, rel, lutut):
    n = len(k); g = np.empty(n, np.float32); e = 0.0; aa = np.exp(-1/(att*48000.)); ar = np.exp(-1/(rel*48000.)); s = 1-1/rasio
    for i in range(n):
        d = 20*np.log10(k[i]+1e-9)-thr
        o = 0.0 if d < -lutut/2 else (d*s if d > lutut/2 else s*(d+lutut/2)**2/(2*lutut))
        e = aa*e+(1-aa)*o if o > e else ar*e+(1-ar)*o
        g[i] = 10**(-e/20)
    return g
def kompresor(x, thr, rasio, att=.02, rel=.12, lutut=8.0, kunci_hp=None):
    """kompresor dengan lutut halus. Mengembalikan (hasil, kurva penguatan)"""
    k = x if kunci_hp is None else hp(x, kunci_hp, 1); k = np.abs(k) if k.ndim == 1 else np.abs(k).max(1)
    g = _komp(k.astype(np.float64), thr, rasio, att, rel, lutut); return x*(g if x.ndim == 1 else g[:, None]), g
@njit(cache=True)
def _limit(pk, batas, depan, rel):
    n = len(pk); need = np.minimum(1.0, batas/np.maximum(pk, 1e-9)); m = np.ones(n); q = np.empty(n+1, np.int64); h = 0; t = 0
    for i in range(n+depan):
        if i < n:
            while t > h and need[q[t-1]] >= need[i]: t -= 1
            q[t] = i; t += 1
        j = i-depan
        if j >= 0:
            while q[h] < j: h += 1
            m[j] = need[q[h]]
    a = np.exp(-1/(rel*48000.)); e = 1.0; g = np.empty(n)
    for i in range(n):
        naik = 1-(1-e)*a; e = m[i] if m[i] < naik else naik; g[i] = e
    return g
def limiter(x, batas_db=-1.0, depan=.0015, rel=.06):
    """limiter puncak sejati (oversampling 4x), melihat ke depan. Mengembalikan (hasil, kurva)"""
    pk = np.zeros(len(x))
    for c in range(x.shape[1]): pk = np.maximum(pk, np.abs(resample_poly(x[:, c].astype(np.float32), 4, 1))[:len(x)*4].reshape(-1, 4).max(1))
    d = int(depan*SR); g = _limit(pk, db(batas_db), 2*d, rel); w = np.hanning(d+2)[1:-1]; w /= w.sum()
    g = np.convolve(np.concatenate([np.ones(d), g]), w, 'full')[d:d+len(x)]; return x*g[:, None], g

# ---------- gema ----------
@njit(cache=True)
def _aula(L, R, pre, rtl, rtm, xo, damp, fs):
    """jaringan delapan jalur tunda dengan difusi (rancangan zita-rev1, Fons Adriaensen)"""
    td1 = np.array([20346e-6, 24421e-6, 31604e-6, 27333e-6, 22904e-6, 29291e-6, 13458e-6, 19123e-6]); td2 = np.array([153129e-6, 210389e-6, 127837e-6, 256891e-6, 174713e-6, 192303e-6, 125000e-6, 219991e-6])
    n = len(L); out = np.zeros((n, 2), np.float32); k1 = (td1*fs+.5).astype(np.int64); k2 = (td2*fs+.5).astype(np.int64)-k1
    D1 = np.zeros((8, k1.max()+1)); D2 = np.zeros((8, k2.max()+1)); i1 = np.zeros(8, np.int64); i2 = np.zeros(8, np.int64)
    gmf = .001**(td2/rtm); glo = .001**(td2/rtl)/gmf-1; wlo = 6.2832*xo/fs; chi = 1-np.cos(6.2832*damp/fs); g = .001**(td2/(.5*rtm))/gmf; t = (1-g*g)/(2*g*g*chi); whi = (np.sqrt(1+4*t)-1)/(2*t)
    slo = np.zeros(8); shi = np.zeros(8); x = np.zeros(8); s = np.sqrt(.125); p = int(pre*fs)
    for i in range(n):
        a = .3*L[i-p] if i >= p else 0.0; b = .3*R[i-p] if i >= p else 0.0
        for k in range(8):
            u = (a if k < 4 else b)*(1.0 if k % 4 < 2 else -1.0); v = D2[k, i2[k]]+u; c = -.6 if k & 1 else .6; z = D1[k, i1[k]]; v -= c*z; D1[k, i1[k]] = v; i1[k] += 1
            if i1[k] == k1[k]: i1[k] = 0
            x[k] = z+c*v
        for h in (1, 2, 4):
            for k in range(8):
                if not k & h: u = x[k]; v = x[k+h]; x[k] = u+v; x[k+h] = u-v
        out[i, 0] = x[1]+x[2]; out[i, 1] = x[1]-x[2]
        for k in range(8):
            v = s*x[k]; slo[k] += wlo*(v-slo[k])+1e-12; v += glo[k]*slo[k]; shi[k] += whi[k]*(v-shi[k]); D2[k, i2[k]] = gmf[k]*shi[k]; i2[k] += 1
            if i2[k] == k2[k]: i2[k] = 0
    return out
@njit(cache=True)
def _pelat(x, pre, bw, damp, decay, fs):
    """gema pelat (Dattorro 1997) dengan modulasi pelan"""
    r = fs/29761.; n = len(x); out = np.zeros((n, 2), np.float32)
    def _(v): return int(v*r+.5)
    di = np.array([_(142), _(107), _(379), _(277)]); dc = np.array([.75, .75, .625, .625]); DI = np.zeros((4, di.max()+1)); ii = np.zeros(4, np.int64)
    M = 65536; A1 = np.zeros(M); B1 = np.zeros(M); A2 = np.zeros(M); C1 = np.zeros(M); E1 = np.zeros(M); C2 = np.zeros(M); K = M-1
    a1, b1, a2, b2, c1, e1, c2, e2 = _(672), _(4453), _(1800), _(3720), _(908), _(4217), _(2656), _(3163); A3 = np.zeros(M); C3 = np.zeros(M)
    ex = 12.*r; f = 0.0; lp1 = 0.0; lp2 = 0.0; y1 = 0.0; y2 = 0.0; p = int(pre*fs); w1 = 2*np.pi*.83/fs; w2 = 2*np.pi*1.07/fs
    for i in range(n):
        v = x[i-p] if i >= p else 0.0; f += bw*(v-f)+1e-12; v = f
        for k in range(4):
            z = DI[k, ii[k]]; v -= dc[k]*z; DI[k, ii[k]] = v; ii[k] += 1
            if ii[k] == di[k]: ii[k] = 0
            v = z+dc[k]*v
        q = i & K
        d = a1+ex*np.sin(w1*i); j = int(d); fr = d-j; z = A1[(i-j) & K]*(1-fr)+A1[(i-j-1) & K]*fr; u = v+decay*y2+.7*z; A1[q] = u; A2[q] = z-.7*u
        u = A2[(i-b1) & K]; lp1 += (1-damp)*(u-lp1); u = decay*lp1; z = B1[(i-a2) & K]; u -= .5*z; B1[q] = u; A3[q] = z+.5*u; y1 = A3[(i-b2) & K]
        d = c1+ex*np.cos(w2*i); j = int(d); fr = d-j; z = C1[(i-j) & K]*(1-fr)+C1[(i-j-1) & K]*fr; u = v+decay*y1+.7*z; C1[q] = u; C2[q] = z-.7*u
        u = C2[(i-e1) & K]; lp2 += (1-damp)*(u-lp2); u = decay*lp2; z = E1[(i-c2) & K]; u -= .5*z; E1[q] = u; C3[q] = z+.5*u; y2 = C3[(i-e2) & K]
        out[i, 0] = C2[(i-_(266)) & K]+C2[(i-_(2974)) & K]-E1[(i-_(1913)) & K]+C3[(i-_(1996)) & K]-A2[(i-_(1990)) & K]-B1[(i-_(187)) & K]-A3[(i-_(1066)) & K]
        out[i, 1] = A2[(i-_(353)) & K]+A2[(i-_(3627)) & K]-B1[(i-_(1228)) & K]+A3[(i-_(2673)) & K]-C2[(i-_(2111)) & K]-E1[(i-_(335)) & K]-C3[(i-_(121)) & K]
    return out
_KAL = {}
def _kalibrasi(nama, f):                                    # gema dinormalkan: denyut bertenaga satu menghasilkan ekor bertenaga satu
    if nama not in _KAL: d = np.zeros(SR*8); d[10] = 1; y = f(d); _KAL[nama] = 1/np.sqrt((y.astype(np.float64)**2).sum()/2)
    return _KAL[nama]
def aula(x, rt=2.6, pre=.03, rendah=1.15, redam=5200, xo=220):
    f = lambda a, b: _aula(a.astype(np.float64), b.astype(np.float64), pre, rt*rendah, rt, xo, redam, float(SR)); g = _kalibrasi(('a', rt, pre, rendah, redam, xo), lambda d: f(d, d))
    return f(x, x)*g if x.ndim == 1 else f(x[:, 0], x[:, 1])*g
def pelat(x, rt=1.4, pre=.012, terang=.75, redam=.25):
    de = .001**(.1496/rt*2.2)**.5 if False else min(.93, 10**(-3*.36/rt)); m = x if x.ndim == 1 else x.mean(1)
    f = lambda d: _pelat(d.astype(np.float64), pre, terang, redam, de, float(SR)); return f(m)*_kalibrasi(('p', rt, pre, terang, redam), f)

# ---------- ukuran kekerasan (ITU-R BS.1770) ----------
def kbobot(x):
    y = shelf(x, 1681.97, 4.0, True); return hp(y, 38.1, 2)
def lufs(x, a=None, b=None):
    s = x if a is None else x[int(a*SR):int(b*SR)]; s = kbobot(s); s = s if s.ndim == 2 else np.stack([s, s], 1); return -.691+10*np.log10((s**2).mean(0).sum()+1e-12)
