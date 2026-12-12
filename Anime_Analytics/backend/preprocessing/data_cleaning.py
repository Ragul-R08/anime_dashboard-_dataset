"""Data cleaning module for Anime Analytics.

Loads raw anime catalog CSV, audits data quality issues, resolves duplicate
UID snapshots deterministically, parses genre lists, flags missing metadata,
and exports a cleaned master CSV alongside an audit JSON summary.
"""

from __future__ import annotations

import ast
import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


NUMERIC_COLUMNS = ("uid", "episodes", "members", "popularity", "ranked", "score")
STRING_COLUMNS = ("title", "synopsis", "genre", "aired", "img_url", "link")


def resolve_raw_dataset_path(base_dir: Path) -> Path:
    """Locate the raw anime CSV file across standard project paths."""
    candidates = [
        base_dir / "backend" / "data" / "anime.csv",
        base_dir / "backend" / "data" / "animes.csv",
        base_dir.parent / "datasets" / "animes.csv",
        base_dir.parent / "datasets" / "anime.csv",
    ]
    for path in candidates:
        if path.exists():
            return path
    raise FileNotFoundError(
        f"Could not locate raw anime dataset in {[str(p) for p in candidates]}"
    )


def _safe_parse_genre_list(raw_value: Any) -> list[str]:
    """Parse stringified Python list of genres into a clean list of strings."""
    if pd.isna(raw_value):
        return ["Unknown"]
    text = str(raw_value).strip()
    if not text or text == "[]":
        return ["Unknown"]
    try:
        parsed = ast.literal_eval(text)
        if isinstance(parsed, list):
            cleaned = [str(item).strip() for item in parsed if str(item).strip()]
            return cleaned if cleaned else ["Unknown"]
    except (ValueError, SyntaxError):
        pass
    parts = [p.strip().strip("'\"") for p in text.strip("[]").split(",") if p.strip()]
    return parts if parts else ["Unknown"]


def clean_anime_data(
    input_path: Path,
    output_csv: Path,
    audit_json: Path,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Run deterministic cleaning pipeline on the raw anime dataset.

    Args:
        input_path: Path to raw ``anime.csv``.
        output_csv: Destination path for ``cleaned_anime.csv``.
        audit_json: Destination path for cleaning audit metrics JSON.

    Returns:
        Tuple of ``(cleaned_dataframe, audit_summary_dict)``.
    """
    raw_df = pd.read_csv(input_path)
    raw_rows, raw_cols = raw_df.shape

    exact_duplicate_rows = int(raw_df.duplicated().sum())
    uid_duplicate_rows = int(raw_df.duplicated(subset=["uid"]).sum())
    distinct_uids = int(raw_df["uid"].nunique())
    raw_nulls = {col: int(raw_df[col].isna().sum()) for col in raw_df.columns}

    df = raw_df.copy()

    # Standardize string columns and convert empty/whitespace-only strings to NaN.
    for col in STRING_COLUMNS:
        df[col] = df[col].where(df[col].notna(), np.nan)
        non_null_mask = df[col].notna()
        df.loc[non_null_mask, col] = (
            df.loc[non_null_mask, col]
            .astype(str)
            .str.replace(r"\s+", " ", regex=True)
            .str.strip()
        )
        df.loc[df[col] == "", col] = np.nan

    # Enforce numeric dtypes safely.
    for col in NUMERIC_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Compute completeness score to break ties during UID deduplication.
    df["_non_null_score"] = df.notna().sum(axis=1)
    df = df.sort_values(
        by=["uid", "members", "_non_null_score"],
        ascending=[True, False, False],
        kind="mergesort",
    )

    # Track conflicting duplicate UIDs (different metadata across snapshots).
    dedup_exact = df.drop(columns=["_non_null_score"]).drop_duplicates()
    conflicting_uid_count = int(
        dedup_exact["uid"].duplicated(keep=False).sum()
    )

    df = df.drop_duplicates(subset=["uid"], keep="first").drop(
        columns=["_non_null_score"]
    )
    df = df.reset_index(drop=True)

    # Validate domain invariants (invalid non-positive values converted to NaN).
    invalid_counts = {
        "non_positive_episodes": int((df["episodes"] <= 0).sum()),
        "non_positive_score": int((df["score"] <= 0).sum()),
        "non_positive_members": int((df["members"] <= 0).sum()),
        "non_positive_popularity": int((df["popularity"] <= 0).sum()),
        "non_positive_ranked": int((df["ranked"] <= 0).sum()),
    }
    for col in ("episodes", "score", "ranked", "popularity"):
        df.loc[df[col] <= 0, col] = np.nan

    # Parse genres cleanly and store pipe-delimited canonical string + list JSON.
    parsed_genres = df["genre"].apply(_safe_parse_genre_list)
    empty_genre_count = int((df["genre"] == "[]").sum() + df["genre"].isna().sum())
    df["genre_list"] = parsed_genres.apply(json.dumps)
    df["genres_pipe"] = parsed_genres.apply(lambda items: "|".join(items))
    df["genre_count"] = parsed_genres.apply(
        lambda items: 0 if items == ["Unknown"] else len(items)
    )

    # Explicit missingness flags so downstream analysis never silently drops records.
    df["is_scored"] = df["score"].notna()
    df["is_ranked"] = df["ranked"].notna()
    df["has_episodes"] = df["episodes"].notna()
    df["has_synopsis"] = df["synopsis"].notna()
    df["has_img_url"] = df["img_url"].notna()
    df["aired_available"] = df["aired"].notna() & (
        df["aired"].str.lower() != "not available"
    )

    # Impute missing synopsis/img_url labels while keeping numeric nulls explicit.
    df["synopsis"] = df["synopsis"].fillna("Synopsis not available.")
    df["aired"] = df["aired"].fillna("Not available")

    # Cast integer-valued columns cleanly.
    df["uid"] = df["uid"].astype(int)
    df["members"] = df["members"].astype(int)
    df["popularity"] = df["popularity"].astype(int)

    clean_nulls = {col: int(df[col].isna().sum()) for col in df.columns}

    output_csv.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_csv, index=False, encoding="utf-8")

    audit_summary: dict[str, Any] = {
        "raw_rows": raw_rows,
        "raw_columns": raw_cols,
        "exact_duplicate_rows": exact_duplicate_rows,
        "uid_duplicate_rows_removed": uid_duplicate_rows,
        "conflicting_snapshot_rows": conflicting_uid_count,
        "clean_rows": int(len(df)),
        "distinct_uids": distinct_uids,
        "empty_genre_entries": empty_genre_count,
        "invalid_domain_values": invalid_counts,
        "raw_null_counts": raw_nulls,
        "clean_null_counts": clean_nulls,
    }
    audit_json.parent.mkdir(parents=True, exist_ok=True)
    audit_json.write_text(json.dumps(audit_summary, indent=2), encoding="utf-8")

    return df, audit_summary
