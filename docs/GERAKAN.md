# Referensi Gerakan Rig

Semua gerakan adalah fungsi waktu kontinu di `scripts/rig.py` (`MOTIONS`).
Cue timeline: `{"t": detik_mulai, "motion": nama, "blend": detik_blend,
"root": {"const": x} atau {"travel": [x0, x1, t0, t1]}, "kwargs": {...}}`.
Posisi root x relatif tengah layar (negatif kiri, positif kanan); narator
biasanya -60 sampai -205, dokter 175 sampai 195.

| Gerakan | Pakai untuk | kwargs |
|---|---|---|
| `idle` | jeda bernapas, mendengarkan | `expr`, `look` (-1..1) |
| `walk` | jalan masuk/pindah posisi (padukan root travel) | — |
| `run` | lari masuk pembuka | — |
| `jump` | lompat semangat, squash-stretch | — |
| `wave` | melambai pembuka/penutup | — |
| `point` | menunjuk ikon/tag | `side`: 1 kanan, -1 kiri |
| `clap` | tepuk tangan setuju/seru | — |
| `present` | presentasi dua tangan menjelaskan | — |
| `dance` | joget fakta seru/penutup | — |
| `shock` | kaget mundur (blend singkat 0,16) | — |
| `shrug` | angkat bahu bingung/tidak tahu | — |
| `think` | mikir, tangan di dagu | — |

Ekspresi (`expr` pada idle atau bawaan gerakan): `happy`, `happy2`
(tertawa mata tertutup), `surprised`, `think`, `confused`, `neutral`.
Mulut membuka mengikuti amplitudo suara pembicara adegan itu; karakter yang
tidak bicara mulutnya diam. Mata berkedip otomatis, pupil mengikuti `look`.

Pola timeline yang terbukti enak (contoh kuku/cula/gading):
lari masuk → lompat → menunjuk hook → jalan → presentasi → mikir →
joget → menunjuk → tepuk tangan → kaget → lompat → presentasi →
dokter bicara → joget bersama → melambai → joget follow.
Ganti aksi tiap 1–2 detik mengikuti kata kunci; jangan satu gerakan
dipertahankan satu kalimat penuh tanpa variasi.
