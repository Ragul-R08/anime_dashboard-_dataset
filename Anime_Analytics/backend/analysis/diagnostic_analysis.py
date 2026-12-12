"""Diagnostic analytics module for Anime Analytics.

Investigates why ratings and popularity diverge, diagnoses missingness
mechanisms (such as unranked titles), evaluates era shifts, and identifies
overhyped vs. cult-classic outliers.
"""

from __future__ import annotations

from typing import Any

import pandas as pd


def run_diagnostic_analysis(
    df: pd.DataFrame,
    exploded_df: pd.DataFrame,
) -> dict[str, Any]:
    """Perform diagnostic segmentation and anomaly root-cause analysis."""
    scored = df[df["is_scored"]].copy()

    # 1. Strategic Quadrant summary.
    quad_grouped = (
        df.groupby("strategic_quadrant")
        .agg(
            count=("uid", "count"),
            mean_score=("score", "mean"),
            median_score=("score", "median"),
            mean_members=("members", "mean"),
            median_members=("members", "median"),
            mean_episodes=("episodes", "mean"),
        )
        .reset_index()
    )
    quadrant_summary = [
        {
            "quadrant": str(r["strategic_quadrant"]),
            "count": int(r["count"]),
            "share_pct": round(float(r["count"] / len(df) * 100.0), 2),
            "mean_score": round(float(r["mean_score"]), 3) if pd.notna(r["mean_score"]) else None,
            "median_score": round(float(r["median_score"]), 3) if pd.notna(r["median_score"]) else None,
            "mean_members": round(float(r["mean_members"]), 1),
            "median_members": round(float(r["median_members"]), 1),
            "mean_episodes": round(float(r["mean_episodes"]), 1) if pd.notna(r["mean_episodes"]) else None,
        }
        for _, r in quad_grouped.iterrows()
    ]

    # 2. Missingness diagnosis for `ranked`.
    unranked = df[~df["is_ranked"]]
    unranked_hentai = int(unranked["is_hentai"].sum())
    unranked_unscored = int((~unranked["is_scored"]).sum())
    unranked_other = int(len(unranked) - unranked_hentai - unranked_unscored + int((unranked["is_hentai"] & (~unranked["is_scored"])).sum()))

    valid_unranked_genres = exploded_df[
        (~exploded_df["is_ranked"]) & (exploded_df["genre_name"] != "Unknown")
    ]
    top_unranked_genres = [
        {"genre": str(g), "unranked_count": int(c)}
        for g, c in valid_unranked_genres["genre_name"].value_counts().head(10).items()
    ]

    missing_ranked_diagnosis = {
        "total_unranked": int(len(unranked)),
        "unranked_with_hentai_tag": unranked_hentai,
        "unranked_without_score": unranked_unscored,
        "unranked_remaining_other": max(unranked_other, 0),
        "hentai_unranked_pct": round(
            float(
                df.loc[df["is_hentai"], "is_ranked"].eq(False).mean() * 100.0
            ),
            2,
        )
        if df["is_hentai"].any()
        else 0.0,
        "top_unranked_genres": top_unranked_genres,
    }

    # 3. Popularity vs. Score Rank Divergence (ranked & scored titles).
    ranked_df = df[df["is_ranked"] & df["is_scored"]].copy()
    cult_classics = ranked_df.sort_values("rank_divergence", ascending=False).head(10)
    overhyped_titles = ranked_df.sort_values("rank_divergence", ascending=True).head(10)

    def _serialize_divergence(sub: pd.DataFrame) -> list[dict[str, Any]]:
        return [
            {
                "uid": int(r["uid"]),
                "title": str(r["title"]),
                "score": round(float(r["score"]), 2),
                "members": int(r["members"]),
                "popularity_rank": int(r["popularity"]),
                "score_rank": int(r["ranked"]),
                "rank_divergence": int(r["rank_divergence"]),
            }
            for _, r in sub.iterrows()
        ]

    # 4. Era comparison diagnostics (Classic <2000, Transition 2000-2009, Modern 2010+).
    def _era_label(year: float) -> str:
        if pd.isna(year):
            return "Unknown"
        if year < 2000:
            return "Classic (<2000)"
        if year < 2010:
            return "Digital Transition (2000-2009)"
        return "Streaming Era (2010+)"

    df_era = df.copy()
    df_era["era"] = df_era["start_year"].apply(_era_label)
    era_summary = []
    for era in ["Classic (<2000)", "Digital Transition (2000-2009)", "Streaming Era (2010+)"]:
        sub = df_era[df_era["era"] == era]
        era_summary.append(
            {
                "era": era,
                "count": int(len(sub)),
                "mean_score": round(float(sub["score"].mean()), 3),
                "median_members": round(float(sub["members"].median()), 1),
                "mean_members": round(float(sub["members"].mean()), 1),
                "pct_short_format_1_to_13_ep": round(
                    float((sub["episodes"] <= 13).mean() * 100.0), 2
                ),
            }
        )

    # 5. Hentai vs Non-Hentai quality/engagement comparison.
    adult_comparison = []
    for flag, label in [(False, "Mainstream (Non-Hentai)"), (True, "Hentai")]:
        sub = scored[scored["is_hentai"] == flag]
        adult_comparison.append(
            {
                "segment": label,
                "count": int(len(sub)),
                "mean_score": round(float(sub["score"].mean()), 3),
                "median_score": round(float(sub["score"].median()), 3),
                "median_members": round(float(sub["members"].median()), 1),
            }
        )

    return {
        "quadrant_summary": quadrant_summary,
        "missing_ranked_diagnosis": missing_ranked_diagnosis,
        "cult_classics_divergence": _serialize_divergence(cult_classics),
        "overhyped_divergence": _serialize_divergence(overhyped_titles),
        "era_diagnostics": era_summary,
        "adult_vs_mainstream": adult_comparison,
    }
