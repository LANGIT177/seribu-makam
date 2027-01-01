# -*- coding: utf-8 -*-
"""Alat ukur: kekerasan, dinamika pukulan, keseimbangan frekuensi, lebar stereo per bagian lagu."""
import numpy as np, subprocess, sys
from scipy.signal import butter, sosfilt, resample_poly, lfilter
def baca(p, sr=48000):
    r = subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(sr),'-'], capture_output=True); return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(np.float64), sr
def kbobot(x, fs):
    f0,G,Q=1681.974450955533,3.999843853973347,.7071752369554196; K=np.tan(np.pi*f0/fs); Vh=10**(G/20); Vb=Vh**.4996667741545416; a0=1+K/Q+K*K
    y=lfilter([(Vh+Vb*K/Q+K*K)/a0,2*(K*K-Vh)/a0,(Vh-Vb*K/Q+K*K)/a0],[1,2*(K*K-1)/a0,(1-K/Q+K*K)/a0],x,axis=0)
    f0,Q=38.13547087602444,.5003270373238773; K=np.tan(np.pi*f0/fs); a0=1+K/Q+K*K; return lfilter([1,-2,1],[1,2*(K*K-1)/a0,(1-K/Q+K*K)/a0],y,axis=0)
def lufs_int(x, fs):
    y=kbobot(x,fs); h=int(.1*fs); n=len(y)//h; e=(y[:n*h]**2).reshape(n,h,-1).mean(1).sum(1); b=np.convolve(e,np.ones(4)/4,'valid'); L=-.691+10*np.log10(b+1e-12)
    g=b[L>-70]; r=-.691+10*np.log10(g.mean())-10; g=b[(L>-70)&(L>r)]; return -.691+10*np.log10(g.mean())
def lufs_st(x, fs, win=3.0, hop=.5):
    y=kbobot(x,fs); c=np.cumsum(np.concatenate([[0],(y**2).sum(1)])); w=int(win*fs); h=int(hop*fs); i=np.arange(0,len(x)-w,h); return (i+w/2)/fs, -.691+10*np.log10((c[i+w]-c[i])/w+1e-12)
def truepeak(x):
    u=np.abs(resample_poly(x,4,1,axis=0)); return 20*np.log10(u.max()+1e-12)
TH=[25,31.5,40,50,63,80,100,125,160,200,250,315,400,500,630,800,1000,1250,1600,2000,2500,3150,4000,5000,6300,8000,10000,12500,16000]
def ltas(x, fs):
    m=x.mean(1) if x.ndim==2 else x; n=16384; w=np.hanning(n); k=(len(m)-n)//(n//2); P=np.zeros(n//2+1)
    for i in range(max(1,k)): P+=np.abs(np.fft.rfft(m[i*n//2:i*n//2+n]*w))**2
    f=np.fft.rfftfreq(n,1/fs); return np.array([10*np.log10(P[(f>=c/2**(1/6))&(f<c*2**(1/6))].sum()/max(1,k)+1e-20) for c in TH])
def crest(x, fs, lo=None, hi=None):
    y=x
    if lo: y=sosfilt(butter(4,[lo,hi],'bp',fs=fs,output='sos'),y,axis=0)
    w=int(.4*fs); n=len(y)//w; b=y[:n*w].reshape(n,w,-1); pk=np.abs(b).max((1,2)); r=np.sqrt((b**2).mean((1,2))); ok=r>r.max()*.1; return float(np.median(20*np.log10(pk[ok]/r[ok])))
