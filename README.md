# Tugas Besar Multimodal

Repository proyek **Tugas Besar Deep Multimodal Learning** (SEA-VL Image-Text Retrieval).

Project ini menggunakan [`uv`](https://docs.astral.sh/uv/) untuk manajemen Python, virtual environment, dan lockfile lintas platform (`x86_64` Linux/Windows, `arm64` macOS Apple Silicon / M4, dan Linux `aarch64`) dengan **PyTorch CPU-only**.

## Prasyarat

Install `uv` terlebih dahulu (tidak perlu install Python secara manual — `uv` akan mengunduh Python `3.12` otomatis sesuai `.python-version`):

- **macOS / Linux:**
  ```bash
  curl -LsSf https://astral.sh/uv/install.sh | sh
  ```
- **Windows (PowerShell):**
  ```powershell
  powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
  ```

## Setup Environment (Reproducible)

Dari folder root repository, cukup jalankan:

```bash
uv sync
```

Perintah ini akan:
1. Mengunduh/menggunakan Python `3.12` sesuai `.python-version`.
2. Membuat virtual environment lokal di `.venv/`.
3. Menginstall seluruh dependency (PyTorch CPU-only, `sentence-transformers`, `numpy`, `pandas`, `matplotlib`, `scikit-learn`, `jupyterlab`, dll.) persis sesuai `uv.lock`.

## Menjalankan JupyterLab

```bash
uv run jupyter lab
```

> [!TIP]
> Kernel Python di dalam JupyterLab otomatis mengarah ke `.venv` milik project ini. Jika menggunakan VS Code, buka notebook lalu klik **Select Kernel** → pilih interpreter `.venv` pada folder root repository.

## Menambah / Memperbarui Dependency

- Tambah dependency utama (ML/data):
  ```bash
  uv add <nama-package>
  ```
- Tambah dependency development/notebook:
  ```bash
  uv add --dev <nama-package>
  ```

Setelah menambah dependency, commit `pyproject.toml` dan `uv.lock` agar seluruh anggota tim tetap sinkron saat menjalankan `uv sync`.

## Menjalankan Notebook via CLI

```bash
uv run jupyter nbconvert --to notebook --execute <path/ke/notebook.ipynb> --inplace
```

-
