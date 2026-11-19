# M2 / 03 - Eksperimen Penyejajaran dan Fusi

Folder ini berisi eksperimen penyelarasan ruang embedding teks Bahasa Indonesia ke ruang embedding gambar CLIP pada dataset SEA-VL untuk tiga varian adapter ringan di atas encoder beku M1, dilengkapi dengan **optimasi hyperparameter non-arsitektural 3 tahap (Sobol 6D + Bayesian Optimization GP-EI + Local Fine Grid)** berbasis Cross-Validation (zero-leakage).

---

## 1. Struktur Direktori & Ruang Lingkup Eksperimen

```text
M2/03_Eksperimen_Penyejajaran_Fusi/
├── README.md                          # Ringkasan hasil, analisis, dan indeks artefak
├── TUNE_EXPERIMENT/
│   ├── variant_a_linear_projection.ipynb
│   ├── variant_b_residual_bottleneck.ipynb
│   ├── variant_c_linear_proj_residual_bn.ipynb
│   └── outputs/                       # Artefak hasil eksperimen baseline & tuning
└── DOCS/
    ├── DRAW.IO/
    │   └── Multimodal.drawio          # Diagram arsitektur & pipeline (12 halaman)
    └── explaination/
        ├── 00_alur_pipeline.md
        ├── 01_arsitektur_dan_formula.md
        └── 02_metodologi_tuning_dan_analisis.md
```

1. **Tiga Varian Arsitektur Adapter (Encoder M1 Dibekukan, Arsitektur Tidak Diubah)**
   - [`TUNE_EXPERIMENT/variant_a_linear_projection.ipynb`](./TUNE_EXPERIMENT/variant_a_linear_projection.ipynb) — **Varian A (`LinearProjectionHead`)**: `Linear(512, 512, bias=True) + L2Norm` (**262,656** parameter dilatih).
   - [`TUNE_EXPERIMENT/variant_b_residual_bottleneck.ipynb`](./TUNE_EXPERIMENT/variant_b_residual_bottleneck.ipynb) — **Varian B (`ResidualBottleneckAdapter`)**: `Down(512->64) -> GELU -> Up(64->512)` dengan gating `alpha = sigmoid(alpha_logit)` (`bottleneck_dim=64`, `alpha_init=0.5`) + residual `(1 - alpha) * x` + `L2Norm` (**66,113** parameter dilatih).
   - [`TUNE_EXPERIMENT/variant_c_linear_proj_residual_bn.ipynb`](./TUNE_EXPERIMENT/variant_c_linear_proj_residual_bn.ipynb) — **Varian C (`CombinedAdapter`)**: `LinearProjectionHead -> ResidualBottleneckAdapter` (**328,769** parameter dilatih).

2. **Protokol Eksperimen & Validasi Data**
   - Seluruh varian dievaluasi menggunakan konfigurasi baseline [`02_Baseline_dan_Pipeline`](../02_Baseline_dan_Pipeline) sekaligus konfigurasi hasil tuning pada tiga seed (`[42, 123, 7]`).
   - Resolusi dataset otomatis memprioritaskan `M2/01_Data_dan_Etika_Data/` jika tersedia (atau `M1/02_Baseline_dan_Pipeline/bundle-mahasiswa/` sebagai fallback), dengan validasi cache embedding berbasis SHA-256.
   - Pencarian hyperparameter dilakukan murni pada **Stratified 5-Fold Cross-Validation di `train.csv` (2,072 sampel)** dengan ***metric-aligned early stopping*** (`0.5 * mean_id_R@1 + 0.5 * mean_id_mAP@10` pada `val_fold`), sehingga `val.csv` (275 sampel) tetap *held-out* selama tuning maupun penentuan jumlah epoch.
   - Metode pencarian tiga tahap (**Stage 1**: Anchor + 32 titik `Sobol 6D`; **Stage 2**: 12 iterasi adaptif *Bayesian Optimization* `GaussianProcessRegressor` Matérn 5/2 + *Expected Improvement*; **Stage 3**: *Local Fine Grid*, total **60–61 trial unik** per varian) menguji parameter non-arsitektural: `prompt_mode` (`none`, `pe5_baseline`, `pe_cultural`), `learning_rate` ($[5\times 10^{-5}, 5\times 10^{-3}]$), `weight_decay`, `temperature` ($[0.015, 0.120]$, refinement hingga $0.012$), `batch_size` ($\{32, 64, 128, 256\}$), dan `warmup_epochs` ($\{0, 5\}$).

---

## 2. Dokumentasi Pendalaman & Diagram (`DOCS/`)

1. **Dokumentasi Teknis ([`DOCS/explaination/`](./DOCS/explaination/))**
   - [`DOCS/explaination/00_alur_pipeline.md`](./DOCS/explaination/00_alur_pipeline.md) — Alur eksperimen end-to-end, validasi cache SHA-256, dan protokol anti-leakage.
   - [`DOCS/explaination/01_arsitektur_dan_formula.md`](./DOCS/explaination/01_arsitektur_dan_formula.md) — Formulasi matematis ketiga varian adapter, weighted/conditional prompt ensemble, Symmetric InfoNCE, dan metrik retrieval.
   - [`DOCS/explaination/02_metodologi_tuning_dan_analisis.md`](./DOCS/explaination/02_metodologi_tuning_dan_analisis.md) — Landasan 3-Stage Hybrid Tuning (Sobol 6D + GP-EI + Local Grid), *metric-aligned early stopping*, korelasi empiris hyperparameter, dan analisis CV vs held-out `val.csv`.

2. **Diagram Arsitektur & Pipeline ([`DOCS/DRAW.IO/Multimodal.drawio`](./DOCS/DRAW.IO/Multimodal.drawio))**
   - Halaman 1: `1. Baseline M1` — Alur zero-shot CLIP beku (encoder, L2 normalisasi eksplisit, cosine similarity, ranking, 4 arah).
   - Halaman 2: `2. Adapter Alignment` — Alur training (`train.csv`) dan evaluasi *held-out* (`val.csv`) dengan adapter teks.
   - Halaman 3: `3. Prompt Ensemble & Cache` — 3 mode prompt (`none`, `pe5_baseline`, `pe_cultural`), cabang EN & gambar, serta validasi cache `SHA-256`.
   - Halaman 4: `4. Variant A - Linear Projection` — Dekomposisi operasi `LinearProjectionHead` ($W$, $b$, proyeksi, $L_2$ norm, Symmetric InfoNCE, backprop, AdamW).
   - Halaman 5: `5. Variant B - Residual Bottleneck` — Dekomposisi `ResidualBottleneckAdapter` (Residual Split, Down/Up Projection, bias $b_1, b_2$, GELU, gating $\alpha$ & $1-\alpha$, $L_2$ norm, training loop).
   - Halaman 6: `6. Variant C - Combined (LinProj+ResBN)` — Dekomposisi komposisi 2 tahap `LinearProjectionHead` ($+ L_2$ norm) diikuti `ResidualBottleneckAdapter` dan training loop gabungan.
   - Halaman 7: `7. 3-Stage Tuning Pipeline` — Alur Stratified 5-Fold CV pada `train.csv`, Sobol 6D + GP-EI + Local Grid, *metric-aligned early stopping*, dan Protokol A Refit terhadap `val.csv` *held-out*.
   - Halaman 8: `8. End-to-End Pipeline` — Ringkasan terpadu seluruh varian dari dataset hingga integrasi `M2/02`.
   - Halaman 9: `9. Direction - I2T-ID` — Alur detail arah retrieval *Image-to-Text* Bahasa Indonesia ($E (T_{\text{ID}}')^\top$) dan perhitungan $\text{Gap}_{\text{I2T}}$.
   - Halaman 10: `10. Direction - T2I-ID` — Alur detail arah retrieval *Text-to-Image* Bahasa Indonesia ($T_{\text{ID}}' E^\top$) dan perhitungan $\text{Gap}_{\text{T2I}}$.
   - Halaman 11: `11. Direction - I2T-EN` — Alur detail arah retrieval referensi *Image-to-Text* Bahasa Inggris ($E T_{\text{EN}}^\top$, frozen tanpa adapter).
   - Halaman 12: `12. Direction - T2I-EN` — Alur detail arah retrieval referensi *Text-to-Image* Bahasa Inggris ($T_{\text{EN}} E^\top$, frozen tanpa adapter).

---

## 3. Perbandingan Konfigurasi & Hasil Lengkap

### Ringkasan Hasil Terbaik & Konfigurasi Tuning Terbaik

| Varian | Params | Konfigurasi Tuning Terbaik (`prompt`, `lr`, `wd`, `T`, `bs`, `wu`, `ep`) | CV R@1 / mAP@10 | Val I2T-ID (R@1 / R@10 / mAP@10) | Val T2I-ID (R@1 / R@10 / mAP@10) | Gap I2T / T2I (pp) |
|---|---:|---|---:|---:|---:|---:|
| **A: Linear** | `262,656` | `none`, `2.54e-4`, `0.0`, `0.016`, `128`, `5`, `50` | **`0.2657` / `0.3685`** | `0.3127` / **`0.7345`** / **`0.4410`** | **`0.3285`** / `0.7115` / **`0.4487`** | `13.09` / **`4.97`** |
| **B: ResBN** | `66,113` | `pe_cultural`, `7.46e-4`, `3e-3`, `0.030`, `256`, `0`, `45` | `0.2440` / `0.3452` | `0.2897` / `0.7139` / `0.4176` | `0.2776` / `0.7176` / `0.4077` | `15.39` / `10.06` |
| **C: Combined** | `328,769` | `pe5_baseline`, `2.14e-4`, `1e-3`, `0.016`, `64`, `5`, `23` | `0.2645` / `0.3676` | **`0.3164`** / `0.7261` / `0.4386` | `0.3127` / **`0.7273`** / `0.4353` | **`12.73`** / `6.55` |

### A. Progresi 3 Tahap & Hasil 5-Fold Cross-Validation (`train.csv`)

| Varian | Setting / Tahap | Prompt Mode | LR | WD | Temp ($\tau$) | Batch | Warmup | Median Epoch | CV Mean ID R@1 | CV Mean ID mAP@10 | Rincian Trial |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Varian A | Anchor (Untuned) | `pe5_baseline` | `1.00e-3` | `1e-4` | `0.070` | `256` | `0` | `20` | `0.2473 +/- 0.0201` | `0.3541` | [`tuning_trials.csv`](./TUNE_EXPERIMENT/outputs/variant_a_linear_projection/tuning/tuning_trials.csv) |
| Varian A | **Best CV (#48, S3)** | `none` | `2.54e-4` | `0.0` | `0.016` | `128` | `5` | `50` | **`0.2657 +/- 0.0268`** | **`0.3685`** | [`tuning_best_config.json`](./TUNE_EXPERIMENT/outputs/variant_a_linear_projection/tuning/tuning_best_config.json) |
| Varian B | Anchor (Untuned) | `pe5_baseline` | `1.00e-3` | `1e-4` | `0.070` | `256` | `0` | `46` | `0.2191 +/- 0.0184` | `0.3231` | [`tuning_trials.csv`](./TUNE_EXPERIMENT/outputs/variant_b_residual_bottleneck/tuning/tuning_trials.csv) |
| Varian B | **Best CV (#47, S3)** | `pe_cultural` | `7.46e-4` | `3e-3` | `0.030` | `256` | `0` | `45` | **`0.2440 +/- 0.0223`** | **`0.3452`** | [`tuning_best_config.json`](./TUNE_EXPERIMENT/outputs/variant_b_residual_bottleneck/tuning/tuning_best_config.json) |
| Varian C | Anchor (Untuned) | `pe5_baseline` | `1.00e-4` | `1e-4` | `0.070` | `256` | `0` | `77` | `0.2350 +/- 0.0211` | `0.3399` | [`tuning_trials.csv`](./TUNE_EXPERIMENT/outputs/variant_c_linear_proj_residual_bn/tuning/tuning_trials.csv) |
| Varian C | **Best CV (#46, S3)** | `pe5_baseline` | `2.14e-4` | `1e-3` | `0.016` | `64` | `5` | `23` | **`0.2645 +/- 0.0239`** | **`0.3676`** | [`tuning_best_config.json`](./TUNE_EXPERIMENT/outputs/variant_c_linear_proj_residual_bn/tuning/tuning_best_config.json) |

Pada ketiga varian, setiap tahap optimasi meningkatkan skor maksimum CV secara monoton:
- **Varian A**: Anchor `0.2473` -> Sobol `0.2618` -> GP-EI `0.2654` -> Local Grid **`0.2657`** (**+1.84 pp**).
- **Varian B**: Anchor `0.2191` -> Sobol `0.2408` -> GP-EI `0.2430` -> Local Grid **`0.2440`** (**+2.49 pp**).
- **Varian C**: Anchor `0.2350` -> Sobol `0.2616` -> GP-EI `0.2642` -> Local Grid **`0.2645`** (**+2.95 pp**).

---

### B. Hasil Evaluasi Held-Out `val.csv` (275 Sampel, Mean +/- Std atas 3 Seed `[42, 123, 7]`)

Sumber data: [`ablation_study_tuned.csv`](./TUNE_EXPERIMENT/outputs/variant_c_linear_proj_residual_bn/tuning/ablation_study_tuned.csv) dan [`language_gap_analysis_tuned.csv`](./TUNE_EXPERIMENT/outputs/variant_c_linear_proj_residual_bn/tuning/language_gap_analysis_tuned.csv).

#### 1. Arah `image_to_text_id`

| Varian | Recall@1 | Recall@5 | Recall@10 | mAP@10 | Gap vs EN (pp) |
|---|---:|---:|---:|---:|---:|
| Baseline M1 (`No PE`) | `0.214545` | `0.378182` | `0.505455` | `0.293206` | `22.909` |
| Baseline M1 (`PE5`) | `0.214545` | `0.407273` | `0.509091` | `0.299599` | `22.909` |
| A: Linear (Untuned) | **`0.334545 +/- 0.003636`** | `0.613333` | `0.721212` | **`0.455181 +/- 0.002260`** | **`10.909`** |
| A: Linear (Tuned) | `0.312727 +/- 0.003636` | **`0.614545`** | **`0.734545`** | `0.440962 +/- 0.003281` | `13.091` |
| B: ResBN (Untuned) | `0.310303 +/- 0.002099` | `0.580606` | `0.703030` | `0.423950 +/- 0.002577` | `13.333` |
| B: ResBN (Tuned) | `0.289697 +/- 0.021307` | `0.606061` | `0.713939` | `0.417596 +/- 0.013184` | `15.394` |
| C: Combined (Untuned) | `0.272727 +/- 0.003636` | `0.543030` | `0.660606` | `0.386126 +/- 0.001783` | `17.091` |
| C: Combined (Tuned) | `0.316364 +/- 0.006298` | `0.600000` | `0.726061` | `0.438572 +/- 0.002842` | `12.727` |

#### 2. Arah `text_id_to_image` (Query Teks Indonesia -> Gambar)

| Varian | Recall@1 | Recall@5 | Recall@10 | mAP@10 | Gap vs EN (pp) |
|---|---:|---:|---:|---:|---:|
| Baseline M1 (`No PE`) | `0.196364` | `0.414545` | `0.501818` | `0.283051` | `18.182` |
| Baseline M1 (`PE5`) | `0.189091` | `0.407273` | `0.512727` | `0.280857` | `18.909` |
| A: Linear (Untuned) | `0.281212 +/- 0.004199` | `0.592727` | `0.710303` | `0.417502 +/- 0.002578` | `9.697` |
| A: Linear (Tuned) | **`0.328485 +/- 0.005555`** | **`0.625455`** | `0.711515` | **`0.448693 +/- 0.002130`** | **`4.970`** |
| B: ResBN (Untuned) | `0.259394 +/- 0.007570` | `0.549091` | `0.671515` | `0.379418 +/- 0.007596` | `11.879` |
| B: ResBN (Tuned) | `0.277576 +/- 0.011109` | `0.583030` | `0.717576` | `0.407701 +/- 0.001084` | `10.061` |
| C: Combined (Untuned) | `0.253333 +/- 0.005555` | `0.513939` | `0.669091` | `0.366986 +/- 0.002904` | `12.485` |
| C: Combined (Tuned) | `0.312727 +/- 0.009621` | `0.596364` | **`0.727273`** | `0.435297 +/- 0.005681` | `6.545` |

*(Sebagai referensi pembanding, arah Bahasa Inggris frozen tetap `image_to_text_en` R@1 = `0.443636`, mAP@10 = `0.557912` dan `text_en_to_image` R@1 = `0.378182`, mAP@10 = `0.505645`.)*

---

## 4. Analisis Mekanisme Peningkatan dari Tuning

1. **Temperatur InfoNCE ($\tau$) sebagai Penggerak Utama (`Spearman r = -0.79 s.d. -0.82`)**
   - Pada ruang yang diperluas ($\tau \in [0.015, 0.120]$), korelasi Spearman `temperature` terhadap `cv_mean_id_R@1` tetap dominan di seluruh varian: **`-0.8126`** (Varian A), **`-0.7928`** (Varian B), dan **`-0.8203`** (Varian C).
   - Menurunkan temperatur ke `0.016` (Varian A & C) dan `0.030` (Varian B) mempertajam kontras logit terhadap *hard negatives* di ruang cosine similarity CLIP.

2. **Metric-Aligned Early Stopping & Bayesian Optimization (GP-EI)**
   - Menghentikan training di tiap fold berdasarkan `0.5 * mean_id_R@1 + 0.5 * mean_id_mAP@10` menghilangkan ketidakselarasan antara *surrogate* InfoNCE loss dan metrik ranking, serta mendorong kenaikan CV lebih dari `+0.87 pp` hingga `+1.04 pp` dibandingkan tuning berbasis *loss-stopping*.
   - Tahap GP-EI secara adaptif menemukan titik optimum di lembah $(\tau=0.016, \text{lr}\approx 2.1\text{–}2.5\times 10^{-4})$ pada A & C serta $(\tau=0.030, \text{lr}=7.46\times 10^{-4}, \text{bs}=256)$ pada B sebelum dikonfirmasi oleh *Local Fine Grid*.

3. **Mengatasi Underfitting pada Varian C**
   - Konfigurasi awal Varian C (`lr=1e-4, T=0.07, bs=256, epochs=50`) berhenti sebelum konvergen. Setelah tuning (`T=0.016, lr=2.14e-4, wd=1e-3, bs=64, warmup=5, epochs=23`), Varian C melonjak di seluruh metrik `val.csv`: I2T R@1 **+4.36 pp** (`0.2727 -> 0.3164`), T2I R@1 **+5.94 pp** (`0.2533 -> 0.3127`), Recall@5 **+5.70 / +8.24 pp**, Recall@10 **+6.55 / +5.82 pp** (tertinggi pada T2I R@10: **`0.7273`**), dan language gap T2I menyempit dari `12.49 pp` menjadi **`6.55 pp`**.

4. **Peran Prompt Ensemble sesuai Kapasitas Model**
   - Pada temperatur tajam (`0.016`), **Varian A (`262K` parameter)** meraih skor CV dan `val.csv` terbaik dengan mode `none` (caption asli tanpa overhead 5x encoding; `text_id_to_image` R@1 = **`0.3285`**, gap **`4.97 pp`**), sedangkan **Varian B (`66K` parameter)** konsisten mencapai skor terbaik dengan `pe_cultural` (`cv_mean_id_R@1 = 0.2440`) dan **Varian C** dengan `pe5_baseline` (`cv_mean_id_R@1 = 0.2645`).

5. **Interpretasi Trade-Off pada Held-Out `val.csv`**
   - Pada `val.csv` (`275` sampel), Varian A dan B versi tuned meningkat pada `text_id_to_image` R@1 (`A`: `0.2812 -> 0.3285`; `B`: `0.2594 -> 0.2776`) serta `Recall@5` dan `Recall@10` di kedua arah, sementara `image_to_text_id` R@1 turun tipis (`A`: `0.3345 -> 0.3127`; `B`: `0.3103 -> 0.2897`).
   - Penyebab utamanya adalah model untuned memilih titik *early stopping* langsung menggunakan `val_loss` pada `val.csv`, sedangkan model tuned dilatih dan dihentikan 100% dari 5-Fold CV `train.csv` tanpa menyentuh `val.csv` (Protokol A zero-leakage). Pada 5-Fold CV (`2,072` sampel), seluruh varian naik konsisten pada kedua arah.

---

## 5. Kesimpulan

1. **Penyelarasan ruang embedding dengan adapter ringan efektif menekan language gap**: dari baseline M1 (`Recall@1` `0.1891–0.2145`, gap `18.18–22.91 pp`), model hasil tuning mencapai **`0.3285`** pada arah `text_id_to_image` (Varian A Tuned, gap **`4.97 pp`** — turun di bawah 5 pp) dan **`0.3164 / 0.3127`** pada Varian C Tuned.
2. **Kombinasi *metric-aligned early stopping* + 3-Stage Hybrid Tuning (Sobol 6D + GP-EI + Local Grid) konsisten mengungguli konfigurasi awal**: di 5-Fold CV (`train.csv`), skor `CV Mean ID R@1` meningkat monoton di tiap tahap hingga **`0.2657`** (Varian A, `+1.84 pp`), **`0.2440`** (Varian B, `+2.49 pp`), dan **`0.2645`** (Varian C, `+2.95 pp`), sekaligus menyelamatkan Varian C dari *underfitting*.
3. **Varian A Tuned menjadi pilihan paling efisien dan seimbang**: dengan `262,656` parameter dan `prompt_mode=none` (hanya 1x encoding teks saat inferensi), Varian A Tuned meraih `text_id_to_image` R@1 (`0.3285`), `mAP@10` (`0.4487`), dan `image_to_text_id` Recall@10 (`0.7345`) tertinggi, sementara Varian C Tuned (`328,769` parameter) unggul tipis pada `image_to_text_id` R@1 (`0.3164`) dan `text_id_to_image` Recall@10 (`0.7273`).

---

## 6. Indeks Artefak & Cara Menjalankan

| Varian | Output Baseline | Output Tuning | Grafik |
|---|---|---|---|
| **Varian A** | [`metrics_all_seeds.csv`](./TUNE_EXPERIMENT/outputs/variant_a_linear_projection/metrics_all_seeds.csv), [`metrics_summary.csv`](./TUNE_EXPERIMENT/outputs/variant_a_linear_projection/metrics_summary.csv), [`language_gap_analysis.csv`](./TUNE_EXPERIMENT/outputs/variant_a_linear_projection/language_gap_analysis.csv), [`run_metadata.json`](./TUNE_EXPERIMENT/outputs/variant_a_linear_projection/run_metadata.json) | [`tuning_trials.csv`](./TUNE_EXPERIMENT/outputs/variant_a_linear_projection/tuning/tuning_trials.csv), [`tuning_best_config.json`](./TUNE_EXPERIMENT/outputs/variant_a_linear_projection/tuning/tuning_best_config.json), [`tuned_metrics_all_seeds.csv`](./TUNE_EXPERIMENT/outputs/variant_a_linear_projection/tuning/tuned_metrics_all_seeds.csv), [`tuned_language_gap_analysis.csv`](./TUNE_EXPERIMENT/outputs/variant_a_linear_projection/tuning/tuned_language_gap_analysis.csv) | [`loss_curves.png`](./TUNE_EXPERIMENT/outputs/variant_a_linear_projection/loss_curves.png), [`tuning_analysis.png`](./TUNE_EXPERIMENT/outputs/variant_a_linear_projection/tuning/tuning_analysis.png) |
| **Varian B** | [`metrics_all_seeds.csv`](./TUNE_EXPERIMENT/outputs/variant_b_residual_bottleneck/metrics_all_seeds.csv), [`metrics_summary.csv`](./TUNE_EXPERIMENT/outputs/variant_b_residual_bottleneck/metrics_summary.csv), [`language_gap_analysis.csv`](./TUNE_EXPERIMENT/outputs/variant_b_residual_bottleneck/language_gap_analysis.csv), [`run_metadata.json`](./TUNE_EXPERIMENT/outputs/variant_b_residual_bottleneck/run_metadata.json) | [`tuning_trials.csv`](./TUNE_EXPERIMENT/outputs/variant_b_residual_bottleneck/tuning/tuning_trials.csv), [`tuning_best_config.json`](./TUNE_EXPERIMENT/outputs/variant_b_residual_bottleneck/tuning/tuning_best_config.json), [`tuned_metrics_all_seeds.csv`](./TUNE_EXPERIMENT/outputs/variant_b_residual_bottleneck/tuning/tuned_metrics_all_seeds.csv), [`tuned_language_gap_analysis.csv`](./TUNE_EXPERIMENT/outputs/variant_b_residual_bottleneck/tuning/tuned_language_gap_analysis.csv) | [`training_dynamics.png`](./TUNE_EXPERIMENT/outputs/variant_b_residual_bottleneck/training_dynamics.png), [`tuning_analysis.png`](./TUNE_EXPERIMENT/outputs/variant_b_residual_bottleneck/tuning/tuning_analysis.png) |
| **Varian C** | [`metrics_all_seeds.csv`](./TUNE_EXPERIMENT/outputs/variant_c_linear_proj_residual_bn/metrics_all_seeds.csv), [`ablation_study.csv`](./TUNE_EXPERIMENT/outputs/variant_c_linear_proj_residual_bn/ablation_study.csv), [`language_gap_analysis.csv`](./TUNE_EXPERIMENT/outputs/variant_c_linear_proj_residual_bn/language_gap_analysis.csv), [`run_metadata.json`](./TUNE_EXPERIMENT/outputs/variant_c_linear_proj_residual_bn/run_metadata.json) | [`tuning_trials.csv`](./TUNE_EXPERIMENT/outputs/variant_c_linear_proj_residual_bn/tuning/tuning_trials.csv), [`ablation_study_tuned.csv`](./TUNE_EXPERIMENT/outputs/variant_c_linear_proj_residual_bn/tuning/ablation_study_tuned.csv), [`language_gap_analysis_tuned.csv`](./TUNE_EXPERIMENT/outputs/variant_c_linear_proj_residual_bn/tuning/language_gap_analysis_tuned.csv), [`tuning_best_config.json`](./TUNE_EXPERIMENT/outputs/variant_c_linear_proj_residual_bn/tuning/tuning_best_config.json) | [`ablation_recall1_barchart.png`](./TUNE_EXPERIMENT/outputs/variant_c_linear_proj_residual_bn/ablation_recall1_barchart.png), [`tuning_analysis.png`](./TUNE_EXPERIMENT/outputs/variant_c_linear_proj_residual_bn/tuning/tuning_analysis.png), [`ablation_tuned_comparison.png`](./TUNE_EXPERIMENT/outputs/variant_c_linear_proj_residual_bn/tuning/ablation_tuned_comparison.png) |

Eksekusi berurutan dari root repository (**A -> B -> C**, karena Varian C mengagregasi output A dan B):

```bash
uv sync
uv run jupyter nbconvert --to notebook --execute --inplace M2/03_Eksperimen_Penyejajaran_Fusi/TUNE_EXPERIMENT/variant_a_linear_projection.ipynb
uv run jupyter nbconvert --to notebook --execute --inplace M2/03_Eksperimen_Penyejajaran_Fusi/TUNE_EXPERIMENT/variant_b_residual_bottleneck.ipynb
uv run jupyter nbconvert --to notebook --execute --inplace M2/03_Eksperimen_Penyejajaran_Fusi/TUNE_EXPERIMENT/variant_c_linear_proj_residual_bn.ipynb
```
