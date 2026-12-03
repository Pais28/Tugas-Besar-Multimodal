# Perbandingan M2 dan M3: konfigurasi terbaik, split, dan test

Tanggal eksekusi: 2026-12-03 (Asia/Jakarta).

## Ringkasan

Selesai: **36 pelatihan terkontrol**, **12 impor checkpoint terbaik**, dan **48 berkas prediksi test**. Setiap berkas berisi top-10 untuk **181 kueri** terhadap **416 gambar**. Metrik test **tidak dapat dihitung** karena ground truth tidak tersedia; ini telah dikonfirmasi pengguna. Tidak ada angka akurasi test yang diperkirakan dari kesamaan prediksi.

Pada default terkontrol, R@1 teks ID → gambar M3 adalah **35.16%**, dibanding **31.75%** untuk M2-A, selisih **+3.41 poin persentase**. M2-A adalah varian M2 dengan skor CV lama tertinggi; M2-B dan M2-C tetap dilaporkan agar seluruh pendekatan tercakup. Perbandingan ini bukan klaim signifikansi statistik atau hasil test privat.

## 1. Protokol perbandingan

| Aspek | Ketentuan |
| --- | --- |
| Pool bersama | Train + val terkurasi M3: 2.275 pasangan unik |
| Default terkontrol | Pembagian lama M3: 2.001 train / 274 val; semua pendekatan dilatih ulang |
| Group split | Kategori utuh; 2.001 train / 274 val |
| Random split | Acak per baris, tanpa stratifikasi; 2.001 train / 274 val |
| Seed pembagian | 42, satu pembagian tetap per skenario |
| Seed pelatihan | 42, 123, 7; model terpisah, tanpa ensemble seed |
| Encoder | CLIP ViT-B/32 + multilingual CLIP, beku dan revisi dipin |
| Seleksi | Hyperparameter dan epoch terbaik lama dibekukan; tidak ada tuning atau early stopping menggunakan val baru/test |
| Galeri validasi | Seluruh 274 pasangan pada split yang sama untuk setiap pendekatan |
| Metrik | R@1/5/10 dan mAP@10; cosine similarity, urutan tie stabil |
| Statistik | Mean ± sample SD antar tiga seed, dalam persen |

Group split menahan **flora/fauna (49), pakaian/tekstil (81), tempat/alam (144)**. Semua kategori tersebut absen dari training group split. Kode mencari kombinasi kategori dengan total tepat 274, lalu memilih salah satu menggunakan seed 42, hanya berdasarkan ukuran kategori. Random split memakai permutasi pool gabungan, bukan melatih pada seluruh pool lalu menguji pada subsetnya. Manifest yang sama digunakan oleh M2-A/B/C dan M3.

Satu gambar memiliki satu pasangan caption berlabel. AP@10 menjadi `1/rank` bila jawaban berada pada top-10, selain itu 0. Caption lain yang masuk akal secara semantik tidak otomatis menjadi relevan dalam label ini. Ukuran dan identitas galeri sama **antarpendekatan dalam suatu split**, sedangkan isi galeri berbeda antarsplit.

**Batas kesetaraan:** arsitektur, prompt, jumlah epoch, dan kebijakan batch tetap mengikuti implementasi terbaik masing-masing. M2 membuang batch akhir yang tidak penuh per epoch; M3 memakai batch akhir. M3 memakai caption EN sebagai teacher ketika training serta model MT saat inferensi; M2 tidak. Ini membandingkan pendekatan lengkap, bukan ablation dengan anggaran optimisasi atau supervisi identik. Cabang EN pada evaluasi adalah kontrol encoder beku dan tidak dimasukkan ke fusi kueri ID.

**Batas pemilihan konfigurasi:** best configuration berasal dari CV lama, yang memakai data yang kemudian dapat masuk val pada resplit. Karena itu, group/random adalah analisis sensitivitas split dengan konfigurasi warisan, bukan estimasi generalisasi OOD yang sepenuhnya bebas paparan pada tahap pemilihan hyperparameter. Default baru juga menggunakan konfigurasi M2 yang dipilih pada data lama sebelum kurasi. Penilaian OOD yang ketat memerlukan tuning ulang hanya di training group melalui nested/group CV; itu bukan eksperimen yang dijalankan di sini.

## 2. Konfigurasi terbaik yang dipakai

| Model | Parameter | LR | Temperature | Weight decay | Batch | Warmup | Epoch | Prompt |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| M2-A Linear | 262,656 | 0.000254 | 0.016 | 0.0 | 128 | 5 | 50 | none |
| M2-B Residual | 66,113 | 0.000746 | 0.03 | 0.003 | 256 | 0 | 45 | pe_cultural |
| M2-C Combined | 328,769 | 0.000214 | 0.016 | 0.001 | 64 | 5 | 23 | pe5_baseline |
| M3 Dual-target + MT | 395,393 | 0.000715 | 0.0571 | 0.01 | 256 | 0 | 15 | ID raw + MT PE3 |

M2-A/B/C memakai InfoNCE simetris. M3 memakai hidden dimension 128, dropout 0,329, ridge alpha 1,47, lambda distillation 0,626, beta cosine 0,044, bobot MT 0,65, dan tanpa centering. Ridge M3 dihitung ulang hanya dari training split masing-masing. Optimizer AdamW, grad clip 1,0, eta-min ratio 0,05 mengikuti notebook asal. M2 memakai gradient accumulation 1.

Skor CV lama rata-rata R@1 dua arah ID: M2-A **26.5689%**, M2-B **24.3962%**, M2-C **26.4474%**. M3 fused CV **32.5099%** memakai dataset terkurasi berbeda, sehingga angka CV M2 dan M3 ini tidak digunakan sebagai tabel perbandingan setara.

Konfigurasi lengkap: [frozen_best_configs.json](../M4/02_Baseline_dan_Pipeline/outputs/frozen_best_configs.json). Definisi kelas dan training M2 diimpor dari notebook asli tanpa menjalankan sel tuning. Loop training M3 mengikuti final-run aslinya.

## 3. Hasil terkontrol: teks ID → gambar

Arah ini sama dengan arah kueri `bundle-test`. Seluruh nilai berikut adalah **validasi berlabel**, bukan test privat.

| Pendekatan | Split | R@1 | R@5 | R@10 | mAP@10 |
| --- | --- | --- | --- | --- | --- |
| M2-A Linear | default | 31.75 ± 0.36 | 61.44 ± 0.21 | 69.95 ± 0.76 | 43.61 ± 0.14 |
| M2-B Residual | default | 26.28 ± 0.36 | 56.33 ± 1.11 | 70.92 ± 0.42 | 39.40 ± 0.17 |
| M2-C Combined | default | 29.32 ± 0.76 | 59.25 ± 0.21 | 71.41 ± 0.21 | 41.79 ± 0.50 |
| M3 Dual-target + MT | default | 35.16 ± 0.84 | 65.21 ± 0.42 | 78.83 ± 0.36 | 48.41 ± 0.31 |
| M2-A Linear | group | 29.93 ± 0.36 | 55.96 ± 0.21 | 68.73 ± 0.42 | 40.77 ± 0.34 |
| M2-B Residual | group | 29.32 ± 0.21 | 55.47 ± 0.97 | 71.05 ± 1.38 | 41.26 ± 0.29 |
| M2-C Combined | group | 30.66 ± 1.26 | 55.72 ± 1.17 | 70.44 ± 0.63 | 41.96 ± 0.64 |
| M3 Dual-target + MT | group | 38.93 ± 0.84 | 69.22 ± 0.42 | 80.66 ± 0.63 | 52.16 ± 0.44 |
| M2-A Linear | random | 34.55 ± 0.21 | 56.81 ± 1.28 | 67.03 ± 0.42 | 43.76 ± 0.05 |
| M2-B Residual | random | 29.56 ± 1.67 | 56.08 ± 2.43 | 68.98 ± 0.36 | 40.99 ± 1.17 |
| M2-C Combined | random | 34.79 ± 0.56 | 56.33 ± 0.42 | 68.73 ± 0.42 | 44.28 ± 0.32 |
| M3 Dual-target + MT | random | 39.54 ± 0.84 | 65.69 ± 0.00 | 76.76 ± 0.84 | 50.53 ± 0.74 |

### Selisih R@1 antarsplit

| Model | Group − default (pp) | Random − default (pp) | Group − random (pp) |
| --- | --- | --- | --- |
| M2-A Linear | -1.82 | +2.80 | -4.62 |
| M2-B Residual | +3.04 | +3.28 | -0.24 |
| M2-C Combined | +1.34 | +5.47 | -4.14 |
| M3 Dual-target + MT | +3.77 | +4.38 | -0.61 |

Selisih antarsplit mencampurkan pengaruh training dan perubahan kategori/tingkat kesulitan galeri. Group split yang skornya lebih tinggi tidak berarti generalisasi secara universal lebih baik. Random split yang skornya lebih tinggi juga tidak otomatis membuktikan kebocoran. Perbandingan M2 versus M3 dalam split yang sama adalah perbandingan langsung yang lebih tepat. SD di atas hanya menggambarkan variasi seed pelatihan, bukan variasi pilihan kategori atau split.

## 4. Hasil terkontrol: gambar → teks ID

| Pendekatan | Split | R@1 | R@5 | R@10 | mAP@10 |
| --- | --- | --- | --- | --- | --- |
| M2-A Linear | default | 30.29 ± 0.63 | 60.58 ± 0.36 | 72.02 ± 0.56 | 43.00 ± 0.19 |
| M2-B Residual | default | 28.59 ± 0.92 | 58.52 ± 0.76 | 69.83 ± 1.47 | 41.06 ± 0.73 |
| M2-C Combined | default | 31.75 ± 0.73 | 58.39 ± 0.00 | 70.19 ± 0.21 | 43.13 ± 0.53 |
| M3 Dual-target + MT | default | 40.15 ± 1.32 | 66.55 ± 1.52 | 78.47 ± 0.36 | 51.39 ± 0.83 |
| M2-A Linear | group | 27.13 ± 0.42 | 53.65 ± 0.63 | 67.03 ± 0.56 | 38.30 ± 0.25 |
| M2-B Residual | group | 26.52 ± 1.47 | 53.28 ± 2.03 | 67.76 ± 0.56 | 38.22 ± 1.21 |
| M2-C Combined | group | 26.64 ± 0.73 | 51.46 ± 0.73 | 68.37 ± 1.17 | 38.14 ± 0.38 |
| M3 Dual-target + MT | group | 40.39 ± 0.21 | 70.80 ± 1.59 | 85.40 ± 1.32 | 53.69 ± 0.51 |
| M2-A Linear | random | 32.00 ± 0.92 | 56.57 ± 0.36 | 66.42 ± 0.00 | 42.03 ± 0.39 |
| M2-B Residual | random | 31.39 ± 0.97 | 56.33 ± 1.38 | 68.61 ± 0.73 | 41.85 ± 0.40 |
| M2-C Combined | random | 31.02 ± 0.63 | 56.57 ± 1.59 | 68.98 ± 0.36 | 42.15 ± 0.29 |
| M3 Dual-target + MT | random | 37.47 ± 0.56 | 68.25 ± 1.09 | 77.74 ± 0.63 | 50.14 ± 0.51 |

## 5. Kontrol bahasa Inggris dan kategori

Cabang Inggris beku memberikan hasil identik antarpendekatan/seed dalam split yang sama. Perubahan hasilnya antarsplit menunjukkan bahwa isi evaluasinya memang berbeda tingkat kesulitan.

| Split | Arah | R@1 | R@5 | R@10 | mAP@10 |
| --- | --- | --- | --- | --- | --- |
| default | Gambar → teks EN | 45.26 | 71.53 | 83.21 | 56.32 |
| default | Teks EN → gambar | 38.69 | 67.88 | 77.37 | 51.23 |
| group | Gambar → teks EN | 50.00 | 82.85 | 91.24 | 63.13 |
| group | Teks EN → gambar | 40.88 | 75.55 | 84.67 | 55.10 |
| random | Gambar → teks EN | 46.72 | 71.90 | 83.58 | 57.96 |
| random | Teks EN → gambar | 40.51 | 64.23 | 76.64 | 51.07 |
| original_checkpoint (M2_A) | Gambar → teks EN | 44.36 | 71.27 | 83.27 | 55.79 |
| original_checkpoint (M3) | Gambar → teks EN | 45.26 | 71.53 | 83.21 | 56.32 |
| original_checkpoint (M2_A) | Teks EN → gambar | 37.82 | 67.64 | 77.09 | 50.56 |
| original_checkpoint (M3) | Teks EN → gambar | 38.69 | 67.88 | 77.37 | 51.23 |

Macro berikut memberi bobot sama untuk setiap kategori yang hadir di val. Ranking tetap menggunakan galeri penuh 274 gambar. Macro default/random/group mencakup himpunan kategori berbeda, sehingga bukan ukuran OOD yang langsung sebanding antarsplit.

| Model | Split | Macro R@1 ID→gambar | Macro mAP@10 ID→gambar |
| --- | --- | --- | --- |
| M2-A Linear | default | 37.65 ± 0.23 | 52.38 ± 0.04 |
| M2-B Residual | default | 33.90 ± 1.27 | 48.85 ± 1.50 |
| M2-C Combined | default | 37.55 ± 0.74 | 52.20 ± 0.62 |
| M3 Dual-target + MT | default | 44.08 ± 0.43 | 57.98 ± 0.40 |
| M2-A Linear | group | 31.74 ± 0.55 | 42.61 ± 0.44 |
| M2-B Residual | group | 31.05 ± 0.50 | 43.09 ± 0.56 |
| M2-C Combined | group | 32.89 ± 1.23 | 44.10 ± 0.70 |
| M3 Dual-target + MT | group | 39.51 ± 0.64 | 52.79 ± 0.41 |
| M2-A Linear | random | 45.30 ± 0.52 | 54.42 ± 0.22 |
| M2-B Residual | random | 43.39 ± 1.70 | 54.16 ± 1.23 |
| M2-C Combined | random | 49.31 ± 0.57 | 57.74 ± 0.40 |
| M3 Dual-target + MT | random | 50.56 ± 0.72 | 61.53 ± 0.63 |

Distribusi data (TR = train, VA = validasi):

| Kategori | Default TR | Default VA | Group TR | Group VA | Random TR | Random VA |
| --- | --- | --- | --- | --- | --- | --- |
| alat musik | 3 | 1 | 4 | 0 | 4 | 0 |
| arsitektur/bangunan | 201 | 28 | 229 | 0 | 206 | 23 |
| flora/fauna | 43 | 6 | 0 | 49 | 41 | 8 |
| kuliner | 959 | 134 | 1093 | 0 | 960 | 133 |
| lain-lain | 191 | 22 | 213 | 0 | 185 | 28 |
| pakaian/tekstil | 72 | 9 | 0 | 81 | 74 | 7 |
| tarian | 236 | 32 | 268 | 0 | 237 | 31 |
| tempat/alam | 127 | 17 | 0 | 144 | 125 | 19 |
| transportasi | 47 | 7 | 54 | 0 | 46 | 8 |
| upacara/ritual | 32 | 4 | 36 | 0 | 30 | 6 |
| wayang/seni | 90 | 14 | 104 | 0 | 93 | 11 |

Kategori dengan sedikit kueri memiliki estimasi tidak stabil; kategori tanpa kueri tidak dihitung sebagai skor nol. Detail per kategori dan seed tersedia pada [per_category_metrics.csv](../M4/04_Evaluasi_dan_Uji_Kasus_Sulit/outputs/per_category_metrics.csv).

## 6. Checkpoint terbaik asli: hasil terpisah

Semua checkpoint asli berhasil dimuat dengan pemeriksaan state dict ketat. Metrik pada validasi asal direproduksi; selisih absolut terbesar terhadap CSV lama adalah **0** (skala 0–1).

M2 asli dilatih pada 2.072 train dan dinilai pada 275 val. M3 asli memakai 2.001 train dan 274 val. Selain jumlah baris, ada perbaikan caption. Oleh karena itu, tabel checkpoint asli di bawah adalah rekam hasil lama dan **bukan perbandingan M2–M3 yang setara**. `default` di tabel utama berarti refit pada data bersama, sedangkan `original_checkpoint` berarti impor bobot lama.

Teks ID → gambar:

| Pendekatan | Split | R@1 | R@5 | R@10 | mAP@10 |
| --- | --- | --- | --- | --- | --- |
| M2-A Linear | original_checkpoint | 32.85 ± 0.56 | 62.55 ± 0.36 | 71.15 ± 0.21 | 44.87 ± 0.21 |
| M2-B Residual | original_checkpoint | 27.76 ± 1.11 | 58.30 ± 0.92 | 71.76 ± 0.84 | 40.77 ± 0.11 |
| M2-C Combined | original_checkpoint | 31.27 ± 0.96 | 59.64 ± 0.96 | 72.73 ± 0.36 | 43.53 ± 0.57 |
| M3 Dual-target + MT | original_checkpoint | 35.16 ± 0.84 | 65.21 ± 0.42 | 78.83 ± 0.36 | 48.41 ± 0.31 |

Gambar → teks ID:

| Pendekatan | Split | R@1 | R@5 | R@10 | mAP@10 |
| --- | --- | --- | --- | --- | --- |
| M2-A Linear | original_checkpoint | 31.27 ± 0.36 | 61.45 ± 0.63 | 73.45 ± 0.36 | 44.10 ± 0.33 |
| M2-B Residual | original_checkpoint | 28.97 ± 2.13 | 60.61 ± 0.42 | 71.39 ± 0.56 | 41.76 ± 1.32 |
| M2-C Combined | original_checkpoint | 31.64 ± 0.63 | 60.00 ± 0.36 | 72.61 ± 0.21 | 43.86 ± 0.28 |
| M3 Dual-target + MT | original_checkpoint | 40.15 ± 1.32 | 66.55 ± 1.52 | 78.47 ± 0.36 | 51.39 ± 0.83 |

Inventaris tambahan hasil lama (rata-rata dua arah ID per seed):

| Model | Tahap lama | R@1 | R@5 | R@10 | mAP@10 |
| --- | --- | --- | --- | --- | --- |
| M2-A Linear | baseline_02 | 32.06 ± 0.10 | 62.00 ± 0.36 | 72.30 ± 0.10 | 44.48 ± 0.13 |
| M2-A Linear | baseline_03 | 30.79 ± 0.10 | 60.30 ± 0.28 | 71.58 ± 0.42 | 43.63 ± 0.11 |
| M2-A Linear | best_tuned | 32.06 ± 0.10 | 62.00 ± 0.36 | 72.30 ± 0.10 | 44.48 ± 0.13 |
| M2-B Residual | baseline_02 | 28.36 ± 1.19 | 59.45 ± 0.66 | 71.58 ± 0.28 | 41.26 ± 0.71 |
| M2-B Residual | baseline_03 | 28.48 ± 0.28 | 56.48 ± 1.11 | 68.73 ± 0.73 | 40.17 ± 0.29 |
| M2-B Residual | best_tuned | 28.36 ± 1.19 | 59.45 ± 0.66 | 71.58 ± 0.28 | 41.26 ± 0.71 |
| M2-C Combined | baseline_02 | 31.45 ± 0.66 | 59.82 ± 0.48 | 72.67 ± 0.21 | 43.69 ± 0.42 |
| M2-C Combined | baseline_03 | 26.30 ± 0.46 | 52.85 ± 0.10 | 66.48 ± 0.21 | 37.66 ± 0.15 |
| M2-C Combined | best_tuned | 31.45 ± 0.66 | 59.82 ± 0.48 | 72.67 ± 0.21 | 43.69 ± 0.42 |
| M3 Dual-target + MT | best_tuned | 37.65 ± 1.07 | 65.88 ± 0.97 | 78.65 ± 0.32 | 49.90 ± 0.57 |

Tahap baseline hanya diarsipkan; inferensi test memakai konfigurasi `best_tuned` dan refit konfigurasi tersebut. Angka tiap arah/seed dan path sumber tersedia pada [historical_metrics.csv](../M4/02_Baseline_dan_Pipeline/outputs/historical_metrics.csv). Hasil repro checkpoint tersedia pada [checkpoint_reproduction.csv](../M4/04_Evaluasi_dan_Uji_Kasus_Sulit/outputs/checkpoint_reproduction.csv).

## 7. Hasil eksekusi test privat

| Jalur | Model × seed | Kueri per model | Galeri | Prediksi top-10 | Recall/mAP test |
| --- | --- | --- | --- | --- | --- |
| Checkpoint terbaik asli | 4 × 3 | 181 | 416 | Selesai | N/A — tanpa ground truth |
| Default terkontrol | 4 × 3 | 181 | 416 | Selesai | N/A — tanpa ground truth |
| Group split kategori | 4 × 3 | 181 | 416 | Selesai | N/A — tanpa ground truth |
| Random split | 4 × 3 | 181 | 416 | Selesai | N/A — tanpa ground truth |

Total **48 CSV**, masing-masing **1.810 baris**, total **86.880 prediksi berperingkat**. Format mengikuti template lokal: `arah,query_id,rank,hasil_id`. Ada matriks skor `.npz` pendamping untuk setiap CSV. Semua ID, rank 1–10, keunikan hasil per kueri, serta urutan prediksi terhadap matriks skor telah diverifikasi.

Berkas: [direktori prediksi](../M4/04_Evaluasi_dan_Uji_Kasus_Sulit/outputs/predictions). Pola nama: `M2_A_default_seed42.csv`, `M2_B_group_seed42.csv`, `M2_C_random_seed42.csv`, `M3_original_checkpoint_seed42.csv`, dan seterusnya. Daftar lengkap dan hash: [test_status.csv](../M4/04_Evaluasi_dan_Uji_Kasus_Sulit/outputs/test_status.csv). Kesepakatan prediksi antarskenario tersedia di [test_prediction_agreement.csv](../M4/04_Evaluasi_dan_Uji_Kasus_Sulit/outputs/test_prediction_agreement.csv); kesepakatan bukan akurasi.

Tidak dilakukan inferensi gambar → teks atau bahasa EN pada test karena paket test hanya menyediakan kueri ID → gambar. Tidak ada pemilihan konfigurasi berdasarkan isi hasil test, tidak ada label yang ditebak dari urutan ID, dan tidak ada pengiriman ke LMS. Aturan bundle membatasi satu pengajuan; 48 CSV ini adalah artefak eksperimen lokal, bukan 48 pengajuan.

## 8. Audit data dan batas interpretasi

Audit pool menemukan nol pasangan gambar identik secara berkas/piksel, nol kandidat pHash dengan jarak ≤4, dan nol caption ID/EN identik setelah normalisasi. Kandidat caption sangat mirip melintasi split:

| Split | Piksel identik | pHash ≤4 | Caption ID ≥0,90 | Caption EN ≥0,90 |
| --- | --- | --- | --- | --- |
| default | 0 | 0 | 2 | 0 |
| group | 0 | 0 | 0 | 0 |
| random | 0 | 0 | 2 | 1 |

Caption diperiksa dengan cosine TF-IDF karakter 3–5 gram, ambang 0,90. Kemiripan di bawah ambang dan kemiripan semantik yang tidak tertangkap tetap mungkin ada. Audit tidak membuktikan bahwa data sepenuhnya bebas kebocoran.

Antara pool lama dan galeri test tidak ditemukan gambar identik secara berkas/piksel, tetapi terdapat **5 kandidat kemiripan pHash**. Temuan ini tidak digunakan untuk melatih, mengubah split, memilih model, atau menyimpulkan pasangan jawaban test. Detail: [test_overlap_audit.csv](../M4/01_Data_dan_Etika_Data/outputs/test_overlap_audit.csv). Daftar kandidat train–val: [leakage_candidate_pairs.csv](../M4/01_Data_dan_Etika_Data/outputs/leakage_candidate_pairs.csv).

Cache diperiksa terhadap SHA-256 CSV serta urutan image ID/file. Sebanyak 23 caption ID yang dikoreksi pada M3 dienkode ulang untuk prompt M2-B/C. Encoder aktif diuji pada tiga anchor training: beda maksimum embedding gambar sekitar 1,10e-6 dan teks 4,17e-7. Tiga terjemahan anchor sama dengan cache MT lama. Pemeriksaan anchor memberi bukti kompatibilitas numerik, bukan verifikasi ulang setiap embedding lama.

## 9. Reproduksi dan artefak

Notebook utama berada pada M4/01–04 sesuai tanggung jawab; buka [panduan M4](../M4/README.md). Jalankan notebook berurutan 01 → 02 → 03 → 04. Notebook 02 secara default memakai fitur yang sudah diverifikasi; notebook 03 memakai checkpoint hasil training yang sudah ada (`RETRAIN=False`). Ubah `RETRAIN=True` untuk melatih ulang 36 model. Notebook 04 melakukan evaluasi dan inferensi ulang dari checkpoint tanpa training.

CSV sumber eksperimen terkontrol tetap `M3/01_Data_dan_Etika_Data/train.csv` dan `val.csv`. Gambar fisiknya dibaca dari bundle M1 karena folder itu menyimpan berkas gambar yang dirujuk CSV M3; hal tersebut tidak mengubah pemilihan baris/caption menjadi dataset M1. Cache prompt M2 digunakan hanya untuk image ID dan caption yang cocok; caption hasil kurasi yang berbeda dihitung ulang. Data M1 asli hanya menjadi acuan hasil historis dan evaluasi checkpoint M2 lama.

Jalankan dari root repositori:

```bash
uv sync
uv run python -c "from huggingface_hub import snapshot_download; snapshot_download('sentence-transformers/clip-ViT-B-32', revision='327ab6726d33c0e22f920c83f2ff9e4bd38ca37f'); snapshot_download('sentence-transformers/clip-ViT-B-32-multilingual-v1', revision='58edf8cada9e398793dca955574a48cbb7f18be2'); snapshot_download('Helsinki-NLP/opus-mt-id-en', revision='9a7f1b0d0dfe0a92ba691030b01d6f23f966e7ec', cache_dir='.cache/huggingface/hub', allow_patterns=['*.json','*.spm','pytorch_model.bin','model.safetensors'])"
uv run python scripts/compare_m2_m3.py
uv run python scripts/audit_comparison_data.py
uv run python scripts/report_m2_m3.py
```

Eksekusi ini menggunakan Python 3.13.15, torch 2.15.0, NumPy 2.5.4, sentence-transformers 6.3.0, transformers 5.23.0, CPU 4 thread. Interpreter yang digunakan adalah `../.venv/bin/python` dengan tambahan SentencePiece/Sacremoses pada cache lokal proyek. `uv sync` dapat menghasilkan versi berbeda sesuai lockfile; versi aktual eksekusi dicatat di [run_metadata.json](../M4/03_Eksperimen_Penyejajaran_Fusi/outputs/run_metadata.json). Reproduksi angka persis lintas versi/platform tidak diasumsikan; checkpoint dan fitur yang dipakai turut disimpan.

- [Skrip eksperimen](../scripts/compare_m2_m3.py): fitur, training, impor checkpoint, validasi, dan prediksi test.
- [Skrip audit](../scripts/audit_comparison_data.py) dan [skrip verifikasi/laporan](../scripts/report_m2_m3.py).
- [metrics_all_seeds.csv](../M4/04_Evaluasi_dan_Uji_Kasus_Sulit/outputs/metrics_all_seeds.csv) dan [metrics_summary.csv](../M4/04_Evaluasi_dan_Uji_Kasus_Sulit/outputs/metrics_summary.csv): seluruh empat arah evaluasi.
- [split_manifest.csv](../M4/01_Data_dan_Etika_Data/outputs/split_manifest.csv) dan [run_manifest.csv](../M4/03_Eksperimen_Penyejajaran_Fusi/outputs/run_manifest.csv): anggota split, model, seed, hash checkpoint, serta waktu training adapter.
- [36 checkpoint hasil refit](../M4/03_Eksperimen_Penyejajaran_Fusi/outputs/checkpoints); path 12 checkpoint asli tercatat dalam run manifest.
- [validation_ranks.csv](../M4/04_Evaluasi_dan_Uji_Kasus_Sulit/outputs/validation_ranks.csv), [features_manifest.json](../M4/02_Baseline_dan_Pipeline/outputs/features_manifest.json), [verification.json](../M4/04_Evaluasi_dan_Uji_Kasus_Sulit/outputs/verification.json): bukti pemeriksaan hasil.

Dataset mengikuti atribusi SEA-VL dan lisensi pada [ATTRIBUTION.md](../bundle-test/ATTRIBUTION.md) serta [atribusi bundle train/val](../M1/02_Baseline_dan_Pipeline/bundle-mahasiswa/ATTRIBUTION.md).
