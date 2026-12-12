# Project Scope — Anime Analytics

## 1. Project Overview & Dataset Scope
- **Project Name**: Anime Analytics
- **Primary Dataset**: `datasets/animes.csv` (stored in project as `backend/data/anime.csv`)
- **Dataset Dimensions**: `19,311` raw rows across `12` columns (`uid`, `title`, `synopsis`, `genre`, `aired`, `episodes`, `members`, `popularity`, `ranked`, `score`, `img_url`, `link`), representing `16,216` unique `uid` titles spanning `1917–2021`.
- **Target Audience**: Content acquisition managers, studio strategists, streaming product/recommendation leads, and data/BI stakeholders.

## 2. In-Scope Activities (Milestone Breakdown)
1. **Milestone 1 — Business Requirements & Analysis (`business/`)**:
   - Industry domain analysis, business objectives, problem statements, stakeholder mapping, scope definition, and 18 column-mapped business questions across 6 categories.
2. **Milestone 2 — Backend Data Preprocessing (`backend/preprocessing/`)**:
   - Non-destructive ingestion of raw CSV, `uid` deduplication, missing-value auditing and flag creation, encoding/whitespace cleanup, type conversion, `aired` date parsing, multi-label `genre` normalization, feature engineering, and data quality reporting.
3. **Milestone 3 — Backend Data Analysis (`backend/analysis/` & `backend/notebooks/`)**:
   - Descriptive, exploratory, diagnostic, and statistical analysis covering all 6 business question categories (central tendency, dispersion, correlations, hypothesis testing, regression benchmarking, and clustering).
4. **Milestone 4 — Frontend Interactive Dashboard (`frontend/`)**:
   - Responsive HTML5/CSS3/JS landing page (`index.html`) and interactive BI dashboard (`dashboard.html`) powered by Chart.js and dynamically connected to processed backend JSON/JS outputs.
5. **Milestone 5 — Technical Documentation (`documents/`)**:
   - Functional requirements, system architecture, function-level specifications, data connectivity, data flow, and backend/frontend documentation.
6. **Milestone 6 — Reports & Business Insights (`reports/`)**:
   - Data Cleaning, EDA, Data Visualization, Business Insights, and Final Project reports grounded strictly in actual dataset outputs.

## 3. Out-of-Scope Boundaries
- Real-time web scraping, API polling, or live synchronization with MyAnimeList.net.
- User-level watch-history collaborative filtering (the dataset provides catalog-level aggregates without individual user IDs).
- Cloud infrastructure provisioning, user authentication/IAM, or external RDBMS hosting.
- Fabricated or assumed values: missing metrics (`score`, `ranked`, `episodes`) will never be invented; only auditable flags or non-inventive standard labels are used.

## 4. Constraints, Assumptions & Risks
| Item | Description | Mitigation |
|---|---|---|
| **Snapshot Duplicates** | Raw file contains repeated/drifted `uid` scrapes | Deduplicate deterministically keeping highest `members` & completeness |
| **Skewed Metrics** | `members` and `episodes` are heavily right-skewed | Report medians/IQRs, log transforms, and non-parametric tests (Spearman, Kruskal-Wallis, Mann-Whitney U) |
| **Structural Nulls** | `ranked` is null for restricted (`Hentai`) and unscored entries | Preserve records with `is_ranked` / `is_scored` flags and analyze separately |
| **Offline Portability** | Opening `dashboard.html` via `file://` can block `fetch()` CORS | Export both `dashboard_data.json` and `dashboard_data.js` from the backend pipeline |
