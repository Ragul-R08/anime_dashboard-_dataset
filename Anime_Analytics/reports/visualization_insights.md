# Visualization Insights Report — Anime Analytics

All eight static visualizations are generated in `frontend/assets/charts/` via `backend/visualization/visualizations.py` and mirrored interactively in `frontend/dashboard.html`.

## 1. Score Distribution (`01_score_distribution.png`)
- **Visual Pattern**: Unimodal, mildly left-skewed distribution (`skewness = -0.242`) centered around `mean = 6.35` and `median = 6.37`.
- **Insight**: Only the top 10% of titles exceed `7.57`, establishing `7.5+` as a rigorous quality bar for acquisition shortlisting.

## 2. Genre Supply vs. Critical Quality (`02_top_genres_supply_vs_quality.png`)
- **Visual Pattern**: **Comedy** (`5,640` titles) towers over every other category in volume, yet trails **Shounen** (`7.00`), **Romance** (`6.92`), **Drama** (`6.90`), and **Supernatural** (`6.89`) in average critical score.
- **Insight**: High catalog supply in **Music** and **Kids** pulls overall industry averages down, whereas narrative-heavy genres consistently outperform the `6.35` catalog mean.

## 3. Popularity vs. Score Quadrants (`03_popularity_vs_score_quadrants.png`)
- **Visual Pattern**: Positive diagonal cloud (`Spearman rho = 0.6817`) segmented by 75th-percentile lines (`score >= 7.04`, `members >= 11,600`).
- **Insight**: Highlights **1,317 Hidden Gems** in the upper-left quadrant (high quality, moderate visibility) alongside **2,697 Blockbusters** in the upper-right and **1,272 Mainstream Polarizers** in the lower-right.

## 4. Episode Format Performance (`04_episode_tier_performance.png`)
- **Visual Pattern**: Boxplot medians climb sharply from `1 (Movie/Special)` (`6.13`) and `2-6 (OVA/Short)` (`6.32`) to `7-13 (1-Cour)` (`6.75`) and `14-26 (2-Cour)` (`6.79`).
- **Insight**: `7-13 (1-Cour)` achieves the highest median community reach (`24,427.5` members), while `14-26 (2-Cour)` achieves the peak average rating (`6.81`).

## 5. Multi-Decade Industry Evolution (`05_decade_industry_evolution.png`)
- **Visual Pattern**: Exponential release growth from the 1980s (`1,254` titles) and 1990s (`2,057`) through the 2000s (`4,049`) and 2010s (`7,433`), paired with rising mean scores (`5.58` in 1960s to `6.44` in 2000s and `6.41` in 2010s).
- **Insight**: Despite massive volume expansion in the 2010s streaming era, average quality stabilized rather than collapsing, while median community size surged (`3,527` members vs `599` in the 1980s).

## 6. Spearman Correlation Matrix (`06_correlation_heatmap.png`)
- **Visual Pattern**: Strong monotonic alignment between `score` and `ranked` (`-0.83`), `log_members` (`+0.68`), `genre_count` (`+0.46`), and `synopsis_word_count` (`+0.35`).
- **Insight**: Multi-genre breadth and richer premise descriptions (`synopsis_word_count`) meaningfully co-occur with higher audience ratings.

## 7. Seasonal Broadcast Cadence (`07_seasonal_release_patterns.png`)
- **Visual Pattern**: **Fall** (`3,880`) and **Spring** (`3,598`) edge out **Summer** (`3,473`) and **Winter** (`3,319`) in premiere volume and median community reach (`2,864.5` in Fall).
- **Insight**: Quality remains stable across all four seasons (`6.40–6.44`), showing premiere slot timing affects marketing volume more than intrinsic critical reception.

## 8. K-Means Anime Archetypes (`08_kmeans_anime_archetypes.png`)
- **Visual Pattern**: 2D PCA projection (`77.29%` variance explained) cleanly separates 4 structural clusters across volume, episode scale, and genre breadth.
- **Insight**: Cluster 1 (`20.31%` of scored catalog) represents **High-Craft Mainstream Flagships** (`mean score 7.37`, `median 54,792` members, `4.84` genres), sharply differentiated from Cluster 0 (`35.45%`, low-visibility shorts averaging `5.50`).
