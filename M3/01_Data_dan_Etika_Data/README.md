# M3/01 — Data Terkurasi, Audit Keterwakilan, dan Draf Etika (Peran 1)

Folder ini berisi dataset terkurasi M3 (`train.csv`, `val.csv`), notebook audit keterwakilan & anti-leakage, artefak tabel/grafik audit, serta draf 1 halaman Pernyataan Etika & Limitasi untuk `pernyataan-etika.typ`.

> **Integrasi Pipeline (`01 -> 02 -> 03 -> 04`):** Karena `train.csv` dan `val.csv` tersedia di folder ini, fungsi `resolve_data_root()` di `M3/02`, `M3/03`, dan `M3/04` otomatis memprioritaskan dataset terkurasi `M3/01` dan melakukan invalidasi cache berbasis `SHA-256`. Berkas gambar tetap direferensikan dari bundel M1 (`0` gambar hilang).

---

## Daftar Berkas

- Dataset terkurasi (Peran 1): [`train.csv`](train.csv) (`N = 2.001`), [`val.csv`](val.csv) (`N = 274`) — **tidak menyentuh `test set`**.
- Notebook audit: [`01_audit_keterwakilan_dan_etika.ipynb`](01_audit_keterwakilan_dan_etika.ipynb)
- Draf 1 halaman untuk `pernyataan-etika.typ`: [`draf_pernyataan_etika.md`](draf_pernyataan_etika.md)
- Artefak audit (`outputs/`):
  - [`outputs/curation_diff_vs_m1.csv`](outputs/curation_diff_vs_m1.csv) — perbandingan anti-leakage & kurasi `M1 -> M3/01`
  - [`outputs/category_distribution.csv`](outputs/category_distribution.csv) — sebaran 11 kategori budaya (`train` vs `val`)
  - [`outputs/region_representation.csv`](outputs/region_representation.csv) — sebaran wilayah eksplisit pada caption
  - [`outputs/language_representation.csv`](outputs/language_representation.csv) — sebaran `native_lang`
  - [`outputs/audit_summary.json`](outputs/audit_summary.json) — ringkasan angka terstruktur
  - [`outputs/m3_data_representation_audit.png`](outputs/m3_data_representation_audit.png) — grafik 2-panel kategori & keterwakilan wilayah

---

## Ringkasan Audit Anti-Leakage & Kurasi (`M1` -> `M3/01`)

| Aspek | M1 Asli | `M3/01` Terkurasi | Catatan |
| :--- | :---: | :---: | :--- |
| Baris `train` / `val` (Total) | `2.072` / `275` (`2.347`) | **`2.001` / `274` (`2.275`)** | `-70` duplikat/overlap train, `-2` duplikat val, `+1` `alat musik` (`svl_147562903`) dipindah `train -> val` |
| Kebocoran `M1 val -> M3 train` | — | **`0`** | Tidak ada satu pun data `val` lama masuk ke `train` baru |
| Overlap `image_id` & `file` lintas split | `0` | **`0`** | Disjoint penuh |
| Duplikat gambar lintas split (`dHash <= 4`) | `1` pasang (`svl_141004060` vs `svl_143496781`) | **`0`** | Leakage visual dibersihkan |
| Overlap `caption_id` / `caption_en` lintas split | `10` / `10` | **`0` / `0`** | Leakage teks lintas split dibersihkan |
| Duplikat `caption_id` internal (`train` / `val`) | `49` / `1` | **`0` / `0`** | Bebas duplikat internal |
| Perbaikan `category` | `0` | **`343`** | Reklasifikasi dari `lain-lain` (`446 -> 213`) ke kategori spesifik |
| Perbaikan `caption_id` / `caption_en` | `0` | **`23` / `15`** | Perbaikan teks salah bahasa, typo, dan spasi ganda |

*(Catatan minor metadata: `width`/`height` pada `svl_147770359` di `val.csv` tertulis `682x1024` dibanding ukuran berkas aktual `1024x682`; tidak memengaruhi pelatihan/evaluasi karena pipeline membaca dimensi gambar langsung dari berkas.)*

---

## Ringkasan Temuan Keterwakilan (`N = 2.275`)

1. **Dominasi Kategori Kuliner & Kelangkaan Kelas Minoritas**:
   - `kuliner` mendominasi **`1.093` gambar (`48,04%`)** (`959` train, `134` val), diikuti `tarian` (`268`, `11,78%`) dan `arsitektur/bangunan` (`229`, `10,07%`).
   - Kategori paling langka adalah `alat musik` (**`4` gambar / `0,18%`**: `3` train, `1` val), diikuti `upacara/ritual` (`36`, `1,58%`) dan `flora/fauna` (`49`, `2,15%`).
2. **Ketimpangan Wilayah Geografis**:
   - Dari `975` entri (`42,86%`) yang menyebut penanda wilayah secara eksplisit (sisanya `1.300` / `57,14%` bersifat umum/nasional), **Jawa (`453`) + Bali (`126`) + DKI Jakarta/Betawi (`117`) menyumbang `685` entri unik (`70,26%` dari seluruh entri berwilayah)**.
   - Sumatra menyumbang `206` entri (`9,05%` total dataset).
   - Gabungan seluruh **Indonesia Tengah & Timur** — Sulawesi (`48`), Nusa Tenggara (`19`), Kalimantan (`17`), Maluku (`6`), dan Papua (`2`) — hanya berjumlah **`91` entri unik (`9,33%` dari entri berwilayah; `4,00%` total dataset)**. **Maluku (`0` di `val`)** dan **Papua (`0` di `val`)** tidak teruji sama sekali pada split validasi.
3. **Keterwakilan Bahasa (`native_lang`)**:
   - `Indonesian (ind)` = **`2.265` (`99,56%`)**, `Javanese (jav)` = **`10` (`0,44%`)**, dan **`0`** bahasa daerah lain (Sunda, Minangkabau, Batak, Bali, Bugis, Dayak, bahasa-bahasa Maluku/Papua).

![Audit Keterwakilan M3/01](outputs/m3_data_representation_audit.png)

---

## Atribusi dan Lisensi

Data SEA-VL Indonesian subset (CC BY-SA 4.0), Cahyawijaya et al. (2025), ACL. Seluruh turunan yang dibagikan memakai lisensi **CC BY-SA 4.0** yang sama.
