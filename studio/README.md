# Studio

Berkas proyek untuk demonya. Dipakai kalau tempo, akor, melodi, lirik, atau aransemennya mau diubah.

| File | Isinya |
|---|---|
| `lagu.py` | Tempo, akor, dan melodi vokal per suku kata, dalam bahasa Indonesia dan Inggris |
| `aransemen.py` | Pola drum, bas, gitar, organ, piano, dan kotak musik |
| `drum.py`, `kit.py`, `sfz.py` | Drum: tiap mikrofon dirender terpisah |
| `gitar.py`, `ampli.py` | Gitar: rekaman senar langsung, lalu lewat ampli dan kabinet |
| `tuts.py` | Bas, organ, piano, kotak musik, dan simbal yang membesar |
| `panduan.py` | Gitar yang memainkan melodi vokal |
| `rekam.py` | Merender semua instrumen satu per satu |
| `mix.py`, `dsp.py` | Volume, gema, kompresor, dan hasil akhir |
| `cek_nada.py`, `lapor.py`, `ukur.py` | Memeriksa nada, kekerasan, dan dinamika |
| `ekspor.py` | Membuat file MIDI dan data waktu untuk website |

Setelah diubah, jalankan:

```
pip install -r requirements.txt
bash buat.sh
```

Perlu ffmpeg, memori 8 GB, dan sekitar 8 GB ruang kosong. Hasilnya langsung menggantikan isi folder `audio` dan `aset/lagu.js`.

## Kompresi drum

Drumnya sengaja dibiarkan bernapas. Semua angkanya ada di fungsi `drum` dan `master` di `mix.py`.

| | Versi sebelumnya | Versi ini |
|---|---|---|
| Snare | saturasi | kompresor 2:1, paling banyak turun 1,1 dB |
| Mikrofon ruangan | kompresor 5:1 | tanpa kompresor |
| Seluruh drum | kompresor 2,5:1, lalu saturasi | kompresor 1,5:1, paling banyak turun 1,7 dB |
| Hasil akhir | kompresor 2:1, didorong 1,5 dB ke limiter | limiter saja, hanya untuk puncak tertinggi |
| Jarak puncak ke rata-rata | 11,0 dB | 13,2 dB |
| Kekerasan instrumental | −11,8 LUFS | −14,2 LUFS |

## Sampel

Semua bunyi berasal dari rekaman alat musik asli.

| Instrumen | Sumber | Lisensi |
|---|---|---|
| Drum | [Naked Drums](https://github.com/sfzinstruments/WilkinsonAudio.NakedDrums), Wilkinson Audio, versi SFZ oleh kinwie | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.id), wajib mencantumkan nama |
| Piano | [Salamander Grand Piano](https://github.com/sfzinstruments/SalamanderGrandPiano), Alexander Holm, versi SFZ oleh kinwie | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/deed.id), wajib mencantumkan nama |
| Gitar | [Black And Green Guitars](https://github.com/sfzinstruments/karoryfer.black-and-green-guitars), Karoryfer Lecolds | CC0 |
| Gitar | [Electric Guitar FSBS](https://github.com/freepats/electric-guitar-FSBS-direct), FreePats | CC0 |
| Bas | [Growlybass](https://github.com/sfzinstruments/karoryfer.growlybass), Karoryfer Lecolds | CC0 |
| Organ, kotak musik, simbal yang membesar | [VCSL](https://github.com/sgossner/VCSL), Versilian Studios | CC0 |
| Ampli gitar dan bas | [NAM models](https://github.com/pelennor2170/NAM_models), rekaman ampli oleh Tim R dan Phillipe P | GPL 3.0 untuk filenya |
| Kabinet | [Speaker Cabinets IRs](https://github.com/orodamaral/Speaker-Cabinets-IRs), set Kalthallen dan Musicman Hardtke | Tidak tertulis |

CC0 berarti bebas dipakai tanpa syarat, termasuk untuk rilis komersial. CC BY juga boleh dikomersialkan, asal nama pembuatnya dicantumkan.

Sampelnya disetel nadanya, dipotong, dan diproses untuk lagu ini. File aslinya tidak disimpan di repositori ini, `buat.sh` mengambilnya langsung dari sumbernya.

Rekaman kabinetnya dibagikan gratis, tetapi tidak menyebutkan lisensi. Sebelum lagu ini dirilis secara komersial, minta izin ke pembuatnya atau ganti dengan kabinet lain di `RIG` di `rekam.py`.
