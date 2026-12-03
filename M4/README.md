# M4 — Perbandingan M2/M3 dan test privat

Seluruh **36 training terkontrol** memakai `train.csv` dan `val.csv` dari [M3/01_Data_dan_Etika_Data](../M3/01_Data_dan_Etika_Data). Total 2.275 pasangan; setiap skenario memakai 2.001 train dan 274 val.

Pengecualian: **checkpoint asli M2** dilatih pada data M1 (2.072 train / 275 val), sedangkan checkpoint asli M3 memakai data terkurasi M3. Hasil historis itu dipisahkan. Berkas gambar tersimpan pada bundle M1, tetapi pemilihan baris dan caption refit tetap mengikuti CSV M3.

| Peran | Notebook | Tanggung jawab dan hasil |
| --- | --- | --- |
| 01 Data dan etika | [Data, split, audit](01_Data_dan_Etika_Data/01_data_split_dan_audit.ipynb) | Sumber data, manifest split, distribusi kategori, audit gambar/caption dan overlap test |
| 02 Baseline dan pipeline | [Konfigurasi dan fitur](02_Baseline_dan_Pipeline/01_konfigurasi_baseline_dan_fitur.ipynb) | Best configuration, inventaris baseline lama, fitur encoder beku, terjemahan test |
| 03 Eksperimen | [Training dan checkpoint](03_Eksperimen_Penyejajaran_Fusi/01_training_dan_checkpoint.ipynb) | Training 36 model, checkpoint, seed, loss, metadata dan provenance |
| 04 Evaluasi | [Evaluasi dan test](04_Evaluasi_dan_Uji_Kasus_Sulit/01_evaluasi_perbandingan_dan_test.ipynb) | Metrik semua arah/seed, prediksi test, verifikasi dan laporan |

## Menjalankan notebook

1. Jalankan `uv sync`, lalu pilih kernel Python environment proyek. Eksekusi yang tersimpan memakai environment yang dicatat pada metadata.
2. Jalankan notebook 01 → 02 → 03 → 04 dengan **Run All**.
3. Notebook 02 menggunakan fitur tersimpan yang sudah diverifikasi. `REBUILD_FEATURES=True` menjalankan pembangun fitur yang dapat memakai cache valid; pembuatan fitur baru memerlukan encoder dan MT lokal sesuai [detail reproduksi](../DOCS/detail_protokol_m2_m3.md).
4. Notebook 03 default `RETRAIN=False`: memuat dan memverifikasi checkpoint yang sudah dilatih. Ubah `RETRAIN=True` untuk mengulang 36 training; setelah itu jalankan notebook 04.
5. Notebook 04 memuat checkpoint, melakukan evaluasi/inferensi ulang, dan menulis laporan. Tidak perlu training ulang untuk membaca atau mengevaluasi hasil.

Kode bersama ada di `scripts/compare_m2_m3.py`, `scripts/audit_comparison_data.py`, `scripts/report_m2_m3.py`, dan pemetaan path `scripts/m4_paths.py`. Notebook berisi urutan kerja dan tabel output per tanggung jawab; algoritma tidak diduplikasi di empat notebook.

## Artefak

Setiap folder peran memiliki `outputs/`. Hasil lama yang semula terkumpul di `04/outputs/comparison/` sudah dipindah ke pemiliknya; tidak ada salinan checkpoint/fitur ganda. Skrip dan metadata eksekusi pertama diarsipkan di `03/outputs/provenance/` agar hash provenance tetap benar. `migration_manifest.json` mencatat pemindahan berkas.

- [Laporan ringkas](04_Evaluasi_dan_Uji_Kasus_Sulit/perbandingan_m2_m3_best_split_test.md)
- [Detail protokol](../DOCS/detail_protokol_m2_m3.md)
- [Prediksi test](04_Evaluasi_dan_Uji_Kasus_Sulit/outputs/predictions/)

Test berisi 181 kueri dan 416 gambar tanpa ground truth. Prediksi top-10 tersedia untuk 48 kombinasi; Recall/mAP test tetap N/A. Tidak ada pengajuan ke LMS.
