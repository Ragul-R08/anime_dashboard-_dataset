# Exploratory Data Analysis (EDA) Report — Anime Analytics

## 1. Catalog Overview & Key Distributional Findings
Across **16,216 unique anime titles** spanning **1917–2021** and totaling **447,430,174 cumulative community memberships**, the catalog exhibits sharp contrast between bell-shaped critical ratings and extreme power-law skewness in audience reach and episode length.

| Metric | Count | Mean | Std Dev | Min | Q25 | Median | Q75 | P90 | Max | Skewness |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`score`** | 15,875 | 6.346 | 0.973 | 1.25 | 5.70 | 6.37 | 7.04 | 7.57 | 9.23 | -0.242 |
| **`weighted_score`** | 15,875 | 6.550 | 0.461 | 3.22 | 6.33 | 6.35 | 6.59 | 7.22 | 9.21 | 1.973 |
| **`members`** | 16,216 | 27,592 | 93,883 | 25 | 292 | 1,839.5 | 11,600 | 62,353 | 1,871,043 | 7.608 |
| **`episodes`** | 15,724 | 11.66 | 48.97 | 1 | 1 | 2 | 12 | 26 | 3,057 | 31.307 |
| **`start_year`** | 15,943 | 2004.3 | 14.85 | 1917 | 1998 | 2009 | 2015 | 2018 | 2021 | -2.065 |
| **`genre_count`** | 16,216 | 2.87 | 1.66 | 0 | 2 | 3 | 4 | 5 | 13 | 0.820 |

## 2. Genre Landscape (43 Distinct Genres)
- **Highest Volume**: **Comedy** (`5,640` titles, `34.78%` catalog share), **Action** (`3,572`, `22.03%`), **Fantasy** (`2,971`, `18.32%`), **Adventure** (`2,753`, `16.98%`), and **Sci-Fi** (`2,462`, `15.18%`).
- **Highest Critical Quality Among Top Genres**: **Shounen** (`mean 7.001`, `median 7.08`), **Romance** (`mean 6.915`, `median 6.96`, highest median members at `17,307`), **Drama** (`mean 6.900`), and **Supernatural** (`mean 6.89`).
- **Lowest Mean Scores Among Major Genres**: **Music** (`mean 5.692`, `median members 251`) and **Kids** (`mean 5.962`, `median members 169`), driven by short promotional music videos and children's shorts.
- **Top Performing Genre Pairings** (`>= 30` shared titles): **Psychological + Thriller** (`n=42, mean 7.600`), **Mystery + Thriller** (`n=53, mean 7.572`), **Mystery + Shounen** (`n=124, mean 7.559`), and **Drama + Josei** (`n=33, mean 7.515`).

## 3. Episode Format & Broadcast Season Breakdown
- **Episode Formats**:
  - `1 (Movie/Special)`: `7,773` titles (`47.9%` of catalog), `mean score 6.115`, `median members 705`.
  - `7-13 (1-Cour)`: `2,464` titles, `mean score 6.731`, **highest median members (`24,427.5`)**.
  - `14-26 (2-Cour)`: `1,333` titles, **highest mean score (`6.807`, `median 6.79`)**, `mean members 74,270`.
  - `27-52 (Long)` & `53+ (Mega-Series)`: `966` (`mean 6.643`) and `400` (`mean 6.632`) titles respectively.
- **Broadcast Seasons**: **Fall** (`3,880` premieres, `mean score 6.444`, `median members 2,864.5`) and **Spring** (`3,598` premieres, `mean score 6.421`) lead volume, while Kruskal-Wallis confirms seasonal `score` differences are **not statistically significant** ($H=3.44, p=0.328$).

## 4. Leaderboards & Bias Correction
Raw score rankings can surface ultra-low-sample outliers (e.g., *Quiz de Manabu Pinocchio no Koutsuu Ansen*: raw score `9.08` with only `90` members). Applying Bayesian `weighted_score` ($m = 11,600$ members) properly elevates verified critical masterpieces:
1. **Fullmetal Alchemist: Brotherhood** (`score 9.23`, `weighted 9.209`, `1,615,084` members)
2. **Steins;Gate** (`score 9.11`, `weighted 9.086`, `1,331,710` members)
3. **Hunter x Hunter (2011)** (`score 9.11`, `weighted 9.080`, `1,052,761` members)
4. **Kimi no Na wa.** (`score 9.09`, `weighted 9.062`, `1,139,878` members)
5. **Shingeki no Kyojin Season 3 Part 2** (`score 9.07`, `weighted 9.001`, `446,370` members)
