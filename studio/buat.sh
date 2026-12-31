#!/usr/bin/env bash
# Membuat ulang demo dari nol: ambil sampel, render instrumen, mix, lalu perbarui audio dan data website.
set -euo pipefail
cd "$(dirname "$0")"; REPO="$(cd .. && pwd)"
export SERIBU_KERJA="${SERIBU_KERJA:-$HOME/seribu-makam-kerja}"; export SERIBU_SAMPEL="${SERIBU_SAMPEL:-$SERIBU_KERJA/sampel}"
mkdir -p "$SERIBU_SAMPEL"
ambil(){ # pemilik nama commit pola...
  local d="$SERIBU_SAMPEL/$2" o=$1 n=$2 c=$3; shift 3; [ -d "$d" ] && return 0
  git clone -q --filter=blob:none --no-checkout "https://github.com/$o/$n" "$d"; git -C "$d" sparse-checkout init --no-cone; git -C "$d" sparse-checkout set "$@"; git -C "$d" checkout -q "$c"; }
ambil sfzinstruments virtuosity_drums 9f04cf9a734527edfbb0a4eee1f674e45bbf71bc 'Samples/*/kick/*snon*' 'Samples/*/snare/*_center_*' 'Samples/*/snare/*_rimshot_*' 'Samples/*/hh/*' 'Samples/*/crash/*' 'Samples/*/ride/*' 'Samples/*/ltom/*_center_*' 'Samples/*/htom/*_center_*'
ambil sfzinstruments karoryfer.black-and-green-guitars b3b3249d37dc977a1a297bd2dc053e6d9b6b805c 'Samples/*/ord/*' 'Samples/*/stac/*'
ambil sfzinstruments karoryfer.black-and-blue-basses 6e7d674cdb41be7a54dbccb15472401ad01099b9 'Samples/babyblue/reg/*'
ambil sgossner VSCO-2-CE 52ceb8232052f43e60090dbdccc6eff7d0252ac2 '/Keys/Organ/' '/Keys/Upright Piano/' '/Percussion/Glock/'
[ -f "$SERIBU_KERJA/gitar.json" ] || { python3 perbaiki_gitar.py; python3 cek_gitar.py; }
for s in drums bass keys gtr lead vox fx; do python3 rekam.py "$s"; done
python3 mix.py bm 1.5
python3 - <<'P'
import numpy as np, soundfile as sf
from lokasi import KERJA
for n in ('instrumental', 'panduan'): sf.write(f'{KERJA}/{n}.wav', np.load(f'{KERJA}/{n}.npy'), 44100, subtype='PCM_16')
P
mp3(){ ffmpeg -y -hide_banner -loglevel error -i "$SERIBU_KERJA/$1.wav" -c:a libmp3lame -b:a 160k -metadata title="Seribu Makam di Bawah Namaku ($3)" "$REPO/audio/$2.mp3"; }
mp3 panduan demo-dengan-melodi 'demo dengan melodi'; mp3 instrumental demo-instrumental 'demo instrumental'
python3 ekspor.py "$SERIBU_KERJA"; cp "$SERIBU_KERJA/seribu-makam.mid" "$REPO/audio/"; cp "$SERIBU_KERJA/lagu.js" "$REPO/aset/"
