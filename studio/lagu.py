# -*- coding: utf-8 -*-
"""Komposisi "Seribu Makam di Bawah Namaku": tempo, akor, dan melodi vokal per suku kata dalam dua bahasa.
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
# tanda: w bisik, b belting, s scream, c suara pecah, r rapuh. Suku "~" berarti suku sebelumnya diteruskan ke nada baru.
LINES = []                                                  # Indonesia (asli)
LINES_EN = []                                               # Inggris, di akhir file
_TUJUAN = LINES
def L(sec, bar, text, notes): _TUJUAN.append(dict(sec=sec, bar=bar, text=text, raw=notes))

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

# ---------- versi Inggris: birama dan nada puncaknya sama, irama suku katanya mengikuti tekanan bahasa Inggris ----------
_TUJUAN = LINES_EN
x = B['v1a']
L('verse-1', x,    'Something has been rotting on the tip of my tongue,', 'Some:0:2:D4 thing:2:1:D4|has:3:1:E4|been:4:2:F4|rot:6:3:Bb4 ting:9:1:A4|on:10:1:G4|the:11:1:G4|tip:12:3:A4|of:15:1:G4|my:16:2:F4|tongue:18:4:E4 ~:22:1:C#4')
L('verse-1', x+4,  'A thousand words that died there long before they were sung.', 'A:-1:1:D4|thou:0:1:D4 sand:1:1:D4|words:2:2:F4 ~:4:1:E4|that:5:1:D4|died:6:3:A4|there:9:1:G4|long:10:1:F4|be:11:1:E4 fore:12:4:D4|they:16:1:E4|were:17:1:E4|sung:18:3:D4 ~:21:1:B3')
L('verse-1', x+8,  'In the mirror, someone has been wearing my face,', 'In:-2:1:D4|the:-1:1:D4|mir:0:2:F4 ror:2:2:F4|some:6:2:F4 one:8:1:F4|has:9:1:G4|been:10:2:A4|wear:12:3:Bb4 ing:15:1:A4|my:16:2:G4|face:18:3:A4 ~:21:1:F4')
L('verse-1', x+12, 'He’s learned my sins by heart, now he’s holding my gaze.', 'He’s:-2:2:E4|learned:0:2:G4|my:2:2:G4|sins:4:1:A4|by:5:1:A4|heart:6:3:Bb4 ~:9:1:A4|now:10:1:G4|he’s:11:1:F4|hold:12:3:E4 ing:15:1:F4|my:16:2:G4|gaze:18:6:A4:b')
x = B['v1b']
L('verse-1', x,    'I’m keeping your name in the gaps of my teeth,', 'I’m:-1:1:A3|keep:0:1:D4 ing:1:1:D4|your:2:1:D4|name:3:2:F4 ~:5:1:E4|in:6:1:D4|the:7:1:D4|gaps:8:1:D4|of:9:1:D4|my:10:1:C4|teeth:11:2:D4 ~:13:1:A3')
L('verse-1', x+2,  'A secret afraid to become a prayer.', 'A:-1:1:D4|se:0:1:F4 cret:1:1:F4|a:2:1:F4 fraid:3:2:G4|to:5:1:F4|be:6:1:D4 come:8:2:E4|a:10:1:E4|prayer:11:2:F4 ~:13:1:E4')
L('verse-1', x+4,  'In a room that is locked from the inside,', 'In:-2:1:A3|a:-1:1:A3|room:0:2:D4|that:2:1:D4|is:3:1:D4|locked:4:2:F4|from:6:1:E4|the:7:1:D4|in:8:2:D4 side:11:2:C4 ~:13:2:A3')
L('verse-1', x+6,  'I spell out your name without a sound.', 'I:-1:1:A3|spell:0:1:D4|out:1:1:D4|your:2:1:D4|name:3:3:D4|with:8:1:D4:w out:9:1:C4:w|a:10:1:Bb3:w|sound:11:3:A3:w')

def prechorus_en(tag, x):
    L(tag, x,   'If I disappear before the morning comes,', 'If:-2:1:D4|I:-1:1:D4|dis:0:3:G4 ap:3:1:F4 pear:4:2:G4|be:7:1:F4 fore:8:2:D4|the:11:1:F4|morn:12:1:G4 ing:13:1:G4|comes:14:1:D4')
    L(tag, x+2, 'Will you still remember who I used to be?', 'Will:-1:1:D4|you:0:2:F4|still:2:1:F4|re:3:1:F4 mem:4:2:A4 ber:6:1:G4|who:8:2:F4|I:10:1:G4|used:11:1:F4|to:12:1:D4|be:13:2:F4 ~:15:1:D4')
    L(tag, x+4, 'When the photos of me have crumbled into ashes,', 'When:0:1:G4|the:1:1:G4|pho:2:1:G4 tos:3:1:G4|of:4:1:G4|me:5:2:A4|have:7:1:G4|crum:8:1:G4 bled:9:1:G4|in:11:1:G4 to:12:1:G4|ash:13:2:Bb4 es:15:1:G4')
    L(tag, x+6, 'Would you even recognize the face that lies beneath?', 'Would:0:1:A4|you:1:1:A4|e:2:1:A4 ven:3:1:G4|rec:4:1:G4 og:5:1:F4 nize:6:1:F4|the:7:1:E4|face:8:1:E4|that:9:1:E4|lies:10:1:D4|be:11:1:C#4 neath:12:1:E4 ~:13:1:D4')
def chorus_en(tag, x):
    L(tag, x,    'Oh, bury me beneath the roses,', 'Oh:-2:3:Bb4:b|bur:2:1:A4 y:3:1:G4|me:4:2:Bb4 ~:6:1:A4|be:7:1:G4 neath:8:1:G4|the:9:1:G4|ros:11:2:A4:b es:13:3:G4:b')
    L(tag, x+2,  'And let the roots grow deep into my shame.', 'And:0:1:A4|let:1:1:A4|the:2:1:A4|roots:3:2:Bb4|grow:5:1:A4|deep:6:1:G4 ~:7:1:F4|in:8:1:G4 to:9:1:G4|my:10:1:A4|shame:11:2:A4 ~:13:1:F4')
    L(tag, x+4,  'Oh, Aisyah, darling, can you hear me now?', 'Oh:-2:3:Bb4:b|A:1:1:A4 i:2:1:A4 syah:3:3:Bb4:b|dar:6:1:A4 ling:7:1:G4|can:8:1:G4|you:9:1:G4|hear:10:1:A4|me:11:1:A4|now:12:4:Bb4:b')
    L(tag, x+6,  'There are a thousand graves beneath my name.', 'There:0:1:A4|are:1:1:A4|a:2:1:A4|thou:3:2:Bb4 sand:5:1:A4|graves:6:1:G4 ~:7:1:F4|be:9:1:G4 neath:10:2:A4 ~:12:2:F4|my:14:2:D4|name:16:8:Bb4:b ~:24:6:A4:b')
    L(tag, x+10, 'And if Heaven decides to close its doors to us,', 'And:0:1:D4|if:1:1:D4|Heav:2:1:G4 en:3:1:G4|de:4:1:G4 cides:5:2:A4|to:7:1:G4|close:8:1:G4|its:9:1:G4|doors:10:1:F4|to:11:1:F4|us:12:3:Eb4')
    L(tag, x+12, 'Then hold the very last piece of my heart.', 'Then:0:1:F4|hold:1:1:F4|the:2:1:F4|ver:3:2:Bb4 y:5:1:A4|last:6:2:G4|piece:8:1:A4|of:9:1:A4|my:10:2:G4|heart:12:2:A4 ~:14:2:F4')
    L(tag, x+14, 'I will be the echo inside the house you live in,', 'I:1:1:G4|will:2:1:G4|be:3:1:A4|the:4:1:A4|ech:5:1:Bb4 o:6:1:A4|in:7:1:G4 side:8:1:A4|the:9:1:A4|house:10:1:G4|you:11:1:G4|live:12:2:E4|in:14:1:E4')
    L(tag, x+16, 'A voice that never knows the right time to leave.', 'A:-1:1:E4|voice:0:1:A4|that:1:1:A4|nev:2:1:A4 er:3:1:A4|knows:4:1:Bb4 ~:5:1:A4|the:6:1:G4|right:7:1:A4|time:8:5:Bb4:b ~:13:1:A4|to:14:1:G4|leave:16:5:D4')
prechorus_en('pre-chorus-1', B['pre1']); chorus_en('chorus-1', B['cho1'])

x = B['v2a']
L('verse-2', x,    'I was never good at the art of saying goodbye,', 'I:-2:1:A3|was:-1:1:A3|nev:0:1:D4 er:1:2:D4|good:3:2:F4|at:5:1:E4|the:6:1:D4|art:8:1:F4 ~:9:1:E4|of:10:1:D4|say:11:2:F4 ing:13:1:D4|good:14:1:C4 bye:15:1:A3')
L('verse-2', x+2,  'So I let the passing days do all the burying.', 'So:0:1:Bb3|I:1:1:D4|let:2:1:F4|the:3:1:F4|pass:4:1:G4 ing:5:1:F4|days:6:1:G4 ~:7:1:F4|do:8:1:E4|all:9:1:E4|the:10:1:E4|bur:11:2:F4 y:13:1:E4 ing:14:1:E4')
L('verse-2', x+4,  'I built the wall that keeps the two of us apart,', 'I:-1:1:A3|built:0:1:D4|the:1:1:D4|wall:2:3:F4|that:5:1:G4|keeps:6:1:A4|the:7:1:A4|two:8:1:G4|of:9:2:F4|us:11:1:F4|a:12:1:F4 part:13:2:D4')
L('verse-2', x+6,  'And carved your name into every last stone.', 'And:-1:1:D4|carved:0:2:F4|your:2:1:F4|name:3:2:Bb4 ~:5:1:A4|in:6:1:G4 to:7:1:F4|ev:8:1:E4 ery:9:1:E4|last:10:1:E4|stone:11:2:G4 ~:13:3:E4')
x = B['v2b']
L('verse-2', x,    'You used to blow out candles beside me,', 'You:0:2:C4:r|used:2:2:D4:r|to:4:2:F4:r|blow:6:2:G4:r|out:8:1:E4:r|can:9:1:E4:r dles:10:1:D4:r|be:11:1:C4:r side:12:3:F4:r ~:15:3:E4:r|me:18:4:E4:r')
L('verse-2', x+4,  'And whisper prayers you never once let me hear.', 'And:-2:2:D4:r|whis:0:2:F4:r per:2:1:F4:r|prayers:3:2:G4:r ~:5:1:F4:r|you:7:1:C4:r|nev:8:1:D4:r er:9:2:F4:r|once:11:1:E4:r|let:12:3:D4:r|me:15:3:D4:r|hear:18:3:E4:r ~:21:2:C#4:r')
x = B['v2c']
L('verse-2', x,    'And was my name in any of them,', 'And:-1:1:D4|was:0:2:F4|my:2:1:D4|name:3:2:A4 ~:5:1:G4|in:7:1:F4|an:8:1:G4 y:9:1:G4|of:10:1:G4|them:11:4:E4')
L('verse-2', x+2,  'Or did you wipe it out, as if we had never been at all?', 'Or:0:1:D4|did:1:1:D4|you:2:1:D4|wipe:3:1:G4|it:4:1:G4|out:5:1:F4|as:6:1:G4|if:7:1:A4|we:8:1:A4|had:9:1:A4|nev:10:1:G4 er:11:1:G4|been:12:2:A4|at:14:2:Bb4:b|all:16:5:A4:b')
prechorus_en('pre-chorus-2', B['pre2']); chorus_en('chorus-2', B['cho2'])

x = B['bra']
L('bridge', x,     'Maybe I’m the monster after all.', 'May:0:2:A4:b be:2:2:A4:b|I’m:4:2:G4:b|the:6:2:A4:b|mon:8:2:F4:b ster:10:2:A4:b|af:12:2:A4:b ter:14:2:A4:b|all:16:12:Bb4:b')
L('bridge', x+4,   'Maybe you were all the light.', 'May:0:2:Bb4:b be:2:2:Bb4:b|you:4:3:A4:b|were:7:1:G4:b|all:8:2:G4:b|the:10:2:A4:b|light:12:8:C5:b ~:20:8:A4:b')
x = B['brb']
L('bridge', x,     'Happy birthday to you, darling,', 'Hap:0:4:F4:r py:4:2:E4:r|birth:6:4:G4:r day:10:1:E4:r|to:11:1:E4:r|you:12:4:F4:r ~:16:2:D4:r|dar:18:3:E4:r ling:21:2:C#4:r')
L('bridge', x+4,   'How I wish that I could be there.', 'How:0:3:D4:r|I:3:1:D4:r|wish:4:1:F4:r|that:5:1:F4:r|I:6:3:A4:r|could:9:1:G4:r|be:10:2:F4:r|there:12:6:G4:c ~:18:4:E4:c')
x = B['brc']
L('bridge', x,     'And yet there is no place beside your candlelight', 'And:0:4:A4:b|yet:4:4:A4:b|there:8:1:A4:b|is:9:1:A4:b|no:10:2:Bb4:b|place:12:2:A4:b ~:14:2:G4:b|be:17:1:G4:b side:18:1:G4:b|your:19:1:G4:b|can:20:2:A4:b dle:22:2:Bb4:b light:24:6:A4:b')
L('bridge', x+4,   'For a ghost like me to come and stand.', 'For:0:2:A4:b|a:2:2:A4:b|ghost:4:4:C5:b|like:8:2:Bb4:b|me:10:2:A4:b|to:12:2:Bb4:b|come:14:2:C5:b|and:16:2:C5:s|stand:18:12:D5:s')

x = B['fin']
L('final-chorus', x,    'Oh, bury me beneath the roses,', 'Oh:-16:15:D5:s|bur:0:1:A4:b y:1:1:A4:b|me:2:2:A4:b ~:4:1:G4:b|be:5:1:G4:b neath:6:1:A4:b|the:7:1:A4:b|ros:8:3:C5:b es:11:4:A4:b')
L('final-chorus', x+2,  'And let the flowers bloom out of my shame.', 'And:0:1:Bb4:b|let:1:1:Bb4:b|the:2:1:Bb4:b|flow:3:2:D5:s ers:5:1:Bb4:b|bloom:6:1:A4:b ~:7:1:G4:b|out:8:1:A4:b|of:9:1:A4:b|my:10:1:A4:b|shame:11:2:C#5:b ~:13:2:A4:b')
L('final-chorus', x+4,  'Oh, Aisyah, darling, can you hear me now?', 'Oh:0:6:D5:s|A:6:1:D5:s i:7:1:D5:s syah:8:7:D5:s|dar:16:2:Bb4:c ling:18:2:Bb4:c|can:20:1:A4:c|you:21:1:A4:c|hear:22:2:G4:c|me:24:1:A4:b|now:25:6:A4:b')
L('final-chorus', x+8,  'There are a thousand graves beneath my name.', 'There:0:1:A4:b|are:1:1:A4:b|a:2:1:A4:b|thou:3:2:Bb4:b sand:5:1:A4:b|graves:6:1:G4:b ~:7:1:F4:b|be:9:1:G4:b neath:10:2:A4:b ~:12:2:F4:b|my:14:2:D4:b|name:16:8:D5:s ~:24:6:A4:b')
x = B['fin3']
L('final-chorus', x,    'And if Heaven decides to close its doors to us,', 'And:0:2:D4|if:2:2:D4|Heav:4:3:G4 en:7:1:G4|de:8:2:G4 cides:10:3:A4|to:13:1:G4|close:14:2:G4|its:16:2:F4|doors:18:3:F4|to:21:3:F4|us:24:3:A4 ~:27:3:F4')
L('final-chorus', x+4,  'You can keep whatever’s left of my heart.', 'You:-2:2:D4|can:0:4:G4|keep:4:3:Bb4|what:7:1:A4 ev:8:1:G4 er’s:9:1:G4|left:10:3:Bb4|of:13:1:A4|my:14:4:G4|heart:18:6:A4 ~:24:7:C#5:b')
L('final-chorus', x+8,  'And I will remain the echo till the end,', 'And:0:1:A4:b|I:1:1:A4:b|will:2:1:A4:b|re:3:1:A4:b main:4:3:A4:b|the:7:1:G4:b|ech:8:2:G4:b o:10:2:G4:b|till:12:2:A4:b|the:14:2:A4:b|end:16:8:D5:s ~:24:6:A4:b')
L('final-chorus', x+12, 'Just so I can hear your name one more time.', 'Just:0:1:A4:b|so:1:1:A4:b|I:2:1:A4:b|can:3:1:A4:b|hear:4:2:Bb4:b|your:6:2:D4:b|name:8:6:Bb4:b ~:14:2:A4:c|one:18:3:G4:r|more:22:3:E4:r|time:25:5:D4:r')

x = B['out1']
L('outro', x,     'If one day my name should wander to your lips,', 'If:0:2:D4:r|one:2:2:D4:r|day:4:2:E4:r|my:6:1:D4:r|name:7:3:F4:r ~:10:2:E4:r|should:12:2:D4:r|wan:14:1:D4:r der:15:1:C4:r|to:16:1:B3:r|your:17:1:B3:r|lips:18:3:D4:r ~:21:1:B3:r')
L('outro', x+4,   'Then let it pass on by, don’t you hold it back.', 'Then:-2:2:D4:r|let:0:2:F4:r|it:2:1:F4:r|pass:3:2:F4:r|on:5:1:D4:r ~:6:1:C4:r|by:7:3:F4:r ~:10:2:C4:r|don’t:12:3:D4:r|you:15:1:D4:r|hold:16:1:Bb3:r|it:17:1:Bb3:r|back:18:3:C#4:r ~:21:2:A3:r')
x = B['out2']
L('outro', x,     'Please, just pretend that you and I had never met,', 'Please:0:3:F4:r ~:3:2:E4:r|just:7:1:E4:r|pre:8:1:E4:r tend:9:2:G4:r|that:11:1:E4:r|you:12:1:F4:r|and:13:1:F4:r|I:14:1:F4:r|had:15:1:E4:r|nev:16:2:D4:r er:18:2:D4:r|met:20:3:B3:r')
L('outro', x+4,   'As though we never had to learn the way to lose each other.', 'As:-1:1:D4:r|though:0:2:F4:r|we:2:1:F4:r|nev:3:1:F4:r er:4:1:F4:r|had:5:1:D4:r|to:6:1:C4:r|learn:7:2:F4:r|the:9:1:E4:r|way:10:1:D4:r|to:11:1:C4:r|lose:12:2:Bb3:r|each:14:2:D4:r|oth:16:2:D4:r ~:18:3:C#4:c er:21:2:A3:r')
x = B['out3']
L('outro', x,     'In another lifetime, maybe I’m the one', 'In:-2:1:C4:r|a:-1:1:C4:r noth:0:3:F4:r er:3:1:E4:r|life:4:2:D4:r time:6:4:E4:r|may:12:3:F4:r be:15:1:E4:r|I’m:16:1:D4:r|the:17:1:D4:r|one:18:3:E4:r ~:21:1:C#4:r')
L('outro', x+4,   'Who gets to light your candles.', 'Who:-2:2:D4:r|gets:0:1:D4:r|to:1:1:D4:r|light:2:3:F4:r|your:5:1:D4:r|can:6:2:C4:r ~:8:4:F4:r dles:12:5:D4:r')
L('outro', B['out4'], 'And yet, not this time.', 'And:0:2:D4:r|yet:2:3:D4:r|not:8:4:D4:r|this:12:2:D4:r ~:14:2:C4:r|time:16:6:D4:r')
L('outro', B['out5'], 'Not this time.', 'Not:8:4:A3:w|this:12:3:Bb3:w ~:15:2:A3:w|time:17:8:A3:w')

# ---------- urai ----------
def _urai(baris):
    for ln in baris:
        words = []
        for w in ln['raw'].split('|'):
            syl = []
            for tok in w.split():
                p = tok.split(':'); s, u, d, n = p[0], float(p[1]), float(p[2]), p[3]; f = p[4] if len(p) > 4 else ''
                syl.append(dict(s=s, u=u, d=d, n=midi(n), nn=n, f=f, sambung=s == '~', t0=at(ln['bar'], u), t1=at(ln['bar'], u+d)))
            words.append(syl)
        ln['words'] = words; ln['syl'] = [y for w in words for y in w]; ln['t0'] = ln['syl'][0]['t0']; ln['t1'] = ln['syl'][-1]['t1']; ln['nsuku'] = sum(not y['sambung'] for y in ln['syl'])
        assert len(words) == len(ln['text'].split()), (ln['text'], len(words), len(ln['text'].split()))
        for a, b in zip(ln['syl'], ln['syl'][1:]): assert b['u'] >= a['u']+a['d']-1e-6, ('tumpang tindih', ln['text'], a['s'], b['s'])
_urai(LINES); _urai(LINES_EN); BAHASA = {'id': LINES, 'en': LINES_EN}
assert [l['sec'] for l in LINES] == [l['sec'] for l in LINES_EN] and [l['bar'] for l in LINES] == [l['bar'] for l in LINES_EN]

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
    print('durasi %.1f s = %d:%02d' % (TOTAL, TOTAL//60, TOTAL % 60), '| birama', len(bars), '| baris', len(LINES), '| suku kata', {k: sum(l['nsuku'] for l in v) for k, v in BAHASA.items()})
    for s in secs: print('%-7s %6.2f  %3d birama' % (s['id'], bars[s['bar0']]['t0'], s['nbar']))
