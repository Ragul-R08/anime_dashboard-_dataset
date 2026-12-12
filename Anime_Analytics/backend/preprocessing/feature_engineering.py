"""Feature engineering module for Anime Analytics.

Constructs domain-specific tiers, Bayesian weighted quality scores,
popularity-vs-quality strategic quadrants, and text-richness features.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


def _assign_episode_tier(episodes: float) -> str:
    """Categorize episode counts into industry-standard broadcast formats."""
    if pd.isna(episodes):
        return "Unknown"
    ep = float(episodes)
    if ep == 1:
        return "1 (Movie/Special)"
    if ep <= 6:
        return "2-6 (OVA/Short)"
    if ep <= 13:
        return "7-13 (1-Cour)"
    if ep <= 26:
        return "14-26 (2-Cour)"
    if ep <= 52:
        return "27-52 (Long)"
    return "53+ (Mega-Series)"


def _assign_score_tier(score: float) -> str:
    """Group numerical scores into interpretable quality bands."""
    if pd.isna(score):
        return "Unscored"
    if score >= 8.5:
        return "Masterpiece (8.5+)"
    if score >= 7.5:
        return "Great (7.5-8.49)"
    if score >= 6.5:
        return "Good (6.5-7.49)"
    if score >= 5.5:
        return "Average (5.5-6.49)"
    return "Below Avg (<5.5)"


def _assign_popularity_tier(members: int) -> str:
    """Segment titles by community reach (members count)."""
    if members >= 100_000:
        return "Mega-Hit (100k+)"
    if members >= 25_000:
        return "Popular (25k-100k)"
    if members >= 5_000:
        return "Moderate (5k-25k)"
    return "Niche (<5k)"


def engineer_anime_features(
    transformed_df: pd.DataFrame,
    output_csv: Path,
) -> pd.DataFrame:
    """Create domain features, Bayesian weighted rating, and strategic quadrants.

    Args:
        transformed_df: Output DataFrame from ``transform_anime_data``.
        output_csv: Destination path for ``engineered_anime.csv``.

    Returns:
        Feature-enriched DataFrame.
    """
    df = transformed_df.copy()

    df["episode_tier"] = df["episodes"].apply(_assign_episode_tier)
    df["score_tier"] = df["score"].apply(_assign_score_tier)
    df["popularity_tier"] = df["members"].apply(_assign_popularity_tier)

    # Extract primary genre and adult/restricted flag.
    parsed_lists = df["genre_list"].apply(json.loads)
    df["primary_genre"] = parsed_lists.apply(
        lambda items: items[0] if items else "Unknown"
    )
    df["is_hentai"] = parsed_lists.apply(lambda items: "Hentai" in items)
    df["is_multi_genre"] = df["genre_count"] >= 3

    # Synopsis richness metrics.
    df["synopsis_char_count"] = np.where(
        df["has_synopsis"], df["synopsis"].str.len(), 0
    )
    df["synopsis_word_count"] = np.where(
        df["has_synopsis"], df["synopsis"].str.split().str.len(), 0
    )

    # Bayesian Weighted Score: WR = (v/(v+m))*R + (m/(v+m))*C.
    scored_mask = df["score"].notna()
    global_mean_score = float(df.loc[scored_mask, "score"].mean())
    min_members_threshold = float(df.loc[scored_mask, "members"].quantile(0.75))

    v = df["members"].astype(float)
    r = df["score"]
    df["weighted_score"] = (
        (v / (v + min_members_threshold)) * r
        + (min_members_threshold / (v + min_members_threshold)) * global_mean_score
    ).round(4)
    df.loc[~scored_mask, "weighted_score"] = np.nan

    # Strategic quadrant segmentation using 75th-percentile quality & visibility cutoffs.
    score_cutoff = float(df.loc[scored_mask, "score"].quantile(0.75))
    members_cutoff = min_members_threshold

    def _quadrant(row: pd.Series) -> str:
        if pd.isna(row["score"]):
            return "Unscored"
        high_score = row["score"] >= score_cutoff
        high_members = row["members"] >= members_cutoff
        if high_score and high_members:
            return "Blockbuster"
        if high_score and not high_members:
            return "Hidden Gem"
        if not high_score and high_members:
            return "Mainstream Polarizer"
        return "Long-Tail Niche"

    df["strategic_quadrant"] = df.apply(_quadrant, axis=1)

    # Popularity vs. Score Rank Divergence (positive => higher critical rank than popularity).
    df["rank_divergence"] = np.where(
        df["ranked"].notna(),
        df["popularity"] - df["ranked"],
        np.nan,
    )

    # Engagement efficiency: score per log1p(members).
    df["quality_to_hype_ratio"] = np.where(
        scored_mask & (df["log_members"] > 0),
        (df["score"] / df["log_members"]).round(4),
        np.nan,
    )

    output_csv.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_csv, index=False, encoding="utf-8")
    return df
