# Anime Analytics — Complete Data Analysis & Interactive Dashboard

End-to-end data engineering, statistical analysis, machine learning segmentation, and interactive BI dashboard built on the MyAnimeList anime catalog dataset (`19,311` raw records deduplicated to `16,216` unique titles across `43` genres).

## Project Structure

```text
Anime_Analytics/
├── business/                      # BRD, problem statements, 12 business questions, scope
├── backend/
│   ├── data/                      # Raw anime.csv, cleaned/engineered CSVs, JSON audits
│   ├── notebooks/                 # Narrative EDA & modeling Jupyter notebook
│   ├── preprocessing/             # Cleaning, temporal/genre transformation, feature engineering
│   ├── analysis/                  # Descriptive, diagnostic, and statistical/ML modules
│   ├── visualization/             # 8 Matplotlib/Seaborn static chart generators
│   └── main.py                    # End-to-end pipeline orchestrator
├── frontend/
│   ├── index.html                 # Executive overview & static chart gallery
│   ├── dashboard.html             # Interactive Chart.js BI dashboard & 16,216-title explorer
│   ├── css/style.css              # Responsive midnight-slate dashboard styling
│   ├── js/dashboard.js            # Live filtering, KPI updates, Chart.js & CSV export
│   └── assets/                    # Exported dashboard_data.json & 8 PNG charts
├── documents/                     # FRD, technical docs, data connectivity, data flow, architecture
├── reports/                       # Data cleaning, EDA, visualization, business & final reports
├── requirements.txt
└── README.md
```

## Quick Start

### 1. Run the Python Analytics Pipeline
Using the workspace virtual environment (`D:\project 1\venv`):
```powershell
& "D:\project 1\venv\Scripts\python.exe" "d:\project 1\Anime_Analytics\backend\main.py"
```
This regenerates:
- `backend/data/cleaned_anime.csv`, `anime_genres_exploded.csv`, `engineered_anime.csv`
- `backend/data/cleaning_audit.json` & `analysis_results.json`
- 8 high-resolution PNG charts in `frontend/assets/charts/`
- `frontend/assets/dashboard_data.json` & `frontend/js/dashboard_data.js`

### 2. Open the Interactive Dashboard
- Open `frontend/index.html` for the **Executive Overview & Visual Gallery**, or
- Open `frontend/dashboard.html` directly in any modern browser for the **Interactive BI Dashboard** (works offline via `file://` or over any static HTTP server).

## Key Findings at a Glance
- **Catalog Scale**: `16,216` unique titles (`1917–2021`), `447.4M` cumulative community memberships, mean score `6.35` (`median 6.37`).
- **Hidden Gems**: `1,317` titles (`8.12%`) combine top-quartile scores (`>= 7.04`) with below-top-quartile visibility (`< 11,600` members).
- **Format Sweet Spot**: `14–26` episode (`2-Cour`) series earn the highest mean score (`6.81`), while `7–13` episode (`1-Cour`) series capture the highest median members (`24,427.5`).
- **Multi-Genre Uplift**: Titles spanning `3+` genres achieve a `6.76` median score vs. `5.94` for `1–2` genres (Mann-Whitney $U$ $p < 10^{-300}$).
- **Predictive Modeling**: Random Forest predicts `score` with `RMSE = 0.624` (`R² = 0.587`) vs. Naive Baseline (`RMSE = 0.971`).
