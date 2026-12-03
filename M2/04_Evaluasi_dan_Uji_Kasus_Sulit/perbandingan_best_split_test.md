# M2: konfigurasi terbaik, split, dan test

Laporan lengkap dan protokol: [perbandingan M2–M3](../../DOCS/perbandingan_m2_m3_best_split_test.md).

Nilai berikut adalah validasi teks ID → gambar, mean ± sample SD tiga seed, dalam persen. Semua refit memakai pool bersama 2.275 pasangan, dengan 2.001 train / 274 val.

| Pendekatan | Split | R@1 | R@5 | R@10 | mAP@10 |
| --- | --- | --- | --- | --- | --- |
| M2-A Linear | default | 31.75 ± 0.36 | 61.44 ± 0.21 | 69.95 ± 0.76 | 43.61 ± 0.14 |
| M2-B Residual | default | 26.28 ± 0.36 | 56.33 ± 1.11 | 70.92 ± 0.42 | 39.40 ± 0.17 |
| M2-C Combined | default | 29.32 ± 0.76 | 59.25 ± 0.21 | 71.41 ± 0.21 | 41.79 ± 0.50 |
| M2-A Linear | group | 29.93 ± 0.36 | 55.96 ± 0.21 | 68.73 ± 0.42 | 40.77 ± 0.34 |
| M2-B Residual | group | 29.32 ± 0.21 | 55.47 ± 0.97 | 71.05 ± 1.38 | 41.26 ± 0.29 |
| M2-C Combined | group | 30.66 ± 1.26 | 55.72 ± 1.17 | 70.44 ± 0.63 | 41.96 ± 0.64 |
| M2-A Linear | random | 34.55 ± 0.21 | 56.81 ± 1.28 | 67.03 ± 0.42 | 43.76 ± 0.05 |
| M2-B Residual | random | 29.56 ± 1.67 | 56.08 ± 2.43 | 68.98 ± 0.36 | 40.99 ± 1.17 |
| M2-C Combined | random | 34.79 ± 0.56 | 56.33 ± 0.42 | 68.73 ± 0.42 | 44.28 ± 0.32 |

Checkpoint terbaik asli (data asal berbeda dari refit terkontrol):

| Pendekatan | Split | R@1 | R@5 | R@10 | mAP@10 |
| --- | --- | --- | --- | --- | --- |
| M2-A Linear | original_checkpoint | 32.85 ± 0.56 | 62.55 ± 0.36 | 71.15 ± 0.21 | 44.87 ± 0.21 |
| M2-B Residual | original_checkpoint | 27.76 ± 1.11 | 58.30 ± 0.92 | 71.76 ± 0.84 | 40.77 ± 0.11 |
| M2-C Combined | original_checkpoint | 31.27 ± 0.96 | 59.64 ± 0.96 | 72.73 ± 0.36 | 43.53 ± 0.57 |

Inferensi test selesai untuk 36 kombinasi model/split/seed, masing-masing 181 kueri × 10 hasil dari galeri 416 gambar. Recall/mAP test tidak tersedia karena tidak ada ground truth.

[Prediksi test](../../M4/04_Evaluasi_dan_Uji_Kasus_Sulit/outputs/predictions/) · [Metrik semua seed dan arah](../../M4/04_Evaluasi_dan_Uji_Kasus_Sulit/outputs/metrics_all_seeds.csv) · [Konfigurasi](../../M4/02_Baseline_dan_Pipeline/outputs/frozen_best_configs.json).

Group split memakai kategori flora/fauna, pakaian/tekstil, dan tempat/alam sebagai validasi. Perbandingan antarsplit juga dipengaruhi perbedaan isi galeri. Best configuration diwarisi dari CV lama; eksperimen resplit bukan nested CV yang bebas paparan pada tahap pemilihan hyperparameter.
