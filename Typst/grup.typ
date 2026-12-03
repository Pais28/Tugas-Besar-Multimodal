// =============================================================
//  DATA KELOMPOK: isi sekali di sini, dipakai semua templat.
//  Nomor kelompok dua digit ("03"), nama kelompok, dan lima anggota.
//  Peran (1–5) dikunci pada M0; lihat tabel peran di instruksi M0.
// =============================================================
#let grup = (
  nomor: "07",
  nama: "Nama kelompok",
  anggota: (
    (nama: "Nama lengkap", nim: "NIM", peran: 1),
    (nama: "Nama lengkap", nim: "NIM", peran: 2),
    (nama: "Nama lengkap", nim: "NIM", peran: 3),
    (nama: "Nama lengkap", nim: "NIM", peran: 4),
    (nama: "Nama lengkap", nim: "NIM", peran: 5),
  ),
)
