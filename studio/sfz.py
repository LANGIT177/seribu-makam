# -*- coding: utf-8 -*-
"""Pembaca SFZ kecil: #include, #define, dan header bertingkat."""
import re, os
def muat(path):
    root=os.path.dirname(path); defs={}; out=[]
    def sub(s):
        for k in sorted(defs,key=len,reverse=True): s=s.replace(k,defs[k])
        return s
    def baca(p):
        try: teks=open(p,encoding='utf-8',errors='replace').read()
        except FileNotFoundError: print('tidak ada',p); return
        for l in teks.replace('\r','').split('\n'):
            l=l.split('//')[0].strip()
            if not l: continue
            m=re.match(r'#include\s+"([^"]+)"',l)
            if m: baca(os.path.normpath(os.path.join(root,sub(m[1])))); continue
            pos=0
            while True:
                m=re.match(r'\s*#define\s+(\$\w+)\s+(\S+)',l[pos:])
                if not m: break
                defs[m[1]]=sub(m[2]); pos+=m.end()
            l=l[pos:].strip()
            if l: out.append(sub(l))
    baca(path); return ' '.join(out)
def wilayah(teks):
    lvl={'global':{},'master':{},'group':{}}; regs=[]; default=''
    for m in re.finditer(r'<(\w+)>([^<]*)',teks):
        h,b=m[1],m[2]; op={}
        for q in re.finditer(r'(\w+)=(.*?)(?=\s+\w+=|$)',b.strip()): op[q[1]]=q[2].strip()
        if h=='control': default=op.get('default_path',default); continue
        if h=='global': lvl['global']=op; lvl['master']={}; lvl['group']={}
        elif h=='master': lvl['master']=op; lvl['group']={}
        elif h=='group': lvl['group']=op
        elif h=='region':
            d={}; [d.update(lvl[k]) for k in ('global','master','group')]; d.update(op); d['_path']=default; regs.append(d)
    return regs
