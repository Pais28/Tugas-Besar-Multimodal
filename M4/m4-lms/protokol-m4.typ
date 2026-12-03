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

#isi[Tiga sampai lima kalimat: protokol yang dipakai, temuan utama dari perbandingan split, dan keadaan leakage akhir.]

= Protokol evaluasi

== Pembagian data

#tabel-isian(
  ([Split], [Jumlah baris], [Sumber / cara membagi], [Dipakai untuk]),
  baris: 3,
  lebar: (2.4cm, 2.8cm, 5cm, 1fr),
)
#v(-0.2em)
#text(size: 9pt, fill: c-sub)[Baris: train, val, test (privat, dipegang Dosen Pengampu).]

== Metrik, jumlah run, dan seed

#isi[Metrik (Recall\@1/5/10, mAP\@K), cara menghitungnya, jumlah run dan seed, dan cara melaporkan variasinya.]

== Penanganan kelas yang jarang

#isi[Kategori atau wilayah dengan sedikit contoh: bagaimana dilaporkan agar tidak tersamar oleh rata-rata keseluruhan.]

== Bentuk tabel hasil akhir

#isi[Tempel kerangka tabel yang akan dipakai di laporan akhir (baris, kolom, dan satuan).]

= Random split versus grouped split

Kelompokkan menurut #isi[kategori / wilayah / lainnya]. Semua angka dari eksekusi sendiri.

#tabel-isian(
  ([Skema split], [R\@1], [R\@5], [R\@10], [mAP\@K]),
  baris: 2,
  lebar: (4cm, 1fr, 1fr, 1fr, 1fr),
)
#v(-0.2em)
#text(size: 9pt, fill: c-sub)[Baris: random split, grouped split. Tambah kolom selisih bila membantu.]

#isi[Jelaskan selisihnya: apa yang bocor pada random split, dan angka mana yang lebih jujur untuk gambar baru?]

= Pemeriksaan leakage akhir

#checklist(
  [Gambar duplikat sudah diperiksa (cara dan hasilnya dicatat).],
  [Caption yang sangat mirip antara _train_ dan _val_ sudah diperiksa.],
  [Tidak ada penyetelan yang melihat _val_ atau _test_.],
)

#isi[Temuan Anda, termasuk yang masih lolos. Laporkan temuan, tidak hanya angka akhirnya.]

= Pengajuan prediksi test

#peringatan("Satu kali pengajuan")[
  Setiap kelompok hanya boleh mengajukan sekali; pengajuan tambahan tidak dilayani. Periksa format dan isi berkas sebelum mengirim.
]

#checklist(
  [`hasil_test_kelompok_NN.csv` mengikuti format yang diumumkan di LMS.],
  [Prediksi dibuat oleh model yang sama dengan yang dilaporkan, tanpa melihat _test set_ untuk penyetelan.],
  [Skrip yang menghasilkan berkas itu ikut dikumpulkan dan dapat dijalankan ulang.],
)

#atribusi-data
