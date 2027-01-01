# -*- coding: utf-8 -*-
"""Letak folder kerja. Ganti lewat variabel lingkungan SERIBU_KERJA."""
import os
KERJA = os.environ.get('SERIBU_KERJA', os.path.expanduser('~/seribu-makam-kerja'))
SAMPEL = os.environ.get('SERIBU_SAMPEL', os.path.join(KERJA, 'sampel'))      # diisi oleh buat.sh, daftarnya ada di README
STEM = os.path.join(KERJA, 'stem')
for d in (KERJA, STEM): os.makedirs(d, exist_ok=True)
