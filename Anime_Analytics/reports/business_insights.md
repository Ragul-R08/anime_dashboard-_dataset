# Business Insights & Recommendations — Anime Analytics

## 1. Strategic Findings Mapped to Business Questions

### Insight 1: Acquire "Hidden Gems" to Maximize Quality-per-Licensing-Dollar
- **Evidence**: Out of `16,216` unique titles, **1,317 titles (`8.12%`)** sit in the **Hidden Gem** quadrant (`mean score 7.365`, `median members 3,993`), nearly matching **Blockbuster** quality (`7.644`) at less than **7% of Blockbuster median audience competition** (`59,944` members).
- **Notable Examples**: *Bokura no Nanokakan Sensou* (`8.38`, `9,387` members), *Quanzhi Gaoshou zhi Dianfeng Rongyao* (`8.31`, `10,177` members), *Kawaki wo Ameku* (`8.25`, `10,094` members), and *Yuusha-Ou GaoGaiGar Final* (`8.17`, `6,966` members).
- **Recommendation**: Build an acquisition shortlist filtering for `weighted_score >= 7.2`, `members` between `2,000` and `11,600`, and positive `rank_divergence` to secure critically acclaimed catalog depth at lower licensing premiums.

### Insight 2: Target 1-Cour and 2-Cour Series Over One-Off Specials
- **Evidence**: Kruskal-Wallis confirms highly significant score differences across episode formats ($H = 1252.86, p = 1.04 \times 10^{-268}$). **14–26 episode (2-Cour)** series achieve the peak mean score (`6.807`), while **7–13 episode (1-Cour)** series capture the highest median community reach (`24,427.5` members) — over **34x** higher than single-episode movies/specials (`705` median members).
- **Recommendation**: Prioritize 1-cour (`12–13` ep) greenlights for rapid audience acquisition and 2-cour (`24–26` ep) commitments for narrative-driven prestige properties.

### Insight 3: Multi-Genre Hybrids Outperform Single-Genre Releases
- **Evidence**: Titles tagged with **3 or more genres** achieve a median score of **`6.76`** compared to **`5.94`** for 1–2 genre titles (Mann-Whitney $U$ $p < 10^{-300}$), and `genre_count` correlates strongly with `score` ($\rho = 0.4635$). Top-performing hybrids include **Psychological + Thriller** (`mean 7.60`), **Mystery + Thriller** (`7.57`), **Mystery + Shounen** (`7.56`), and **Drama + Josei** (`7.52`).
- **Recommendation**: Avoid pure single-note comedies (`5,640` titles already saturate `Comedy`); pair **Mystery**, **Drama**, or **Psychological** stakes with established demographic hooks (**Shounen**, **Josei**).

### Insight 4: Avoid Hype Traps & Account for Adult/Unranked Metadata Bias
- **Evidence**: High popularity does not guarantee satisfaction — titles like *Pupa* (`popularity #899`, `125,402` members, `score 3.60`), *Ousama Game* (`popularity #807`, `score 5.12`), and *Big Order (TV)* (`popularity #743`, `score 5.49`) exhibit massive negative rank divergence (`-9,169` to `-10,531`). Additionally, **100.0% of `Hentai` titles (`1,294` scored entries)** have null `ranked` values and lower median scores (`6.24` vs `6.39`, $p = 6.12 \times 10^{-14}$).
- **Recommendation**: Gate acquisition evaluations on Bayesian `weighted_score` and segment mainstream vs. adult/unranked catalogs separately in executive KPI reporting.
