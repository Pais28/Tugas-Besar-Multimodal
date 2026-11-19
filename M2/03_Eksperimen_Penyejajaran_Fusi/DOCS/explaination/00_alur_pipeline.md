# Alur Pipeline dan Pencegahan Data Leakage

Dokumen ini menjelaskan alur eksekusi end-to-end pada ketiga notebook di [`M2/03_Eksperimen_Penyejajaran_Fusi`](../../):
- [`TUNE_EXPERIMENT/variant_a_linear_projection.ipynb`](../../TUNE_EXPERIMENT/variant_a_linear_projection.ipynb)
- [`TUNE_EXPERIMENT/variant_b_residual_bottleneck.ipynb`](../../TUNE_EXPERIMENT/variant_b_residual_bottleneck.ipynb)
- [`TUNE_EXPERIMENT/variant_c_linear_proj_residual_bn.ipynb`](../../TUNE_EXPERIMENT/variant_c_linear_proj_residual_bn.ipynb)

---

## 1. Diagram Alur Sistem

```text
[1. Verifikasi Environment & Konfigurasi]
   - Cek versi paket (uv .venv, CPU-only / CUDA opsional)
   - Pisahkan konstanta arsitektur (dikunci) vs hyperparameter tuning
        |
        v
[2. Resolusi Dataset & Audit Leakage]
   - Prioritas: DATA_DIR -> M2/01_Data_dan_Etika_Data -> M1/.../bundle-mahasiswa
   - Hitung SHA-256 train.csv & val.csv
   - Assert disjoint(train.image_id, val.image_id) dan disjoint(train.file, val.file)
        |
        v
[3. Frozen Encoders & Cache Embedding Berbasis Hash]
   - Hasilkan 3 representasi T_ID untuk train & val:
     * none         : caption_id asli
     * pe5_baseline : 5 template baseline 02_*
     * pe_cultural  : 4 template kondisional + konteks budaya Indonesia
   - Validasi SHA-256 CSV + model revision + prompt_spec
        |
        +---------------------------------------------+
        |                                             |
        v                                             v
[4A. Reproduksi Baseline 02_*]               [4B. Zero-Leakage 3-Stage CV Tuning]
 - Gunakan BASELINE_CONFIG & pe5_baseline     - Input: HANYA train.csv (2,072 baris)
 - Multi-seed [42, 123, 7]                    - Stratified 5-Fold CV berdasar category
 - Early stopping pd val_loss (identik 02)    - Metric-aligned early stopping (val_fold)
 - Simpan artefak baseline standar            - Stage 1: Anchor + 32 titik Sobol 6D
                                              - Stage 2: 12 iterasi GP-EI Bayesian Opt
                                              - Stage 3: Local fine grid refinement
                                              - Seleksi: CV Mean ID R@1 (tie: mAP@10)
                                                      |
                                                      v
                                             [5. Final Refit (Protokol A)]
                                              - Latih pada 100% train.csv selama
                                                cv_median_best_epoch, 3 seed
                                              - val.csv TIDAK disentuh saat training
                                                      |
                                                      v
                                             [6. Evaluasi Held-Out val.csv & Ablation]
                                              - Hitung metrik 4 arah & language gap
                                              - Simpan CSV, JSON, checkpoint, dan PNG
```

---

## 2. Mekanisme Resolusi Dataset dan Invalidasi Cache

Karena data olahan dari tahap `01_Data_dan_Etika_Data` dapat diperbarui di kemudian hari, notebook dirancang agar **tidak bergantung pada cache yang sudah usang**:

1. **Prioritas Lokasi Dataset (`resolve_data_root`)**:
   - Jika `DATA_DIR` diisi manual, gunakan path tersebut.
   - Jika `M2/01_Data_dan_Etika_Data/train.csv` dan `val.csv` sudah ada, gunakan folder tersebut secara otomatis.
   - Jika belum ada, gunakan dataset default mahasiswa di `M1/02_Baseline_dan_Pipeline/bundle-mahasiswa/`.
2. **Validasi Cache Berlapis (`_is_cache_valid`)**:
   - Cache lokal (`TUNE_EXPERIMENT/outputs/<variant>/cache_embeddings/<split>_embeddings_<mode>.npz` + `.json`) hanya dimuat jika seluruh field berikut cocok:
     - `csv_sha256` dari file CSV aktual
     - `n_rows` dan urutan array `image_ids`
     - `model_image_en`, `revision_image_en`, `model_text_id`, `revision_text_id`
     - `prompt_spec` (daftar template, bobot, dan flag `conditional`)
   - Cache upstream dari `M1` / `M2/02_*` **hanya boleh dipakai ulang** jika `csv_sha256` persis sama dengan hash default `bundle-mahasiswa` (`7f89c395...` untuk `train.csv` dan `dd3d312f...` untuk `val.csv`). Jika dataset berubah satu karakter pun, sistem otomatis mengabaikan cache upstream dan menghitung ulang embedding dengan encoder beku.

---

## 3. Audit Kebocoran Data (Anti-Leakage Guarantees)

Dataset mahasiswa hanya menyediakan `train.csv` (2,072 baris) dan `val.csv` (275 baris), sedangkan split `test` ditahan hingga minggu evaluasi ([`README.txt`](../../../../M1/02_Baseline_dan_Pipeline/bundle-mahasiswa/README.txt)). Oleh karena itu, `val.csv` harus diperlakukan ketat sebagai *held-out evaluation split* pada bagian tuning:

1. **Split Disjoint**: Sel 4 memverifikasi `image_id` dan `file` antara `train_df` dan `val_df` tidak beririsan.
2. **Tuning 100% di `train.csv`**: Fungsi `evaluate_config_cv` hanya menerima irisan indeks dari `CV_FOLDS` (`train.csv`). Setiap fold melatih pada ~1,658 baris dan memvalidasi pada ~414 baris.
3. **Stratifikasi Aman (`make_stratified_folds`)**: Di `train.csv`, kategori `alat musik` hanya berjumlah 4 sampel (`< 5`). Untuk mencegah `UserWarning` atau pembagian tidak seimbang pada `StratifiedKFold(n_splits=5)`, kategori dengan anggota `< n_splits` digabung sementara ke label stratum `_rare_` khusus untuk penentuan fold.
4. **Protokol A (Zero-Leakage Final Refit)**: Setelah `best_tuned_config` dan median epoch optimal (`cv_median_best_epoch`) diperoleh dari CV, model final dilatih pada 100% `train.csv` tepat selama `cv_median_best_epoch` tanpa menggunakan `val.csv` untuk *early stopping*.

---

## 4. Pemisahan Artefak Baseline dan Tuning

Agar eksperimen baseline dan hasil tuning tetap terisolasi dengan jelas di dalam `M2/03_Eksperimen_Penyejajaran_Fusi/TUNE_EXPERIMENT/`:
- Bagian baseline (`CELL 9`–`CELL 10`) dan bagian tuning (`CELL 11`–`CELL 13`) menulis ke direktori terpisah (`TUNE_EXPERIMENT/outputs/<variant>/` vs `TUNE_EXPERIMENT/outputs/<variant>/tuning/`).
- Bagian Varian C (`CELL 14`) mengagregasi artefak Varian A, B, dan C sehingga perbandingan untuned vs tuned selalu dapat direproduksi ulang dari file CSV yang dihasilkan kode notebook itu sendiri.
