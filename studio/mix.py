# -*- coding: utf-8 -*-
import numpy as np, sys, json, gc, subprocess
from scipy.signal import resample_poly
from numba import njit
import lagu as S
from lagu import B, at
from rekam import SR, N, OUT, hp, lp, bp, peq, shelf, reverb_ir, wet
from lokasi import KERJA
W = KERJA+'/'
def st(n, stereo=False):
    x = np.load(OUT+n+'.npy').astype(np.float64)
    if stereo and x.ndim == 1: x = np.stack([x, x], 1)
    return x
db = lambda d: 10**(d/20)
def pan(x, p): a = (p+1)*np.pi/4; return np.stack([x*np.cos(a), x*np.sin(a)], 1)*np.sqrt(2)*.7071*1.414
_k = None
def kw(x):                                                 # bobot K (BS.1770)
    y = shelf(x, 1681, 4.0, True); return hp(y, 38, 2)
def lufs(x, t0, t1):
    s = kw(x[int(t0*SR):int(t1*SR)]); s = s if s.ndim == 2 else np.stack([s, s], 1); return -.691+10*np.log10((s**2).mean(0).sum()+1e-12)
CH = (S.sec_t('cho1'), S.sec_t('cho1')+27)
def lvl(x, target, win=CH):
    return x*db(target-lufs(x, *win))
def auto(points):
    """points: [(kunci bagian atau detik, dB)] -> kurva penguatan"""
    t = []; g = []
    for k, d in points:
        tt = S.sec_t(k) if isinstance(k, str) else k
        if t: t.append(tt-.03); g.append(g[-1])
        t.append(tt); g.append(d)
    return np.interp(np.arange(N)/SR, t, np.array(g)).astype(np.float32)
def ap(x, points): a = 10**(auto(points)/20); return x*(a[:, None] if x.ndim == 2 else a)
@njit
def comp(x, thr, ratio, att, rel, knee=6.0):
    n = len(x); g = np.empty(n); e = 0.0; aa = np.exp(-1/(att*44100)); ar = np.exp(-1/(rel*44100))
    for i in range(n):
        d = 20*np.log10(x[i]+1e-9)-thr
        o = 0.0 if d < -knee/2 else (d*(1-1/ratio) if d > knee/2 else (1-1/ratio)*(d+knee/2)**2/(2*knee))
        e = aa*e+(1-aa)*o if o > e else ar*e+(1-ar)*o; g[i] = 10**(-e/20)
    return g
@njit
def limiter(pk, ceil, look, rel):
    n = len(pk); g = np.ones(n); a = np.exp(-1/(rel*44100)); need = np.minimum(1.0, ceil/np.maximum(pk, 1e-9)); m = np.ones(n);
    dq = np.empty(look+1, np.int64); h = 0; t = 0; q = np.empty(n+1, np.int64)
    for i in range(n+look):                                # minimum geser (lihat ke depan)
        if i < n:
            while t > h and need[q[t-1]] >= need[i]: t -= 1
            q[t] = i; t += 1
        j = i-look
        if j >= 0:
            while q[h] < j: h += 1
            m[j] = need[q[h]]
    e = 1.0
    for i in range(n): e = min(m[i], 1-(1-e)*a) if m[i] < e else 1-(1-e)*a if 1-(1-e)*a < m[i] else m[i]; g[i] = e
    return g
def smooth(g, w): c = np.cumsum(np.concatenate([[0], g, np.full(w, g[-1])])); return (c[w:]-c[:-w])[:len(g)]/w
# potongan keras: band benar-benar diam
HARD = [(at(B['v1b']+7, .75), at(B['pre1'], -2), .07), (at(B['pre1']+7, 5.0), at(B['cho1'], -.02), .05), (at(B['pre2']+7, 5.0), at(B['cho2'], -.02), .05),
        (at(B['bra']+7, 5.6), at(B['brb'], 0), .30), (at(B['brb']+8, 0), at(B['brc'], -.02), .25), (at(B['build']+3, 6.0), at(B['fin'], -.02), .05), (at(B['fin2'], 1.6), at(B['fin3'], -.02), .06),
        (at(B['riff1'], -.45), at(B['riff1'], -.02), .03)]
def hard(x):
    g = np.ones(N)
    for a, b, f in HARD:
        i, j, m = int(a*SR), int(b*SR), int(f*SR); g[i:i+m] = np.minimum(g[i:i+m], np.linspace(1, 0, m)); g[i+m:j] = 0
    return x*(g[:, None] if x.ndim == 2 else g)

def build():
    plate = reverb_ir(1.5, .018, 7500, 8, 1); hall = reverb_ir(3.0, .032, 5200, 10, 2); room = reverb_ir(.55, .004, 6500, 12, 3, .9)
    band = np.zeros((N, 2), np.float32); send_p = np.zeros((N, 2), np.float32); send_h = np.zeros((N, 2), np.float32); rep = {}
    # drum
    K = st('kick'); K = shelf(peq(peq(K, 64, 1.1, 4), 340, .9, -8), 3200, 7); K = lvl(K, -20.3)+lvl(st('ksub'), -18.6)
    K = np.tanh(K*1.6)/1.6
    s = st('snare'); s = shelf(peq(peq(hp(s, 95), 205, 1.2, 3), 520, 1.1, -5), 4200, 7); s = lvl(s, -18.6)+lvl(st('ssnap'), -24.5); s = np.tanh(s*1.35)/1.35
    D = pan(K, 0)+pan(s, .04); send_p += (pan(s, 0)*.16).astype(np.float32); del K, s; gc.collect()
    t = st('toms'); t = shelf(peq(peq(hp(t, 55), 95, 1, 4), 430, .9, -8), 4000, 6); t = t*db(-1.5); D += t; send_p += (t*.10).astype(np.float32); del t
    o = st('oh'); o = shelf(hp(o, 260), 8000, 1.0); o = lvl(o, -25); D += o; del o
    cy = st('cym'); cy = peq(hp(cy, 420), 3300, .8, -2.5); cy = lvl(cy, -21.8); cy = ap(cy, [(0, 0), ('v1b', 3.5), ('pre1', 2.5), ('cho1', 0), ('v2a', 2), ('v2c', 0), ('pre2', 1.5), ('cho2', 0)]); D += cy; send_h += (cy*.05).astype(np.float32); del cy
    r = st('room'); r = lp(hp(r, 85), 9000); g = comp(np.abs(r).max(1), -34, 5, .004, .12); r = lvl(r*g[:, None], -22.5); D += r; del r, g; gc.collect()
    g = comp(np.abs(D).max(1), -16, 2.5, .018, .11); D = D*(.55+.45*g)[:, None]*1.1; D = np.tanh(D*1.15)/1.15
    D = ap(hard(D), [(0, -5), ('v1a', -5), ('riff1', 0), ('v1b', -2.5), ('pre1', -1.5), ('cho1', 0), ('riff2', 0), ('v2a', -.8), ('v2c', 0), ('pre2', -.5), ('cho2', .4), ('bra', .8), ('brc', .6), ('build', .6), ('fin', 1.0), ('fin3', .8)])
    rep['drum'] = lufs(D, *CH); band += D.astype(np.float32); send_p += (D*.05).astype(np.float32); del D; gc.collect()
    # bas
    b = lvl(st('bassd'), -16.4)+lvl(st('bassg'), -24.5); b = peq(peq(b, 85, 1, 2.5), 260, 1, -3); b = np.tanh(b*1.3)/1.3
    b = ap(hard(b), [(0, 0), ('v1b', -1.5), ('pre1', -1), ('cho1', 0), ('v2a', -.5), ('v2c', 0), ('cho2', 0), ('bra', .5), ('fin', .5)]); rep['bas'] = lufs(b, *CH); band += pan(b, 0).astype(np.float32); del b
    # gitar ritme
    G = np.zeros((N, 2))
    for n, p, q in [('gL', -.92, -18.6), ('gR', .92, -18.6), ('gL2', -.72, -22.5), ('gR2', .72, -22.5)]:
        x = st(n); x = peq(peq(hp(x, 90), 320, .9, -2), 2700, .8, 1); G += pan(lvl(x, q), p); del x
    G = peq(G, 125, .8, 2.2); G = ap(hard(G), [(0, -9), ('v1a', -8), ('riff1', -1.5), ('v1b', -7.5), ('pre1', -4), ('cho1', 0), ('riff2', -.3), ('v2a', -3), ('v2c', -1.5), ('pre2', -2), ('cho2', .3), ('bra', 1), ('brc', .3), ('build', 0), ('fin', .8), ('fin3', .6)])
    rep['gitar'] = lufs(G, *CH); band += G.astype(np.float32); send_p += (G*.045).astype(np.float32); del G; gc.collect()
    x = lvl(st('gC'), -24.5); d = int(.011*SR); m = np.arange(N)/SR; x2 = np.interp(np.arange(N)-d-.0028*SR*(1+np.sin(2*np.pi*.7*m)), np.arange(N), x)
    x = np.stack([x*.95+x2*.35, x*.35+x2*.95], 1); x = ap(hard(x), [(0, 0), ('v1b', 5), ('pre1', 4.5), ('cho1', 0), ('cho2', 0)]); rep['gitar bersih'] = lufs(x, S.sec_t('v1b'), S.sec_t('v1b')+10); band += x.astype(np.float32); send_h += (x*.14).astype(np.float32); del x, x2, m
    x = lvl(st('gLD'), -21.5, (S.sec_t('cho2'), S.sec_t('cho2')+12)); x = ap(hard(x), [(0, 0), ('riff2', 2.5), ('cho2', 0), ('bra', 0), ('brc', -.5), ('build', -1.5), ('fin', .5), (at(B['fin']+12), 3), ('fin3', 0)])
    d = int(.29*SR); e = np.zeros(N); e[d:] = lp(x[:-d], 2600)*.28; X = pan(x, .22)+pan(e, -.55); rep['gitar lead'] = lufs(X, S.sec_t('cho2'), S.sec_t('cho2')+12); band += X.astype(np.float32); send_p += (X*.14).astype(np.float32); del x, X, e; gc.collect()
    # organ, piano, kotak musik
    x = st('organ'); x = peq(hp(x, 34), 300, .8, -1.5); x = lvl(x, -25, CH); x = ap(hard(x), [(0, 5), ('v1a', 4.5), ('riff1', 0), ('pre1', 2.5), ('cho1', 0), ('v2b', 1), ('pre2', 1.5), ('cho2', .5), ('bra', 2.5), ('brc', 1), ('build', 0), ('fin3', .5), ('out1', 4)])
    rep['organ prolog'] = lufs(x, 1, 20); band += x.astype(np.float32); send_h += (x*.40).astype(np.float32); del x
    x = st('piano'); x = shelf(peq(x, 260, .8, -2), 5000, 3); x = lvl(x, -22.5, (S.sec_t('v1a'), S.sec_t('v1a')+17)); x = ap(x, [(0, 1.0), ('v1a', 0), ('v2b', 2), ('brb', 2), ('out1', 2.5), ('out2', 3), ('out3', 3), ('end', 5)]); band += x.astype(np.float32); send_h += (x*.30).astype(np.float32); del x
    x = lvl(st('mbox'), -23.5, (S.sec_t('v2b'), S.sec_t('v2b')+8)); x = ap(x, [(0, 0), ('brb', .5), ('out3', -1)]); band += x.astype(np.float32); send_h += (x*.42).astype(np.float32); del x
    x = pan(st('fb'), -.25)*db(-7.5); band += x.astype(np.float32); send_h += (x*.35).astype(np.float32); x = st('swell')*db(6); band += x.astype(np.float32); del x; gc.collect()
    band += (wet(send_p, plate)*.55).astype(np.float32); hw = wet(hp(send_h, 160, 1), hall)
    band += (hw*.62).astype(np.float32); del send_p, send_h, hw; gc.collect()
    # pemandu melodi
    v = lvl(st('vox'), -14.6); v = ap(v, [(0, -5.0), ('v1a', -5.0), (at(B['v1a']+8), -4.0), (at(B['v1a']+12), -2.8), ('v1b', -1.8), ('pre1', -.8), ('cho1', 0), ('v2a', -.8), ('v2b', -3.6), ('v2c', -.6), ('pre2', -.6), ('cho2', 0), ('bra', .3), ('brb', -4.0), ('brc', .2), ('build', 0), ('fin', .6), ('fin3', .6), ('stop', -3.4), ('out1', -3.6), ('out2', -4.4), ('out3', -4.4), ('out4', -4.0), ('out5', -2.0)])
    wetness = 10**(auto([(0, -9), ('v1b', -13), ('cho1', -15), ('v2a', -14), ('v2b', -8), ('v2c', -14), ('bra', -13), ('brb', -7), ('brc', -13), ('fin', -15), ('stop', -9), ('out1', -10), ('out4', -9)])/20)
    d = int(60/S.BASE*.75*SR); e = np.zeros(N); e[d:] = lp(hp(v[:-d], 350), 3000)*.16; sv = v*wetness
    V = pan(v, 0)+pan(e, .5); rep['vokal panduan'] = lufs(V, *CH); V += wet(sv, plate)*.5+wet(hp(sv, 200, 1), hall)*.55; V = V.astype(np.float32)
    print({k: round(float(x), 1) for k, x in rep.items()}); np.save(W+'band.npy', band); np.save(W+'voxbus.npy', V)

def master(band, V, name, cfg=dict(push=0.0)):
    x = band.astype(np.float64)
    if V is not None: x = peq(x, 1900, .7, -1.8)+V
    x = hp(x, 27, 2); x = shelf(x, 9500, .5); g = comp(np.abs(x).max(1), -11.5, 2.0, .03, .16); x = x*g[:, None]
    x *= db(cfg['push']); x = np.where(np.abs(x) > .7, np.sign(x)*(.7+.3*np.tanh((np.abs(x)-.7)/.3)), x)
    pk = np.zeros(N)
    for c in range(2): u = np.abs(resample_poly(x[:, c].astype(np.float32), 4, 1))[:N*4].reshape(N, 4).max(1); pk = np.maximum(pk, u)
    g2 = limiter(pk, db(-1.2), int(.004*SR), .09); g2 = smooth(g2, int(.002*SR)); x = x*g2[:, None]
    f = int(.02*SR); x[:f] *= np.linspace(0, 1, f)[:, None]; f = int(1.0*SR); x[-f:] *= np.linspace(1, 0, f)[:, None]
    np.save(W+name+'.npy', x.astype(np.float32)); print(name, 'pengurangan limiter maks %.1f dB, rata2 chorus %.2f dB' % (20*np.log10(g2.min()), 20*np.log10(g2[int(CH[0]*SR):int(CH[1]*SR)].mean())), '| kompresor chorus %.1f dB' % (20*np.log10(g[int(CH[0]*SR):int(CH[1]*SR)].mean()))); return x
if __name__ == '__main__':
    push = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
    if 'b' in (sys.argv[1] if len(sys.argv) > 1 else 'bm'): build()
    b = np.load(W+'band.npy'); V = np.load(W+'voxbus.npy'); master(b, None, 'instrumental', dict(push=push)); master(b, V, 'panduan', dict(push=push))
