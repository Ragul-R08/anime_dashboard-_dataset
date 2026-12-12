# Business Requirements Document (BRD) — Anime Analytics

## 1. Anime Industry Domain Understanding
The global anime industry operates through a **production committee** and **multi-window licensing** model spanning broadcast television, theatrical films, Original Video Animations (OVAs), and global Over-The-Top (OTT) streaming platforms:
- **Broadcast Cour Economics**: Television anime is typically commissioned in 12–13 episode blocks (**1-cour**, one broadcast quarter) or 24–26 episode blocks (**2-cour**, two quarters). Upfront episode commitments carry major financial risk if audience retention drops mid-season.
- **Seasonal Premiere Cadence**: Releases cluster around four annual television seasons—**Winter** (Jan–Mar), **Spring** (Apr–Jun), **Summer** (Jul–Sep), and **Fall** (Oct–Dec)—creating fierce competition for viewer attention during peak premiere windows.
- **Discovery & Long-Tail Catalog Value**: Streaming platforms compete both on flagship blockbusters and on deep catalog libraries. High-quality, lower-visibility titles ("Hidden Gems") often deliver superior retention-per-licensing-dollar compared to expensive over-hyped properties.
- **Community Rating vs. Popularity Dynamics**: On platforms like MyAnimeList, **popularity rank** reflects total community watchlist size (`members`), whereas **score rank** (`ranked` / `score`) reflects critical satisfaction. Divergence between these two signals reveals overhyped disappointments versus under-marketed sleeper hits.

## 2. Business Objectives
| ID | Objective | Target Business Outcome | Success Metric |
|---|---|---|---|
| **BO-1** | **Catalog Performance Benchmarking** | Establish clear quality and reach baselines across all unique anime titles | Deduplicated catalog KPIs (`score`, `weighted_score`, `members`, `ranked`) |
| **BO-2** | **Genre & Hybrid Content Strategy** | Identify over-saturated genres vs. high-rated, high-engagement genre pairings | Genre supply share (%), mean/median `score`, and pair uplift |
| **BO-3** | **Audience Engagement & Discovery Optimization** | Separate mainstream hype from sustained critical acclaim to surface undervalued titles | Strategic quadrant segmentation (`Blockbuster`, `Hidden Gem`, `Mainstream Polarizer`, `Long-Tail Niche`) |
| **BO-4** | **Format & Release Planning** | Quantify ROI across episode-count formats and multi-decade/seasonal release trends | Format-tier performance & time-series volume/quality benchmarks |
| **BO-5** | **Self-Service Executive Decision Support** | Deliver an interactive BI dashboard for non-technical stakeholders | Filterable HTML5/CSS3/JS dashboard powered by processed backend data |

## 3. Stakeholders
| Stakeholder Group | Role in Organization | Primary Pain Point | Analytical Need |
|---|---|---|---|
| **Content Acquisition Managers** | License existing & upcoming anime catalogs | Overpaying for high-hype, low-satisfaction titles | Hidden-gem shortlists, Bayesian weighted scores, rank-divergence flags |
| **Studio & Production Strategists** | Greenlight new series, movies, and OVAs | Uncertainty over episode-length ROI and genre mix | Episode-tier score/reach benchmarks & multi-genre synergy metrics |
| **Platform Product & Curation Leads** | Design homepages, shelves, and recommendation rails | Cold-start & discovery bias toward mainstream franchises | Quadrant classifications, genre clusters, and metadata richness signals |
| **Marketing & Growth Teams** | Plan seasonal campaigns and trailer pushes | Crowded seasonal premieres & audience mismatch | Seasonal volume vs. community traction & synopsis engagement insights |
| **Data & BI Analysts** | Maintain pipelines, models, and governance | Raw scraping duplicates & inconsistent date/genre strings | Auditable Python ETL, clean CSVs, statistical test outputs, and docs |

## 4. Business Requirements
| Req ID | Requirement | Dataset Columns Involved | Expected Outcome |
|---|---|---|---|
| **BR-01** | **Deterministic Catalog Deduplication** | `uid`, `members`, `ranked`, `score` | Eliminate duplicate scraping rows while retaining the latest, most complete record per unique `uid`. |
| **BR-02** | **Missingness Transparency** | `synopsis`, `episodes`, `ranked`, `score`, `img_url`, `aired` | Preserve valid titles with explicit missingness flags instead of distorting metrics via silent row drops or fabricated values. |
| **BR-03** | **Multi-Label Genre Normalization** | `genre`, `uid`, `score`, `members` | Parse stringified genre lists into clean arrays and an exploded genre table for unbiased multi-label aggregation. |
| **BR-04** | **Temporal Standardization** | `aired` | Extract premiere year, decade, broadcast season (`Winter`/`Spring`/`Summer`/`Fall`), ongoing status, and airing duration. |
| **BR-05** | **Bias-Corrected Ranking & Segmentation** | `score`, `members`, `popularity`, `ranked`, `episodes` | Compute Bayesian weighted scores, episode format tiers, and popularity-vs-quality quadrants. |
| **BR-06** | **Interactive BI & Visual Reporting** | All 12 columns + engineered features | Serve processed data cleanly to an interactive frontend dashboard (`index.html` & `dashboard.html`) without hardcoded results. |

## 5. Core Key Performance Indicators (KPIs)
- **Catalog Scale**: Total unique titles (`uid` count), scored title coverage (`%`), ranked title coverage (`%`), cumulative community `members`.
- **Quality & Satisfaction**: Mean & median `score`, 75th/90th percentile thresholds, Bayesian `weighted_score`.
- **Engagement & Visibility**: Mean & median `members`, `popularity` rank distribution, `rank_divergence` (`popularity - ranked`).
- **Strategic Portfolio Mix**: Share of catalog across **Blockbusters**, **Hidden Gems**, **Mainstream Polarizers**, and **Long-Tail Niche** segments.
