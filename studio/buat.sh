#!/usr/bin/env bash
# Membuat ulang semuanya dari nol: ambil sampel, rekam tiap instrumen, mix, lalu perbarui audio, MIDI, dan data website.
set -euo pipefail
cd "$(dirname "$0")"; REPO="$(cd .. && pwd)"
export SERIBU_KERJA="${SERIBU_KERJA:-$HOME/seribu-makam-kerja}"; export SERIBU_SAMPEL="${SERIBU_SAMPEL:-$SERIBU_KERJA/sampel}"
mkdir -p "$SERIBU_SAMPEL"
ambil(){ # folder, pemilik/repo, commit, lalu pola file yang diperlukan
  local d="$SERIBU_SAMPEL/$1" r=$2 c=$3; shift 3; [ -e "$d" ] && return 0
  echo "mengambil $r"; rm -rf "$d.sebagian"; git clone -q --filter=blob:none --no-checkout "https://github.com/$r" "$d.sebagian"
  echo '* -text' > "$d.sebagian/.git/info/attributes"      # tanpa ini Git bisa mengubah isi file WAV yang dikiranya teks
  git -C "$d.sebagian" sparse-checkout set --no-cone "$@"; git -C "$d.sebagian" checkout -q "$c"; mv "$d.sebagian" "$d"; }
ambil naked  sfzinstruments/WilkinsonAudio.NakedDrums           407732a548606ac715ad8f3fbac63d9f4df77c0d '/*'
ambil bg     sfzinstruments/karoryfer.black-and-green-guitars   b3b3249d37dc977a1a297bd2dc053e6d9b6b805c '/Samples/black/ord/'
ambil growly sfzinstruments/karoryfer.growlybass                4f483268fc66b5a6d5781d421c0d11b8d08d3fc6 '/sustain/'
ambil sala   sfzinstruments/SalamanderGrandPiano                3382bf9496bba2486f5ab0de55a264d1dfc38404 '/Samples/*v*.flac' '/Samples/pedal*'
ambil vcsl   sgossner/VCSL                                      7f9e4b50cf48d03092cbcb8091c77bc67cd81409 '/Aerophones/Edge-blown Aerophones/Pipe Organ/' '/Idiophones/Plucked Idiophones/Kalimba, Kenya/' '/Idiophones/Struck Idiophones/Glockenspiel/' '/Idiophones/Struck Idiophones/Suspended Cymbal 1/' '/Idiophones/Struck Idiophones/Suspended Cymbal 2/'
ambil nam    pelennor2170/NAM_models                            944ca6718581c60cc5365586d2f378d740e181f3 '/Tim R JCM*' '/Tim R Splawn*' '/Tim R Fender TwinVerb*' '/Phillipe P Laney*' '/Phillipe P VOXAC15*'
ambil cabs   orodamaral/Speaker-Cabinets-IRs                    27d3f79b7a804737e2917d51baa7a411bc2f0721 '/Kalthallen/' '/Bass_Setup_dr_norton/'
F="$SERIBU_SAMPEL/fsbs"
if [ ! -d "$F" ]; then
  echo 'mengambil freepats/electric-guitar-FSBS-direct'; curl -fsSL --retry 3 -o "$F.7z" 'https://github.com/freepats/electric-guitar-FSBS-direct/releases/download/2022-09-11/EGuitarFSBS-direct-SFZ+FLAC-20220911.7z'
  echo "7ab2a4551bb8847342d6fd10cc56e0642fcaf43f3be8d665269c4dc9bfbbd599  $F.7z" | sha256sum -c --quiet -; rm -rf "$F.sebagian"; python3 -m py7zr x "$F.7z" "$F.sebagian"; mv "$F.sebagian" "$F"; rm "$F.7z"
fi
[ "${1:-}" = sampel ] && { echo 'sampel lengkap'; exit 0; }
for s in drum bas organ piano fx gL gR gL2 gR2 gC gLD melodi_id melodi_en; do python3 rekam.py "$s"; done      # satu per satu, supaya memorinya cukup
python3 cek_nada.py
python3 mix.py -0.9
python3 lapor.py "$SERIBU_KERJA"/{instrumental,melodi-indonesia,melodi-inggris}.wav
KREDIT='Drums: Naked Drums by Wilkinson Audio, CC BY 4.0. Piano: Salamander Grand Piano by Alexander Holm, CC BY 3.0.'
mp3(){ ffmpeg -y -hide_banner -loglevel error -i "$SERIBU_KERJA/$1.wav" -c:a libmp3lame -b:a 256k -id3v2_version 3 -metadata title="$3" -metadata language="$4" -metadata comment="$KREDIT" "$REPO/audio/$2.mp3"; }
mp3 instrumental     seribu-makam-instrumental     'Seribu Makam di Bawah Namaku (demo instrumental)'         zxx
mp3 melodi-indonesia seribu-makam-melodi-indonesia 'Seribu Makam di Bawah Namaku (demo, melodi Indonesia)'    ind
mp3 melodi-inggris   seribu-makam-melodi-english   'A Thousand Graves Beneath My Name (demo, English melody)' eng
python3 ekspor.py "$SERIBU_KERJA"; cp "$SERIBU_KERJA"/seribu-makam{,-english}.mid "$REPO/audio/"; cp "$SERIBU_KERJA/lagu.js" "$REPO/aset/"
