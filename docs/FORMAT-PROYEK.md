# Format Proyek Episode JSON

Contoh lengkap: `projects/kuku-cula-gading.json`. Template:
`projects/template-episode.json`.

```json
{
  "title": "Judul Episode",
  "handle": "@SAJAGAT-RAYA",
  "duration": 27.0,
  "tail_seconds": 1.6,
  "poster_at": 1.35,
  "board_lines": ["KERATIN", "DENTIN"],
  "doctor_from": 6.74,
  "scenes": [
    {"line": "Kalimat yang diucapkan.", "start": 0.0, "end": 2.29,
     "tag": "TAG BESAR", "tag_color": "#E5383B",
     "icons": ["🦏"], "bg": "outdoor", "speaker": 0}
  ],
  "timelines": {
    "narrator": [
      {"t": 0, "motion": "run", "blend": 0,
       "root": {"travel": [-620, -60, 0, 1.15]}},
      {"t": 1.15, "motion": "jump", "blend": 0.28, "root": {"const": -60}}
    ],
    "doctor": []
  },
  "voice": {"engine": "avocado-native",
            "voice_id": "avocado_v2:vg_id_m44", "language": "id"}
}
```

## Bidang

- `title` judul episode. `handle` teks kecil kiri atas.
- `duration` opsional; kosong = akhir kalimat terakhir + `tail_seconds`.
- `poster_at` detik frame poster diambil.
- `board_lines` maksimal 2 baris tulisan papan tulis latar `lab`.
- `doctor_from` detik dokter mulai tampil; 999 = tanpa dokter.
- `scenes[]` satu adegan per kalimat:
  - `line` kalimat suara (juga sumber caption kata per kata).
  - `start`/`end` detik kalimat; kosongkan untuk deteksi otomatis.
  - `tag`/`tag_color` label fakta besar di atas.
  - `icons` daftar emoji: 1 ikon besar kanan, 2 ikon kiri-kanan,
    3 ikon berjajar. Kosong = tanpa ikon.
  - `bg`: `outdoor` (langit, pohon, pagar), `lab` (papan tulis, meja,
    labu), `studio` (pastel oranye, panggung).
  - `speaker`: 0 narator, 1 dokter. Yang tidak bicara mulutnya diam.
- `timelines.narrator`/`doctor`: daftar cue gerakan terurut waktu
  (docs/GERAKAN.md). Cue pertama narator mulai t=0.
- `voice` catatan suara yang dipakai; renderer tidak membuat suara,
  suara dibuat terpisah dengan tts native avocado lalu diberikan sebagai
  `voice.wav`.
