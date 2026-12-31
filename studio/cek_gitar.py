import soundfile as sf, numpy as np, glob, os, re, json
from lokasi import KERJA, SAMPEL
D=SAMPEL+'/gitar-diperbaiki/'; N={'c':0,'db':1,'d':2,'eb':3,'e':4,'f':5,'gb':6,'g':7,'ab':8,'a':9,'bb':10,'b':11}
def f0ac(x,sr,exp):
    s=int(.12*sr); n=int(.25*sr); w=x[s:s+n+4000]
    if len(w)<n: w=x[int(.05*sr):]; n=len(w)//2
    lo=int(sr/(exp*1.12)); hi=int(sr/(exp/1.12))+2
    a=w[:n]; r=np.array([np.dot(a[:n-hi],w[l:l+n-hi])/np.sqrt((a[:n-hi]**2).sum()*(w[l:l+n-hi]**2).sum()+1e-12) for l in range(lo,hi)])
    i=int(np.argmax(r)); 
    if 0<i<len(r)-1: d=(r[i-1]-r[i+1])/(2*(r[i-1]-2*r[i]+r[i+1])+1e-12)
    else: d=0
    return sr/(lo+i+d), r[i]
out={}; stats=[]
for p in sorted(glob.glob(D+'*.wav')):
    b=os.path.basename(p); m=re.match(r'(black|green)_(ord|stac)_(?:twang|staccato)_([a-g]b?)(\d)(?:_(f|mf|p))?_rr(\d)',b)
    if not m: continue
    g,art,nn,o,dy,rr=m.groups(); midi=N[nn]+12*(int(o))      # guitar is written an octave above its sound
    x,sr=sf.read(p); h=sr//200; k=len(x)//h; r=np.abs(np.diff(x,2,prepend=0,append=0))[:k*h].reshape(k,h).max(1); burst=int((r[4:]>.45).sum())
    f,c=f0ac(x,sr,440*2**((midi-69)/12)); cents=1200*np.log2(f/(440*2**((midi-69)/12)))
    e=np.sqrt(np.convolve(x**2,np.ones(882)/882,'same')); pk=e.max(); on=int(np.argmax(np.abs(x)>.08*np.abs(x).max()))
    t=np.where(e>pk*.1)[0][-1]/sr
    out[b]=dict(g=g,art=art,midi=midi,dyn=dy,rr=int(rr),cents=float(cents),corr=float(c),burst=burst,onset=on,rms=float(pk),t20=float(t),len=len(x)/sr)
json.dump(out,open(KERJA+'/gitar.json','w'))
good={k:v for k,v in out.items() if v['burst']==0 and v['corr']>.8 and abs(v['cents'])<45}
print(len(out),len(good))
for g in ['black','green']:
    for art in ['ord','stac']:
        ms=sorted({v['midi'] for v in good.values() if v['g']==g and v['art']==art}); print(g,art,ms[0],ms[-1],'missing',[m for m in range(ms[0],ms[-1]+1) if m not in ms], 'count per low notes',{m:sum(1 for v in good.values() if v['g']==g and v['art']==art and v['midi']==m) for m in range(40,60)})
c=[v['cents'] for v in good.values() if v['midi']<65]; print('cents mean/sd',np.mean(c),np.std(c)); 
for k in ['green_ord_twang_e3_f_rr1.wav','black_ord_twang_e3_f_rr2.wav','green_stac_staccato_e3_rr1.wav','black_stac_staccato_a3_rr2.wav']: print(k,out.get(k))
