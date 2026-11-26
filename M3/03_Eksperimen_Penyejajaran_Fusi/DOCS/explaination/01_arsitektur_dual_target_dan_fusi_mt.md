# Arsitektur Dual-Target Residual Adapter dan Fusi Translation Prompt Ensemble

Dokumen ini merinci formulasi matematis varian tunggal **`(b) + (c)`** yang diimplementasikan di [`M3/02_Baseline_dan_Pipeline`](../../../02_Baseline_dan_Pipeline) dan [`M3/03_Eksperimen_Penyejajaran_Fusi`](../../).

---

## 1. Representasi Dasar (Encoder Beku)

Seluruh bobot encoder pra-latih dibekukan (`requires_grad = False`, mode `eval`):
- **Image Encoder (`sentence-transformers/clip-ViT-B-32`)**:
  $$e_i = \frac{\phi_{\text{img}}(I_i)}{\|\phi_{\text{img}}(I_i)\|_2} \in \mathbb{R}^{512}$$
- **Multilingual Text Encoder (`sentence-transformers/clip-ViT-B-32-multilingual-v1`)**:
  $$t_i^{\text{ID}} = \frac{\phi_{\text{id}}(c_i^{\text{ID}})}{\|\phi_{\text{id}}(c_i^{\text{ID}})\|_2} \in \mathbb{R}^{512}$$
- **English CLIP Text Encoder** (dari model CLIP yang sama):
  $$t_i^{\text{EN}} = \frac{\phi_{\text{en}}(c_i^{\text{EN}})}{\|\phi_{\text{en}}(c_i^{\text{EN}})\|_2} \in \mathbb{R}^{512}$$
  *(Catatan anti-leakage: $t_i^{\text{EN}}$ pada `train.csv` hanya digunakan sebagai teacher signal saat training, sedangkan pada `val.csv` hanya digunakan sebagai batas referensi Bahasa Inggris dan tidak pernah dimasukkan ke cabang inferensi Bahasa Indonesia.)*

---

## 2. Cabang `(c)`: `DualTargetResidualAdapter` (`395,393` Parameter Dilatih)

Untuk vektor masukan $x = t_i^{\text{ID}} \in \mathbb{R}^{512}$, adapter memadukan proyeksi linear penuh terinisialisasi *closed-form Ridge* dengan jalur residual *Pre-LayerNorm* berdimensi *bottleneck* $r = 128$:

$$f_\theta(x) = \text{Norm}\Big( (W_p x + b_p) + g \cdot \big( W_2 \, \text{Dropout}\big(\text{GELU}(W_1 \, \text{LN}(x) + b_1)\big) + b_2 \big) \Big)$$

dengan:
- $W_p \in \mathbb{R}^{512 \times 512},\; b_p \in \mathbb{R}^{512}$ (`262,656` parameter) — diinisialisasi dari solusi analitik **Closed-Form Ridge Projection** $T_{\text{ID}}^{\text{train}} \to T_{\text{EN}}^{\text{train}}$ yang menyusut ke matriks identitas $I_{512}$:
  $$(X_c^{\mathsf{T}} X_c + \alpha_r I_{512}) W_{\text{ridge}}^{\mathsf{T}} = X_c^{\mathsf{T}} Y_c + \alpha_r I_{512}, \qquad b_{\text{ridge}} = \bar{y} - \bar{x} W_{\text{ridge}}^{\mathsf{T}}$$
  Solusi ini dihitung **murni pada split latih** (`train_fold` saat CV, `train.csv` saat final refit) sehingga bebas *leakage*.
- $\text{LN}(x)$: `LayerNorm(512)` (`1,024` parameter).
- $W_1 \in \mathbb{R}^{128 \times 512},\; b_1 \in \mathbb{R}^{128}$ (`65,664` parameter, inisialisasi Kaiming).
- $W_2 \in \mathbb{R}^{512 \times 128},\; b_2 \in \mathbb{R}^{512}$ (`66,048` parameter, inisialisasi nol sehingga pada epoch 0 model mulai tepat dari solusi Ridge).
- $g = \sigma(g_{\text{logit}}) \in (0, 1)$ (`1` parameter skalar gating, $g^{(0)} = 0.5$).
- **Total parameter dilatih**: $262{,}656 + 1{,}024 + 65{,}664 + 66{,}048 + 1 = \mathbf{395{,}393}$.

### Dual-Target Loss (`train.csv` Saja)

Untuk satu mini-batch berukuran $B$ berisi triplet $(e_i, z_i, t_i^{\text{EN}})$ dengan $z_i = f_\theta(t_i^{\text{ID}})$:

$$\mathcal{L}_{\text{InfoNCE}}(A, B; \tau) = \frac{1}{2N} \sum_{i=1}^{N} \left[ -\log \frac{\exp(a_i^{\mathsf{T}} b_i / \tau)}{\sum_{j=1}^{N} \exp(a_i^{\mathsf{T}} b_j / \tau)} - \log \frac{\exp(a_i^{\mathsf{T}} b_i / \tau)}{\sum_{j=1}^{N} \exp(a_j^{\mathsf{T}} b_i / \tau)} \right]$$

$$\mathcal{L}_{\text{total}} = (1 - \lambda)\,\mathcal{L}_{\text{InfoNCE}}(Z, E; \tau) + \lambda\,\mathcal{L}_{\text{InfoNCE}}(Z, T_{\text{EN}}; \tau) + \beta \cdot \frac{1}{B} \sum_{i=1}^{B} \big(1 - z_i^{\mathsf{T}} t_i^{\text{EN}}\big)$$

Kombinasi ini mengarahkan $z_i$ agar sejajar dengan ruang visual CLIP $E$ sekaligus memanfaatkan sinyal semantik bersih dari terjemahan paralel $T_{\text{EN}}$ tanpa *overfitting* ke *noise* latar belakang foto.

---

## 3. Cabang `(b)`: Translation-Augmented Prompt Ensemble (`opus-mt-id-en`)

Setiap caption masukan Bahasa Indonesia $c_i^{\text{ID}}$ diterjemahkan secara *offline* di CPU menggunakan model MarianMT beku `Helsinki-NLP/opus-mt-id-en` menghasilkan $\hat{c}_i^{\text{EN}}$, lalu di-encode dengan `CLIP Text Encoder (EN)` beku pada dua mode templat yang dibandingkan dalam CV:
1. **`mt_raw`**: $K = 1$, templat `"{t}"` ($w = [1.0]$).
2. **`mt_pe3`**: $K = 3$, templat `["{t}", "a photo of {t}", "a photo of {t}, Indonesian culture"]` ($w = [0.50, 0.25, 0.25]$):
   $$\tilde{t}_i^{\text{MT}} = \sum_{k=1}^{K} w_k \cdot \frac{\phi_{\text{en}}(T_k(\hat{c}_i^{\text{EN}}))}{\|\phi_{\text{en}}(T_k(\hat{c}_i^{\text{EN}}))\|_2}, \qquad z_i^{\text{MT}} = \text{Norm}(\tilde{t}_i^{\text{MT}})$$

---

## 4. Fusi Sferis Terbobot & *Train-Mean Centering*

Keluaran cabang `(c)` ($z_i^{\text{ID}}$) dan cabang `(b)` ($z_i^{\text{MT}}$) digabungkan secara sferis dengan bobot $w_{\text{mt}} \in [0, 1]$ yang ditentukan murni melalui 5-Fold CV di `train.csv`:

$$z_i = \text{Norm}\Big((1 - w_{\text{mt}})\,z_i^{\text{ID}} + w_{\text{mt}}\,z_i^{\text{MT}}\Big)$$

Jika opsi *Train-Mean Centering* terpilih oleh CV untuk mengurangi *modality gap* / *cone effect*, vektor rata-rata $\mu_{\text{txt}}^{\text{train}}$ dan $\mu_{\text{img}}^{\text{train}}$ dihitung **hanya dari `train.csv`**:

$$z_i^{\text{fused}} = \text{Norm}(z_i - \mu_{\text{txt}}^{\text{train}}), \qquad e_i^{\text{eval}} = \text{Norm}(e_i - \mu_{\text{img}}^{\text{train}})$$

---

## 5. Penilaian Probabilitas Uji Kasus Sulit M3

Untuk sepasang kandidat $(e_{\text{benar}}, e_{\text{pengecoh}})$ terhadap sebuah query $z_q$ (atau sepasang caption $(z_{\text{benar}}, z_{\text{pengecoh}})$ terhadap sebuah gambar $e_i$), probabilitas terkalibrasi dihitung dengan *2-way softmax* pada temperatur standar CLIP ($\tau_{\text{eval}} = 0.07$):

$$P(\text{benar}) = \frac{\exp(s_{\text{benar}} / \tau_{\text{eval}})}{\exp(s_{\text{benar}} / \tau_{\text{eval}}) + \exp(s_{\text{pengecoh}} / \tau_{\text{eval}})}, \qquad P(\text{pengecoh}) = 1 - P(\text{benar})$$

Suatu kasus dinyatakan **Lolos** apabila $P(\text{benar}) > 0.5$.

---

## Atribusi Data

SEA-VL Indonesian subset (CC BY-SA 4.0), Cahyawijaya et al. (2025), ACL.
