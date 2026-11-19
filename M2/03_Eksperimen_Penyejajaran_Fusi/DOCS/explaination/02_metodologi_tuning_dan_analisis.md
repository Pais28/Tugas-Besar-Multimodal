# Metodologi Tuning Non-Arsitektural dan Analisis Empiris

Dokumen ini menjelaskan dasar ilmiah metode tuning 3 tahap (*Sobol 6D + Bayesian Optimization GP-EI + Local Fine Grid*), *metric-aligned early stopping*, dan analisis atas 182 trial CV (`60 + 61 + 61`) di [`M2/03_Eksperimen_Penyejajaran_Fusi`](../../).

---

## 1. Mengapa 3-Stage Hybrid Tuning + Metric-Aligned Early Stopping?

1. **Menghilangkan *Surrogate-Metric Mismatch***
   - Symmetric InfoNCE mengukur kalibrasi probabilitas softmax (*log-likelihood*) pada mini-batch, sedangkan evaluasi retrieval menilai urutan peringkat (`Recall@1`, `mAP@10`) pada seluruh galeri.
   - Menggunakan *early stopping* berbasis skor ranking komposit langsung pada `val_fold`:
     $$S_{\text{stop}} = 0.5 \cdot \text{Recall@1}_{\text{ID}} + 0.5 \cdot \text{mAP@10}_{\text{ID}}$$
     memastikan bobot berhenti tepat saat kualitas ranking mencapai puncak (bukan saat *val_loss* mulai naik karena *logit sharpness*).
2. **Keunggulan Arsitektur Pencarian 3 Tahap**:
   - **Stage 1 — Global Exploration (`1 Anchor + 32 titik Sobol 6D`, `seed=42`)**: Menyapu ruang 6 dimensi secara *low-discrepancy* agar interaksi multivariat `(learning_rate, temperature, batch_size)` terpetakan merata.
   - **Stage 2 — Adaptive Bayesian Optimization (`GP-EI`, 12 iterasi)**: Melatih `GaussianProcessRegressor` dengan kernel Matérn 5/2 + `WhiteKernel` di atas hasil observasi, lalu memilih kandidat dari pool 2,048 titik Sobol yang memaksimalkan *Expected Improvement*:
     $$\text{EI}(x) = (\mu(x) - f^+ - \xi)\Phi(Z) + \sigma(x)\phi(Z), \qquad Z = \frac{\mu(x) - f^+ - \xi}{\sigma(x)}$$
     Tahap ini memusatkan pencarian secara adaptif pada lembah sempit $(\tau, \text{lr})$.
   - **Stage 3 — Local Fine Grid Confirmation (`15–16` trial unik)**: Menguji seluruh variasi `prompt_mode`, `warmup_epochs`, `batch_size`, `weight_decay` tetangga, serta grid halus `3x3` `learning_rate x temperature` ($\pm 0.004$, hingga batas $0.012$) di sekitar pemenang GP-EI.
3. **Final Refit Zero-Leakage (Protokol A)**:
   - Model final dilatih pada 100% `train.csv` tepat selama `cv_median_best_epoch` (median lebih tahan terhadap outlier epoch antar fold dibanding rata-rata), tanpa menyentuh `val.csv`.

---

## 2. Ruang Pencarian Non-Arsitektural

| Hyperparameter | Rentang Eksplorasi | Perubahan Arsitektur? | Alasan Ilmiah |
|---|---|---|---|
| `prompt_mode` | `none`, `pe5_baseline`, `pe_cultural` | Tidak (representasi teks) | Membandingkan caption asli, 5 template baseline, dan template budaya kondisional |
| `learning_rate` | Log-uniform $[5\cdot 10^{-5}, 5\cdot 10^{-3}]$ | Tidak | Menyesuaikan ukuran langkah dengan magnitudo gradien InfoNCE ($\propto 1/\tau$) |
| `weight_decay` | $\{0, 10^{-5}, 10^{-4}, 3\cdot 10^{-4}, 10^{-3}, 3\cdot 10^{-3}, 10^{-2}\}$ | Tidak | Mengatur keseimbangan regularisasi vs drift dari inisialisasi identitas |
| `temperature` ($\tau$) | $[0.015, 0.120]$ (Stage 3 hingga $0.012$) | Tidak (parameter loss) | Mengatur ketajaman penalti kontrasif pada *hard negatives* |
| `batch_size` | $\{32, 64, 128, 256\}$ | Tidak | Menyeimbangkan jumlah *in-batch negatives* ($B-1$) dan frekuensi pembaruan per epoch |
| `warmup_epochs` | $\{0, 5\}$ (max epoch = `100`, patience = `15`) | Tidak | Menstabilkan pembaruan gradien awal pada temperatur tajam |

---

## 3. Temuan Empiris dari 182 Trial CV (`60 + 61 + 61`)

### A. Progresi Monoton Antar Tahap (5-Fold CV `train.csv`)

| Varian | Stage 1 Anchor | Stage 1 Sobol (Max) | Stage 2 GP-EI (Max) | Stage 3 Local Grid (Max) | Total Peningkatan |
|---|---:|---:|---:|---:|---:|
| Varian A (`60` trial) | `0.2473` | `0.2618` | `0.2654` | **`0.2657`** | `+1.84 pp` |
| Varian B (`61` trial) | `0.2191` | `0.2408` | `0.2430` | **`0.2440`** | `+2.49 pp` |
| Varian C (`61` trial) | `0.2350` | `0.2616` | `0.2642` | **`0.2645`** | `+2.95 pp` |

### B. Korelasi Hyperparameter terhadap Skor CV (Spearman $\rho$)

| Hyperparameter | Varian A ($\rho$) | Varian B ($\rho$) | Varian C ($\rho$) | Interpretasi |
|---|---:|---:|---:|---|
| `temperature` | **`-0.8126`** | **`-0.7928`** | **`-0.8203`** | Faktor paling dominan di semua varian; temperatur tajam (`0.016–0.030`) konsisten unggul |
| `learning_rate` | `-0.1921` | `+0.0574` | `-0.3497` | Pada A & C dengan $\tau=0.016$, LR optimal terkonsentrasi di $\approx 2.1\text{–}2.5\times 10^{-4}$ |
| `weight_decay` | `-0.3749` | `+0.3673` | `+0.0386` | A menyukai WD kecil (`0.0`) agar tidak menarik $W$ menjauh dari $I_{512}$; B terbantu `3e-3` |
| `batch_size` | `+0.1739` | **`+0.5756`** | `+0.0334` | B sangat menyukai batch besar (`256`, lebih banyak *negatives*); A di `128`, C di `64` |
| `warmup_epochs` | `-0.1359` | `-0.2567` | `+0.2734` | Warmup 5 epoch membantu stabilitas awal A & C pada temperatur tajam `0.016` |

### C. Performa Berdasarkan `prompt_mode` di 5-Fold CV

| Varian | Mode `none` (Mean / Max) | Mode `pe5_baseline` (Mean / Max) | Mode `pe_cultural` (Mean / Max) | Pemenang |
|---|---:|---:|---:|---|
| Varian A | `0.2525 / 0.2657` | `0.2482 / 0.2657` | `0.2404 / 0.2623` | `none` |
| Varian B | `0.2125 / 0.2408` | `0.2297 / 0.2430` | `0.2185 / 0.2440` | `pe_cultural` |
| Varian C | `0.2427 / 0.2606` | `0.2548 / 0.2645` | `0.2388 / 0.2630` | `pe5_baseline` |

---

## 4. Keselarasan Hasil CV (`train.csv`) vs Held-Out (`val.csv`)

1. **Varian C Melonjak di Seluruh Metrik**: pada `val.csv`, `image_to_text_id` R@1 naik `+4.36 pp` (`0.2727 -> 0.3164`), `text_id_to_image` R@1 naik `+5.94 pp` (`0.2533 -> 0.3127`), dan `text_id_to_image` Recall@10 mencapai **`0.7273`** (tertinggi di antara semua varian).
2. **Varian A Mencapai Gap T2I di Bawah 5 pp**: dengan `prompt_mode=none` dan $\tau=0.016$, Varian A Tuned mencapai `text_id_to_image` R@1 = **`0.3285`** (gap **`4.97 pp`**), `mAP@10` = **`0.4487`**, serta `image_to_text_id` Recall@10 = **`0.7345`** (tertinggi di antara semua varian).
3. **Trade-Off `image_to_text_id` R@1 pada `val.csv` untuk A & B**: model untuned memilih titik *early stopping* langsung menggunakan `val_loss` pada `val.csv` (`275` sampel), sedangkan model tuned dilatih dengan Protokol A tanpa menyentuh `val.csv`. Akibatnya, sementara seluruh metrik CV (`2,072` sampel) serta `text_id_to_image` R@1 dan `Recall@5`/`Recall@10` pada `val.csv` meningkat di semua varian, `image_to_text_id` R@1 pada `val.csv` untuk A dan B sedikit lebih rendah dibanding versi untuned.
