# Cara Memasang SAJAGAT-STICKMAN-ANIMATOR

## Prasyarat

| Kebutuhan | Keterangan |
|---|---|
| Python 3.9+ | Engine murni Python |
| Pillow | Menggambar frame (`pip install Pillow`) |
| numpy | Gradien latar + amplitudo suara (`pip install numpy`) |
| FFmpeg + ffprobe | Encoder libx264 + AAC, muxing, verifikasi |
| Font bold | DejaVu Sans Bold dari sistem (`fonts-dejavu-core`), atau taruh `DejaVuSans-Bold.ttf` di `assets/` |
| Font emoji warna | Opsional: Noto Color Emoji sistem. Tanpa ini ikon emoji diganti bintang vektor, video tetap jalan |
| CLI tts Muse | Untuk suara native avocado (di kamar Muse: `/opt/hatch/bin/tts`) |

Tidak perlu Node, tidak perlu browser, tidak perlu API key, tidak perlu
kuota video.

## Langkah pasang

1. Ekstrak ZIP ke folder baru di workspace, misalnya
   `~/workspace/SAJAGAT-STICKMAN-ANIMATOR/`. Pertahankan folder kit lama
   sebagai cadangan bila memperbarui versi.
2. Masuk folder hasil ekstrak, verifikasi keutuhan isi:

   ```
   sha256sum -c MANIFEST.sha256
   ```

   Semua baris harus `OK`. Bila ada yang `FAILED`, ekstrak ulang dari ZIP
   asli; jangan memakai file yang rusak.
3. Cek runtime dan dependensi:

   ```
   python3 scripts/preflight.py
   ```

4. Bila Pillow/numpy belum ada, pasang hanya dua itu:

   ```
   pip install Pillow numpy
   ```

   Bila FFmpeg belum ada, minta build FFmpeg resmi yang menyediakan
   `libx264` dan encoder AAC, lalu jalankan preflight lagi.
5. Render contoh sebagai bukti (lihat MUSE-MULAI.md langkah ritual masuk).
   Contoh harus menghasilkan MP4 1080×1920 ber-audio sebelum produksi.

## Troubleshooting

- **Caption/tag tidak muncul atau font error:** pastikan
  font DejaVu sistem ada, atau `assets/DejaVuSans-Bold.ttf` ditaruh manual. Font lain bisa
  dipaksa lewat variabel lingkungan `SAJAGAT_FONT=/path/font-bold.ttf`.
- **Ikon jadi bintang:** font emoji warna tidak ditemukan. Pasang
  `fonts-noto-color-emoji` dari repositori resmi distro, atau set
  `SAJAGAT_EMOJI_FONT=/path/NotoColorEmoji.ttf`. Bintang vektor adalah
  fallback yang sah, bukan error.
- **Caption meleset dari suara:** batas kalimat otomatis kurang tepat.
  Jalankan silencedetect manual dan isi `start`/`end` tiap adegan
  (docs/PRODUKSI.md bagian timing).
- **Render lambat:** normal ±1 menit untuk ±27 detik di 30fps. Jangan
  menurunkan resolusi master; bila perlu pratinjau cepat, render episode
  contoh yang lebih pendek.
- **Suara tidak ada di MP4:** pastikan `voice.wav` adalah WAV 16-bit hasil
  `ffmpeg -i voice.mp3 voice.wav`, bukan MP3 yang diganti nama.
