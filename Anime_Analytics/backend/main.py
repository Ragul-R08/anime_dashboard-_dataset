"""Main orchestrator for the Anime Analytics pipeline.

Runs data cleaning, temporal/genre transformation, feature engineering,
descriptive/diagnostic/statistical analysis, chart generation, and frontend
JSON/JS payload export.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

# Ensure backend directory is importable and keep matplotlib cache inside project.
BACKEND_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BACKEND_DIR.parent
os.environ.setdefault("MPLCONFIGDIR", str(BACKEND_DIR / "data" / ".mpl"))
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

import pandas as pd

from analysis.descriptive_analysis import run_descriptive_analysis
from analysis.diagnostic_analysis import run_diagnostic_analysis
from analysis.statistical_analysis import run_statistical_analysis
from preprocessing.data_cleaning import clean_anime_data, resolve_raw_dataset_path
from preprocessing.data_transformation import transform_anime_data
from preprocessing.feature_engineering import engineer_anime_features
from visualization.visualizations import generate_all_charts


def _build_catalog_explorer_records(df: pd.DataFrame) -> list[dict[str, Any]]:
    """Build compact records for client-side search and filtering in dashboard.html."""
    ordered = df.sort_values(
        by=["members", "score"], ascending=[False, False], na_position="last"
    )
    records: list[dict[str, Any]] = []
    for _, row in ordered.iterrows():
        records.append(
            {
                "u": int(row["uid"]),
                "t": str(row["title"]),
                "s": None if pd.isna(row["score"]) else round(float(row["score"]), 2),
                "w": (
                    None
                    if pd.isna(row["weighted_score"])
                    else round(float(row["weighted_score"]), 3)
                ),
                "m": int(row["members"]),
                "p": int(row["popularity"]),
                "r": None if pd.isna(row["ranked"]) else int(row["ranked"]),
                "e": None if pd.isna(row["episodes"]) else int(row["episodes"]),
                "y": None if pd.isna(row["start_year"]) else int(row["start_year"]),
                "d": str(row["decade"]),
                "sn": str(row["start_season"]),
                "et": str(row["episode_tier"]),
                "q": str(row["strategic_quadrant"]),
                "g": str(row["genres_pipe"]).split("|"),
                "img": None if pd.isna(row["img_url"]) else str(row["img_url"]),
                "l": str(row["link"]),
                "syn": str(row["synopsis"])[:240],
            }
        )
    return records


def run_pipeline() -> dict[str, Any]:
    """Execute the complete Anime Analytics pipeline end-to-end."""
    data_dir = BACKEND_DIR / "data"
    charts_dir = PROJECT_ROOT / "frontend" / "assets" / "charts"
    frontend_assets_dir = PROJECT_ROOT / "frontend" / "assets"
    frontend_js_dir = PROJECT_ROOT / "frontend" / "js"

    raw_path = resolve_raw_dataset_path(PROJECT_ROOT)
    print(f"[1/6] Cleaning raw dataset: {raw_path}")
    cleaned_df, cleaning_audit = clean_anime_data(
        input_path=raw_path,
        output_csv=data_dir / "cleaned_anime.csv",
        audit_json=data_dir / "cleaning_audit.json",
    )

    print("[2/6] Transforming temporal fields & exploding genres...")
    transformed_df, exploded_df = transform_anime_data(
        cleaned_df=cleaned_df,
        exploded_genres_csv=data_dir / "anime_genres_exploded.csv",
    )

    print("[3/6] Engineering domain features & strategic quadrants...")
    engineered_df = engineer_anime_features(
        transformed_df=transformed_df,
        output_csv=data_dir / "engineered_anime.csv",
    )

    print("[4/6] Running descriptive, diagnostic, and statistical analyses...")
    descriptive = run_descriptive_analysis(engineered_df, exploded_df)
    diagnostic = run_diagnostic_analysis(engineered_df, exploded_df)
    statistical_raw = run_statistical_analysis(engineered_df)
    cluster_sample_df = statistical_raw.pop("cluster_sample_df")

    analysis_results = {
        "cleaning_audit": cleaning_audit,
        "descriptive": descriptive,
        "diagnostic": diagnostic,
        "statistical": statistical_raw,
    }
    (data_dir / "analysis_results.json").write_text(
        json.dumps(analysis_results, indent=2), encoding="utf-8"
    )

    print("[5/6] Generating static Matplotlib/Seaborn charts...")
    statistical_for_viz = {**statistical_raw, "cluster_sample_df": cluster_sample_df}
    chart_files = generate_all_charts(
        df=engineered_df,
        descriptive=descriptive,
        statistical=statistical_for_viz,
        output_dir=charts_dir,
    )

    print("[6/6] Exporting interactive frontend dashboard data bundle...")
    dashboard_payload = {
        "metadata": {
            "project": "Anime Analytics",
            "source_file": raw_path.name,
            "chart_files": chart_files,
        },
        "cleaning_audit": cleaning_audit,
        "descriptive": descriptive,
        "diagnostic": diagnostic,
        "statistical": statistical_raw,
        "catalog": _build_catalog_explorer_records(engineered_df),
    }

    frontend_assets_dir.mkdir(parents=True, exist_ok=True)
    frontend_js_dir.mkdir(parents=True, exist_ok=True)

    json_text = json.dumps(dashboard_payload, separators=(",", ":"))
    (frontend_assets_dir / "dashboard_data.json").write_text(json_text, encoding="utf-8")
    (frontend_js_dir / "dashboard_data.js").write_text(
        f"window.ANIME_DASHBOARD_DATA = {json_text};\n", encoding="utf-8"
    )

    print(
        f"Pipeline complete! {len(engineered_df):,} unique anime processed, "
        f"{len(chart_files)} charts generated."
    )
    return analysis_results


if __name__ == "__main__":
    run_pipeline()
