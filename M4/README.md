# M4 — Evaluasi dan test privat

M4 membandingkan M2-A/B/C dan M3 pada data terkontrol, lalu menghasilkan prediksi untuk test privat.

| Peran | Isi | Artefak utama |
| --- | --- | --- |
| 01 Data dan etika | Sumber data, split, kategori, dan audit leakage | `outputs/*audit*`, `split_*` |
| 02 Baseline dan pipeline | Konfigurasi beku, fitur, dan preprocessing test | `frozen_best_configs.json`, `features_manifest.json` |
| 03 Eksperimen | 36 run terkontrol dan checkpoint | `checkpoints/`, `run_manifest.csv` |
| 04 Evaluasi | Metrik validasi, prediksi, dan verifikasi | `metrics_summary.csv`, `predictions/` |

## Ringkasan hasil

- Pool: **2.275 pasangan**; setiap skenario memakai **2.001 train / 274 val**.
- Skenario: `default`, `group` berdasarkan kategori, dan `random`; seed training: **42, 123, 7**.
- Total: **36 run terkontrol**, **12 checkpoint asli**, dan **48 CSV prediksi test**.
- Pada arah teks ID → gambar, **M3 memperoleh R@1 dan mAP@10 tertinggi pada ketiga split**.
- Test privat: **181 kueri × 416 gambar**. Ground truth tidak tersedia; Recall/mAP test **N/A**.

## Alur reproduksi

Jalankan notebook 01 → 02 → 03 → 04 setelah `uv sync`. Notebook 03 memakai checkpoint tersimpan (`RETRAIN=False`); ubah ke `True` hanya jika perlu melatih ulang. Detail perintah dan provenance ada di [laporan evaluasi](04_Evaluasi_dan_Uji_Kasus_Sulit/perbandingan_m2_m3_best_split_test.md).

## Laporan dan pengajuan

- [Laporan Typst M4](m4-lms/protokol-m4.typ)
- [Prediksi pengajuan](m4-lms/hasil_test_kelompok_NN.csv)
- [Laporan evaluasi lengkap](04_Evaluasi_dan_Uji_Kasus_Sulit/perbandingan_m2_m3_best_split_test.md)
- [Detail protokol](../DOCS/detail_protokol_m2_m3.md)
