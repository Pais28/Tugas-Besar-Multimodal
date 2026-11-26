# Analisis Uji Kasus Sulit dan Keterbatasan Arsitektur Dual-Encoder (M3)

Dokumen ini menganalisis hasil eksekusi aktual dari [`M3/04_Evaluasi_dan_Uji_Kasus_Sulit/01_evaluasi_dan_uji_kasus_sulit.ipynb`](../../../04_Evaluasi_dan_Uji_Kasus_Sulit/01_evaluasi_dan_uji_kasus_sulit.ipynb) untuk bagian uji kasus sulit dan analisis pada `laporan-m3.typ`. *(Catatan: bagian keterwakilan data dan draf etika berada pada cakupan Peran 1 di `M3/01_Data_dan_Etika_Data/`.)*

---

## 1. Ringkasan Temuan Uji Kasus Sulit (`val.csv`, 5 Pasangan Gambar Real)

Pengujian memakai sistem terbaik M3 (**Fused Dual-Target Adapter + Translation Prompt Ensemble `(b)+(c)`**, rata-rata 3 seed `[42, 123, 7]`) dengan probabilitas *2-way softmax* ($\tau = 0.07$):

1. **Uji T2I 10 Query Kontras (`8/10` Lolos, `2/10` Gagal)** — sumber: [`hard_cases_results.csv`](../../../04_Evaluasi_dan_Uji_Kasus_Sulit/metrics/hard_cases_results.csv):
   - **Berhasil kuat** pada penanda budaya yang distingtif (`4A` Pura Bali `0.7201`, `4B` Candi Yogyakarta `0.7151`), atribut warna & latar mencolok (`5A` Garuda merah indoor `0.9023`, `5B` penari putih outdoor `0.7415`, `2B` Gambyong kuning duduk `0.7387`), serta deskripsi objek menonjol (`3A` penari mengelilingi stupa `0.8855`, `1A` nasi dengan perkedel `0.6008`).
   - **Margin tipis** pada `2A` (`0.5231` vs `0.4769`) karena kedua gambar sama-sama menampilkan tiga penari Gambyong dan terjemahan `opus-mt-id-en` menerjemahkan *"Gambyong"* menjadi *"Gambir"*, sehingga pembedaan warna bertumpu pada cabang adapter dan kata warna semata.
   - **Gagal pada Kasus 1B (Negasi)**: query *"Hidangan nasi dengan lauk goreng, daun singkong, **tanpa** perkedel kentang"* justru memilih gambar yang **memiliki** perkedel (`P(benar) = 0.4149` vs `P(pengecoh) = 0.5851`).
   - **Gagal pada Kasus 3B (Relasi Spasial & Aksi Multi-Subjek)**: query *"Sepasang penari berbaju adat hitam berdiri saling mengangkat tangan sementara dua anak duduk di samping"* kalah tipis (`P(benar) = 0.4944` vs `P(pengecoh) = 0.5056`) oleh gambar tari Borobudur yang juga memuat orang berdiri dan anak-anak duduk.

2. **Stress-Test I2T Minimal-Pair pada Gambar Sama (`3/5` Lolos, `2/5` Gagal)** — sumber: [`hard_cases_i2t_minimal_pair.csv`](../../../04_Evaluasi_dan_Uji_Kasus_Sulit/metrics/hard_cases_i2t_minimal_pair.csv):
   - **Kasus 1 (Negasi murni, `svl_140083990`)**: `P("...dengan perkedel") = 0.4888` vs `P("...tanpa perkedel") = 0.5112` (**Gagal**). Perbedaan 1 kata fungsi (*dengan* vs *tanpa*) hampir tidak memisahkan skor kosinus (`0.3116` vs `0.3148`).
   - **Kasus 3 (Tukar Relasi & Pengikatan Atribut, `svl_140084416`)**: `P("biru duduk ... merah berdiri") = 0.4955` vs `P("merah duduk ... biru berdiri") = 0.5045` (**Gagal**). Kedua kalimat berisi kumpulan kata yang persis sama, hanya peran warna dan posenya ditukar.
   - **Kasus 2, 4, 5**: lolos (`0.6481`, `0.6258`, `0.7161`) karena terdapat perbedaan objek/penanda visual yang jelas.

---

## 2. Mengapa Objek Tunggal Lebih Mudah daripada Relasi & Negasi? (Keterbatasan *Dual-Encoder*)

Perbandingan langsung di [`hard_cases_single_vs_relation.csv`](../../../04_Evaluasi_dan_Uji_Kasus_Sulit/metrics/hard_cases_single_vs_relation.csv) memperlihatkan kontras tajam:
- Pada query berbasis **objek tunggal / entitas budaya ikonik** (*"Pura Ulun Danu Beratan di Bali"*, *"Kostum karnaval Garuda Merah bersayap emas"*, *"Miniatur stupa Candi Borobudur dengan penari"*), sistem menempatkan gambar benar di **peringkat 1–3 dari 275 gambar** (`P_2way = 0.766–0.863`).
- Namun begitu diuji dengan **negasi (`tanpa`)** atau **pertukaran relasi subjek–atribut** (Kasus 1 & Kasus 3), probabilitas runtuh mendekati tebakan acak (`0.415–0.496`).

**Akar arsitektural (*Dual-Encoder Bottleneck*)**:
1. **Penyematan terpisah (*independent encoding*)**: gambar $I$ dikompresi menjadi satu vektor global $e \in \mathbb{R}^{512}$ dan teks $c$ dikompresi terpisah menjadi satu vektor $z \in \mathbb{R}^{512}$ tanpa interaksi *cross-attention* antar-token teks dan *patch* gambar.
2. **Perilaku *bag-of-concepts***: fungsi *InfoNCE* kontrasif melatih encoder mengenali *keberadaan* konsep visual menonjol (mis. *perkedel*, *stupa*, *merah*, *biru*, *duduk*, *berdiri*), bukan struktur sintaksis negasi atau siapa yang mengenakan warna apa. Menyebut *"tanpa perkedel"* tetap mengaktifkan fitur *"perkedel"*.
3. **Artifak translasi pada istilah budaya**: pada cabang `(b)`, model `opus-mt-id-en` masih sesekali salah menerjemahkan istilah lokal (*"Gambyong"* $\to$ *"Gambir"*, *"stupa"* $\to$ *"stupida"*, *"Nasi padang"* $\to$ *"Field rice"*). Cabang adapter `(c)` membantu mengompensasi *error* leksikal ini untuk entitas budaya, tetapi tidak bisa menambal ketiadaan *cross-attention* lintas-modal.

---

## Atribusi Data

Data SEA-VL Indonesian subset (CC BY-SA 4.0), Cahyawijaya et al. (2025), ACL. Hasil turunan yang dibagikan memakai lisensi yang sama.
