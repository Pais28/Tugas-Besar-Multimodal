# M4 / 04 — Evaluasi dan test privat

## Validasi teks ID → gambar

Angka adalah persen, mean ± sample SD dari seed 42, 123, dan 7.

| Split | Model | R@1 | R@5 | R@10 | mAP@10 |
| --- | --- | ---: | ---: | ---: | ---: |
| Default | M2-A | 31,75 ± 0,36 | 61,44 ± 0,21 | 69,95 ± 0,76 | 43,61 ± 0,14 |
| Default | M2-B | 26,28 ± 0,36 | 56,33 ± 1,11 | 70,92 ± 0,42 | 39,40 ± 0,17 |
| Default | M2-C | 29,32 ± 0,76 | 59,25 ± 0,21 | 71,41 ± 0,21 | 41,79 ± 0,50 |
| Default | **M3** | **35,16 ± 0,84** | **65,21 ± 0,42** | **78,83 ± 0,36** | **48,41 ± 0,31** |
| Group | M2-A | 29,93 ± 0,36 | 55,96 ± 0,21 | 68,73 ± 0,42 | 40,77 ± 0,34 |
| Group | M2-B | 29,32 ± 0,21 | 55,47 ± 0,97 | 71,05 ± 1,38 | 41,26 ± 0,29 |
| Group | M2-C | 30,66 ± 1,26 | 55,72 ± 1,17 | 70,44 ± 0,63 | 41,96 ± 0,64 |
| Group | **M3** | **38,93 ± 0,84** | **69,22 ± 0,42** | **80,66 ± 0,63** | **52,16 ± 0,44** |
| Random | M2-A | 34,55 ± 0,21 | 56,81 ± 1,28 | 67,03 ± 0,42 | 43,76 ± 0,05 |
| Random | M2-B | 29,56 ± 1,67 | 56,08 ± 2,43 | 68,98 ± 0,36 | 40,99 ± 1,17 |
| Random | M2-C | 34,79 ± 0,56 | 56,33 ± 0,42 | 68,73 ± 0,42 | 44,28 ± 0,32 |
| Random | **M3** | **39,54 ± 0,84** | **65,69 ± 0,00** | **76,76 ± 0,84** | **50,53 ± 0,74** |

M3 menjadi model terbaik pada ketiga split. Group/random bukan perbandingan split yang sepenuhnya terisolasi karena isi galeri dan kategori validasinya berbeda.

## Test privat

- Input: **181 kueri** dan **416 gambar**.
- Output: **48 CSV**, masing-masing 1.810 baris top-10, dengan NPZ skor pendamping.
- Verifikasi format, ID, ranking, dan reproduksi metrik: **lulus**.
- Recall/mAP test: **N/A** karena ground truth tidak tersedia.

Notebook: [01_evaluasi_perbandingan_dan_test.ipynb](01_evaluasi_perbandingan_dan_test.ipynb). Data lengkap ada di `outputs/metrics_summary.csv`, `outputs/metrics_all_seeds.csv`, `outputs/test_status.csv`, dan `outputs/predictions/`.
