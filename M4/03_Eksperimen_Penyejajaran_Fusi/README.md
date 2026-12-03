# M4 / 03 — Eksperimen penyejajaran dan fusi

Menjalankan atau memuat 36 run terkontrol: 4 model × 3 split × 3 seed.

| Item | Hasil |
| --- | --- |
| Model | M2-A, M2-B, M2-C, M3 |
| Split | `default`, `group`, `random` |
| Seed | 42, 123, 7 |
| Data | 2.001 train / 274 val per run |
| Checkpoint | 36 terkontrol + 12 checkpoint asli |
| Mode default | `RETRAIN=False` (restore dan verifikasi) |

Notebook: [01_training_dan_checkpoint.ipynb](01_training_dan_checkpoint.ipynb)

Output utama: `checkpoints/`, `run_manifest.csv`, `run_metadata.json`, `migration_manifest.json`, `provenance/`.
