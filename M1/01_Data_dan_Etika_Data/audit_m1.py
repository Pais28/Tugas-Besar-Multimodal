#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Audit M1: kualitas dan kebocoran data bundel asli ``bundle-mahasiswa``.

Ini versi yang mengikuti metodologi audit M1 di ``01_Hasil_Audit_Terbaru``:
dHash 8x8 dengan empat rotasi, caption identik, caption mirip, sesi burst,
dan neraca kontaminasi. Semua angka dihitung ulang dari CSV, bukan disalin.

Contoh:
    uv run python M1/01_Data_dan_Etika_Data/audit_m1.py
    uv run python M1/01_Data_dan_Etika_Data/audit_m1.py --check
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

import common as C

M1_CLAIMS = {
    "n_train": 2072,
    "n_val": 275,
    "n_total": 2347,
    "grup_identik_id": 43,
    "grup_cross_split": 10,
    "grup_intra_train": 33,
    "baris_cross_split": 29,
    "baris_intra_train": 74,
    "grup_duplikat_byte": 0,
    "ar_ekstrem": 87,
    "ar_sempit": 29,
    "ar_lebar": 58,
    # Angka yang dikutip panduan ujian Peran 1 (bagian M0/M1).
    "n_kolom": 14,
    "n_fitur": 13,
    "n_kategori": 11,
    "n_lain_lain": 446,
    "caption_dup_train": 49,
    "caption_dup_val": 1,
    "overlap_teks_id": 10,
    "overlap_teks_en": 10,
    "pasangan_le_4": 1,
    "hamming_le_4": 0,
}


def section(title: str) -> None:
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)


def integrity_block(pooled: pd.DataFrame, signatures: pd.DataFrame | None,
                    data_dir: Path) -> dict:
    """Integritas dasar: baris, kolom, nilai kosong, duplikat byte/piksel."""
    referenced = {Path(f).name for f in pooled["file"]}
    images_dir = data_dir / "images"
    available = {p.name for p in images_dir.glob("*")} if images_dir.is_dir() else set()
    block = {
        "n_train": int((pooled.split == "train").sum()),
        "n_val": int((pooled.split == "val").sum()),
        "n_total": int(len(pooled)),
        "n_kolom": int(len(pooled.columns)),
        "n_fitur": int(len(pooled.columns) - 1),
        "sel_kosong": int(pooled.isna().sum().sum()),
        "image_id_duplikat": int(pooled["image_id"].duplicated().sum()),
        "n_kategori": int(pooled["category"].nunique()),
        "n_lain_lain": int((pooled["category"] == "lain-lain").sum()),
        "caption_dup_train": int(
            pooled.loc[pooled.split == "train", "caption_id"]
            .astype(str).str.strip().str.lower().duplicated().sum()
        ),
        "caption_dup_val": int(
            pooled.loc[pooled.split == "val", "caption_id"]
            .astype(str).str.strip().str.lower().duplicated().sum()
        ),
        "berkas_hilang": len(referenced - available) if available else None,
        "berkas_tak_terpakai": len(available - referenced) if available else None,
    }
    if signatures is not None:
        block["grup_duplikat_byte"] = int(
            signatures[signatures.duplicated("byte_md5", keep=False)]["byte_md5"].nunique()
        )
        block["grup_duplikat_piksel"] = int(
            signatures[signatures.duplicated("pixel_md5", keep=False)]["pixel_md5"].nunique()
        )
    else:
        block["grup_duplikat_byte"] = None
        block["grup_duplikat_piksel"] = None
    return block


def distribution_table(pooled: pd.DataFrame) -> pd.DataFrame:
    """Distribusi kategori, lokasi, dan pulau untuk train/val/total."""
    work = pooled.copy()
    work["pulau"] = work["loc"].map(C.PULAU_MAP).fillna("Lainnya/Tidak Teridentifikasi")
    rows = []
    for dimension, column in (("kategori", "category"), ("lokasi", "loc"), ("pulau", "pulau")):
        tr = work[work.split == "train"][column].value_counts()
        va = work[work.split == "val"][column].value_counts()
        for value in sorted(set(tr.index) | set(va.index)):
            n_tr = int(tr.get(value, 0))
            n_va = int(va.get(value, 0))
            rows.append({
                "dimensi": dimension,
                "nilai": value,
                "train": n_tr,
                "val": n_va,
                "total": n_tr + n_va,
                "persen_total": C.pct(n_tr + n_va, len(work)),
                "rasio_train_val": round(n_tr / n_va, 2) if n_va else None,
            })
    frame = pd.DataFrame(rows)
    return frame.sort_values(["dimensi", "total"], ascending=[True, False]).reset_index(drop=True)


def build_register(integrity: dict, exact_id: pd.DataFrame, exact_en: pd.DataFrame,
                   near_stats: dict, image_pairs: pd.DataFrame,
                   session_frame: pd.DataFrame, aspect: dict,
                   category_issues: pd.DataFrame) -> pd.DataFrame:
    """Register temuan audit M1, satu baris per jenis masalah."""
    cross_id = exact_id[exact_id.cross_split] if len(exact_id) else exact_id
    cross_en = exact_en[exact_en.cross_split] if len(exact_en) else exact_en
    rows = [
        ("M1-01", "kebocoran", "Caption ID identik lintas train/val",
         f"{len(cross_id)} kelompok, {int(cross_id.n_baris.sum()) if len(cross_id) else 0} baris",
         "m1_caption_identik.csv"),
        ("M1-02", "kebocoran", "Caption EN identik lintas train/val",
         f"{len(cross_en)} kelompok, {int(cross_en.n_baris.sum()) if len(cross_en) else 0} baris",
         "m1_caption_identik.csv"),
        ("M1-03", "kebocoran", "Caption mirip kuat (>= 0,90) lintas split",
         f"{near_stats.get('kuat_total', 0)} pasangan", "m1_caption_mirip.csv"),
        ("M1-04", "kebocoran", "Citra near-duplicate dHash <= 6 lintas split",
         f"{len(image_pairs)} pasangan", "m1_citra_mirip.csv"),
        ("M1-05", "redundansi", "Caption identik di dalam train",
         f"{int((~exact_id.cross_split).sum()) if len(exact_id) else 0} kelompok",
         "m1_caption_identik.csv"),
        ("M1-06", "kontekstual", "Sesi burst lintas split (delta wiki_id <= 2)",
         f"{len(session_frame)} pasangan", "m1_sesi_delta2.csv"),
        ("M1-07", "metadata", "Duplikat byte gambar",
         f"{integrity['grup_duplikat_byte']} grup", "m1_images.csv"),
        ("M1-08", "metadata", "Duplikat piksel gambar (byte beda, isi sama)",
         f"{integrity['grup_duplikat_piksel']} grup", "m1_images.csv"),
        ("M1-09", "metadata", "Rasio aspek ekstrem (AR < 0,5 atau > 2,0)",
         f"{aspect['ar_ekstrem_total']} citra", "m1_aspek.csv"),
        ("M1-10", "metadata", "Resolusi di bawah 224 px",
         f"{aspect['resolusi_lt_224']} citra", "m1_aspek.csv"),
        ("M1-11", "label", "Kategori tidak konsisten untuk caption yang sama",
         f"{len(category_issues)} kelompok", "m1_kategori_tidak_konsisten.csv"),
        ("M1-12", "label", "Caption ID identik dengan caption EN",
         f"{integrity['caption_id_sama_en']} baris", "m1_caption_kualitas.csv"),
        ("M1-13", "label", "Caption terlalu pendek (< 3 kata)",
         f"{integrity['caption_pendek']} baris", "m1_caption_kualitas.csv"),
        ("M1-14", "label", "Spasi ganda pada caption",
         f"{integrity['caption_spasi_ganda']} baris", "m1_caption_kualitas.csv"),
    ]
    return pd.DataFrame(rows, columns=["kode", "kategori", "judul", "jumlah", "bukti"])


def caption_quality(pooled: pd.DataFrame) -> dict:
    cid = pooled["caption_id"].astype(str)
    cen = pooled["caption_en"].astype(str)
    return {
        "caption_id_sama_en": int((cid.str.strip().str.lower() == cen.str.strip().str.lower()).sum()),
        "caption_pendek": int(((cid.str.split().str.len() < 3) | (cen.str.split().str.len() < 3)).sum()),
        "caption_spasi_ganda": int((cid.str.contains(r"\s{2,}", regex=True)
                                    | cen.str.contains(r"\s{2,}", regex=True)).sum()),
    }


def inconsistent_categories(pooled: pd.DataFrame) -> pd.DataFrame:
    """Caption sama tetapi kategori berbeda antar baris."""
    work = pooled.assign(_text=pooled["caption_id"].map(C.normalize_text))
    rows = []
    for text, group in work.groupby("_text"):
        cats = sorted(group["category"].astype(str).unique())
        if len(cats) > 1:
            rows.append({
                "teks": text,
                "kategori": " | ".join(cats),
                "jumlah_baris": len(group),
                "image_ids": ";".join(sorted(group["image_id"])),
            })
    return pd.DataFrame(rows, columns=["teks", "kategori", "jumlah_baris", "image_ids"])


def run(m1_dir: Path | None = None, out_dir: Path | None = None,
        refresh: bool = False, with_images: bool = True) -> dict:
    dirs = C.project_paths()
    data_dir = Path(m1_dir) if m1_dir else dirs["m1"]
    out_dir = Path(out_dir) if out_dir else Path(__file__).resolve().parent / "outputs"
    out_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 70)
    print("AUDIT M1: KUALITAS DAN KEBOBORAN BUNDEL ASLI")
    print(f"Data : {data_dir}")
    print(f"Output: {out_dir}")
    print("=" * 70)

    train, val = C.load_split(data_dir)
    pooled = pd.concat([train, val], ignore_index=True)

    signatures = None
    if with_images:
        section("[0] Fingerprint gambar (dHash 4 rotasi + MD5)")
        signatures = C.fingerprint_images(
            pooled, [data_dir], dirs["cache"], refresh
        )
        signatures.to_csv(out_dir / "m1_images.csv", index=False)
        print(f"  {len(signatures)} gambar diproses, cache: m1_images_cache.csv")

    section("[1] Integritas dasar")
    integrity = integrity_block(pooled, signatures, data_dir)
    quality = caption_quality(pooled)
    integrity.update(quality)
    for key, value in integrity.items():
        print(f"  {key:<26}: {value}")

    section("[2] Caption identik (definisi laporan M1: strip + lowercase)")
    exact_id = C.caption_groups(pooled, "caption_id", lower_only=True)
    exact_en = C.caption_groups(pooled, "caption_en", lower_only=True)
    exact_id.to_csv(out_dir / "m1_caption_identik_id.csv", index=False)
    exact_en.to_csv(out_dir / "m1_caption_identik_en.csv", index=False)
    combined_groups = []
    for frame in (exact_id, exact_en):
        if len(frame):
            combined_groups.append(frame.assign(grup_global=range(len(frame))))
    exact_both = pd.concat(combined_groups, ignore_index=True)
    exact_both.to_csv(out_dir / "m1_caption_identik.csv", index=False)

    cross_id = exact_id[exact_id.cross_split]
    intra_id = exact_id[~exact_id.cross_split]
    cross_en = exact_en[exact_en.cross_split] if len(exact_en) else exact_en
    print(f"  Kelompok identik caption_id      : {len(exact_id)} "
          f"({int(exact_id.n_baris.sum())} baris)")
    print(f"    lintas split                   : {len(cross_id)} kelompok, "
          f"{int(cross_id.n_baris.sum())} baris")
    print(f"    intra-train                    : {len(intra_id[intra_id.n_train > 0])} kelompok, "
          f"{int(intra_id[intra_id.n_train > 0].n_baris.sum())} baris")
    print(f"  Kelompok identik caption_en      : {len(exact_en)} "
          f"({int(exact_en.n_baris.sum())} baris)")

    exact_strict_id = C.caption_groups(pooled, "caption_id", lower_only=False)
    print(f"  Pembanding (normalisasi penuh)   : {len(exact_strict_id)} kelompok "
          f"caption_id, {len(exact_strict_id[exact_strict_id.cross_split])} lintas split")
    print("  Catatan: angka 43 memakai definisi lama (strip+lower). Normalisasi penuh")
    print("  menggabungkan variasi tanda baca, jadi jumlah kelompok bisa berbeda.")

    section("[3] Caption mirip lintas split (SequenceMatcher)")
    near_frame, near_stats = C.caption_similarity_table(pooled)
    near_frame.to_csv(out_dir / "m1_caption_mirip.csv", index=False)
    near_stats["kuat_total"] = int((near_frame["max_ratio"] >= C.NEAR_PRIMARY).sum()) if len(near_frame) else 0
    for label, stats in near_stats.items():
        if label == "kuat_total":
            continue
        print(f"  {label.upper():<3} kandidat={stats['kandidat']:<5} "
              f"kuat>=0,90={stats['kuat_ge_090']:<4} lemah={stats['lemah_085_090']}")
    print(f"  Pasangan unik (ID atau EN)       : {len(near_frame)}")
    print(f"  Pasangan kuat (max ratio >= 0,90): {near_stats['kuat_total']}")

    section("[4] Citra near-duplicate (dHash <= 6, 4 rotasi)")
    if signatures is not None:
        image_pairs = C.near_image_pairs(signatures, C.DHASH_MAX, "cross_split")
        image_intra = C.near_image_pairs(signatures, C.DHASH_MAX, "intra_split")
        image_pairs.to_csv(out_dir / "m1_citra_mirip.csv", index=False)
        image_intra.to_csv(out_dir / "m1_citra_mirip_intra.csv", index=False)
        file_by_id = dict(zip(signatures.image_id, signatures.file))
        C.write_gallery(
            out_dir / "m1_galeri_citra_mirip.html",
            "M1: pasangan citra near-duplicate (dHash <= 6, 4 rotasi)",
            C.gallery_entries(
                pd.concat([image_pairs, image_intra], ignore_index=True),
                [data_dir], file_by_id, note_column="hamming",
            ),
            out_dir,
            "Atas: pasangan lintas train/val. Bawah: pasangan di dalam split yang sama. "
            "dHash peka struktur piksel, bukan makna foto.",
        )
        print(f"  Lintas split : {len(image_pairs)} pasangan")
        for row in image_pairs.head(10).itertuples(index=False):
            print(f"    dHash={row.hamming}: {row.image_id_a} vs {row.image_id_b}")
        print(f"  Intra split  : {len(image_intra)} pasangan")
        for row in image_intra.head(10).itertuples(index=False):
            print(f"    dHash={row.hamming}: {row.image_id_a} vs {row.image_id_b} ({row.split_a})")
        image_pairs_4 = C.near_image_pairs(signatures, 4, "cross_split")
        image_intra_4 = C.near_image_pairs(signatures, 4, "intra_split")
        print(f"  Pada ambang <= 4: lintas split={len(image_pairs_4)}, "
              f"intra={len(image_intra_4)}")
    else:
        image_pairs = pd.DataFrame(columns=["image_id_a", "image_id_b", "split_a", "split_b", "hamming"])
        image_intra = image_pairs
        image_pairs_4 = image_pairs
        image_intra_4 = image_pairs
        print("  Dilewati (--skip-images)")

    section("[5] Sesi burst lintas split")
    if signatures is not None:
        session_frame, global_val, global_pairs = C.session_pairs(pooled, signatures)
        session_frame.to_csv(out_dir / "m1_sesi_delta2.csv", index=False)
        print(f"  Pasangan sesi delta<=2 kategori sama: {len(session_frame)}")
        print(f"  Pasangan global delta<=20           : {global_pairs} "
              f"(val terdampak {len(global_val)})")
        if len(session_frame):
            print(f"  Rasio caption: median={session_frame.rasio_caption.median():.4f}, "
                  f">=0,85={int((session_frame.rasio_caption >= C.NEAR_CANDIDATE).sum())}")
    else:
        session_frame = pd.DataFrame()
        global_val = set()
        print("  Dilewati (--skip-images)")

    section("[6] Neraca kontaminasi dan dampak metrik")
    sets = C.contamination_sets([exact_id, exact_en], near_frame, image_pairs,
                                session_frame, global_val)
    neraca = C.neraca_leakage(int((pooled.split == "val").sum()), sets)
    neraca.to_csv(out_dir / "m1_neraca_leakage.csv", index=False)
    print(neraca.to_string(index=False))

    val_rows = val.copy()
    val_rows["caption_identik"] = val_rows.image_id.isin(sets["exact_val"])
    val_rows["caption_mirip"] = val_rows.image_id.isin(sets["near_val"])
    val_rows["citra_near"] = val_rows.image_id.isin(sets["image_val"])
    val_rows["langsung"] = val_rows.image_id.isin(sets["direct_val"])
    val_rows["sesi_delta2"] = val_rows.image_id.isin(sets["session_val"])
    val_rows["kanal"] = val_rows.apply(lambda r: ";".join([
        name for name, flag in (
            ("caption_identik", r.caption_identik),
            ("caption_mirip", r.caption_mirip),
            ("citra_near", r.citra_near),
            ("sesi_delta2", r.sesi_delta2),
        ) if flag
    ]), axis=1)
    val_rows.to_csv(out_dir / "m1_kontaminasi_val.csv", index=False)

    impact = C.impact_metrics(
        int((pooled.split == "val").sum()),
        len(sets["direct_val"]),
        len(sets["aggr_val"]),
    )
    print(f"\n  Val terkontaminasi langsung : {impact['n_terkontaminasi_langsung']} baris "
          f"({C.pct(impact['n_terkontaminasi_langsung'], impact['n_val'])}%)")
    print(f"  N_eff val                   : {impact['n_eff_langsung']} baris")
    print(f"  Galat baku Recall@1 (p=0,5): +/- {impact['se_recall1_langsung_pp']} poin persen")
    print(f"  Bias maksimum R@1 (k=10)    : "
          f"{impact['bias_recall1_langsung_pp']['10']} poin persen")

    section("[7] Keterwakilan dan metadata")
    distribusi = distribution_table(pooled)
    distribusi.to_csv(out_dir / "m1_distribusi.csv", index=False)
    aspect = C.aspect_summary(signatures) if signatures is not None else {
        "ar_lt_0_5": None, "ar_gt_2_0": None, "ar_ekstrem_total": None,
        "resolusi_min_px": None, "resolusi_lt_224": None,
    }
    if signatures is not None:
        signatures.assign(aspek=signatures.lebar / signatures.tinggi)[
            ["image_id", "split", "lebar", "tinggi", "aspek"]
        ].to_csv(out_dir / "m1_aspek.csv", index=False)
    cat_view = distribusi[distribusi.dimensi == "kategori"]
    print(cat_view[["nilai", "train", "val", "total", "persen_total"]].to_string(index=False))
    print(f"\n  AR < 0,5 : {aspect['ar_lt_0_5']} | AR > 2,0 : {aspect['ar_gt_2_0']} "
          f"| total ekstrem : {aspect['ar_ekstrem_total']}")
    print(f"  Resolusi minimum : {aspect['resolusi_min_px']} px "
          f"| di bawah 224 px : {aspect['resolusi_lt_224']}")

    section("[8] Register temuan")
    category_issues = inconsistent_categories(pooled)
    category_issues.to_csv(out_dir / "m1_kategori_tidak_konsisten.csv", index=False)
    register = build_register(integrity, exact_id, exact_en, near_stats, image_pairs,
                              session_frame, aspect, category_issues)
    register.to_csv(out_dir / "m1_register_temuan.csv", index=False)
    print(register.to_string(index=False))

    summary = {
        "data_dir": str(data_dir),
        "schema": list(pooled.columns),
        "integritas": integrity,
        "caption_identik": {
            "kelompok_id": int(len(exact_id)),
            "baris_id": int(exact_id.n_baris.sum()) if len(exact_id) else 0,
            "kelompok_cross_split_id": int(len(cross_id)),
            "baris_cross_split_id": int(cross_id.n_baris.sum()) if len(cross_id) else 0,
            "kelompok_intra_train_id": int((intra_id.n_train > 0).sum()),
            "baris_intra_train_id": int(intra_id[intra_id.n_train > 0].n_baris.sum()),
            "kelompok_en": int(len(exact_en)),
            "kelompok_id_normalisasi_penuh": int(len(exact_strict_id)),
        },
        "caption_mirip": near_stats,
        "citra": {
            "pasangan_lintas_split_le_6": int(len(image_pairs)),
            "pasangan_intra_split_le_6": int(len(image_intra)),
            "pasangan_lintas_split_le_4": int(len(image_pairs_4)),
            "pasangan_intra_split_le_4": int(len(image_intra_4)),
            "contoh_le_4": image_pairs_4.to_dict(orient="records"),
            "contoh_lintas_split": image_pairs.head(10).to_dict(orient="records"),
        },
        "overlap_teks": {
            "caption_id": int(len(cross_id)),
            "caption_en": int(len(cross_en)),
        },
        "sesi": {
            "pasangan_delta2": int(len(session_frame)),
            "val_terdampak_global": len(global_val),
        },
        "neraca": neraca.to_dict(orient="records"),
        "dampak_metrik": impact,
        "aspek": aspect,
        "distribusi": distribusi.to_dict(orient="records"),
        "register": register.to_dict(orient="records"),
        "parameter": {
            "dhash_max": C.DHASH_MAX,
            "near_candidate": C.NEAR_CANDIDATE,
            "near_primary": C.NEAR_PRIMARY,
            "session_delta": C.SESSION_DELTA,
            "global_delta": C.GLOBAL_DELTA,
        },
    }
    C.write_json(out_dir / "m1_ringkasan.json", summary)
    print(f"\nOutput: {out_dir}")
    print("  m1_ringkasan.json, m1_images.csv, m1_caption_identik*.csv, "
          "m1_caption_mirip.csv,")
    print("  m1_citra_mirip*.csv, m1_sesi_delta2.csv, m1_neraca_leakage.csv, "
          "m1_kontaminasi_val.csv,")
    print("  m1_distribusi.csv, m1_aspek.csv, m1_register_temuan.csv, "
          "m1_kategori_tidak_konsisten.csv")
    return summary


def checks(summary: dict) -> list[tuple[str, object, object]]:
    integ = summary["integritas"]
    ident = summary["caption_identik"]
    aspek = summary["aspek"]
    return [
        ("Baris train", integ["n_train"], M1_CLAIMS["n_train"]),
        ("Baris val", integ["n_val"], M1_CLAIMS["n_val"]),
        ("Total baris", integ["n_total"], M1_CLAIMS["n_total"]),
        ("Kolom CSV termasuk split", integ["n_kolom"], M1_CLAIMS["n_kolom"]),
        ("Kolom fitur tanpa split", integ["n_fitur"], M1_CLAIMS["n_fitur"]),
        ("Sel kosong", integ["sel_kosong"], 0),
        ("Jumlah kategori", integ["n_kategori"], M1_CLAIMS["n_kategori"]),
        ("Baris lain-lain", integ["n_lain_lain"], M1_CLAIMS["n_lain_lain"]),
        ("Duplikat caption_id di train", integ["caption_dup_train"],
         M1_CLAIMS["caption_dup_train"]),
        ("Duplikat caption_id di val", integ["caption_dup_val"],
         M1_CLAIMS["caption_dup_val"]),
        ("Teks caption_id muncul di dua split", summary["overlap_teks"]["caption_id"],
         M1_CLAIMS["overlap_teks_id"]),
        ("Teks caption_en muncul di dua split", summary["overlap_teks"]["caption_en"],
         M1_CLAIMS["overlap_teks_en"]),
        ("Kelompok caption identik (ID, definisi lama)",
         ident["kelompok_id"], M1_CLAIMS["grup_identik_id"]),
        ("Kelompok lintas split", ident["kelompok_cross_split_id"],
         M1_CLAIMS["grup_cross_split"]),
        ("Kelompok intra-train", ident["kelompok_intra_train_id"],
         M1_CLAIMS["grup_intra_train"]),
        ("Baris lintas split", ident["baris_cross_split_id"], M1_CLAIMS["baris_cross_split"]),
        ("Baris intra-train", ident["baris_intra_train_id"], M1_CLAIMS["baris_intra_train"]),
        ("Grup duplikat byte", integ["grup_duplikat_byte"], M1_CLAIMS["grup_duplikat_byte"]),
        ("Pasangan dHash <= 4 lintas split", summary["citra"]["pasangan_lintas_split_le_4"],
         M1_CLAIMS["pasangan_le_4"]),
        ("Hamming minimum dHash <= 4", min(
            (r["hamming"] for r in summary["citra"]["contoh_le_4"]), default=None
        ), M1_CLAIMS["hamming_le_4"]),
        ("AR ekstrem total", aspek["ar_ekstrem_total"], M1_CLAIMS["ar_ekstrem"]),
        ("AR < 0,5", aspek["ar_lt_0_5"], M1_CLAIMS["ar_sempit"]),
        ("AR > 2,0", aspek["ar_gt_2_0"], M1_CLAIMS["ar_lebar"]),
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit kualitas & kebocoran bundel M1.")
    parser.add_argument("--m1-dir", type=Path, help="Folder bundel M1")
    parser.add_argument("--out-dir", type=Path, help="Folder output (default: outputs/m1)")
    parser.add_argument("--refresh-cache", action="store_true")
    parser.add_argument("--skip-images", action="store_true")
    parser.add_argument("--check", action="store_true", help="Cek angka terhadap laporan M1")
    args = parser.parse_args(argv)

    summary = run(args.m1_dir, args.out_dir, args.refresh_cache,
                  True if args.check else not args.skip_images)
    if args.check:
        section("VERIFIKASI ANGKA LAPORAN M1")
        failures = C.run_checks(checks(summary))
        print("\nSemua angka M1 cocok." if not failures else f"\n{failures} angka tidak cocok.")
        return 0 if failures == 0 else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
