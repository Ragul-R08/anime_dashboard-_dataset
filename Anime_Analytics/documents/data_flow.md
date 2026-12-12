# Data Flow Documentation — Anime Analytics

## 1. End-to-End Pipeline Flow
```mermaid
flowchart LR
    RAW["Raw CSV<br/>anime.csv (19,311 rows)"] --> CLEAN["1. Data Cleaning<br/>Deduplicate UID & Flags"]
    CLEAN --> CLEAN_OUT["cleaned_anime.csv<br/>(16,216 unique rows)"]
    CLEAN_OUT --> TRANS["2. Data Transformation<br/>Parse aired & Explode Genres"]
    TRANS --> EXP_OUT["anime_genres_exploded.csv"]
    TRANS --> FEAT["3. Feature Engineering<br/>Tiers, Weighted Score, Quadrants"]
    FEAT --> ENG_OUT["engineered_anime.csv"]
    ENG_OUT --> ANALYTICS["4. Multi-Layer Analytics<br/>Descriptive, Diagnostic, Statistical"]
    EXP_OUT --> ANALYTICS
    ANALYTICS --> JSON_RES["analysis_results.json"]
    ENG_OUT --> VIZ["5. Static Visualization<br/>8 Matplotlib/Seaborn PNGs"]
    ANALYTICS --> VIZ
    ANALYTICS --> EXPORT["6. Frontend Payload Export<br/>dashboard_data.json & dashboard_data.js"]
    ENG_OUT --> EXPORT
    EXPORT --> UI["Interactive Web Dashboard<br/>index.html & dashboard.html"]
```

## 2. Stage-by-Stage Transformations
1. **Ingestion & Deduplication**:
   - Reads 19,311 raw records.
   - Resolves 3,095 duplicate `uid` records by sorting `members` descending and record completeness descending, keeping the freshest snapshot (16,216 unique titles).
2. **Temporal & Genre Normalization**:
   - Splits `aired` on `" to "` and extracts ISO dates, `start_year`, `decade`, `start_season`, `is_ongoing`, and `airing_duration_days`.
   - Expands stringified `genre` lists into an exploded relational table for unbiased multi-label genre aggregation.
3. **Feature Enrichment**:
   - Maps continuous variables into interpretable business tiers (`episode_tier`, `score_tier`, `popularity_tier`) and computes Bayesian `weighted_score`, `strategic_quadrant`, and `rank_divergence`.
4. **Statistical & ML Scoring**:
   - Splits scored data 80/20 before standardizing features for Ridge and Random Forest regression; fits K-Means + 2D PCA on standardized behavioral metrics.
5. **Presentation Delivery**:
   - Renders 8 PNG charts into `frontend/assets/charts/` and bundles KPIs, aggregates, and the 16,216-title searchable catalog into `dashboard_data.js` / `dashboard_data.json`.
