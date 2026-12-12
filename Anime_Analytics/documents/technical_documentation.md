# Technical Documentation — Anime Analytics

## 1. Technology Stack
- **Runtime**: Python 3.15 (`D:\project 1\venv`)
- **Data Processing**: `pandas 3.1.2`, `numpy 2.5.5`, `python-dateutil 4.0.0`
- **Statistics & Machine Learning**: `scipy 1.18.1` (`scipy.stats`), pure `numpy` Ridge/CART Random Forest regression, K-Means++ clustering, and SVD 2D PCA
- **Visualization (Static)**: `matplotlib 3.11.2`, `seaborn 0.13.2`
- **Notebooks**: `nbformat 5.11.1` (Jupyter `.ipynb`)
- **Frontend**: Vanilla HTML5, CSS3 (Grid/Flexbox, responsive dark slate theme), ES6+ JavaScript, `Chart.js 4.x` (CDN with graceful fallback)

## 2. Module Reference
### `backend/preprocessing/data_cleaning.py`
- `resolve_raw_dataset_path(base_dir)`: Resolves `backend/data/anime.csv` (or fallback paths).
- `clean_anime_data(input_path, output_csv, audit_json)`: Performs whitespace cleanup, numeric coercion, completeness-aware `uid` deduplication (sorting by `uid ASC`, `members DESC`, `_non_null_score DESC`), genre list parsing via `ast.literal_eval`, domain invariant validation, and missingness indicator creation.

### `backend/preprocessing/data_transformation.py`
- `transform_anime_data(cleaned_df, exploded_genres_csv)`: Uses regex `DATE_PART_PATTERN` to split and parse `aired` intervals (`start_year`, `start_month`, `start_date`, `end_year`, `end_date`, `airing_duration_days`, `is_ongoing`, `start_season`, `decade`), computes `log_members`, `log_episodes`, `popularity_percentile`, `score_percentile`, and exports tidy `anime_genres_exploded.csv`.

### `backend/preprocessing/feature_engineering.py`
- `engineer_anime_features(transformed_df, output_csv)`: Adds `episode_tier`, `score_tier`, `popularity_tier`, `primary_genre`, `is_hentai`, `is_multi_genre`, `synopsis_char_count`, `synopsis_word_count`, Bayesian `weighted_score`, `strategic_quadrant`, `rank_divergence`, and `quality_to_hype_ratio`.

### `backend/analysis/descriptive_analysis.py`
- `run_descriptive_analysis(df, exploded_df)`: Computes KPI cards, numeric summary statistics (mean, std, quantiles, skewness, kurtosis), genre benchmarks, 2-genre co-occurrence pairs (`count >= 30`), decade/yearly series, episode/season aggregations, and top-20 leaderboards.

### `backend/analysis/diagnostic_analysis.py`
- `run_diagnostic_analysis(df, exploded_df)`: Audits `strategic_quadrant` segments, decomposes null `ranked` values (`Hentai` vs unscored vs other), identifies largest positive/negative `rank_divergence` outliers, and compares historical eras.

### `backend/analysis/statistical_analysis.py`
- `run_statistical_analysis(df)`: Executes D'Agostino-Pearson normality tests, Pearson & Spearman correlations, Kruskal-Wallis & Mann-Whitney U tests, 80/20 train-test split Ridge & Random Forest regressors (scaling fit strictly on training data), and silhouette-evaluated K-Means clustering projected via 2D PCA.

### `backend/visualization/visualizations.py`
- `generate_all_charts(df, descriptive, statistical, output_dir)`: Generates 8 PNG charts in `frontend/assets/charts/`.

### `backend/main.py`
- `run_pipeline()`: End-to-end execution entrypoint exporting CSVs, JSON analysis outputs, PNG charts, `frontend/assets/dashboard_data.json`, and `frontend/js/dashboard_data.js`.

## 3. Execution Instructions
```powershell
& "D:\project 1\venv\Scripts\python.exe" "d:\project 1\Anime_Analytics\backend\main.py"
```
