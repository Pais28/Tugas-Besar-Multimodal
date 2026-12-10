# Audit Kualitas Data M1

Folder ini berisi script audit untuk milestone M1 (Peran 1: Data dan Etika
Data). Script membaca bundel asli dari LMS, menghitung ulang semua temuan
kualitas dan kebocoran, lalu menulis bukti dalam bentuk CSV, JSON, dan galeri
HTML.

Tidak ada angka yang ditulis manual. Semua nilai dihitung dari `train.csv`,
`val.csv`, dan berkas gambar di bundel.

## Sumber data

```
M1/02_Baseline_dan_Pipeline/bundle-mahasiswa/
├── train.csv       2.072 baris
├── val.csv           275 baris
├── images/         2.347 berkas JPG
├── ATTRIBUTION.md
└── README.txt
```

Bundel ini adalah SEA-VL Indonesian subset (`KORIKA-AI/sea-vl_crowdsourcing_id`)
dengan lisensi CC BY-SA 4.0.

## Menjalankan

Dari root repo `Tugas-Besar-Multimodal`:

```powershell
uv run python M1/01_Data_dan_Etika_Data/audit_m1.py --check
```

Atau dari dalam folder ini:

```powershell
uv run python audit_m1.py --check
```

Exit code `0` berarti seluruh angka cocok dengan laporan M1. Tanpa `--check`,
script tetap menulis output tetapi tidak membandingkan dengan angka acuan.

| Opsi | Fungsi |
| :--- | :--- |
| `--check` | Cetak `[PASS]`/`[FAIL]` untuk 23 angka laporan |
| `--m1-dir` | Pakai folder bundel lain, misalnya salinan di luar repo |
| `--out-dir` | Ganti folder output (default: `outputs/` di folder ini) |
| `--refresh-cache` | Hitung ulang fingerprint gambar, abaikan cache |
| `--skip-images` | Lewati hashing gambar (pemeriksaan citra akan gagal) |

Cache fingerprint disimpan di `outputs/m1_images_cache.csv` dan dipakai
bersama oleh M2 dan M3 supaya 2.347 gambar tidak di-hash tiga kali.

## Alur script

| Blok | Yang dihitung |
| :--- | :--- |
| `[0]` | Fingerprint tiap gambar: lebar, tinggi, MD5 byte, MD5 piksel, dan dHash 64 bit dari 4 rotasi |
| `[1]` | Integritas dasar: jumlah baris, 14 kolom, sel kosong, overlap `image_id`/`file`/MD5, duplikat caption internal |
| `[2]` | Caption identik dengan definisi laporan M1 (`strip().lower()`), dipisah kanal ID dan EN |
| `[3]` | Caption mirip lintas split dengan `SequenceMatcher`, ambang kandidat 0,85 dan utama 0,90 |
| `[4]` | Pasangan citra near-duplicate dHash <= 6 sadar rotasi, dipisah lintas split dan intra-split |
| `[5]` | Pasangan sesi burst lintas split (delta waktu foto <= 2 detik) |
| `[6]` | Neraca kontaminasi per kanal, union langsung, N_eff, dan galat baku R@1 |
| `[7]` | Sebaran kategori, lokasi, pulau, rasio aspek, dan resolusi minimum |
| `[8]` | Register temuan bernomor M1-01 sampai M1-14 |
| Akhir | Verifikasi 23 angka laporan (`--check`) |

## Output

Semua ditulis ke `M1/01_Data_dan_Etika_Data/outputs/`:

| Berkas | Isi |
| :--- | :--- |
| `m1_ringkasan.json` | Ringkasan semua blok dan angka |
| `m1_images.csv` | Fingerprint 2.347 gambar (dimensi, MD5 byte, MD5 piksel, 4 dHash) |
| `m1_images_cache.csv` | Cache fingerprint, dipakai bersama M2 dan M3 |
| `m1_caption_identik.csv` | Gabungan kelompok caption identik |
| `m1_caption_identik_id.csv` / `_en.csv` | Kelompok caption identik per kanal |
| `m1_caption_mirip.csv` | Pasangan caption mirip lintas split dengan rasio |
| `m1_citra_mirip.csv` | Pasangan dHash <= 6 lintas split |
| `m1_citra_mirip_intra.csv` | Pasangan dHash <= 6 intra-split |
| `m1_sesi_delta2.csv` | Pasangan sesi burst lintas split |
| `m1_neraca_leakage.csv` | Neraca kontaminasi per kanal |
| `m1_kontaminasi_val.csv` | Status kontaminasi tiap baris val |
| `m1_distribusi.csv` | Sebaran kategori, lokasi, dan pulau |
| `m1_aspek.csv` | Rasio aspek dan resolusi |
| `m1_kategori_tidak_konsisten.csv` | Caption sama dengan kategori berbeda |
| `m1_register_temuan.csv` | Daftar temuan bernomor |
| `m1_galeri_citra_mirip.html` | Galeri visual pasangan near-duplicate |

## Angka yang diverifikasi (23 pemeriksaan)

| Pemeriksaan | Nilai |
| :--- | ---: |
| Baris train / val / total | 2.072 / 275 / 2.347 |
| Kolom CSV termasuk `split` | 14 (13 fitur + `split`) |
| Sel kosong | 0 |
| Kategori | 11 |
| Baris `lain-lain` | 446 (394 train + 52 val) |
| Duplikat `caption_id` train / val | 49 / 1 |
| Teks caption identik lintas split (ID / EN) | 10 / 10 |
| Baris lintas split ID / EN | 29 / 30 |
| Kelompok caption ID identik | 43 (33 intra-train, 10 lintas split) |
| Pasangan dHash <= 4 lintas split | 1 (`svl_141004060` vs `svl_143496781`, Hamming 0) |
| Pasangan dHash <= 6 lintas split | 6 |
| Caption mirip >= 0,90 | 33 pasangan |
| Sesi burst delta <= 2 | 290 pasangan |
| Val terkontaminasi langsung | 20 baris (7,273%), N_eff 255 |
| Rasio aspek ekstrem | 87 (29 sempit + 58 lebar) |
| Resolusi minimum | 165 px, 3 gambar di bawah 224 px |

## Catatan

- Anomali `svl_147770359` **tidak ada di bundel M1**. Di sini nilainya sudah
  `1024x682` dan mismatch lebar/tinggi = 0. Nilai tertukar `682x1024` muncul
  di `M3/01_Data_dan_Etika_Data/val.csv`.
- Dua ambang dHash berbeda: panduan M1 mengutip 1 pasang pada `<= 4`, sedangkan
  audit M2 memakai `<= 6` yang menghasilkan 6 pasang. Keduanya dilaporkan.
- `dHash` menangkap kemiripan struktur piksel, bukan kemiripan semantik.
- Peta lengkap klaim panduan ujian ada di
  `M3/01_Data_dan_Etika_Data/BUKTI_PANDUAN.md`.
