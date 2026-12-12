# Business Problems — Anime Analytics

## 1. Problem Context
Content licensing teams, production committees, and streaming platforms face escalating acquisition costs and fierce competition for viewer retention. Making catalog decisions on raw, unaudited popularity lists or fragmented metadata leads to misallocated licensing budgets, suboptimal episode commitments, and missed high-margin catalog opportunities.

## 2. Identified Business Problems

### BP-1: Duplicate Scraping Snapshots Inflate Catalog & Franchise Metrics
- **Business Problem**: Raw catalog exports (`datasets/animes.csv`) contain `19,311` records representing only `16,216` unique `uid` entries (`3,095` duplicate rows, including `304` rows from conflicting scrape snapshots with drifted `members` and `ranked` values).
- **Business Risk**: Double-counting titles inflates genre market share, distorts total community reach, and biases top-N leaderboards.
- **Columns Affected**: `uid`, `members`, `ranked`, `score`, `popularity`.
- **Target Resolution**: Deterministic deduplication by `uid`, prioritizing highest `members` and record completeness, backed by a full before/after audit report.

### BP-2: Popularity-Quality Divergence ("Hype Traps" vs. Undiscovered Gems)
- **Business Problem**: High visibility (`members`, low `popularity` rank number) does not guarantee viewer satisfaction (`score`). Conversely, many critically acclaimed titles remain buried in the long tail with modest community reach.
- **Business Risk**: Platforms overspend on high-visibility, polarizing titles with poor retention while overlooking cost-effective "Hidden Gems."
- **Columns Affected**: `score`, `members`, `popularity`, `ranked`, `title`.
- **Target Resolution**: Construct popularity-vs-score strategic quadrants, Bayesian weighted scores, and rank-divergence metrics (`popularity - ranked`).

### BP-3: Genre Saturation vs. Unmet High-Quality Demand
- **Business Problem**: Broad genres like `Comedy` and `Action` dominate raw title supply, while specialized genres and multi-genre hybrids may achieve significantly higher critical scores and community loyalty.
- **Business Risk**: Studios greenlight derivative projects in overcrowded categories instead of targeting high-satisfaction genre intersections.
- **Columns Affected**: `genre`, `score`, `members`.
- **Target Resolution**: Explode multi-label `genre` arrays to benchmark supply share vs. mean/median `score` and `members`, plus evaluate 2-genre co-occurrence synergies.

### BP-4: Uncertain Episode-Count & Format Commitments
- **Business Problem**: Production teams must choose upfront among single-episode movies/specials, short OVAs (`2–6` ep), 1-cour series (`7–13` ep), 2-cour series (`14–26` ep), or long-running shows (`27+` ep) without standardized historical benchmarks.
- **Business Risk**: Over-stretching thin premises or under-funding complex narratives depresses completion scores and audience growth.
- **Columns Affected**: `episodes`, `score`, `members`, `aired`.
- **Target Resolution**: Segment titles into industry-standard episode tiers and run statistical comparisons across formats.

### BP-5: Heterogeneous Airing Dates & Structural Metadata Missingness
- **Business Problem**: The `aired` column mixes date ranges, single dates, year-only entries, ongoing `"to ?"` strings, and `"Not available"`. Additionally, `ranked` (`1,663` post-dedup nulls), `episodes` (`492` nulls), `score` (`341` nulls), and `synopsis` (`763` nulls) exhibit non-random missingness (e.g., restricted/adult categories excluded from official `ranked` tables).
- **Business Risk**: Naive `dropna()` filtering introduces severe selection bias, and brittle date parsing breaks release-trend reporting.
- **Columns Affected**: `aired`, `ranked`, `score`, `episodes`, `synopsis`, `img_url`, `genre`.
- **Target Resolution**: Implement regex temporal extraction and explicit boolean missingness flags (`is_scored`, `is_ranked`, `has_episodes`, `has_synopsis`) to diagnose and preserve every valid title.

### BP-6: Lack of Self-Service Analytical Visibility for Decision Makers
- **Business Problem**: Static spreadsheets and raw Python notebooks cannot be easily explored by acquisition managers, marketing leads, or studio strategists.
- **Business Risk**: Insights remain siloed with technical analysts instead of informing day-to-day licensing and curation workflows.
- **Columns Affected**: All 12 dataset columns (`uid`, `title`, `synopsis`, `genre`, `aired`, `episodes`, `members`, `popularity`, `ranked`, `score`, `img_url`, `link`).
- **Target Resolution**: Build a responsive, data-driven HTML5/CSS3/JS dashboard connected to processed backend JSON/JS outputs.
