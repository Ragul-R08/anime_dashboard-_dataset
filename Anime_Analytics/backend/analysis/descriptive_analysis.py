"""Descriptive analytics module for Anime Analytics.

Produces catalog KPIs, distribution statistics, leaderboards, genre
benchmarks, decade trends, episode-tier breakdowns, and genre co-occurrences.
"""

from __future__ import annotations

import itertools
import json
from collections import Counter
from typing import Any

import numpy as np
import pandas as pd


def _series_summary(series: pd.Series) -> dict[str, float | int]:
    """Compute standardized descriptive statistics for a numeric series."""
    clean = series.dropna().astype(float)
    if clean.empty:
        return {"count": 0}
    return {
        "count": int(clean.count()),
        "mean": round(float(clean.mean()), 4),
        "std": round(float(clean.std()), 4),
        "min": round(float(clean.min()), 4),
        "q25": round(float(clean.quantile(0.25)), 4),
        "median": round(float(clean.median()), 4),
        "q75": round(float(clean.quantile(0.75)), 4),
        "p90": round(float(clean.quantile(0.90)), 4),
        "max": round(float(clean.max()), 4),
        "skewness": round(float(clean.skew()), 4),
        "kurtosis": round(float(clean.kurtosis()), 4),
    }


def _records_for_leaderboard(df: pd.DataFrame, limit: int = 20) -> list[dict[str, Any]]:
    """Serialize top rows of a DataFrame into clean dashboard-ready records."""
    cols = [
        "uid",
        "title",
        "score",
        "weighted_score",
        "members",
        "popularity",
        "ranked",
        "episodes",
        "start_year",
        "genres_pipe",
        "episode_tier",
        "strategic_quadrant",
        "img_url",
        "link",
    ]
    subset = df[cols].head(limit).copy()
    records: list[dict[str, Any]] = []
    for _, row in subset.iterrows():
        records.append(
            {
                "uid": int(row["uid"]),
                "title": str(row["title"]),
                "score": None if pd.isna(row["score"]) else round(float(row["score"]), 2),
                "weighted_score": (
                    None
                    if pd.isna(row["weighted_score"])
                    else round(float(row["weighted_score"]), 3)
                ),
                "members": int(row["members"]),
                "popularity": int(row["popularity"]),
                "ranked": None if pd.isna(row["ranked"]) else int(row["ranked"]),
                "episodes": None if pd.isna(row["episodes"]) else int(row["episodes"]),
                "start_year": None if pd.isna(row["start_year"]) else int(row["start_year"]),
                "genres": str(row["genres_pipe"]).split("|"),
                "episode_tier": str(row["episode_tier"]),
                "quadrant": str(row["strategic_quadrant"]),
                "img_url": None if pd.isna(row["img_url"]) else str(row["img_url"]),
                "link": str(row["link"]),
            }
        )
    return records


def run_descriptive_analysis(
    df: pd.DataFrame,
    exploded_df: pd.DataFrame,
) -> dict[str, Any]:
    """Compute complete descriptive analytics across the engineered catalog."""
    scored = df[df["is_scored"]].copy()

    kpis = {
        "total_unique_anime": int(len(df)),
        "scored_anime_count": int(len(scored)),
        "ranked_anime_count": int(df["is_ranked"].sum()),
        "total_members_sum": int(df["members"].sum()),
        "mean_score": round(float(scored["score"].mean()), 3),
        "median_score": round(float(scored["score"].median()), 3),
        "score_q75": round(float(scored["score"].quantile(0.75)), 3),
        "median_members": int(df["members"].median()),
        "members_q75": int(df["members"].quantile(0.75)),
        "unique_genres": int(
            exploded_df.loc[exploded_df["genre_name"] != "Unknown", "genre_name"].nunique()
        ),
        "year_min": int(df["start_year"].dropna().min()),
        "year_max": int(df["start_year"].dropna().max()),
        "hidden_gems_count": int((df["strategic_quadrant"] == "Hidden Gem").sum()),
        "blockbusters_count": int((df["strategic_quadrant"] == "Blockbuster").sum()),
    }

    numeric_profiles = {
        col: _series_summary(df[col])
        for col in (
            "score",
            "weighted_score",
            "members",
            "episodes",
            "popularity",
            "ranked",
            "start_year",
            "genre_count",
            "synopsis_word_count",
        )
    }

    # Genre-level aggregation from exploded table.
    valid_genres = exploded_df[exploded_df["genre_name"] != "Unknown"]
    genre_grouped = (
        valid_genres.groupby("genre_name")
        .agg(
            anime_count=("uid", "count"),
            scored_count=("score", "count"),
            mean_score=("score", "mean"),
            median_score=("score", "median"),
            mean_members=("members", "mean"),
            median_members=("members", "median"),
            total_members=("members", "sum"),
            unranked_count=("is_ranked", lambda s: int((~s).sum())),
        )
        .reset_index()
        .sort_values("anime_count", ascending=False)
    )
    genre_grouped["catalog_share_pct"] = (
        genre_grouped["anime_count"] / len(df) * 100.0
    ).round(2)

    genre_summary = [
        {
            "genre": str(r["genre_name"]),
            "anime_count": int(r["anime_count"]),
            "catalog_share_pct": float(r["catalog_share_pct"]),
            "scored_count": int(r["scored_count"]),
            "mean_score": round(float(r["mean_score"]), 3) if pd.notna(r["mean_score"]) else None,
            "median_score": round(float(r["median_score"]), 3) if pd.notna(r["median_score"]) else None,
            "mean_members": round(float(r["mean_members"]), 1),
            "median_members": round(float(r["median_members"]), 1),
            "total_members": int(r["total_members"]),
            "unranked_count": int(r["unranked_count"]),
        }
        for _, r in genre_grouped.iterrows()
    ]

    # Top genre co-occurrence pairs (minimum 30 shared titles).
    pair_stats: dict[tuple[str, str], list[float]] = {}
    pair_counts: Counter[tuple[str, str]] = Counter()
    for _, row in scored.iterrows():
        genres = sorted(set(json.loads(row["genre_list"])))
        if "Unknown" in genres or len(genres) < 2:
            continue
        for g1, g2 in itertools.combinations(genres, 2):
            pair = (g1, g2)
            pair_counts[pair] += 1
            pair_stats.setdefault(pair, []).append(float(row["score"]))

    top_genre_pairs = []
    for pair, cnt in pair_counts.items():
        if cnt >= 30:
            scores = pair_stats[pair]
            top_genre_pairs.append(
                {
                    "pair": f"{pair[0]} + {pair[1]}",
                    "count": int(cnt),
                    "mean_score": round(float(np.mean(scores)), 3),
                    "median_score": round(float(np.median(scores)), 3),
                }
            )
    top_genre_pairs_by_score = sorted(
        top_genre_pairs, key=lambda x: x["mean_score"], reverse=True
    )[:15]
    top_genre_pairs_by_volume = sorted(
        top_genre_pairs, key=lambda x: x["count"], reverse=True
    )[:15]

    # Decade breakdown.
    decade_order = sorted(
        [d for d in df["decade"].unique() if d != "Unknown"],
        key=lambda x: int(x[:-1]),
    )
    decade_grouped = (
        df[df["decade"] != "Unknown"]
        .groupby("decade")
        .agg(
            anime_count=("uid", "count"),
            mean_score=("score", "mean"),
            median_score=("score", "median"),
            mean_members=("members", "mean"),
            median_members=("members", "median"),
            median_episodes=("episodes", "median"),
        )
        .reindex(decade_order)
        .reset_index()
    )
    decade_summary = [
        {
            "decade": str(r["decade"]),
            "anime_count": int(r["anime_count"]),
            "mean_score": round(float(r["mean_score"]), 3) if pd.notna(r["mean_score"]) else None,
            "median_score": round(float(r["median_score"]), 3) if pd.notna(r["median_score"]) else None,
            "mean_members": round(float(r["mean_members"]), 1),
            "median_members": round(float(r["median_members"]), 1),
            "median_episodes": round(float(r["median_episodes"]), 1) if pd.notna(r["median_episodes"]) else None,
        }
        for _, r in decade_grouped.iterrows()
    ]

    # Yearly breakdown (1960 onwards for clean time-series trends).
    yearly_grouped = (
        df[df["start_year"].notna() & (df["start_year"] >= 1960)]
        .groupby("start_year")
        .agg(
            anime_count=("uid", "count"),
            mean_score=("score", "mean"),
            median_members=("members", "median"),
            total_members=("members", "sum"),
        )
        .reset_index()
        .sort_values("start_year")
    )
    yearly_trends = [
        {
            "year": int(r["start_year"]),
            "anime_count": int(r["anime_count"]),
            "mean_score": round(float(r["mean_score"]), 3) if pd.notna(r["mean_score"]) else None,
            "median_members": round(float(r["median_members"]), 1),
            "total_members": int(r["total_members"]),
        }
        for _, r in yearly_grouped.iterrows()
    ]

    # Episode tier breakdown.
    ep_order = [
        "1 (Movie/Special)",
        "2-6 (OVA/Short)",
        "7-13 (1-Cour)",
        "14-26 (2-Cour)",
        "27-52 (Long)",
        "53+ (Mega-Series)",
        "Unknown",
    ]
    ep_grouped = (
        df.groupby("episode_tier")
        .agg(
            anime_count=("uid", "count"),
            mean_score=("score", "mean"),
            median_score=("score", "median"),
            mean_members=("members", "mean"),
            median_members=("members", "median"),
        )
        .reindex([t for t in ep_order if t in df["episode_tier"].unique()])
        .reset_index()
    )
    episode_tier_summary = [
        {
            "episode_tier": str(r["episode_tier"]),
            "anime_count": int(r["anime_count"]),
            "mean_score": round(float(r["mean_score"]), 3) if pd.notna(r["mean_score"]) else None,
            "median_score": round(float(r["median_score"]), 3) if pd.notna(r["median_score"]) else None,
            "mean_members": round(float(r["mean_members"]), 1),
            "median_members": round(float(r["median_members"]), 1),
        }
        for _, r in ep_grouped.iterrows()
    ]

    # Seasonal breakdown.
    season_order = ["Winter", "Spring", "Summer", "Fall", "Unknown"]
    season_grouped = (
        df.groupby("start_season")
        .agg(
            anime_count=("uid", "count"),
            mean_score=("score", "mean"),
            median_score=("score", "median"),
            mean_members=("members", "mean"),
            median_members=("members", "median"),
        )
        .reindex([s for s in season_order if s in df["start_season"].unique()])
        .reset_index()
    )
    season_summary = [
        {
            "season": str(r["start_season"]),
            "anime_count": int(r["anime_count"]),
            "mean_score": round(float(r["mean_score"]), 3) if pd.notna(r["mean_score"]) else None,
            "median_score": round(float(r["median_score"]), 3) if pd.notna(r["median_score"]) else None,
            "mean_members": round(float(r["mean_members"]), 1),
            "median_members": round(float(r["median_members"]), 1),
        }
        for _, r in season_grouped.iterrows()
    ]

    # Score tier distribution.
    score_tier_order = [
        "Masterpiece (8.5+)",
        "Great (7.5-8.49)",
        "Good (6.5-7.49)",
        "Average (5.5-6.49)",
        "Below Avg (<5.5)",
        "Unscored",
    ]
    score_tier_counts = (
        df["score_tier"].value_counts().reindex(score_tier_order, fill_value=0)
    )
    score_tier_summary = [
        {
            "score_tier": str(tier),
            "count": int(cnt),
            "share_pct": round(float(cnt / len(df) * 100.0), 2),
        }
        for tier, cnt in score_tier_counts.items()
    ]

    # Leaderboards.
    top_by_score = _records_for_leaderboard(
        scored.sort_values(["score", "members"], ascending=[False, False]), limit=20
    )
    top_by_weighted = _records_for_leaderboard(
        scored.sort_values(["weighted_score", "members"], ascending=[False, False]), limit=20
    )
    top_by_members = _records_for_leaderboard(
        df.sort_values("members", ascending=False), limit=20
    )
    hidden_gems = _records_for_leaderboard(
        scored[
            (scored["strategic_quadrant"] == "Hidden Gem")
            & (scored["members"] >= 1000)
        ].sort_values(["score", "members"], ascending=[False, True]),
        limit=20,
    )

    return {
        "kpis": kpis,
        "numeric_profiles": numeric_profiles,
        "genre_summary": genre_summary,
        "top_genre_pairs_by_score": top_genre_pairs_by_score,
        "top_genre_pairs_by_volume": top_genre_pairs_by_volume,
        "decade_summary": decade_summary,
        "yearly_trends": yearly_trends,
        "episode_tier_summary": episode_tier_summary,
        "season_summary": season_summary,
        "score_tier_summary": score_tier_summary,
        "leaderboards": {
            "top_by_score": top_by_score,
            "top_by_weighted_score": top_by_weighted,
            "top_by_members": top_by_members,
            "hidden_gems": hidden_gems,
        },
    }
