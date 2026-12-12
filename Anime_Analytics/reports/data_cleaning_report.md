# Data Cleaning Report — Anime Analytics

## 1. Executive Audit Summary
Raw ingestion of `anime.csv` (`datasets/animes.csv`) uncovered substantial duplicate scraping records, multi-snapshot metric drift, heterogeneous date formatting, and structural missingness across ranking and episode fields. All anomalies were resolved deterministically in `backend/preprocessing/data_cleaning.py` and `data_transformation.py` without discarding valid catalog entries.

| Audit Metric | Raw Dataset | Cleaned Dataset | Action Taken |
|---|---|---|---|
| **Total Rows** | 19,311 | 16,216 | Removed 3,095 duplicate `uid` records |
| **Exact Duplicate Rows** | 2,943 | 0 | Eliminated during `uid` deduplication |
| **Conflicting Snapshot Rows** | 304 | 0 | Retained highest-`members`, highest-completeness record |
| **Empty Genre Lists (`[]`)** | 82 raw / 75 unique | 0 unparsed | Normalized to `["Unknown"]` (`genre_count = 0`) |
| **Non-Positive Domain Values** | 0 | 0 | Verified `episodes`, `score`, `members`, `popularity`, `ranked` > 0 |

## 2. Duplicate Snapshot Diagnosis
- **Finding**: 152 unique titles (304 conflicting rows) appeared across multiple scraping waves where community `members` grew slightly (e.g., *Texhnolyze* `uid=26`: `154,089` vs `154,140` members) and `ranked` shifted by 1–2 spots.
- **Resolution**: Deterministic sorting by `(uid ASC, members DESC, non_null_count DESC)` using stable `mergesort` before `drop_duplicates(subset=["uid"], keep="first")` guarantees every record reflects its freshest, most complete snapshot.

## 3. Missingness Profile & Handling Strategy
| Column | Raw Nulls | Post-Dedup Nulls | Handling Strategy |
|---|---|---|---|
| `uid`, `title`, `genre`, `aired`, `members`, `popularity`, `link` | 0 | 0 | Verified non-null invariants |
| `synopsis` | 975 | 763 (before fill) -> 0 | Flagged via `has_synopsis`; filled with `"Synopsis not available."` |
| `episodes` | 706 | 492 | Retained as `NaN` + flagged via `has_episodes`; categorized as `"Unknown"` in `episode_tier` |
| `ranked` | 3,212 | 1,663 | Retained as `NaN` + flagged via `is_ranked` (diagnosed: 1,294 carry `Hentai`, 341 are unscored) |
| `score` | 579 | 341 | Retained as `NaN` + flagged via `is_scored` (excluded only from score-based averages) |
| `img_url` | 180 | 165 | Retained as `NaN` + flagged via `has_img_url` |

## 4. Temporal & Genre Normalization
- **Aired Parsing**: Heterogenous strings (`"Oct 4, 2015 to Mar 27, 2016"`, `"Jan 6, 2017"`, `"Jun 28, 2019 to ?"`, `"2005"`, `"Not available"`) were parsed via regex into `start_year` (`15,943` valid, `1917–2021`), `start_month`, `start_season`, `decade`, `is_ongoing`, and `airing_duration_days`.
- **Genre Explosion**: Stringified Python arrays across 43 distinct genres were parsed via `ast.literal_eval` and exploded into `backend/data/anime_genres_exploded.csv` for unbiased multi-label genre aggregation.
