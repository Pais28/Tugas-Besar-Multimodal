# M4 / 04 — Hasil evaluasi M2/M3

**Performa pada test privat belum diketahui.** `bundle-test` memiliki kueri dan galeri gambar, tetapi tidak memiliki ground truth. Model sudah menghasilkan ranking; Recall@1/5/10 dan mAP@10 test belum bisa dihitung. Jumlah CSV dan baris ranking hanya menunjukkan banyaknya output, bukan jumlah jawaban benar atau kualitas model.

## Hasil validasi terkontrol

Tabel berikut adalah **hasil validasi teks ID → gambar, bukan skor test privat**. Angka dalam persen, mean ± sample SD dari seed 42, 123, dan 7.

| Split | Model | R@1 | R@5 | R@10 | mAP@10 |
| --- | --- | --- | --- | --- | --- |
| Default | M2-A | 31,75 ± 0,36 | 61,44 ± 0,21 | 69,95 ± 0,76 | 43,61 ± 0,14 |
| Default | M2-B | 26,28 ± 0,36 | 56,33 ± 1,11 | 70,92 ± 0,42 | 39,40 ± 0,17 |
| Default | M2-C | 29,32 ± 0,76 | 59,25 ± 0,21 | 71,41 ± 0,21 | 41,79 ± 0,50 |
| Default | M3 | 35,16 ± 0,84 | 65,21 ± 0,42 | 78,83 ± 0,36 | 48,41 ± 0,31 |
| Group kategori | M2-A | 29,93 ± 0,36 | 55,96 ± 0,21 | 68,73 ± 0,42 | 40,77 ± 0,34 |
| Group kategori | M2-B | 29,32 ± 0,21 | 55,47 ± 0,97 | 71,05 ± 1,38 | 41,26 ± 0,29 |
| Group kategori | M2-C | 30,66 ± 1,26 | 55,72 ± 1,17 | 70,44 ± 0,63 | 41,96 ± 0,64 |
| Group kategori | M3 | 38,93 ± 0,84 | 69,22 ± 0,42 | 80,66 ± 0,63 | 52,16 ± 0,44 |
| Random | M2-A | 34,55 ± 0,21 | 56,81 ± 1,28 | 67,03 ± 0,42 | 43,76 ± 0,05 |
| Random | M2-B | 29,56 ± 1,67 | 56,08 ± 2,43 | 68,98 ± 0,36 | 40,99 ± 1,17 |
| Random | M2-C | 34,79 ± 0,56 | 56,33 ± 0,42 | 68,73 ± 0,42 | 44,28 ± 0,32 |
| Random | M3 | 39,54 ± 0,84 | 65,69 ± 0,00 | 76,76 ± 0,84 | 50,53 ± 0,74 |

Pada default, M3 memperoleh R@1 **35,16%**, dibanding M2-A **31,75%**. M3 memperoleh R@1 tertinggi pada ketiga split validasi. Hasil ini belum membuktikan bahwa M3 paling akurat pada test privat.

Seluruh refit memakai pool terkurasi **M3/01_Data_dan_Etika_Data**, dengan 2.001 train / 274 val per skenario. Identitas galeri sama antarpendekatan dalam satu split, tetapi berubah antarsplit. Karena itu, selisih group/random/default juga dipengaruhi isi galeri. Konfigurasi diwarisi dari CV lama; resplit ini bukan nested CV yang sepenuhnya bebas paparan saat pemilihan hyperparameter.

## Apa yang sudah tersedia untuk test?

- **Ranking top-10** untuk masing-masing 181 kueri terhadap 416 gambar: [folder prediksi](outputs/predictions/).
- **Skor cosine similarity** di NPZ pendamping; ini skor kecocokan model, bukan akurasi atau probabilitas jawaban benar.
- **Recall/mAP test: belum tersedia**, menunggu pasangan jawaban benar dari pemegang test. Kolom kosong di [test_status.csv](outputs/test_status.csv) berarti N/A, bukan nol.

Ada 48 CSV dari empat pendekatan, empat jalur, dan tiga seed. Setiap CSV memuat 1.810 baris top-10. Banyaknya baris tidak digunakan untuk membandingkan kualitas pendekatan. Pemeriksaan format dan konsistensi ranking tersedia di [verification.json](outputs/verification.json).

## Buka hasil prediksi

Tautan berikut memakai **seed 42 sebagai contoh akses**, bukan pemilihan model terbaik berdasarkan test.

| Skenario | M2-A | M2-B | M2-C | M3 |
| --- | --- | --- | --- | --- |
| Checkpoint terbaik asli | [M2_A](outputs/predictions/M2_A_original_checkpoint_seed42.csv) | [M2_B](outputs/predictions/M2_B_original_checkpoint_seed42.csv) | [M2_C](outputs/predictions/M2_C_original_checkpoint_seed42.csv) | [M3](outputs/predictions/M3_original_checkpoint_seed42.csv) |
| Default terkontrol | [M2_A](outputs/predictions/M2_A_default_seed42.csv) | [M2_B](outputs/predictions/M2_B_default_seed42.csv) | [M2_C](outputs/predictions/M2_C_default_seed42.csv) | [M3](outputs/predictions/M3_default_seed42.csv) |
| Group kategori | [M2_A](outputs/predictions/M2_A_group_seed42.csv) | [M2_B](outputs/predictions/M2_B_group_seed42.csv) | [M2_C](outputs/predictions/M2_C_group_seed42.csv) | [M3](outputs/predictions/M3_group_seed42.csv) |
| Random | [M2_A](outputs/predictions/M2_A_random_seed42.csv) | [M2_B](outputs/predictions/M2_B_random_seed42.csv) | [M2_C](outputs/predictions/M2_C_random_seed42.csv) | [M3](outputs/predictions/M3_random_seed42.csv) |

Seed 123 dan 7 tersedia di folder yang sama. Pola nama: `{model}_{skenario}_seed{seed}.csv`. Lihat [daftar lengkap 48 berkas](outputs/test_status.csv).

Setiap CSV mempunyai berkas `.npz` dengan nama yang sama. NPZ menyimpan `scores` berukuran **181 × 416**, `query_ids`, dan `gallery_ids`. Nilai `scores` adalah cosine similarity untuk ranking, bukan probabilitas jawaban benar.

## Cara membaca CSV

Contoh aktual dari [M3 default seed 42](outputs/predictions/M3_default_seed42.csv):

```csv
arah,query_id,rank,hasil_id
teks_ID->gambar,q001,1,t0356
teks_ID->gambar,q001,2,t0300
teks_ID->gambar,q001,3,t0172
```

Artinya, untuk kueri `q001`, model menempatkan gambar `t0356` pada urutan pertama, `t0300` pada urutan kedua, dan `t0172` pada urutan ketiga. Urutan pertama adalah prediksi model; belum dapat disebut benar tanpa ground truth.

Teks kueri ada di [kueri-test.csv](../../bundle-test/kueri-test.csv). Pemetaan ID gambar ada di [galeri-test.csv](../../bundle-test/galeri-test.csv).

### Contoh lima prediksi top-1

Berikut lima kueri pertama dari **M3 default seed 42**, ditampilkan sesuai urutan dataset tanpa memilih contoh berdasarkan keberhasilan:

| Kueri | Teks kueri | Prediksi gambar rank 1 |
| --- | --- | --- |
| q001 | bubur ayam dengan cakwe, emping, dan daun bawang | [t0356](../../bundle-test/images/t0356.jpg) |
| q002 | Plaza Widya Nusantara ITB sebagai tempat berfoto | [t0332](../../bundle-test/images/t0332.jpg) |
| q003 | rombongan ibu-ibu berbaju lurik dan berkain jarik dalam acara Merti Dusun | [t0364](../../bundle-test/images/t0364.jpg) |
| q004 | tumisan oseng-oseng jipang | [t0282](../../bundle-test/images/t0282.jpg) |
| q005 | sambal cabai merah dengan bawang dan tomat | [t0074](../../bundle-test/images/t0074.jpg) |

Klik ID gambar untuk membukanya. Tabel ini merupakan contoh keluaran model, bukan evaluasi benar/salah.

## Notebook dan laporan lengkap

Buka [01_evaluasi_perbandingan_dan_test.ipynb](01_evaluasi_perbandingan_dan_test.ipynb): **bagian 2** menjalankan evaluasi dan inferensi, **bagian 3** menampilkan metrik validasi, dan **bagian 5** hanya merangkum status berkas prediksi test.

- [Laporan perbandingan lengkap](perbandingan_m2_m3_best_split_test.md): empat arah ID/EN, ketiga split, serta checkpoint asli.
- [Ringkasan metrik validasi](outputs/metrics_summary.csv), [hasil per seed](outputs/metrics_all_seeds.csv), dan [hasil per kategori](outputs/per_category_metrics.csv).
- [Reproduksi checkpoint asli](outputs/checkpoint_reproduction.csv). Checkpoint M2 asli memakai data M1 dan dilaporkan terpisah dari refit terkontrol.

Notebook melakukan evaluasi dan inferensi tanpa training. Prediksi belum dikirim ke LMS. [Panduan M4](../README.md).
