# M4 / 02 — Baseline dan pipeline

Konfigurasi terbaik yang dibekukan, inventaris hasil lama, fitur bersama dan preprocessing test.

Buka [01_konfigurasi_baseline_dan_fitur.ipynb](01_konfigurasi_baseline_dan_fitur.ipynb) dan jalankan sel berurutan. [Panduan M4](../README.md).

Output utama di `outputs/`: frozen_best_configs.json, historical_metrics.csv, features.npz, features_manifest.json, test_translations.csv.

Sumber CSV refit adalah M3/01 (2.001 train + 274 val); default/group/random masing-masing tetap 2.001/274. Checkpoint asli M2 dari data M1 merupakan jalur historis terpisah.
