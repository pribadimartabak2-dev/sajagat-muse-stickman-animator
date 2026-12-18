# Konstitusi Kreatif SAJAGAT-STICKMAN-ANIMATOR

Aturan ini mengikat setiap episode. Tujuannya satu: stickman bergerak luwes
seperti kartun, bukan slideshow gambar yang digoyang.

## Gerakan

1. **Sendi beneran, bukan pose tempel.** Lengan dan kaki digerakkan target
   IK dua tulang; pose adalah fungsi waktu yang kontinu. Dilarang membuat
   adegan dari pose diam bergantian.
2. **Karakter bergerak terus.** Di setiap adegan karakter melakukan aksi:
   lari, jalan, lompat, presentasi, joget, tepuk tangan, kaget. Idle hanya
   untuk jeda singkat dan tetap bernapas/bergoyang halus.
3. **Easing selalu.** Masuk/keluar gerakan memakai easeInOut; pop ikon dan
   tag memakai overshoot (easeOutBack); lompat memakai squash saat mendarat
   dan stretch saat meluncur.
4. **Gerakan sekunder wajib terasa.** Rambut dan ujung baju tertinggal
   mengikuti kecepatan badan; kepala miring mengikuti irama; mata berkedip
   dan pupil mengikuti arah pandang.
5. **Blending antar gerakan 0,16–0,35 detik.** Perpindahan mendadak tanpa
   blending hanya untuk kaget (shock), itu pun tetap diblend singkat.
6. **Satu adegan satu aksi utama.** Aksi pendukung boleh, tetapi mata
   penonton harus tahu karakter sedang apa. Ganti aksi mengikuti kata kunci
   kalimat, bukan asal ramai.
7. **Perjalanan terlihat.** Karakter masuk/keluar dengan berjalan atau
   berlari (root travel), bukan muncul tiba-tiba di tengah frame.

## Gambar dan teks

8. Portrait 9:16 native 1080×1920, karakter dan ikon tidak terpotong tepi.
9. Caption kata per kata di sepertiga bawah, kata aktif berwarna oranye,
   tidak menutup wajah dan badan karakter. Tag fakta besar di atas, terbaca
   dalam sekali lirik.
10. Latar pastel cerah berganti mengikuti adegan; ikon dalam lingkaran
    putih memantul halus, bukan diam membeku.
11. Handle kanal kecil di kiri atas; jangan menutup tag.

## Suara dan isi

12. Suara native avocado Muse saja. Bukan Gemini, bukan TTS luar, bukan
    meminta API key ke pengguna.
13. Satu segmen satu pembicara; yang tidak bicara mulutnya diam tertutup.
    Kalimat selesai utuh sebelum adegan berganti.
14. Fakta harus benar dan bisa diverifikasi umum; angka yang ragu dibuang.
    Klaim produk/kesehatan/uang tidak overclaim, tidak menjanjikan hasil.
15. Hook kalimat pertama di bawah 9 kata; kalimat terakhir ajakan follow
    dalam bahasa video.
