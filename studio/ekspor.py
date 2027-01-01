# -*- coding: utf-8 -*-
"""Ekspor MIDI (satu file per bahasa) dan data waktu untuk website."""
import json, numpy as np, mido, soundfile as sf, lagu as S, aransemen as A, sys
from lokasi import KERJA
OUT=sys.argv[1]; TPB=480
# detik -> tick lewat peta tempo per ketuk
beats=[]; tick=0; T0=S.bars[0]['t0']
for b in S.bars:
    for k in range(int(b['beats'])): beats.append((b['bt'][k],b['bt'][k+1],tick)); tick+=TPB
bt=np.array([x[0] for x in beats]); END=beats[-1][1]
def tk(t):
    i=int(np.clip(np.searchsorted(bt,t+1e-6)-1,0,len(beats)-1)); a,b,q=beats[i]; return max(0,int(round(q+(t-a)/(b-a)*TPB)))
mid=mido.MidiFile(type=1,ticks_per_beat=TPB); tr=mido.MidiTrack(); mid.tracks.append(tr); ev=[(0,mido.MetaMessage('track_name',name='Seribu Makam di Bawah Namaku'))]
last=None; sig=None; tick=0
LBL={'prolog':'Prolog','v1a':'Verse I baris 1-4','riff1':'Riff','v1b':'Verse I baris 5-8','pre1':'Pre-Chorus 1','cho1':'Chorus 1','riff2':'Interlude','v2a':'Verse II baris 1-4','v2b':'Verse II lilin','v2c':'Verse II baris 7-8','pre2':'Pre-Chorus 2','cho2':'Chorus 2','bra':'Bridge a','brb':'Bridge b','brc':'Bridge c','build':'Build','fin':'Final Chorus','fin2':'2/4','fin3':'Final Chorus (lanjutan)','stop':'Sekali lagi','out1':'Outro','out2':'Outro baris 3-4','out3':'Outro lilin','out4':'Namun bukan kali ini','out5':'Bukan kali ini','end':'Akhir'}
for b in S.bars:
    if b['i']==0: ev.append((tick,mido.MetaMessage('marker',text=LBL[b['sec']])))
    if b['beats']!=sig: sig=b['beats']; ev.append((tick,mido.MetaMessage('time_signature',numerator=int(sig),denominator=4)))
    for k in range(int(b['beats'])):
        us=int(round((b['bt'][k+1]-b['bt'][k])*1e6))
        if last is None or abs(us-last)>50: ev.append((tick,mido.MetaMessage('set_tempo',tempo=us))); last=us
        tick+=TPB
def write(track,ev):
    ev.sort(key=lambda e:(e[0],0 if e[1].type in('note_off','track_name','program_change') else 1)); p=0
    for t,m in ev: track.append(m.copy(time=t-p)); p=t
write(tr,ev)
def track(name,ch,prog,notes,lyr=None):
    t=mido.MidiTrack(); mid.tracks.append(t); ev=[(0,mido.MetaMessage('track_name',name=name))]
    if prog is not None: ev.append((0,mido.Message('program_change',channel=ch,program=prog)))
    for a,d,n,v in notes: x=tk(a); y=max(x+10,tk(a+d)-1); ev+=[(x,mido.Message('note_on',channel=ch,note=int(n),velocity=int(np.clip(v*110+12,1,127)))),(y,mido.Message('note_off',channel=ch,note=int(n),velocity=0))]
    for a,s in (lyr or []): ev.append((tk(a),mido.MetaMessage('lyrics',text=s)))
    write(t,ev)
VS={'':.65,'b':.9,'s':1.0,'c':.6,'r':.42,'w':.2}
GM=dict(K=36,S=38,R=37,H=42,J=46,O=46,C=49,D=57,Y=51,T=48,F=43)
def lirik(baris):
    """suku kata untuk MIDI; suku yang hanya meneruskan suku sebelumnya tidak diberi teks"""
    o=[]
    for l in baris:
        for w in l['words']: q=[y for y in w if not y['sambung']]; o+=[(y['t0'],y['s']+(' ' if y is q[-1] else '-')) for y in q]
    return o
peta=mid.tracks[0]
for bahasa,berkas,judul in (('id','seribu-makam.mid','Seribu Makam di Bawah Namaku'),('en','seribu-makam-english.mid','A Thousand Graves Beneath My Name')):
    mid=mido.MidiFile(type=1,ticks_per_beat=TPB); mid.charset='utf-8'; t=mido.MidiTrack(peta); t[0]=mido.MetaMessage('track_name',name=judul,time=0); mid.tracks.append(t); B=S.BAHASA[bahasa]
    track('Vokal (melodi)',0,53,[(y['t0'],y['t1']-y['t0'],y['n'],VS[y['f']]) for l in B for y in l['syl']],lirik(B))
    for nm,k,ch,pr in [('Gitar kiri','L',1,30),('Gitar kanan','R',2,30),('Gitar bersih','CL',3,27),('Gitar lead','LD',4,29)]: track(nm,ch,pr,[(t,d,n,v) for t,d,ns,v,a in A.GT[k] for n in ns])
    track('Bas',5,34,[(t,d,n,v) for t,d,n,v,a in A.BS]); track('Organ',6,19,[(t,d,n,v) for t,d,n,v,s in A.OR]); track('Piano',7,0,[(t,d,n,v) for t,d,n,v in A.PN]); track('Kotak musik',8,10,[(t,.5,n,v) for t,n,v in A.MB])
    track('Drum',9,None,[(t,.08,GM[p],v) for t,p,v in A.DR]); mid.save(OUT+'/'+berkas); print('MIDI',berkas,len(mid.tracks),'track, panjang %.1f dtk (audio %.1f)'%(mid.length,END-T0))
# data website: dipakai index.html (kedua bahasa) dan produksi.html (versi Indonesia)
import os
x,SR=sf.read(os.path.join(KERJA,'instrumental.wav'),dtype='float32'); h=int(SR*.5); n=len(x)//h; r=np.sqrt((x[:n*h].reshape(n,h*2)**2).mean(1)); e=np.clip((20*np.log10(r+1e-6)+38.5)/26,0,1)
T={s['id']:round(S.sec_t(s['id']),2) for s in S.secs}; nm=lambda n:['C','C♯','D','E♭','E','F','F♯','G','A♭','A','B♭','B'][n%12]+str(n//12-1)
rate=lambda b:round(60*b['beats']/(b['t1']-b['t0']))
lompat=[]
for l in S.LINES:
    for w in l['words']:
        if ''.join(y['s'] for y in w).lower().strip(',.?') in ('namaku','namamu'): lompat.append(dict(t=round(w[0]['t0'],2),v=w[1]['n']-w[0]['n'],l=l['text'].rstrip(',.?'),s={'verse-1':'V1','verse-2':'V2','chorus-1':'C1','chorus-2':'C2','final-chorus':'Final','outro':'Outro'}[l['sec']]))
jangkau=[]
for sid,nama,kt in [('verse-1','Verse I','V1'),('pre-chorus-1','Pre-Chorus','Pre'),('chorus-1','Chorus','Chorus'),('verse-2','Verse II','V2'),('bridge','Bridge','Bridge'),('final-chorus','Final','Final'),('outro','Outro','Outro')]:
    ys=[y for l in S.LINES if l['sec']==sid for y in l['syl']]; cl=[y['n'] for y in ys if y['f']!='s']; sc=[y['n'] for y in ys if y['f']=='s']; d=np.array([y['t1']-y['t0'] for y in ys]); c=int(round((d*np.array([y['n'] for y in ys])).sum()/d.sum()))
    jangkau.append(dict(s=nama,k=kt,a=min(cl),b=max(cl),p=c,x=max(sc) if sc else 0,na=nm(min(cl)),nb=nm(max(cl)),np=nm(c)))
teriak=lambda teks,ke:[l for l in S.LINES if l['text'].startswith(teks) and l['sec'] in ('bridge','final-chorus')][0]['syl'][ke]['t0']
data=dict(dur=round(len(x)/SR,2),secs=list(T.items()),
  lines={k:[[round(l['t0'],2),round(l['t1'],2),[round(w[0]['t0'],2) for w in l['words']],l['nsuku']] for l in B] for k,B in S.BAHASA.items()},      # mulai, selesai, mulai tiap kata, banyak suku kata
  energy=[round(float(v),2) for v in e],
  bpm=[[round(b['t0'],2),rate(b)] for i,b in enumerate(S.bars) if i==0 or rate(b)!=rate(S.bars[i-1])],
  nama=[dict(t=T[k],s=a,l=b) for k,a,b in [('prolog','','Pembuka'),('v1a','V1','Verse I'),('pre1','Pre','Pre-Chorus'),('cho1','C1','Chorus'),('riff2','','Interlude'),('v2a','V2','Verse II'),('pre2','Pre','Pre-Chorus'),('cho2','C2','Chorus'),('bra','Bridge','Bridge'),('build','Final','Final Chorus'),('out1','Outro','Outro')]],
  hitung=[dict(t=0 if k=='prolog' else T[k],n=n) for k,n in [('prolog',3),('riff1',4),('v2b',3),('v2c',4),('brb',3),('brc',4),('stop',0),('out1',3),('out4',0)]],
  scream=[round(t,2) for t in (teriak('Untuk',9),teriak('Oh, kuburkan',0),teriak('Oh, Aisyah',0),teriak('Ada seribu',11),teriak('Aku ’kan tetap',11))],lompat=lompat,jangkau=jangkau)
js=json.dumps(data,ensure_ascii=False,separators=(',',':')); open(os.path.join(OUT,'lagu.js'),'w',encoding='utf-8').write('/* Dibuat oleh studio/ekspor.py. Waktu dalam detik. */\nwindow.LAGU='+js+';\n'); print('lagu.js',len(js),'byte; scream',data['scream'])
