# M3 / 03 — Eksperimen Penyejajaran & Fusi (Clean Run, Dokumentasi, & Diagram)

Folder ini berisi eksekusi bersih (*clean run*) varian tunggal **`(b) + (c)`** — **Dual-Target Residual Adapter (`E` + `T_EN`) + Translation-Augmented Prompt Ensemble (`Helsinki-NLP/opus-mt-id-en`) + Weighted Spherical Fusion** — menggunakan konfigurasi terbaik hasil 5-Fold CV dari [`M3/02_Baseline_dan_Pipeline`](../02_Baseline_dan_Pipeline), beserta dokumentasi teknis lengkap dan diagram arsitektur monokrom 6 halaman.

---

## 1. Struktur Direktori

```text
M3/03_Eksperimen_Penyejajaran_Fusi/
├── README.md
├── 01_final_run_dual_target_mt_fusion.ipynb      # Notebook clean run (Protokol A, 3 seed)
├── outputs/
│   ├── checkpoints/                              # Bobot .pt untuk seed [42, 123, 7]
│   ├── val_predictions_seed{42,123,7}.npz        # Embedding evaluasi & prediksi mentah val.csv
│   ├── raw_val_metrics_all_seeds.csv             # Metrik mentah 3 seed pada val.csv
│   └── run_metadata.json                         # Metadata konfigurasi, parameter, gate, & waktu CPU
└── DOCS/
    ├── DRAW.IO/
    │   └── Multimodal_M3.drawio                  # Diagram arsitektur & evaluasi M3 (6 halaman)
    └── explaination/
        ├── 00_pipeline_dan_portabilitas.md
        ├── 01_arsitektur_dual_target_dan_fusi_mt.md
        └── 02_analisis_uji_kasus_sulit_dan_etika.md
```

---

## 2. Konfigurasi Terbaik dari `M3/02` (5-Fold CV `train.csv`, Zero-Leakage)

Sumber: [`M3/02_Baseline_dan_Pipeline/outputs/best_config.json`](../02_Baseline_dan_Pipeline/outputs/best_config.json).

| Komponen | Konfigurasi Terbaik |
|---|---|
| **Arsitektur Adapter `(c)`** | `DualTargetResidualAdapter` (`embed_dim=512`, `hidden_dim=128`, **`395,393`** parameter dilatih) |
| **Inisialisasi & Loss `(c)`** | Closed-form Ridge (`ridge_alpha=1.47`) + Dual-Target (`lambda_distill=0.626`, `beta_cos=0.044`, `temperature=0.0571`) |
| **Optimasi `(c)`** | `AdamW` (`lr=7.15e-4`, `wd=1e-2`, `dropout=0.329`, `batch_size=256`, `warmup=0`, `epochs=19`) |
| **Cabang Terjemahan `(b)`** | `Helsinki-NLP/opus-mt-id-en` (`num_beams=1`) + `mt_pe3` (`0.5*raw + 0.25*photo + 0.25*Indonesian culture`) |
| **Fusi `(b) + (c)`** | *Weighted Spherical Fusion* (`w_mt=0.65`, `use_centering=False`) |
| **Skor 5-Fold CV (`train.csv`)** | MT Only `0.2654` \| Adapter Only `0.2664` \| **Fused `(b)+(c)` = `0.3248 +/- 0.0192`** (`mAP@10 = 0.4430`) |

---

## 3. Hasil Clean Run pada Held-Out `val.csv` ($N = 275$, Mean ± Std atas 3 Seed `[42, 123, 7]`)

Detail lengkap tersedia di [`M3/04_Evaluasi_dan_Uji_Kasus_Sulit`](../04_Evaluasi_dan_Uji_Kasus_Sulit).

| Konfigurasi | Arah | Recall@1 | Recall@5 | Recall@10 | mAP@10 | Gap vs EN (pp) |
|---|---|---:|---:|---:|---:|---:|
| Baseline M1 (`Frozen ID`) | `ID -> G` | `0.1964` | `0.4145` | `0.5055` | `0.2834` | `18.18` |
| Baseline M1 (`Frozen ID`) | `G -> ID` | `0.2145` | `0.3782` | `0.5055` | `0.2932` | `22.91` |
| Komponen `(b)`: MT Only (`mt_pe3`) | `ID -> G` | `0.2945` | `0.5564` | `0.6400` | `0.4076` | `8.36` |
| Komponen `(b)`: MT Only (`mt_pe3`) | `G -> ID` | `0.3709` | `0.6364` | `0.7455` | `0.4840` | `7.27` |
| Komponen `(c)`: Dual-Target Adapter Only | `ID -> G` | `0.2933 +/- 0.0042` | `0.6048` | `0.7345` | `0.4280 +/- 0.0018` | `8.49` |
| Komponen `(c)`: Dual-Target Adapter Only | `G -> ID` | `0.3115 +/- 0.0111` | `0.6230` | `0.7491` | `0.4421 +/- 0.0068` | `13.21` |
| **Fused `(b) + (c)` (`w_mt = 0.65`)** | **`ID -> G`** | **`0.3576 +/- 0.0076`** | **`0.6630`** | **`0.7903`** | **`0.4917 +/- 0.0041`** | **`2.06`** |
| **Fused `(b) + (c)` (`w_mt = 0.65`)** | **`G -> ID`** | **`0.3976 +/- 0.0076`** | **`0.6836`** | **`0.7842`** | **`0.5179 +/- 0.0037`** | **`4.61`** |
| Referensi EN (`Frozen CLIP`) | `EN -> G` / `G -> EN` | `0.3782` / `0.4436` | `0.6764` / `0.7127` | `0.7709` / `0.8327` | `0.5057` / `0.5579` | `–` |

- **Biaya Pelatihan CPU**: rata-rata **`1.65 +/- 0.62 detik/seed`** (`19` epoch, total 3 seed `~4.94 detik` dari [`run_metadata.json`](./outputs/run_metadata.json)).
- **Sinergi Komponen**: Fusi `(b)+(c)` melampaui kedua komponen tunggalnya pada semua metrik—menekan *language gap* `ID -> G` dari `18.18 pp` menjadi **`2.06 pp`** (dan `Recall@10 = 0.7903`, bahkan melampaui `EN -> G` `0.7709`), serta menekan *gap* `G -> ID` dari `22.91 pp` menjadi **`4.61 pp`**.

---

## 4. Dokumentasi & Diagram (`DOCS/`)

1. **Dokumentasi Pendalaman ([`DOCS/explaination/`](./DOCS/explaination/))**:
   - [`00_pipeline_dan_portabilitas.md`](./DOCS/explaination/00_pipeline_dan_portabilitas.md) — Pemisahan pipeline `M3/02 -> M3/03 -> M3/04`, portabilitas dataset `M3/01`, dan jaminan anti-leakage.
   - [`01_arsitektur_dual_target_dan_fusi_mt.md`](./DOCS/explaination/01_arsitektur_dual_target_dan_fusi_mt.md) — Formulasi matematis `DualTargetResidualAdapter`, Closed-Form Ridge Init, Dual-Target Loss, `mt_pe3`, dan fusi sferis.
   - [`02_analisis_uji_kasus_sulit_dan_etika.md`](./DOCS/explaination/02_analisis_uji_kasus_sulit_dan_etika.md) — Analisis kritis uji kasus sulit M3 (negasi, atribut, relasi, penanda budaya) dan keterbatasan arsitektur *dual-encoder*.

2. **Diagram Arsitektur & Pipeline ([`DOCS/DRAW.IO/Multimodal_M3.drawio`](./DOCS/DRAW.IO/Multimodal_M3.drawio))** *(monokrom sharp, MathJax native, 6 halaman)*:
   - Halaman 1: `1. Portable Data & MT Cache` — Resolver dataset portabel (`M3/01 -> M2/01 -> M1`), 4 cabang ekstraksi beku, dan validasi cache `SHA-256`.
   - Halaman 2: `2. Dual-Target Adapter (c)` — Dekomposisi `DualTargetResidualAdapter` (`395,393` parameter), Ridge Init, dan Dual-Target Loss (`E` + `T_EN`).
   - Halaman 3: `3. MT Ensemble & Fusion (b)+(c)` — Alur inferensi cabang `(c)` + cabang `(b)` (`opus-mt-id-en` + `mt_pe3`) dan *Weighted Spherical Fusion* tanpa memakai `T_EN`.
   - Halaman 4: `4. CV Tuning & Clean Refit` — Alur 5-Fold CV zero-leakage di `M3/02` menuju Protokol A Refit di `M3/03` dan evaluasi `M3/04`.
   - Halaman 5: `5. 4-Way Eval & Breakdown` — Evaluasi 4 arah dan pemecahan komponen (`M1`, `b`, `c`, `b+c`).
   - Halaman 6: `6. M3 Hard-Case Evaluation` — Alur uji kasus sulit M3 (2-way softmax $\tau=0.07$), stress-test I2T, dan diagnosis objek tunggal vs relasi.

---

## 5. Cara Menjalankan Ulang

```bash
uv run jupyter nbconvert --to notebook --execute --inplace M3/03_Eksperimen_Penyejajaran_Fusi/01_final_run_dual_target_mt_fusion.ipynb
```

---

## Atribusi Data

Data menggunakan **SEA-VL Indonesian subset** berlisensi **CC BY-SA 4.0**, Cahyawijaya et al. (2025), ACL. Artefak turunan yang dibagikan memakai lisensi yang sama.
