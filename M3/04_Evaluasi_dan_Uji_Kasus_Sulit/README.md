# M3 / 04 — Evaluasi Lengkap & Uji Kasus Sulit (Peran 4)

Folder ini menyimpan seluruh hasil metrik 4 arah, uji kasus sulit, dan grafik yang dihasilkan secara reproduksibel oleh [`01_evaluasi_dan_uji_kasus_sulit.ipynb`](./01_evaluasi_dan_uji_kasus_sulit.ipynb) dari dataset terkurasi [`M3/01_Data_dan_Etika_Data/`](../01_Data_dan_Etika_Data/) (`train = 2.001`, `val = 274`) dan checkpoint bersih [`M3/03_Eksperimen_Penyejajaran_Fusi/outputs/`](../03_Eksperimen_Penyejajaran_Fusi/outputs/).

*(Pembagian peran: keterwakilan data dan draf etika berada pada Peran 1 di [`M3/01_Data_dan_Etika_Data/`](../01_Data_dan_Etika_Data/).)*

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

## 2. Ringkasan Metrik 4 Arah (`M3/01/val.csv`, $N = 274$, Mean ± Std atas 3 Seed)

| Konfigurasi | `ID -> G` R@1 | `ID -> G` R@10 | `ID -> G` mAP@10 | `G -> ID` R@1 | `G -> ID` R@10 | `G -> ID` mAP@10 | Gap `T->G` / `G->T` (pp) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline M1 (`Frozen ID`) | `0.2007` | `0.5073` | `0.2858` | `0.2117` | `0.5000` | `0.2929` | `18.61` / `24.09` |
| Komponen `(b)`: MT Only | `0.2993` | `0.6387` | `0.4085` | `0.3686` | `0.7372` | `0.4788` | `8.76` / `8.39` |
| Komponen `(c)`: Dual-Target Adapter Only | `0.2822 ± 0.0138` | `0.7311` | `0.4182 ± 0.0060` | `0.3066 ± 0.0097` | `0.7445` | `0.4362 ± 0.0067` | `10.46` / `14.60` |
| **Fused `(b) + (c)` (`w_mt = 0.65`)** | **`0.3516 ± 0.0084`** | **`0.7883`** | **`0.4841 ± 0.0031`** | **`0.4015 ± 0.0132`** | **`0.7847`** | **`0.5139 ± 0.0083`** | **`3.53` / `5.11`** |
| Referensi EN (`Frozen CLIP`) | `0.3869` | `0.7737` | `0.5123` | `0.4526` | `0.8321` | `0.5632` | `–` |

---

## 3. Ringkasan Tabel Uji Kasus Sulit M3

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
| 1A | Hidangan nasi dengan lauk goreng, daun singkong, dan perkedel kentang | `0.6021` | `0.3979` | Ya |
| 1B | Hidangan nasi dengan lauk goreng, daun singkong, **tanpa** perkedel kentang | `0.4160` | `0.5840` | **Tidak** |
| 2A | Tiga penari Gambyong berkostum hijau dengan selendang oranye sedang berdiri | `0.5228` | `0.4772` | Ya |
| 2B | Tiga penari Gambyong berkostum kuning dengan selendang hijau sedang duduk | `0.7317` | `0.2683` | Ya |
| 3A | Para penari berbaju biru duduk mengelilingi miniatur stupa sementara satu penari berbaju merah berdiri di belakang stupa | `0.8871` | `0.1129` | Ya |
| 3B | Sepasang penari berbaju adat hitam berdiri saling mengangkat tangan sementara dua anak duduk di samping | `0.4949` | `0.5051` | **Tidak** |
| 4A | Kompleks pura Hindu beratap meru bertingkat khas Bali di tepi danau | `0.7299` | `0.2701` | Ya |
| 4B | Kompleks candi batu Hindu menjulang khas Yogyakarta di pelataran terbuka | `0.6785` | `0.3215` | Ya |
| 5A | Satu peserta karnaval berkostum Garuda merah dan sayap emas mengibaskan kain di dalam ruangan | `0.8982` | `0.1018` | Ya |
| 5B | Sekelompok penari karnaval berkostum putih dan batik berbaris berdiri di luar ruangan | `0.7333` | `0.2667` | Ya |

### C. Stress-Test I2T Minimal-Pair (Gambar Sama: Negasi & Tukar Relasi)

| Kasus | `image_id` | Jenis kasus | P(caption benar) | P(caption pengecoh) | Lolos? |
|---|---|---|---:|---:|---|
| 1 | `svl_140083990` | Negasi (`dengan` vs `tanpa` perkedel) | `0.5004` | `0.4996` | Ya *(nyaris 50:50, margin `+0.0007`)* |
| 2 | `svl_140084408` | Atribut (`hijau+oranye berdiri` vs `oranye+hijau duduk`) | `0.6487` | `0.3513` | Ya |
| 3 | `svl_140084416` | Relasi (`biru duduk & merah berdiri` vs tukar peran) | `0.4927` | `0.5073` | **Tidak** |
| 4 | `svl_140084807` | Penanda Budaya (`Pura Ulun Danu Bali` vs `Prambanan DIY`) | `0.6182` | `0.3818` | Ya |
| 5 | `svl_141004368` | Atribut & Komposisi (`dengan sayap emas indoor` vs `tanpa sayap outdoor`) | `0.7105` | `0.2895` | Ya |

### D. Perbandingan Objek Tunggal (`single_obj_query`) vs Relasi / Minimal-Pair

Sumber: [`hard_cases_single_vs_relation.csv`](./metrics/hard_cases_single_vs_relation.csv) (peringkat diukur terhadap seluruh galeri `val.csv` $N = 274$).

| Kasus | `image_id` | Query Objek Tunggal (`single_obj_query`) | Rank Objek Tunggal (dari 274) | P 2-Way Objek Tunggal | P I2T Minimal-Pair (Negasi/Relasi) | Lolos I2T? |
|---|---|---|---:|---:|---:|---|
| 1 | `svl_140083990` | Nasi padang dengan dendeng dan perkedel kentang | `8.00` | `0.4949` | `0.5004` | Ya *(nyaris 50:50)* |
| 2 | `svl_140084408` | Tiga penari Gambyong Jawa | `8.00` | `0.2890` | `0.6487` | Ya |
| 3 | `svl_140084416` | Miniatur stupa Candi Borobudur dengan penari | `3.67` | `0.8645` | `0.4927` | **Tidak** |
| 4 | `svl_140084807` | Pura Ulun Danu Beratan di Bali | `1.00` | `0.7591` | `0.6182` | Ya |
| 5 | `svl_141004368` | Kostum karnaval Garuda Merah bersayap emas | `1.00` | `0.8402` | `0.7105` | Ya |

---

## Atribusi Data

Data SEA-VL Indonesian subset (CC BY-SA 4.0), Cahyawijaya et al. (2025), ACL. Hasil turunan yang dibagikan memakai lisensi yang sama.
