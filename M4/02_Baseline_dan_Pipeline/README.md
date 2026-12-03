# M4 / 02 — Baseline dan pipeline

Membekukan konfigurasi model, memvalidasi fitur, dan menyiapkan test.

| Item | Hasil |
| --- | --- |
| Model | M2-A, M2-B, M2-C, M3 |
| Fitur | Encoder beku; kompatibilitas image/text lulus |
| Koreksi caption | 23 caption di-encode ulang |
| Test | 181 kueri, 416 gambar |
| Tuning | Konfigurasi diwarisi dari CV; tidak melihat test |

Notebook: [01_konfigurasi_baseline_dan_fitur.ipynb](01_konfigurasi_baseline_dan_fitur.ipynb)

Output utama: `frozen_best_configs.json`, `historical_metrics.csv`, `features.npz`, `features_manifest.json`, `test_translations.csv`.
