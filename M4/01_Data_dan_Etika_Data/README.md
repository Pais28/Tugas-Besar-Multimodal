# M4 / 01 — Data dan etika

Menyiapkan split terkontrol dan memeriksa leakage sebelum training.

| Item | Hasil |
| --- | --- |
| Pool | 2.275 pasangan dari CSV M3 |
| Split per skenario | 2.001 train / 274 val |
| Skenario | `default`, `group` (kategori), `random` |
| Seed split | 42 |
| Test | 416 gambar; ground truth tidak tersedia |
| Audit | 0 kandidat pHash train–val; caption mirip: default 2, group 0, random 3 |

Notebook: [01_data_split_dan_audit.ipynb](01_data_split_dan_audit.ipynb)

Output utama: `split_manifest.csv`, `split_summary.json`, `data_sources.json`, `image_fingerprints.csv`, `leakage_audit.json`, `test_overlap_audit.csv`.
