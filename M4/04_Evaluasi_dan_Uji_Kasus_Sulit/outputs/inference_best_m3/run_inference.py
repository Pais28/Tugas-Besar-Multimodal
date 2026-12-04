"""Fresh M3 adapter/fusion inference using verified frozen-encoder caches."""
from pathlib import Path
import sys
sys.dont_write_bytecode = True
ROOT = next(p for p in Path(__file__).resolve().parents if (p/'pyproject.toml').exists())
sys.path.insert(0, str(ROOT/'scripts'))
import compare_m2_m3 as ex
from m4_paths import artifact
import pandas as pd
import numpy as np
import torch
import time
from datetime import datetime
from zoneinfo import ZoneInfo

out = Path(__file__).resolve().parent
ex.configure_runtime()
metrics = pd.read_csv(artifact('metrics_all_seeds.csv'))
controlled = metrics[(metrics.scenario != 'original_checkpoint') & metrics.direction.eq('text_id_to_image')]
assert len(controlled) == 36
selected = controlled.sort_values(['Recall@1','mAP@10'], ascending=False, kind='stable').iloc[0]
assert selected.approach == 'M3'
key = f'M3_{selected.scenario}_seed{int(selected.seed)}'
runs = pd.read_csv(artifact('run_manifest.csv'))
run = runs[(runs.approach == selected.approach) & (runs.scenario == selected.scenario) & (runs.seed == selected.seed)].iloc[0]
checkpoint = ROOT/run.checkpoint
assert ex.sha(checkpoint) == run.checkpoint_sha256
cfg = ex.configs()
ck = torch.load(checkpoint, map_location='cpu', weights_only=False)
assert ck['config'] == cfg['M3'] and ck['seed'] == int(selected.seed) and ck['scenario'] == selected.scenario
features = ex.load_features()
queries = pd.read_csv(ROOT/'bundle-test/kueri-test.csv')
gallery = pd.read_csv(ROOT/'bundle-test/galeri-test.csv')
fingerprints = pd.read_csv(artifact('image_fingerprints.csv'))
test_hashes = fingerprints[fingerprints.dataset == 'test'].set_index('image_id')
for row in gallery.itertuples():
    assert ex.sha(ROOT/'bundle-test'/row.file) == test_hashes.loc[row.image_id,'file_sha256']
api = ex.apis()
model = ex.build_adapter('M3', api, cfg)
model.load_state_dict(ck['state_dict'], strict=True)
model.eval()
start = time.perf_counter()
z = ex.embed(model, 'M3', features, cfg, 'test_')
scores = z @ features['test_E'].T
order = np.argsort(-scores, axis=1, kind='stable')[:,:10]
elapsed = time.perf_counter()-start
pred = pd.DataFrame({'arah': np.repeat(queries.arah.to_numpy(),10),
                     'query_id': np.repeat(queries.query_id.to_numpy(),10),
                     'rank': np.tile(np.arange(1,11),len(queries)),
                     'hasil_id': gallery.image_id.to_numpy()[order].ravel()})
assert scores.shape == (181,416) and np.isfinite(scores).all()
assert len(pred) == 1810 and pred.groupby('query_id').hasil_id.nunique().eq(10).all()
file = out/f'{key}.csv'
pred.to_csv(file,index=False)
scored = pred.copy()
scored['cosine_similarity'] = np.take_along_axis(scores,order,axis=1).ravel()
scored.to_csv(out/f'{key}_with_scores.csv',index=False)
np.savez_compressed(out/f'{key}.npz',scores=scores,query_ids=queries.query_id.to_numpy(dtype=str),gallery_ids=gallery.image_id.to_numpy(dtype=str))
prior = artifact('predictions')/f'{key}.csv'
ex.save_json(out/'inference_metadata.json',{
    'executed_at_jakarta':datetime.now(ZoneInfo('Asia/Jakarta')).isoformat(),
    'model':'M3','scenario':selected.scenario,'seed':int(selected.seed),
    'selection_rule':'Maximum validation text_ID-to-image Recall@1 across 36 controlled runs; tie-break mAP@10. No selection from test outcomes.',
    'selection_validation_metrics':{k:float(selected[k]) for k in ex.METRICS},
    'checkpoint':str(checkpoint.relative_to(ROOT)), 'checkpoint_sha256':ex.sha(checkpoint),
    'frozen_features_reused':True,'features_sha256':ex.sha(artifact('features.npz')),
    'test_image_sha256_checks_passed':len(gallery),'n_queries':len(queries),'n_gallery':len(gallery),
    'n_top10_rows':len(pred),'fresh_adapter_fusion_scoring_seconds':elapsed,
    'output_csv_sha256':ex.sha(file),'matches_previous_prediction_csv':ex.sha(file)==ex.sha(prior),
    'test_metrics':{k:None for k in ex.METRICS},'test_ground_truth_available':False,
    'script_sha256':ex.sha(Path(__file__)), 'torch_version':torch.__version__,
    'note':'Local experiment only; does not replace or submit the group LMS prediction file.'})
print(key, 'fresh inference complete:', scores.shape, 'scores;',len(pred),'top-10 rows')
print('All 416 test images match the cached source fingerprints.')
print('Test metrics unavailable: no ground truth.')
