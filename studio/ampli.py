# -*- coding: utf-8 -*-
"""Ampli gitar: menjalankan rekaman ampli Neural Amp Modeler (WaveNet standar) dengan numpy, 48 kHz mono."""
import numpy as np, json
def _muat(path):
    d = json.load(open(path)); w = np.array(d['weights'], np.float32); p = 0; arr = []
    def ambil(*s):
        nonlocal p; n = int(np.prod(s)); q = w[p:p+n].reshape(s); p += n; return q
    for c in d['config']['layers']:
        ch, k = c['channels'], c['kernel_size']; assert not c['gated'] and c['activation'] == 'Tanh'
        A = dict(re=ambil(ch, c['input_size'], 1)[:, :, 0], L=[], dil=c['dilations'])
        for _ in c['dilations']: A['L'].append((ambil(ch, ch, k), ambil(ch), ambil(ch, c['condition_size'], 1)[:, :, 0], ambil(ch, ch, 1)[:, :, 0], ambil(ch)))
        A['head'] = ambil(c['head_size'], ch, 1)[:, :, 0]; A['hb'] = ambil(c['head_size']) if c['head_bias'] else None; arr.append(A)
    skala = float(w[p]); assert p+1 == len(w), (p, len(w)); return arr, skala
def _blok(arr, skala, x):
    c = x[None, :]; y = c; head = None
    for A in arr:
        y = A['re'] @ y
        for (W, b, M, O, ob), dl in zip(A['L'], A['dil']):
            n = y.shape[1]; k = W.shape[2]; z = np.zeros_like(y)
            for i in range(k):
                s = (k-1-i)*dl
                if s < n: z[:, s:] += W[:, :, i] @ y[:, :n-s]
            z += M @ c; z += b[:, None]; np.tanh(z, out=z); head = z.copy() if head is None else head+z; y = y + O @ z + ob[:, None]
        head = A['head'] @ head
        if A['hb'] is not None: head = head + A['hb'][:, None]
    return skala*head[0]
def jalankan(path, x, blok=1 << 17):
    """x: mono float 48 kHz. Hasil sama panjang."""
    arr, skala = _muat(path); rf = sum((W.shape[2]-1)*dl for A in arr for (W, *_), dl in zip(A['L'], A['dil']))+1
    x = np.concatenate([np.zeros(rf, np.float32), np.asarray(x, np.float32)]); out = np.empty(len(x)-rf, np.float32); i = 0
    while i < len(out):                                    # bagian yang benar-benar diam dilewati
        j = min(len(out), i+blok); s = x[i:j+rf]; out[i:j] = _blok(arr, skala, s)[rf:] if s.any() else 0.0; i = j
    return out.astype(np.float64)
