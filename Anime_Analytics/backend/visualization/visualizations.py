"""Static visualization generator for Anime Analytics.

Generates 8 publication-quality charts using Matplotlib and Seaborn and saves
them to ``frontend/assets/charts/`` for reports and documentation.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


PALETTE = {
    "primary": "#2563EB",
    "secondary": "#7C3AED",
    "accent": "#F59E0B",
    "success": "#10B981",
    "danger": "#EF4444",
    "slate": "#334155",
    "muted": "#94A3B8",
}


def _configure_style() -> None:
    """Apply consistent clean styling across all generated figures."""
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update(
        {
            "figure.facecolor": "#FFFFFF",
            "axes.facecolor": "#F8FAFC",
            "axes.edgecolor": "#CBD5E1",
            "axes.titleweight": "bold",
            "axes.titlesize": 13,
            "axes.labelsize": 10.5,
            "xtick.labelsize": 9.5,
            "ytick.labelsize": 9.5,
            "font.sans-serif": ["DejaVu Sans", "Arial", "sans-serif"],
        }
    )


def generate_all_charts(
    df: pd.DataFrame,
    descriptive: dict[str, Any],
    statistical: dict[str, Any],
    output_dir: Path,
) -> list[str]:
    """Generate and save all analytical PNG charts.

    Returns:
        List of generated chart filenames.
    """
    _configure_style()
    output_dir.mkdir(parents=True, exist_ok=True)
    generated: list[str] = []

    scored = df[df["is_scored"]].copy()

    # 1. Score Distribution Histogram + KDE
    fig, ax = plt.subplots(figsize=(10, 5.5))
    sns.histplot(
        scored["score"], bins=40, kde=True, color=PALETTE["primary"], alpha=0.72, ax=ax
    )
    mean_val = scored["score"].mean()
    med_val = scored["score"].median()
    ax.axvline(mean_val, color=PALETTE["danger"], linestyle="--", linewidth=2, label=f"Mean: {mean_val:.2f}")
    ax.axvline(med_val, color=PALETTE["success"], linestyle="-.", linewidth=2, label=f"Median: {med_val:.2f}")
    ax.set_title("Distribution of Anime Scores (Deduplicated Catalog, n = {:,})".format(len(scored)))
    ax.set_xlabel("MyAnimeList Score (1–10)")
    ax.set_ylabel("Number of Anime Titles")
    ax.legend(frameon=True, facecolor="white")
    fig.tight_layout()
    p1 = output_dir / "01_score_distribution.png"
    fig.savefig(p1, dpi=150)
    plt.close(fig)
    generated.append(p1.name)

    # 2. Top 15 Genres: Supply Volume vs Average Score
    genre_df = pd.DataFrame(descriptive["genre_summary"]).head(15).sort_values("anime_count", ascending=True)
    fig, axes = plt.subplots(1, 2, figsize=(14, 6.5), sharey=True)
    axes[0].barh(genre_df["genre"], genre_df["anime_count"], color=PALETTE["primary"], alpha=0.88)
    axes[0].set_title("Top 15 Genres by Catalog Volume")
    axes[0].set_xlabel("Number of Titles")
    for idx, val in enumerate(genre_df["anime_count"]):
        axes[0].text(val + 60, idx, f"{val:,}", va="center", fontsize=8.5, color=PALETTE["slate"])

    colors_score = [
        PALETTE["success"] if s >= scored["score"].mean() else PALETTE["accent"]
        for s in genre_df["mean_score"]
    ]
    axes[1].barh(genre_df["genre"], genre_df["mean_score"], color=colors_score, alpha=0.9)
    axes[1].axvline(scored["score"].mean(), color=PALETTE["danger"], linestyle="--", linewidth=1.4, label="Catalog Mean")
    axes[1].set_title("Mean Score Across Top 15 Genres")
    axes[1].set_xlabel("Average Score")
    axes[1].set_xlim(5.0, 7.6)
    axes[1].legend(loc="lower right")
    for idx, val in enumerate(genre_df["mean_score"]):
        axes[1].text(val + 0.03, idx, f"{val:.2f}", va="center", fontsize=8.5, color=PALETTE["slate"])

    fig.suptitle("Genre Supply vs. Critical Quality Comparison", fontsize=14, fontweight="bold", y=0.99)
    fig.tight_layout()
    p2 = output_dir / "02_top_genres_supply_vs_quality.png"
    fig.savefig(p2, dpi=150)
    plt.close(fig)
    generated.append(p2.name)

    # 3. Popularity (Members) vs. Score Quadrants
    sample_plot = scored.sample(n=min(6000, len(scored)), random_state=42)
    quad_palette = {
        "Blockbuster": PALETTE["success"],
        "Hidden Gem": PALETTE["secondary"],
        "Mainstream Polarizer": PALETTE["accent"],
        "Long-Tail Niche": PALETTE["muted"],
    }
    fig, ax = plt.subplots(figsize=(10.5, 6.2))
    sns.scatterplot(
        data=sample_plot,
        x="members",
        y="score",
        hue="strategic_quadrant",
        palette=quad_palette,
        alpha=0.58,
        s=22,
        edgecolor=None,
        ax=ax,
    )
    ax.set_xscale("log")
    score_cut = scored["score"].quantile(0.75)
    mem_cut = scored["members"].quantile(0.75)
    ax.axhline(score_cut, color=PALETTE["slate"], linestyle="--", linewidth=1.2)
    ax.axvline(mem_cut, color=PALETTE["slate"], linestyle="--", linewidth=1.2)
    ax.set_title("Audience Size (Log Members) vs. Critical Score — Strategic Quadrants")
    ax.set_xlabel("Community Members (Log Scale)")
    ax.set_ylabel("Critical Score")
    ax.legend(title="Strategic Quadrant", frameon=True, facecolor="white", loc="lower right")
    fig.tight_layout()
    p3 = output_dir / "03_popularity_vs_score_quadrants.png"
    fig.savefig(p3, dpi=150)
    plt.close(fig)
    generated.append(p3.name)

    # 4. Episode Tier Performance
    ep_order = [
        "1 (Movie/Special)",
        "2-6 (OVA/Short)",
        "7-13 (1-Cour)",
        "14-26 (2-Cour)",
        "27-52 (Long)",
        "53+ (Mega-Series)",
    ]
    ep_df = scored[scored["episode_tier"].isin(ep_order)]
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.8))
    sns.boxplot(
        data=ep_df,
        x="episode_tier",
        y="score",
        order=ep_order,
        palette="viridis",
        hue="episode_tier",
        legend=False,
        ax=axes[0],
    )
    axes[0].set_title("Score Distribution by Episode Format")
    axes[0].set_xlabel("Episode Format Tier")
    axes[0].set_ylabel("Score")
    axes[0].tick_params(axis="x", rotation=22)

    ep_summary_df = pd.DataFrame(descriptive["episode_tier_summary"])
    ep_summary_df = ep_summary_df[ep_summary_df["episode_tier"].isin(ep_order)]
    axes[1].bar(
        ep_summary_df["episode_tier"],
        ep_summary_df["median_members"],
        color=PALETTE["secondary"],
        alpha=0.85,
    )
    axes[1].set_title("Median Community Members by Episode Format")
    axes[1].set_xlabel("Episode Format Tier")
    axes[1].set_ylabel("Median Members")
    axes[1].tick_params(axis="x", rotation=22)
    for idx, val in enumerate(ep_summary_df["median_members"]):
        axes[1].text(idx, val + 120, f"{int(val):,}", ha="center", fontsize=8.5)

    fig.tight_layout()
    p4 = output_dir / "04_episode_tier_performance.png"
    fig.savefig(p4, dpi=150)
    plt.close(fig)
    generated.append(p4.name)

    # 5. Historical Production Volume & Score Evolution (1965-2019)
    yr_df = pd.DataFrame(descriptive["yearly_trends"])
    yr_df = yr_df[(yr_df["year"] >= 1965) & (yr_df["year"] <= 2019)]
    fig, ax1 = plt.subplots(figsize=(11.5, 5.8))
    ax1.bar(yr_df["year"], yr_df["anime_count"], color="#93C5FD", label="Annual Releases")
    ax1.set_xlabel("Premiere Year")
    ax1.set_ylabel("Annual Anime Releases", color=PALETTE["primary"])
    ax1.tick_params(axis="y", labelcolor=PALETTE["primary"])

    ax2 = ax1.twinx()
    ax2.plot(
        yr_df["year"],
        yr_df["mean_score"],
        color=PALETTE["danger"],
        linewidth=2.3,
        marker="o",
        markersize=3.5,
        label="Mean Score",
    )
    ax2.set_ylabel("Mean Score", color=PALETTE["danger"])
    ax2.tick_params(axis="y", labelcolor=PALETTE["danger"])
    ax2.set_ylim(5.0, 7.6)
    ax1.set_title("Anime Industry Output & Quality Evolution (1965–2019)")
    fig.tight_layout()
    p5 = output_dir / "05_decade_industry_evolution.png"
    fig.savefig(p5, dpi=150)
    plt.close(fig)
    generated.append(p5.name)

    # 6. Spearman Correlation Heatmap
    corr_mat = pd.DataFrame(statistical["spearman_matrix"])
    fig, ax = plt.subplots(figsize=(9.5, 7.5))
    sns.heatmap(
        corr_mat,
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        center=0,
        square=True,
        linewidths=0.5,
        cbar_kws={"shrink": 0.8},
        ax=ax,
    )
    ax.set_title("Spearman Rank Correlation Matrix Across Core & Engineered Features")
    fig.tight_layout()
    p6 = output_dir / "06_correlation_heatmap.png"
    fig.savefig(p6, dpi=150)
    plt.close(fig)
    generated.append(p6.name)

    # 7. Seasonal Premiere Patterns
    season_df = pd.DataFrame(descriptive["season_summary"])
    season_df = season_df[season_df["season"] != "Unknown"]
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.2))
    axes[0].bar(
        season_df["season"],
        season_df["anime_count"],
        color=[PALETTE["primary"], PALETTE["success"], PALETTE["accent"], PALETTE["secondary"]],
        alpha=0.88,
    )
    axes[0].set_title("Premiere Volume by Broadcast Season")
    axes[0].set_ylabel("Number of Titles")
    for idx, val in enumerate(season_df["anime_count"]):
        axes[0].text(idx, val + 60, f"{val:,}", ha="center", fontsize=9)

    axes[1].bar(
        season_df["season"],
        season_df["median_members"],
        color=[PALETTE["primary"], PALETTE["success"], PALETTE["accent"], PALETTE["secondary"]],
        alpha=0.88,
    )
    axes[1].set_title("Median Community Members by Broadcast Season")
    axes[1].set_ylabel("Median Members")
    for idx, val in enumerate(season_df["median_members"]):
        axes[1].text(idx, val + 120, f"{int(val):,}", ha="center", fontsize=9)

    fig.tight_layout()
    p7 = output_dir / "07_seasonal_release_patterns.png"
    fig.savefig(p7, dpi=150)
    plt.close(fig)
    generated.append(p7.name)

    # 8. PCA 2D Projection of K-Means Anime Archetypes
    cluster_df = statistical["cluster_sample_df"].sample(
        n=min(5000, len(statistical["cluster_sample_df"])), random_state=42
    )
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.scatterplot(
        data=cluster_df,
        x="pca_1",
        y="pca_2",
        hue="cluster",
        palette="Set2",
        alpha=0.6,
        s=22,
        edgecolor=None,
        ax=ax,
    )
    ax.set_title(
        f"K-Means Anime Archetypes (k={statistical['clustering_results']['selected_k']}) — PCA 2D Projection"
    )
    ax.set_xlabel("Principal Component 1")
    ax.set_ylabel("Principal Component 2")
    ax.legend(title="Cluster Archetype", frameon=True, facecolor="white")
    fig.tight_layout()
    p8 = output_dir / "08_kmeans_anime_archetypes.png"
    fig.savefig(p8, dpi=150)
    plt.close(fig)
    generated.append(p8.name)

    return generated
