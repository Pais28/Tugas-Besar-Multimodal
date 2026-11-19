# Arsitektur, Prompt Ensemble, Loss, dan Formula Evaluasi

Dokumen ini merinci seluruh formula matematis yang digunakan di [`M2/03_Eksperimen_Penyejajaran_Fusi`](../../).

---

## 1. Representasi Dasar (Frozen Encoders M1)

Diberikan $N$ pasangan gambar–caption $(I_i, c_i^{\text{ID}}, c_i^{\text{EN}})$:
- Image encoder `sentence-transformers/clip-ViT-B-32` menghasilkan embedding gambar ter-normalisasi $L_2$:
  $$e_i = \frac{\phi_{\text{img}}(I_i)}{\|\phi_{\text{img}}(I_i)\|_2} \in \mathbb{R}^{512}$$
- Text encoder Inggris (dari model CLIP yang sama) menghasilkan:
  $$t_i^{\text{EN}} = \frac{\phi_{\text{en}}(c_i^{\text{EN}})}{\|\phi_{\text{en}}(c_i^{\text{EN}})\|_2} \in \mathbb{R}^{512}$$
- Text encoder Indonesia `sentence-transformers/clip-ViT-B-32-multilingual-v1` menghasilkan embedding awal $t_i^{\text{ID}} \in \mathbb{R}^{512}$.

Seluruh bobot encoder di atas **dibekukan** (`requires_grad=False`, mode `eval`).

---

## 2. Formulasi Prompt Ensemble (`none`, `pe5_baseline`, `pe_cultural`)

Untuk kumpulan $K$ template $\{T_k\}_{k=1}^K$ dengan bobot $\{w_k\}_{k=1}^K$ ($\sum_k w_k = 1$), embedding prompt ensemble untuk caption $c_i$ dihitung sebagai:

$$\tilde{t}_i = \sum_{k=1}^{K} w_k \cdot \frac{\phi_{\text{id}}(T_k(c_i))}{\|\phi_{\text{id}}(T_k(c_i))\|_2}, \qquad t_i^{\text{ID}} = \frac{\tilde{t}_i}{\max(\|\tilde{t}_i\|_2, 10^{-8})}$$

Tiga mode yang dibandingkan di notebook:
1. **`none`**: $K=1$, hanya caption asli $c_i$ tanpa template.
2. **`pe5_baseline`**: $K=5$, bobot seragam $w_k = 0.2$ untuk template `02_*` (`"{caption}"`, `"Gambar ini menunjukkan {caption}"`, `"Foto dari {caption}"`, `"Ini adalah {caption}"`, `"Pemandangan {caption}"`).
3. **`pe_cultural`**: $K=4$, bobot $w = [0.4, 0.2, 0.2, 0.2]$ untuk:
   - `"{caption}"`
   - `"Foto {caption}"` (kondisional)
   - `"Gambar {caption}"` (kondisional)
   - `"{caption}, budaya Indonesia"`

Pada mode `pe_cultural`, penerapan prefiks kondisional `format_conditional_prompts` melewatkan template prefiks jika $c_i$ sudah diawali kata visual (`foto `, `sebuah foto`, `gambar `, `pemandangan `, `potret `, `ini adalah`, `suasana `) untuk mencegah duplikasi seperti `"Foto dari foto candi..."`, serta menghapus `"Pemandangan ..."` yang tidak sesuai untuk kategori kuliner/objek.

---

## 3. Arsitektur Adapter (Dikunci Identik dengan `02_*`)

Untuk vektor input $x = t_i^{\text{ID}} \in \mathbb{R}^{d}$ dengan $d = 512$ dan normalisasi $L_2$: $\text{Norm}(u) = \frac{u}{\|u\|_2}$:

### A. Varian A — `LinearProjectionHead`
$$f_A(x) = \text{Norm}(W x + b), \qquad W \in \mathbb{R}^{512 \times 512},\; b \in \mathbb{R}^{512}$$
- Inisialisasi: $W^{(0)} = I_{512}$, $b^{(0)} = \mathbf{0}$.
- Jumlah parameter dilatih: $512 \times 512 + 512 = \mathbf{262,656}$.

### B. Varian B — `ResidualBottleneckAdapter`
Dengan dimensi bottleneck $r = 64$ dan parameter skalar gating $\alpha = \sigma(\alpha_{\text{logit}}) \in (0, 1)$ ($\alpha^{(0)} = 0.5$):
$$h(x) = W_2 \, \text{GELU}(W_1 x + b_1) + b_2, \qquad W_1 \in \mathbb{R}^{64 \times 512},\; b_1 \in \mathbb{R}^{64},\; W_2 \in \mathbb{R}^{512 \times 64},\; b_2 \in \mathbb{R}^{512}$$
$$f_B(x) = \text{Norm}\big(\alpha \cdot h(x) + (1 - \alpha) \cdot x\big)$$
- Inisialisasi: $W_1$ dengan Kaiming normal; $b_1, W_2, b_2$ bernilai nol (sehingga saat epoch 0 model berperilaku dekat identitas).
- Jumlah parameter dilatih: $(512 \times 64 + 64) + (64 \times 512 + 512) + 1 = 32,832 + 33,280 + 1 = \mathbf{66,113}$.

### C. Varian C — `CombinedAdapter`
Komposisi berurutan dari Varian A diikuti Varian B:
$$x_1 = f_A(x), \qquad f_C(x) = f_B(x_1)$$
- Jumlah parameter dilatih: $262,656 + 66,113 = \mathbf{328,769}$.

---

## 4. Fungsi Loss: Symmetric InfoNCE

Untuk satu mini-batch berukuran $B$ berisi pasangan $(e_i, z_i)$ dengan $z_i = f(t_i^{\text{ID}})$ dan $\|e_i\|_2 = \|z_i\|_2 = 1$, matriks logit skala temperatur $\tau > 0$ didefinisikan sebagai:

$$L_{ij} = \frac{e_i^\top z_j}{\tau}, \qquad L \in \mathbb{R}^{B \times B}$$

Loss kontrasif simetrisnya adalah rata-rata *cross-entropy* dua arah:

$$\mathcal{L}_{\text{InfoNCE}} = \frac{1}{2B} \sum_{i=1}^{B} \left[ -\log \frac{\exp(L_{ii})}{\sum_{j=1}^{B} \exp(L_{ij})} \;-\; \log \frac{\exp(L_{ii})}{\sum_{j=1}^{B} \exp(L_{ji})} \right]$$

**Sifat penting untuk tuning:**
1. Gradien terhadap kemiripan kosinus diskalakan oleh $1/\tau$, sehingga $\tau$ lebih kecil menuntut `learning_rate` yang lebih terkendali.
2. Pada batch acak awal ($L_{ij} \approx 0$), nilai ekspektasi loss adalah $\ln B$. Karena skala loss bergantung pada $B$ dan $\tau$, perbandingan kualitas antar konfigurasi tuning **tidak boleh** memakai `val_loss`, melainkan harus memakai metrik retrieval (`Recall@K`, `mAP@10`).

---

## 5. Metrik Evaluasi Retrieval & Language Gap

Pada split evaluasi berukuran $M$ dengan skor cosine similarity $S = E Z^\top \in \mathbb{R}^{M \times M}$:
- Untuk setiap query $i$, galeri diurutkan menurun secara stabil (`argsort(-scores, kind="stable")`) untuk memperoleh posisi rank $r_i \in \{1, \dots, M\}$ dari item pasangan ground-truth (`image_id` yang sama).

1. **Recall@K** ($K \in \{1, 5, 10\}$):
   $$\text{Recall@}K = \frac{1}{M} \sum_{i=1}^{M} \mathbb{I}(r_i \le K)$$

2. **mAP@10** (untuk skenario single relevant item per query):
   $$\text{mAP@10} = \frac{1}{M} \sum_{i=1}^{M} \frac{\mathbb{I}(r_i \le 10)}{r_i}$$

3. **Language Gap (percentage points, `pp`)**:
   $$\text{Gap}_{\text{I2T}} = 100 \times \big(\text{R@1}(\text{image}\to\text{EN}) - \text{R@1}(\text{image}\to\text{ID})\big)$$
   $$\text{Gap}_{\text{T2I}} = 100 \times \big(\text{R@1}(\text{EN}\to\text{image}) - \text{R@1}(\text{ID}\to\text{image})\big)$$
   Semakin kecil `gap_pp`, semakin dekat kemampuan retrieval Bahasa Indonesia terhadap referensi Bahasa Inggris CLIP.
