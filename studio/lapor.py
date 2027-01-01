# -*- coding: utf-8 -*-
"""Laporan kekerasan dan dinamika satu atau beberapa file audio. Pemakaian: python3 lapor.py file.wav ..."""
import sys, numpy as np, ukur as U, lagu as S
Q=['v1a','riff1','v1b','pre1','cho1','v2a','v2b','pre2','cho2','bra','brb','brc','fin','fin3','stop','out1','out2','out3']
def lapor(p):
    x,fs=U.baca(p); t,l=U.lufs_st(x,fs); I=U.lufs_int(x,fs); tp=U.truepeak(x); e=[S.sec_t(k) for k in Q]+[S.sec_t('out4')]; r=[]
    for i,k in enumerate(Q): a,b=e[i],min(e[i+1],e[i]+40); q=l[(t>a+1)&(t<b-.5)]; r.append('%s %.1f'%(k,np.median(q) if len(q) else np.nan))
    c={k:U.crest(x[int(S.sec_t(k)*fs):int((S.sec_t(k)+d)*fs)],fs) for k,d in (('cho1',27),('v2a',12),('fin',20))}
    g=l[l>-50]; print(p.split('/')[-1],'| integrated %.1f LUFS | puncak %.1f dBTP | PLR %.1f | LRA~%.1f'%(I,tp,tp-I,np.percentile(g,95)-np.percentile(g,10)),'| crest',{k:round(v,1) for k,v in c.items()}); print('   ',' | '.join(r)); return x
if __name__=='__main__':
    for p in sys.argv[1:]: lapor(p)
