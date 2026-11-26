# M3 / 02 — Pipeline Tuning (Dual-Target Adapter + Translation Prompt Ensemble)

Folder ini berisi kode pelatihan dan pencarian hyperparameter **zero-leakage** berbasis **Stratified 5-Fold Cross-Validation pada `train.csv`** untuk varian tunggal **`(b) + (c)`**:
- **Cabang `(c)`**: `DualTargetResidualAdapter` (*Ridge-initialized Linear Projection + Pre-LN Gated Residual Bottleneck*, `395,393` parameter dilatih) di atas encoder CLIP beku, dengan **Dual-Target Loss** (Cross-Modal `InfoNCE(z_ID, E)` + Cross-Lingual Teacher Distillation `InfoNCE(z_ID, T_EN)` & Cosine Alignment pada `train.csv`; `T_EN` **tidak pernah dipakai saat validasi/uji**).
- **Cabang `(b)`**: *Translation-Augmented Prompt Ensemble* (`caption_id -> Helsinki-NLP/opus-mt-id-en -> CLIP Text Encoder EN` beku).
- **Fusi**: *Weighted Spherical Fusion* (+ opsi *Train-Mean Centering*) yang bobotnya dioptimalkan murni pada 5-Fold CV di `train.csv`.

---

## 1. Struktur Folder

```text
M3/02_Baseline_dan_Pipeline/
├── README.md
├── 01_dual_target_mt_fusion_tuning.ipynb   # Notebook ekstraksi cache + 5-Fold CV tuning
└── outputs/
    ├── cache/                              # Cache fitur CLIP & hasil terjemahan terverifikasi SHA-256
    ├── tuning_trials.csv                   # Seluruh trial CV adapter (Stage 1 Sobol + Stage 2 GP-EI)
    ├── cv_fusion_sweep.csv                 # Sweep bobot fusi (w_mt), mode prompt MT, & centering di CV
    └── best_config.json                    # Konfigurasi terbaik untuk dijalankan bersih di M3/03
```

---

## 2. Portabilitas Dataset (`M3/01_Data_dan_Etika_Data/`)

Notebook secara otomatis mencari dataset dengan urutan prioritas berikut (`resolve_data_root`):
1. Variabel lingkungan `SEA_VL_DATA_DIR` (jika diisi manual).
2. `M3/01_Data_dan_Etika_Data/` — jika tim Peran 1 menempatkan `train.csv` dan `val.csv` yang sudah dibersihkan di sini, notebook otomatis memakainya (gambar boleh ikut disalin ke `M3/01_Data_dan_Etika_Data/images/` atau tetap merujuk ke `M1/.../bundle-mahasiswa/images/`).
3. `M2/01_Data_dan_Etika_Data/` (fallback kedua).
4. `M1/02_Baseline_dan_Pipeline/bundle-mahasiswa/` (fallback default).

Setiap kali `train.csv` atau `val.csv` berubah satu karakter pun, pemeriksaan **`SHA-256`** otomatis membatalkan cache lama dan menghitung ulang embedding CLIP + terjemahan `opus-mt-id-en`.

---

## 3. Hasil Tuning Terbaru pada Dataset Terkurasi `M3/01`

- **Dataset aktif (`resolve_data_root`)**: `M3/01_Data_dan_Etika_Data/` (`train.csv`: `N = 2.001`, `val.csv`: `N = 274`, `0` leakage).
- **Konfigurasi terbaik (`outputs/best_config.json`)**:
  - `DualTargetResidualAdapter` (`embed_dim=512`, `hidden_dim=128`, `395.393` parameter dilatih, `ridge_alpha=1.47`)
  - `lr=7.15e-4`, `temp=0.0571`, `lambda_distill=0.626`, `beta_cos=0.044`, `dropout=0.329`, `wd=1e-2`, `bs=256`, `epochs=15`
  - Fusi: `mt_mode="mt_pe3"`, `w_mt=0.65`, `use_centering=False`
- **Skor 5-Fold CV (`train.csv` saja)**:
  - MT Only: `0.2651` | Adapter Only: `0.2614` | **Fused `(b)+(c)`: `0.3251 ± 0.0205`** (`mAP@10 = 0.4402`, `I2T R@1 = 0.3328`, `T2I R@1 = 0.3174`).

---

## 4. Cara Menjalankan

```bash
uv sync
uv run jupyter nbconvert --to notebook --execute --inplace M3/02_Baseline_dan_Pipeline/01_dual_target_mt_fusion_tuning.ipynb
```

Atau dengan dataset kustom:

```bash
SEA_VL_DATA_DIR=/path/to/cleaned_dataset uv run jupyter nbconvert --to notebook --execute --inplace M3/02_Baseline_dan_Pipeline/01_dual_target_mt_fusion_tuning.ipynb
```

---

## Atribusi Data

Data menggunakan **SEA-VL Indonesian subset** berlisensi **CC BY-SA 4.0**, Cahyawijaya et al. (2025), ACL. Artefak turunan yang dibagikan memakai lisensi yang sama.
