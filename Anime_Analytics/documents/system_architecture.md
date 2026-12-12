# System Architecture — Anime Analytics

## 1. Architectural Overview
**Anime Analytics** follows a decoupled **Batch ETL + Static Analytics Bundle** architecture. Heavy Python data engineering, statistical hypothesis testing, and machine learning run offline in a reproducible Python pipeline, emitting self-contained CSV, PNG, JSON, and JS artifacts consumed by a lightweight, client-side web application.

```mermaid
flowchart TB
    subgraph DataLayer["Data & Storage Layer"]
        RAW["backend/data/anime.csv"]
        PROC["Cleaned & Engineered CSVs"]
        RES["analysis_results.json"]
    end

    subgraph BackendLayer["Python Analytics Engine (backend/)"]
        PRE["preprocessing/<br/>cleaning · transformation · features"]
        ANA["analysis/<br/>descriptive · diagnostic · statistical"]
        VIZ["visualization/<br/>visualizations.py (Matplotlib/Seaborn)"]
        ORCH["main.py Orchestrator"]
    end

    subgraph PresentationLayer["Frontend Presentation (frontend/)"]
        HOME["index.html<br/>Executive Overview & Chart Gallery"]
        DASH["dashboard.html + js/dashboard.js<br/>Interactive Filters, Chart.js & Explorer"]
        ASSETS["assets/charts/*.png & dashboard_data.json"]
    end

    RAW --> PRE --> PROC
    PROC --> ANA --> RES
    PROC --> VIZ --> ASSETS
    ANA --> VIZ
    ORCH --> PRE
    ORCH --> ANA
    ORCH --> VIZ
    ORCH --> ASSETS
    ASSETS --> HOME
    ASSETS --> DASH
```

## 2. Design Principles
- **Separation of Concerns**: Preprocessing, analysis, visualization, and orchestration live in independent Python packages with single-responsibility functions.
- **Zero Data Leakage**: Supervised regression strictly isolates train/test partitions prior to feature scaling (`StandardScaler`).
- **Deterministic Reproducibility**: Fixed `random_state=42` seeds across sampling, train/test splits, K-Means initialization, and PCA projections; deterministic `mergesort` tie-breaking during `uid` deduplication.
- **Zero-Backend Frontend Portability**: Pre-computed JSON/JS payloads allow `index.html` and `dashboard.html` to run instantaneously in any modern browser without requiring a live Flask/FastAPI server, while still supporting standard HTTP static serving.
