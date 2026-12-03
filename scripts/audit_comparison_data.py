"""Data-only leakage audit; does not change splits, models, or hyperparameters."""
import hashlib
import re
import unicodedata

import numpy as np
import pandas as pd
from PIL import Image
from scipy.fft import dctn
from sklearn.feature_extraction.text import TfidfVectorizer

from m4_paths import artifact, ensure_output_dirs
from compare_m2_m3 import ROOT, OLD_DATA, load_pool, save_json


def clean(text):
    return re.sub(r'\W+', ' ', unicodedata.normalize('NFKC', str(text)).casefold()).strip()


def image_signatures(rows, root):
    signatures = []
    for row in rows.itertuples():
        path = root / row.file
        raw = path.read_bytes()
        with Image.open(path) as im:
            rgb = im.convert('RGB')
            pixel_hash = hashlib.sha256(str(rgb.size).encode() + rgb.tobytes()).hexdigest()
            gray = np.asarray(rgb.convert('L').resize((32, 32), Image.Resampling.LANCZOS), dtype=float)
            low = dctn(gray, norm='ortho')[:8, :8].flatten()
            bits = low > np.median(low[1:])
            phash = sum(int(bit) << i for i, bit in enumerate(bits))
        signatures.append(dict(image_id=row.image_id, file_sha256=hashlib.sha256(raw).hexdigest(),
                               pixel_sha256=pixel_hash, phash=phash))
    return pd.DataFrame(signatures)


def run():
    pool, _ = load_pool()
    gallery = pd.read_csv(ROOT / 'bundle-test/galeri-test.csv')
    sig = image_signatures(pool, OLD_DATA)
    test_sig = image_signatures(gallery, ROOT / 'bundle-test')
    pd.concat([sig.assign(dataset='train_val'), test_sig.assign(dataset='test')]).to_csv(artifact('image_fingerprints.csv'), index=False)
    pairs = []
    hashes = sig.phash.to_numpy(dtype=np.uint64)
    for i in range(len(pool)):
        distances = np.bitwise_count(hashes[i] ^ hashes[i + 1:])
        for offset in np.flatnonzero(distances <= 4):
            j = i + 1 + int(offset)
            pairs.append(dict(kind='image_phash_le4_candidate', left=i, right=j,
                              similarity=float(distances[offset])))
    for column in ['file_sha256', 'pixel_sha256']:
        for _, group in sig.groupby(column):
            indexes = group.index.tolist()
            for i, a in enumerate(indexes):
                for b in indexes[i + 1:]:
                    pairs.append(dict(kind=column, left=a, right=b, similarity=1.0))
    for language in ['caption_id', 'caption_en']:
        text = pool[language].map(clean)
        for _, group in text.groupby(text):
            indexes = group.index.tolist()
            for i, a in enumerate(indexes):
                for b in indexes[i + 1:]:
                    pairs.append(dict(kind=language + '_exact', left=a, right=b, similarity=1.0))
        matrix = TfidfVectorizer(analyzer='char_wb', ngram_range=(3, 5), dtype=np.float32).fit_transform(text)
        scores = (matrix @ matrix.T).tocoo()
        keep = (scores.row < scores.col) & (scores.data >= 0.9)
        for i, j, score in zip(scores.row[keep], scores.col[keep], scores.data[keep]):
            pairs.append(dict(kind=language + '_tfidf_ge090_candidate', left=int(i), right=int(j), similarity=float(score)))
    pair_df = pd.DataFrame(pairs, columns=['kind', 'left', 'right', 'similarity'])
    pair_df['left_id'] = [pool.iloc[i].image_id for i in pair_df.left]
    pair_df['right_id'] = [pool.iloc[i].image_id for i in pair_df.right]
    manifest = pd.read_csv(artifact('split_manifest.csv'))
    summaries = []
    for scenario, rows in manifest.groupby('scenario'):
        train = set(rows[rows.partition == 'train'].pool_index)
        pair_df['cross_' + scenario] = [(a in train) != (b in train) for a, b in zip(pair_df.left, pair_df.right)]
        summaries.append({'scenario': scenario, 'cross_split_counts':
                          pair_df[pair_df['cross_' + scenario]].groupby('kind').size().to_dict()})
    pair_df.to_csv(artifact('leakage_candidate_pairs.csv'), index=False)
    test_cross = []
    for i, row in test_sig.iterrows():
        for column in ['file_sha256', 'pixel_sha256']:
            for j in sig.index[sig[column] == row[column]]:
                test_cross.append({'kind': column, 'test_image_id': row.image_id, 'pool_image_id': sig.iloc[j].image_id})
        distances = np.bitwise_count(hashes ^ np.uint64(row.phash))
        for j in np.flatnonzero(distances <= 4):
            test_cross.append({'kind': 'image_phash_le4_candidate', 'test_image_id': row.image_id,
                               'pool_image_id': sig.iloc[j].image_id, 'hamming_distance': int(distances[j])})
    pd.DataFrame(test_cross, columns=['kind', 'test_image_id', 'pool_image_id', 'hamming_distance']).to_csv(artifact('test_overlap_audit.csv'), index=False)
    save_json(artifact('leakage_audit.json'), {
        'n_pool': len(pool), 'n_test_images': len(gallery),
        'pool_pair_counts': pair_df.groupby('kind').size().to_dict(),
        'split_audit': summaries,
        'test_overlap_counts': pd.Series([x['kind'] for x in test_cross], dtype=str).value_counts().to_dict(),
        'note': 'pHash <=4 and character TF-IDF cosine >=0.90 flag candidates; not proof of duplicates. Audit only; no test-driven selection or changes.',
    })
    print('Data audit complete', flush=True)


if __name__ == '__main__':
    run()
