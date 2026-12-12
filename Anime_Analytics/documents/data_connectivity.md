# Data Connectivity Specification — Anime Analytics

## 1. Source Data Connection
- **Primary Source**: Local flat-file CSV (`Anime_Analytics/backend/data/anime.csv`), mirrored from `datasets/animes.csv`.
- **Encoding & Format**: UTF-8 CSV with RFC-4180 multiline quoted fields (specifically `synopsis` descriptions containing embedded newlines and quotes).
- **Path Resolution**: `resolve_raw_dataset_path()` in `backend/preprocessing/data_cleaning.py` automatically searches:
  1. `Anime_Analytics/backend/data/anime.csv`
  2. `Anime_Analytics/backend/data/animes.csv`
  3. `datasets/animes.csv`
  4. `datasets/anime.csv`

## 2. Intermediate & Analytical Data Stores
| Artifact | Location | Format | Consumer |
|---|---|---|---|
| Cleaned Master Table | `backend/data/cleaned_anime.csv` | UTF-8 CSV | `data_transformation.py`, Notebooks |
| Cleaning Audit Log | `backend/data/cleaning_audit.json` | JSON | `main.py`, Reports, Dashboard |
| Genre-Exploded Table | `backend/data/anime_genres_exploded.csv` | UTF-8 CSV | `descriptive_analysis.py`, `diagnostic_analysis.py` |
| Engineered Feature Table | `backend/data/engineered_anime.csv` | UTF-8 CSV | All Analysis & Visualization Modules, Notebooks |
| Analytical Results | `backend/data/analysis_results.json` | JSON | Reports & QA Verification |

## 3. Frontend Data Connectivity Strategy (Zero-Server Dual Mode)
To support both **static HTTP hosting** and **direct local file opening (`file://`)** without browser CORS restrictions:
1. **Primary Offline Bridge**: `backend/main.py` serializes the complete dashboard payload into `frontend/js/dashboard_data.js` (`window.ANIME_DASHBOARD_DATA = {...};`), loaded synchronously via `<script>` in `index.html` and `dashboard.html`.
2. **HTTP JSON Endpoint**: `backend/main.py` also writes `frontend/assets/dashboard_data.json` so external tools or HTTP-hosted fetch clients can retrieve the payload asynchronously via `fetch('assets/dashboard_data.json')`.
