"""Data transformation module for Anime Analytics.

Extracts structured temporal attributes from heterogeneous ``aired`` strings,
computes log/percentile transforms, and generates a normalized genre-exploded
table for multi-label genre aggregation.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd


MONTH_MAP = {
    "jan": 1,
    "feb": 2,
    "mar": 3,
    "apr": 4,
    "may": 5,
    "jun": 6,
    "jul": 7,
    "aug": 8,
    "sep": 9,
    "oct": 10,
    "nov": 11,
    "dec": 12,
}

DATE_PART_PATTERN = re.compile(
    r"(?:(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+(?:(\d{1,2}),\s+)?)?(\d{4})",
    re.IGNORECASE,
)


def _parse_single_date_part(text: str) -> tuple[float, float, pd.Timestamp | pd.NaT]:
    """Extract (year, month, timestamp) from a date fragment."""
    if not text or text == "?" or text.lower() == "not available":
        return np.nan, np.nan, pd.NaT
    match = DATE_PART_PATTERN.search(text)
    if not match:
        return np.nan, np.nan, pd.NaT
    month_str, day_str, year_str = match.groups()
    year = int(year_str)
    if year < 1900 or year > 2030:
        return np.nan, np.nan, pd.NaT
    month = MONTH_MAP[month_str.lower()] if month_str else 1
    day = int(day_str) if day_str else 1
    try:
        ts = pd.Timestamp(year=year, month=month, day=day)
    except ValueError:
        ts = pd.Timestamp(year=year, month=month, day=1)
    return float(year), float(month) if month_str else np.nan, ts


def _month_to_anime_season(month: float) -> str:
    """Map premiere month (1-12) to standard anime broadcast cour season."""
    if pd.isna(month):
        return "Unknown"
    m = int(month)
    if m in (1, 2, 3):
        return "Winter"
    if m in (4, 5, 6):
        return "Spring"
    if m in (7, 8, 9):
        return "Summer"
    return "Fall"


def transform_anime_data(
    cleaned_df: pd.DataFrame,
    exploded_genres_csv: Path,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Apply temporal parsing, numeric transforms, and genre explosion.

    Args:
        cleaned_df: Output DataFrame from ``clean_anime_data``.
        exploded_genres_csv: Output path for normalized genre-exploded CSV.

    Returns:
        Tuple of ``(transformed_df, genre_exploded_df)``.
    """
    df = cleaned_df.copy()

    aired_str = df["aired"].fillna("Not available").astype(str)
    split_parts = aired_str.str.split(r"\s+to\s+", n=1, expand=True)
    start_raw = split_parts[0].fillna("")
    end_raw = split_parts[1].fillna("") if split_parts.shape[1] > 1 else pd.Series("", index=df.index)

    start_parsed = start_raw.apply(_parse_single_date_part)
    end_parsed = end_raw.apply(_parse_single_date_part)

    df["start_year"] = start_parsed.apply(lambda x: x[0])
    df["start_month"] = start_parsed.apply(lambda x: x[1])
    df["start_date"] = pd.to_datetime(start_parsed.apply(lambda x: x[2]))

    df["end_year"] = end_parsed.apply(lambda x: x[0])
    df["end_date"] = pd.to_datetime(end_parsed.apply(lambda x: x[2]))

    # For single-date titles (movies/OVAs), end_year equals start_year when not ongoing.
    is_range = aired_str.str.contains(r"\s+to\s+", regex=True)
    df["is_ongoing"] = aired_str.str.contains(r"\bto\s*\?", regex=True)
    single_date_mask = (~is_range) & df["start_year"].notna()
    df.loc[single_date_mask, "end_year"] = df.loc[single_date_mask, "start_year"]
    df.loc[single_date_mask, "end_date"] = df.loc[single_date_mask, "start_date"]

    duration_days = (df["end_date"] - df["start_date"]).dt.days
    df["airing_duration_days"] = duration_days.where(duration_days >= 0, np.nan)
    df["start_season"] = df["start_month"].apply(_month_to_anime_season)
    df["decade"] = (
        (df["start_year"] // 10 * 10)
        .dropna()
        .astype(int)
        .astype(str)
        .add("s")
        .reindex(df.index)
        .fillna("Unknown")
    )

    # Numeric scaling & rank-percentile normalization for skewed variables.
    df["log_members"] = np.log1p(df["members"])
    df["log_episodes"] = np.log1p(df["episodes"])
    df["popularity_percentile"] = (
        1.0 - df["popularity"].rank(method="average", pct=True)
    ) * 100.0
    df["score_percentile"] = (
        df["score"].rank(method="average", pct=True) * 100.0
    )

    # Explode multi-label genres into a tidy analytical table.
    exploded = df.copy()
    exploded["genre_item"] = exploded["genre_list"].apply(json.loads)
    exploded = exploded.explode("genre_item", ignore_index=True)
    exploded = exploded.rename(columns={"genre_item": "genre_name"})

    exploded_genres_csv.parent.mkdir(parents=True, exist_ok=True)
    exploded[
        [
            "uid",
            "title",
            "genre_name",
            "score",
            "members",
            "popularity",
            "ranked",
            "episodes",
            "start_year",
            "decade",
            "is_scored",
            "is_ranked",
        ]
    ].to_csv(exploded_genres_csv, index=False, encoding="utf-8")

    return df, exploded
