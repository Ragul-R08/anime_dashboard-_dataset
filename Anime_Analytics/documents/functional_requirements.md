# Functional Requirements Document (FRD) — Anime Analytics

## 1. Purpose
This document specifies the functional capabilities required across the Anime Analytics backend pipeline, analytical modules, and interactive frontend dashboard.

## 2. Backend Functional Requirements
| Req ID | Module | Requirement Description | Acceptance Criteria |
|---|---|---|---|
| **FR-BE-01** | `data_cleaning.py` | Load raw `anime.csv`, normalize text whitespace, enforce numeric schemas, and deduplicate by `uid` | Reduces 19,311 raw rows to 16,216 unique `uid` records retaining highest-`members` snapshots; emits `cleaning_audit.json` |
| **FR-BE-02** | `data_cleaning.py` | Preserve incomplete records with explicit missingness flags | Generates `is_scored`, `is_ranked`, `has_episodes`, `has_synopsis`, `has_img_url`, `aired_available` boolean flags |
| **FR-BE-03** | `data_transformation.py` | Parse heterogeneous `aired` strings into temporal features | Extracts `start_year`, `start_month`, `start_date`, `end_year`, `end_date`, `decade`, `start_season`, `is_ongoing`, `airing_duration_days` |
| **FR-BE-04** | `data_transformation.py` | Explode multi-label `genre` arrays for genre-level analysis | Produces tidy `anime_genres_exploded.csv` across all 43 distinct genres + `Unknown` |
| **FR-BE-05** | `feature_engineering.py` | Engineer domain tiers, Bayesian weighted score, and strategic quadrants | Computes `episode_tier`, `score_tier`, `popularity_tier`, `weighted_score`, `strategic_quadrant`, `rank_divergence` |
| **FR-BE-06** | `descriptive_analysis.py` | Generate catalog KPIs, distributions, genre benchmarks, and leaderboards | Computes summaries across genres, pairs, decades, years, episode tiers, and broadcast seasons |
| **FR-BE-07** | `diagnostic_analysis.py` | Diagnose popularity/quality divergence and missing `ranked` mechanisms | Quantifies quadrant counts, unranked genre composition, cult classics vs. overhyped outliers |
| **FR-BE-08** | `statistical_analysis.py` | Execute hypothesis tests, correlations, regression, and clustering | Runs D'Agostino normality, Spearman/Pearson correlations, Kruskal-Wallis, Mann-Whitney U, Ridge/RF regression, and K-Means |
| **FR-BE-09** | `visualizations.py` | Render 8 high-resolution analytical charts | Outputs 8 PNG figures to `frontend/assets/charts/` |
| **FR-BE-10** | `main.py` | Export frontend data bundle | Writes `frontend/assets/dashboard_data.json` and `frontend/js/dashboard_data.js` |

## 3. Frontend Functional Requirements
| Req ID | View / Component | Requirement Description | Acceptance Criteria |
|---|---|---|---|
| **FR-FE-01** | `index.html` | Executive project landing page & architecture overview | Displays dataset KPIs, analytical pillars, static chart gallery, and direct launch link to `dashboard.html` |
| **FR-FE-02** | `dashboard.html` | Global interactive filter bar | Filters live across Genre, Decade, Episode Tier, Strategic Quadrant, Minimum Score slider, and Title Search |
| **FR-FE-03** | `dashboard.html` | Dynamic KPI ribbon | Updates Total Filtered Titles, Mean Score, Median Members, Hidden Gems Count, and Top Genre dynamically |
| **FR-FE-04** | `dashboard.js` | Interactive Chart.js visualizations | Renders 6 synchronized charts (Score Distribution, Top Genres, Quadrant Scatter, Episode Tier Performance, Era Trend, Seasonal Cadence) |
| **FR-FE-05** | `dashboard.js` | Sortable Catalog Explorer & Detail Modal | Paginated, sortable table with modal preview showing synopsis, metadata, scores, and MyAnimeList link |
