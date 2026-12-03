// M4: Protokol evaluasi dan pengajuan test privat  -  templat kelompok (terisi)
// Struktur mengikuti templat asli dosen; data dari M4/*/outputs (lihat catatan di tiap bagian).
// Data kelompok diisi di Typst/grup.typ.
#import "../../Typst/_shared/lib.typ": *
#import "../../Typst/grup.typ": grup

#show: deliverable.with(
  kunci: "m4",
  judul: "Protokol evaluasi",
  subjudul: "Protokol evaluasi dan pengajuan test privat",
  label: "Protokol M4",
  grup: grup,
)

// Tabel terisi dengan gaya tabel-isian templat (kepala biru, isi mantel, garis 0.5pt).
#let tabel-terisi(kepala, ..baris, lebar: auto) = {
  set text(size: 9.5pt)
  table(
    columns: if lebar == auto { (1fr,) * kepala.len() } else { lebar },
    inset: 7pt,
    stroke: 0.5pt + c-surface,
    fill: (x, y) => if y == 0 { c-mantle } else { none },
    table.header(..kepala.map(h => text(font: f-sans, weight: "bold", fill: c-blue, size: 8.8pt)[#h])),
    ..baris,
  )
}
#let keterangan(body) = v(-0.2em) + text(size: 9pt, fill: c-sub)[#body]

= Ringkasan

Evaluasi menggunakan 2.275 pasangan data yang dibagi menjadi 2.001 data train dan 274 data val
dengan seed 42 pada tiga skenario pembagian: default, group kategori, dan random. Empat pendekatan
(M2-A, M2-B, M2-C, dan M3) dijalankan pada setiap skenario dengan tiga seed (42, 123, dan 7),
sehingga totalnya ada 36 run terkontrol. Selain itu, 12 checkpoint asli dievaluasi ulang sebagai
pembanding historis.

Pada arah utama teks ID ke gambar, M3 memperoleh Recall\@1 dan mAP\@10 tertinggi di semua skenario.
Audit leakage tidak menemukan kandidat pHash antara train dan val. Kandidat caption yang mirip
antar split hanya muncul pada skenario default (2 pasangan) dan random (3 pasangan), tidak pada
skenario group. Test privat terdiri dari 181 kueri dan 416 gambar galeri tanpa ground truth,
sehingga metrik test dilaporkan N/A dan yang dikumpulkan adalah prediksi top-10.

= Protokol evaluasi

== Pembagian data

#tabel-terisi(
  ([Split], [Jumlah baris], [Sumber / cara membagi], [Dipakai untuk]),
  lebar: (2.4cm, 2.8cm, 5cm, 1fr),
  [Train], [2.001], [Seluruh data pasangan yang tersedia; tetap di semua skenario], [Pelatihan],
  [Val], [274], [Split seed 42, tiga skenario: default, group kategori, random], [Metrik validasi dan pemilihan model],
  [Test privat], [181 kueri × 416 gambar], [Bundle test dari Dosen Pengampu; tanpa label], [Prediksi top-10, satu kali pengajuan],
)
#keterangan[Baris: train, val, test (privat, dipegang Dosen Pengampu). Rincian split per skenario
tercatat pada catatan eksekusi kelompok.]

Pada skenario default dan random, kategori pada val tumpang tindih dengan kategori train
(10 sampai 11 kategori). Pada skenario group, val hanya berisi tiga kategori yang tidak muncul
sama sekali di train, yaitu flora/fauna, pakaian/tekstil, dan tempat/alam.

== Metrik, jumlah run, dan seed

Metrik utama adalah Recall\@1, Recall\@5, Recall\@10, dan mAP\@10 pada arah teks ID ke gambar.
Tiga arah lainnya, yaitu teks EN ke gambar, gambar ke teks ID, dan gambar ke teks EN, dipakai
sebagai pembanding. Hasil utama dilaporkan sebagai mean ± sample SD dari tiga seed (42, 123,
dan 7). Total run terkontrol adalah 36, yaitu 4 pendekatan × 3 skenario × 3 seed. Selain itu,
12 checkpoint asli dievaluasi ulang sebagai pembanding historis. Seluruh eksekusi dicatat dalam
manifest eksekusi beserta checksum skrip pembanding agar dapat direproduksi.

== Penanganan kelas yang jarang

Metrik per kategori dihitung dan dilaporkan terpisah. Kategori val dengan kueri sedikit,
yaitu alat musik (1 kueri), upacara/ritual (4), flora/fauna (6), dan transportasi (7), tetap
dilaporkan beserta jumlah kuerinya (n_query) dan tidak dijadikan dasar klaim keseluruhan.
Interpretasi per kategori dipisahkan dari rata-rata keseluruhan yang didominasi kategori besar
seperti kuliner (134 kueri).

== Bentuk tabel hasil akhir

Kerangka tabel hasil akhir adalah baris per kombinasi skenario split dan model, dengan kolom
metrik dalam persen (mean ± SD atas seed 42, 123, dan 7). Tabel berikut sudah terisi angka arah
teks ID ke gambar untuk keempat pendekatan. Angka per seed dan tiga arah lainnya tercantum
pada catatan hasil kelompok.

#tabel-terisi(
  ([Skema], [Model], [R\@1], [R\@5], [R\@10], [mAP\@10]),
  lebar: (2cm, 1.8cm, 1fr, 1fr, 1fr, 1fr),
  [Default], [M2-A], [31,75 ± 0,36], [61,44 ± 0,21], [69,95 ± 0,76], [43,61 ± 0,14],
  [], [M2-B], [26,28 ± 0,36], [56,33 ± 1,11], [70,92 ± 0,42], [39,40 ± 0,17],
  [], [M2-C], [29,32 ± 0,76], [59,25 ± 0,21], [71,41 ± 0,21], [41,79 ± 0,50],
  [], [M3], [35,16 ± 0,84], [65,21 ± 0,42], [78,83 ± 0,36], [48,41 ± 0,31],
  [Group], [M2-A], [29,93 ± 0,36], [55,96 ± 0,21], [68,73 ± 0,42], [40,77 ± 0,34],
  [], [M2-B], [29,32 ± 0,21], [55,47 ± 0,97], [71,05 ± 1,38], [41,26 ± 0,29],
  [], [M2-C], [30,66 ± 1,26], [55,72 ± 1,17], [70,44 ± 0,63], [41,96 ± 0,64],
  [], [M3], [38,93 ± 0,84], [69,22 ± 0,42], [80,66 ± 0,63], [52,16 ± 0,44],
  [Random], [M2-A], [34,55 ± 0,21], [56,81 ± 1,28], [67,03 ± 0,42], [43,76 ± 0,05],
  [], [M2-B], [29,56 ± 1,67], [56,08 ± 2,43], [68,98 ± 0,36], [40,99 ± 1,17],
  [], [M2-C], [34,79 ± 0,56], [56,33 ± 0,42], [68,73 ± 0,42], [44,28 ± 0,32],
  [], [M3], [39,54 ± 0,84], [65,69 ± 0,00], [76,76 ± 0,84], [50,53 ± 0,74],
)
#keterangan[Baris: skenario split × model. Kolom: Recall\@1/5/10 dan mAP\@10, satuan persen,
mean ± SD.]

= Random split versus grouped split

Perbandingan dilakukan antara random split dan group split yang dikelompokkan menurut kategori.
Semua angka berasal dari eksekusi kelompok sendiri.

#tabel-terisi(
  ([Skema split], [R\@1], [R\@5], [R\@10], [mAP\@10]),
  lebar: (4cm, 1fr, 1fr, 1fr, 1fr),
  [Random], [39,54 ± 0,84], [65,69 ± 0,00], [76,76 ± 0,84], [50,53 ± 0,74],
  [Group], [38,93 ± 0,84], [69,22 ± 0,42], [80,66 ± 0,63], [52,16 ± 0,44],
)
#keterangan[Baris: random split, grouped split. Angka M3, arah teks ID ke gambar, mean ± SD
dalam persen. Selisih R\@1 random terhadap group adalah +0,61 poin persen; selisih mAP\@10
adalah -1,63 poin persen.]

Pada random split, kategori val juga muncul di train dan terdapat 3 kandidat caption mirip
antar split, sehingga val menjadi sedikit lebih mudah. Group split lebih ketat karena kategori
val tidak pernah dilihat saat pelatihan. Akibatnya R\@1 turun tipis dari 39,54 menjadi 38,93,
tetapi R\@5, R\@10, dan mAP\@10 justru naik. Untuk mengukur generalisasi ke kategori yang
benar-benar baru, angka group split lebih jujur. Angka random split tetap dilaporkan karena
mewakili kondisi penyebaran data yang sebenarnya.

= Pemeriksaan leakage akhir

#checklist(
  [Gambar duplikat sudah diperiksa (cara dan hasilnya dicatat).],
  [Caption yang sangat mirip antara _train_ dan _val_ sudah diperiksa.],
  [Tidak ada penyetelan yang melihat _val_ atau _test_.],
)

Temuan audit:

- Gambar (pHash, ambang Hamming ≤ 4): tidak ada kandidat antara train dan val pada semua
  skenario. Terhadap test ditemukan 5 kandidat (Hamming 0 sampai 4); dua di antaranya identik
  sempurna, yaitu t0063 - svl_144923955 dan t0221 - svl_144923956. Kandidat dilaporkan apa
  adanya dan tidak ada data yang diubah setelah melihat test.
- Caption (TF-IDF cosine ≥ 0,90): terdapat 22 pasangan kandidat di pool. Yang melintasi split
  ada 2 pasangan pada default, 0 pada group, dan 3 pada random (tercatat per skenario).
- Penyetelan: pemilihan model dan seed (M3, default, seed 42) ditetapkan dari skor validasi
  sebelum test dibuka. Tidak ada eksperimen yang menggunakan val berulang untuk tuning setelah
  akhir M3, dan tidak ada yang melihat test.

= Pengajuan prediksi test

#peringatan("Satu kali pengajuan")[
  Setiap kelompok hanya boleh mengajukan sekali; pengajuan tambahan tidak dilayani. Periksa format dan isi berkas sebelum mengirim.
]

#checklist(
  [hasil_test_kelompok_07.csv mengikuti format: varian, arah, query_id, rank, hasil_id dengan arah teks_ID->gambar.],
  [Prediksi dibuat oleh model yang sama dengan yang dilaporkan, tanpa melihat _test set_ untuk penyetelan.],
  [Skrip yang menghasilkan berkas itu ikut dikumpulkan dan dapat dijalankan ulang.],
)

Berkas pengajuan memuat ranking top-10 untuk seluruh 12 kombinasi varian dan skenario
(M2-A, M2-B, M2-C, dan M3 pada skenario default, group, dan random dengan seed 42), yaitu
1.810 baris per kombinasi (181 kueri × 10 peringkat) atau 21.720 baris, dan kolom varian
menandai asal tiap prediksi. Prediksi utama kelompok adalah M3 dengan skenario default dan
seed 42, sesuai pemilihan model pada skor validasi. Checksum sha256 berkas pengajuan adalah
6ed7c06a2eb442d65d92183f73948be33a896aa9df728e6e24f5a76e40ee72e5; checksum tiap prediksi
per varian dan skenario tercatat pada catatan status pengajuan. Ground truth test tidak
tersedia, sehingga metrik test tidak dapat dihitung oleh kelompok dan tidak ada penyetelan
yang dilakukan terhadap test. Skrip reproduksi (peran 2) dibekukan bersama manifest eksekusi
agar Dosen Pengampu dapat menjalankannya ulang.

#atribusi-data
