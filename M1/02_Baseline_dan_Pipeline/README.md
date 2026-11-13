# Panduan Menjalankan Baseline M1

Notebook utama:

- [`baseline_pipeline_m1_fix.ipynb`](./baseline_pipeline_m1_fix.ipynb)

Notebook ini menjalankan baseline retrieval multimodal gambar-teks pada dataset SEA-VL. Model menghasilkan embedding gambar, caption Bahasa Indonesia, dan caption Bahasa Inggris, kemudian menghitung metrik retrieval pada validation set.

## 1. Prasyarat

- Python 3.10 atau lebih baru
- RAM minimal 8 GB
- Koneksi internet saat pertama kali mengunduh model Hugging Face
- VS Code dengan ekstensi **Python** dan **Jupyter**, atau JupyterLab

Notebook menggunakan CPU secara default. GPU CUDA tidak diperlukan.

## 2. Struktur Folder

Jalankan notebook dari folder ini dengan struktur berikut:

```text
02_Baseline_dan_Pipeline/
├── baseline_pipeline_m1_fix.ipynb
├── requirements.txt
├── bundle-mahasiswa/
│   ├── train.csv
│   ├── val.csv
│   ├── images/
│   ├── README.txt
│   └── ATTRIBUTION.md
└── m1-new/
    └── outputs/
```

Dataset harus memiliki file `train.csv`, `val.csv`, dan folder `images/`. Baca [`bundle-mahasiswa/README.txt`](./bundle-mahasiswa/README.txt) serta [`bundle-mahasiswa/ATTRIBUTION.md`](./bundle-mahasiswa/ATTRIBUTION.md) sebelum menggunakan dataset.

## 3. Membuat Kernel Python Lokal

Buka terminal pada folder notebook:

```bash
cd "Tugas-Besar-Multimodal/M1/02_Baseline_dan_Pipeline"
```

Buat virtual environment:

```bash
python3 -m venv .venv
```

Aktifkan environment pada macOS/Linux:

```bash
source .venv/bin/activate
```

Pada Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Upgrade `pip` dan install dependency:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install jupyterlab ipykernel
```

Daftarkan environment sebagai kernel Jupyter:

```bash
python -m ipykernel install --user \
  --name baseline-m1 \
  --display-name "Python (baseline-m1)"
```

Di VS Code, buka notebook lalu pilih kernel:

```text
Python (baseline-m1)
```

Pastikan interpreter yang dipilih menunjuk ke `.venv` pada folder proyek.

## 4. Menjalankan Notebook

### Melalui VS Code

1. Buka `baseline_pipeline_m1_fix.ipynb`.
2. Pilih kernel `Python (baseline-m1)`.
3. Jalankan cell dari atas ke bawah menggunakan **Run All**.
4. Pada eksekusi pertama, notebook mengunduh bobot model dari Hugging Face.
5. Jalankan cell terakhir untuk membuat atau memperbarui `requirements.txt`.

### Melalui JupyterLab

```bash
jupyter lab
```

Buka `baseline_pipeline_m1_fix.ipynb`, pilih kernel `Python (baseline-m1)`, lalu jalankan semua cell secara berurutan.

### Melalui command line

```bash
jupyter nbconvert \
  --to notebook \
  --execute baseline_pipeline_m1_fix.ipynb \
  --output baseline_pipeline_m1_executed.ipynb
```

Perintah tersebut harus dijalankan dari folder notebook agar path dataset `./bundle-mahasiswa` ditemukan.

## 5. Konfigurasi Default

Konfigurasi utama notebook:

```python
DATA_DIR = None
DEVICE = "cpu"
SEED = 42
IMAGE_BATCH_SIZE = 16
TEXT_BATCH_SIZE = 32
TOP_K = 10
RECALL_KS = (1, 5, 10)
MAP_K = 10
```

Jika dataset dipindahkan, ubah `DATA_DIR` atau letakkan dataset pada folder `bundle-mahasiswa` relatif terhadap working directory notebook.

Model yang digunakan:

```text
Image dan caption Inggris:
sentence-transformers/clip-ViT-B-32
Revision: 327ab6726d33c0e22f920c83f2ff9e4bd38ca37f

Caption Bahasa Indonesia:
sentence-transformers/clip-ViT-B-32-multilingual-v1
Revision: 58edf8cada9e398793dca955574a48cbb7f18be2
```

## 6. Output

Hasil disimpan di:

```text
m1-new/outputs/baseline_pipeline_m1/
```

File yang dihasilkan:

```text
cache_embeddings/
├── train_embeddings.npz
├── train_embeddings.json
├── val_embeddings.npz
└── val_embeddings.json

metrics_val_four_directions.csv
language_gap_recall_at_1.csv
predictions_val_topk_four_directions.csv
examples_train_text_id_to_image_topk.csv
run_metadata.json
```

Keterangan:

- `metrics_val_four_directions.csv`: Recall@1, Recall@5, Recall@10, dan mAP@10 untuk empat arah retrieval.
- `language_gap_recall_at_1.csv`: perbandingan Recall@1 caption Indonesia dan Inggris.
- `predictions_val_topk_four_directions.csv`: ranking Top-K pada validation set.
- `examples_train_text_id_to_image_topk.csv`: contoh retrieval caption Indonesia ke gambar.
- `run_metadata.json`: versi package, model, revision, seed, device, dan informasi split.
- `cache_embeddings/`: embedding yang dapat digunakan kembali pada eksekusi berikutnya.

## 7. Menghapus Cache Embedding

Untuk menghitung ulang embedding dari awal:

macOS/Linux:

```bash
rm -rf m1-new/outputs/baseline_pipeline_m1/cache_embeddings
```

Windows PowerShell:

```powershell
Remove-Item -Recurse -Force m1-new/outputs/baseline_pipeline_m1/cache_embeddings
```

Setelah itu, jalankan notebook kembali dari cell pertama.

## 8. Troubleshooting

### Dataset tidak ditemukan

Pastikan working directory adalah folder notebook:

```bash
pwd
ls bundle-mahasiswa/train.csv
ls bundle-mahasiswa/val.csv
```

Pada Windows PowerShell:

```powershell
Get-Location
Get-Item bundle-mahasiswa/train.csv
Get-Item bundle-mahasiswa/val.csv
```

### Kernel tidak muncul di VS Code

Pastikan environment aktif, lalu daftarkan ulang kernel:

```bash
python -m ipykernel install --user \
  --name baseline-m1 \
  --display-name "Python (baseline-m1)"
```

Kemudian pilih **Select Kernel** pada bagian kanan atas notebook.

### Model gagal diunduh

Pastikan koneksi internet tersedia dan jalankan:

```bash
python -c "from sentence_transformers import SentenceTransformer; print('sentence-transformers siap')"
```

### Error dependency atau versi package

Pastikan notebook menggunakan kernel yang sama dengan environment tempat dependency dipasang:

```bash
python -m pip show numpy pandas Pillow torch sentence-transformers
```

Jika perlu, buat ulang environment lalu install dari awal:

```bash
rm -rf .venv
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt jupyterlab ipykernel
```

## 9. Reproducibility

Notebook menggunakan `SEED = 42`, revision model yang dipatok, dan mencatat konfigurasi eksekusi pada `run_metadata.json`. Perbedaan kecil dapat terjadi jika versi Python, PyTorch, hardware, atau isi dataset berbeda.

## 10. Link Github

Repository Tugas Besar Multimodal: [Tugas-Besar-Multimodal](https://github.com/Pais28/Tugas-Besar-Multimodal)
