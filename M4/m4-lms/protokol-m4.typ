// M4: Protokol evaluasi dan pengajuan test privat  ·  templat kelompok
// Ganti semua teks ungu ⟦…⟧. Data kelompok diisi di ../grup.typ.
#import "../_shared/lib.typ": *
#import "../grup.typ": grup

#show: deliverable.with(
  kunci: "m4",
  judul: "Protokol evaluasi",
  subjudul: "Protokol evaluasi dan pengajuan test privat",
  label: "Protokol M4",
  grup: grup,
)

= Ringkasan

Evaluasi memakai 2.275 pasangan data dengan 2.001 train dan 274 val pada tiga skenario: default, group kategori, dan random. Empat pendekatan (M2-A/B/C dan M3) dijalankan dengan seed 42, 123, dan 7. M3 memperoleh R\@1 dan mAP\@10 tertinggi pada arah teks ID → gambar di semua skenario. Audit tidak menemukan kandidat pHash train--val; test privat memiliki 181 kueri dan 416 gambar tanpa ground truth, sehingga metrik test dilaporkan N/A.

= Protokol evaluasi

== Pembagian data

#table(
  columns: (2.4cm, 2.8cm, 5cm, 1fr), inset: 7pt,
  [Train], [2.001], [CSV M3; split tetap], [Pelatihan],
  [Val], [274], [Default / group / random], [Metrik validasi],
  [Test privat], [181 × 416], [Bundle test; tanpa label], [Prediksi top-10],
)

== Metrik, jumlah run, dan seed

Metrik: Recall\@1, Recall\@5, Recall\@10, dan mAP\@10 pada arah teks ID → gambar. Hasil utama adalah mean ± sample SD dari tiga seed (42, 123, 7). Total terdapat 36 run terkontrol; 12 checkpoint asli juga direproduksi sebagai pembanding historis.

== Penanganan kelas yang jarang

Metrik per kategori disimpan di `outputs/per_category_metrics.csv`. Kategori dengan sedikit contoh tetap dilaporkan dengan jumlah kueri (`n_query`); interpretasi dipisahkan dari rata-rata keseluruhan.

== Bentuk tabel hasil akhir

#table(
  columns: (2.7cm, 2.2cm, 1.4cm, 1.4cm, 1.4cm, 1.8cm), inset: 5pt,
  [Split], [Model], [R\@1], [R\@5], [R\@10], [mAP\@10],
  [Default], [M2-A/B/C/M3], [persen], [persen], [persen], [persen],
  [Group], [M2-A/B/C/M3], [persen], [persen], [persen], [persen],
  [Random], [M2-A/B/C/M3], [persen], [persen], [persen], [persen],
)

= Random split versus grouped split

Kelompokkan menurut kategori. Semua angka berasal dari eksekusi sendiri.

#table(
  columns: (4cm, 1fr, 1fr, 1fr, 1fr), inset: 6pt,
  [Skema], [R\@1], [R\@5], [R\@10], [mAP\@10],
  [Random], [39,54 ± 0,84], [65,69 ± 0,00], [76,76 ± 0,84], [50,53 ± 0,74],
  [Group], [38,93 ± 0,84], [69,22 ± 0,42], [80,66 ± 0,63], [52,16 ± 0,44],
)

Group memberi R\@1 sedikit lebih rendah dan mAP lebih tinggi daripada random untuk M3. Group lebih ketat karena kategori val tidak muncul di train; hasilnya lebih informatif untuk menguji perpindahan kategori, tetapi tidak identik dengan generalisasi ke semua gambar baru.

= Pemeriksaan leakage akhir

#checklist(
  [Gambar duplikat sudah diperiksa (cara dan hasilnya dicatat).],
  [Caption yang sangat mirip antara _train_ dan _val_ sudah diperiksa.],
  [Tidak ada penyetelan yang melihat _val_ atau _test_.],
)

Audit pHash train--val menghasilkan 0 kandidat. Caption TF-IDF mirip (ambang cosine ≥ 0,90) berjumlah 2 pasangan pada default, 0 pada group, dan 3 pada random. Audit test menemukan 5 kandidat pHash; semuanya hanya kandidat, bukan bukti duplikasi. Tidak ada tuning menggunakan test.

= Pengajuan prediksi test

#peringatan("Satu kali pengajuan")[
  Setiap kelompok hanya boleh mengajukan sekali; pengajuan tambahan tidak dilayani. Periksa format dan isi berkas sebelum mengirim.
]

#checklist(
  [`hasil_test_kelompok_NN.csv` mengikuti format: arah, query_id, rank, hasil_id.],
  [Prediksi dibuat oleh model yang sama dengan yang dilaporkan, tanpa melihat _test set_ untuk penyetelan.],
  [Skrip yang menghasilkan berkas itu ikut dikumpulkan dan dapat dijalankan ulang.],
)

Berkas pengajuan berisi ranking top-10 dari M3, skenario default, seed 42. Ground truth test tidak tersedia, sehingga pemilihan ini ditetapkan sebelum evaluasi test dan tidak berdasarkan skor test.

#atribusi-data
