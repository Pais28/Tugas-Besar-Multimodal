# M4 / 03 — Eksperimen penyejajaran dan fusi

Training 36 model atau pemakaian checkpoint tersimpan; tanpa evaluasi test.

Buka [01_training_dan_checkpoint.ipynb](01_training_dan_checkpoint.ipynb) dan jalankan sel berurutan. [Panduan M4](../README.md).

Output utama di `outputs/`: checkpoints/, run_manifest.csv, run_metadata.json, migration_manifest.json, provenance/.

Sumber CSV refit adalah M3/01 (2.001 train + 274 val); default/group/random masing-masing tetap 2.001/274. Checkpoint asli M2 dari data M1 merupakan jalur historis terpisah.

`RETRAIN=False` memeriksa hasil training sebelumnya. `RETRAIN=True` melatih ulang dan mengganti checkpoint refit. Waktu/loss yang ditampilkan pada mode muat berasal dari training yang tercatat, bukan eksekusi training baru.
