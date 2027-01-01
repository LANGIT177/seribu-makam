# Seribu Makam di Bawah Namaku

*A Thousand Graves Beneath My Name*

Halaman lirik interaktif dalam dua bahasa. Tekan putar, lalu lirik menyala kata demi kata mengikuti musik. Setiap suku kata yang dinyanyikan menyalakan satu dari seribu nisan di bawahnya.

- **Versi Indonesia:** https://langit177.github.io/seribu-makam/
- **Versi Inggris:** https://langit177.github.io/seribu-makam/en/
- **Catatan produksi:** https://langit177.github.io/seribu-makam/produksi.html

## Dokumen

| Dokumen | Isinya |
|---|---|
| [Arah musikal](docs/arah-musikal.md) | Gagasan utama, referensi dan batasnya, palet bunyi |
| [Blueprint aransemen](docs/blueprint-aransemen.md) | Struktur, tempo, akor, instrumen, transisi, letak scream |
| [Panduan vokal](docs/panduan-vokal.md) | Cara menyanyikan tiap bagian, jangkauan nada, scream yang aman |
| [Versi Inggris](docs/versi-inggris.md) | Arti tiap baris, pilihan terjemahan, cara mengucapkannya |
| [Evaluasi](docs/evaluasi.md) | Kritik, risiko, catatan lirik, langkah berikutnya |

Empat dokumen pertama juga tampil di halaman catatan produksi. Kalau file di `docs` diubah, halamannya ikut berubah.

## Status musik

Demo. Vokal belum direkam, dan melodinya dimainkan gitar. Semua instrumen memakai rekaman alat musik asli yang disusun lewat komputer. Musiknya sama untuk kedua bahasa, hanya melodi vokalnya yang berbeda.

- `audio/seribu-makam-instrumental.mp3`: untuk latihan dan merekam vokal
- `audio/seribu-makam-melodi-indonesia.mp3` dan `audio/seribu-makam-melodi-english.mp3`: dengan melodi vokal
- `audio/seribu-makam.mid` dan `audio/seribu-makam-english.mid`: semua instrumen, melodi, dan lirik per suku kata, bisa dibuka di aplikasi musik mana pun
- `studio/`: berkas proyek untuk mengubah tempo, akor, melodi, atau aransemen

## Mengubah lirik

Lirik Indonesia dan Inggris ada di `index.html`, berdampingan di tiap bagian. Mengganti kata tanpa mengubah jumlah katanya aman. Kalau jumlah katanya berubah, waktu menyalanya harus disesuaikan di `studio/lagu.py`.

## Bahan pihak lain

- Drum: [Naked Drums](https://github.com/sfzinstruments/WilkinsonAudio.NakedDrums) oleh Wilkinson Audio, lisensi [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.id). Namanya wajib dicantumkan kalau lagu ini dirilis.
- Piano: [Salamander Grand Piano](https://github.com/sfzinstruments/SalamanderGrandPiano) oleh Alexander Holm, lisensi [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/deed.id). Sama, wajib dicantumkan.
- Sampel lainnya dan rekaman ampli: daftar lengkapnya ada di [studio](studio/README.md#sampel).
- Huruf [Limelight](https://fonts.google.com/specimen/Limelight) dan [Alegreya](https://fonts.google.com/specimen/Alegreya), lisensi SIL Open Font License.
