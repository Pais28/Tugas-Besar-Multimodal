#import "../../Typst/_shared/lib.typ": *

#show: instruksi.with(
  kunci: "m4",
  judul: "M4: Protokol evaluasi dan pengajuan test privat",
  subjudul: "Instruksi deliverable milestone terakhir",
)

= Ringkasan

#milestone.m4.fokus M4 dikumpulkan pada hari yang sama dengan Klinik.

#info("Dikumpulkan pada Pertemuan 14, bersama Klinik")[
  Batas waktu persisnya diumumkan lewat LMS. Karena Klinik berlangsung pada hari yang sama, siapkan draf laporan satu halaman
  dan prediksi _test set_ sejak Pertemuan 13. Milestone berhenti di M4.
]

= Yang dikumpulkan

#checklist(
  [Protokol evaluasi: pembagian data, metrik, jumlah _run_, penanganan kelas yang jarang, dan bentuk tabel hasil akhir.],
  [Perbandingan _random split_ dengan _grouped split_ (misalnya dikelompokkan menurut kategori), beserta penjelasan selisihnya.],
  [Prediksi kelompok untuk _test set_ privat dalam format yang ditetapkan Dosen Pengampu (*satu kali pengajuan*).],
)

Templat yang dipakai: `protokol-m4.typ`, dan `hasil_test_kelompok_NN.csv` sebagai kerangka berkas pengajuan.

= Langkah pengerjaan

+ Tulis protokol evaluasi. Jelaskan pembagian data (latih, validasi, uji), metrik dan cara menghitungnya, jumlah _run_
  dan _seed_, penanganan kelas yang jarang, dan bentuk tabel hasil akhir.
+ Bandingkan _random split_ dan _grouped split_. Kelompokkan, misalnya, menurut kategori atau wilayah. Laporkan kedua
  angka dan jelaskan mengapa selisihnya muncul. Kaitkan dengan _leakage_: gambar dan _caption_ yang mirip bisa jatuh ke
  kedua sisi _split_ acak.
+ Periksa leakage untuk terakhir kali (peran 1): gambar duplikat yang tersisa, _caption_ yang sangat mirip di _train_ dan
  _val_, dan penyetelan yang melihat _val_.
+ Kirim prediksi. Susun prediksi untuk _test set_ privat sesuai format Dosen Pengampu. _Query_ uji disiapkan Dosen
  Pengampu. *Setiap kelompok hanya boleh mengajukan satu kali; pengajuan tambahan tidak dilayani.*
+ Bekukan skrip reproduksi (peran 2) supaya Dosen Pengampu dapat menjalankannya ulang.

#catatan("Peran skor test")[
  Skor pada _test set_ privat tidak menentukan komponen nilai mana pun. Pengajuan itu dipakai untuk memeriksa kejujuran
  protokol dan kemampuan generalisasi. Nilai ditentukan oleh kualitas analisis, reproduksibilitas, dan kejujuran pelaporan.
]

#peringatan("Peringatan metodologis")[
  _Data leakage_ adalah kesalahan paling umum pada proyek seperti ini. Periksa kembali: apakah gambar duplikat masih
  tersisa; apakah _caption_ yang sangat mirip muncul di _train_ dan _val_ sekaligus; apakah Anda mengoptimalkan sesuatu
  dengan melihat _val_. Laporkan temuan Anda, tidak hanya angka akhirnya.
]

= Format berkas pengajuan

Format kolom `hasil_test_kelompok_NN.csv` ditetapkan Dosen Pengampu dan diumumkan lewat LMS. Berkas kerangka di folder ini
memakai kolom contoh dari solusi referensi; *cocokkan dengan pengumuman LMS sebelum mengirim*.

```csv
arah,query_id,rank,hasil_id
teks_ID->gambar,<query_id>,1,<image_id>
teks_ID->gambar,<query_id>,2,<image_id>
```

= Patokan kontribusi per peran

#tabel-peran-milestone("m4")

= Rubrik

#tabel-rubrik-milestone()

= Cara mengumpulkan

Kumpulkan lewat LMS: PDF protokol (`m4_protokol_kelompok_NN.pdf`) dan `hasil_test_kelompok_NN.csv`. Satu kali pengajuan;
periksa isi berkas sebelum mengirim.

```bash
typst compile --root . --font-path Typst/_shared/fonts \
  M4/m4-lms/protokol-m4.typ M4/m4-lms/m4_protokol_kelompok_NN.pdf
```
