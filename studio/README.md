# Studio

Berkas proyek untuk demo instrumental. Dipakai kalau tempo, akor, melodi, atau aransemennya mau diubah.

| File | Isinya |
|---|---|
| `lagu.py` | Tempo, akor, dan melodi vokal per suku kata |
| `aransemen.py` | Pola drum, bas, gitar, organ, piano, dan kotak musik |
| `rekam.py` | Mengubah aransemen menjadi suara |
| `mix.py` | Volume, gema, dan hasil akhir |
| `ekspor.py` | Membuat file MIDI dan data waktu untuk website |

Setelah diubah, jalankan:

```
pip install -r requirements.txt
bash buat.sh
```

Perlu ffmpeg dan sekitar 3 GB ruang kosong. Hasilnya langsung menggantikan isi folder `audio` dan `aset/lagu.js`.

## Sampel

Semua bunyi berasal dari rekaman instrumen asli berlisensi CC0, jadi bebas dipakai termasuk untuk rilis komersial.

- Drum: [Virtuosity Drums](https://github.com/sfzinstruments/virtuosity_drums)
- Gitar: [Black And Green Guitars](https://github.com/sfzinstruments/karoryfer.black-and-green-guitars), Karoryfer Lecolds
- Bas: [Black And Blue Basses](https://github.com/sfzinstruments/karoryfer.black-and-blue-basses), Karoryfer Lecolds
- Organ, piano, glockenspiel: [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE), Versilian Studios. Piano direkam Simon Dalzell, Ivy Audio.
