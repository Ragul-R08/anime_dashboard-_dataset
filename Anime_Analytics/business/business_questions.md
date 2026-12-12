# Business Questions & Column Mapping — Anime Analytics

This document defines **18 structured business questions** organized across the **six required analytical categories**, mapping each question to exact dataset columns and expected analytical outcomes.

---

## Category 1: Anime Performance Analysis
| ID | Business Question | Relevant Dataset Columns | Expected Analytical Outcome |
|---|---|---|---|
| **BQ-01** | What is the overall scale, completeness, and quality baseline of the unique anime catalog? | `uid`, `title`, `score`, `members`, `ranked`, `episodes` | Deduplicated catalog KPIs (unique count, scored/ranked coverage %, cumulative members, mean/median score). |
| **BQ-02** | Which anime titles rank highest on raw critical `score`, `members` reach, and bias-corrected Bayesian weighted score? | `uid`, `title`, `score`, `members`, `ranked`, `popularity`, `img_url`, `link` | Top-20 leaderboards comparing raw score outliers (low member count) vs. statistically reliable top performers. |
| **BQ-03** | What distinct structural archetypes exist across the catalog when combining quality, audience size, duration, and genre breadth? | `score`, `members`, `episodes`, `genre` | Unsupervised K-Means cluster profiles & PCA 2D segmentation describing distinct catalog tiers. |

---

## Category 2: Genre Analysis
| ID | Business Question | Relevant Dataset Columns | Expected Analytical Outcome |
|---|---|---|---|
| **BQ-04** | Which genres dominate catalog production volume (supply), and which achieve the highest average and median `score` (quality)? | `uid`, `genre`, `score` | Ranked table & dual-panel comparison across all 43 genres highlighting oversupplied vs. high-quality niches. |
| **BQ-05** | Which genres generate the strongest community reach (`members` per title), revealing supply-demand gaps? | `genre`, `members`, `popularity` | Genre engagement ranking (mean/median/total `members`) contrasting broad-appeal vs. low-visibility categories. |
| **BQ-06** | Do multi-genre titles outperform narrow (1–2 genre) releases, and which 2-genre combinations yield peak ratings? | `genre`, `score`, `members` | Mann-Whitney U test comparing multi-genre vs. narrow-genre scores + top-performing genre pair leaderboard (`n >= 30`). |

---

## Category 3: Audience Engagement Analysis
| ID | Business Question | Relevant Dataset Columns | Expected Analytical Outcome |
|---|---|---|---|
| **BQ-07** | How is community membership (`members`) distributed across the catalog (concentration vs. long-tail)? | `uid`, `members`, `popularity` | Quantiles, skewness/kurtosis, and popularity-tier segmentation (`Mega-Hit`, `Popular`, `Moderate`, `Niche`). |
| **BQ-08** | Does metadata completeness or story synopsis richness (`synopsis` length) correlate with higher audience engagement and ratings? | `synopsis`, `members`, `score`, `img_url` | Correlation metrics (`synopsis_word_count` vs. `score` and `log_members`) quantifying discovery impact of richer descriptions. |
| **BQ-09** | How do adult/unranked segments (e.g., `Hentai`) differ from mainstream titles in `members` engagement and `score`? | `genre`, `ranked`, `score`, `members` | Missingness root-cause breakdown for `ranked` and Mann-Whitney U comparison of mainstream vs. `Hentai` segments. |

---

## Category 4: Rating and Popularity Analysis
| ID | Business Question | Relevant Dataset Columns | Expected Analytical Outcome |
|---|---|---|---|
| **BQ-10** | What is the statistical distribution of anime `score` (normality, skewness, quality tier shares)? | `score` | Histogram/KDE, D'Agostino-Pearson normality test, and share breakdown (`Masterpiece 8.5+` through `Below Avg`). |
| **BQ-11** | How strongly do `members`, `popularity` rank, and `ranked` position correlate with critical `score`? | `score`, `members`, `popularity`, `ranked` | Spearman & Pearson correlation matrix + regression benchmark quantifying how much variance in `score` is explained by visibility/format features. |
| **BQ-12** | Which titles represent **Hidden Gems** (high `score`, moderate/low `members`) vs. **Overhyped Polarizers** (high `popularity`, low `score`)? | `uid`, `title`, `score`, `members`, `popularity`, `ranked` | 4-quadrant segmentation (`Blockbuster`, `Hidden Gem`, `Mainstream Polarizer`, `Long-Tail Niche`) + largest positive/negative `rank_divergence` tables. |

---

## Category 5: Episode and Release Analysis
| ID | Business Question | Relevant Dataset Columns | Expected Analytical Outcome |
|---|---|---|---|
| **BQ-13** | How do `score` and `members` differ across broadcast episode formats (movies/specials, OVAs, 1-cour, 2-cour, long-running)? | `episodes`, `score`, `members` | Episode-tier aggregations + Kruskal-Wallis $H$-test proving whether format length significantly impacts rating and reach. |
| **BQ-14** | How have annual release volume, episode lengths, and average quality evolved across decades (`1917–2021`)? | `aired`, `episodes`, `score`, `members` | Decade & annual time-series trends + era diagnostics (`Classic <2000`, `2000–2009`, `2010+`). |
| **BQ-15** | Are there seasonal premiere effects (`Winter`, `Spring`, `Summer`, `Fall`) in release volume, community traction, or critical score? | `aired`, `score`, `members` | Seasonal aggregation & Kruskal-Wallis test determining whether premiere season drives rating differences or marketing volume. |

---

## Category 6: Business Growth and Recommendation Insights
| ID | Business Question | Relevant Dataset Columns | Expected Analytical Outcome |
|---|---|---|---|
| **BQ-16** | Which undervalued titles and genres should licensing teams prioritize to maximize quality-per-dollar? | `uid`, `title`, `genre`, `score`, `members`, `ranked`, `popularity` | Actionable Hidden-Gem acquisition shortlist and high-score/low-saturation genre targets. |
| **BQ-17** | What production format (`episode_tier`) and multi-genre strategy should studios prioritize for new greenlights? | `episodes`, `genre`, `score`, `members` | Data-backed greenlight guidelines contrasting 1-cour/2-cour ROI and high-synergy genre pairings. |
| **BQ-18** | How can streaming platforms filter hype bias and structural metadata gaps in executive reporting and recommendation pipelines? | `uid`, `score`, `members`, `ranked`, `genre`, `synopsis` | Governance rules for Bayesian `weighted_score`, separate adult/unranked reporting, and interactive dashboard filtering. |
