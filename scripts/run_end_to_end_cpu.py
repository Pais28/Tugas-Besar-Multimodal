"""End-to-end CPU runner for milestones M1 through M4."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

MILESTONE_STEPS: dict[str, list[tuple[str, list[str], Path]]] = {
    "M1": [
        (
            "M1/02 Baseline zero-shot CLIP",
            [
                sys.executable,
                "-m",
                "jupyter",
                "nbconvert",
                "--to",
                "notebook",
                "--execute",
                "--inplace",
                "baseline_pipeline_m1_fix.ipynb",
            ],
            ROOT / "M1" / "02_Baseline_dan_Pipeline",
        ),
    ],
    "M2": [
        (
            "M2/02 Variant A (Linear Projection)",
            [
                sys.executable,
                "-m",
                "jupyter",
                "nbconvert",
                "--to",
                "notebook",
                "--execute",
                "--inplace",
                "M2/02_Baseline_dan_Pipeline/variant_a_linear_projection.ipynb",
            ],
            ROOT,
        ),
        (
            "M2/02 Variant B (Residual Bottleneck)",
            [
                sys.executable,
                "-m",
                "jupyter",
                "nbconvert",
                "--to",
                "notebook",
                "--execute",
                "--inplace",
                "M2/02_Baseline_dan_Pipeline/variant_b_residual_bottleneck.ipynb",
            ],
            ROOT,
        ),
        (
            "M2/02 Variant C (Combined)",
            [
                sys.executable,
                "-m",
                "jupyter",
                "nbconvert",
                "--to",
                "notebook",
                "--execute",
                "--inplace",
                "M2/02_Baseline_dan_Pipeline/variant_c_linear_proj_residual_bn.ipynb",
            ],
            ROOT,
        ),
        (
            "M2/03 Tuning Variant A (Linear Projection)",
            [
                sys.executable,
                "-m",
                "jupyter",
                "nbconvert",
                "--to",
                "notebook",
                "--execute",
                "--inplace",
                "M2/03_Eksperimen_Penyejajaran_Fusi/TUNE_EXPERIMENT/variant_a_linear_projection.ipynb",
            ],
            ROOT,
        ),
        (
            "M2/03 Tuning Variant B (Residual Bottleneck)",
            [
                sys.executable,
                "-m",
                "jupyter",
                "nbconvert",
                "--to",
                "notebook",
                "--execute",
                "--inplace",
                "M2/03_Eksperimen_Penyejajaran_Fusi/TUNE_EXPERIMENT/variant_b_residual_bottleneck.ipynb",
            ],
            ROOT,
        ),
        (
            "M2/03 Tuning Variant C (Combined)",
            [
                sys.executable,
                "-m",
                "jupyter",
                "nbconvert",
                "--to",
                "notebook",
                "--execute",
                "--inplace",
                "M2/03_Eksperimen_Penyejajaran_Fusi/TUNE_EXPERIMENT/variant_c_linear_proj_residual_bn.ipynb",
            ],
            ROOT,
        ),
    ],
    "M3": [
        (
            "M3/01 Audit keterwakilan dan etika data",
            [
                sys.executable,
                "-m",
                "jupyter",
                "nbconvert",
                "--to",
                "notebook",
                "--execute",
                "--inplace",
                "M3/01_Data_dan_Etika_Data/01_audit_keterwakilan_dan_etika.ipynb",
            ],
            ROOT,
        ),
        (
            "M3/02 Dual-target MT fusion tuning",
            [
                sys.executable,
                "-m",
                "jupyter",
                "nbconvert",
                "--to",
                "notebook",
                "--execute",
                "--inplace",
                "M3/02_Baseline_dan_Pipeline/01_dual_target_mt_fusion_tuning.ipynb",
            ],
            ROOT,
        ),
        (
            "M3/03 Final run dual-target MT fusion (seeds 42, 123, 7)",
            [
                sys.executable,
                "-m",
                "jupyter",
                "nbconvert",
                "--to",
                "notebook",
                "--execute",
                "--inplace",
                "M3/03_Eksperimen_Penyejajaran_Fusi/01_final_run_dual_target_mt_fusion.ipynb",
            ],
            ROOT,
        ),
        (
            "M3/04 Evaluasi dan uji kasus sulit",
            [
                sys.executable,
                "-m",
                "jupyter",
                "nbconvert",
                "--to",
                "notebook",
                "--execute",
                "--inplace",
                "M3/04_Evaluasi_dan_Uji_Kasus_Sulit/01_evaluasi_dan_uji_kasus_sulit.ipynb",
            ],
            ROOT,
        ),
    ],
    "M4": [
        (
            "M4/01-04 Pipeline notebook evaluasi dan perbandingan",
            [sys.executable, "scripts/execute_m4_notebooks.py"],
            ROOT,
        ),
        (
            "M4/04 Inferensi bundle-test model terbaik M3 (M3_random_seed42)",
            [
                sys.executable,
                "M4/04_Evaluasi_dan_Uji_Kasus_Sulit/outputs/inference_best_m3/run_inference.py",
            ],
            ROOT,
        ),
    ],
}


def build_cpu_env() -> dict[str, str]:
    """Return environment configured for reproducible CPU-only execution."""
    env = os.environ.copy()
    env["CUDA_VISIBLE_DEVICES"] = ""
    env["TOKENIZERS_PARALLELISM"] = "false"
    return env


def run_pipeline(
    milestones: list[str],
    skip_m2_tuning: bool = False,
    dry_run: bool = False,
) -> None:
    """Execute selected milestone steps sequentially on CPU."""
    env = build_cpu_env()
    for milestone in milestones:
        for label, cmd, cwd in MILESTONE_STEPS[milestone]:
            if skip_m2_tuning and "TUNE_EXPERIMENT" in cmd[-1]:
                continue
            target = cwd / cmd[-1]
            if not target.exists():
                raise FileNotFoundError(f"Target file not found: {target}")
            rel_cwd = cwd.relative_to(ROOT) if cwd != ROOT else Path(".")
            print(f"[{milestone}] {label} (cwd={rel_cwd})", flush=True)
            if dry_run:
                print(f"  DRY-RUN: {' '.join(cmd)}", flush=True)
                continue
            subprocess.run(cmd, cwd=str(cwd), env=env, check=True)


def main() -> None:
    """Parse CLI arguments and launch the CPU end-to-end pipeline."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--milestones",
        nargs="+",
        choices=list(MILESTONE_STEPS),
        default=list(MILESTONE_STEPS),
        help="Milestone yang akan dijalankan secara berurutan (default: M1 M2 M3 M4).",
    )
    parser.add_argument(
        "--skip-m2-tuning",
        action="store_true",
        help="Lewati notebook tuning M2/03 (TUNE_EXPERIMENT).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validasi keberadaan berkas dan tampilkan urutan perintah tanpa mengeksekusi.",
    )
    args = parser.parse_args()
    run_pipeline(
        milestones=args.milestones,
        skip_m2_tuning=args.skip_m2_tuning,
        dry_run=args.dry_run,
    )


if __name__ == "__main__":
    main()
