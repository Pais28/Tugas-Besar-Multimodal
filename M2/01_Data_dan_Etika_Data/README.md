# Audit Protokol Tuning dan Kebocoran M2

Folder ini berisi script audit untuk milestone M2 (Peran 1: Data dan Etika
Data). Script ini menjawab dua pertanyaan:

1. Apakah tuning M2 benar-benar bebas dari `val.csv`?
2. Seberapa besar kebocoran yang masih dibawa bundel M1 ke dalam eksperimen M2?

Semua angka dihitung dari artefak nyata, bukan dari narasi README eksperimen.
Sumbernya:

```
M1/02_Baseline_dan_Pipeline/bundle-mahasiswa/      train.csv + val.csv
M2/02_Baseline_dan_Pipeline/                       baseline untuned
M2/03_Eksperimen_Penyejajaran_Fusi/TUNE_EXPERIMENT/  hasil tuning
```

## Menjalankan

Dari root repo `Tugas-Besar-Multimodal`:

```powershell
uv run python M2/01_Data_dan_Etika_Data/audit_m2.py --check
```

Atau dari dalam folder ini:

```powershell
uv run python audit_m2.py --check
```

Exit code `0` berarti seluruh klaim protokol dan angka cocok. Tanpa `--check`,
script tetap menulis output tetapi tidak membandingkan dengan angka acuan.

| Opsi | Fungsi |
| :--- | :--- |
| `--check` | Cetak `[PASS]`/`[FAIL]` untuk 26 angka dan klaim protokol |
| `--m1-dir` | Pakai folder bundel M1 lain |
| `--out-dir` | Ganti folder output (default: `outputs/` di folder ini) |
| `--refresh-cache` | Hitung ulang fingerprint gambar, abaikan cache M1 |
| `--skip-images` | Lewati hashing gambar (pemeriksaan citra akan gagal) |

Fingerprint gambar memakai cache bersama di
`M1/01_Data_dan_Etika_Data/outputs/m1_images_cache.csv`. Dengan begitu 2.347
gambar tidak di-hash ulang setiap kali M2 dijalankan.

## Alur script

| Blok | Yang dihitung |
| :--- | :--- |
| `[0]` | Fingerprint gambar (dHash 64 bit dari 4 rotasi + MD5), memakai cache M1 |
| `[1]` | Provenance: SHA-256 `train.csv`/`val.csv` dan jumlah baris pada 24 manifest cache/tuning |
| `[2]` | Kemurnian seleksi: jumlah trial, 5 fold CV, ada tidaknya kolom metrik `val` |
| `[3]` | Early stopping baseline untuned: apakah memakai `val_loss` di `val.csv` |
| `[4]` | Evaluasi akhir: split mana yang dievaluasi setiap metadata run |
| `[5]` | Kebocoran bundel M1: caption identik ID/EN, caption mirip, dHash <= 6, sesi burst, neraca kontaminasi |
| `[6]` | Dampak metrik: delta R@1 untuned vs tuned per varian dan arah retrieval |
| `[7]` | Register temuan bernomor M2-01 sampai M2-12 |
| Akhir | Rincian 20 baris val yang bocor dan verifikasi 26 angka (`--check`) |

## Output

Semua ditulis ke `M2/01_Data_dan_Etika_Data/outputs/`:

| Berkas | Isi |
| :--- | :--- |
| `m2_ringkasan.json` | Ringkasan semua blok, termasuk 20 baris val terkontaminasi |
| `m2_provenance.csv` | SHA-256 dan jumlah baris pada 24 manifest |
| `m2_tuning_trials.csv` | Trial per varian, 5 fold, kolom metrik yang dipakai |
| `m2_early_stopping.csv` | Bukti baseline untuned memakai `val_loss` |
| `m2_heldout.csv` | Split evaluasi setiap metadata run |
| `m2_metric_delta.csv` | Delta R@1 untuned vs tuned per arah retrieval |
| `m2_baseline_folder.csv` | Deteksi folder `M2/02` yang tertimpa versi tuned |
| `m2_caption_identik_id.csv` / `_en.csv` | Kelompok caption identik pada bundel M1 |
| `m2_caption_mirip.csv` | Pasangan caption mirip dengan rasio ID dan EN |
| `m2_citra_mirip.csv` | Pasangan dHash <= 6 lintas split |
| `m2_citra_mirip_intra.csv` | Pasangan dHash <= 6 intra-split |
| `m2_sesi_delta2.csv` | Pasangan sesi burst delta <= 2 detik |
| `m2_neraca_leakage.csv` | Neraca kontaminasi per kanal |
| `m2_val_terkontaminasi.csv` | Rincian 20 baris val bocor, kanal dan pasangannya |
| `m2_register_temuan.csv` | Daftar temuan bernomor |
| `m2_galeri_citra_mirip.html` | Galeri visual pasangan near-duplicate |

### Kolom `m2_val_terkontaminasi.csv`

Satu baris per citra `val` yang tercemar. Kolom pentingnya:

- `kanal`: jalur kebocoran, misalnya `caption_id;caption_en;citra_dhash6`
- `n_kanal`: jumlah jalur yang aktif
- `caption_id_sama`, `train_id_caption_id`: teks ID yang sama dan pasangannya di train
- `caption_en_sama`, `train_id_caption_en`: versi EN
- `caption_mirip_rasio`, `train_id_caption_mirip`: kemiripan >= 0,90 non-identik
- `citra_hamming`, `train_id_citra`: pasangan citra dengan Hamming terkecil

## Angka yang diverifikasi (26 pemeriksaan)

| Pemeriksaan | Nilai |
| :--- | ---: |
| Manifest cache + metadata tuning | 24 |
| SHA-256 cocok dengan berkas M1 | 24/24 |
| Trial Varian A / B / C | 60 / 61 / 61 |
| Kolom metrik `val.csv` di file trial | 0 |
| CV pada `train.csv` | 5 fold, 3/3 varian |
| Evaluasi akhir pada `val` | 6/6 metadata |
| Early stopping untuned pakai `val_loss` | 3/3 varian |
| Varian A G->ID R@1 untuned -> tuned | 33,45% -> 31,27% |
| Teks `caption_id` muncul di train dan val | 10 teks unik |
| Teks `caption_en` muncul di train dan val | 10 teks unik |
| Baris val bocor via `caption_id` | 11 baris |
| Baris val bocor via `caption_en` | 11 baris |
| Union baris val via caption | 12 baris unik |
| Barong `svl_143496781` (caption beda, citra sama) | dHash 0 vs `svl_141004060` |
| Pasangan dHash <= 6 lintas split | 6 pasangan |
| Val terkontaminasi langsung | 20 baris (7,273%), N_eff 255 |
| Galat baku R@1 | +/- 3,131 pp |
| Union langsung + sesi burst delta <= 2 | 173 baris, N_eff 102 |
| Folder `M2/02` identik dengan versi tuned | 3/3 varian |

## Temuan 10 caption identik lintas split

Cara mendapatkannya:

1. Ambil `train.csv` dan `val.csv` dari bundel M1 yang dipakai M2.
2. Normalisasi caption dengan `strip().lower()`, lalu kelompokkan teks yang sama.
3. Tandai kelompok yang punya baris di `train` sekaligus `val`.
4. Untuk citra, hitung dHash 64 bit dari 4 rotasi dan cari pasangan dengan
   Hamming <= 6. Hamming 0 berarti citra sama secara perseptual.

Hasilnya 10 teks `caption_id` dan 10 teks `caption_en` muncul di dua split.
Teks `caption_id`-nya:

1. `mie gacoan, mie pedas populer di indonesia`
2. `monumen solidaritas asia afrika adalah monumen yang terletak di kota bandung, jawa barat untuk memperingati konferensi asia afrika tahun 1955`
3. `pantai wohkudu, pantai yang terletak di antara dua tebing di pesisir selatan pulau jawa`
4. `relief candi prambanan, candi umat hindu`
5. `taman nasional bromo tengger semeru`
6. `bakso, jenis bola daging yang lazim ditemukan pada masakan indonesia`
7. `barang-barang antik tradisional di pasar tradisional`
8. `coto makassar dengan kuah putih`
9. `desa adat sade di pulau lombok, desa adat suku sasak yang masih mempertahankan rumah dan arsitektur tradisional suku sasak`
10. `kompleks candi prambanan, candi umat hindu di yogyakarta`

Jumlah baris val: 11 lewat `caption_id`, 11 lewat `caption_en`, union 12 baris
karena `svl_142113168` hanya bocor lewat ID dan `svl_147525795` hanya lewat EN.

Contoh caption berbeda tetapi citra sama:

| Split | Image ID | Caption |
| :--- | :--- | :--- |
| train | `svl_141004060` | Ini adalah tarian barong dari Bali |
| val | `svl_143496781` | Tarian barong menceritakan tentang mitologis gambaran binatang yang memiliki kekuatan gaib dan dianggap dapat melindungi manusia. |

Keduanya punya dHash identik (Hamming 0). Jadi kebocoran tidak hanya lewat
caption, tetapi juga lewat citra yang sama dengan teks berbeda.

## Dampak metrik

Delta R@1 tuned dikurangi untuned, dalam poin persen:

| Varian | G->ID | ID->G | G->EN | EN->G |
| :--- | ---: | ---: | ---: | ---: |
| A linear projection | -2,18 | +4,73 | 0,00 | 0,00 |
| B residual bottleneck | -2,06 | +1,82 | 0,00 | 0,00 |
| C linear projection + residual BN | +4,36 | +5,94 | 0,00 | 0,00 |

Arah EN tidak berubah karena teks EN hanya dipakai sebagai target tetap, bukan
sisi yang dituning pada eksperimen ini.

## Catatan

- Folder `M2/02_Baseline_dan_Pipeline/outputs/` sudah tertimpa metrik tuned.
  Baseline untuned yang sah ada di
  `M2/03_Eksperimen_Penyejajaran_Fusi/TUNE_EXPERIMENT/outputs/<variant>/metrics_summary.csv`.
  Script mendeteksi kondisi ini dan melaporkannya sebagai M2-11.
- `33,45%` dan `31,27%` adalah persen. CSV menyimpan pecahan `0,3345` dan
  `0,3127`, script mengalikannya sebelum membandingkan.
- Baseline untuned memakai `val_loss` untuk early stopping, sehingga angka
  untuned tidak sepenuhnya held-out. Ini temuan M2-05, bukan pelanggaran
  tuning, karena seleksi konfigurasi tetap hanya memakai CV `train.csv`.
- Peta lengkap klaim panduan ujian ada di
  `M3/01_Data_dan_Etika_Data/BUKTI_PANDUAN.md`.
