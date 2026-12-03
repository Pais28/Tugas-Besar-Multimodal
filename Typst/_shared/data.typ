// =============================================================
//  Data tunggal proyek akhir (sumber kebenaran untuk semua dokumen)
//  Isi diturunkan dari tugas/proyek-akhir-tor.tex (TOR v1.0, 30 Okt 2026).
//  Bila TOR berubah, ubah di sini; semua instruksi ikut berubah.
// =============================================================

#let kursus = (
  kode: "IF25-40304",
  judul: "Pembelajaran Mesin Multimodal",
  sks: "3 SKS",
  prodi: "Program Studi Teknik Informatika",
  fakultas: "Fakultas Teknologi Industri",
  institusi: "Institut Teknologi Sumatera",
  dosen: "I Wayan Wiprayoga Wisesa",
  email: "wayan.wisesa@if.itera.ac.id",
  semester: "Ganjil 2026/2027",
)

#let peran = (
  (
    no: 1,
    nama: "Data dan Etika Data",
    artefak: "Kode pemeriksaan duplikat dan leakage, laporan kualitas dan keterwakilan data, penanganan lisensi dan atribusi, draf pernyataan etika.",
  ),
  (
    no: 2,
    nama: "Baseline dan Pipeline",
    artefak: "Kode end-to-end yang berjalan, skrip reproduksi, tabel hasil awal.",
  ),
  (
    no: 3,
    nama: "Eksperimen Penyejajaran/Fusi",
    artefak: "Matriks eksperimen, kode ablation, kurva hasil.",
  ),
  (
    no: 4,
    nama: "Evaluasi dan Uji Kasus Sulit",
    artefak: "Protokol evaluasi, tabel Recall@K/mAP, uji kasus sulit (M3), analisis kuantitatif.",
  ),
  (
    no: 5,
    nama: "Integrasi dan Koordinasi",
    artefak: "Laporan, slide presentasi, demo, README, log kontribusi.",
  ),
)

// Urutan tahapan untuk strip milestone.
// kunci: m0..m4, klinik, final
#let tahap = (
  (kunci: "m0", label: "M0", pertemuan: "P10"),
  (kunci: "m1", label: "M1", pertemuan: "P11"),
  (kunci: "m2", label: "M2", pertemuan: "P12"),
  (kunci: "m3", label: "M3", pertemuan: "P13"),
  (kunci: "m4", label: "M4", pertemuan: "P14"),
  (kunci: "klinik", label: "Klinik", pertemuan: "P14"),
  (kunci: "final", label: "Presentasi", pertemuan: "P15–16"),
)

#let milestone = (
  m0: (
    kode: "M0",
    pertemuan: "10",
    judul: "Proposal dan reproduksi baseline",
    fokus: "Membuka proyek dan menunjukkan kesiapan teknis kelompok. Hasilnya tidak perlu sempurna, tetapi arahnya harus jelas.",
    kumpul: "Proposal 1 halaman + angka baseline hasil reproduksi mandiri.",
    peran: (
      "Memeriksa bundel (duplikat, sebaran kategori) untuk proposal",
      "Reproduksi baseline",
      "Usul pendekatan dan hipotesis",
      "Menetapkan metrik dan cara menghitungnya",
      "Menyusun proposal, pernyataan integritas, pembagian kerja",
    ),
  ),
  m1: (
    kode: "M1",
    pertemuan: "11",
    judul: "Baseline pencarian lintas modal",
    fokus: "Membangun pipeline pencarian gambar dan teks yang berjalan dari ujung ke ujung, lalu mengukurnya pada split validasi.",
    kumpul: "Kode end-to-end yang berjalan + tabel Recall@K pada val.",
    peran: (
      "Laporan kualitas data",
      "Pipeline end-to-end",
      "Merancang varian M2",
      "Tabel Recall@K/mAP dan contoh gagal",
      "Menyatukan laporan M1",
    ),
  ),
  m2: (
    kode: "M2",
    pertemuan: "12",
    judul: "Perbandingan strategi penyejajaran dan fusi",
    fokus: "Memilih satu pendekatan utama untuk mempersempit language gap, lalu membandingkan sekurang-kurangnya dua varian terhadap baseline M1.",
    kumpul: "Laporan singkat dengan ≥ 2 varian + tabel perbandingan.",
    peran: (
      "Audit leakage untuk varian",
      "Mendukung pipeline varian",
      "Menjalankan varian dan ablation",
      "Tabel perbandingan dan analisis",
      "Menyatukan laporan M2",
    ),
  ),
  m3: (
    kode: "M3",
    pertemuan: "13",
    judul: "Uji kasus sulit, etika, dan atribusi",
    fokus: "Menilai kemampuan kelompok mengkritisi sistem yang dibangun, selain angka yang dicapai. Test set dibuka pada pertemuan ini.",
    kumpul: "Hasil uji kasus sulit + pernyataan limitasi, etika, dan atribusi.",
    peran: (
      "Keterwakilan data dan draf etika",
      "Mendukung uji kasus sulit",
      "Menguji kombinasi",
      "Uji kasus sulit",
      "Pernyataan etika final",
    ),
  ),
  m4: (
    kode: "M4",
    pertemuan: "14",
    judul: "Protokol evaluasi dan pengajuan test privat",
    fokus: "Menetapkan protokol evaluasi yang bebas leakage, membandingkan random split dengan grouped split, dan mengajukan prediksi test set satu kali.",
    kumpul: "Protokol evaluasi + prediksi pada test set privat.",
    peran: (
      "Pemeriksaan leakage akhir",
      "Skrip reproduksi final",
      "Membantu analisis hasil",
      "Protokol evaluasi dan pengajuan",
      "Laporan, README, log",
    ),
  ),
)

// Rubrik milestone M0–M4: 4 kriteria × tingkat 0–3, maks 12 → 5 poin.
#let rubrik-milestone = (
  (
    "Kelengkapan artefak",
    "Tidak ada",
    "Sebagian, tidak terdokumentasi",
    "Lengkap",
    "Lengkap dan rapi",
  ),
  (
    "Ketepatan teknis",
    "Tidak berjalan",
    "Berjalan dengan bantuan",
    "Berjalan mandiri",
    "Berjalan mandiri dan reproduksibel",
  ),
  (
    "Kualitas analisis",
    "Tidak ada",
    "Deskriptif",
    "Analitis",
    "Analitis dengan bukti kuantitatif",
  ),
  (
    "Disiplin tenggat",
    "Lewat > 1 minggu",
    "Lewat",
    "Tepat waktu",
    "Tepat waktu dan menindaklanjuti catatan Dosen Pengampu dari milestone sebelumnya (untuk M0: cukup tepat waktu)",
  ),
)

#let rubrik-laporan = (
  ("Kebenaran teknis dan reproduksibilitas: eksperimen berjalan dari nol mengikuti README, seed ditetapkan, angka dapat diverifikasi.", "5%"),
  ("Kedalaman analisis dan ablation study: pembandingan sebelum/sesudah, analisis language gap, pengujian leakage, dan pembahasan limitasi.", "5%"),
  ("Kualitas penulisan: struktur laporan runtut, tabel dan gambar rapi, klaim didukung angka.", "3%"),
  ("Etika dan atribusi: pernyataan limitasi, keterwakilan data, dan atribusi CC BY-SA 4.0 lengkap.", "2%"),
)

#let rubrik-presentasi = (
  ("Presentasi dan demo: alur jelas, demo berjalan, waktu 10 menit dipatuhi.", "4%"),
  ("Tanya jawab: penguasaan materi, kemampuan membela keputusan teknis, dan mengakui keterbatasan.", "3%"),
  ("Kontribusi individu: log mingguan lengkap, penilaian sebaya, dan ketepatan menjawab pertanyaan tertarget sesuai peran.", "3%"),
)

#let pendekatan-m2 = (
  "mengganti encoder multibahasa (misalnya model berbasis SigLIP atau multilingual CLIP yang lebih baru)",
  "prompt ensemble berbahasa Indonesia, termasuk terjemahan dan variasi templat",
  "melatih proyeksi/adapter kecil di atas representasi beku",
  "reranking dengan cross-encoder pada sejumlah kandidat teratas",
  "augmentasi data dengan terjemahan",
)

#let referensi = (
  "Cahyawijaya, S., et al. (2025). Crowdsource, Crawl, or Generate? Creating SEA-VL, a Multicultural Vision-Language Dataset for Southeast Asia. ACL.",
  "Radford, A., et al. (2021). Learning Transferable Visual Models From Natural Language Supervision. ICML.",
  "Carlsson, F., et al. (2022). Cross-lingual and Multilingual CLIP.",
  "Liang, P., Zadeh, A., & Morency, L.-P. (2023). Tutorial on Multimodal Machine Learning. ICML.",
  "Thakur, N., et al. (2021). BEIR: A Heterogeneous Benchmark for Zero-shot Evaluation of Information Retrieval Models. NeurIPS Datasets and Benchmarks.",
  "Pineau, J., et al. (2021). Improving Reproducibility in Machine Learning Research. JMLR.",
  "Gebru, T., et al. (2021). Datasheets for Datasets. Communications of the ACM.",
  "Bender, E. M., et al. (2021). On the Dangers of Stochastic Parrots: Can Language Models Be Too Big? FAccT.",
)
