# Undo LF->CRLF damage in the 24-bit guitar WAVs. The original size in the RIFF header tells exactly how many
# CR LF pairs were genuine; dynamic programming finds where they were by minimising sample roughness.
import numpy as np, glob, os, struct, soundfile as sf
from numba import njit
from lokasi import SAMPEL
SRC=SAMPEL+'/karoryfer.black-and-green-guitars/Samples/'; DST=SAMPEL+'/gitar-diperbaiki/'
def rd4(b,k):
    o=b''
    while len(o)<4:
        if b[k:k+2]==b'\r\n': o+=b'\n'; k+=2
        else: o+=b[k:k+1]; k+=1
    return struct.unpack('<I',o)[0],k
def s24(a): 
    v=a[:,0].astype(np.int32)|(a[:,1].astype(np.int32)<<8)|(a[:,2].astype(np.int32)<<16); return np.where(v>=1<<23,v-(1<<24),v)/(1<<23)
@njit
def dp(cost,s,K):
    J=len(s); INF=1e18; best=np.full(K+1,INF); back=np.zeros((J,K+1),np.uint8); best[0]=cost[0,s[0]%3]
    for j in range(1,J):
        nb=np.full(K+1,INF)
        for k in range(K+1):
            a=best[k]; b=best[k-1] if k>0 else INF
            if b<a: nb[k]=b; back[j,k]=1
            else: nb[k]=a
            nb[k]+=cost[j,(s[j]+k)%3]
        best=nb
    path=np.zeros(J,np.uint8); k=K
    for j in range(J-1,0,-1):
        path[j]=back[j,k]; k-=back[j,k]
    return path,best[K],k
def fix(b):
    riff,_=rd4(b,4); i=b.find(b'data'); n,k=rd4(b,i+4); head=b[:i].replace(b'\r\n',b'\n')
    f=head.find(b'fmt '); ch,sr=struct.unpack('<HI',head[f+10:f+16]); bits=struct.unpack('<H',head[f+22:f+24])[0]
    hl=len(head)+8; total=riff+8-hl; parts=b[k:].split(b'\r\n'); allLF=b'\n'.join(parts); K=total-len(allLF)
    if K<0 or K>400: return None
    lens=np.array([len(p) for p in parts],np.int64); s=np.zeros(len(parts),np.int64); s[1:]=np.cumsum(lens[:-1]+1)-0
    # segment j covers bytes s[j]-1 (the LF) .. s[j]+len ; phase of a sample start = position mod 3
    raw=np.frombuffer(allLF,np.uint8); cost=np.zeros((len(parts),3))
    cum=[]
    for ph in range(3):
        m=(len(raw)-ph)//3; v=s24(raw[ph:ph+m*3].reshape(-1,3)); d=np.minimum(np.abs(np.diff(v,2)),.5)+1e-9; cum.append(np.concatenate([[0],np.cumsum(d)]))
    st=np.maximum(s-1,0)
    for j in range(len(parts)):
        a=st[j]; e=s[j]+lens[j]
        for ph in range(3):          # ph = phase in raw coordinates
            i0=(a-ph+2)//3; i1=(e-ph)//3-2
            if i1>i0>=0: cost[j,ph]=cum[ph][min(i1,len(cum[ph])-1)]-cum[ph][min(i0,len(cum[ph])-1)]
    # with k kept bytes before it, raw position p sits at p+k; a sample starts where (p+k)%3==0 -> raw phase = (-k)%3
    c2=np.zeros_like(cost)
    J=len(parts); K=int(K); CC=np.zeros((J,3))
    for r in range(3): CC[:,r]=cost[:,(-r)%3]          # index by k%3
    path,bc,_=dp(CC,np.zeros(J,np.int64),K)
    out=bytearray(parts[0])
    for j in range(1,J): out+=(b'\r\n' if path[j] else b'\n')+parts[j]
    return bytes(out),n,sr,ch,bits,J-1,K
if __name__=='__main__':
    os.makedirs(DST,exist_ok=True); rep=[]; fail=[]
    for p in sorted(glob.glob(SRC+'*/*/*.wav')):
        r=fix(open(p,'rb').read())
        if r is None: fail.append(p); continue
        d,n,sr,ch,bits,c,K=r; m=min(n,len(d))//3*3; x=s24(np.frombuffer(d[:m],np.uint8).reshape(-1,3)).astype(np.float32)
        q=p[len(SRC):].replace('/','_'); sf.write(DST+q,x,sr,subtype='PCM_24')
        h=sr//200; kk=len(x)//h; rr=np.abs(np.diff(x,2,prepend=0,append=0))[:kk*h].reshape(kk,h).max(1)
        rep.append((q,n,m,K,float((rr>0.6).mean()),float(np.abs(x).max())))
    bad=[r for r in rep if r[2]!=r[1] or r[4]>0]
    print(len(rep),'ok; failed',len(fail),'; mismatch or bursts:',len(bad))
    for r in bad[:15]: print(r)
