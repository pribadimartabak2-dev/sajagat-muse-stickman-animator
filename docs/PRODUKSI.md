# Panduan Produksi Episode

## Alur ringkas

Naskah → proyek JSON → suara avocado → render → verifikasi → serahkan.

## 1. Naskah

- 4–7 kalimat, total ±20–45 detik (kira-kira 2,5 kata per detik).
- Kalimat 1 hook: klaim mengejutkan di bawah 9 kata.
- Satu ide per kalimat, kata sederhana yang enak diucapkan, fakta benar.
- Kalimat terakhir ajakan follow. Tanpa tanda hubung/emoji di naskah suara;
  angka ditulis sebagai kata bila diucapkan ("enam belas", bukan "16").

## 2. Proyek JSON

Salin `projects/template-episode.json`. Isi tiap adegan: `line`, `tag`,
`tag_color`, `icons` (emoji), `bg` (`outdoor`/`lab`/`studio`), `speaker`
(0 narator oranye, 1 dokter). Susun `timelines.narrator` dan bila perlu
`timelines.doctor` dengan cue gerakan (docs/GERAKAN.md, docs/FORMAT-PROYEK.md).
Karakter bergerak terus; ganti aksi mengikuti kata kunci kalimat.

## 3. Suara native avocado

Gabungkan semua `line` dengan spasi, buat suara, ubah ke WAV:

```
/opt/hatch/bin/tts speak --voice avocado_v2:vg_id_m44 --language id \
    --output "$PWD/voice.mp3" --text-stdin
ffmpeg -y -i voice.mp3 voice.wav
```

Voice contoh `avocado_v2:vg_id_m44` untuk bahasa Indonesia; bahasa lain
ganti `--language` dan voice avocado yang sesuai. Jangan memakai Gemini.

## 4. Timing kalimat

Bila `start`/`end` adegan dikosongkan, renderer mencari batas kalimat dari
jeda hening suara (silencedetect), dan membagi menurut panjang kalimat bila
jeda tidak cukup. Bila caption terasa meleset, cek manual:

```
ffmpeg -i voice.wav -af silencedetect=noise=-35dB:d=0.22 -f null -
```

`silence_end` adalah awal kalimat berikutnya; isi `start`/`end` tiap adegan
dari situ (end = awal kalimat berikutnya dikurangi ±0,3 detik).

## 5. Render

```
python3 scripts/render_episode.py projects/episode-saya.json voice.wav episode-saya.mp4 poster.jpg
```

Hasil 1080×1920, 30fps, H.264 CRF 18 + AAC, faststart. Durasi = akhir
kalimat terakhir + `tail_seconds` (bawaan 1,6 detik untuk penutup joget).

## 6. Verifikasi (wajib sebelum serahkan)

1. `ffprobe` MP4: video 1080×1920, ada stream audio, durasi masuk akal.
2. Ekstrak frame tiap ±0,5 detik jadi contact sheet, periksa visual:
   pose berubah kontinu antarframe (bukan slideshow), karakter tidak
   terpotong, caption terbaca dan tidak menutup karakter, tag terbaca,
   ikon bukan kotak kosong.
3. Dengarkan/periksa sinkron caption dengan suara di awal, tengah, akhir.
4. Perbaiki hanya adegan yang rusak; jangan render ulang konsep yang sudah
   disetujui tanpa alasan.

## 7. Serahkan

MP4 master + poster + file proyek JSON. Sebutkan durasi, resolusi, dan
keterbatasan jujur bila ada (misalnya ikon bintang karena font emoji tidak
ada). Sertakan caption posting dan komentar pin bila pengguna memintanya.
