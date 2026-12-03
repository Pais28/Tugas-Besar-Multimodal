# Perbandingan M2 dan M3: best configuration, split, dan test

Eksekusi: **3 Desember 2026**. Selesai **36 pelatihan**, impor **12 checkpoint terbaik**, dan **48 berkas prediksi test**.

**M3 memperoleh R@1 dan mAP@10 tertinggi pada kedua arah ID di ketiga split terkontrol.** Hasil ini adalah validasi; Recall/mAP test tidak tersedia karena `bundle-test` tidak memiliki ground truth, sesuai konfirmasi pengguna.

## Protokol singkat

- Semua M2-A/B/C dan M3 memakai pool terkurasi yang sama: **2.275 pasangan**, dibagi menjadi **2.001 train / 274 val** pada setiap skenario.
- **Default:** pembagian train/val lama M3, semua model dilatih ulang. **Group:** kategori utuh; val berisi flora/fauna (49), pakaian/tekstil (81), tempat/alam (144). **Random:** acak per baris dari gabungan train+val lama, tanpa stratifikasi.
- Pembagian tetap dengan seed 42; setiap model dilatih dengan seed **42, 123, 7**. Tabel menampilkan **mean ± sample SD dalam persen**.
- Encoder beku, revisi encoder dipin, identitas split dan galeri sama antarpendekatan. Best configuration, epoch, dan prosedur training masing-masing dipertahankan. Tidak ada tuning/early stopping pada val baru atau test.
- Default terkontrol dibedakan dari **checkpoint asli**, karena data asli M2 dan M3 berbeda. Semua checkpoint asli berhasil dimuat dan metrik lamanya direproduksi dengan selisih **0**.

## Konfigurasi yang dibekukan

| Model | Learning rate | Batch | Epoch | Prompt |
| --- | --- | --- | --- | --- |
| M2-A Linear | 0.000254 | 128 | 50 | none |
| M2-B Residual | 0.000746 | 256 | 45 | pe_cultural |
| M2-C Combined | 0.000214 | 64 | 23 | pe5_baseline |
| M3 Dual-target + MT | 0.000715 | 256 | 15 | ID raw + MT PE3 |

M3 memakai dual-target loss, ridge alpha 1,47, dropout 0,329, dan fusi MT dengan bobot 0,65 tanpa centering. M2-A adalah varian M2 terbaik menurut CV lama; B dan C tetap disertakan. [Konfigurasi lengkap](../M4/02_Baseline_dan_Pipeline/outputs/frozen_best_configs.json).

## Validasi: teks ID → gambar

Arah ini sama dengan kueri test. Galeri validasi selalu 274 gambar.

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

Pada default, M3 unggul **3,41 poin persentase R@1** atas M2-A. Pada group dan random, M2-C memperoleh R@1 tertinggi di antara varian M2, tetapi masih di bawah M3. Temuan ini tidak digunakan untuk mengganti konfigurasi berdasarkan test.

## Validasi: gambar → teks ID

| Model | Split | R@1 | mAP@10 |
| --- | --- | --- | --- |
| M2-A Linear | default | 30.29 ± 0.63 | 43.00 ± 0.19 |
| M2-B Residual | default | 28.59 ± 0.92 | 41.06 ± 0.73 |
| M2-C Combined | default | 31.75 ± 0.73 | 43.13 ± 0.53 |
| M3 Dual-target + MT | default | 40.15 ± 1.32 | 51.39 ± 0.83 |
| M2-A Linear | group | 27.13 ± 0.42 | 38.30 ± 0.25 |
| M2-B Residual | group | 26.52 ± 1.47 | 38.22 ± 1.21 |
| M2-C Combined | group | 26.64 ± 0.73 | 38.14 ± 0.38 |
| M3 Dual-target + MT | group | 40.39 ± 0.21 | 53.69 ± 0.51 |
| M2-A Linear | random | 32.00 ± 0.92 | 42.03 ± 0.39 |
| M2-B Residual | random | 31.39 ± 0.97 | 41.85 ± 0.40 |
| M2-C Combined | random | 31.02 ± 0.63 | 42.15 ± 0.29 |
| M3 Dual-target + MT | random | 37.47 ± 0.56 | 50.14 ± 0.51 |

Seluruh R@5/R@10, empat arah ID/EN, rincian kategori, dan tiap seed tersedia di [tabel lengkap](../M4/04_Evaluasi_dan_Uji_Kasus_Sulit/outputs/metrics_summary.csv) serta [hasil per seed](../M4/04_Evaluasi_dan_Uji_Kasus_Sulit/outputs/metrics_all_seeds.csv).

## Checkpoint terbaik asli

Teks ID → gambar pada validasi asal:

| Model | Train / val asal | R@1 | mAP@10 |
| --- | --- | --- | --- |
| M2-A Linear | 2.072 / 275 | 32.85 ± 0.56 | 44.87 ± 0.21 |
| M2-B Residual | 2.072 / 275 | 27.76 ± 1.11 | 40.77 ± 0.11 |
| M2-C Combined | 2.072 / 275 | 31.27 ± 0.96 | 43.53 ± 0.57 |
| M3 Dual-target + MT | 2.001 / 274 | 35.16 ± 0.84 | 48.41 ± 0.31 |

Tabel ini mencatat hasil model lama. Perbandingan langsung M2–M3 menggunakan tabel terkontrol di atas, karena ukuran data, galeri, dan sebagian caption asli berbeda.

## Eksekusi test

| Aspek | Hasil |
| --- | --- |
| Input | 181 kueri ID → gambar, 416 gambar galeri |
| Cakupan | M2-A/B/C dan M3 × 3 seed × 4 jalur: checkpoint asli, default, group, random |
| Output | 48 CSV, masing-masing 1.810 baris top-10; total 86.880 prediksi |
| Format | `arah,query_id,rank,hasil_id`; matriks skor `.npz` ikut disimpan |
| Validasi berkas | ID, rank 1–10, keunikan hasil, serta kesesuaian ranking dengan skor: lulus |
| Recall/mAP test | **N/A: ground truth tidak tersedia** |
| Pengajuan LMS | Belum dikirim; semua berkas adalah artefak eksperimen lokal |

[Folder prediksi test](../M4/04_Evaluasi_dan_Uji_Kasus_Sulit/outputs/predictions) · [daftar berkas dan status](../M4/04_Evaluasi_dan_Uji_Kasus_Sulit/outputs/test_status.csv). Contoh nama: `M3_default_seed42.csv`, `M2_A_group_seed42.csv`, `M2_C_random_seed42.csv`. Tidak ada ensemble seed atau pemilihan model menggunakan skor test.

## Batas interpretasi dan audit

1. **Isi val berubah antarsplit.** Group/random tidak bisa dibandingkan sebagai pengaruh split saja. Bandingkan pendekatan dalam split yang sama. SD hanya menggambarkan variasi seed training, bukan variasi pembagian data.
2. **Best configuration berasal dari CV lama.** Sebagian data resplit pernah terlibat pada pemilihan konfigurasi. Ini analisis sensitivitas konfigurasi tetap, bukan nested group CV yang sepenuhnya bebas paparan. M3 juga memakai teacher EN dan MT; yang dibandingkan adalah pendekatan lengkap dengan supervisi berbeda.
3. **Audit train–val:** nol gambar identik secara berkas/piksel dan nol kandidat pHash ≤4. Caption mirip lintas split: default 2 pasang ID; random 2 ID dan 1 EN; group 0, pada cosine TF-IDF karakter ≥0,90. Angka nol pada ambang ini tidak menjamin semua kemiripan semantik terdeteksi.
4. **Audit test:** nol gambar identik secara berkas/piksel terhadap pool; ada 5 kandidat pHash mirip, belum dinyatakan duplikat pasti. Temuan tidak dipakai untuk mengubah model atau menentukan jawaban test.

## Artefak dan reproduksi

- [Panduan empat notebook M4 dan pembagian tanggung jawab](../M4/README.md): 01 data/split/audit, 02 konfigurasi/cache/baseline, 03 training/checkpoint, 04 evaluasi/test/laporan.
- [Detail protokol, seluruh tabel, versi runtime, dan perintah reproduksi](detail_protokol_m2_m3.md).
- [Skrip eksperimen](../scripts/compare_m2_m3.py) · [audit data](../scripts/audit_comparison_data.py) · [verifikasi dan laporan](../scripts/report_m2_m3.py).
- [Checkpoint hasil refit](../M4/03_Eksperimen_Penyejajaran_Fusi/outputs/checkpoints) · [manifest model](../M4/03_Eksperimen_Penyejajaran_Fusi/outputs/run_manifest.csv) · [manifest split](../M4/01_Data_dan_Etika_Data/outputs/split_manifest.csv).
- [Inventaris seluruh hasil lama](../M4/02_Baseline_dan_Pipeline/outputs/historical_metrics.csv) · [hasil verifikasi](../M4/04_Evaluasi_dan_Uji_Kasus_Sulit/outputs/verification.json).
