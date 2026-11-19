# Metodologi Tuning Non-Arsitektural dan Analisis Empiris

Dokumen ini menjelaskan dasar pemilihan metode tuning, rancangan ruang pencarian, dan analisis atas hasil yang diperoleh di [`M2/03_Eksperimen_Penyejajaran_Fusi`](../).

---

## 1. Mengapa Metode Two-Stage Search (Sobol 6D + Local Fine Grid)?

1. **Karakteristik Masalah**:
   - Ruang hyperparameter memiliki **6 dimensi campuran** (kategorikal: `prompt_mode`; diskrit: `batch_size`, `warmup_epochs`; kontinu/log-skala: `learning_rate`, `weight_decay`, `temperature`).
   - Karena embedding sudah pre-cached dalam RAM (`2,072 x 512`), 1 evaluasi 5-Fold CV lengkap hanya memakan waktu ~6–10 detik di CPU.
2. **Keunggulan Two-Stage Search**:
   - **Stage 1 (1 Anchor + 32 titik `scipy.stats.qmc.Sobol` 6D, `seed=42`)**: Menyapu ruang 6 dimensi secara *low-discrepancy* (lebih merata dibanding random search biasa) sehingga interaksi multivariat seperti pasangan `(learning_rate, temperature, batch_size)` langsung terpetakan. Titik anchor `02_*` selalu ikut diuji agar peningkatan terukur langsung terhadap baseline.
   - **Stage 2 (Local Fine Grid Refinement, hingga ~18 trial unik)**: Mengambil kandidat terbaik Stage 1 lalu menguji seluruh variasi `prompt_mode`, `warmup_epochs` (`0` vs `5`), `batch_size` (`64/128/256/512`), `weight_decay` tetangga, dan grid `3x3` `learning_rate x temperature` di sekitar pemenang (plus cek sekitar runner-up Stage 1).
   - **Deterministik & Terdata**: Seluruh 51 trial disimpan lengkap ke `tuning_trials.csv` untuk audit dan reproduksi penuh.

---

## 2. Ruang Pencarian & Batasan Non-Arsitektural

| Hyperparameter | Rentang Stage 1 | Perubahan Arsitektur? | Alasan Ilmiah |
|---|---|---|---|
| `prompt_mode` | `none`, `pe5_baseline`, `pe_cultural` | Tidak (representasi teks) | Menguji apakah penghindaran prefiks ganda dan jangkar budaya membantu proyeksi teks ID |
| `learning_rate` | Log-uniform $[10^{-4}, 10^{-2}]$ | Tidak | Mengatasi underfitting Varian C (`1e-4`) dan menyesuaikan skala gradien saat $\tau$ berubah |
| `weight_decay` | $\{0, 10^{-4}, 3\cdot 10^{-4}, 10^{-3}, 3\cdot 10^{-3}, 10^{-2}, 3\cdot 10^{-2}, 10^{-1}\}$ | Tidak | Mengontrol overfitting pada matriks proyeksi 262K–328K parameter di 1,658 sampel/fold |
| `temperature` | $[0.03, 0.15]$ (Stage 2 hingga $0.025$) | Tidak (parameter loss) | Mengatur ketajaman distribusi InfoNCE terhadap jarak cosine CLIP |
| `batch_size` | $\{64, 128, 256, 512\}$ | Tidak | Menentukan jumlah *in-batch negatives* ($B-1$) dan frekuensi pembaruan bobot per epoch |
| `warmup_epochs` | $\{0, 5\}$ (max epoch = `100`, patience = `15`) | Tidak | Menstabilkan pembaruan awal dan memastikan Varian B/C benar-benar konvergen |

---

## 3. Temuan Empiris dari 153 Trial CV (`51 x 3 Varian`)

### A. Korelasi Hyperparameter terhadap Skor CV (Spearman $\rho$)

Dihitung langsung dari file `tuning_trials.csv` masing-masing varian:

| Hyperparameter | Varian A ($\rho$) | Varian B ($\rho$) | Varian C ($\rho$) | Interpretasi |
|---|---:|---:|---:|---|
| `temperature` | **`-0.9063`** | **`-0.9349`** | **`-0.9129`** | Faktor paling dominan; temperatur lebih kecil (`0.025–0.030`) konsisten menaikkan skor CV |
| `learning_rate` | `-0.6117` | `-0.0889` | `-0.6460` | Untuk A & C, LR terlalu besar saat $\tau$ kecil menyebabkan overshoot |
| `weight_decay` | `-0.3574` | `-0.2243` | `-0.3712` | Penalti $L_2$ terlalu besar (`>= 1e-2`) menghambat alignment dari inisialisasi identitas |
| `batch_size` | `-0.4009` | `+0.0678` | `-0.2726` | Batch `64` memberi lebih banyak langkah gradien/epoch untuk `A` & `C` |
| `warmup_epochs` | `-0.3222` | `+0.2728` | `-0.3759` | Warmup 5 epoch membantu `B` (bottleneck 64D), tetapi tidak diperlukan `A` & `C` |

### B. Performa Berdasarkan `prompt_mode` di 5-Fold CV

| Varian | Mode `none` (Mean / Max) | Mode `pe5_baseline` (Mean / Max) | Mode `pe_cultural` (Mean / Max) | Pemenang |
|---|---:|---:|---:|---|
| Varian A | `0.2288 / 0.2486` | `0.2399 / 0.2570` | `0.2234 / 0.2493` | `pe5_baseline` |
| Varian B | `0.1938 / 0.2254` | `0.2028 / 0.2285` | `0.2100 / 0.2336` | `pe_cultural` |
| Varian C | `0.2281 / 0.2495` | `0.2399 / 0.2558` | `0.2214 / 0.2502` | `pe5_baseline` |

Temuan penting: ketika model hanya memiliki 66,113 parameter (`Varian B`), representasi input yang lebih bersih (`pe_cultural`) memberi keuntungan nyata (`+0.51 pp` di CV dibanding `pe5_baseline`). Sebaliknya, pada model dengan lapisan linear penuh `512 x 512` (`Varian A` dan `C`), proyeksi linear mampu menyerap variasi 5 template `pe5_baseline` secara efektif.

---

## 4. Keselarasan Hasil CV (`train.csv`) vs Held-Out (`val.csv`)

1. **Mengapa Varian C Naik Drastis setelah Tuning?**
   - Pada `02_*`, Varian C disetel `lr=1e-4` dan `epochs=50`, sehingga gagal konvergen (`alpha` hanya `0.5071`). Di CV dengan batas `100` epoch pun anchor Varian C masih mentok di `cv_mean_best_epoch = 100.0` (`R@1 = 0.2341`).
   - Dengan `T=0.03`, `lr=1.7e-4`, dan `bs=64`, gradien efektif meningkat dan Varian C konvergen di ~29 epoch (`alpha` akhir `0.5198`), menaikkan hasil `val.csv` dari `0.2727/0.2533` menjadi **`0.3127/0.3127`** (Recall@10 tertinggi di antara seluruh varian: `0.7333` dan `0.7321`).

2. **Mengapa `image_to_text_id` R@1 di `val.csv` untuk A dan B Untuned Lebih Tinggi daripada Tuned?**
   - Pada pipeline `02_*` (bagian untuned), *early stopping* dilakukan menggunakan `val_loss` pada `val.csv` secara langsung, sehingga pemilihan checkpoint sedikit teroptimasi untuk 275 sampel `val.csv`.
   - Sebaliknya, model tuned (`03_*`) menggunakan **Protokol A (zero-leakage)**: seluruh tuning dan jumlah epoch (`29` untuk A/C, `33` untuk B) ditentukan 100% dari 5-Fold CV `train.csv` tanpa menyentuh `val.csv`.
   - Meski tidak menyentuh `val.csv`, versi tuned tetap menghasilkan:
     - **Arah utama `text_id_to_image` R@1 naik di seluruh varian**: A (`0.2812 -> 0.3273`, gap `9.70 -> 5.09 pp`), B (`0.2594 -> 0.2752`, gap `11.88 -> 10.30 pp`), C (`0.2533 -> 0.3127`, gap `12.48 -> 6.54 pp`).
     - **`Recall@5` dan `Recall@10` naik pada kedua arah di seluruh varian** (baik A, B, maupun C).
     - Pada 5-Fold CV (`2,072` sampel, 8x lebih besar dari `val.csv`), **kedua arah (`I2T` dan `T2I`)** meningkat konsisten di semua varian.
