# M2 / 03 - Eksperimen Penyejajaran dan Fusi

Folder ini berisi eksperimen penyelarasan ruang embedding teks Bahasa Indonesia ke ruang embedding gambar CLIP pada dataset SEA-VL untuk tiga varian adapter ringan di atas encoder beku M1, dilengkapi dengan **optimasi hyperparameter non-arsitektural berbasis Cross-Validation (zero-leakage)**.

---

## 1. Ruang Lingkup Eksperimen

1. **Tiga Varian Arsitektur Adapter (Encoder M1 Dibekukan)**
   - [`variant_a_linear_projection.ipynb`](./variant_a_linear_projection.ipynb) — **Varian A (`LinearProjectionHead`)**: `Linear(512, 512, bias=True) + L2Norm` (**262,656** parameter dilatih).
   - [`variant_b_residual_bottleneck.ipynb`](./variant_b_residual_bottleneck.ipynb) — **Varian B (`ResidualBottleneckAdapter`)**: `Down(512->64) -> GELU -> Up(64->512)` dengan gating `alpha = sigmoid(alpha_logit)` (`bottleneck_dim=64`, `alpha_init=0.5`) + residual `(1 - alpha) * x` + `L2Norm` (**66,113** parameter dilatih).
   - [`variant_c_linear_proj_residual_bn.ipynb`](./variant_c_linear_proj_residual_bn.ipynb) — **Varian C (`CombinedAdapter`)**: `LinearProjectionHead -> ResidualBottleneckAdapter` (**328,769** parameter dilatih).

2. **Protokol Eksperimen & Validasi Data**
   - Seluruh varian dievaluasi menggunakan konfigurasi baseline [`02_Baseline_dan_Pipeline`](../02_Baseline_dan_Pipeline) sekaligus konfigurasi hasil tuning pada tiga seed (`[42, 123, 7]`).
   - Resolusi dataset otomatis memprioritaskan `M2/01_Data_dan_Etika_Data/` jika tersedia (atau `M1/02_Baseline_dan_Pipeline/bundle-mahasiswa/` sebagai fallback), dengan validasi cache embedding berbasis SHA-256.
   - Pencarian hyperparameter dilakukan murni pada **Stratified 5-Fold Cross-Validation di `train.csv` (2,072 sampel)** sehingga `val.csv` (275 sampel) tetap *held-out* selama tuning maupun penentuan jumlah epoch.
   - Metode pencarian dua tahap (`Sobol 6D` + `Local Fine Grid`, 51 trial per varian) menguji parameter non-arsitektural: `prompt_mode` (`none`, `pe5_baseline`, `pe_cultural`), `learning_rate`, `weight_decay`, `temperature`, `batch_size`, dan `warmup_epochs`.

---

## 2. Dokumentasi Pendalaman (`explaination/`)

Penjelasan rinci mengenai alur sistem, landasan teori, dan formula matematis tersedia di folder [`explaination/`](./explaination):
1. [`explaination/00_alur_pipeline.md`](./explaination/00_alur_pipeline.md) — Alur eksperimen end-to-end, validasi cache SHA-256, dan protokol anti-leakage.
2. [`explaination/01_arsitektur_dan_formula.md`](./explaination/01_arsitektur_dan_formula.md) — Formulasi matematis ketiga varian adapter, weighted/conditional prompt ensemble, Symmetric InfoNCE, dan metrik retrieval.
3. [`explaination/02_metodologi_tuning_dan_analisis.md`](./explaination/02_metodologi_tuning_dan_analisis.md) — Landasan pemilihan Two-Stage Sobol + Local Grid, analisis korelasi empiris hyperparameter, dan interpretasi hasil CV vs held-out `val.csv`.

---

## 3. Perbandingan Konfigurasi & Hasil Lengkap

### A. Hasil 5-Fold Cross-Validation (`train.csv`, 51 Trial per Varian)

| Varian | Setting | Prompt Mode | LR | WD | Temp ($\tau$) | Batch | Warmup | Epoch | CV Mean ID R@1 | CV Mean ID mAP@10 | Rincian Trial |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Varian A | Anchor (Untuned) | `pe5_baseline` | `1.00e-3` | `1e-4` | `0.070` | `256` | `0` | `20.8` | `0.2391 +/- 0.0200` | `0.3502` | [`tuning_trials.csv`](./outputs/variant_a_linear_projection/tuning/tuning_trials.csv) |
| Varian A | **Best CV (#47)** | `pe5_baseline` | `2.55e-4` | `1e-4` | `0.030` | `64` | `0` | `28.6` | **`0.2570 +/- 0.0149`** | **`0.3691`** | [`tuning_best_config.json`](./outputs/variant_a_linear_projection/tuning/tuning_best_config.json) |
| Varian B | Anchor (Untuned) | `pe5_baseline` | `1.00e-3` | `1e-4` | `0.070` | `256` | `0` | `62.2` | `0.2119 +/- 0.0178` | `0.3193` | [`tuning_trials.csv`](./outputs/variant_b_residual_bottleneck/tuning/tuning_trials.csv) |
| Varian B | **Best CV (#42)** | `pe_cultural` | `9.10e-4` | `3e-4` | `0.025` | `256` | `5` | `32.6` | **`0.2336 +/- 0.0256`** | **`0.3405`** | [`tuning_best_config.json`](./outputs/variant_b_residual_bottleneck/tuning/tuning_best_config.json) |
| Varian C | Anchor (Untuned) | `pe5_baseline` | `1.00e-4` | `1e-4` | `0.070` | `256` | `0` | `100.0` | `0.2341 +/- 0.0218` | `0.3407` | [`tuning_trials.csv`](./outputs/variant_c_linear_proj_residual_bn/tuning/tuning_trials.csv) |
| Varian C | **Best CV (#45)** | `pe5_baseline` | `1.70e-4` | `1e-4` | `0.030` | `64` | `0` | `28.6` | **`0.2558 +/- 0.0166`** | **`0.3674`** | [`tuning_best_config.json`](./outputs/variant_c_linear_proj_residual_bn/tuning/tuning_best_config.json) |

Pada 5-Fold CV (`train.csv`), seluruh varian mengalami peningkatan konsisten di kedua arah (`image_to_text_id` dan `text_id_to_image`) sebesar **+1.79 pp hingga +2.17 pp** pada `Recall@1` dan **+1.89 pp hingga +2.68 pp** pada `mAP@10`.

---

### B. Hasil Evaluasi Held-Out `val.csv` (275 Sampel, Mean +/- Std atas 3 Seed `[42, 123, 7]`)

Sumber data: [`ablation_study_tuned.csv`](./outputs/variant_c_linear_proj_residual_bn/tuning/ablation_study_tuned.csv) dan [`language_gap_analysis_tuned.csv`](./outputs/variant_c_linear_proj_residual_bn/tuning/language_gap_analysis_tuned.csv).

#### 1. Arah `image_to_text_id`

| Varian | Recall@1 | Recall@5 | Recall@10 | mAP@10 | Gap vs EN (pp) |
|---|---:|---:|---:|---:|---:|
| Baseline M1 (`No PE`) | `0.214545` | `0.378182` | `0.505455` | `0.293206` | `22.909` |
| Baseline M1 (`PE5`) | `0.214545` | `0.407273` | `0.509091` | `0.299599` | `22.909` |
| A: Linear (Untuned) | **`0.334545 +/- 0.003636`** | `0.613333` | `0.721212` | **`0.455181 +/- 0.002260`** | **`10.909`** |
| A: Linear (Tuned) | `0.311515 +/- 0.008398` | **`0.630303`** | `0.724848` | `0.441141 +/- 0.003988` | `13.212` |
| B: ResBN (Untuned) | `0.310303 +/- 0.002099` | `0.580606` | `0.703030` | `0.423950 +/- 0.002577` | `13.333` |
| B: ResBN (Tuned) | `0.288485 +/- 0.002099` | `0.595152` | `0.710303` | `0.415051 +/- 0.003932` | `15.515` |
| C: Combined (Untuned) | `0.272727 +/- 0.003636` | `0.543030` | `0.660606` | `0.386126 +/- 0.001783` | `17.091` |
| C: Combined (Tuned) | `0.312727 +/- 0.012597` | `0.616970` | **`0.733333`** | `0.443487 +/- 0.007716` | `13.091` |

#### 2. Arah `text_id_to_image` (Query Teks Indonesia -> Gambar)

| Varian | Recall@1 | Recall@5 | Recall@10 | mAP@10 | Gap vs EN (pp) |
|---|---:|---:|---:|---:|---:|
| Baseline M1 (`No PE`) | `0.196364` | `0.414545` | `0.501818` | `0.283051` | `18.182` |
| Baseline M1 (`PE5`) | `0.189091` | `0.407273` | `0.512727` | `0.280857` | `18.909` |
| A: Linear (Untuned) | `0.281212 +/- 0.004199` | `0.592727` | `0.710303` | `0.417502 +/- 0.002578` | `9.697` |
| A: Linear (Tuned) | **`0.327273 +/- 0.000000`** | **`0.620606`** | `0.713939` | **`0.447591 +/- 0.001466`** | **`5.091`** |
| B: ResBN (Untuned) | `0.259394 +/- 0.007570` | `0.549091` | `0.671515` | `0.379418 +/- 0.007596` | `11.879` |
| B: ResBN (Tuned) | `0.275152 +/- 0.011109` | `0.576970` | `0.718788` | `0.405380 +/- 0.006875` | `10.303` |
| C: Combined (Untuned) | `0.253333 +/- 0.005555` | `0.513939` | `0.669091` | `0.366986 +/- 0.002904` | `12.485` |
| C: Combined (Tuned) | `0.312727 +/- 0.003636` | `0.600000` | **`0.732121`** | `0.432868 +/- 0.000654` | `6.545` |

*(Sebagai referensi pembanding, arah Bahasa Inggris frozen tetap `image_to_text_en` R@1 = `0.443636`, mAP@10 = `0.557912` dan `text_en_to_image` R@1 = `0.378182`, mAP@10 = `0.505645`.)*

---

## 4. Analisis Mekanisme Peningkatan dari Tuning

1. **Temperatur InfoNCE ($\tau$) sebagai Penggerak Utama (`Spearman r = -0.91 s.d. -0.93`)**
   - Dari seluruh 51 trial per varian, korelasi Spearman antara `temperature` dan `cv_mean_id_R@1` tercatat **`-0.9063`** (Varian A), **`-0.9349`** (Varian B), dan **`-0.9129`** (Varian C).
   - Karena embedding CLIP sudah dinormalisasi $L_2$, rentang cosine similarity pasangan positif vs *hard negatives* relatif sempit. Temperatur default `0.07` menghasilkan distribusi softmax yang landai; menurunkannya ke `0.025–0.030` mempertajam penalti kontrasif pada *hard negatives*.

2. **Sinergi `learning_rate` + `batch_size = 64` + $\tau = 0.03$**
   - Gradien Symmetric InfoNCE berbanding terbalik dengan $\tau$. Ketika $\tau$ diturunkan ke `0.03`, `learning_rate` optimal bergeser ke `1.7e-4` – `2.55e-4` dan berpasangan dengan `batch_size = 64` (lebih banyak langkah pembaruan per epoch), menghasilkan konvergensi stabil pada ~29 epoch.

3. **Mengatasi Underfitting pada Varian C**
   - Konfigurasi awal Varian C (`lr=1e-4, T=0.07, bs=256, epochs=50`) berhenti sebelum konvergen (`alpha` hanya bergeser dari `0.500` ke `0.507`).
   - Setelah tuning, Varian C meningkat di seluruh metrik pada `val.csv`: I2T R@1 **+4.00 pp** (`0.2727 -> 0.3127`), T2I R@1 **+5.94 pp** (`0.2533 -> 0.3127`), Recall@5 **+7.39 / +8.61 pp**, Recall@10 **+7.27 / +6.30 pp** (tertinggi di antara seluruh varian: `0.7333` & `0.7321`), serta language gap T2I menyempit dari `12.49 pp` menjadi **`6.54 pp`**.

4. **Peran Prompt Ensemble sesuai Kapasitas Model**
   - Model berkapasitas besar (`A` dan `C`) mencapai CV terbaik dengan `pe5_baseline`, sedangkan Varian B (`66,113` parameter) mendapat manfaat terbesar dari `pe_cultural` (`cv_mean_id_R@1 = 0.2336` vs `0.2285` pada `pe5_baseline`) karena pembersihan prefiks ganda dan jangkar konteks budaya mengurangi beban representasi pada bottleneck `64D`.

5. **Interpretasi Trade-Off pada Held-Out `val.csv`**
   - Pada `val.csv` (`275` sampel), Varian A dan B versi tuned mengalami peningkatan kuat pada `text_id_to_image` R@1 (`A`: `0.2812 -> 0.3273`, gap turun hampir setengah ke `5.09 pp`; `B`: `0.2594 -> 0.2752`) serta `Recall@5` dan `Recall@10` di kedua arah, namun `image_to_text_id` R@1 turun tipis (`A`: `0.3345 -> 0.3115`; `B`: `0.3103 -> 0.2885`).
   - Hal ini terjadi karena model untuned memilih titik *early stopping* langsung menggunakan `val_loss` pada `val.csv`, sedangkan model tuned dipilih dan dihentikan 100% dari 5-Fold CV `train.csv` tanpa menyentuh `val.csv` sama sekali. Pada 5-Fold CV (`2,072` sampel), kedua arah (`I2T` dan `T2I`) meningkat seragam di seluruh varian.

---

## 5. Kesimpulan

1. **Penyelarasan ruang embedding dengan adapter ringan efektif menekan language gap**: seluruh varian berhasil mengangkat `Recall@1` retrieval Bahasa Indonesia dari baseline M1 (`0.1891–0.2145`, gap `18.18–22.91 pp`) menjadi hingga **`0.3273`** pada arah `text_id_to_image` (Varian A Tuned, gap **`5.09 pp`**) dan **`0.3127`** pada kedua arah (Varian C Tuned, `Recall@10` tertinggi **`0.7333 / 0.7321`**).
2. **Hyperparameter non-arsitektural menentukan tercapai atau tidaknya kapasitas arsitektur**: penyetelan temperatur InfoNCE ($\tau \approx 0.025\text{–}0.030$), `learning_rate`, `batch_size`, dan `prompt_mode` melalui 5-Fold CV menghasilkan peningkatan konsisten di seluruh varian pada CV (`+1.79` hingga `+2.17 pp` R@1) sekaligus membuktikan bahwa performa rendah Varian C sebelumnya disebabkan oleh *underfitting* `lr=1e-4`, bukan kelemahan arsitektur.
3. **Varian A tetap menjadi pilihan paling efisien untuk `Recall@1` (`262K` parameter), sementara Varian C unggul pada `Recall@10` (`328K` parameter)**: selisih `Recall@1` antara Varian A Tuned (`0.3115 / 0.3273`) dan Varian C Tuned (`0.3127 / 0.3127`) relatif berdekatan dalam rentang variasi antar-seed, sehingga proyeksi linear sederhana sudah sangat kompetitif pada skala dataset SEA-VL saat ini.

---

## 6. Indeks Artefak & Cara Menjalankan

| Varian | Output Baseline | Output Tuning | Grafik |
|---|---|---|---|
| **Varian A** | [`metrics_all_seeds.csv`](./outputs/variant_a_linear_projection/metrics_all_seeds.csv), [`metrics_summary.csv`](./outputs/variant_a_linear_projection/metrics_summary.csv), [`language_gap_analysis.csv`](./outputs/variant_a_linear_projection/language_gap_analysis.csv), [`run_metadata.json`](./outputs/variant_a_linear_projection/run_metadata.json) | [`tuning_trials.csv`](./outputs/variant_a_linear_projection/tuning/tuning_trials.csv), [`tuning_best_config.json`](./outputs/variant_a_linear_projection/tuning/tuning_best_config.json), [`tuned_metrics_all_seeds.csv`](./outputs/variant_a_linear_projection/tuning/tuned_metrics_all_seeds.csv), [`tuned_language_gap_analysis.csv`](./outputs/variant_a_linear_projection/tuning/tuned_language_gap_analysis.csv) | [`loss_curves.png`](./outputs/variant_a_linear_projection/loss_curves.png), [`tuning_analysis.png`](./outputs/variant_a_linear_projection/tuning/tuning_analysis.png) |
| **Varian B** | [`metrics_all_seeds.csv`](./outputs/variant_b_residual_bottleneck/metrics_all_seeds.csv), [`metrics_summary.csv`](./outputs/variant_b_residual_bottleneck/metrics_summary.csv), [`language_gap_analysis.csv`](./outputs/variant_b_residual_bottleneck/language_gap_analysis.csv), [`run_metadata.json`](./outputs/variant_b_residual_bottleneck/run_metadata.json) | [`tuning_trials.csv`](./outputs/variant_b_residual_bottleneck/tuning/tuning_trials.csv), [`tuning_best_config.json`](./outputs/variant_b_residual_bottleneck/tuning/tuning_best_config.json), [`tuned_metrics_all_seeds.csv`](./outputs/variant_b_residual_bottleneck/tuning/tuned_metrics_all_seeds.csv), [`tuned_language_gap_analysis.csv`](./outputs/variant_b_residual_bottleneck/tuning/tuned_language_gap_analysis.csv) | [`training_dynamics.png`](./outputs/variant_b_residual_bottleneck/training_dynamics.png), [`tuning_analysis.png`](./outputs/variant_b_residual_bottleneck/tuning/tuning_analysis.png) |
| **Varian C** | [`metrics_all_seeds.csv`](./outputs/variant_c_linear_proj_residual_bn/metrics_all_seeds.csv), [`ablation_study.csv`](./outputs/variant_c_linear_proj_residual_bn/ablation_study.csv), [`language_gap_analysis.csv`](./outputs/variant_c_linear_proj_residual_bn/language_gap_analysis.csv), [`run_metadata.json`](./outputs/variant_c_linear_proj_residual_bn/run_metadata.json) | [`tuning_trials.csv`](./outputs/variant_c_linear_proj_residual_bn/tuning/tuning_trials.csv), [`ablation_study_tuned.csv`](./outputs/variant_c_linear_proj_residual_bn/tuning/ablation_study_tuned.csv), [`language_gap_analysis_tuned.csv`](./outputs/variant_c_linear_proj_residual_bn/tuning/language_gap_analysis_tuned.csv), [`tuning_best_config.json`](./outputs/variant_c_linear_proj_residual_bn/tuning/tuning_best_config.json) | [`ablation_recall1_barchart.png`](./outputs/variant_c_linear_proj_residual_bn/ablation_recall1_barchart.png), [`tuning_analysis.png`](./outputs/variant_c_linear_proj_residual_bn/tuning/tuning_analysis.png), [`ablation_tuned_comparison.png`](./outputs/variant_c_linear_proj_residual_bn/tuning/ablation_tuned_comparison.png) |

Eksekusi berurutan dari root repository (**A -> B -> C**, karena Varian C mengagregasi output A dan B):

```bash
uv sync
uv run jupyter nbconvert --to notebook --execute --inplace M2/03_Eksperimen_Penyejajaran_Fusi/variant_a_linear_projection.ipynb
uv run jupyter nbconvert --to notebook --execute --inplace M2/03_Eksperimen_Penyejajaran_Fusi/variant_b_residual_bottleneck.ipynb
uv run jupyter nbconvert --to notebook --execute --inplace M2/03_Eksperimen_Penyejajaran_Fusi/variant_c_linear_proj_residual_bn.ipynb
```
