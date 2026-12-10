# Tugas Besar Multimodal

Repository proyek Tugas Besar Deep Multimodal Learning (SEA-VL Image-Text Retrieval) menggunakan `uv` dengan Python 3.12 dan PyTorch CPU-only.

## Setup

Install `uv`:

- macOS / Linux:
  ```bash
  curl -LsSf https://astral.sh/uv/install.sh | sh
  ```
- Windows (PowerShell):
  ```powershell
  powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
  ```

Sinkronisasi environment dari root repository:

```bash
uv sync
```

Menjalankan JupyterLab (opsional, untuk eksekusi interaktif):

```bash
uv run jupyter lab
```

## Daftar Eksekusi per Milestone

Semua perintah berikut dijalankan dari root repository kecuali disebutkan lain.

- [M0](M0/)
  - [baseline_m0_peran2.ipynb](M0/baseline_m0_peran2.ipynb)
    - Tujuan: Menjalankan reproduksi Lembar Kerja 09 (Bagian A: eksperimen sintetis Procrustes, `N=6`, `DIM=4`, `SEED = 42`, `TAU = 0.10`) dan baseline proyek encoder beku CLIP (`clip-ViT-B-32` dan `clip-ViT-B-32-multilingual-v1`) pada 275 pasangan `val.csv` SEA-VL (Bagian B: InfoNCE simetris, metrik 4 arah, language gap, dan contoh retrieval).
    - Cara jalan:
      - Sintetis saja (Bagian A): ubah `RUN_SEAVL = False` pada sel konfigurasi, lalu jalankan `cd M0 && uv run jupyter nbconvert --to notebook --execute --inplace baseline_m0_peran2.ipynb`.
      - Lengkap (Bagian A + B pada CPU): biarkan `RUN_SEAVL = True`, arahkan `DATA_DIR = "../M1/02_Baseline_dan_Pipeline/bundle-mahasiswa"` pada sel konfigurasi (atau jalankan melalui `uv run jupyter lab`), lalu eksekusi seluruh sel berurutan dari folder `M0/`.
    - Hasil: Tersimpan di [`M0/hasil_baseline_m0/`](M0/hasil_baseline_m0/) (run `20261105_212734_139238/`, `20261105_221056_238697/`, `cache_embedding/`, dan arsip `hasil_baseline_20261105_221056_238697.zip`), meliputi `ringkasan_M0.txt`, `m0_sintetis.csv`, `m0_pengaruh_suhu.csv`, `baseline_val_empat_arah.csv`, `baseline_val_infonce_simetris.csv`, `language_gap.csv`, `contoh_retrieval_ID.png`, `prediksi_top10_val.csv`, `lingkungan_awal.json`, dan `status_run.json`.

- [M1](M1/)
  - [02_Baseline_dan_Pipeline](M1/02_Baseline_dan_Pipeline/)
    - [baseline_pipeline_m1_fix.ipynb](M1/02_Baseline_dan_Pipeline/baseline_pipeline_m1_fix.ipynb)
      - Tujuan: Menjalankan baseline zero-shot CLIP (`clip-ViT-B-32` dan `clip-ViT-B-32-multilingual-v1`) pada dataset SEA-VL dan menghitung metrik retrieval 4 arah pada `val.csv`.
      - Cara jalan: `cd M1/02_Baseline_dan_Pipeline && uv run jupyter nbconvert --to notebook --execute --inplace baseline_pipeline_m1_fix.ipynb`
      - Hasil: Cache embedding, metrik 4 arah, language gap, dan prediksi top-K di `M1/02_Baseline_dan_Pipeline/m1-new/outputs/baseline_pipeline_m1/`.
  - [role2](M1/role2/)
    - [baseline_pipeline_m1.ipynb](M1/role2/baseline_pipeline_m1.ipynb)
      - Tujuan: Versi awal/draf baseline pipeline M1 (gunakan `baseline_pipeline_m1_fix.ipynb` untuk eksekusi utama).
      - Cara jalan: `uv run jupyter nbconvert --to notebook --execute --inplace M1/role2/baseline_pipeline_m1.ipynb`
      - Hasil: Output draf di `M1/role2/outputs/`.

- [M2](M2/)
  - [02_Baseline_dan_Pipeline](M2/02_Baseline_dan_Pipeline/)
    - [variant_a_linear_projection.ipynb](M2/02_Baseline_dan_Pipeline/variant_a_linear_projection.ipynb), [variant_b_residual_bottleneck.ipynb](M2/02_Baseline_dan_Pipeline/variant_b_residual_bottleneck.ipynb), [variant_c_linear_proj_residual_bn.ipynb](M2/02_Baseline_dan_Pipeline/variant_c_linear_proj_residual_bn.ipynb)
      - Tujuan: Melatih dan mengevaluasi 3 varian adapter teks (Linear Projection, Residual Bottleneck, Combined) konfigurasi baseline (untuned) pada 3 seed (`42, 123, 7`).
      - Cara jalan (berurutan A -> B -> C):
        - `uv run jupyter nbconvert --to notebook --execute --inplace M2/02_Baseline_dan_Pipeline/variant_a_linear_projection.ipynb`
        - `uv run jupyter nbconvert --to notebook --execute --inplace M2/02_Baseline_dan_Pipeline/variant_b_residual_bottleneck.ipynb`
        - `uv run jupyter nbconvert --to notebook --execute --inplace M2/02_Baseline_dan_Pipeline/variant_c_linear_proj_residual_bn.ipynb`
      - Hasil: Metrik per seed, ringkasan, ablasi, dan grafik di `M2/02_Baseline_dan_Pipeline/outputs/`.
  - [03_Eksperimen_Penyejajaran_Fusi](M2/03_Eksperimen_Penyejajaran_Fusi/)
    - [TUNE_EXPERIMENT/variant_a_linear_projection.ipynb](M2/03_Eksperimen_Penyejajaran_Fusi/TUNE_EXPERIMENT/variant_a_linear_projection.ipynb), [TUNE_EXPERIMENT/variant_b_residual_bottleneck.ipynb](M2/03_Eksperimen_Penyejajaran_Fusi/TUNE_EXPERIMENT/variant_b_residual_bottleneck.ipynb), [TUNE_EXPERIMENT/variant_c_linear_proj_residual_bn.ipynb](M2/03_Eksperimen_Penyejajaran_Fusi/TUNE_EXPERIMENT/variant_c_linear_proj_residual_bn.ipynb)
      - Tujuan: Tuning hyperparameter 3 tahap (Sobol 6D, GP-EI, Local Grid) berbasis 5-Fold CV pada `train.csv` lalu refit dan evaluasi pada `val.csv` untuk 3 varian adapter.
      - Cara jalan (berurutan A -> B -> C):
        - `uv run jupyter nbconvert --to notebook --execute --inplace M2/03_Eksperimen_Penyejajaran_Fusi/TUNE_EXPERIMENT/variant_a_linear_projection.ipynb`
        - `uv run jupyter nbconvert --to notebook --execute --inplace M2/03_Eksperimen_Penyejajaran_Fusi/TUNE_EXPERIMENT/variant_b_residual_bottleneck.ipynb`
        - `uv run jupyter nbconvert --to notebook --execute --inplace M2/03_Eksperimen_Penyejajaran_Fusi/TUNE_EXPERIMENT/variant_c_linear_proj_residual_bn.ipynb`
      - Hasil: Trial tuning, `tuning_best_config.json`, metrik tuned, ablasi, dan grafik di `M2/03_Eksperimen_Penyejajaran_Fusi/TUNE_EXPERIMENT/outputs/`.

- [M3](M3/)
  - [01_Data_dan_Etika_Data](M3/01_Data_dan_Etika_Data/)
    - [01_audit_keterwakilan_dan_etika.ipynb](M3/01_Data_dan_Etika_Data/01_audit_keterwakilan_dan_etika.ipynb)
      - Tujuan: Audit dataset terkurasi M3 (`train.csv` 2.001, `val.csv` 274) terhadap leakage, duplikat, sebaran kategori, wilayah, dan bahasa.
      - Cara jalan: `uv run jupyter nbconvert --to notebook --execute --inplace M3/01_Data_dan_Etika_Data/01_audit_keterwakilan_dan_etika.ipynb`
      - Hasil: Tabel audit CSV, `audit_summary.json`, dan grafik `m3_data_representation_audit.png` di `M3/01_Data_dan_Etika_Data/outputs/`.
  - [02_Baseline_dan_Pipeline](M3/02_Baseline_dan_Pipeline/)
    - [01_dual_target_mt_fusion_tuning.ipynb](M3/02_Baseline_dan_Pipeline/01_dual_target_mt_fusion_tuning.ipynb)
      - Tujuan: Ekstraksi cache fitur CLIP dan terjemahan `opus-mt-id-en`, lalu tuning 5-Fold CV untuk `DualTargetResidualAdapter` dan bobot fusi sferis.
      - Cara jalan: `uv run jupyter nbconvert --to notebook --execute --inplace M3/02_Baseline_dan_Pipeline/01_dual_target_mt_fusion_tuning.ipynb`
      - Hasil: Cache fitur, `tuning_trials.csv`, `cv_fusion_sweep.csv`, dan `best_config.json` di `M3/02_Baseline_dan_Pipeline/outputs/`.
  - [03_Eksperimen_Penyejajaran_Fusi](M3/03_Eksperimen_Penyejajaran_Fusi/)
    - [01_final_run_dual_target_mt_fusion.ipynb](M3/03_Eksperimen_Penyejajaran_Fusi/01_final_run_dual_target_mt_fusion.ipynb)
      - Tujuan: Clean run konfigurasi terbaik `M3/02` pada 3 seed (`42, 123, 7`) untuk melatih checkpoint dan menghasilkan prediksi `val.csv`.
      - Cara jalan: `uv run jupyter nbconvert --to notebook --execute --inplace M3/03_Eksperimen_Penyejajaran_Fusi/01_final_run_dual_target_mt_fusion.ipynb`
      - Hasil: Checkpoint `.pt`, `val_predictions_seed*.npz`, `raw_val_metrics_all_seeds.csv`, dan `run_metadata.json` di `M3/03_Eksperimen_Penyejajaran_Fusi/outputs/`.
  - [04_Evaluasi_dan_Uji_Kasus_Sulit](M3/04_Evaluasi_dan_Uji_Kasus_Sulit/)
    - [01_evaluasi_dan_uji_kasus_sulit.ipynb](M3/04_Evaluasi_dan_Uji_Kasus_Sulit/01_evaluasi_dan_uji_kasus_sulit.ipynb)
      - Tujuan: Evaluasi metrik 4 arah, pemecahan komponen (`M1`, `b`, `c`, `b+c`), language gap, dan uji kasus sulit (negasi, atribut, relasi, penanda budaya).
      - Cara jalan: `uv run jupyter nbconvert --to notebook --execute --inplace M3/04_Evaluasi_dan_Uji_Kasus_Sulit/01_evaluasi_dan_uji_kasus_sulit.ipynb`
      - Hasil: Metrik CSV/JSON di `M3/04_Evaluasi_dan_Uji_Kasus_Sulit/metrics/` dan grafik di `M3/04_Evaluasi_dan_Uji_Kasus_Sulit/figures/`.

- [M4](M4/)
  - [01_Data_dan_Etika_Data](M4/01_Data_dan_Etika_Data/)
    - [01_data_split_dan_audit.ipynb](M4/01_Data_dan_Etika_Data/01_data_split_dan_audit.ipynb)
      - Tujuan: Membuat 3 skenario split terkontrol (`default`, `group`, `random`; 2.001 train / 274 val) dan audit leakage train-val serta overlap dengan `bundle-test/`.
      - Cara jalan: `uv run jupyter nbconvert --to notebook --execute --inplace M4/01_Data_dan_Etika_Data/01_data_split_dan_audit.ipynb`
      - Hasil: `split_manifest.csv`, `split_summary.json`, `image_fingerprints.csv`, `leakage_audit.json`, dan `test_overlap_audit.csv` di `M4/01_Data_dan_Etika_Data/outputs/`.
  - [02_Baseline_dan_Pipeline](M4/02_Baseline_dan_Pipeline/)
    - [01_konfigurasi_baseline_dan_fitur.ipynb](M4/02_Baseline_dan_Pipeline/01_konfigurasi_baseline_dan_fitur.ipynb)
      - Tujuan: Membekukan konfigurasi terbaik M2-A/B/C dan M3, memvalidasi fitur encoder beku, dan menyiapkan fitur serta terjemahan `bundle-test/` (181 kueri x 416 gambar).
      - Cara jalan: `uv run jupyter nbconvert --to notebook --execute --inplace M4/02_Baseline_dan_Pipeline/01_konfigurasi_baseline_dan_fitur.ipynb`
      - Hasil: `frozen_best_configs.json`, `historical_metrics.csv`, `features.npz`, `features_manifest.json`, dan `test_translations.csv` di `M4/02_Baseline_dan_Pipeline/outputs/`.
  - [03_Eksperimen_Penyejajaran_Fusi](M4/03_Eksperimen_Penyejajaran_Fusi/)
    - [01_training_dan_checkpoint.ipynb](M4/03_Eksperimen_Penyejajaran_Fusi/01_training_dan_checkpoint.ipynb)
      - Tujuan: Memuat dan memverifikasi (default `RETRAIN=False`) atau melatih ulang (`RETRAIN=True`) 36 run terkontrol (4 model x 3 split x 3 seed) serta 12 checkpoint asli.
      - Cara jalan: `uv run jupyter nbconvert --to notebook --execute --inplace M4/03_Eksperimen_Penyejajaran_Fusi/01_training_dan_checkpoint.ipynb`
      - Hasil: Checkpoint di `M4/03_Eksperimen_Penyejajaran_Fusi/outputs/checkpoints/`, `run_manifest.csv`, dan `run_metadata.json`.
  - [04_Evaluasi_dan_Uji_Kasus_Sulit](M4/04_Evaluasi_dan_Uji_Kasus_Sulit/)
    - [01_evaluasi_perbandingan_dan_test.ipynb](M4/04_Evaluasi_dan_Uji_Kasus_Sulit/01_evaluasi_perbandingan_dan_test.ipynb)
      - Tujuan: Menghitung metrik validasi 4 arah untuk 48 checkpoint, memverifikasi reproduksi, dan menghasilkan 48 CSV prediksi top-10 untuk `bundle-test/`.
      - Cara jalan: `uv run jupyter nbconvert --to notebook --execute --inplace M4/04_Evaluasi_dan_Uji_Kasus_Sulit/01_evaluasi_perbandingan_dan_test.ipynb`
      - Hasil: `metrics_summary.csv`, `metrics_all_seeds.csv`, `test_status.csv`, dan `predictions/` (48 CSV + NPZ) di `M4/04_Evaluasi_dan_Uji_Kasus_Sulit/outputs/`.
    - [outputs/inference_best_m3/run_inference.py](M4/04_Evaluasi_dan_Uji_Kasus_Sulit/outputs/inference_best_m3/run_inference.py)
      - Tujuan: Inferensi langsung model terbaik M3 (`M3_random_seed42`) terhadap `bundle-test/` menggunakan checkpoint dan cache fitur terverifikasi.
      - Cara jalan: `uv run python M4/04_Evaluasi_dan_Uji_Kasus_Sulit/outputs/inference_best_m3/run_inference.py`
      - Hasil: `M3_random_seed42.csv`, `M3_random_seed42_with_scores.csv`, `M3_random_seed42.npz`, dan `inference_metadata.json` di `M4/04_Evaluasi_dan_Uji_Kasus_Sulit/outputs/inference_best_m3/`.
  - [scripts](scripts/) (skrip pendukung M4)
    - [execute_m4_notebooks.py](scripts/execute_m4_notebooks.py)
      - Tujuan: Menjalankan seluruh notebook M4 (`01` -> `04`) secara berurutan.
      - Cara jalan: `uv run python scripts/execute_m4_notebooks.py` (atau pilih sebagian: `--roles 01 04`).
      - Hasil: Notebook M4 tereksekusi dan log status di `M4/04_Evaluasi_dan_Uji_Kasus_Sulit/outputs/notebook_validation.json`.
    - [compare_m2_m3.py](scripts/compare_m2_m3.py), [audit_comparison_data.py](scripts/audit_comparison_data.py), [report_m2_m3.py](scripts/report_m2_m3.py)
      - Tujuan: Skrip backend M4 untuk split/fitur/training/evaluasi (`compare_m2_m3.py`), audit leakage (`audit_comparison_data.py`), serta validasi artefak dan laporan (`report_m2_m3.py`).
      - Cara jalan: `uv run python scripts/<nama_skrip>.py`
      - Hasil: Artefak masing-masing tahap pada `M4/{01..04}/outputs/` dan laporan perbandingan.

## Panduan Singkat Test Privat (M4)

Input test berada di `bundle-test/` (`kueri-test.csv`: 181 kueri, `galeri-test.csv`: 416 gambar).

1. Jalankan seluruh pipeline M4 (`01` -> `04`) memakai checkpoint tersimpan:
   ```bash
   uv sync
   uv run python scripts/execute_m4_notebooks.py
   ```
2. Atau jalankan inferensi cepat hanya untuk model terbaik M3 (`M3_random_seed42`):
   ```bash
   uv run python M4/04_Evaluasi_dan_Uji_Kasus_Sulit/outputs/inference_best_m3/run_inference.py
   ```
3. Hasil prediksi test:
   - Semua 48 run: `M4/04_Evaluasi_dan_Uji_Kasus_Sulit/outputs/predictions/`
   - Model terbaik M3: `M4/04_Evaluasi_dan_Uji_Kasus_Sulit/outputs/inference_best_m3/M3_random_seed42.csv`
   - Berkas pengajuan: `M4/m4-lms/hasil_test_kelompok_07.csv`

Ground truth test privat tidak tersedia sehingga Recall/mAP test bernilai `N/A`; validasi yang dijalankan memeriksa format CSV, kecocokan ID kueri/galeri, dan 1.810 baris top-10 (181 kueri x 10).

## Eksekusi End-to-End pada CPU

Seluruh dependensi di `pyproject.toml` dikonfigurasi menggunakan PyTorch CPU-only (`pytorch-cpu`). Untuk menjalankan ulang seluruh alur secara berurutan dari `M1` hingga `M4` pada CPU (`CUDA_VISIBLE_DEVICES=""`):

```bash
uv sync
uv run python scripts/run_end_to_end_cpu.py
```

Opsi tambahan:

- Validasi path dan lihat urutan perintah tanpa menjalankan eksekusi:
  ```bash
  uv run python scripts/run_end_to_end_cpu.py --dry-run
  ```
- Jalankan milestone tertentu saja (misalnya `M3` dan `M4`):
  ```bash
  uv run python scripts/run_end_to_end_cpu.py --milestones M3 M4
  ```

## Penetapan Seed (Reproducibility)

Seluruh proses pembagian data, tuning, dan pelatihan menggunakan seed tetap berikut:

- **M0:** `SEED = 42` pada `M0/baseline_m0_peran2.ipynb` (Bagian A sintetis dan Bagian B baseline validasi SEA-VL).
- **M1:** `SEED = 42` pada `M1/02_Baseline_dan_Pipeline/baseline_pipeline_m1_fix.ipynb`.
- **M2:** `SEEDS = [42, 123, 7]` untuk pelatihan 3 varian adapter (`M2/02` dan `M2/03`), serta `seed = 42` pada eksplorasi Sobol 6D dan 5-Fold CV tuning (`M2/03`).
- **M3:** `seed = 42` untuk Stratified 5-Fold CV dan tuning (`M3/02`), serta `SEEDS = [42, 123, 7]` untuk pelatihan final 3 seed (`M3/03`) dan evaluasi (`M3/04`).
- **M4:** `SPLIT_SEED = 42` untuk pembagian split terkontrol (`default`, `group`, `random`), `SEEDS = [42, 123, 7]` untuk 36 run terkontrol (`scripts/compare_m2_m3.py` dan `M4/01`–`M4/04`), serta checkpoint `M3_random_seed42` untuk inferensi `bundle-test/`.

## Atribusi Dataset dan Lisensi

Dataset yang digunakan merupakan turunan **SEA-VL Indonesian subset**:

- **Dataset sumber:** `KORIKA-AI/sea-vl_crowdsourcing_id` (subset Indonesia dari `SEACrowd/sea-vl_crowdsourcing`)
- **Lisensi:** Creative Commons Attribution-ShareAlike 4.0 International (**CC BY-SA 4.0**) — https://creativecommons.org/licenses/by-sa/4.0/
- **Sitasi:** Cahyawijaya et al., *Crowdsource, Crawl, or Generate? Creating SEA-VL, a Multicultural Vision-Language Dataset for Southeast Asia*, ACL 2025.
- **Ketentuan:** Wajib mencantumkan atribusi (SEA-VL / SEACrowd / KORIKA-AI dan sitasi paper di atas), mendistribusikan hasil turunan di bawah lisensi **CC BY-SA 4.0** yang sama (*ShareAlike*), dan tidak menambahkan pembatasan hukum tambahan. Detail modifikasi lokal tercantum di [`M1/02_Baseline_dan_Pipeline/bundle-mahasiswa/ATTRIBUTION.md`](M1/02_Baseline_dan_Pipeline/bundle-mahasiswa/ATTRIBUTION.md) dan [`bundle-test/ATTRIBUTION.md`](bundle-test/ATTRIBUTION.md).
