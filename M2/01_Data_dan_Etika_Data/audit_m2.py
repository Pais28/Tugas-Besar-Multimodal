#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Audit M2: protokol tuning zero-leakage dan status kebocoran bundel.

Empat hal yang dibuktikan dari artefak, bukan dari narasi README:

1. Provenance data: SHA-256 ``train.csv`` / ``val.csv`` yang tercatat pada
   manifest cache embedding dan metadata tuning harus sama dengan berkas M1.
2. Kemurnian seleksi: ``tuning_trials.csv`` hanya memuat metrik CV pada
   ``train.csv``, jumlah trial cocok dengan config, dan 5 fold.
3. Evaluasi akhir: semua metadata run mengevaluasi split ``val``.
4. Early stopping baseline untuned memakai ``val_loss`` pada ``val.csv``,
   sehingga angka untuned tidak sepenuhnya held-out.

Bagian terakhir menimbang kebocoran bundel M1 yang dipakai M2 memakai definisi
audit final: dHash <= 6 sadar rotasi, caption identik, caption mirip >= 0,90,
dan sesi burst. Hasilnya dipakai untuk menjelaskan kenapa M3 mengkurasi ulang.

Contoh:
    uv run python M2/01_Data_dan_Etika_Data/audit_m2.py
    uv run python M2/01_Data_dan_Etika_Data/audit_m2.py --check
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

import common as C

VARIANTS = [
    "variant_a_linear_projection",
    "variant_b_residual_bottleneck",
    "variant_c_linear_proj_residual_bn",
]

M2_CLAIMS = {
    "n_manifest": 24,
    "n_train": 2072,
    "n_val": 275,
    "trial_a": 60,
    "trial_b": 61,
    "trial_c": 61,
    "cv_folds": 5,
    "early_stop_patience": 10,
    "bundle_dhash_pairs": 6,
    "bundle_caption_id": 10,
    "bundle_caption_en": 10,
    "val_caption_id_rows": 11,
    "val_caption_en_rows": 11,
    "val_caption_union": 12,
    "bundle_direct_val": 20,
    "bundle_n_eff": 255,
    "bundle_plus_sesi": 173,
    "baseline_folder_overwritten": 3,
    # Angka metrik Varian A yang dikutip panduan ujian.
    "a_r1_untuned": 33.45,
    "a_r1_tuned": 31.27,
}


def judul(teks: str) -> None:
    print("\n" + "=" * 70)
    print(teks)
    print("=" * 70)


def baca_json(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# 1. Provenance
# ---------------------------------------------------------------------------
def audit_provenance(m2_tuned: Path, sha_aktual: dict[str, str],
                     baris_aktual: dict[str, int]) -> pd.DataFrame:
    """Cocokkan SHA-256 dan jumlah baris yang tercatat dengan berkas asli."""
    rows = []
    for varian in VARIANTS:
        basis = m2_tuned / "outputs" / varian
        for manifest in sorted((basis / "cache_embeddings").glob("*.json")):
            data = baca_json(manifest)
            split = data.get("split")
            if split not in sha_aktual:
                continue
            rows.append({
                "varian": varian,
                "sumber": f"cache_embeddings/{manifest.name}",
                "split": split,
                "sha_tercatat": data.get("csv_sha256"),
                "sha_aktual": sha_aktual[split],
                "sha_cocok": data.get("csv_sha256") == sha_aktual[split],
                "baris_tercatat": data.get("n_rows"),
                "baris_aktual": baris_aktual[split],
                "baris_cocok": data.get("n_rows") == baris_aktual[split],
            })

        meta = baca_json(basis / "tuning" / "tuned_run_metadata.json")
        for split, tercatat in (meta.get("split_sha256") or {}).items():
            if split not in sha_aktual:
                continue
            rows.append({
                "varian": varian,
                "sumber": "tuning/tuned_run_metadata.json",
                "split": split,
                "sha_tercatat": tercatat,
                "sha_aktual": sha_aktual[split],
                "sha_cocok": tercatat == sha_aktual[split],
                "baris_tercatat": None,
                "baris_aktual": baris_aktual[split],
                "baris_cocok": None,
            })
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# 2. Kemurnian seleksi
# ---------------------------------------------------------------------------
def audit_seleksi(m2_tuned: Path) -> pd.DataFrame:
    """Cek artefak tuning: metrik CV saja, jumlah trial konsisten, 5 fold."""
    rows = []
    for varian in VARIANTS:
        basis = m2_tuned / "outputs" / varian
        trials_path = basis / "tuning" / "tuning_trials.csv"
        config = baca_json(basis / "tuning" / "tuning_best_config.json")
        if not trials_path.exists():
            rows.append({"varian": varian, "ditemukan": False})
            continue

        trials = pd.read_csv(trials_path)
        kolom = [str(c) for c in trials.columns]
        kolom_val = [c for c in kolom if "val" in c.lower()]
        metrik = "cv_mean_id_R@1"
        baris_terbaik = trials.loc[trials[metrik].idxmax()] if metrik in kolom else None
        cv_config = (config.get("best_cv_summary") or {}).get(metrik)

        rows.append({
            "varian": varian,
            "ditemukan": True,
            "jumlah_trial": int(len(trials)),
            "trial_di_config": config.get("n_trials"),
            "trial_cocok": config.get("n_trials") in (None, len(trials)),
            "tahap": ", ".join(sorted(trials["stage"].dropna().unique()))
            if "stage" in trials else None,
            "ada_kolom_val": bool(kolom_val),
            "kolom_val": ", ".join(kolom_val) or None,
            "cv_lengkap": metrik in kolom and bool(trials[metrik].notna().all()),
            "trial_terbaik": int(baris_terbaik["trial_id"]) if baris_terbaik is not None else None,
            "cv_terbaik_trial": float(baris_terbaik[metrik]) if baris_terbaik is not None else None,
            "cv_terbaik_config": cv_config,
            "cv_cocok": cv_config is None
            or abs(float(baris_terbaik[metrik]) - float(cv_config)) < 1e-9,
            "cv_folds": config.get("cv_folds"),
            "cv_folds_ok": config.get("cv_folds") == M2_CLAIMS["cv_folds"],
            "kriteria_seleksi": config.get("selection_criterion"),
            "seleksi_di_train": "train.csv" in str(config.get("selection_criterion", "")),
        })
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# 3. Early stopping baseline
# ---------------------------------------------------------------------------
def audit_early_stopping(m2_tuned: Path) -> pd.DataFrame:
    """Cek apakah baseline untuned memilih epoch dengan ``val_loss``."""
    rows = []
    for varian in VARIANTS:
        notebook = m2_tuned / f"{varian}.ipynb"
        meta = baca_json(m2_tuned / "outputs" / varian / "run_metadata.json")
        config = meta.get("config") or {}
        if not notebook.exists():
            rows.append({"varian": varian, "notebook_ada": False})
            continue
        sel = baca_json(notebook)
        sumber = "\n".join(
            "".join(cell.get("source", []))
            for cell in sel.get("cells", [])
            if cell.get("cell_type") == "code"
        )
        rows.append({
            "varian": varian,
            "notebook_ada": True,
            "patience": config.get("early_stop_patience"),
            "pakai_val_loss": "if val_loss < best_val_loss" in sumber,
            "hitung_val_loss_di_val": "compute_val_loss(model, E_v_t, T_ID_v_t" in sumber,
            "catatan_val_diagnostik": (
                "TIDAK untuk update gradien maupun early stopping" in sumber
            ),
        })
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# 4. Evaluasi akhir
# ---------------------------------------------------------------------------
def audit_evaluasi(m2_tuned: Path) -> pd.DataFrame:
    """Evaluasi akhir harus pada split ``val``."""
    rows = []
    for varian in VARIANTS:
        for label, path in (
            ("untuned", m2_tuned / "outputs" / varian / "run_metadata.json"),
            ("tuned", m2_tuned / "outputs" / varian / "tuning" / "tuned_run_metadata.json"),
        ):
            data = baca_json(path)
            rows.append({
                "varian": varian,
                "run": label,
                "berkas": path.name if path.exists() else None,
                "waktu_jakarta": data.get("created_at_jakarta"),
                "split_evaluasi": (data.get("evaluation") or {}).get("split"),
                "seed": ",".join(map(str, data.get("seeds", []))) or None,
                "punya_sha_split": bool(data.get("split_sha256")),
                "config_tercatat": bool(data.get("best_config")),
            })
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# 5. Kebocoran bundel M1 yang dipakai M2
# ---------------------------------------------------------------------------
def audit_bundel(m1_dir: Path, cache: Path, refresh: bool, dengan_gambar: bool) -> dict:
    """Hitung neraca kebocoran bundel M1 dengan definisi audit final."""
    train, val = C.load_split(m1_dir)
    pooled = pd.concat([train, val], ignore_index=True)
    hasil = {"n_train": len(train), "n_val": len(val), "n_total": len(pooled)}

    grup_id = C.caption_groups(pooled, "caption_id", lower_only=True)
    grup_en = C.caption_groups(pooled, "caption_en", lower_only=True)
    mirip, statistik = C.caption_similarity_table(pooled)

    if dengan_gambar:
        signatures = C.fingerprint_images(pooled, [m1_dir], cache, refresh)
        pasangan_citra = C.near_image_pairs(signatures, C.DHASH_MAX, "cross_split")
        pasangan_intra = C.near_image_pairs(signatures, C.DHASH_MAX, "intra_split")
        sesi, val_global, pasangan_global = C.session_pairs(pooled, signatures)
        file_per_id = dict(zip(signatures.image_id, signatures.file))
    else:
        signatures = None
        pasangan_citra = pd.DataFrame(
            columns=["image_id_a", "image_id_b", "split_a", "split_b", "hamming"]
        )
        pasangan_intra = pasangan_citra
        sesi = pd.DataFrame()
        val_global = set()
        pasangan_global = 0
        file_per_id = {}

    subset = C.contamination_sets([grup_id, grup_en], mirip, pasangan_citra, sesi, val_global)
    neraca = C.neraca_leakage(len(val), subset)
    dampak = C.impact_metrics(len(val), len(subset["direct_val"]), len(subset["aggr_val"]))

    hasil.update({
        "grup_id": grup_id,
        "grup_en": grup_en,
        "overlap_teks": {
            "caption_id": int(grup_id.cross_split.sum()) if len(grup_id) else 0,
            "caption_en": int(grup_en.cross_split.sum()) if len(grup_en) else 0,
        },
        "mirip": mirip,
        "statistik_mirip": statistik,
        "signatures": signatures,
        "pasangan_citra": pasangan_citra,
        "pasangan_intra": pasangan_intra,
        "sesi": sesi,
        "pasangan_global": pasangan_global,
        "file_per_id": file_per_id,
        "subset": subset,
        "neraca": neraca,
        "dampak": dampak,
    })
    return hasil


# ---------------------------------------------------------------------------
# 6. Rincian baris val yang bocor
# ---------------------------------------------------------------------------
def audit_val_bocor(
    pooled: pd.DataFrame,
    grup_id: pd.DataFrame,
    grup_en: pd.DataFrame,
    mirip: pd.DataFrame,
    pasangan_citra: pd.DataFrame,
) -> pd.DataFrame:
    """Satu baris per citra val yang tercemar, dengan kanal dan pasangannya.

    Kanal yang dicatat: ``caption_id`` identik, ``caption_en`` identik,
    ``caption_mirip`` (SequenceMatcher >= 0,90), dan ``citra_dhashN``
    (near-duplicate dengan Hamming N). Kolom ``kanal`` mempermudah menjawab
    pertanyaan "baris val mana saja yang bocor dan lewat jalur apa".
    """
    info = pooled.drop_duplicates("image_id").set_index("image_id")
    rincian: dict[str, dict] = {}

    def slot(image_id: str) -> dict:
        if image_id not in rincian:
            row = info.loc[image_id]
            rincian[image_id] = {
                "image_id": image_id,
                "category": row.get("category", ""),
                "caption_id": row.get("caption_id", ""),
                "caption_en": row.get("caption_en", ""),
                "caption_id_sama": "",
                "train_id_caption_id": "",
                "caption_en_sama": "",
                "train_id_caption_en": "",
                "caption_mirip_rasio": "",
                "train_id_caption_mirip": "",
                "citra_hamming": "",
                "train_id_citra": "",
            }
        return rincian[image_id]

    for tabel, kolom in ((grup_id, "caption_id"), (grup_en, "caption_en")):
        if not len(tabel) or "cross_split" not in tabel.columns:
            continue
        for row in tabel[tabel["cross_split"]].itertuples(index=False):
            for val_id in str(row.val_ids).split(";"):
                if not val_id or val_id == "nan":
                    continue
                s = slot(val_id)
                s[f"{kolom}_sama"] = row.teks
                s[f"train_id_{kolom}"] = row.train_ids

    if len(mirip):
        for row in mirip[mirip["max_ratio"] >= C.NEAR_PRIMARY].itertuples(index=False):
            if bool(row.identik):
                continue
            if row.split_a == "val":
                val_id, train_id = row.image_id_a, row.image_id_b
            elif row.split_b == "val":
                val_id, train_id = row.image_id_b, row.image_id_a
            else:
                continue
            s = slot(val_id)
            s["caption_mirip_rasio"] = round(float(row.max_ratio), 4)
            s["train_id_caption_mirip"] = train_id

    if len(pasangan_citra):
        for row in pasangan_citra.itertuples(index=False):
            if row.split_a == "val":
                val_id, train_id, ham = row.image_id_a, row.image_id_b, int(row.hamming)
            elif row.split_b == "val":
                val_id, train_id, ham = row.image_id_b, row.image_id_a, int(row.hamming)
            else:
                continue
            s = slot(val_id)
            if s["citra_hamming"] == "" or ham < int(s["citra_hamming"]):
                s["citra_hamming"] = ham
                s["train_id_citra"] = train_id

    tabel = pd.DataFrame(rincian.values())
    kanal = []
    for row in tabel.itertuples(index=False):
        aktif = []
        if row.caption_id_sama != "":
            aktif.append("caption_id")
        if row.caption_en_sama != "":
            aktif.append("caption_en")
        if row.caption_mirip_rasio != "":
            aktif.append("caption_mirip")
        if row.citra_hamming != "":
            aktif.append(f"citra_dhash{row.citra_hamming}")
        kanal.append(";".join(aktif))
    tabel["kanal"] = kanal
    tabel["n_kanal"] = [len(k.split(";")) if k else 0 for k in kanal]
    urutan = [
        "image_id", "category", "kanal", "n_kanal", "caption_id", "caption_en",
        "caption_id_sama", "train_id_caption_id", "caption_en_sama",
        "train_id_caption_en", "caption_mirip_rasio", "train_id_caption_mirip",
        "citra_hamming", "train_id_citra",
    ]
    return tabel[urutan].sort_values(
        ["n_kanal", "image_id"], ascending=[False, True]
    ).reset_index(drop=True)


# ---------------------------------------------------------------------------
# 7. Dampak metrik
# ---------------------------------------------------------------------------
def audit_delta(m2_tuned: Path) -> pd.DataFrame:
    """Bandingkan metrik val untuned vs tuned per arah retrieval.

    Baseline untuned diambil dari TUNE_EXPERIMENT karena folder
    ``M2/02_Baseline_dan_Pipeline/outputs`` sudah tertimpa versi tuned.
    """
    rows = []
    for varian in VARIANTS:
        jalur_untuned = m2_tuned / "outputs" / varian / "metrics_summary.csv"
        jalur_tuned = m2_tuned / "outputs" / varian / "tuning" / "tuned_metrics_summary.csv"
        if not jalur_untuned.exists() or not jalur_tuned.exists():
            continue
        untuned = C.read_metrics_summary(jalur_untuned)
        tuned = C.read_metrics_summary(jalur_tuned)
        for arah in sorted(set(untuned) & set(tuned)):
            for metrik in ("Recall@1", "Recall@5", "Recall@10"):
                sebelum = untuned[arah][metrik]
                sesudah = tuned[arah][metrik]
                rows.append({
                    "varian": varian,
                    "arah": arah,
                    "metrik": metrik,
                    "untuned": round(sebelum, 4),
                    "tuned": round(sesudah, 4),
                    "delta_pp": round(100.0 * (sesudah - sebelum), 2),
                })
    return pd.DataFrame(rows)


def audit_folder_baseline(m2_untuned: Path, m2_tuned: Path) -> pd.DataFrame:
    """Deteksi apakah metrik di folder M2/02 sudah ditimpa versi tuned."""
    rows = []
    for varian in VARIANTS:
        folder = m2_untuned / "outputs" / varian / "metrics_summary.csv"
        untuned = m2_tuned / "outputs" / varian / "metrics_summary.csv"
        tuned = m2_tuned / "outputs" / varian / "tuning" / "tuned_metrics_summary.csv"
        if not (folder.exists() and untuned.exists() and tuned.exists()):
            continue
        awal = C.read_metrics_summary(folder)
        akhir = C.read_metrics_summary(untuned)
        versi_tuned = C.read_metrics_summary(tuned)
        rows.append({
            "varian": varian,
            "m2_02_sama_dengan_tuned": awal == versi_tuned,
            "m2_02_sama_dengan_untuned": awal == akhir,
            "r1_image_to_text_id_m2_02": awal.get("image_to_text_id", {}).get("Recall@1"),
        })
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# 7. Register temuan
# ---------------------------------------------------------------------------
def register(bundel: dict, seleksi: pd.DataFrame, early: pd.DataFrame,
             delta: pd.DataFrame, folder: pd.DataFrame) -> pd.DataFrame:
    dampak = bundel["dampak"]
    neraca = bundel["neraca"]
    baris_neraca = {r.kanal: int(r.val_terkontaminasi) for r in neraca.itertuples()}
    rows = [
        ("M2-01", "protokol", "Manifest SHA-256 cocok dengan berkas M1",
         f"{int(bundel['provenance']['sha_cocok'].sum())}/{len(bundel['provenance'])}",
         "m2_provenance.csv"),
        ("M2-02", "protokol", "Trial tuning tanpa kolom metrik val",
         f"{int(seleksi['ada_kolom_val'].sum())}/{len(seleksi)} varian",
         "m2_tuning_trials.csv"),
        ("M2-03", "protokol", "Seleksi konfigurasi memakai CV train.csv 5 fold",
         f"{int(seleksi['cv_folds_ok'].sum())}/{len(seleksi)} varian", "m2_tuning_trials.csv"),
        ("M2-04", "protokol", "Evaluasi akhir pada split val",
         f"{int((bundel['heldout']['split_evaluasi'] == 'val').sum())}/"
         f"{len(bundel['heldout'])} metadata", "m2_heldout.csv"),
        ("M2-05", "protokol", "Early stopping baseline memakai val_loss",
         f"{int(early['pakai_val_loss'].sum())}/{len(early)} varian",
         "m2_early_stopping.csv"),
        ("M2-06", "kebocoran", "Caption identik lintas split pada bundel M1",
         f"{baris_neraca.get('caption_identik', 0)} baris val",
         "m2_neraca_leakage.csv"),
        ("M2-07", "kebocoran", "Caption mirip kuat >= 0,90 non-identik",
         f"{baris_neraca.get('caption_mirip_kuat_ge_090_non_identik', 0)} baris val",
         "m2_neraca_leakage.csv"),
        ("M2-08", "kebocoran", "Citra near-duplicate dHash <= 6 sadar rotasi",
         f"{len(bundel['pasangan_citra'])} pasangan, "
         f"{baris_neraca.get('citra_near_duplikat_dhash_le_6', 0)} baris val",
         "m2_citra_mirip.csv"),
        ("M2-09", "kebocoran", "Union kontaminasi langsung",
         f"{dampak['n_terkontaminasi_langsung']} baris val "
         f"({C.pct(dampak['n_terkontaminasi_langsung'], dampak['n_val'])}%)",
         "m2_neraca_leakage.csv"),
        ("M2-10", "sensitivitas", "Union langsung + sesi burst delta <= 2",
         f"{dampak['n_terkontaminasi_plus_sesi']} baris val, "
         f"N_eff {dampak['n_eff_plus_sesi']}", "m2_neraca_leakage.csv"),
        ("M2-11", "metrik", "Folder M2/02 identik dengan metrik tuned",
         f"{int(folder['m2_02_sama_dengan_tuned'].sum())}/{len(folder)} varian",
         "m2_baseline_folder.csv"),
        ("M2-12", "metrik", "Delta R@1 untuned vs tuned pada val",
         ", ".join(
             f"{r.varian.split('_')[1]} {r.delta_pp:+.2f} pp"
             for r in delta[delta.metrik == "Recall@1"].itertuples()
             if r.arah == "image_to_text_id"
         ), "m2_metric_delta.csv"),
    ]
    return pd.DataFrame(rows, columns=["kode", "kategori", "judul", "jumlah", "bukti"])


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------
def run(m1_dir: Path | None = None, out_dir: Path | None = None,
        refresh: bool = False, dengan_gambar: bool = True) -> dict:
    dirs = C.project_paths()
    m1_dir = Path(m1_dir) if m1_dir else dirs["m1"]
    m2_untuned, m2_tuned = dirs["m2_untuned"], dirs["m2_tuned"]
    out_dir = Path(out_dir) if out_dir else Path(__file__).resolve().parent / "outputs"
    out_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 70)
    print("AUDIT M2: PROTOKOL TUNING DAN KEBOCORAN BUNDEL")
    print(f"Bundel M1 : {m1_dir}")
    print(f"Artefak M2: {m2_tuned}")
    print(f"Output    : {out_dir}")
    print("=" * 70)

    train, val = C.load_split(m1_dir)
    sha_aktual = {
        "train": C.sha256_file(m1_dir / "train.csv"),
        "val": C.sha256_file(m1_dir / "val.csv"),
    }
    baris_aktual = {"train": len(train), "val": len(val)}

    judul("[1] Provenance data (SHA-256 dan jumlah baris)")
    provenance = audit_provenance(m2_tuned, sha_aktual, baris_aktual)
    provenance.to_csv(out_dir / "m2_provenance.csv", index=False)
    print(f"  Manifest diperiksa : {len(provenance)}")
    print(f"  SHA cocok          : {int(provenance['sha_cocok'].sum())}/{len(provenance)}")
    print(f"  Baris cocok        : "
          f"{int(provenance['baris_cocok'].fillna(True).sum())}/{len(provenance)}")
    print(f"  SHA train          : {sha_aktual['train']}")
    print(f"  SHA val            : {sha_aktual['val']}")

    judul("[2] Kemurnian seleksi konfigurasi")
    seleksi = audit_seleksi(m2_tuned)
    seleksi.to_csv(out_dir / "m2_tuning_trials.csv", index=False)
    for row in seleksi.itertuples(index=False):
        print(f"  {row.varian:<36} trial={row.jumlah_trial:<3} "
              f"folds={row.cv_folds} kolom_val={'ya' if row.ada_kolom_val else 'tidak'} "
              f"best_cv={row.cv_terbaik_trial}")
    print(f"  Total trial        : {int(seleksi['jumlah_trial'].sum())}")

    judul("[3] Early stopping baseline untuned")
    early = audit_early_stopping(m2_tuned)
    early.to_csv(out_dir / "m2_early_stopping.csv", index=False)
    for row in early.itertuples(index=False):
        print(f"  {row.varian:<36} patience={row.patience} "
              f"val_loss={'ya' if row.pakai_val_loss else 'tidak'}")
    print("  Catatan: baseline untuned memilih epoch dengan val_loss pada val.csv,")
    print("  sedangkan jalur tuning memakai val_fold dari CV train.csv.")

    judul("[4] Evaluasi akhir held-out")
    heldout = audit_evaluasi(m2_tuned)
    heldout.to_csv(out_dir / "m2_heldout.csv", index=False)
    print(f"  Metadata run       : {len(heldout)}")
    print(f"  Split evaluasi     : {sorted(heldout['split_evaluasi'].dropna().unique())}")

    judul("[5] Kebocoran bundel M1 yang dipakai M2 (definisi final)")
    bundel = audit_bundel(m1_dir, dirs["cache"],
                          refresh, dengan_gambar)
    bundel["provenance"] = provenance
    bundel["heldout"] = heldout
    val_bocor = audit_val_bocor(
        pd.concat([train, val], ignore_index=True),
        bundel["grup_id"], bundel["grup_en"], bundel["mirip"],
        bundel["pasangan_citra"],
    )
    bundel["val_bocor"] = val_bocor
    val_bocor.to_csv(out_dir / "m2_val_terkontaminasi.csv", index=False)
    bundel["grup_id"].to_csv(out_dir / "m2_caption_identik_id.csv", index=False)
    bundel["grup_en"].to_csv(out_dir / "m2_caption_identik_en.csv", index=False)
    bundel["mirip"].to_csv(out_dir / "m2_caption_mirip.csv", index=False)
    bundel["pasangan_citra"].to_csv(out_dir / "m2_citra_mirip.csv", index=False)
    bundel["pasangan_intra"].to_csv(out_dir / "m2_citra_mirip_intra.csv", index=False)
    bundel["sesi"].to_csv(out_dir / "m2_sesi_delta2.csv", index=False)
    bundel["neraca"].to_csv(out_dir / "m2_neraca_leakage.csv", index=False)
    if len(bundel["file_per_id"]):
        C.write_gallery(
            out_dir / "m2_galeri_citra_mirip.html",
            "M2: pasangan citra near-duplicate lintas train/val pada bundel M1",
            C.gallery_entries(bundel["pasangan_citra"], [m1_dir],
                              bundel["file_per_id"], note_column="hamming"),
            out_dir,
            "Galeri ini menunjukkan kebocoran yang masih ada saat tuning M2 berjalan. "
            "Jarak Hamming diambil dari dHash 64 bit dengan empat rotasi.",
        )
    print(f"  Caption identik    : ID {len(bundel['grup_id'])} kelompok / "
          f"{int(bundel['grup_id'].n_baris.sum())} baris, "
          f"EN {len(bundel['grup_en'])} kelompok")
    print(f"  Caption mirip      : {len(bundel['mirip'])} pasangan unik "
          f"(kuat >= 0,90: {int((bundel['mirip'].max_ratio >= C.NEAR_PRIMARY).sum())})")
    print(f"  Citra dHash <= 6   : {len(bundel['pasangan_citra'])} pasangan lintas split, "
          f"{len(bundel['pasangan_intra'])} pasangan intra-split")
    print(f"  Sesi delta <= 2    : {len(bundel['sesi'])} pasangan; "
          f"global delta <= 20: {bundel['pasangan_global']} pasangan")
    print()
    print(bundel["neraca"].to_string(index=False))
    dampak = bundel["dampak"]
    print(f"\n  Val terkontaminasi langsung : {dampak['n_terkontaminasi_langsung']} "
          f"({C.pct(dampak['n_terkontaminasi_langsung'], dampak['n_val'])}%)")
    print(f"  N_eff val                   : {dampak['n_eff_langsung']}")
    print(f"  Galat baku R@1 (p=0,5)      : +/- {dampak['se_recall1_langsung_pp']} pp")

    bocor_id = val_bocor[val_bocor["caption_id_sama"] != ""]
    bocor_en = val_bocor[val_bocor["caption_en_sama"] != ""]
    union_caption = set(bocor_id["image_id"]) | set(bocor_en["image_id"])
    print(f"\n  Rincian baris val           : {len(val_bocor)} baris "
          f"-> m2_val_terkontaminasi.csv")
    print(f"  Bocor via caption_id        : {len(bocor_id)} baris, "
          f"{bocor_id['caption_id_sama'].nunique()} teks unik")
    print(f"  Bocor via caption_en        : {len(bocor_en)} baris, "
          f"{bocor_en['caption_en_sama'].nunique()} teks unik")
    print(f"  Union baris val via caption : {len(union_caption)} baris unik")
    barong = val_bocor[val_bocor["image_id"] == "svl_143496781"]
    if len(barong):
        print(f"  Contoh caption beda, citra sama: svl_143496781 vs "
              f"{barong['train_id_citra'].iloc[0]} "
              f"(dHash {barong['citra_hamming'].iloc[0]})")

    judul("[6] Dampak metrik: untuned vs tuned")
    delta = audit_delta(m2_tuned)
    delta.to_csv(out_dir / "m2_metric_delta.csv", index=False)
    folder = audit_folder_baseline(m2_untuned, m2_tuned)
    folder.to_csv(out_dir / "m2_baseline_folder.csv", index=False)
    if len(delta):
        tampilan = delta[delta.metrik == "Recall@1"].pivot(
            index="varian", columns="arah", values="delta_pp"
        )
        print(tampilan.to_string(float_format=lambda v: f"{v:+.2f}"))
    print(f"\n  Folder M2/02 identik dengan tuned: "
          f"{int(folder['m2_02_sama_dengan_tuned'].sum())}/{len(folder)} varian")
    print("  Baseline untuned yang sah: TUNE_EXPERIMENT/outputs/<variant>/metrics_summary.csv")

    judul("[7] Register temuan")
    daftar = register(bundel, seleksi, early, delta, folder)
    daftar.to_csv(out_dir / "m2_register_temuan.csv", index=False)
    print(daftar.to_string(index=False))

    ringkasan = {
        "m1_dir": str(m1_dir),
        "m2_untuned_dir": str(m2_untuned),
        "m2_tuned_dir": str(m2_tuned),
        "sha_aktual": sha_aktual,
        "m2_data_dir_kosong": not any(
            (dirs["root"] / "M2/01_Data_dan_Etika_Data").glob("*.csv")
        ),
        "provenance": provenance.to_dict(orient="records"),
        "seleksi": seleksi.to_dict(orient="records"),
        "early_stopping": early.to_dict(orient="records"),
        "evaluasi_akhir": heldout.to_dict(orient="records"),
        "neraca": bundel["neraca"].to_dict(orient="records"),
        "overlap_caption_teks": bundel["overlap_teks"],
        "dampak_metrik": dampak,
        "val_terkontaminasi": val_bocor.to_dict(orient="records"),
        "statistik_caption": bundel["statistik_mirip"],
        "jumlah_pasangan_citra": int(len(bundel["pasangan_citra"])),
        "jumlah_pasangan_intra": int(len(bundel["pasangan_intra"])),
        "pasangan_sesi": int(len(bundel["sesi"])),
        "pasangan_global": bundel["pasangan_global"],
        "delta_metrik": delta.to_dict(orient="records"),
        "folder_baseline": folder.to_dict(orient="records"),
        "register": daftar.to_dict(orient="records"),
        "parameter": {
            "dhash_max": C.DHASH_MAX,
            "near_candidate": C.NEAR_CANDIDATE,
            "near_primary": C.NEAR_PRIMARY,
            "session_delta": C.SESSION_DELTA,
            "global_delta": C.GLOBAL_DELTA,
        },
    }
    C.write_json(out_dir / "m2_ringkasan.json", ringkasan)
    print(f"\nOutput: {out_dir}")
    print("  m2_ringkasan.json, m2_provenance.csv, m2_tuning_trials.csv,")
    print("  m2_early_stopping.csv, m2_heldout.csv, m2_neraca_leakage.csv,")
    print("  m2_caption_identik_*.csv, m2_caption_mirip.csv, m2_citra_mirip*.csv,")
    print("  m2_sesi_delta2.csv, m2_metric_delta.csv, m2_baseline_folder.csv,")
    print("  m2_val_terkontaminasi.csv, m2_register_temuan.csv,")
    print("  m2_galeri_citra_mirip.html")
    return ringkasan


def checks(ringkasan: dict) -> list[tuple[str, object, object]]:
    provenance = pd.DataFrame(ringkasan["provenance"])
    seleksi = pd.DataFrame(ringkasan["seleksi"])
    early = pd.DataFrame(ringkasan["early_stopping"])
    evaluasi = pd.DataFrame(ringkasan["evaluasi_akhir"])
    dampak = ringkasan["dampak_metrik"]
    folder = pd.DataFrame(ringkasan["folder_baseline"])
    delta = pd.DataFrame(ringkasan["delta_metrik"])

    def trial(varian: str):
        baris = seleksi[seleksi.varian == varian]
        return int(baris["jumlah_trial"].iloc[0]) if len(baris) else None

    def metrik_a(kolom: str):
        baris = delta[
            (delta.varian == VARIANTS[0])
            & (delta.arah == "image_to_text_id")
            & (delta.metrik == "Recall@1")
        ]
        return round(100.0 * float(baris[kolom].iloc[0]), 2) if len(baris) else None

    val_bocor = pd.DataFrame(ringkasan.get("val_terkontaminasi", []))
    if len(val_bocor):
        bocor_id = val_bocor[val_bocor["caption_id_sama"].astype(str) != ""]
        bocor_en = val_bocor[val_bocor["caption_en_sama"].astype(str) != ""]
    else:
        bocor_id = bocor_en = val_bocor
    union_caption = (len(set(bocor_id.get("image_id", []))
                        | set(bocor_en.get("image_id", [])))
                     if len(val_bocor) else None)
    barong = val_bocor[val_bocor["image_id"] == "svl_143496781"] if len(val_bocor) else val_bocor
    barong_ham = (int(barong["citra_hamming"].iloc[0])
                  if len(barong) and str(barong["citra_hamming"].iloc[0]) != ""
                  else None)

    return [
        ("Manifest diperiksa", len(provenance), M2_CLAIMS["n_manifest"]),
        ("SHA-256 manifest mismatch", int((~provenance["sha_cocok"]).sum()), 0),
        ("Jumlah baris manifest mismatch",
         int((provenance["baris_cocok"] == False).sum()), 0),
        ("Trial Varian A", trial(VARIANTS[0]), M2_CLAIMS["trial_a"]),
        ("Trial Varian B", trial(VARIANTS[1]), M2_CLAIMS["trial_b"]),
        ("Trial Varian C", trial(VARIANTS[2]), M2_CLAIMS["trial_c"]),
        ("Varian dengan kolom metrik val",
         int(seleksi["ada_kolom_val"].fillna(False).astype(bool).sum()), 0),
        ("Jumlah trial tidak konsisten",
         int((~seleksi["trial_cocok"].fillna(False).astype(bool)).sum()), 0),
        ("Best CV tidak konsisten",
         int((~seleksi["cv_cocok"].fillna(False).astype(bool)).sum()), 0),
        ("cv_folds bukan 5",
         int((~seleksi["cv_folds_ok"].fillna(False).astype(bool)).sum()), 0),
        ("Kriteria seleksi tanpa train.csv",
         int((~seleksi["seleksi_di_train"].fillna(False).astype(bool)).sum()), 0),
        ("Evaluasi akhir bukan val",
         int((evaluasi["split_evaluasi"] != "val").sum()), 0),
        ("Baseline untuned pakai val_loss",
         int(early["pakai_val_loss"].fillna(False).astype(bool).sum()), len(early)),
        ("Pasangan citra dHash <= 6 lintas split",
         ringkasan["jumlah_pasangan_citra"], M2_CLAIMS["bundle_dhash_pairs"]),
        ("Overlap caption_id lintas split",
         ringkasan["overlap_caption_teks"]["caption_id"], M2_CLAIMS["bundle_caption_id"]),
        ("Overlap caption_en lintas split",
         ringkasan["overlap_caption_teks"]["caption_en"],
         M2_CLAIMS["bundle_caption_en"]),
        ("Baris val bocor via caption_id", len(bocor_id),
         M2_CLAIMS["val_caption_id_rows"]),
        ("Baris val bocor via caption_en", len(bocor_en),
         M2_CLAIMS["val_caption_en_rows"]),
        ("Union baris val via caption", union_caption,
         M2_CLAIMS["val_caption_union"]),
        ("Hamming barong svl_143496781", barong_ham, 0),
        ("Val terkontaminasi langsung", dampak["n_terkontaminasi_langsung"],
         M2_CLAIMS["bundle_direct_val"]),
        ("N_eff val langsung", dampak["n_eff_langsung"], M2_CLAIMS["bundle_n_eff"]),
        ("Val terkontaminasi plus sesi", dampak["n_terkontaminasi_plus_sesi"],
         M2_CLAIMS["bundle_plus_sesi"]),
        ("Folder M2/02 identik dengan tuned",
         int(folder["m2_02_sama_dengan_tuned"].fillna(False).sum()),
         M2_CLAIMS["baseline_folder_overwritten"]),
        ("Varian A G->ID R@1 untuned", metrik_a("untuned"), M2_CLAIMS["a_r1_untuned"]),
        ("Varian A G->ID R@1 tuned", metrik_a("tuned"), M2_CLAIMS["a_r1_tuned"]),
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit protokol zero-leakage M2.")
    parser.add_argument("--m1-dir", type=Path, help="Folder bundel M1 yang dipakai M2")
    parser.add_argument("--out-dir", type=Path, help="Folder output (default: outputs/m2)")
    parser.add_argument("--refresh-cache", action="store_true")
    parser.add_argument("--skip-images", action="store_true")
    parser.add_argument("--check", action="store_true", help="Cek klaim protokol M2")
    args = parser.parse_args(argv)

    ringkasan = run(args.m1_dir, args.out_dir, args.refresh_cache,
                    True if args.check else not args.skip_images)
    if args.check:
        judul("VERIFIKASI ANGKA LAPORAN M2")
        failures = C.run_checks(checks(ringkasan))
        print("\nSemua angka M2 cocok." if not failures
              else f"\n{failures} angka tidak cocok.")
        return 0 if failures == 0 else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
