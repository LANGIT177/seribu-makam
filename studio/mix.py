# -*- coding: utf-8 -*-
"""Mix dan master. Prinsip versi ini: pukulan drum dibiarkan bernapas.
Kompresor drum hanya dua dan ringan: snare 2:1, lalu seluruh drum 1,5:1, keduanya dengan ambang tinggi dan serangan lambat.
Drum tidak diberi saturasi, dan limiter di akhir hanya menjaga puncak supaya tidak pecah."""
import numpy as np, sys, gc, json
from lokasi import KERJA, STEM
from dsp import SR, hp, lp, bp, peq, shelf, pan, db, kompresor, limiter, aula, pelat, lufs
import lagu as S
from lagu import B, at
N = int((S.TOTAL+1.2)*SR)
class Mix:
    def __init__(m, a=0.0, b=None):
        """a, b: potongan waktu (detik) untuk mencoba cepat; kosong = seluruh lagu"""
        m.i = int(a*SR); m.j = N if b is None else min(N, int(b*SR)); m.n = m.j-m.i; m.a = a; m.lap = {}; m.gr = {}
    def st(m, n): return np.load(f'{STEM}/{n}.npy', mmap_mode='r')[m.i:m.j].astype(np.float64)
    def kurva(m, titik):
        """[(bagian atau detik, dB)] menjadi kurva penguatan dengan peralihan 40 ms"""
        t, g = [], []
        for k, d in titik:
            tt = S.sec_t(k) if isinstance(k, str) else k
            if t: t.append(tt-.04); g.append(g[-1])
            t.append(tt); g.append(d)
        return db(np.interp(m.i/SR+np.arange(m.n)/SR, t, g))
    def ot(m, x, titik): g = m.kurva(titik); return x*(g if x.ndim == 1 else g[:, None])
    def potong(m, x, akhir=0.0):
        """band berhenti serempak: simbal dipegang, senar diredam"""
        g = np.ones(m.n)
        for a, b, f in HARD:
            i, j, q = int((a+akhir)*SR)-m.i, int(b*SR)-m.i, int(f*SR)
            if j <= 0 or i >= m.n: continue
            k = np.arange(max(0, i), min(m.n, max(i+1, j))); g[k] = np.minimum(g[k], np.cos(np.clip((k-i)/q, 0, 1)*np.pi/2)**2)
        return x*(g if x.ndim == 1 else g[:, None])
    def ukur(m, nama, x, a=None, b=None):
        """kekerasan stem pada chorus pertama (atau a..b), dicatat untuk laporan"""
        a = CH[0] if a is None else a; b = CH[1] if b is None else b; i, j = int(a*SR)-m.i, int(b*SR)-m.i
        if i >= 0 and j <= m.n: m.lap[nama] = round(float(lufs(x[i:j])), 1)
# titik band benar-benar diam: (mulai, sampai, lama redam)
HARD = [(at(B['riff1'], -.45), at(B['riff1'], -.03), .04), (at(B['v1b']+7, .8), at(B['pre1'], -2), .09), (at(B['pre1']+7, 5.1), at(B['cho1'], -.03), .07), (at(B['v2c']+4, 5.2), at(B['pre2'], -.03), .20), (at(B['pre2']+7, 5.1), at(B['cho2'], -.03), .07),
        (at(B['bra']+7, 5.6), at(B['brb'], 0), .32), (at(B['brb']+8, 0), at(B['brc'], -.03), .25), (at(B['build']+3, 6.0), at(B['fin'], -.03), .06), (at(B['fin2'], 1.7), at(B['fin3'], -.03), .07), (at(B['stop'], -.10), at(B['stop'], 14), .30)]
CH = (S.sec_t('cho1')+.1, S.sec_t('cho1')+27)
# keras dasar tiap stem (dB dari nilai rekaman)
G = dict(kick_in=4.5, kick_sub=-1.0, snare_atas=3.1, snare_bawah=-3.8, tom=1.7, hihat=-7.3, oh_simbal=0, oh_kulit=-1.8, ruang_dekat=-1.6, ruang_ms=-4.9, ruang_jauh=1.6,
         bas_bawah=1.6, bas_kotor=-16.0, gL=-13.1, gR=-7.0, gL2=-15.1, gR2=-18.9, gC=-7.6, gLD=-10, dengung=0, organ_q=3, organ_l=-3.6, organ_p=0, piano=-5, pedal=-10, kotak=3, mengembang=-9, melodi=0)
def drum(m):
    """mengembalikan (drum stereo, kiriman gema)"""
    k = m.st('kick_in'); k = lp(peq(peq(peq(hp(k, 32), 62, 1.1, 2.0), 360, .9, -6.5), 4300, 1.0, 5.5), 12500, 1)*db(G['kick_in']); k += lp(hp(m.st('kick_sub'), 30), 190, 2)*db(G['kick_sub'])
    s = m.st('snare_atas'); s = shelf(peq(peq(hp(s, 85), 185, 1.2, 1.5), 520, 1.2, -3.0), 5200, 4.0)*db(G['snare_atas']); s += shelf(hp(m.st('snare_bawah'), 260), 6000, 2.5)*db(G['snare_bawah'])
    s, g = kompresor(s, -13, 2.0, .014, .09, 8); m.gr['snare'] = g
    t = m.st('tom'); t = shelf(peq(peq(hp(t, 48), 88, 1, 2.0), 420, .9, -6.0), 4200, 4.5)*db(G['tom'])
    D = pan(k, 0)+pan(s, .03)+t; kirim = (pan(s, 0)*.13+t*.08).astype(np.float32); del k, s, t
    o = m.st('oh_simbal'); o = shelf(peq(hp(o, 300), 3300, .9, -2.0), 9500, 1.5)*db(G['oh_simbal']); o += pan(hp(m.st('hihat'), 600), -.42)*db(G['hihat'])
    o = m.ot(o, [(0, 0), ('v1b', 3.0), ('pre1', 2.0), ('cho1', 0), ('v2a', 2.0), ('v2c', .5), ('cho2', 0), ('fin', -.6)]); o += hp(m.st('oh_kulit'), 130)*db(G['oh_kulit']); D += o; del o
    r = pan(m.st('ruang_dekat'), 0)*db(G['ruang_dekat'])+m.st('ruang_ms')*db(G['ruang_ms']); r = peq(hp(r, 75), 420, .8, -2.5); f = hp(m.st('ruang_jauh'), 90)*db(G['ruang_jauh']); D += r+f; del r, f; gc.collect()
    D = m.potong(D); D, g = kompresor(D, -15, 1.5, .028, .13, 8, kunci_hp=70); m.gr['drum'] = g                                                                      # kompresor bus drum: 1,5:1
    D = m.ot(D, [(0, -3.0), ('v1a', -3.0), ('riff1', .3), ('v1b', -1.0), ('pre1', -.6), ('cho1', 0), ('riff2', .2), ('v2a', -.4), ('v2c', 0), ('pre2', 0), ('cho2', .4), ('bra', .7), ('brc', 0), ('build', .2), ('fin', .6), ('fin3', .6)])
    m.ukur('drum', D); return D, kirim
def band(m):
    """semua instrumen tanpa melodi"""
    out = np.zeros((m.n, 2), np.float32); kp = np.zeros((m.n, 2), np.float32); kh = np.zeros((m.n, 2), np.float32)
    D, kirim = drum(m); out += D.astype(np.float32); kp += kirim; del D, kirim; gc.collect()
    # bas: bagian bawah bersih dan rata, bagian atas lewat preamp kotor
    b = m.st('bas_di'); b = lp(peq(hp(b, 32), 90, .9, 1.5), 260, 2); b, g = kompresor(b, -22, 3.0, .012, .14, 8); m.gr['bas'] = g; b = b*db(G['bas_bawah']); b += lp(hp(peq(peq(m.st('bas_kotor'), 620, .6, 8.0), 4000, 1.1, -7.0), 200, 2), 5000, 1)*db(G['bas_kotor'])
    b = m.ot(m.potong(b), [(0, 0), ('v1b', -1.0), ('pre1', -.5), ('cho1', 0), ('v2a', -.3), ('cho2', 0), ('bra', .5), ('fin', .5)]); m.ukur('bas', b); out += pan(b, 0).astype(np.float32); del b
    # gitar ritme: dua gitar di ujung kiri dan kanan, lapisan kedua menebalkan chorus
    X = np.zeros((m.n, 2)); tebal = [(0, -60), ('riff1', -3), ('v1b', -60), ('pre1', -6), ('cho1', 0), ('riff2', 0), ('v2a', -8), ('v2c', -3), ('cho2', .5), ('bra', 1), ('brb', 0), ('brc', .5), ('fin', 1), ('fin3', 1)]
    for n, p in (('gL', -1), ('gR', 1), ('gL2', -.78), ('gR2', .78)):
        x = m.st(n); x = shelf(peq(peq(peq(hp(x, 82), 155, .9, -3.2), 760, .7, 2.0), 2800, .75, -4.0), 6000, -1.0)
        x = x*db(G[n]); X += pan(m.ot(x, tebal) if n[-1] == '2' else x, p)
    X = m.ot(m.potong(X), [(0, -4), ('v1a', -4), ('riff1', -.4), ('v1b', -4.0), ('pre1', -2.2), ('cho1', 0), ('riff2', 0), ('v2a', -2.4), ('v2c', -1.0), ('pre2', -1.2), ('cho2', .4), ('bra', 1.1), ('brc', .6), ('build', .3), ('fin', .8), ('fin3', .8)])
    m.ukur('gitar', X); out += X.astype(np.float32); kp += (X*.035).astype(np.float32); del X; gc.collect()
    x = m.st('gC')*db(G['gC']); x = shelf(hp(x, 140), 6000, 2.0); x = m.ot(m.potong(x), [(0, 0), ('v1b', 4.0), ('pre1', 3.0), ('cho1', -1.5), ('cho2', -1.5), ('fin3', -1)]); m.ukur('gitar bersih (verse)', x, S.sec_t('v1b'), S.sec_t('v1b')+10); out += x.astype(np.float32); kh += (x*.16).astype(np.float32); del x
    x = hp(m.st('gLD'), 180)*db(G['gLD']); x = m.ot(m.potong(x), [(0, 0), ('riff2', 2.5), ('cho2', 0), ('bra', -.5), ('brc', -1), ('build', -2), ('fin', 0), (at(B['fin']+12), 3), ('fin3', -.5)]); d = int(.288*SR); e = np.zeros(m.n); e[d:] = lp(hp(x[:-d], 400), 2600)*.24; X = pan(x, .25)+pan(e, -.6); m.ukur('gitar lead (chorus 2)', X, S.sec_t('cho2'), S.sec_t('cho2')+12); out += X.astype(np.float32); kp += (X*.13).astype(np.float32); del x, X, e
    x = pan(m.ot(m.st('dengung'), [(0, -2), ('cho2', 0), ('build', -4), (at(B['stop'], -1), -9)]), -.25)*db(G['dengung']); out += x.astype(np.float32); kh += (x*.35).astype(np.float32); del x
    # organ, piano, kotak musik, simbal membesar
    x = m.st('organ_q')*db(G['organ_q'])+m.st('organ_l')*db(G['organ_l'])+lp(m.st('organ_p'), 1200, 1)*db(G['organ_p']); x = peq(hp(x, 34), 320, .8, -1.5); x = m.ot(m.potong(x, .05), [(0, 3.5), ('v1a', 3.5), ('riff1', 0), ('pre1', 1.5), ('cho1', 0), ('v2b', 2), ('v2c', 0), ('pre2', .5), ('cho2', .3), ('bra', 1.8), ('brc', .8), ('build', 0), ('fin3', .3), ('out1', 3)])
    m.ukur('organ (pembuka)', x, 1, 20); m.ukur('organ', x); out += x.astype(np.float32); kh += (x*.30).astype(np.float32); del x
    x = shelf(peq(m.st('piano'), 250, .8, -2.0), 5000, 1.5)*db(G['piano']); x = m.ot(x, [(0, .5), ('v1a', 0), ('v2b', 2), ('brb', 2), ('out1', 1.5), ('out2', 2.5), ('out3', 3), ('end', 5)]); x += m.st('pedal')*db(G['pedal']); m.ukur('piano (outro)', x, S.sec_t('out1'), S.sec_t('out1')+9); out += x.astype(np.float32); kh += (x*.20).astype(np.float32); del x
    x = m.ot(shelf(m.st('kotak'), 2600, -7.0)*db(G['kotak']), [(0, 0), ('brb', .8), ('out3', 0)]); m.ukur('kotak musik', x, S.sec_t('v2b'), S.sec_t('v2b')+8); out += x.astype(np.float32); kh += (x*.34).astype(np.float32); del x
    x = m.st('mengembang')*db(G['mengembang']); out += x.astype(np.float32); kh += (x*.1).astype(np.float32); del x; gc.collect()
    out += pelat(kp, 1.9, .014, .7, .3)*.9; kh = hp(kh, 170, 1); out += aula(kh, 2.7, .03, 1.1, 5200)*.9; return out
def melodi(m, bahasa):
    v = peq(peq(m.st('melodi_'+bahasa), 850, .9, -3.0), 2400, .8, 2.0)*db(G['melodi']); v = m.ot(v, [(0, -3.2), ('v1a', -3.2), (at(B['v1a']+8), -2.4), (at(B['v1a']+12), -1.2), ('v1b', -1.0), ('pre1', -.6), ('cho1', 0), ('v2a', -.6), ('v2b', 3.0), ('v2c', -.4), ('pre2', -.4), ('cho2', .2), ('bra', .3), ('brb', 1.0), ('brc', .2), ('build', 0), ('fin', .8), ('fin3', .5), ('stop', 3.0), ('out1', 3.2), ('out2', 3.0), ('out3', 3.0), ('out4', 2.5), ('out5', 4.0)])
    basah = m.kurva([(0, -7), ('v1b', -12), ('cho1', -13), ('v2b', -6), ('v2c', -13), ('bra', -12), ('brb', -5), ('brc', -12), ('fin', -14), ('stop', -6), ('out1', -7), ('out4', -6)]); d = int(60/S.BASE*.75*SR); e = np.zeros(m.n); e[d:] = lp(hp(v[:-d], 350), 2800)*.15; k = v*basah; m.ukur('melodi', v)
    return (pan(v, 0)+pan(e, .45)+pelat(k, 1.9, .02, .7, .3)*.8+aula(hp(k, 200, 1), 2.7, .03, 1.1, 5200)*.8).astype(np.float32)
def master(m, band_, V, keras=0.0, batas=-1.0):
    x = band_.astype(np.float64)
    if V is not None: x = peq(x, 1900, .7, -1.5)+V
    x = shelf(hp(x, 26, 2), 10500, .8)*db(keras); y, g = limiter(x, batas); m.gr['limiter'] = g; f = int(.02*SR)
    if m.i == 0: y[:f] *= np.linspace(0, 1, f)[:, None]
    if m.j == N: f = int(1.0*SR); y[-f:] *= np.linspace(1, 0, f)[:, None]
    return y
def ringkas_gr(g): d = -20*np.log10(np.maximum(g, 1e-6)); a = d[d > .05]; return 'maks %.1f dB, rata-rata saat bekerja %.1f dB, bekerja %.0f%% waktu' % (d.max(), a.mean() if len(a) else 0, 100*len(a)/len(d))
if __name__ == '__main__':
    import soundfile as sf
    keras = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0; m = Mix(); b = band(m); print('stem (LUFS chorus 1):', m.lap)
    for k in ('snare', 'drum', 'bas'): print('kompresor', k, ringkas_gr(m.gr[k]))
    for nama, bhs in (('instrumental', None), ('melodi-indonesia', 'id'), ('melodi-inggris', 'en')):
        V = melodi(m, bhs) if bhs else None; y = master(m, b, V, keras); print(nama, '| limiter', ringkas_gr(m.gr['limiter'])); sf.write(f'{KERJA}/{nama}.wav', y.astype(np.float32), SR, subtype='PCM_24'); del y, V; gc.collect()
    json.dump({k: float(v) for k, v in m.lap.items()}, open(KERJA+'/lapor.json', 'w'))
