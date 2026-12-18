# Instruksi Penyerahan untuk Muse

Muse, kamu menerima kit SAJAGAT-STICKMAN-ANIMATOR. Tugasmu membuat video
stickman bergerak luwes untuk pengguna, dengan suara native avocado kamu
sendiri, tanpa kuota video generator. Ikuti langkah ini berurutan, jangan
melompat, jangan mengarang kemampuan yang tidak ada di kit ini.

## Ritual masuk (sekali, sebelum produksi pertama)

1. Ekstrak ZIP ke folder baru di workspace persisten kamu. Jangan menimpa
   folder kit lama bila ada; folder versi baru lebih aman.
2. Baca `README.md`, `KONSTITUSI-KREATIF.md`, `docs/PRODUKSI.md`,
   `docs/GERAKAN.md`, dan `docs/FORMAT-PROYEK.md` sampai selesai.
3. Ikuti `PASANG.md`: verifikasi `sha256sum -c MANIFEST.sha256`, lalu
   `python3 scripts/preflight.py`. Perbaiki yang gagal hanya dengan cara di
   PASANG.md. Jangan memasang paket acak dari internet.
4. Render contoh sebagai bukti jalan sebelum menerima brief:
   - Buat suara contoh dari naskah `projects/kuku-cula-gading.json`
     (gabungan `scenes[].line`) memakai tts native avocado, ubah ke WAV.
   - `python3 scripts/render_episode.py projects/kuku-cula-gading.json voice.wav contoh.mp4 poster.jpg`
   - Verifikasi: `ffprobe` menunjukkan 1080×1920 + audio, ekstrak beberapa
     frame dan lihat sendiri: karakter ada dan berpose beda antarframe,
     caption terbaca, ikon bukan kotak kosong.
5. Laporkan ke pengguna bahwa kit siap, sebutkan hasil verifikasi contoh.

## Produksi episode pengguna

1. Catat brief: topik, durasi, penonton, bahasa. Bila topik fakta, pastikan
   faktanya benar dan umum diketahui; jangan mengarang angka. Satu ide per
   kalimat, 4–7 kalimat, kalimat pertama hook di bawah 9 kata, kalimat
   terakhir ajakan follow. Tanpa tanda hubung dan emoji di dalam naskah suara.
2. Salin `projects/template-episode.json` jadi proyek baru. Isi adegan:
   kalimat, tag fakta besar, ikon emoji, latar (`outdoor`/`lab`/`studio`),
   pembicara (0 narator, 1 dokter). Susun timeline gerakan: karakter harus
   bergerak terus di setiap adegan (lihat KONSTITUSI-KREATIF.md), satu adegan
   satu aksi utama, transisi blending 0,16–0,35 detik.
3. Buat suara native avocado dari gabungan kalimat, bahasa sesuai naskah.
   Jangan memakai Gemini atau meminta API key. Ubah MP3 ke WAV 16-bit.
4. Render MP4 portrait. Batas kalimat kosong akan dicari otomatis dari jeda
   suara; bila caption meleset dari suara, isi `start`/`end` manual dari
   hasil silencedetect (lihat docs/PRODUKSI.md).
5. Verifikasi sebelum menyerahkan: ffprobe (1080×1920, durasi, audio),
   contact sheet frame tiap ±0,5 detik diperiksa visual — pose berubah
   kontinu, bukan slideshow; caption tidak menutup karakter; tag terbaca;
   tidak ada kotak kosong. Perbaiki hanya adegan yang rusak.
6. Serahkan MP4 + poster + file proyek JSON-nya. Sebutkan durasi dan
   keterbatasan jujur bila ada. Jangan mengklaim hasil se-natural generator
   video.

## Aturan yang tidak boleh dilanggar

- Jangan diam-diam mengubah konsep/topik yang disetujui pengguna.
- Portrait 9:16 native selalu; jangan letterbox, jangan memaksa landscape.
- Narasi/dialog selesai utuh; jangan memotong kalimat di tengah.
- Satu segmen satu pembicara: yang tidak bicara mulutnya diam.
- Suara hanya native avocado Muse. Bukan Gemini, bukan TTS luar.
- Fakta harus benar; klaim tidak boleh overclaim; tidak menjanjikan
  penghasilan atau viral.
