# Final Project Report — Anime Analytics

## 1. Project Overview
**Anime Analytics** delivers a complete, reproducible end-to-end data engineering, statistical analysis, machine learning, and interactive business intelligence solution using the MyAnimeList catalog dataset (`anime.csv`). Acting across Data Analyst, Python Developer, Business Analyst, and Frontend Engineer roles, the project transforms raw scraping records into strategic recommendations and an interactive browser-based dashboard.

## 2. End-to-End Methodology
1. **Business Alignment (`business/`)**: Defined 5 business objectives, 5 core problems, 12 analytical questions, and formal scope boundaries.
2. **Data Cleaning & Normalization (`backend/preprocessing/`)**:
   - Deduplicated `19,311` raw records into `16,216` unique `uid` records using deterministic completeness + `members` sorting (`3,095` duplicate rows removed, including `304` conflicting snapshot rows).
   - Parsed heterogeneous `aired` dates (`1917–2021`) into structured years, decades, broadcast seasons, and durations.
   - Exploded `43` multi-label genres into a tidy relational dataset and engineered Bayesian `weighted_score`, `episode_tier`, `score_tier`, `strategic_quadrant`, `rank_divergence`, and `synopsis_word_count`.
3. **Multi-Layer Analytics (`backend/analysis/`)**:
   - **Descriptive**: Catalog KPIs, non-normal distribution profiles, genre benchmarks, co-occurrence pairs, decade/season/format breakdowns, and bias-corrected leaderboards.
   - **Diagnostic**: Quadrant segmentation (`2,697` Blockbusters, `1,317` Hidden Gems, `1,272` Mainstream Polarizers, `10,589` Long-Tail Niche, `341` Unscored), missing `ranked` root-cause audit (`100%` of `Hentai` titles unranked), and rank-divergence outlier detection.
   - **Statistical & ML**:
     - Spearman rank correlations identifying `ranked` ($\rho=-0.8278$), `log_members` ($\rho=0.6817$), `genre_count` ($\rho=0.4635$), and `synopsis_word_count` ($\rho=0.3515$) as strongest correlates of `score`.
     - Kruskal-Wallis & Mann-Whitney U tests confirming statistically significant rating differences across episode formats ($p=1.04 \times 10^{-268}$), decades ($p=1.10 \times 10^{-128}$), and multi-genre complexity ($p<10^{-300}$), while broadcast season differences are non-significant ($p=0.328$).
     - Train/test-split (`12,384` / `3,097`) regression predicting `score`: Random Forest achieved `RMSE = 0.6241, R² = 0.5869` vs Ridge (`RMSE = 0.6756, R² = 0.5158`) and Naive Baseline (`RMSE = 0.9710, R² = 0.0000`).
     - Silhouette-evaluated K-Means clustering (`k=4`, silhouette `0.2897`, PCA 2D variance `77.29%`) uncovering four distinct industry archetypes.
4. **Visualization & Interactive Frontend (`frontend/`)**:
   - Generated 8 publication-grade Matplotlib/Seaborn charts (`frontend/assets/charts/`).
   - Built `index.html` (Executive Overview & Chart Gallery) and `dashboard.html` (real-time multi-filter BI dashboard with 6 synchronized Chart.js visuals, statistical summary cards, CSV export, and a paginated 16,216-title Catalog Explorer with detail modals).

## 3. Conclusion
Empirical evaluation confirms that anime critical reception and audience reach are strongly structured by **format commitment (`1-cour` / `2-cour` superiority)**, **cross-genre narrative depth (`3+` genres)**, and **discoverability gaps (`1,317` Hidden Gems)**. By combining Bayesian weighted scoring, quadrant segmentation, and an interactive BI explorer, stakeholders gain a repeatable decision framework for licensing, greenlighting, and catalog curation.
