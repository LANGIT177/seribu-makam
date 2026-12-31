# -*- coding: utf-8 -*-
"""Komposisi "Seribu Makam di Bawah Namaku": tempo, akor, dan melodi vokal per suku kata.
Satu sumber untuk render audio, waktu lirik di website, dan tabel di dokumen."""
import re

# ---------- nada ----------
PC = {'C':0,'C#':1,'Db':1,'D':2,'D#':3,'Eb':3,'E':4,'F':5,'F#':6,'Gb':6,'G':7,'G#':8,'Ab':8,'A':9,'A#':10,'Bb':10,'B':11}
def midi(n):
    m = re.match(r'^([A-G][b#]?)(-?\d)$', n); return PC[m.group(1)] + 12*(int(m.group(2))+1)
NAMES = ['C','C#','D','Eb','E','F','F#','G','Ab','A','Bb','B']
def name(m): return NAMES[m % 12] + str(m//12 - 1)

# ---------- akor: (nada bas, nada-nada akor) ----------
CHORD = {
 'Dm':('D',['D','F','A']), 'Dm/C':('C',['D','F','A']), 'A/C#':('C#',['A','C#','E']), 'G/B':('B',['G','B','D']),
 'Bb':('Bb',['Bb','D','F']), 'A':('A',['A','C#','E']), 'A7':('A',['A','C#','E','G']), 'F/A':('A',['F','A','C']), 'Gm':('G',['G','Bb','D']),
 'F':('F',['F','A','C']), 'C':('C',['C','E','G']), 'C/E':('E',['C','E','G']), 'Eb':('Eb',['Eb','G','Bb']),
 'D5':('D',['D','A']), 'C#5':('C#',['C#','G#']), 'C5':('C',['C','G']), 'B5':('B',['B','F#']), 'Bb5':('Bb',['Bb','F']), 'A5':('A',['A','E']),
 'G5':('G',['G','D']), 'Eb5':('Eb',['Eb','Bb']), 'F5':('F',['F','C']), 'N':(None,[]),
}

# ---------- birama ----------
BASE, FAST = 156.0, 190.0
bars = []       # dict(sec, beats, b0, b1, ch=[(ketuk, akor)], i)
secs = []       # dict(id, bar0, nbar)
def add(sec, chords, beats=4, bpm=BASE, bpm1=None):
    """chords: daftar per birama; tiap isi 'Dm' atau 'D5 C#5' (dibagi rata)."""
    n = len(chords); b0 = len(bars)
    for i, c in enumerate(chords):
        cs = c.split(); ch = [(k*beats/len(cs), x) for k, x in enumerate(cs)]
        lo = bpm + ((bpm1 or bpm) - bpm)*i/n; hi = bpm + ((bpm1 or bpm) - bpm)*(i+1)/n
        bars.append(dict(sec=sec, beats=beats, b0=lo, b1=hi, ch=ch, i=i))
    secs.append(dict(id=sec, bar0=b0, nbar=n)); return b0

PRE = ['Gm','Gm','Bb','Bb','C','C','A','A']
CHO = ['Bb','C','Dm','F','Bb','C','Dm','F','Bb','A','Gm','Eb','Bb','F','Gm','C','A','A']
B = {}
B['prolog']  = add('prolog',  ['Dm','Dm','A/C#','A/C#'], 3)
B['v1a']     = add('v1a',     ['Dm','Dm','A/C#','A/C#','Dm/C','Dm/C','G/B','G/B','Bb','Bb','F/A','F/A','Gm','Gm','A','A7'], 3)
B['riff1']   = add('riff1',   ['D5','D5','D5','Bb5 A5'])
B['v1b']     = add('v1b',     ['Dm','Dm/C','Bb','A','Dm','Dm/C','Bb','A'])
B['pre1']    = add('pre1',    PRE)
B['cho1']    = add('cho1',    CHO)
B['riff2']   = add('riff2',   ['D5','D5','D5','Bb5 A5'])
B['v2a']     = add('v2a',     ['Dm','Dm/C','Bb','A','Dm','Dm/C','Bb','A'])
B['v2b']     = add('v2b',     ['F','C/E','Dm','A/C#','Bb','F/A','Gm','A'], 3)
B['v2c']     = add('v2c',     ['Bb','C','Gm','A','A'])
B['pre2']    = add('pre2',    PRE)
B['cho2']    = add('cho2',    CHO + ['Dm','Dm'])
B['bra']     = add('bra',     ['Dm','Dm','Eb','Eb','Gm','C','F','F'])
B['brb']     = add('brb',     ['F','C/E','Dm','A/C#','Bb','F/A','Gm','A','N'], 3)
B['brc']     = add('brc',     ['Dm','Bb','Gm','A','Dm','C','Bb','A'])
B['build']   = add('build',   ['A5','A5','A5','A5'], 4, BASE, FAST)
B['fin']     = add('fin',     ['D5 C#5','C5 B5','Bb5','A5',  'D5 C#5','C5 B5','Bb5','A5',  'D5','F5','Bb5','A5',  'D5 C#5','C5 B5','Bb5 A5','G5 Eb5'], 4, FAST)
B['fin2']    = add('fin2',    ['A5'], 2, FAST)                       # birama 2/4: "tersandung"
B['fin3']    = add('fin3',    ['Gm','Eb','Bb','F','Gm','C','F','A',  'D5 C#5','C5 B5','Bb5','A5',  'Gm','A'], 4, FAST)
B['stop']    = add('stop',    ['N','N'], 4, 100, 92)
B['out1']    = add('out1',    ['Dm','A/C#','Dm/C','G/B','Bb','F/A','Gm','A'], 3, 144, 138)
B['out2']    = add('out2',    ['Dm','A/C#','Dm/C','G/B','Bb','F/A','Gm','A','A'], 3, 138, 118)
B['out3']    = add('out3',    ['F','C/E','Dm','A/C#','Bb','F/A','Gm','A'], 3, 118, 104)
B['out4']    = add('out4',    ['N','N','N','N'], 3, 104, 92)
B['out5']    = add('out5',    ['N','N','N','N','N'], 3, 90, 80)
B['end']     = add('end',     ['N','N','N','N'], 3, 84, 84)

# ---------- waktu ----------
t = 0.35
for b in bars:
    n = b['beats']; bt = [t]
    for k in range(int(n)):
        bpm = b['b0'] + (b['b1']-b['b0'])*(k+.5)/n; bt.append(bt[-1] + 60/bpm)
    b['bt'] = bt; b['t0'] = t; t = bt[-1]; b['t1'] = t
TOTAL = t
def at(bar, unit=0.0):
    """detik pada birama `bar` + `unit` ketuk seperdelapan (boleh negatif atau melewati birama)."""
    while unit < 0: bar -= 1; unit += bars[bar]['beats']*2
    while bar < len(bars)-1 and unit >= bars[bar]['beats']*2: unit -= bars[bar]['beats']*2; bar += 1
    b = bars[bar]; q = unit/2; k = min(int(q), int(b['beats'])-1); return b['bt'][k] + (q-k)*(b['bt'][k+1]-b['bt'][k])

# ---------- lirik + melodi ----------
# tiap baris: (bagian, birama awal, teks persis, "suku:mulai:lama:nada[:tanda] ..." dipisah | per kata)
# tanda: w bisik, b belting, s scream, c suara pecah, r rapuh
LINES = []
def L(sec, bar, text, notes): LINES.append(dict(sec=sec, bar=bar, text=text, raw=notes))

x = B['v1a']
L('verse-1', x,    'Ada yang membusuk di ujung lidahku,', 'A:0:2:D4 da:2:1:D4|yang:3:1:E4|mem:4:2:F4 bu:6:3:Bb4 suk:9:1:A4|di:10:2:G4|u:12:3:A4 jung:15:1:G4|li:16:2:F4 dah:18:4:E4 ku:22:1:C#4')
L('verse-1', x+4,  'Seribu kata yang mati sebelum terucap.', 'Se:-1:1:D4 ri:0:1:D4 bu:1:1:D4|ka:2:2:F4 ta:4:1:E4|yang:5:1:D4|ma:6:3:A4 ti:9:1:G4|se:10:1:F4 be:11:1:E4 lum:12:4:D4|ter:16:2:E4 u:18:3:D4 cap:21:1:B3')
L('verse-1', x+8,  'Di cermin, ada yang memakai wajahku,', 'Di:-2:1:D4|cer:-1:1:D4 min:0:4:F4|a:6:2:F4 da:8:1:F4|yang:9:1:G4|me:10:2:A4 ma:12:3:Bb4 kai:15:1:A4|wa:16:2:G4 jah:18:3:A4 ku:21:1:F4')
L('verse-1', x+12, 'Menghafal dosaku, lalu balas menatap.', 'Meng:-2:2:E4 ha:0:2:G4 fal:2:2:G4|do:4:2:A4 sa:6:3:Bb4 ku:9:1:A4|la:10:1:G4 lu:11:1:F4|ba:12:3:E4 las:15:1:F4|me:16:2:G4 na:18:5:A4:b tap:23:1:A4')
x = B['v1b']
L('verse-1', x,    'Kusimpan namamu di sela gigiku,', 'Ku:-1:1:A3 sim:0:1:D4 pan:1:1:D4|na:2:1:D4 ma:3:2:F4 mu:5:1:E4|di:6:1:D4|se:8:1:D4 la:9:1:D4|gi:10:1:C4 gi:11:2:D4 ku:13:1:A3')
L('verse-1', x+2,  'Rahasia yang takut menjadi doa.', 'Ra:-2:1:D4 ha:-1:1:D4 si:0:1:F4 a:1:1:F4|yang:2:1:F4|ta:3:2:G4 kut:5:1:F4|men:6:1:D4 ja:8:1:E4 di:9:1:E4|do:11:2:F4 a:13:2:E4')
L('verse-1', x+4,  'Di kamar yang terkunci dari dalam,', 'Di:-1:1:A3|ka:0:1:D4 mar:1:1:D4|yang:2:1:D4|ter:3:1:D4 kun:4:2:F4 ci:6:1:E4|da:8:1:D4 ri:9:1:D4|da:11:2:C4 lam:13:2:A3')
L('verse-1', x+6,  'Kueja namamu tanpa suara.', 'Ku:-1:1:A3 e:0:1:D4 ja:1:1:D4|na:2:1:D4 ma:3:2:D4 mu:5:1:D4|tan:8:1:D4:w pa:9:1:C4:w|su:10:1:Bb3:w a:11:2:A3:w ra:13:1:A3:w')

def prechorus(tag, x):
    L(tag, x,   'Jika aku lenyap sebelum pagi tiba,', 'Ji:-2:1:D4 ka:-1:1:D4|a:0:2:G4 ku:2:1:G4|le:3:1:F4 nyap:4:2:G4|se:6:1:F4 be:7:1:F4 lum:8:2:D4|pa:10:1:D4 gi:11:1:F4|ti:12:2:G4 ba:14:1:D4')
    L(tag, x+2, 'Akankah kau ingat siapa aku dahulu?', 'A:-1:1:D4 kan:0:2:F4 kah:2:1:F4|kau:3:1:F4|i:4:2:A4 ngat:6:1:G4|si:7:1:F4 a:8:1:F4 pa:9:1:F4|a:10:1:G4 ku:11:1:F4|da:12:1:D4 hu:13:2:F4 lu:15:1:D4')
    L(tag, x+4, 'Saat foto-fotoku luruh menjadi abu,', 'Sa:0:1:G4 at:1:1:G4|fo:2:1:G4 to:3:1:G4 fo:4:1:G4 to:5:2:A4 ku:7:1:G4|lu:8:1:G4 ruh:9:1:G4|men:10:1:E4 ja:11:1:G4 di:12:1:G4|a:13:2:Bb4 bu:15:1:G4')
    L(tag, x+6, 'Masihkah kau mengenali wajah di baliknya?', 'Ma:0:1:A4 sih:1:1:A4 kah:2:1:A4|kau:3:1:G4|me:4:1:G4 nge:5:1:F4 na:6:1:F4 li:7:1:E4|wa:8:1:E4 jah:9:1:E4|di:10:1:D4|ba:11:1:C#4 lik:12:1:E4 nya:13:1:D4')
def chorus(tag, x):
    L(tag, x,    'Oh, kuburkan aku di bawah mawar,', 'Oh:-2:3:Bb4:b|ku:1:1:A4 bur:2:1:A4 kan:3:1:G4|a:4:2:Bb4 ku:6:1:A4|di:7:1:G4|ba:8:1:G4 wah:9:1:G4|ma:11:2:A4:b war:13:3:G4:b')
    L(tag, x+2,  'Biar akarnya tumbuh dari dosaku.', 'Bi:0:1:A4 ar:1:1:A4|a:2:1:A4 kar:3:2:Bb4 nya:5:1:A4|tum:6:1:G4 buh:7:1:F4|da:8:1:G4 ri:9:1:G4|do:10:1:A4 sa:11:2:A4 ku:13:1:F4')
    L(tag, x+4,  'Oh, Aisyah, sayang, bisa kau dengar?', 'Oh:-2:3:Bb4:b|A:1:1:A4 i:2:1:A4 syah:3:3:Bb4:b|sa:6:1:A4 yang:7:1:G4|bi:8:1:G4 sa:9:1:G4|kau:10:1:A4|de:11:1:A4 ngar:12:4:Bb4:b')
    L(tag, x+6,  'Ada seribu makam di bawah namaku.', 'A:0:1:A4 da:1:1:A4|se:2:1:A4 ri:3:2:Bb4 bu:5:1:A4|ma:6:1:G4 kam:7:1:F4|di:9:1:G4|ba:10:2:A4 wah:12:2:F4|na:14:2:D4 ma:16:8:Bb4:b ku:24:6:A4:b')
    L(tag, x+10, 'Dan jika Surga menutup pintu bagi kita,', 'Dan:-1:1:D4|ji:0:1:D4 ka:1:1:D4|Sur:2:1:G4 ga:3:1:G4|me:4:1:G4 nu:5:2:A4 tup:7:1:G4|pin:8:1:G4 tu:9:1:G4|ba:10:1:F4 gi:11:1:F4|ki:12:2:Eb4 ta:14:1:Eb4')
    L(tag, x+12, 'Simpanlah sekeping hatiku yang tersisa.', 'Sim:-1:1:D4 pan:0:1:F4 lah:1:1:F4|se:2:1:F4 ke:3:2:Bb4 ping:5:1:A4|ha:6:2:G4 ti:8:1:A4 ku:9:1:A4|yang:10:1:G4|ter:11:1:F4 si:12:2:A4 sa:14:2:F4')
    L(tag, x+14, 'Aku ’kan jadi gema di rumah yang kau huni,', 'A:0:1:G4 ku:1:1:G4|’kan:2:1:G4|ja:3:1:A4 di:4:1:A4|ge:5:1:Bb4 ma:6:1:A4|di:7:1:G4|ru:8:1:A4 mah:9:1:A4|yang:10:1:G4|kau:11:1:G4|hu:12:2:E4 ni:14:1:E4')
    L(tag, x+16, 'Suara yang tak tahu kapan harus pergi.', 'Su:-1:1:E4 a:0:1:A4 ra:1:1:A4|yang:2:1:A4|tak:3:1:A4|ta:4:1:Bb4 hu:5:1:A4|ka:6:1:G4 pan:7:1:A4|ha:8:5:Bb4:b rus:13:1:A4|per:14:1:G4 gi:16:5:D4')
prechorus('pre-chorus-1', B['pre1']); chorus('chorus-1', B['cho1'])

x = B['v2a']
L('verse-2', x,    'Aku tak pernah pandai mengucap selamat tinggal,', 'A:-2:1:A3 ku:-1:1:A3|tak:0:1:D4|per:1:1:D4 nah:2:1:D4|pan:3:2:F4 dai:5:1:E4|me:6:2:D4 ngu:8:1:F4 cap:9:1:E4|se:10:1:D4 la:11:2:F4 mat:13:1:D4|ting:14:1:C4 gal:15:1:A3')
L('verse-2', x+2,  'Kubiarkan hari-hari menguburnya.', 'Ku:0:1:Bb3 bi:1:1:D4 ar:2:1:F4 kan:3:1:F4|ha:4:1:G4 ri:5:1:F4 ha:6:1:G4 ri:7:1:F4|me:8:1:E4 ngu:9:1:E4 bur:11:2:F4 nya:13:2:E4')
L('verse-2', x+4,  'Kubangun dinding yang memisahkan kita,', 'Ku:-1:1:A3 ba:0:1:D4 ngun:1:1:D4|din:2:1:F4 ding:3:1:F4|yang:4:1:G4|me:5:1:G4 mi:6:2:A4 sah:8:1:G4 kan:9:2:F4|ki:11:2:F4 ta:13:2:D4')
L('verse-2', x+6,  'Kutatah namamu di setiap batunya.', 'Ku:-1:1:D4 ta:0:1:F4 tah:1:1:F4|na:2:1:F4 ma:3:2:Bb4 mu:5:1:A4|di:6:1:G4|se:7:1:F4 ti:8:1:E4 ap:9:1:E4|ba:10:1:E4 tu:11:2:G4 nya:13:3:E4')
x = B['v2b']
L('verse-2', x,    'Dulu kau tiup lilin di sampingku,', 'Du:0:2:C4:r lu:2:2:D4:r|kau:4:2:F4:r|ti:6:2:G4:r up:8:1:E4:r|li:9:1:E4:r lin:10:1:D4:r|di:11:1:C4:r|sam:12:3:F4:r ping:15:3:E4:r ku:18:4:E4:r')
L('verse-2', x+4,  'Berbisik doa yang tak pernah kau ceritakan.', 'Ber:-2:2:D4:r bi:0:2:F4:r sik:2:1:F4:r|do:3:2:G4:r a:5:1:F4:r|yang:6:1:C4:r|tak:7:1:C4:r|per:8:1:D4:r nah:9:2:F4:r|kau:11:1:E4:r|ce:12:3:D4:r ri:15:3:D4:r ta:18:3:E4:r kan:21:2:C#4:r')
x = B['v2c']
L('verse-2', x,    'Adakah namaku di dalamnya,', 'A:-1:1:D4 da:0:1:F4 kah:1:1:F4|na:2:1:D4 ma:3:2:A4 ku:5:1:G4|di:6:1:F4|da:7:1:F4 lam:8:3:G4 nya:11:4:E4')
L('verse-2', x+2,  'Atau kau hapus, seolah kita tak pernah ada?', 'A:0:1:D4 tau:1:1:D4|kau:2:1:D4|ha:3:1:G4 pus:4:1:G4|se:5:1:F4 o:6:1:G4 lah:7:1:A4|ki:8:1:A4 ta:9:1:A4|tak:10:1:G4|per:11:1:G4 nah:12:2:A4|a:14:2:Bb4:b da:16:5:A4:b')
prechorus('pre-chorus-2', B['pre2']); chorus('chorus-2', B['cho2'])

x = B['bra']
L('bridge', x,     'Mungkin akulah monsternya.', 'Mung:0:2:A4:b kin:2:2:A4:b|a:4:2:G4:b ku:6:2:A4:b lah:8:2:F4:b|mons:10:4:A4:b ter:14:2:A4:b nya:16:12:Bb4:b')
L('bridge', x+4,   'Mungkin kaulah cahayanya.', 'Mung:0:2:Bb4:b kin:2:2:Bb4:b|kau:4:3:A4:b lah:7:1:G4:b|ca:8:2:G4:b ha:10:2:A4:b ya:12:8:C5:b nya:20:8:A4:b')
x = B['brb']
L('bridge', x,     'Selamat ulang tahun, sayang,', 'Se:-2:2:C4:r la:0:4:F4:r mat:4:2:E4:r|u:6:4:G4:r lang:10:2:E4:r|ta:12:4:F4:r hun:16:2:D4:r|sa:18:3:E4:r yang:21:2:C#4:r')
L('bridge', x+4,   'Andai aku bisa di sana.', 'An:0:3:D4:r dai:3:1:D4:r|a:4:1:F4:r ku:5:1:F4:r|bi:6:3:A4:r sa:9:1:G4:r|di:10:2:F4:r|sa:12:6:G4:c na:18:4:E4:c')
x = B['brc']
L('bridge', x,     'Namun tak ada tempat di sisi lilinmu,', 'Na:0:4:A4:b mun:4:4:A4:b|tak:8:1:A4:b|a:9:1:A4:b da:10:2:Bb4:b|tem:12:2:A4:b pat:14:2:G4:b|di:17:1:G4:b|si:18:1:G4:b si:19:1:G4:b|li:20:2:A4:b lin:22:2:Bb4:b mu:24:6:A4:b')
L('bridge', x+4,   'Untuk hantu sepertiku berdiri.', 'Un:0:2:A4:b tuk:2:2:A4:b|han:4:4:C5:b tu:8:2:Bb4:b|se:10:1:A4:b per:11:1:A4:b ti:12:2:Bb4:b ku:14:2:C5:b|ber:16:2:C5:s di:18:6:D5:s ri:24:6:D5:s')

x = B['fin']
L('final-chorus', x,    'Oh, kuburkan aku di bawah mawar,', 'Oh:-16:15:D5:s|ku:-1:1:A4:b bur:0:1:A4:b kan:1:1:A4:b|a:2:2:A4:b ku:4:1:G4:b|di:5:1:G4:b|ba:6:1:A4:b wah:7:1:A4:b|ma:8:3:C5:b war:11:4:A4:b')
L('final-chorus', x+2,  'Biar bunganya mekar dari dosaku.', 'Bi:0:1:Bb4:b ar:1:1:Bb4:b|bu:2:1:Bb4:b nga:3:2:D5:s nya:5:1:Bb4:b|me:6:1:A4:b kar:7:1:G4:b|da:8:1:A4:b ri:9:1:A4:b|do:10:1:A4:b sa:11:2:C#5:b ku:13:2:A4:b')
L('final-chorus', x+4,  'Oh, Aisyah, sayang, bisa kau dengar?', 'Oh:0:6:D5:s|A:6:1:D5:s i:7:1:D5:s syah:8:7:D5:s|sa:16:2:Bb4:c yang:18:2:Bb4:c|bi:20:1:A4:c sa:21:1:A4:c|kau:22:2:G4:c|de:24:1:A4:b ngar:25:6:A4:b')
L('final-chorus', x+8,  'Ada seribu makam di bawah namaku.', 'A:0:1:A4:b da:1:1:A4:b|se:2:1:A4:b ri:3:2:Bb4:b bu:5:1:A4:b|ma:6:1:G4:b kam:7:1:F4:b|di:9:1:G4:b|ba:10:2:A4:b wah:12:2:F4:b|na:14:2:D4:b ma:16:8:D5:s ku:24:6:A4:b')
x = B['fin3']
L('final-chorus', x,    'Dan jika Surga menutup pintu bagi kita,', 'Dan:-2:2:D4|ji:0:2:D4 ka:2:2:D4|Sur:4:3:G4 ga:7:1:G4|me:8:2:G4 nu:10:3:A4 tup:13:1:G4|pin:14:2:G4 tu:16:2:F4|ba:18:3:F4 gi:21:3:F4|ki:24:3:A4 ta:27:3:F4')
L('final-chorus', x+4,  'Kau boleh simpan hatiku yang tersisa.', 'Kau:-2:2:D4|bo:0:3:G4 leh:3:1:G4|sim:4:3:Bb4 pan:7:1:A4|ha:8:2:G4 ti:10:3:Bb4 ku:13:1:A4|yang:14:2:G4|ter:16:2:G4 si:18:5:A4 sa:24:7:C#5:b')
L('final-chorus', x+8,  'Aku ’kan tetap jadi gema hingga akhir,', 'A:0:1:A4:b ku:1:1:A4:b|’kan:2:1:A4:b|te:3:1:A4:b tap:4:2:A4:b|ja:6:1:G4:b di:7:1:G4:b|ge:8:2:G4:b ma:10:2:G4:b|hing:12:2:A4:b ga:14:2:A4:b|a:16:8:D5:s khir:24:6:A4:b')
y = B['stop'] - (x+12)          # "sekali lagi" jatuh setelah band berhenti
L('final-chorus', x+12, 'Hanya ’tuk dengar namamu sekali lagi.', 'Ha:0:1:A4:b nya:1:1:A4:b|’tuk:2:1:A4:b|de:3:1:A4:b ngar:4:2:Bb4:b|na:6:2:D4:b ma:8:6:Bb4:b mu:14:2:A4:c|se:17:1:A4:r ka:18:2:G4:r li:20:1:F4:r|la:22:3:E4:r gi:25:5:D4:r')

x = B['out1']
L('outro', x,     'Jika kelak namaku singgah di bibirmu,', 'Ji:0:2:D4:r ka:2:1:D4:r|ke:3:1:D4:r lak:4:2:E4:r|na:6:1:D4:r ma:7:3:F4:r ku:10:2:E4:r|sing:12:2:D4:r gah:14:1:D4:r|di:15:1:C4:r|bi:16:2:B3:r bir:18:3:D4:r mu:21:1:B3:r')
L('outro', x+4,   'Biarkan ia berlalu, jangan kau tahan.', 'Bi:-2:2:D4:r ar:0:2:F4:r kan:2:1:F4:r|i:3:2:F4:r a:5:1:D4:r|ber:6:1:C4:r la:7:3:F4:r lu:10:2:C4:r|ja:12:3:D4:r ngan:15:1:D4:r|kau:16:2:Bb3:r|ta:18:3:C#4:r han:21:2:A3:r')
x = B['out2']
L('outro', x,     'Tolong, pura-puralah kita tak pernah bertemu,', 'To:0:3:F4:r long:3:3:E4:r|pu:6:1:E4:r ra:7:1:E4:r pu:8:1:E4:r ra:9:2:G4:r lah:11:1:E4:r|ki:12:1:F4:r ta:13:1:F4:r|tak:14:1:F4:r|per:15:1:E4:r nah:16:2:D4:r|ber:18:1:D4:r te:19:1:D4:r mu:20:3:B3:r')
L('outro', x+4,   'Seolah kita tak pernah belajar saling kehilangan.', 'Se:-1:1:D4:r o:0:2:F4:r lah:2:1:F4:r|ki:3:1:F4:r ta:4:1:F4:r|tak:5:1:D4:r|per:6:1:C4:r nah:7:2:F4:r|be:9:1:E4:r la:10:1:D4:r jar:11:1:C4:r|sa:12:2:Bb3:r ling:14:1:D4:r|ke:15:1:D4:r hi:16:2:D4:r la:18:3:C#4:c ngan:21:2:A3:r')
x = B['out3']
L('outro', x,     'Di kehidupan lain, mungkin akulah', 'Di:-3:1:C4:r|ke:-2:1:C4:r hi:-1:1:C4:r du:0:3:F4:r pan:3:1:E4:r|la:4:2:D4:r in:6:4:E4:r|mung:12:3:F4:r kin:15:1:E4:r|a:16:2:D4:r ku:18:3:E4:r lah:21:1:C#4:r')
L('outro', x+4,   'Yang menyalakan lilinmu.', 'Yang:-2:2:D4:r|me:0:1:D4:r nya:1:1:D4:r la:2:3:F4:r kan:5:1:D4:r|li:6:2:C4:r lin:8:4:F4:r mu:12:5:D4:r')
L('outro', B['out4'], 'Namun bukan kali ini.', 'Na:0:2:D4:r mun:2:3:D4:r|bu:8:2:D4:r kan:10:2:D4:r|ka:12:2:D4:r li:14:2:C4:r|i:16:2:D4:r ni:18:4:D4:r')
L('outro', B['out5'], 'Bukan kali ini.', 'Bu:8:2:A3:w kan:10:2:A3:w|ka:12:3:Bb3:w li:15:2:A3:w|i:17:3:A3:w ni:20:5:A3:w')

# ---------- urai ----------
def vowel(s):
    s = s.lower()
    if s in ('kau','tau'): return 'au'
    if s in ('dai',): return 'ai'
    v = [c for c in s if c in 'aiueo']; return v[0] if v else 'a'
SCHWA = set('se be ter me cer ber men mem meng ce nge le ke te de per'.split())
for ln in LINES:
    words = []
    for w in ln['raw'].split('|'):
        syl = []
        for tok in w.split():
            p = tok.split(':'); s, u, d, n = p[0], float(p[1]), float(p[2]), p[3]; f = p[4] if len(p) > 4 else ''
            v = vowel(s)
            if v == 'e' and s.lower() in SCHWA: v = 'x'
            t0 = at(ln['bar'], u); t1 = at(ln['bar'], u+d)
            syl.append(dict(s=s, u=u, d=d, n=midi(n), nn=n, f=f, v=v, t0=t0, t1=t1))
        words.append(syl)
    ln['words'] = words; ln['syl'] = [y for w in words for y in w]
    ln['t0'] = ln['syl'][0]['t0']; ln['t1'] = ln['syl'][-1]['t1']

def chord_at(tt):
    for b in bars:
        if b['t0'] <= tt+1e-6 < b['t1']+1e-6:
            q = (tt-b['t0'])/(b['t1']-b['t0'])*b['beats']; c = b['ch'][0][1]
            for k, x in b['ch']:
                if q+1e-3 >= k: c = x
            return c
    return 'N'
def sec_t(k): return bars[B[k]]['t0']

if __name__ == '__main__':
    print('durasi %.1f s = %d:%02d' % (TOTAL, TOTAL//60, TOTAL % 60), '| birama', len(bars), '| baris', len(LINES))
    for s in secs: print('%-7s %6.2f  %3d birama' % (s['id'], bars[s['bar0']]['t0'], s['nbar']))
