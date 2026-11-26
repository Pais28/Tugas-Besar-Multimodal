# M3 / 03 — Eksperimen Penyejajaran & Fusi (Clean Run, Dokumentasi, & Diagram)

Folder ini berisi eksekusi bersih (*clean run*) varian tunggal **`(b) + (c)`** — **Dual-Target Residual Adapter (`E` + `T_EN`) + Translation-Augmented Prompt Ensemble (`Helsinki-NLP/opus-mt-id-en`) + Weighted Spherical Fusion** — menggunakan dataset terkurasi [`M3/01_Data_dan_Etika_Data`](../01_Data_dan_Etika_Data) (`train = 2.001`, `val = 274`, `0` leakage) dan konfigurasi terbaik hasil 5-Fold CV dari [`M3/02_Baseline_dan_Pipeline`](../02_Baseline_dan_Pipeline), beserta dokumentasi teknis lengkap dan diagram arsitektur monokrom 6 halaman.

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

## 2. Konfigurasi Terbaik dari `M3/02` (5-Fold CV `M3/01/train.csv`, $N = 2.001$, Zero-Leakage)

Sumber: [`M3/02_Baseline_dan_Pipeline/outputs/best_config.json`](../02_Baseline_dan_Pipeline/outputs/best_config.json).

| Komponen | Konfigurasi Terbaik |
|---|---|
| **Dataset Aktif** | `M3/01_Data_dan_Etika_Data/` (`train.csv`: `N = 2.001`, `val.csv`: `N = 274`, `0` leakage) |
| **Arsitektur Adapter `(c)`** | `DualTargetResidualAdapter` (`embed_dim=512`, `hidden_dim=128`, **`395,393`** parameter dilatih) |
| **Inisialisasi & Loss `(c)`** | Closed-form Ridge (`ridge_alpha=1.47`) + Dual-Target (`lambda_distill=0.626`, `beta_cos=0.044`, `temperature=0.0571`) |
| **Optimasi `(c)`** | `AdamW` (`lr=7.15e-4`, `wd=1e-2`, `dropout=0.329`, `batch_size=256`, `warmup=0`, `epochs=15`) |
| **Cabang Terjemahan `(b)`** | `Helsinki-NLP/opus-mt-id-en` (`num_beams=1`) + `mt_pe3` (`0.5*raw + 0.25*photo + 0.25*Indonesian culture`) |
| **Fusi `(b) + (c)`** | *Weighted Spherical Fusion* (`w_mt=0.65`, `use_centering=False`) |
| **Skor 5-Fold CV (`train.csv`)** | MT Only `0.2651` \| Adapter Only `0.2614` \| **Fused `(b)+(c)` = `0.3251 +/- 0.0205`** (`mAP@10 = 0.4402`) |

---

## 3. Hasil Clean Run pada Held-Out `M3/01/val.csv` ($N = 274$, Mean ± Std atas 3 Seed `[42, 123, 7]`)

Detail lengkap tersedia di [`M3/04_Evaluasi_dan_Uji_Kasus_Sulit`](../04_Evaluasi_dan_Uji_Kasus_Sulit).

| Konfigurasi | Arah | Recall@1 | Recall@5 | Recall@10 | mAP@10 | Gap vs EN (pp) |
|---|---|---:|---:|---:|---:|---:|
| Baseline M1 (`Frozen ID`) | `ID -> G` | `0.2007` | `0.4161` | `0.5073` | `0.2858` | `18.61` |
| Baseline M1 (`Frozen ID`) | `G -> ID` | `0.2117` | `0.3869` | `0.5000` | `0.2929` | `24.09` |
| Komponen `(b)`: MT Only (`mt_pe3`) | `ID -> G` | `0.2993` | `0.5511` | `0.6387` | `0.4085` | `8.76` |
| Komponen `(b)`: MT Only (`mt_pe3`) | `G -> ID` | `0.3686` | `0.6241` | `0.7372` | `0.4788` | `8.39` |
| Komponen `(c)`: Dual-Target Adapter Only | `ID -> G` | `0.2822 +/- 0.0138` | `0.5888` | `0.7311` | `0.4182 +/- 0.0060` | `10.46` |
| Komponen `(c)`: Dual-Target Adapter Only | `G -> ID` | `0.3066 +/- 0.0097` | `0.6168` | `0.7445` | `0.4362 +/- 0.0067` | `14.60` |
| **Fused `(b) + (c)` (`w_mt = 0.65`)** | **`ID -> G`** | **`0.3516 +/- 0.0084`** | **`0.6521`** | **`0.7883`** | **`0.4841 +/- 0.0031`** | **`3.53`** |
| **Fused `(b) + (c)` (`w_mt = 0.65`)** | **`G -> ID`** | **`0.4015 +/- 0.0132`** | **`0.6655`** | **`0.7847`** | **`0.5139 +/- 0.0083`** | **`5.11`** |
| Referensi EN (`Frozen CLIP`) | `EN -> G` / `G -> EN` | `0.3869` / `0.4526` | `0.6788` / `0.7153` | `0.7737` / `0.8321` | `0.5123` / `0.5632` | `–` |

- **Biaya Pelatihan CPU**: rata-rata **`1.34 +/- 0.55 detik/seed`** (`15` epoch, total 3 seed **`~4.02 detik`** dari [`run_metadata.json`](./outputs/run_metadata.json)).
- **Sinergi Komponen**: Fusi `(b)+(c)` melampaui kedua komponen tunggalnya pada semua metrik—menekan *language gap* `ID -> G` dari `18.61 pp` menjadi **`3.53 pp`** (dengan `Recall@10 = 0.7883`, melampaui referensi `EN -> G` `0.7737`), serta menekan *gap* `G -> ID` dari `24.09 pp` menjadi **`5.11 pp`** (`Recall@1 = 0.4015`).

---

## 4. Dokumentasi & Diagram (`DOCS/`)

1. **Dokumentasi Pendalaman ([`DOCS/explaination/`](./DOCS/explaination/))**:
   - [`00_pipeline_dan_portabilitas.md`](./DOCS/explaination/00_pipeline_dan_portabilitas.md) — Pemisahan pipeline `M3/01 -> M3/02 -> M3/03 -> M3/04`, portabilitas dataset terkurasi `M3/01`, dan jaminan anti-leakage.
   - [`01_arsitektur_dual_target_dan_fusi_mt.md`](./DOCS/explaination/01_arsitektur_dual_target_dan_fusi_mt.md) — Formulasi matematis `DualTargetResidualAdapter`, Closed-Form Ridge Init, Dual-Target Loss, `mt_pe3`, dan fusi sferis.
   - [`02_analisis_uji_kasus_sulit_dan_etika.md`](./DOCS/explaination/02_analisis_uji_kasus_sulit_dan_etika.md) — Analisis kritis uji kasus sulit M3 (negasi, atribut, relasi, penanda budaya) dan keterbatasan arsitektur *dual-encoder*.

2. **Diagram Arsitektur & Pipeline ([`DOCS/DRAW.IO/Multimodal_M3.drawio`](./DOCS/DRAW.IO/Multimodal_M3.drawio))** *(monokrom sharp, MathJax native, 6 halaman)*:
   - Halaman 1: `1. Portable Data & MT Cache` — Resolver dataset portabel (`M3/01 -> M2/01 -> M1`), 4 cabang ekstraksi beku, dan validasi cache `SHA-256`.
   - Halaman 2: `2. Dual-Target Adapter (c)` — Dekomposisi `DualTargetResidualAdapter` (`395,393` parameter), Ridge Init, dan Dual-Target Loss (`E` + `T_EN`).
   - Halaman 3: `3. MT Ensemble & Fusion (b)+(c)` — Alur inferensi cabang `(c)` + cabang `(b)` (`opus-mt-id-en` + `mt_pe3`) dan *Weighted Spherical Fusion* tanpa memakai `T_EN`.
   - Halaman 4: `4. CV Tuning & Clean Refit` — Alur 5-Fold CV zero-leakage di `M3/02` (`N = 2.001`) menuju Protokol A Refit di `M3/03` dan evaluasi `M3/04` (`N = 274`).
   - Halaman 5: `5. 4-Way Eval & Breakdown` — Evaluasi 4 arah (`M = 274`) dan pemecahan komponen (`M1`, `b`, `c`, `b+c`).
   - Halaman 6: `6. M3 Hard-Case Evaluation` — Alur uji kasus sulit M3 (2-way softmax $\tau=0.07$), stress-test I2T, dan diagnosis objek tunggal vs relasi.

---

## 5. Cara Menjalankan Ulang

```bash
uv run jupyter nbconvert --to notebook --execute --inplace M3/03_Eksperimen_Penyejajaran_Fusi/01_final_run_dual_target_mt_fusion.ipynb
```

---

## Atribusi Data

Data menggunakan **SEA-VL Indonesian subset** berlisensi **CC BY-SA 4.0**, Cahyawijaya et al. (2025), ACL. Artefak turunan yang dibagikan memakai lisensi yang sama.
