# Alur Pipeline End-to-End dan Portabilitas Dataset M3

Dokumen ini menjelaskan arsitektur alur kerja tiga tahap pada Milestone 3:
- **Tahap Tuning (`M3/02`)**: [`01_dual_target_mt_fusion_tuning.ipynb`](../../../02_Baseline_dan_Pipeline/01_dual_target_mt_fusion_tuning.ipynb)
- **Tahap Clean Run (`M3/03`)**: [`01_final_run_dual_target_mt_fusion.ipynb`](../../01_final_run_dual_target_mt_fusion.ipynb)
- **Tahap Evaluasi & Uji Kasus Sulit (`M3/04`)**: [`01_evaluasi_dan_uji_kasus_sulit.ipynb`](../../../04_Evaluasi_dan_Uji_Kasus_Sulit/01_evaluasi_dan_uji_kasus_sulit.ipynb)

---

## 1. Pemisahan Tanggung Jawab Pipeline

```text
[M3/01_Data_dan_Etika_Data/]  (AKTIF: train=2.001, val=274, 0 leakage + audit & draf etika)
            |
            v
[M3/02_Baseline_dan_Pipeline/]
  - Audit disjoint split (image_id & file) + SHA-256 fingerprint
  - Ekstraksi & cache fitur beku CLIP ViT-B/32 + Multilingual CLIP + opus-mt-id-en
  - Stratified 5-Fold CV tuning murni pada train.csv (zero-leakage)
  - Ekspor: outputs/best_config.json, tuning_trials.csv, cv_fusion_sweep.csv
            |
            v
[M3/03_Eksperimen_Penyejajaran_Fusi/]
  - Membaca best_config.json dari M3/02
  - Protokol A Refit pada 100% train.csv selama median_epoch=15 (3 seed: 42, 123, 7)
  - Ekspor: checkpoints (.pt), statistik centering train, prediksi val, run_metadata.json
            |
            v
[M3/04_Evaluasi_dan_Uji_Kasus_Sulit/]
  - Evaluasi 4 arah (ID->G, G->ID, EN->G, G->EN) + pemecahan komponen (M1 vs b vs c vs b+c)
  - Uji kasus sulit M3 (5 pasangan gambar real val.csv, 10 query T2I, 5 stress-test I2T, objek tunggal vs relasi)
  - Ekspor: metrics/*.csv, evaluation_summary.json, figures/*.png
```

---

## 2. Mekanisme Portabilitas Dataset & Invalidasi Cache SHA-256

Seluruh notebook di `M3/02`, `M3/03`, dan `M3/04` memakai fungsi resolusi yang seragam (`resolve_data_root` dan `resolve_image_path`):

1. **Prioritas Lokasi Dataset**:
   - `SEA_VL_DATA_DIR` (env var opsional)
   - `M3/01_Data_dan_Etika_Data/` (jika Peran 1 menyimpan `train.csv` & `val.csv` baru di sini)
   - `M2/01_Data_dan_Etika_Data/`
   - `M1/02_Baseline_dan_Pipeline/bundle-mahasiswa/`
2. **Resolusi File Gambar Fleksibel**:
   - Jika `M3/01_Data_dan_Etika_Data/` hanya berisi file CSV yang sudah dibersihkan tanpa menyalin ulang folder `images/`, `resolve_image_path` otomatis mencari gambar di `M3/01` terlebih dahulu lalu *fallback* ke `M1/02_Baseline_dan_Pipeline/bundle-mahasiswa/images/`.
3. **Validasi Cache Berlapis**:
   - Cache `.npz` + `.json` + `translations_<split>.csv` hanya dipakai ulang jika seluruh field berikut identik: `csv_sha256`, `n_rows`, urutan `image_ids`, `model_image_en`, `model_text_id`, `mt_model_name`, `mt_num_beams`, dan `mt_prompt_specs`.
   - Perubahan sekecil apa pun pada `train.csv` atau `val.csv` otomatis memicu komputasi ulang fitur beku dan terjemahan.

---

## 3. Jaminan Anti-Leakage

1. **Disjoint Audit**: `assert` bahwa irisan `image_id` dan `file` antara `train.csv` dan `val.csv` bernilai `0`.
2. **Isolasi `T_EN` (Teacher Signal)**: `caption_en` / `T_EN` pada `train.csv` hanya dipakai saat *training* untuk *cross-lingual distillation* dan inisialisasi *Ridge projection*. Pada saat evaluasi/inferensi (`val_fold` di CV maupun `val.csv`), cabang Bahasa Indonesia **hanya menerima `caption_id`** (`T_ID` + terjemahan otomatis `opus-mt-id-en`), sama sekali tidak membaca `caption_en` ground-truth.
3. **Isolasi `val.csv` (Protokol A)**: Seluruh hyperparameter adapter, jumlah epoch (`cv_median_best_epoch`), bobot fusi ($w_{\text{mt}}$), mode prompt MT, dan statistik rata-rata *centering* ($\mu_{\text{img}}^{\text{train}}, \mu_{\text{txt}}^{\text{train}}$) dihitung 100% dari `train.csv`.

---

## Atribusi Data

SEA-VL Indonesian subset (CC BY-SA 4.0), Cahyawijaya et al. (2025), ACL.
