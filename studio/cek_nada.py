# -*- coding: utf-8 -*-
"""Memeriksa bahwa nada setiap instrumen benar: satu per satu dimainkan, lalu diukur."""
import numpy as np, sys
import lagu as S, aransemen as A, tuts as T, gitar as G
SR = 48000
def nada_dasar(x, g):
    """frekuensi yang deret harmoniknya paling lengkap, dicari sampai 7 semitone di atas dan di bawah g"""
    X = np.abs(np.fft.rfft(x*np.hanning(len(x)), 1 << 19)); f = np.fft.rfftfreq(1 << 19, 1/SR); c = g*2**(np.arange(-700, 701)/1200*1.0); s = np.zeros(len(c))
    for h in (1, 2, 3, 4, 5): s += np.log(np.interp(c*h, f, X)+.02*X.max())/h**.5
    return 1200*np.log2(c[np.argmax(s)]/g)
def uji(nama, buat, nada, a=.15, b=.75):
    y = buat([(i*2.0+.1, n) for i, n in enumerate(nada)], int((len(nada)*2+1)*SR)); y = (y if y.ndim == 1 else y.mean(1)).astype(float); e = {S.name(n): round(float(nada_dasar(y[int((i*2+.1+a)*SR):int((i*2+.1+b)*SR)], 440*2**((n-69)/12)))) for i, n in enumerate(nada)}
    buruk = {k: v for k, v in e.items() if abs(v) > 25}; print('%-10s %2d nada, meleset terjauh %d sen%s' % (nama, len(nada), max(abs(v) for v in e.values()), '  PERIKSA '+str(buruk) if buruk else '')); return buruk
if __name__ == '__main__':
    salah = {}
    salah['bas'] = uji('bas', lambda e, N: T.bas([(t, 1.5, n, .9, 'r') for t, n in e], N), sorted({e[2] for e in A.BS}))
    for s in 'qlp': salah['organ '+s] = uji('organ '+s, lambda e, N, s=s: T.organ([(t, 1.5, n, .5, s) for t, n in e], N, s), sorted({e[2] for e in A.OR if e[4] == s}), .4, 1.3)
    salah['piano'] = uji('piano', lambda e, N: T.piano([(t, 1.5, n, .5) for t, n in e], N), sorted({e[2] for e in A.PN}))
    salah['kotak'] = uji('kotak', lambda e, N: T.kotak([(t, n, .9) for t, n in e], N), sorted({e[1] for e in A.MB}), .03, .6)
    semua = sorted({n for k in A.GT for e in A.GT[k] for n in e[2]})
    for g in ('black', 'fsbs'): salah['gitar '+g] = uji('gitar '+g, lambda e, N, g=g: G.main([(t, 1.5, [n], .9, 'o') for t, n in e], g, N, 1), semua)
    salah['palm mute'] = uji('palm mute', lambda e, N: G.main([(t, .5, [n], .9, 'm') for t, n in e], 'fsbs', N, 1), sorted({n for k in 'LR' for e in A.GT[k] if e[4] == 'm' for n in e[2]}), .01, .2)
    sys.exit(any(salah.values()))
