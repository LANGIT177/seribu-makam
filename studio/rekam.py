# -*- coding: utf-8 -*-
"""Merender semua stem (48 kHz). Pemakaian: python3 rekam.py drum bas organ piano fx gL gR gL2 gR2 gC gLD melodi_id melodi_en"""
import sys, time, numpy as np
from lokasi import STEM
from dsp import SR, hp, lp, peq
import lagu as S, aransemen as A
from lagu import B, at
N = int((S.TOTAL+1.2)*SR)
def simpan(n, x): np.save(f'{STEM}/{n}.npy', x.astype(np.float32)); print('  %-10s puncak %.3f rms %.4f' % (n, np.abs(x).max(), np.sqrt((x.astype(float)**2).mean())), flush=True)

# dua gitar berbeda, empat ampli Marshall/Splawn/Laney, kabinet 4x12 dengan speaker V30 dan G12T75
K = 'Kalthallen/'
RIG = {
 'gL':  ('L', 'black', 11, .0000, "Tim R JCM2000 L2 G6 805'd.nam", [(K+'006c-SM57-V30-4x12.wav', 0), (K+'015c-MD421-V30-4x12.wav', -4)], -3),
 'gR':  ('R', 'fsbs', 12, .0055, 'Tim R JCM90050WDualVerbChAG8.nam', [(K+'010c-SM57-G12T75-4x12.wav', 0), (K+'029c-SM7-V30-4x12.wav', -3)], 0),
 'gL2': ('L', 'fsbs', 13, .0085, 'Tim R Splawn Pro Mod G10 Gear 2.nam', [(K+'027c-i5-V30-4x12.wav', 0), (K+'030c-SM7-V30-4x12.wav', -2)], -4),
 'gR2': ('R', 'black', 14, .0120, 'Phillipe P LaneyGH100S-Hi-MidGain-ESR0,003.nam', [(K+'002c-SM57-V30-4x12.wav', 0), (K+'013c-MD421-V30-4x12.wav', -3)], -4)}
def gitar_ritme(n):
    import gitar as G
    tr, git, seed, geser, amp, mik, masuk = RIG[n]; ev = A.GT[tr]; di = G.main(ev, git, N, seed, geser=geser); simpan(n, G.rig(di, amp, mik, masuk)*G.gerbang(ev, N, geser))
def gitar_bersih():
    import gitar as G
    ev = A.GT['CL']; o = []
    for git, seed, geser, amp, mik, masuk in [('fsbs', 31, 0, 'Tim R Fender TwinVerb Vibrato Bright.nam', [(K+'019c-AT4050-V30-4x12.wav', 0), (K+'006c-SM57-V30-4x12.wav', -6)], -7), ('black', 32, .009, 'Phillipe P VOXAC15-TopBoost.nam', [(K+'021c-AT4050-G12T75-4x12.wav', 0), (K+'010c-SM57-G12T75-4x12.wav', -6)], -12)]:
        di = G.main(ev, git, N, seed, geser=geser, petik=True); y = G.rig(di, amp, mik, masuk, hp_depan=90)*G.gerbang(ev, N, geser, tutup=.12); o.append(y/np.sqrt((y[np.abs(y) > 1e-5]**2).mean())*.05)
    simpan('gC', np.stack(o, 1))
def gitar_lead():
    import gitar as G
    ev = A.GT['LD']; di = G.main(ev, 'black', N, 41, jit=.002); simpan('gLD', G.rig(di, 'Tim R Splawn Pro Mod G10 Gear 3 OD2.nam', [(K+'028c-SM7-V30-4x12.wav', 0), (K+'007c-SM57-V30-4x12.wav', -3)], -5, hp_depan=130)*G.gerbang(ev, N))
def dengung():
    """umpan balik ampli: satu nada gitar ditahan, lalu harmoniknya yang tersisa"""
    import gitar as G
    x = np.zeros(N, np.float32); gb = np.zeros(N)
    for bar, u, d, n, v in [(B['cho2']+18, 1, 13.5, 62, .9), (B['stop']-1, 1, 23, 69, 1.0), (B['v1a']+13, 0, 16, 62, .5), (B['build']+2, 0, 13, 69, .8)]:
        t0, t1 = at(bar, u), at(bar, u+d); s, c = G._baca(sorted(G.PETA[('fsbs', 'f')][min(G.PETA[('fsbs', 'f')], key=lambda m: abs(m-n))])[1], min(G.PETA[('fsbs', 'f')], key=lambda m: abs(m-n))); k = min(G.PETA[('fsbs', 'f')], key=lambda m: abs(m-n)); m = int((t1-t0)*SR); tm = np.arange(m)/SR
        p = n-k-c/100+.06*np.sin(2*np.pi*4.7*tm)*np.clip(tm/1.5, 0, 1); i = np.cumsum(2**(p/12)); i = i[i < len(s)-2]; m = len(i); j = i.astype(int); f = i-j; o = s[j]*(1-f)+s[j+1]*f; e = np.sqrt(np.convolve(o**2, np.ones(2400)/2400, 'same'))+1e-4; o = o/e*.12
        h = peq(peq(o, 440*2**((n+12-69)/12), 8, 16), 440*2**((n+19-69)/12), 8, 14); w = np.clip(tm[:m]/(m/SR*.45), 0, 1)**1.3; o = o*(1-w)+h*w*.5; g = np.clip(tm[:m]/(m/SR*.4), 0, 1)**1.4*np.clip((m/SR-tm[:m])/(m/SR*.3), 0, 1)**1.5*v; a = int(t0*SR); x[a:a+m] += o*(.3+.7*g); gb[a:a+m] = g
    simpan('dengung', G.rig(x, 'Tim R Splawn Pro Mod G10 Gear 3 OD2.nam', [(K+'028c-SM7-V30-4x12.wav', 0)], -6, hp_depan=200)*gb)
def drum():
    import drum as D
    ev = D.nyatakan(A.DR); print('  pukulan', len(ev))
    for m, pilih, nama in [('kin', None, 'kick_in'), ('ksub', None, 'kick_sub'), ('st1', None, 'snare_atas'), ('sbot', None, 'snare_bawah'), ('tom', None, 'tom'), ('hh', None, 'hihat')]:
        if m == 'tom':                                     # tiap tom diletakkan sesuai posisinya di kit
            x = np.zeros((N, 2), np.float32)
            for t, p in [('Tom2', -.30), ('Tom3', .05), ('Tom4', .32), ('Tom5', .50)]: y = D.render(ev, N, 'tom', t); a = (p+1)*np.pi/4; x[:, 0] += y*np.cos(a)*1.414; x[:, 1] += y*np.sin(a)*1.414
            simpan(nama, x)
        else: simpan(nama, D.render(ev, N, m, pilih))
    simb = ('Hats', 'Crash', 'Ride', 'China', 'Splash'); kulit = ('Kick', 'Snare', 'Tom')
    simpan('oh_simbal', D.render(ev, N, 'oh', simb)); simpan('oh_kulit', D.render(ev, N, 'oh', ('Snare', 'Tom'))); simpan('ruang_dekat', D.render(ev, N, 'cr', kulit)); simpan('ruang_jauh', D.render(ev, N, 'fr')); simpan('ruang_ms', D.render(ev, N, 'ms', kulit))
def bas():
    import gitar as G, tuts as T
    di = T.bas(A.BS, N); simpan('bas_di', di); simpan('bas_kotor', G.rig(hp(di, 60, 2), 'Tim R JCM2000 Crunch.nam', [('Bass_Setup_dr_norton/Musicman_Hardtke_m69.wav', 0)], -8, hp_depan=70)*G.gerbang(A.BS, N))
def tuts_():
    import tuts as T
    for s in 'qlp': simpan('organ_'+s, T.organ(A.OR, N, s))
def piano():
    import tuts as T
    simpan('piano', T.piano(A.PN, N)); simpan('kotak', T.kotak(A.MB, N)); ot = [S.bars[B['out1']+i]['t0']-.05 for i in range(8)]+[S.bars[B['out2']+2*i]['t0']-.05 for i in range(4)]; simpan('pedal', T.pedal(ot+[at(B['end'], .5)], N))
def fx():
    import tuts as T
    simpan('mengembang', T.mengembang(A.SWELL, N)); dengung()
def melodi(b):
    import panduan as P
    simpan('melodi_'+b, P.suara(b, N))
KERJAAN = dict(drum=drum, bas=bas, organ=tuts_, piano=piano, fx=fx, gC=gitar_bersih, gLD=gitar_lead, melodi_id=lambda: melodi('id'), melodi_en=lambda: melodi('en'), **{k: (lambda k=k: gitar_ritme(k)) for k in RIG})
if __name__ == '__main__':
    for n in sys.argv[1:] or KERJAAN: t = time.time(); print(n, flush=True); KERJAAN[n](); print('  %.0f dtk' % (time.time()-t), flush=True)
