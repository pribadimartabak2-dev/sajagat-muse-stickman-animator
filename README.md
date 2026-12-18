# SAJAGAT-STICKMAN-ANIMATOR v1.0.0

**⬇️ [Download di sini](https://github.com/pribadimartabak2-dev/sajagat-muse-stickman-animator/archive/refs/heads/main.zip)**

Unduh file ZIP dari tautan di atas, lalu berikan/unggah file ZIP itu ke Muse dan minta Muse memasang serta memakainya mengikuti bagian **Cara Menggunakan dengan Muse** di README ini. Atau cukup berikan link GitHub ini ke Muse dan bilang download ZIP-nya, pasang, dan ikuti petunjuk/README di dalamnya.

**Nama resmi:** SAJAGAT-STICKMAN-ANIMATOR v1.0.0
**Jenis:** KIT — kit pembuatan video stickman bergerak luwes untuk Muse.
**Fungsi:** Membuat video fakta/cerita pendek portrait 1080×1920 (9:16, 30fps,
H.264 + AAC) dengan stickman rangka sendi beneran: inverse kinematics lengan
dan kaki, easing halus, squash and stretch, gerakan sekunder rambut dan ujung
baju, kedip mata, ekspresi, dan mulut lip-sync mengikuti suara. Suara memakai
**native avocado Muse** (bukan Gemini, bukan API key apa pun). Render headless
frame demi frame di kamar Muse, **tanpa kuota video generator sama sekali** —
limit pembuatan video habis pun kit ini tetap jalan.

Karakter utama: stickman baju oranye, rambut spiky hitam, wajah ekspresif.
Karakter kedua: dokter jas putih berkacamata, memakai rig yang sama.

## Isi Paket

| Isi | Untuk apa |
|---|---|
| `README.md` | Penjelasan utama paket ini |
| `MUSE-MULAI.md` | Instruksi penyerahan untuk Muse — file pertama yang dibuka Muse |
| `PASANG.md` | Cara memasang: ekstrak, verifikasi manifest, cek runtime, dependensi |
| `KONSTITUSI-KREATIF.md` | Aturan gerakan luwes dan kualitas yang mengikat produksi |
| `docs/PRODUKSI.md` | Alur membuat episode: naskah, suara avocado, timeline, render, verifikasi |
| `docs/GERAKAN.md` | Referensi library gerakan dan ekspresi rig |
| `docs/FORMAT-PROYEK.md` | Referensi format file proyek episode JSON |
| `scripts/rig.py` | Engine rig stickman (sendi, IK, easing, gerakan, karakter) |
| `scripts/render_episode.py` | Renderer episode dari file proyek JSON + voice.wav |
| `scripts/preflight.py` | Cek kesiapan runtime/dependensi/font/ffmpeg |
| `projects/kuku-cula-gading.json` | Contoh proyek jadi: fakta kuku, cula badak, gading gajah |
| `projects/template-episode.json` | Template kosong episode baru, siap salin |
| `contoh/` | Poster contoh hasil render + keterangan bukti |
| `assets/FONT.txt` | Keterangan font caption/tag (DejaVu, lisensi bebas; file font dari sistem atau taruh sendiri di `assets/`) |
| `MANIFEST.sha256` | Daftar hash untuk memeriksa keutuhan isi paket |

## Cara Menggunakan dengan Muse

1. Berikan/unggah file ZIP ini ke Muse kamu.
2. Minta Muse memasangnya mengikuti `PASANG.md`: ekstrak ke folder baru di
   workspace, verifikasi `sha256sum -c MANIFEST.sha256`, jalankan
   `python3 scripts/preflight.py`.
3. Minta Muse membuka `MUSE-MULAI.md` lebih dulu. Itu ritual masuk kit ini:
   Muse membaca konstitusi kreatif dan panduan produksi sebelum bekerja,
   lalu me-render contoh `projects/kuku-cula-gading.json` sebagai bukti jalan.
4. Sampaikan brief kamu: topik fakta/cerita, durasi, dan gaya. Muse menyusun
   naskah 4–7 kalimat, membuat suara avocado, menyusun timeline gerakan,
   me-render MP4 portrait, dan memverifikasi frame sebelum menyerahkan.

Contoh permintaan siap ketik:

> "Pakai SAJAGAT-STICKMAN-ANIMATOR ini. Pasang dulu sesuai PASANG.md, buka
> MUSE-MULAI.md, render contoh kuku-cula-gading buat bukti, lalu buatkan
> video stickman fakta unik tentang gurita punya tiga jantung, portrait,
> suara native avocado bahasa Indonesia."

## Suara Native Avocado (bukan Gemini)

Suara dibuat dengan CLI tts bawaan Muse. Contoh bahasa Indonesia:

```
/opt/hatch/bin/tts speak --voice avocado_v2:vg_id_m44 --language id \
    --output "$PWD/voice.mp3" --text-stdin
ffmpeg -y -i voice.mp3 voice.wav
```

Naskah diberikan lewat stdin (semua kalimat adegan digabung spasi). Voice
`avocado_v2:vg_id_m44` adalah contoh suara pria Indonesia yang terbukti cocok;
Muse boleh mengganti voice avocado lain yang sesuai bahasa dan karakter,
asal tetap native avocado Muse. **Jangan memakai Gemini, jangan meminta API
key ke pengguna, jangan memakai layanan TTS luar.** Batas kalimat dihitung
otomatis renderer dari jeda suara; mulut karakter mengikuti amplitudo suara.

## Batas Jujur

Ini animasi vektor 2D yang digambar program: jauh lebih luwes dari stickman
preset/slideshow, konsisten 100%, gratis, dan cepat (±1 menit render untuk
episode ±27 detik) — tetapi tidak se-natural generator video. Tidak ada
fisika kain/rambut penuh, tangan bentuk bulat sederhana, latar digambar
vektor datar. Kekuatannya: tidak makan kuota, karakter tidak pernah berubah
wajah, caption dan lip-sync terkendali penuh.
