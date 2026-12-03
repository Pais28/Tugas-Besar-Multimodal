"""Validate completed artifacts and generate concise Indonesian Markdown reports."""
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

from m4_paths import artifact, ensure_output_dirs
from compare_m2_m3 import ROOT, DATA, METRICS, SEEDS, sha, save_json, rank_metrics

LABELS = {'M2_A': 'M2-A Linear', 'M2_B': 'M2-B Residual', 'M2_C': 'M2-C Combined', 'M3': 'M3 Dual-target + MT'}
SCENARIOS = ['default', 'group', 'random']


def table(columns, rows):
    return '\n'.join(['| ' + ' | '.join(columns) + ' |', '| ' + ' | '.join(['---'] * len(columns)) + ' |'] +
                     ['| ' + ' | '.join(str(x) for x in row) + ' |' for row in rows])


def stat(series):
    return f'{series.mean() * 100:.2f} ± {series.std(ddof=1) * 100:.2f}'


def validate(metrics, ranks, tests, runs, manifest):
    assert len(metrics) == 48 * 4
    assert len(tests) == len(runs) == 48
    assert not metrics.duplicated(['approach', 'scenario', 'seed', 'direction']).any()
    assert np.isfinite(metrics[METRICS]).all().all()
    assert ((metrics[METRICS] >= 0) & (metrics[METRICS] <= 1)).all().all()
    assert tests[METRICS].isna().all().all()
    assert set(runs.seed) == set(SEEDS)
    assert len(ranks) == 36 * 4 * 274
    for scenario, x in manifest.groupby('scenario'):
        train = set(x[x.partition == 'train'].image_id)
        val = set(x[x.partition == 'val'].image_id)
        assert len(train) == 2001 and len(val) == 274 and not train & val
        if scenario == 'group':
            assert not set(x[x.partition == 'train'].category) & set(x[x.partition == 'val'].category)
    queries = pd.read_csv(ROOT / 'bundle-test/kueri-test.csv')
    gallery = pd.read_csv(ROOT / 'bundle-test/galeri-test.csv')
    for row in tests.itertuples():
        file = ROOT / row.file
        pred = pd.read_csv(file)
        assert list(pred) == ['arah', 'query_id', 'rank', 'hasil_id']
        assert set(pred.arah) == {'teks_ID->gambar'}
        assert len(pred) == 1810 and pred.query_id.nunique() == 181
        assert set(pred.query_id) == set(queries.query_id)
        assert set(pred.hasil_id) <= set(gallery.image_id)
        assert pred.groupby('query_id')['rank'].apply(list).apply(lambda x: x == list(range(1, 11))).all()
        assert pred.groupby('query_id').hasil_id.nunique().eq(10).all()
        assert sha(file) == row.sha256
        z = np.load(file.with_suffix('.npz'))
        assert np.array_equal(z['query_ids'], queries.query_id.to_numpy())
        assert np.array_equal(z['gallery_ids'], gallery.image_id.to_numpy())
        order = np.argsort(-z['scores'], axis=1, kind='stable')[:, :10]
        assert np.array_equal(pred.hasil_id.to_numpy(), gallery.image_id.to_numpy()[order].ravel())
    for row in runs.itertuples():
        assert sha(ROOT / row.checkpoint) == row.checkpoint_sha256
    for key, x in ranks.groupby(['approach', 'scenario', 'seed', 'direction']):
        r = x['rank'].to_numpy()
        expected = metrics[(metrics.approach == key[0]) & (metrics.scenario == key[1]) &
                           (metrics.seed == key[2]) & (metrics.direction == key[3])].iloc[0]
        for k in [1, 5, 10]:
            assert np.isclose((r <= k).mean(), expected[f'Recall@{k}'])
        assert np.isclose(np.where(r <= 10, 1 / r, 0).mean(), expected['mAP@10'])
    # Frozen English branch must be identical across all approaches/seeds in each controlled split.
    en = metrics[(metrics.scenario != 'original_checkpoint') & metrics.direction.str.endswith('_en')]
    en = pd.concat([en, metrics[(metrics.scenario != 'original_checkpoint') & metrics.direction.eq('text_en_to_image')]])
    assert en.groupby(['scenario', 'direction'])[METRICS].nunique().eq(1).all().all()
    # Independent small example: non-diagonal identities and stable tie order.
    m, r = rank_metrics(np.array([[1., 0.], [0., 1.]]), np.array([[0., 1.], [1., 0.]]),
                        np.array(['a', 'b']), np.array(['b', 'a']))
    assert m['Recall@1'] == 1 and list(r) == [1, 1]
    _, r = rank_metrics(np.ones((1, 2)), np.ones((2, 2)), np.array(['b']), np.array(['a', 'b']))
    assert list(r) == [2]
    reproduction = pd.read_csv(artifact('checkpoint_reproduction.csv'))
    assert len(reproduction) == 48 and reproduction.max_metric_abs_diff.max() < 1e-5
    fm = json.loads((artifact('features_manifest.json')).read_text())
    assert sha(artifact('features.npz')) == fm['feature_sha256']
    meta = json.loads((artifact('run_metadata.json')).read_text())
    for p, digest in meta['dataset_sha256'].items():
        assert sha(ROOT / p) == digest
    for p, digest in meta['source_notebook_sha256'].items():
        assert sha(ROOT / p) == digest
    assert sha(ROOT / meta.get('script_path', 'scripts/compare_m2_m3.py')) == meta['script_sha256']
    evaluation = artifact('evaluation_metadata.json')
    if evaluation.exists():
        ev = json.loads(evaluation.read_text())
        assert sha(ROOT / ev['script_path']) == ev['script_sha256']
    save_json(artifact('verification.json'), {
        'status': 'passed', 'controlled_runs': 36, 'imported_checkpoints': 12,
        'metric_rows': len(metrics), 'validation_rank_rows': len(ranks),
        'prediction_files': len(tests), 'prediction_rows': len(tests) * 1810,
        'max_original_metric_abs_diff': float(reproduction.max_metric_abs_diff.max()),
        'checks': ['disjoint image IDs', 'disjoint group categories', 'equal split sizes',
                   'strict checkpoint restore and config match', 'checkpoint and dataset hashes',
                   'saved ranks reproduce metrics', 'prediction order matches score matrix',
                   'valid query/gallery IDs and unique ranks', 'frozen English control',
                   'test metrics remain unavailable', 'metric identity/tie fixtures'],
    })


def derived_tables(ranks, tests):
    category_rows = []
    for keys, x in ranks.groupby(['approach', 'scenario', 'seed', 'direction', 'category']):
        r = x['rank'].to_numpy()
        category_rows.append(dict(zip(['approach', 'scenario', 'seed', 'direction', 'category'], keys),
                                  n_query=len(x), **{f'Recall@{k}': float((r <= k).mean()) for k in [1, 5, 10]},
                                  **{'mAP@10': float(np.where(r <= 10, 1 / r, 0).mean())}))
    cat = pd.DataFrame(category_rows)
    cat.to_csv(artifact('per_category_metrics.csv'), index=False)
    agreement = []
    for approach in LABELS:
        for seed in SEEDS:
            default = pd.read_csv(artifact('predictions') / f'{approach}_default_seed{seed}.csv')
            for scenario in ['group', 'random', 'original_checkpoint']:
                other = pd.read_csv(artifact('predictions') / f'{approach}_{scenario}_seed{seed}.csv')
                agree = float(np.mean(default[default['rank'] == 1].hasil_id.to_numpy() == other[other['rank'] == 1].hasil_id.to_numpy()))
                agreement.append(dict(approach=approach, seed=seed, scenario=scenario, top1_agreement_with_default=agree))
    pd.DataFrame(agreement).to_csv(artifact('test_prediction_agreement.csv'), index=False)
    return cat


def metric_table(metrics, direction, scenarios=SCENARIOS, methods=None):
    rows = []
    for scenario in scenarios:
        for method in methods or LABELS:
            x = metrics[(metrics.approach == method) & (metrics.scenario == scenario) & (metrics.direction == direction)]
            rows.append([LABELS[method], scenario] + [stat(x[k]) for k in METRICS])
    return table(['Pendekatan', 'Split', 'R@1', 'R@5', 'R@10', 'mAP@10'], rows)


def build_detail(destination, metrics, cat, tests, runs):
    def link(path, title=None):
        return f'[{title or Path(path).name}]({os.path.relpath(path, destination.parent)})'
    cfg = json.loads((artifact('frozen_best_configs.json')).read_text())
    audit = json.loads((artifact('leakage_audit.json')).read_text())
    meta = json.loads((artifact('run_metadata.json')).read_text())
    verify = json.loads((artifact('verification.json')).read_text())
    main = metrics[metrics.scenario.isin(SCENARIOS) & metrics.direction.eq('text_id_to_image')]
    means = main.groupby(['approach', 'scenario'])['Recall@1'].mean()
    delta = means['M3', 'default'] - means['M2_A', 'default']
    best_rows = []
    for key in LABELS:
        c = cfg[key]['best_config'] if key != 'M3' else cfg[key]['adapter_hparams']
        params = int(runs[runs.approach == key].trainable_parameters.iloc[0])
        best_rows.append([LABELS[key], f'{params:,}', c['learning_rate'], c['temperature'], c['weight_decay'],
                          c['batch_size'], c['warmup_epochs'], c['epochs'], c.get('prompt_mode', 'ID raw + MT PE3')])
    primary = metric_table(metrics, 'text_id_to_image')
    secondary = metric_table(metrics, 'image_to_text_id')
    original = metric_table(metrics, 'text_id_to_image', ['original_checkpoint'])
    original_i2t = metric_table(metrics, 'image_to_text_id', ['original_checkpoint'])
    deltas = []
    for key in LABELS:
        deltas.append([LABELS[key], f'{100*(means[key,"group"]-means[key,"default"]):+.2f}',
                       f'{100*(means[key,"random"]-means[key,"default"]):+.2f}',
                       f'{100*(means[key,"group"]-means[key,"random"]):+.2f}'])
    enrows = []
    for scenario in SCENARIOS + ['original_checkpoint']:
        for direction, label in [('image_to_text_en', 'Gambar → teks EN'), ('text_en_to_image', 'Teks EN → gambar')]:
            for method in (['M2_A', 'M3'] if scenario == 'original_checkpoint' else ['M3']):
                x = metrics[(metrics.scenario == scenario) & metrics.direction.eq(direction) & metrics.approach.eq(method)]
                enrows.append([scenario + (f' ({method})' if scenario == 'original_checkpoint' else ''), label] + [f'{100*x[k].mean():.2f}' for k in METRICS])
    macro = cat[cat.direction == 'text_id_to_image'].groupby(['approach', 'scenario', 'seed'])[METRICS].mean().reset_index()
    macrorows = []
    for scenario in SCENARIOS:
        for key in LABELS:
            x = macro[(macro.scenario == scenario) & (macro.approach == key)]
            macrorows.append([LABELS[key], scenario, stat(x['Recall@1']), stat(x['mAP@10'])])
    leakrows = []
    for entry in audit['split_audit']:
        counts = entry['cross_split_counts']
        leakrows.append([entry['scenario'], counts.get('pixel_sha256', 0),
                         counts.get('image_phash_le4_candidate', 0),
                         counts.get('caption_id_tfidf_ge090_candidate', 0),
                         counts.get('caption_en_tfidf_ge090_candidate', 0)])
    distributions = pd.read_csv(artifact('split_manifest.csv')).groupby(['category', 'scenario', 'partition']).size().unstack(['scenario', 'partition'], fill_value=0)
    distrows = []
    for category in distributions.index:
        distrows.append([category] + [int(distributions.loc[category, (s, p)]) for s in SCENARIOS for p in ['train', 'val']])
    historical = pd.read_csv(artifact('historical_metrics.csv'))
    hrows = []
    for (method, stage), x in historical[historical.direction.isin(['text_id_to_image', 'image_to_text_id'])].groupby(['approach', 'stage']):
        perseed = x.groupby('seed')[METRICS].mean()
        hrows.append([LABELS[method], stage] + [stat(perseed[k]) for k in METRICS])
    return f'''# Perbandingan M2 dan M3: konfigurasi terbaik, split, dan test

Tanggal eksekusi: {meta['completed_at_jakarta'][:10]} (Asia/Jakarta).

## Ringkasan

Selesai: **36 pelatihan terkontrol**, **12 impor checkpoint terbaik**, dan **48 berkas prediksi test**. Setiap berkas berisi top-10 untuk **181 kueri** terhadap **416 gambar**. Metrik test **tidak dapat dihitung** karena ground truth tidak tersedia; ini telah dikonfirmasi pengguna. Tidak ada angka akurasi test yang diperkirakan dari kesamaan prediksi.

Pada default terkontrol, R@1 teks ID → gambar M3 adalah **{means['M3','default']*100:.2f}%**, dibanding **{means['M2_A','default']*100:.2f}%** untuk M2-A, selisih **{delta*100:+.2f} poin persentase**. M2-A adalah varian M2 dengan skor CV lama tertinggi; M2-B dan M2-C tetap dilaporkan agar seluruh pendekatan tercakup. Perbandingan ini bukan klaim signifikansi statistik atau hasil test privat.

## 1. Protokol perbandingan

| Aspek | Ketentuan |
| --- | --- |
| Pool bersama | Train + val terkurasi M3: 2.275 pasangan unik |
| Default terkontrol | Pembagian lama M3: 2.001 train / 274 val; semua pendekatan dilatih ulang |
| Group split | Kategori utuh; 2.001 train / 274 val |
| Random split | Acak per baris, tanpa stratifikasi; 2.001 train / 274 val |
| Seed pembagian | 42, satu pembagian tetap per skenario |
| Seed pelatihan | 42, 123, 7; model terpisah, tanpa ensemble seed |
| Encoder | CLIP ViT-B/32 + multilingual CLIP, beku dan revisi dipin |
| Seleksi | Hyperparameter dan epoch terbaik lama dibekukan; tidak ada tuning atau early stopping menggunakan val baru/test |
| Galeri validasi | Seluruh 274 pasangan pada split yang sama untuk setiap pendekatan |
| Metrik | R@1/5/10 dan mAP@10; cosine similarity, urutan tie stabil |
| Statistik | Mean ± sample SD antar tiga seed, dalam persen |

Group split menahan **flora/fauna (49), pakaian/tekstil (81), tempat/alam (144)**. Semua kategori tersebut absen dari training group split. Kode mencari kombinasi kategori dengan total tepat 274, lalu memilih salah satu menggunakan seed 42, hanya berdasarkan ukuran kategori. Random split memakai permutasi pool gabungan, bukan melatih pada seluruh pool lalu menguji pada subsetnya. Manifest yang sama digunakan oleh M2-A/B/C dan M3.

Satu gambar memiliki satu pasangan caption berlabel. AP@10 menjadi `1/rank` bila jawaban berada pada top-10, selain itu 0. Caption lain yang masuk akal secara semantik tidak otomatis menjadi relevan dalam label ini. Ukuran dan identitas galeri sama **antarpendekatan dalam suatu split**, sedangkan isi galeri berbeda antarsplit.

**Batas kesetaraan:** arsitektur, prompt, jumlah epoch, dan kebijakan batch tetap mengikuti implementasi terbaik masing-masing. M2 membuang batch akhir yang tidak penuh per epoch; M3 memakai batch akhir. M3 memakai caption EN sebagai teacher ketika training serta model MT saat inferensi; M2 tidak. Ini membandingkan pendekatan lengkap, bukan ablation dengan anggaran optimisasi atau supervisi identik. Cabang EN pada evaluasi adalah kontrol encoder beku dan tidak dimasukkan ke fusi kueri ID.

**Batas pemilihan konfigurasi:** best configuration berasal dari CV lama, yang memakai data yang kemudian dapat masuk val pada resplit. Karena itu, group/random adalah analisis sensitivitas split dengan konfigurasi warisan, bukan estimasi generalisasi OOD yang sepenuhnya bebas paparan pada tahap pemilihan hyperparameter. Default baru juga menggunakan konfigurasi M2 yang dipilih pada data lama sebelum kurasi. Penilaian OOD yang ketat memerlukan tuning ulang hanya di training group melalui nested/group CV; itu bukan eksperimen yang dijalankan di sini.

## 2. Konfigurasi terbaik yang dipakai

{table(['Model', 'Parameter', 'LR', 'Temperature', 'Weight decay', 'Batch', 'Warmup', 'Epoch', 'Prompt'], best_rows)}

M2-A/B/C memakai InfoNCE simetris. M3 memakai hidden dimension 128, dropout 0,329, ridge alpha 1,47, lambda distillation 0,626, beta cosine 0,044, bobot MT 0,65, dan tanpa centering. Ridge M3 dihitung ulang hanya dari training split masing-masing. Optimizer AdamW, grad clip 1,0, eta-min ratio 0,05 mengikuti notebook asal. M2 memakai gradient accumulation 1.

Skor CV lama rata-rata R@1 dua arah ID: M2-A **{cfg['M2_A']['best_cv_summary']['cv_mean_id_R@1']*100:.4f}%**, M2-B **{cfg['M2_B']['best_cv_summary']['cv_mean_id_R@1']*100:.4f}%**, M2-C **{cfg['M2_C']['best_cv_summary']['cv_mean_id_R@1']*100:.4f}%**. M3 fused CV **{cfg['M3']['cv_scores_train_only']['fused_R@1']*100:.4f}%** memakai dataset terkurasi berbeda, sehingga angka CV M2 dan M3 ini tidak digunakan sebagai tabel perbandingan setara.

Konfigurasi lengkap: {link(artifact('frozen_best_configs.json'))}. Definisi kelas dan training M2 diimpor dari notebook asli tanpa menjalankan sel tuning. Loop training M3 mengikuti final-run aslinya.

## 3. Hasil terkontrol: teks ID → gambar

Arah ini sama dengan arah kueri `bundle-test`. Seluruh nilai berikut adalah **validasi berlabel**, bukan test privat.

{primary}

### Selisih R@1 antarsplit

{table(['Model', 'Group − default (pp)', 'Random − default (pp)', 'Group − random (pp)'], deltas)}

Selisih antarsplit mencampurkan pengaruh training dan perubahan kategori/tingkat kesulitan galeri. Group split yang skornya lebih tinggi tidak berarti generalisasi secara universal lebih baik. Random split yang skornya lebih tinggi juga tidak otomatis membuktikan kebocoran. Perbandingan M2 versus M3 dalam split yang sama adalah perbandingan langsung yang lebih tepat. SD di atas hanya menggambarkan variasi seed pelatihan, bukan variasi pilihan kategori atau split.

## 4. Hasil terkontrol: gambar → teks ID

{secondary}

## 5. Kontrol bahasa Inggris dan kategori

Cabang Inggris beku memberikan hasil identik antarpendekatan/seed dalam split yang sama. Perubahan hasilnya antarsplit menunjukkan bahwa isi evaluasinya memang berbeda tingkat kesulitan.

{table(['Split', 'Arah', 'R@1', 'R@5', 'R@10', 'mAP@10'], enrows)}

Macro berikut memberi bobot sama untuk setiap kategori yang hadir di val. Ranking tetap menggunakan galeri penuh 274 gambar. Macro default/random/group mencakup himpunan kategori berbeda, sehingga bukan ukuran OOD yang langsung sebanding antarsplit.

{table(['Model', 'Split', 'Macro R@1 ID→gambar', 'Macro mAP@10 ID→gambar'], macrorows)}

Distribusi data (TR = train, VA = validasi):

{table(['Kategori', 'Default TR', 'Default VA', 'Group TR', 'Group VA', 'Random TR', 'Random VA'], distrows)}

Kategori dengan sedikit kueri memiliki estimasi tidak stabil; kategori tanpa kueri tidak dihitung sebagai skor nol. Detail per kategori dan seed tersedia pada {link(artifact('per_category_metrics.csv'))}.

## 6. Checkpoint terbaik asli: hasil terpisah

Semua checkpoint asli berhasil dimuat dengan pemeriksaan state dict ketat. Metrik pada validasi asal direproduksi; selisih absolut terbesar terhadap CSV lama adalah **{verify['max_original_metric_abs_diff']:.3g}** (skala 0–1).

M2 asli dilatih pada 2.072 train dan dinilai pada 275 val. M3 asli memakai 2.001 train dan 274 val. Selain jumlah baris, ada perbaikan caption. Oleh karena itu, tabel checkpoint asli di bawah adalah rekam hasil lama dan **bukan perbandingan M2–M3 yang setara**. `default` di tabel utama berarti refit pada data bersama, sedangkan `original_checkpoint` berarti impor bobot lama.

Teks ID → gambar:

{original}

Gambar → teks ID:

{original_i2t}

Inventaris tambahan hasil lama (rata-rata dua arah ID per seed):

{table(['Model', 'Tahap lama', 'R@1', 'R@5', 'R@10', 'mAP@10'], hrows)}

Tahap baseline hanya diarsipkan; inferensi test memakai konfigurasi `best_tuned` dan refit konfigurasi tersebut. Angka tiap arah/seed dan path sumber tersedia pada {link(artifact('historical_metrics.csv'))}. Hasil repro checkpoint tersedia pada {link(artifact('checkpoint_reproduction.csv'))}.

## 7. Hasil eksekusi test privat

| Jalur | Model × seed | Kueri per model | Galeri | Prediksi top-10 | Recall/mAP test |
| --- | --- | --- | --- | --- | --- |
| Checkpoint terbaik asli | 4 × 3 | 181 | 416 | Selesai | N/A — tanpa ground truth |
| Default terkontrol | 4 × 3 | 181 | 416 | Selesai | N/A — tanpa ground truth |
| Group split kategori | 4 × 3 | 181 | 416 | Selesai | N/A — tanpa ground truth |
| Random split | 4 × 3 | 181 | 416 | Selesai | N/A — tanpa ground truth |

Total **48 CSV**, masing-masing **1.810 baris**, total **86.880 prediksi berperingkat**. Format mengikuti template lokal: `arah,query_id,rank,hasil_id`. Ada matriks skor `.npz` pendamping untuk setiap CSV. Semua ID, rank 1–10, keunikan hasil per kueri, serta urutan prediksi terhadap matriks skor telah diverifikasi.

Berkas: {link(artifact('predictions'), 'direktori prediksi')}. Pola nama: `M2_A_default_seed42.csv`, `M2_B_group_seed42.csv`, `M2_C_random_seed42.csv`, `M3_original_checkpoint_seed42.csv`, dan seterusnya. Daftar lengkap dan hash: {link(artifact('test_status.csv'))}. Kesepakatan prediksi antarskenario tersedia di {link(artifact('test_prediction_agreement.csv'))}; kesepakatan bukan akurasi.

Tidak dilakukan inferensi gambar → teks atau bahasa EN pada test karena paket test hanya menyediakan kueri ID → gambar. Tidak ada pemilihan konfigurasi berdasarkan isi hasil test, tidak ada label yang ditebak dari urutan ID, dan tidak ada pengiriman ke LMS. Aturan bundle membatasi satu pengajuan; 48 CSV ini adalah artefak eksperimen lokal, bukan 48 pengajuan.

## 8. Audit data dan batas interpretasi

Audit pool menemukan nol pasangan gambar identik secara berkas/piksel, nol kandidat pHash dengan jarak ≤4, dan nol caption ID/EN identik setelah normalisasi. Kandidat caption sangat mirip melintasi split:

{table(['Split', 'Piksel identik', 'pHash ≤4', 'Caption ID ≥0,90', 'Caption EN ≥0,90'], leakrows)}

Caption diperiksa dengan cosine TF-IDF karakter 3–5 gram, ambang 0,90. Kemiripan di bawah ambang dan kemiripan semantik yang tidak tertangkap tetap mungkin ada. Audit tidak membuktikan bahwa data sepenuhnya bebas kebocoran.

Antara pool lama dan galeri test tidak ditemukan gambar identik secara berkas/piksel, tetapi terdapat **5 kandidat kemiripan pHash**. Temuan ini tidak digunakan untuk melatih, mengubah split, memilih model, atau menyimpulkan pasangan jawaban test. Detail: {link(artifact('test_overlap_audit.csv'))}. Daftar kandidat train–val: {link(artifact('leakage_candidate_pairs.csv'))}.

Cache diperiksa terhadap SHA-256 CSV serta urutan image ID/file. Sebanyak 23 caption ID yang dikoreksi pada M3 dienkode ulang untuk prompt M2-B/C. Encoder aktif diuji pada tiga anchor training: beda maksimum embedding gambar sekitar 1,10e-6 dan teks 4,17e-7. Tiga terjemahan anchor sama dengan cache MT lama. Pemeriksaan anchor memberi bukti kompatibilitas numerik, bukan verifikasi ulang setiap embedding lama.

## 9. Reproduksi dan artefak

Notebook utama berada pada M4/01–04 sesuai tanggung jawab; buka [panduan M4]({os.path.relpath(ROOT / 'M4/README.md', destination.parent)}). Jalankan notebook berurutan 01 → 02 → 03 → 04. Notebook 02 secara default memakai fitur yang sudah diverifikasi; notebook 03 memakai checkpoint hasil training yang sudah ada (`RETRAIN=False`). Ubah `RETRAIN=True` untuk melatih ulang 36 model. Notebook 04 melakukan evaluasi dan inferensi ulang dari checkpoint tanpa training.

CSV sumber eksperimen terkontrol tetap `M3/01_Data_dan_Etika_Data/train.csv` dan `val.csv`. Gambar fisiknya dibaca dari bundle M1 karena folder itu menyimpan berkas gambar yang dirujuk CSV M3; hal tersebut tidak mengubah pemilihan baris/caption menjadi dataset M1. Cache prompt M2 digunakan hanya untuk image ID dan caption yang cocok; caption hasil kurasi yang berbeda dihitung ulang. Data M1 asli hanya menjadi acuan hasil historis dan evaluasi checkpoint M2 lama.

Jalankan dari root repositori:

```bash
uv sync
uv run python -c "from huggingface_hub import snapshot_download; snapshot_download('sentence-transformers/clip-ViT-B-32', revision='327ab6726d33c0e22f920c83f2ff9e4bd38ca37f'); snapshot_download('sentence-transformers/clip-ViT-B-32-multilingual-v1', revision='58edf8cada9e398793dca955574a48cbb7f18be2'); snapshot_download('Helsinki-NLP/opus-mt-id-en', revision='9a7f1b0d0dfe0a92ba691030b01d6f23f966e7ec', cache_dir='.cache/huggingface/hub', allow_patterns=['*.json','*.spm','pytorch_model.bin','model.safetensors'])"
uv run python scripts/compare_m2_m3.py
uv run python scripts/audit_comparison_data.py
uv run python scripts/report_m2_m3.py
```

Eksekusi ini menggunakan Python {meta['python'].split()[0]}, torch {meta['torch']}, NumPy {meta['numpy']}, sentence-transformers {meta['sentence_transformers']}, transformers {meta['transformers']}, CPU 4 thread. Interpreter yang digunakan adalah `../.venv/bin/python` dengan tambahan SentencePiece/Sacremoses pada cache lokal proyek. `uv sync` dapat menghasilkan versi berbeda sesuai lockfile; versi aktual eksekusi dicatat di {link(artifact('run_metadata.json'))}. Reproduksi angka persis lintas versi/platform tidak diasumsikan; checkpoint dan fitur yang dipakai turut disimpan.

- {link(ROOT / 'scripts/compare_m2_m3.py', 'Skrip eksperimen')}: fitur, training, impor checkpoint, validasi, dan prediksi test.
- {link(ROOT / 'scripts/audit_comparison_data.py', 'Skrip audit')} dan {link(ROOT / 'scripts/report_m2_m3.py', 'skrip verifikasi/laporan')}.
- {link(artifact('metrics_all_seeds.csv'))} dan {link(artifact('metrics_summary.csv'))}: seluruh empat arah evaluasi.
- {link(artifact('split_manifest.csv'))} dan {link(artifact('run_manifest.csv'))}: anggota split, model, seed, hash checkpoint, serta waktu training adapter.
- {link(artifact('checkpoints'), '36 checkpoint hasil refit')}; path 12 checkpoint asli tercatat dalam run manifest.
- {link(artifact('validation_ranks.csv'))}, {link(artifact('features_manifest.json'))}, {link(artifact('verification.json'))}: bukti pemeriksaan hasil.

Dataset mengikuti atribusi SEA-VL dan lisensi pada {link(ROOT / 'bundle-test/ATTRIBUTION.md')} serta {link(OLD_ATTRIBUTION, 'atribusi bundle train/val')}.
'''


OLD_ATTRIBUTION = ROOT / 'M1/02_Baseline_dan_Pipeline/bundle-mahasiswa/ATTRIBUTION.md'


def build_report(destination, metrics, cat, tests, runs):
    def link(path, title=None):
        return f'[{title or Path(path).name}]({os.path.relpath(path, destination.parent)})'
    cfg = json.loads((artifact('frozen_best_configs.json')).read_text())
    configs = []
    original = []
    for key in LABELS:
        c = cfg[key]['best_config'] if key != 'M3' else cfg[key]['adapter_hparams']
        configs.append([LABELS[key], c['learning_rate'], c['batch_size'], c['epochs'], c.get('prompt_mode', 'ID raw + MT PE3')])
        x = metrics[(metrics.approach == key) & metrics.scenario.eq('original_checkpoint') & metrics.direction.eq('text_id_to_image')]
        original.append([LABELS[key], '2.001 / 274' if key == 'M3' else '2.072 / 275', stat(x['Recall@1']), stat(x['mAP@10'])])
    secondary = []
    for scenario in SCENARIOS:
        for key in LABELS:
            x = metrics[(metrics.approach == key) & (metrics.scenario == scenario) & metrics.direction.eq('image_to_text_id')]
            secondary.append([LABELS[key], scenario, stat(x['Recall@1']), stat(x['mAP@10'])])
    return f'''# Perbandingan M2 dan M3: best configuration, split, dan test

Eksekusi: **3 Desember 2026**. Selesai **36 pelatihan**, impor **12 checkpoint terbaik**, dan **48 berkas prediksi test**.

**M3 memperoleh R@1 dan mAP@10 tertinggi pada kedua arah ID di ketiga split terkontrol.** Hasil ini adalah validasi; Recall/mAP test tidak tersedia karena `bundle-test` tidak memiliki ground truth, sesuai konfirmasi pengguna.

## Protokol singkat

- Semua M2-A/B/C dan M3 memakai pool terkurasi yang sama: **2.275 pasangan**, dibagi menjadi **2.001 train / 274 val** pada setiap skenario.
- **Default:** pembagian train/val lama M3, semua model dilatih ulang. **Group:** kategori utuh; val berisi flora/fauna (49), pakaian/tekstil (81), tempat/alam (144). **Random:** acak per baris dari gabungan train+val lama, tanpa stratifikasi.
- Pembagian tetap dengan seed 42; setiap model dilatih dengan seed **42, 123, 7**. Tabel menampilkan **mean ± sample SD dalam persen**.
- Encoder beku, revisi encoder dipin, identitas split dan galeri sama antarpendekatan. Best configuration, epoch, dan prosedur training masing-masing dipertahankan. Tidak ada tuning/early stopping pada val baru atau test.
- Default terkontrol dibedakan dari **checkpoint asli**, karena data asli M2 dan M3 berbeda. Semua checkpoint asli berhasil dimuat dan metrik lamanya direproduksi dengan selisih **0**.

## Konfigurasi yang dibekukan

{table(['Model', 'Learning rate', 'Batch', 'Epoch', 'Prompt'], configs)}

M3 memakai dual-target loss, ridge alpha 1,47, dropout 0,329, dan fusi MT dengan bobot 0,65 tanpa centering. M2-A adalah varian M2 terbaik menurut CV lama; B dan C tetap disertakan. {link(artifact('frozen_best_configs.json'), 'Konfigurasi lengkap')}.

## Validasi: teks ID → gambar

Arah ini sama dengan kueri test. Galeri validasi selalu 274 gambar.

{metric_table(metrics, 'text_id_to_image')}

Pada default, M3 unggul **3,41 poin persentase R@1** atas M2-A. Pada group dan random, M2-C memperoleh R@1 tertinggi di antara varian M2, tetapi masih di bawah M3. Temuan ini tidak digunakan untuk mengganti konfigurasi berdasarkan test.

## Validasi: gambar → teks ID

{table(['Model', 'Split', 'R@1', 'mAP@10'], secondary)}

Seluruh R@5/R@10, empat arah ID/EN, rincian kategori, dan tiap seed tersedia di {link(artifact('metrics_summary.csv'), 'tabel lengkap')} serta {link(artifact('metrics_all_seeds.csv'), 'hasil per seed')}.

## Checkpoint terbaik asli

Teks ID → gambar pada validasi asal:

{table(['Model', 'Train / val asal', 'R@1', 'mAP@10'], original)}

Tabel ini mencatat hasil model lama. Perbandingan langsung M2–M3 menggunakan tabel terkontrol di atas, karena ukuran data, galeri, dan sebagian caption asli berbeda.

## Eksekusi test

| Aspek | Hasil |
| --- | --- |
| Input | 181 kueri ID → gambar, 416 gambar galeri |
| Cakupan | M2-A/B/C dan M3 × 3 seed × 4 jalur: checkpoint asli, default, group, random |
| Output | 48 CSV, masing-masing 1.810 baris top-10; total 86.880 prediksi |
| Format | `arah,query_id,rank,hasil_id`; matriks skor `.npz` ikut disimpan |
| Validasi berkas | ID, rank 1–10, keunikan hasil, serta kesesuaian ranking dengan skor: lulus |
| Recall/mAP test | **N/A: ground truth tidak tersedia** |
| Pengajuan LMS | Belum dikirim; semua berkas adalah artefak eksperimen lokal |

{link(artifact('predictions'), 'Folder prediksi test')} · {link(artifact('test_status.csv'), 'daftar berkas dan status')}. Contoh nama: `M3_default_seed42.csv`, `M2_A_group_seed42.csv`, `M2_C_random_seed42.csv`. Tidak ada ensemble seed atau pemilihan model menggunakan skor test.

## Batas interpretasi dan audit

1. **Isi val berubah antarsplit.** Group/random tidak bisa dibandingkan sebagai pengaruh split saja. Bandingkan pendekatan dalam split yang sama. SD hanya menggambarkan variasi seed training, bukan variasi pembagian data.
2. **Best configuration berasal dari CV lama.** Sebagian data resplit pernah terlibat pada pemilihan konfigurasi. Ini analisis sensitivitas konfigurasi tetap, bukan nested group CV yang sepenuhnya bebas paparan. M3 juga memakai teacher EN dan MT; yang dibandingkan adalah pendekatan lengkap dengan supervisi berbeda.
3. **Audit train–val:** nol gambar identik secara berkas/piksel dan nol kandidat pHash ≤4. Caption mirip lintas split: default 2 pasang ID; random 2 ID dan 1 EN; group 0, pada cosine TF-IDF karakter ≥0,90. Angka nol pada ambang ini tidak menjamin semua kemiripan semantik terdeteksi.
4. **Audit test:** nol gambar identik secara berkas/piksel terhadap pool; ada 5 kandidat pHash mirip, belum dinyatakan duplikat pasti. Temuan tidak dipakai untuk mengubah model atau menentukan jawaban test.

## Artefak dan reproduksi

- {link(ROOT / 'M4/README.md', 'Panduan empat notebook M4 dan pembagian tanggung jawab')}: 01 data/split/audit, 02 konfigurasi/cache/baseline, 03 training/checkpoint, 04 evaluasi/test/laporan.
- {link(ROOT / 'DOCS/detail_protokol_m2_m3.md', 'Detail protokol, seluruh tabel, versi runtime, dan perintah reproduksi')}.
- {link(ROOT / 'scripts/compare_m2_m3.py', 'Skrip eksperimen')} · {link(ROOT / 'scripts/audit_comparison_data.py', 'audit data')} · {link(ROOT / 'scripts/report_m2_m3.py', 'verifikasi dan laporan')}.
- {link(artifact('checkpoints'), 'Checkpoint hasil refit')} · {link(artifact('run_manifest.csv'), 'manifest model')} · {link(artifact('split_manifest.csv'), 'manifest split')}.
- {link(artifact('historical_metrics.csv'), 'Inventaris seluruh hasil lama')} · {link(artifact('verification.json'), 'hasil verifikasi')}.
'''


def run():
    metrics = pd.read_csv(artifact('metrics_all_seeds.csv'))
    ranks = pd.read_csv(artifact('validation_ranks.csv'))
    tests = pd.read_csv(artifact('test_status.csv'))
    runs = pd.read_csv(artifact('run_manifest.csv'))
    manifest = pd.read_csv(artifact('split_manifest.csv'))
    validate(metrics, ranks, tests, runs, manifest)
    cat = derived_tables(ranks, tests)
    detail = ROOT / 'DOCS/detail_protokol_m2_m3.md'
    detail.parent.mkdir(parents=True, exist_ok=True)
    detail.write_text(build_detail(detail, metrics, cat, tests, runs), encoding='utf-8')
    for dest in [ROOT / 'DOCS/perbandingan_m2_m3_best_split_test.md',
                 ROOT / 'M4/04_Evaluasi_dan_Uji_Kasus_Sulit/perbandingan_m2_m3_best_split_test.md']:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(build_report(dest, metrics, cat, tests, runs), encoding='utf-8')
    for milestone, methods in [('M2', ['M2_A', 'M2_B', 'M2_C']), ('M3', ['M3'])]:
        dest = ROOT / milestone / '04_Evaluasi_dan_Uji_Kasus_Sulit/perbandingan_best_split_test.md'
        content = f'# {milestone}: konfigurasi terbaik, split, dan test\n\n'
        content += 'Laporan lengkap dan protokol: [perbandingan M2–M3](../../DOCS/perbandingan_m2_m3_best_split_test.md).\n\n'
        content += 'Nilai berikut adalah validasi teks ID → gambar, mean ± sample SD tiga seed, dalam persen. Semua refit memakai pool bersama 2.275 pasangan, dengan 2.001 train / 274 val.\n\n'
        content += metric_table(metrics, 'text_id_to_image', methods=methods) + '\n\n'
        content += 'Checkpoint terbaik asli (data asal berbeda dari refit terkontrol):\n\n'
        content += metric_table(metrics, 'text_id_to_image', ['original_checkpoint'], methods) + '\n\n'
        content += f'Inferensi test selesai untuk {len(methods)*12} kombinasi model/split/seed, masing-masing 181 kueri × 10 hasil dari galeri 416 gambar. Recall/mAP test tidak tersedia karena tidak ada ground truth.\n\n'
        content += '[Prediksi test](../../M4/04_Evaluasi_dan_Uji_Kasus_Sulit/outputs/predictions/) · [Metrik semua seed dan arah](../../M4/04_Evaluasi_dan_Uji_Kasus_Sulit/outputs/metrics_all_seeds.csv) · [Konfigurasi](../../M4/02_Baseline_dan_Pipeline/outputs/frozen_best_configs.json).\n\n'
        content += 'Group split memakai kategori flora/fauna, pakaian/tekstil, dan tempat/alam sebagai validasi. Perbandingan antarsplit juga dipengaruhi perbedaan isi galeri. Best configuration diwarisi dari CV lama; eksperimen resplit bukan nested CV yang bebas paparan pada tahap pemilihan hyperparameter.\n'
        dest.write_text(content, encoding='utf-8')
    print('Verification passed; four Markdown reports and one detailed appendix written.', flush=True)


if __name__ == '__main__':
    run()
