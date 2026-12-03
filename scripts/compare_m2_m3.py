"""Frozen best-config comparison. Run from any directory; never tunes on test.

Reuses selected definitions from the original notebooks, without executing their
tuning cells. Artifacts live in M4/{01,02,03,04} by responsibility.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import random
import re
import sys
import time
import unicodedata
from datetime import datetime
from zoneinfo import ZoneInfo

# Optional local dependency fallback; normal `uv sync` already supplies these.
LOCAL_DEPS = Path(__file__).resolve().parents[1] / '.cache/comparison-deps'
if LOCAL_DEPS.is_dir():
    sys.path.insert(0, str(LOCAL_DEPS))

import numpy as np
import pandas as pd
from PIL import Image
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader, TensorDataset

ROOT = Path(__file__).resolve().parents[1]
from m4_paths import artifact, ensure_output_dirs
M2 = ROOT / 'M2/03_Eksperimen_Penyejajaran_Fusi/TUNE_EXPERIMENT'
M3 = ROOT / 'M3/03_Eksperimen_Penyejajaran_Fusi'
DATA = ROOT / 'M3/01_Data_dan_Etika_Data'
OLD_DATA = ROOT / 'M1/02_Baseline_dan_Pipeline/bundle-mahasiswa'
M3CACHE = ROOT / 'M3/02_Baseline_dan_Pipeline/outputs/cache'
SEEDS = [42, 123, 7]
SPLIT_SEED = 42
VARIANTS = {
    'M2_A': ('variant_a_linear_projection', 'linear_proj'),
    'M2_B': ('variant_b_residual_bottleneck', 'residual_bn'),
    'M2_C': ('variant_c_linear_proj_residual_bn', 'combined'),
}
MODEL_EN = 'sentence-transformers/clip-ViT-B-32'
MODEL_ID = 'sentence-transformers/clip-ViT-B-32-multilingual-v1'
REV_EN = '327ab6726d33c0e22f920c83f2ff9e4bd38ca37f'
REV_ID = '58edf8cada9e398793dca955574a48cbb7f18be2'
MT_NAME = 'Helsinki-NLP/opus-mt-id-en'
METRICS = ['Recall@1', 'Recall@5', 'Recall@10', 'mAP@10']


def log(message):
    print(message, flush=True)


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def save_json(path, obj):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + '\n')


def norm(x):
    return (x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-8)).astype(np.float32)


def notebook_api(path, names, constants=()):
    """Load explicitly allowlisted definitions, not imports or notebook side effects."""
    nb = json.loads(path.read_text())
    nodes = []
    for cell in nb['cells']:
        if cell['cell_type'] != 'code':
            continue
        for node in ast.parse(''.join(cell['source'])).body:
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in names:
                nodes.append(node)
            elif isinstance(node, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id in constants for t in node.targets
            ):
                nodes.append(node)
    env = dict(globals())
    env.update(DEVICE='cpu', EMBED_DIM=512, BOTTLENECK_DIM=64, ALPHA_INIT=0.5,
               TEXT_BATCH_SIZE=32)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), 'exec'), env)
    assert all(name in env for name in names)
    return env


def apis():
    result = {}
    for key, (variant, _) in VARIANTS.items():
        classes = {'M2_A': ['LinearProjectionHead'],
                   'M2_B': ['ResidualBottleneckAdapter'],
                   'M2_C': ['LinearProjectionHead', 'ResidualBottleneckAdapter', 'CombinedAdapter']}[key]
        funcs = ['build_model', 'set_seed', 'make_scheduler', 'symmetric_infonce_loss',
                 'train_fast_cv_or_refit', 'l2_normalize_np', 'format_conditional_prompts',
                 'encode_prompt_ensemble', 'encode_text_id_by_mode']
        result[key] = notebook_api(M2 / f'{variant}.ipynb', classes + funcs,
                                   ['VISUAL_PREFIXES', 'PROMPT_MODES'])
    result['M3'] = notebook_api(
        M3 / '01_final_run_dual_target_mt_fusion.ipynb',
        ['DualTargetResidualAdapter', 'fit_ridge_projection', 'dual_target_loss',
         'symmetric_infonce', 'seed_everything', 'l2_normalize_np',
         'encode_mt_prompt_ensemble', 'fuse_embeddings'], ['MT_PROMPT_SPECS'])
    return result


def configs():
    result = {}
    for key, (variant, _) in VARIANTS.items():
        result[key] = json.loads((M2 / 'outputs' / variant / 'tuning/tuning_best_config.json').read_text())
    result['M3'] = json.loads((ROOT / 'M3/02_Baseline_dan_Pipeline/outputs/best_config.json').read_text())
    return result


def read_cache(path, df, meta_path, csv_path):
    meta = json.loads(meta_path.read_text())
    assert meta['csv_sha256'] == sha(csv_path), f'Stale cache: {path}'
    with np.load(path, allow_pickle=True) as z:  # Trusted, existing repository caches.
        result = {k: z[k] for k in z.files}
    assert np.array_equal(result['image_ids'].astype(str), df.image_id.astype(str))
    assert np.array_equal(result['files'].astype(str), df['file'].astype(str))
    for key, x in result.items():
        if x.ndim == 2 and x.shape[1] == 512:
            assert np.isfinite(x).all()
            assert np.allclose(np.linalg.norm(x, axis=1), 1, atol=1e-4)
    return result


def load_pool():
    frames, features = [], []
    for split in ['train', 'val']:
        df = pd.read_csv(DATA / f'{split}.csv')
        df['source_split'] = split
        features.append(read_cache(M3CACHE / f'{split}_features.npz', df,
                                   M3CACHE / f'{split}_features.json', DATA / f'{split}.csv'))
        frames.append(df)
    pool = pd.concat(frames, ignore_index=True)
    assert pool.image_id.is_unique
    f = {k: np.concatenate([x[k] for x in features]) for k in features[0]}
    return pool, f


def make_splits(pool):
    nval = int((pool.source_split == 'val').sum())
    counts = pool.category.value_counts().sort_index()
    choices = []
    for n in range(1, len(counts)):
        for subset in itertools.combinations(counts.index, n):
            if int(counts.loc[list(subset)].sum()) == nval:
                choices.append(subset)
    assert choices, 'No equal-sized category holdout; define a new protocol explicitly.'
    held_categories = choices[int(np.random.default_rng(SPLIT_SEED).integers(len(choices)))]
    random_val = np.random.default_rng(SPLIT_SEED).permutation(len(pool))[:nval]
    splits = {
        'default': np.flatnonzero(pool.source_split.eq('val')),
        'group': np.flatnonzero(pool.category.isin(held_categories)),
        'random': np.sort(random_val),
    }
    summary, manifests = [], []
    for name, va in splits.items():
        tr = np.setdiff1d(np.arange(len(pool)), va)
        assert len(tr) == len(pool) - nval and len(va) == nval
        assert not set(tr) & set(va)
        overlap = sorted(set(pool.iloc[tr].category) & set(pool.iloc[va].category))
        if name == 'group':
            assert not overlap
        summary.append(dict(scenario=name, n_train=len(tr), n_val=len(va),
                            category_overlap=overlap,
                            val_categories=sorted(pool.iloc[va].category.unique()),
                            split_seed=SPLIT_SEED))
        for part, idx in [('train', tr), ('val', va)]:
            rows = pool.iloc[idx][['image_id', 'category', 'source_split']].copy()
            rows.insert(0, 'pool_index', idx)
            rows.insert(0, 'partition', part)
            rows.insert(0, 'scenario', name)
            manifests.append(rows)
        splits[name] = (tr, va)
    pd.concat(manifests).to_csv(artifact('split_manifest.csv'), index=False)
    save_json(artifact('split_summary.json'), summary)
    return splits


def load_encoders():
    from sentence_transformers import SentenceTransformer
    # Model revisions are the same pinned revisions recorded in the M2 caches.
    en = SentenceTransformer(MODEL_EN, revision=REV_EN, device='cpu', local_files_only=True)
    tid = SentenceTransformer(MODEL_ID, revision=REV_ID, device='cpu', local_files_only=True)
    en.eval()
    tid.eval()
    return en, tid


def translate(texts):
    from transformers import MarianMTModel, MarianTokenizer
    snapshots = ROOT / '.cache/huggingface/hub/models--Helsinki-NLP--opus-mt-id-en/snapshots'
    candidates = sorted(p for p in snapshots.iterdir() if (p / 'config.json').exists())
    assert len(candidates) == 1, 'Download the original M3 Marian model into the local cache.'
    path = candidates[0]
    tok = MarianTokenizer.from_pretrained(str(path), local_files_only=True)
    model = MarianMTModel.from_pretrained(str(path), local_files_only=True).eval()
    model.generation_config.max_length = None
    output = []
    with torch.no_grad():
        for start in range(0, len(texts), 32):
            inp = tok([str(t).strip() for t in texts[start:start + 32]], return_tensors='pt',
                      padding=True, truncation=True, max_length=128)
            generated = model.generate(**inp, num_beams=1, max_new_tokens=96)
            output.extend(tok.batch_decode(generated, skip_special_tokens=True))
            log(f'MT {len(output)}/{len(texts)}')
    return output, path.name


def prepare_features(pool, f, api, cfg):
    path = artifact('features.npz')
    spec = {'train': sha(DATA / 'train.csv'), 'val': sha(DATA / 'val.csv'),
            'queries': sha(ROOT / 'bundle-test/kueri-test.csv'),
            'gallery': sha(ROOT / 'bundle-test/galeri-test.csv'),
            'script': sha(Path(__file__)), 'encoder_en': REV_EN, 'encoder_id': REV_ID}
    if path.exists() and json.loads((artifact('features_manifest.json')).read_text())['inputs'] == spec:
        log('Reusing verified comparison features')
        return dict(np.load(path, allow_pickle=False))
    en, tid = load_encoders()
    # A few original samples check that current inference is compatible with stored features.
    anchors = [0, 100, 2000]
    im = [Image.open(OLD_DATA / pool.iloc[i]['file']).convert('RGB') for i in anchors]
    anchor_e = en.encode(im, normalize_embeddings=True, show_progress_bar=False)
    anchor_t = tid.encode(pool.iloc[anchors].caption_id.tolist(), normalize_embeddings=True, show_progress_bar=False)
    for pic in im:
        pic.close()
    checks = {'image_max_abs': float(np.max(np.abs(anchor_e - f['E'][anchors]))),
              'text_max_abs': float(np.max(np.abs(anchor_t - f['T_ID'][anchors])))}
    assert checks['image_max_abs'] < 5e-4 and checks['text_max_abs'] < 5e-4, checks
    log(f'Encoder compatibility: {checks}')
    features = {k: f[k] for k in ['E', 'T_ID', 'T_EN', 'T_MT_pe3']}
    old_frames = [pd.read_csv(OLD_DATA / f'{s}.csv') for s in ['train', 'val']]
    old = pd.concat(old_frames, ignore_index=True)
    pos = pd.Index(old.image_id).get_indexer(pool.image_id)
    assert (pos >= 0).all()
    changed = np.flatnonzero(old.iloc[pos].caption_id.to_numpy() != pool.caption_id.to_numpy())
    features['M2_A'] = f['T_ID']
    for key in ['M2_B', 'M2_C']:
        variant = VARIANTS[key][0]
        mode = cfg[key]['best_config']['prompt_mode']
        arrays = []
        for split, df in zip(['train', 'val'], old_frames):
            base = M2 / 'outputs' / variant / 'cache_embeddings'
            z = read_cache(base / f'{split}_embeddings_{mode}.npz', df,
                           base / f'{split}_embeddings_{mode}.json', OLD_DATA / f'{split}.csv')
            arrays.append(z['T_ID'])
        features[key] = np.concatenate(arrays)[pos].copy()
        features[key][changed] = api[key]['encode_text_id_by_mode'](tid, pool.iloc[changed].caption_id.tolist(), mode)
        log(f'{key}: reused matching captions, re-encoded {len(changed)} corrected captions')
    queries = pd.read_csv(ROOT / 'bundle-test/kueri-test.csv')
    gallery = pd.read_csv(ROOT / 'bundle-test/galeri-test.csv')
    assert queries.query_id.is_unique and gallery.image_id.is_unique
    assert set(queries.arah) == {'teks_ID->gambar'}
    test_images = []
    for start in range(0, len(gallery), 16):
        images = [Image.open(ROOT / 'bundle-test' / p).convert('RGB') for p in gallery['file'].iloc[start:start + 16]]
        test_images.append(en.encode(images, batch_size=16, normalize_embeddings=True, show_progress_bar=False))
        for pic in images:
            pic.close()
        log(f'Test images {min(start + 16, len(gallery))}/{len(gallery)}')
    features['test_E'] = np.concatenate(test_images).astype(np.float32)
    texts = queries.teks.tolist()
    for key in VARIANTS:
        features[f'test_{key}'] = api[key]['encode_text_id_by_mode'](tid, texts, cfg[key]['best_config']['prompt_mode'])
        log(f'Test text embeddings: {key}')
    features['test_T_ID'] = features['test_M2_A']
    # MT quality check uses training captions only, not test labels or outcomes.
    mt_anchor_text = pool.iloc[anchors].caption_id.tolist()
    translated, mt_revision = translate(mt_anchor_text + texts)
    old_mt = pd.read_csv(M3CACHE / 'translations_train.csv')
    translation_column = 'caption_mt_en' if 'caption_mt_en' in old_mt else old_mt.columns[-1]
    expected = old_mt.iloc[anchors][translation_column].astype(str).tolist()
    checks['mt_anchor_translations_match'] = translated[:len(anchors)] == expected
    checks['mt_anchor_expected'] = expected
    checks['mt_anchor_observed'] = translated[:len(anchors)]
    assert checks['mt_anchor_translations_match'], checks
    translations = translated[len(anchors):]
    pd.DataFrame({'query_id': queries.query_id, 'caption_id': texts, 'translation_en': translations}).to_csv(artifact('test_translations.csv'), index=False)
    features['test_T_MT_pe3'] = api['M3']['encode_mt_prompt_ensemble'](
        translations, en, api['M3']['MT_PROMPT_SPECS']['mt_pe3'], batch_size=32)
    for k, x in features.items():
        assert np.isfinite(x).all() and x.shape[1] == 512, k
        assert np.allclose(np.linalg.norm(x, axis=1), 1, atol=1e-4), k
    np.savez_compressed(path, **features)
    save_json(artifact('features_manifest.json'), {'inputs': spec, 'compatibility': checks,
              'mt_revision': mt_revision, 'corrected_captions_reencoded': len(changed),
              'feature_sha256': sha(path)})
    return features


def train_m3(api, cfg, f, tr, seed):
    api['seed_everything'](seed)
    hp = cfg['adapter_hparams']
    w, b = api['fit_ridge_projection'](f['T_ID'][tr], f['T_EN'][tr], hp['ridge_alpha'])
    model = api['DualTargetResidualAdapter'](512, cfg['architecture']['hidden_dim'], hp['dropout'], w, b)
    ds = TensorDataset(*[torch.tensor(f[k][tr]) for k in ['E', 'T_ID', 'T_EN']])
    loader = DataLoader(ds, batch_size=hp['batch_size'], shuffle=True,
                        generator=torch.Generator().manual_seed(seed))
    opt = torch.optim.AdamW(model.parameters(), lr=hp['learning_rate'], weight_decay=hp['weight_decay'])
    epochs, warmup, eta = hp['epochs'], hp['warmup_epochs'], hp['eta_min_ratio']
    def lr_lambda(ep):
        if warmup > 0 and ep < warmup:
            return (ep + 1) / warmup
        prog = (ep - warmup) / max(1, epochs - warmup)
        return eta + (1 - eta) * 0.5 * (1 + np.cos(np.pi * prog))
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lr_lambda)
    losses = []
    for _ in range(epochs):
        model.train()
        total = 0
        for e, t, en in loader:
            opt.zero_grad()
            loss = api['dual_target_loss'](model(t), e, en, hp['temperature'], hp['lambda_distill'], hp['beta_cos'])
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), hp['grad_clip_norm'])
            opt.step()
            total += loss.item() * len(e)
        sched.step()
        losses.append(total / len(tr))
    return model.eval(), {'train_loss': losses, 'epochs': epochs}


def rank_metrics(q, g, query_ids, gallery_ids):
    order = np.argsort(-(q @ g.T), axis=1, kind='stable')
    relevant = gallery_ids[order] == query_ids[:, None]
    assert np.all(relevant.sum(axis=1) == 1), 'Expected one labelled image-caption pair per item'
    ranks = relevant.argmax(axis=1) + 1
    values = {f'Recall@{k}': float(np.mean(ranks <= k)) for k in [1, 5, 10]}
    values['mAP@10'] = float(np.mean(np.where(ranks <= 10, 1 / ranks, 0)))
    return values, ranks


def embed(model, key, f, cfg, prefix=''):
    with torch.no_grad():
        z = model(torch.tensor(f[prefix + ('T_ID' if key == 'M3' else key)])).numpy()
    if key == 'M3':
        fusion = cfg[key]['fusion_hparams']
        assert not fusion['use_centering'], 'Implement train-only centering before enabling it.'
        z = norm((1 - fusion['w_mt']) * z + fusion['w_mt'] * f[prefix + 'T_MT_pe3'])
    return z


def export_test(key, scenario, seed, z, features):
    queries = pd.read_csv(ROOT / 'bundle-test/kueri-test.csv')
    gallery = pd.read_csv(ROOT / 'bundle-test/galeri-test.csv')
    sim = z @ features['test_E'].T
    order = np.argsort(-sim, axis=1, kind='stable')[:, :10]
    result = pd.DataFrame({
        'arah': np.repeat(queries.arah.to_numpy(), 10),
        'query_id': np.repeat(queries.query_id.to_numpy(), 10),
        'rank': np.tile(np.arange(1, 11), len(queries)),
        'hasil_id': gallery.image_id.to_numpy()[order].ravel(),
    })
    assert len(result) == len(queries) * 10
    assert result.groupby('query_id').hasil_id.nunique().eq(10).all()
    file = artifact('predictions') / f'{key}_{scenario}_seed{seed}.csv'
    file.parent.mkdir(exist_ok=True)
    result.to_csv(file, index=False)
    np.savez_compressed(file.with_suffix('.npz'), scores=sim,
                        query_ids=queries.query_id.to_numpy(dtype=str),
                        gallery_ids=gallery.image_id.to_numpy(dtype=str))
    return {'approach': key, 'scenario': scenario, 'seed': seed,
            'n_queries': len(queries), 'n_gallery': len(gallery), 'n_predictions': len(result),
            'status': 'predictions_complete_ground_truth_unavailable',
            **{m: None for m in METRICS}, 'file': str(file.relative_to(ROOT)), 'sha256': sha(file)}


def evaluate(model, key, scenario, seed, features, cfg, va, pool, metric_rows, rank_rows):
    z = embed(model, key, features, cfg)
    ids = pool.image_id.to_numpy(dtype=str)[va]
    pairs = {
        'image_to_text_id': (features['E'][va], z[va]),
        'text_id_to_image': (z[va], features['E'][va]),
        'image_to_text_en': (features['E'][va], features['T_EN'][va]),
        'text_en_to_image': (features['T_EN'][va], features['E'][va]),
    }
    for direction, (q, g) in pairs.items():
        metrics, ranks = rank_metrics(q, g, ids, ids)
        meta = dict(approach=key, scenario=scenario, seed=seed, direction=direction,
                    n_query=len(va), n_gallery=len(va))
        metric_rows.append({**meta, **metrics})
        rank_rows.extend({**meta, 'image_id': ids[i], 'category': pool.iloc[j].category,
                          'rank': int(ranks[i])} for i, j in enumerate(va))
    return export_test(key, scenario, seed, embed(model, key, features, cfg, 'test_'), features)


def historical_inventory(cfg):
    rows = []
    for key, (variant, _) in VARIANTS.items():
        for stage, rel in [('baseline_02', ROOT / 'M2/02_Baseline_dan_Pipeline/outputs' / variant / 'metrics_all_seeds.csv'),
                           ('baseline_03', M2 / 'outputs' / variant / 'metrics_all_seeds.csv'),
                           ('best_tuned', M2 / 'outputs' / variant / 'tuning/tuned_metrics_all_seeds.csv')]:
            x = pd.read_csv(rel)
            x['approach'], x['stage'], x['source'] = key, stage, str(rel.relative_to(ROOT))
            rows.append(x)
    x = pd.read_csv(M3 / 'outputs/raw_val_metrics_all_seeds.csv')
    x['approach'], x['stage'], x['source'] = 'M3', 'best_tuned', str((M3 / 'outputs/raw_val_metrics_all_seeds.csv').relative_to(ROOT))
    rows.append(x)
    pd.concat(rows, ignore_index=True).to_csv(artifact('historical_metrics.csv'), index=False)
    save_json(artifact('frozen_best_configs.json'), cfg)


def configure_runtime():
    torch.set_num_threads(4)
    # May already be configured in an interactive kernel.
    try:
        torch.set_num_interop_threads(1)
    except RuntimeError:
        pass
    ensure_output_dirs()


def load_features():
    """Read the verified existing features without requiring encoder/model downloads."""
    manifest = json.loads(artifact('features_manifest.json').read_text())
    for key, path in [('train', DATA / 'train.csv'), ('val', DATA / 'val.csv'),
                      ('queries', ROOT / 'bundle-test/kueri-test.csv'),
                      ('gallery', ROOT / 'bundle-test/galeri-test.csv')]:
        assert manifest['inputs'][key] == sha(path), f'Changed input: {path}'
    assert manifest['inputs']['encoder_en'] == REV_EN
    assert manifest['inputs']['encoder_id'] == REV_ID
    assert sha(artifact('features.npz')) == manifest['feature_sha256']
    with np.load(artifact('features.npz'), allow_pickle=False) as z:
        features = {key: z[key] for key in z.files}
    for key, array in features.items():
        assert np.isfinite(array).all() and array.shape[1] == 512, key
        assert np.allclose(np.linalg.norm(array, axis=1), 1, atol=1e-4), key
    return features


def load_splits(pool):
    manifest = pd.read_csv(artifact('split_manifest.csv'))
    result = {}
    for scenario in ['default', 'group', 'random']:
        rows = manifest[manifest.scenario == scenario]
        assert np.array_equal(pool.iloc[rows.pool_index].image_id.to_numpy(), rows.image_id.to_numpy())
        tr = rows[rows.partition == 'train'].pool_index.to_numpy()
        va = rows[rows.partition == 'val'].pool_index.to_numpy()
        assert len(tr) == 2001 and len(va) == 274 and not set(tr) & set(va)
        assert set(tr) | set(va) == set(range(len(pool)))
        if scenario == 'group':
            assert not set(pool.iloc[tr].category) & set(pool.iloc[va].category)
        result[scenario] = (tr, va)
    return result


def build_adapter(key, api, cfg):
    if key in VARIANTS:
        return api[key]['build_model']()
    return api[key]['DualTargetResidualAdapter'](
        512, cfg[key]['architecture']['hidden_dim'], cfg[key]['adapter_hparams']['dropout'])


def runtime_metadata():
    import sentence_transformers, transformers, sklearn
    return {
        'completed_at_jakarta': datetime.now(ZoneInfo('Asia/Jakarta')).isoformat(),
        'python': sys.version, 'torch': torch.__version__, 'numpy': np.__version__,
        'pandas': pd.__version__, 'sentence_transformers': sentence_transformers.__version__,
        'transformers': transformers.__version__, 'sklearn': sklearn.__version__,
        'device': 'cpu', 'torch_threads': 4, 'seeds': SEEDS, 'split_seed': SPLIT_SEED,
        'n_controlled_runs': 36, 'n_imported_checkpoints': 12, 'test_ground_truth': False,
        'script_path': str(Path(__file__).relative_to(ROOT)),
        'script_sha256': sha(Path(__file__)),
        'source_notebook_sha256': {str(p.relative_to(ROOT)): sha(p) for p in
            [M2 / f'{v}.ipynb' for v, _ in VARIANTS.values()] + [M3 / '01_final_run_dual_target_mt_fusion.ipynb']},
        'dataset_sha256': {str(p.relative_to(ROOT)): sha(p) for p in
            [DATA / 'train.csv', DATA / 'val.csv', OLD_DATA / 'train.csv', OLD_DATA / 'val.csv',
             ROOT / 'bundle-test/galeri-test.csv', ROOT / 'bundle-test/kueri-test.csv']},
    }


def train_experiments(pool, splits, features, api, cfg):
    """Role 03: fit 36 adapters and save checkpoints; no test inference."""
    configure_runtime()
    run_rows = []
    ckpt_dir = artifact('checkpoints')
    ckpt_dir.mkdir(exist_ok=True)
    # All controlled runs use the same curated pool and exactly the same manifests.
    for scenario, (tr, va) in splits.items():
        for key in list(VARIANTS) + ['M3']:
            for seed in SEEDS:
                start = time.perf_counter()
                file = ckpt_dir / f'{key}_{scenario}_seed{seed}.pt'
                if key in VARIANTS:
                    model, history = api[key]['train_fast_cv_or_refit'](
                        api[key]['build_model'], features['E'][tr], features[key][tr],
                        None, None, cfg[key]['best_config'], seed=seed)
                else:
                    model, history = train_m3(api[key], cfg[key], features, tr, seed)
                assert all(torch.isfinite(v).all() for v in model.state_dict().values())
                elapsed = time.perf_counter() - start
                torch.save({'state_dict': model.state_dict(), 'config': cfg[key], 'history': history,
                            'seed': seed, 'scenario': scenario,
                            'train_ids': pool.iloc[tr].image_id.tolist(),
                            'val_ids': pool.iloc[va].image_id.tolist()}, file)
                run_rows.append(dict(approach=key, scenario=scenario, seed=seed,
                                     train_seconds=elapsed, trainable_parameters=sum(p.numel() for p in model.parameters()),
                                     n_train=len(tr), n_val=len(va), checkpoint=str(file.relative_to(ROOT)),
                                     checkpoint_sha256=sha(file)))
                log(f'{key} {scenario} seed={seed}: trained {elapsed:.1f}s; checkpoint saved')
    pd.DataFrame(run_rows).to_csv(artifact('run_manifest.csv'), index=False)
    meta = runtime_metadata()
    meta['n_imported_checkpoints'] = 0
    save_json(artifact('run_metadata.json'), meta)
    return pd.DataFrame(run_rows)


def evaluate_experiments(pool, splits, features, api, cfg):
    """Role 04: evaluate saved adapters and original checkpoints without training."""
    configure_runtime()
    metric_rows, rank_rows, test_rows, reproduction = [], [], [], []
    existing = pd.read_csv(artifact('run_manifest.csv'))
    controlled = existing[existing.scenario != 'original_checkpoint']
    assert len(controlled) == 36
    run_rows = controlled.to_dict('records')
    for row in controlled.itertuples():
        key, scenario, seed = row.approach, row.scenario, row.seed
        path = ROOT / row.checkpoint
        assert sha(path) == row.checkpoint_sha256
        ck = torch.load(path, map_location='cpu', weights_only=False)
        tr, va = splits[scenario]
        assert ck['config'] == cfg[key]
        assert ck['seed'] == seed and ck['scenario'] == scenario
        assert ck['train_ids'] == pool.iloc[tr].image_id.tolist()
        assert ck['val_ids'] == pool.iloc[va].image_id.tolist()
        model = build_adapter(key, api, cfg)
        model.load_state_dict(ck['state_dict'], strict=True)
        model.eval()
        test_rows.append(evaluate(model, key, scenario, seed, features, cfg,
                                  va, pool, metric_rows, rank_rows))
        log(f'{key} {scenario} seed={seed}: evaluated saved checkpoint')
    # Import the original best checkpoints too. These are an explicitly separate legacy track.
    for key in list(VARIANTS) + ['M3']:
        for seed in SEEDS:
            if key in VARIANTS:
                variant, short = VARIANTS[key]
                file = M2 / 'outputs' / variant / f'tuning/checkpoints/best_{short}_tuned_seed{seed}.pt'
                ck = torch.load(file, map_location='cpu', weights_only=False)
                assert all(ck['config'][k] == v for k, v in cfg[key]['best_config'].items())
                model = api[key]['build_model']()
                model.load_state_dict(ck['model_state_dict'], strict=True)
                val = pd.read_csv(OLD_DATA / 'val.csv')
                mode = cfg[key]['best_config']['prompt_mode']
                base = M2 / 'outputs' / variant / 'cache_embeddings'
                old_f = read_cache(base / f'val_embeddings_{mode}.npz', val,
                                   base / f'val_embeddings_{mode}.json', OLD_DATA / 'val.csv')
                model.eval()
                with torch.no_grad():
                    z = model(torch.tensor(old_f['T_ID'])).numpy()
                expected_path = M2 / 'outputs' / variant / 'tuning/tuned_metrics_all_seeds.csv'
            else:
                file = M3 / f'outputs/checkpoints/dual_target_adapter_seed{seed}.pt'
                ck = torch.load(file, map_location='cpu', weights_only=False)
                assert ck['best_config'] == cfg[key]
                model = api[key]['DualTargetResidualAdapter'](512, 128, cfg[key]['adapter_hparams']['dropout'])
                model.load_state_dict(ck['state_dict'], strict=True)
                model.eval()
                _, va = splits['default']
                val = pool.iloc[va]
                old_f = {k: features[k][va] for k in ['E', 'T_EN']}
                z = embed(model, key, features, cfg)[va]
                expected_path = M3 / 'outputs/raw_val_metrics_all_seeds.csv'
            ids = val.image_id.to_numpy(dtype=str)
            expected = pd.read_csv(expected_path)
            for direction, (q, g) in {
                'image_to_text_id': (old_f['E'], z), 'text_id_to_image': (z, old_f['E']),
                'image_to_text_en': (old_f['E'], old_f['T_EN']),
                'text_en_to_image': (old_f['T_EN'], old_f['E']),
            }.items():
                m, _ = rank_metrics(q, g, ids, ids)
                prior = expected[(expected.seed == seed) & (expected.direction == direction)].iloc[0]
                delta = max(abs(float(prior[k]) - m[k]) for k in METRICS)
                reproduction.append(dict(approach=key, seed=seed, direction=direction, max_metric_abs_diff=delta))
                assert delta < 1e-5, (key, seed, direction, delta)
                metric_rows.append(dict(approach=key, scenario='original_checkpoint', seed=seed,
                                        direction=direction, n_query=len(val), n_gallery=len(val), **m))
            test_rows.append(export_test(key, 'original_checkpoint', seed,
                                         embed(model, key, features, cfg, 'test_'), features))
            run_rows.append(dict(approach=key, scenario='original_checkpoint', seed=seed,
                                 train_seconds=0, trainable_parameters=sum(p.numel() for p in model.parameters()),
                                 n_train=2072 if key in VARIANTS else 2001, n_val=len(val),
                                 checkpoint=str(file.relative_to(ROOT)), checkpoint_sha256=sha(file)))
            log(f'Imported and reproduced {key} original checkpoint seed={seed}')
    pd.DataFrame(metric_rows).to_csv(artifact('metrics_all_seeds.csv'), index=False)
    pd.DataFrame(rank_rows).to_csv(artifact('validation_ranks.csv'), index=False)
    pd.DataFrame(test_rows).to_csv(artifact('test_status.csv'), index=False)
    pd.DataFrame(run_rows).to_csv(artifact('run_manifest.csv'), index=False)
    pd.DataFrame(reproduction).to_csv(artifact('checkpoint_reproduction.csv'), index=False)
    summary = pd.DataFrame(metric_rows).groupby(['approach', 'scenario', 'direction'])[METRICS].agg(['mean', 'std'])
    summary.columns = ['_'.join(c) for c in summary.columns]
    summary.to_csv(artifact('metrics_summary.csv'))
    save_json(artifact('evaluation_metadata.json'), runtime_metadata())
    log('Evaluation complete: 36 saved adapters + 12 original checkpoints.')
    return pd.DataFrame(metric_rows)


def run():
    configure_runtime()
    api, cfg = apis(), configs()
    historical_inventory(cfg)
    pool, cached = load_pool()
    splits = make_splits(pool)
    features = prepare_features(pool, cached, api, cfg)
    train_experiments(pool, splits, features, api, cfg)
    evaluate_experiments(pool, splits, features, api, cfg)


if __name__ == '__main__':
    run()
