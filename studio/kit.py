# -*- coding: utf-8 -*-
"""Peta sampel Naked Drums (Wilkinson Audio, CC-BY 4.0) dari file SFZ-nya."""
import sfz, json, os
from lokasi import SAMPEL
DASAR = SAMPEL+'/naked/Wilkinson Audio/Naked Drums/'
MIC = {'20':'kin','21':'ksub','22':'st1','23':'st2','24':'sbot','25':'tom','26':'tom','27':'tom','28':'tom','29':'tom','30':'hh','31':'rd','42':'oh','43':'cr','44':'fr','45':'ms','46':'chn'}
def peta():
    out = {}
    for d in sfz.wilayah(sfz.muat(DASAR+'Stereo/Naked Drums.sfz')):
        if d.get('trigger') or 'on_locc130' in d or d.get('sw_last') not in (None, '12'): continue
        m = [v for k, v in MIC.items() if 'locc'+k in d]
        if not m: continue
        rr = int(d.get('seq_position', 1)); lay = (int(d.get('lovel', 1)), int(d.get('hivel', 127)))
        if 'seq_position' not in d and d['group_label'] not in ('Choke',): continue
        k = d['master_label']+'/'+d['group_label']; vol = float(d.get('volume', 0))+float(d.get('group_volume', 0))+float(d.get('master_volume', 0))
        out.setdefault(k, {}).setdefault(lay, {}).setdefault(rr, {})[m[-1]] = (DASAR+'Samples/'+d['sample'], vol, float(d.get('tune', 0)))
    return out
if __name__ == '__main__':
    p = peta()
    for k, v in p.items(): print(k, {l: len(r) for l, r in v.items()}, sorted(next(iter(next(iter(v.values())).values())).keys()))
