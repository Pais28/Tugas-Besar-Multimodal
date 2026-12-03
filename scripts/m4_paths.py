"""One canonical location for each M4 artifact, grouped by responsibility."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROLES = {
    '01': ROOT / 'M4/01_Data_dan_Etika_Data',
    '02': ROOT / 'M4/02_Baseline_dan_Pipeline',
    '03': ROOT / 'M4/03_Eksperimen_Penyejajaran_Fusi',
    '04': ROOT / 'M4/04_Evaluasi_dan_Uji_Kasus_Sulit',
}
ARTIFACT_ROLES = {
    'split_manifest.csv': '01', 'split_summary.json': '01',
    'image_fingerprints.csv': '01', 'leakage_audit.json': '01',
    'leakage_candidate_pairs.csv': '01', 'test_overlap_audit.csv': '01',
    'audit.log': '01', 'data_sources.json': '01',
    'features.npz': '02', 'features_manifest.json': '02',
    'frozen_best_configs.json': '02', 'historical_metrics.csv': '02',
    'test_translations.csv': '02',
    'checkpoints': '03', 'run_manifest.csv': '03', 'run_metadata.json': '03',
    'execution.log': '03', 'provenance': '03', 'migration_manifest.json': '03',
    'metrics_all_seeds.csv': '04', 'metrics_summary.csv': '04',
    'validation_ranks.csv': '04', 'per_category_metrics.csv': '04',
    'predictions': '04', 'test_status.csv': '04',
    'test_prediction_agreement.csv': '04', 'checkpoint_reproduction.csv': '04',
    'verification.json': '04', 'evaluation_metadata.json': '04',
    'notebook_validation.json': '04',
}


def artifact(name):
    return ROLES[ARTIFACT_ROLES[name]] / 'outputs' / name


def ensure_output_dirs():
    for role in ROLES.values():
        (role / 'outputs').mkdir(parents=True, exist_ok=True)
