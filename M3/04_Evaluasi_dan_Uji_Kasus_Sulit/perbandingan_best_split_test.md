# M3: konfigurasi terbaik, split, dan test

Laporan lengkap dan protokol: [perbandingan M2–M3](../../DOCS/perbandingan_m2_m3_best_split_test.md).

Nilai berikut adalah validasi teks ID → gambar, mean ± sample SD tiga seed, dalam persen. Semua refit memakai pool bersama 2.275 pasangan, dengan 2.001 train / 274 val.

| Pendekatan | Split | R@1 | R@5 | R@10 | mAP@10 |
| --- | --- | --- | --- | --- | --- |
| M3 Dual-target + MT | default | 35.16 ± 0.84 | 65.21 ± 0.42 | 78.83 ± 0.36 | 48.41 ± 0.31 |
| M3 Dual-target + MT | group | 38.93 ± 0.84 | 69.22 ± 0.42 | 80.66 ± 0.63 | 52.16 ± 0.44 |
| M3 Dual-target + MT | random | 39.54 ± 0.84 | 65.69 ± 0.00 | 76.76 ± 0.84 | 50.53 ± 0.74 |

Checkpoint terbaik asli (data asal berbeda dari refit terkontrol):

| Pendekatan | Split | R@1 | R@5 | R@10 | mAP@10 |
| --- | --- | --- | --- | --- | --- |
| M3 Dual-target + MT | original_checkpoint | 35.16 ± 0.84 | 65.21 ± 0.42 | 78.83 ± 0.36 | 48.41 ± 0.31 |

Inferensi test selesai untuk 12 kombinasi model/split/seed, masing-masing 181 kueri × 10 hasil dari galeri 416 gambar. Recall/mAP test tidak tersedia karena tidak ada ground truth.

[Prediksi test](../../M4/04_Evaluasi_dan_Uji_Kasus_Sulit/outputs/predictions/) · [Metrik semua seed dan arah](../../M4/04_Evaluasi_dan_Uji_Kasus_Sulit/outputs/metrics_all_seeds.csv) · [Konfigurasi](../../M4/02_Baseline_dan_Pipeline/outputs/frozen_best_configs.json).

Group split memakai kategori flora/fauna, pakaian/tekstil, dan tempat/alam sebagai validasi. Perbandingan antarsplit juga dipengaruhi perbedaan isi galeri. Best configuration diwarisi dari CV lama; eksperimen resplit bukan nested CV yang bebas paparan pada tahap pemilihan hyperparameter.
