# M3 / 04 — Evaluasi Lengkap & Uji Kasus Sulit (Peran 4)

Folder ini menyimpan seluruh hasil metrik 4 arah, uji kasus sulit, dan grafik yang dihasilkan secara reproduksibel oleh [`01_evaluasi_dan_uji_kasus_sulit.ipynb`](./01_evaluasi_dan_uji_kasus_sulit.ipynb) dari checkpoint bersih [`M3/03_Eksperimen_Penyejajaran_Fusi/outputs/`](../03_Eksperimen_Penyejajaran_Fusi/outputs/).

*(Catatan pembagian peran: keterwakilan data dan draf etika merupakan cakupan Peran 1 di `M3/01_Data_dan_Etika_Data/` dan sengaja tidak disentuh di folder ini.)*

---

## 1. Indeks Artefak

- **Notebook Evaluasi**: [`01_evaluasi_dan_uji_kasus_sulit.ipynb`](./01_evaluasi_dan_uji_kasus_sulit.ipynb)
- **Metrik ([`metrics/`](./metrics/))**:
  - [`metrics_all_seeds.csv`](./metrics/metrics_all_seeds.csv), [`metrics_summary.csv`](./metrics/metrics_summary.csv), [`component_breakdown.csv`](./metrics/component_breakdown.csv), [`language_gap_analysis.csv`](./metrics/language_gap_analysis.csv)
  - [`hard_cases_design.csv`](./metrics/hard_cases_design.csv), [`hard_cases_results.csv`](./metrics/hard_cases_results.csv), [`hard_cases_i2t_minimal_pair.csv`](./metrics/hard_cases_i2t_minimal_pair.csv), [`hard_cases_single_vs_relation.csv`](./metrics/hard_cases_single_vs_relation.csv)
  - [`evaluation_summary.json`](./metrics/evaluation_summary.json)
- **Grafik ([`figures/`](./figures/))**:
  - [`m3_component_breakdown.png`](./figures/m3_component_breakdown.png)
  - [`m3_hard_cases_probabilities.png`](./figures/m3_hard_cases_probabilities.png)

---

## 2. Ringkasan Metrik 4 Arah (`val.csv`, $N = 275$, Mean ± Std atas 3 Seed)

| Konfigurasi | `ID -> G` R@1 | `ID -> G` R@10 | `ID -> G` mAP@10 | `G -> ID` R@1 | `G -> ID` R@10 | `G -> ID` mAP@10 | Gap `T->G` / `G->T` (pp) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline M1 (`Frozen ID`) | `0.1964` | `0.5055` | `0.2834` | `0.2145` | `0.5055` | `0.2932` | `18.18` / `22.91` |
| Komponen `(b)`: MT Only | `0.2945` | `0.6400` | `0.4076` | `0.3709` | `0.7455` | `0.4840` | `8.36` / `7.27` |
| Komponen `(c)`: Dual-Target Adapter Only | `0.2933 ± 0.0042` | `0.7345` | `0.4280 ± 0.0018` | `0.3115 ± 0.0111` | `0.7491` | `0.4421 ± 0.0068` | `8.49` / `13.21` |
| **Fused `(b) + (c)` (`w_mt = 0.65`)** | **`0.3576 ± 0.0076`** | **`0.7903`** | **`0.4917 ± 0.0041`** | **`0.3976 ± 0.0076`** | **`0.7842`** | **`0.5179 ± 0.0037`** | **`2.06` / `4.61`** |
| Referensi EN (`Frozen CLIP`) | `0.3782` | `0.7709` | `0.5057` | `0.4436` | `0.8327` | `0.5579` | `–` |

---

## 3. Tabel Siap Pakai untuk `laporan-m3.typ`

### A. Rancangan Uji Kasus Sulit (5 Pasangan Gambar Real `val.csv`)

| # | Gambar (`image_id`) | Jenis kasus | Query A | Query B |
|---|---|---|---|---|
| 1 | `svl_140083990` / `svl_140084514` | Negasi | Hidangan nasi dengan lauk goreng, daun singkong, dan perkedel kentang | Hidangan nasi dengan lauk goreng, daun singkong, tanpa perkedel kentang |
| 2 | `svl_140084408` / `svl_140084661` | Atribut (Warna & Pose) | Tiga penari Gambyong berkostum hijau dengan selendang oranye sedang berdiri | Tiga penari Gambyong berkostum kuning dengan selendang hijau sedang duduk |
| 3 | `svl_140084416` / `svl_140084469` | Relasi Spasial & Aksi | Para penari berbaju biru duduk mengelilingi miniatur stupa sementara satu penari berbaju merah berdiri di belakang stupa | Sepasang penari berbaju adat hitam berdiri saling mengangkat tangan sementara dua anak duduk di samping |
| 4 | `svl_140084807` / `svl_144425377` | Penanda Budaya | Kompleks pura Hindu beratap meru bertingkat khas Bali di tepi danau | Kompleks candi batu Hindu menjulang khas Yogyakarta di pelataran terbuka |
| 5 | `svl_141004368` / `svl_140084668` | Atribut & Komposisi | Satu peserta karnaval berkostum Garuda merah dan sayap emas mengibaskan kain di dalam ruangan | Sekelompok penari karnaval berkostum putih dan batik berbaris berdiri di luar ruangan |

### B. Hasil Probabilitas 10 Query (2-Way Softmax $\tau = 0.07$, Mean 3 Seed)

| # | Query | P(kandidat benar) | P(pengecoh) | Lolos? |
|---|---|---:|---:|---|
| 1A | Hidangan nasi dengan lauk goreng, daun singkong, dan perkedel kentang | `0.6008` | `0.3992` | Ya |
| 1B | Hidangan nasi dengan lauk goreng, daun singkong, **tanpa** perkedel kentang | `0.4149` | `0.5851` | **Tidak** |
| 2A | Tiga penari Gambyong berkostum hijau dengan selendang oranye sedang berdiri | `0.5231` | `0.4769` | Ya |
| 2B | Tiga penari Gambyong berkostum kuning dengan selendang hijau sedang duduk | `0.7387` | `0.2613` | Ya |
| 3A | Para penari berbaju biru duduk mengelilingi miniatur stupa sementara satu penari berbaju merah berdiri di belakang stupa | `0.8855` | `0.1145` | Ya |
| 3B | Sepasang penari berbaju adat hitam berdiri saling mengangkat tangan sementara dua anak duduk di samping | `0.4944` | `0.5056` | **Tidak** |
| 4A | Kompleks pura Hindu beratap meru bertingkat khas Bali di tepi danau | `0.7201` | `0.2799` | Ya |
| 4B | Kompleks candi batu Hindu menjulang khas Yogyakarta di pelataran terbuka | `0.7151` | `0.2849` | Ya |
| 5A | Satu peserta karnaval berkostum Garuda merah dan sayap emas mengibaskan kain di dalam ruangan | `0.9023` | `0.0977` | Ya |
| 5B | Sekelompok penari karnaval berkostum putih dan batik berbaris berdiri di luar ruangan | `0.7415` | `0.2585` | Ya |

### C. Stress-Test I2T Minimal-Pair (Gambar Sama: Negasi & Tukar Relasi)

| Kasus | `image_id` | Jenis kasus | P(caption benar) | P(caption pengecoh) | Lolos? |
|---|---|---|---:|---:|---|
| 1 | `svl_140083990` | Negasi (`dengan` vs `tanpa` perkedel) | `0.4888` | `0.5112` | **Tidak** |
| 2 | `svl_140084408` | Atribut (`hijau+oranye berdiri` vs `oranye+hijau duduk`) | `0.6481` | `0.3519` | Ya |
| 3 | `svl_140084416` | Relasi (`biru duduk & merah berdiri` vs tukar peran) | `0.4955` | `0.5045` | **Tidak** |
| 4 | `svl_140084807` | Penanda Budaya (`Pura Ulun Danu Bali` vs `Prambanan DIY`) | `0.6258` | `0.3742` | Ya |
| 5 | `svl_141004368` | Atribut & Komposisi (`dengan sayap emas indoor` vs `tanpa sayap outdoor`) | `0.7161` | `0.2839` | Ya |

---

## Atribusi Data

Data SEA-VL Indonesian subset (CC BY-SA 4.0), Cahyawijaya et al. (2025), ACL. Hasil turunan yang dibagikan memakai lisensi yang sama.
