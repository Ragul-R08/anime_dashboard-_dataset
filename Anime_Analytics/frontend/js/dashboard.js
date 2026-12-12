(function () {
  'use strict';

  const DATA = window.ANIME_DASHBOARD_DATA;
  if (!DATA || !DATA.catalog) {
    console.error('Dashboard data not loaded. Run backend/main.py first.');
    return;
  }

  const ALL_ROWS = DATA.catalog;
  const CHART_INSTANCES = {};

  const state = {
    search: '',
    genre: 'ALL',
    decade: 'ALL',
    episodeTier: 'ALL',
    quadrant: 'ALL',
    adultSegment: 'ALL',
    minScore: 0,
    sortField: 'm',
    sortAsc: false,
    page: 1,
    pageSize: 25,
    filtered: ALL_ROWS,
  };

  const els = {
    searchInput: document.getElementById('searchInput'),
    genreSelect: document.getElementById('genreSelect'),
    decadeSelect: document.getElementById('decadeSelect'),
    episodeSelect: document.getElementById('episodeSelect'),
    quadrantSelect: document.getElementById('quadrantSelect'),
    adultSelect: document.getElementById('adultSelect'),
    minScoreRange: document.getElementById('minScoreRange'),
    minScoreLabel: document.getElementById('minScoreLabel'),
    resetBtn: document.getElementById('resetFiltersBtn'),
    exportBtn: document.getElementById('exportCsvBtn'),
    tableBody: document.getElementById('catalogTableBody'),
    pageInfo: document.getElementById('pageInfo'),
    prevPageBtn: document.getElementById('prevPageBtn'),
    nextPageBtn: document.getElementById('nextPageBtn'),
    tableCountLabel: document.getElementById('tableCountLabel'),
    modal: document.getElementById('detailModal'),
    closeModalBtn: document.getElementById('closeModalBtn'),
  };

  function populateDropdowns() {
    const genres = DATA.descriptive.genre_summary.map((g) => g.genre).sort();
    genres.forEach((g) => {
      const opt = document.createElement('option');
      opt.value = g;
      opt.textContent = g;
      els.genreSelect.appendChild(opt);
    });

    const decades = DATA.descriptive.decade_summary.map((d) => d.decade);
    decades.forEach((d) => {
      const opt = document.createElement('option');
      opt.value = d;
      opt.textContent = d;
      els.decadeSelect.appendChild(opt);
    });

    const epTiers = DATA.descriptive.episode_tier_summary.map((e) => e.episode_tier);
    epTiers.forEach((e) => {
      const opt = document.createElement('option');
      opt.value = e;
      opt.textContent = e;
      els.episodeSelect.appendChild(opt);
    });
  }

  function renderStatisticalCards() {
    const stat = DATA.statistical;
    const corrHtml = stat.score_correlations
      .slice(0, 5)
      .map(
        (c) =>
          `<div style="display:flex;justify-content:space-between;padding:4px 0;border-bottom:1px solid #263449;">
            <span>${c.feature}</span>
            <strong style="color:#38bdf8;">&rho; = ${c.spearman_rho}</strong>
          </div>`
      )
      .join('');
    document.getElementById('corrList').innerHTML = corrHtml;

    const ht = stat.hypothesis_tests;
    const fmtP = (p) => (p < 0.0001 ? '< 0.0001' : p.toExponential(2));
    document.getElementById('hypoList').innerHTML = `
      <div style="padding:4px 0;border-bottom:1px solid #263449;">Episode Tier (Kruskal H=${ht.kruskal_score_by_episode_tier.statistic}): <strong style="color:#10b981;">p ${fmtP(ht.kruskal_score_by_episode_tier.p_value)}</strong></div>
      <div style="padding:4px 0;border-bottom:1px solid #263449;">Decade (Kruskal H=${ht.kruskal_score_by_decade.statistic}): <strong style="color:#10b981;">p ${fmtP(ht.kruskal_score_by_decade.p_value)}</strong></div>
      <div style="padding:4px 0;border-bottom:1px solid #263449;">Multi vs Narrow Genre (Med ${ht.mannwhitney_multi_vs_narrow_genre.multi_genre_median} vs ${ht.mannwhitney_multi_vs_narrow_genre.narrow_genre_median}): <strong style="color:#10b981;">p ${fmtP(ht.mannwhitney_multi_vs_narrow_genre.p_value)}</strong></div>
      <div style="padding:4px 0;">Mainstream vs Hentai (Med ${ht.mannwhitney_mainstream_vs_hentai.mainstream_median} vs ${ht.mannwhitney_mainstream_vs_hentai.hentai_median}): <strong style="color:#10b981;">p ${fmtP(ht.mannwhitney_mainstream_vs_hentai.p_value)}</strong></div>
    `;

    const reg = stat.regression_results.models;
    const cl = stat.clustering_results;
    document.getElementById('mlList').innerHTML = `
      <div style="padding:4px 0;border-bottom:1px solid #263449;">Naive Baseline RMSE: <strong>${reg.naive_mean_baseline.rmse}</strong> (R&sup2; ${reg.naive_mean_baseline.r2})</div>
      <div style="padding:4px 0;border-bottom:1px solid #263449;">Ridge Regression RMSE: <strong>${reg.ridge_regression.rmse}</strong> (R&sup2; ${reg.ridge_regression.r2})</div>
      <div style="padding:4px 0;border-bottom:1px solid #263449;">Random Forest RMSE: <strong style="color:#38bdf8;">${reg.random_forest.rmse}</strong> (R&sup2; ${reg.random_forest.r2})</div>
      <div style="padding:4px 0;">K-Means Clusters: <strong style="color:#a5b4fc;">k=${cl.selected_k}</strong> (Sil=${cl.silhouette_by_k[String(cl.selected_k)]})</div>
    `;
  }

  function applyFilters() {
    const q = state.search.trim().toLowerCase();
    const filtered = ALL_ROWS.filter((row) => {
      if (state.genre !== 'ALL' && !row.g.includes(state.genre)) return false;
      if (state.decade !== 'ALL' && row.d !== state.decade) return false;
      if (state.episodeTier !== 'ALL' && row.et !== state.episodeTier) return false;
      if (state.quadrant !== 'ALL' && row.q !== state.quadrant) return false;
      if (state.adultSegment === 'MAINSTREAM' && row.g.includes('Hentai')) return false;
      if (state.adultSegment === 'HENTAI' && !row.g.includes('Hentai')) return false;
      if (state.minScore > 0 && (row.s === null || row.s < state.minScore)) return false;
      if (q) {
        const hay = (row.t + ' ' + row.syn + ' ' + row.g.join(' ')).toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    filtered.sort((a, b) => {
      const f = state.sortField;
      let va = a[f];
      let vb = b[f];
      if (va === null || va === undefined) return 1;
      if (vb === null || vb === undefined) return -1;
      if (typeof va === 'string') {
        return state.sortAsc ? va.localeCompare(vb) : vb.localeCompare(va);
      }
      return state.sortAsc ? va - vb : vb - va;
    });

    state.filtered = filtered;
    state.page = 1;
    updateKPIs();
    renderCharts();
    renderTable();
  }

  function median(arr) {
    if (!arr.length) return 0;
    const sorted = [...arr].sort((a, b) => a - b);
    const mid = Math.floor(sorted.length / 2);
    return sorted.length % 2 !== 0 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2;
  }

  function updateKPIs() {
    const rows = state.filtered;
    const scored = rows.filter((r) => r.s !== null);
    const scores = scored.map((r) => r.s);
    const members = rows.map((r) => r.m);

    const meanScore = scores.length
      ? (scores.reduce((acc, v) => acc + v, 0) / scores.length).toFixed(2)
      : '—';
    const medScore = scores.length ? median(scores).toFixed(2) : '—';
    const medMembers = members.length ? Math.round(median(members)).toLocaleString() : '—';
    const sumMembers = members.reduce((acc, v) => acc + v, 0);
    const hiddenGems = rows.filter((r) => r.q === 'Hidden Gem').length;
    const blockbusters = rows.filter((r) => r.q === 'Blockbuster').length;

    const genreCounts = {};
    rows.forEach((r) =>
      r.g.forEach((gn) => {
        if (gn !== 'Unknown') genreCounts[gn] = (genreCounts[gn] || 0) + 1;
      })
    );
    const topGenreEntry = Object.entries(genreCounts).sort((a, b) => b[1] - a[1])[0];

    document.getElementById('dashTotal').textContent = rows.length.toLocaleString();
    document.getElementById('dashShare').textContent =
      `${((rows.length / ALL_ROWS.length) * 100).toFixed(1)}% of catalog`;
    document.getElementById('dashScore').textContent = `${meanScore} / ${medScore}`;
    document.getElementById('dashScoredSub').textContent =
      `${scored.length.toLocaleString()} scored titles`;
    document.getElementById('dashMedMembers').textContent = medMembers;
    document.getElementById('dashTotalMembers').textContent =
      `Sum: ${(sumMembers / 1e6).toFixed(2)}M members`;
    document.getElementById('dashHiddenGems').textContent = hiddenGems.toLocaleString();
    document.getElementById('dashBlockbusters').textContent =
      `${blockbusters.toLocaleString()} Blockbusters`;
    document.getElementById('dashTopGenre').textContent = topGenreEntry ? topGenreEntry[0] : '—';
    document.getElementById('dashTopGenreSub').textContent = topGenreEntry
      ? `${topGenreEntry[1].toLocaleString()} titles`
      : 'No genre tags';
  }

  function destroyAndCreate(id, config) {
    if (typeof Chart === 'undefined') return;
    if (CHART_INSTANCES[id]) {
      CHART_INSTANCES[id].destroy();
    }
    const ctx = document.getElementById(id).getContext('2d');
    CHART_INSTANCES[id] = new Chart(ctx, config);
  }

  function renderCharts() {
    if (typeof Chart === 'undefined') return;
    Chart.defaults.color = '#94a3b8';
    Chart.defaults.borderColor = 'rgba(148, 163, 184, 0.14)';

    const rows = state.filtered;
    const scored = rows.filter((r) => r.s !== null);

    // 1. Score Distribution
    const bins = [];
    const counts = [];
    for (let b = 1.0; b < 9.5; b += 0.5) {
      bins.push(`${b.toFixed(1)}–${(b + 0.5).toFixed(1)}`);
      counts.push(0);
    }
    scored.forEach((r) => {
      const idx = Math.min(Math.max(Math.floor((r.s - 1.0) / 0.5), 0), counts.length - 1);
      counts[idx] += 1;
    });
    destroyAndCreate('scoreChart', {
      type: 'bar',
      data: {
        labels: bins,
        datasets: [
          {
            label: 'Title Count',
            data: counts,
            backgroundColor: 'rgba(56, 189, 248, 0.72)',
            borderRadius: 4,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
      },
    });

    // 2. Top 12 Genres
    const genreAgg = {};
    rows.forEach((r) => {
      r.g.forEach((gn) => {
        if (gn === 'Unknown') return;
        if (!genreAgg[gn]) genreAgg[gn] = { count: 0, sum: 0, scored: 0 };
        genreAgg[gn].count += 1;
        if (r.s !== null) {
          genreAgg[gn].sum += r.s;
          genreAgg[gn].scored += 1;
        }
      });
    });
    const topGenres = Object.entries(genreAgg)
      .sort((a, b) => b[1].count - a[1].count)
      .slice(0, 12);

    destroyAndCreate('genreChart', {
      type: 'bar',
      data: {
        labels: topGenres.map((x) => x[0]),
        datasets: [
          {
            label: 'Titles',
            data: topGenres.map((x) => x[1].count),
            backgroundColor: 'rgba(99, 102, 241, 0.72)',
            yAxisID: 'y',
            borderRadius: 4,
          },
          {
            label: 'Mean Score',
            data: topGenres.map((x) =>
              x[1].scored ? Number((x[1].sum / x[1].scored).toFixed(2)) : null
            ),
            type: 'line',
            borderColor: '#10b981',
            backgroundColor: '#10b981',
            yAxisID: 'y1',
            tension: 0.25,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          y: { position: 'left', title: { display: true, text: 'Titles' } },
          y1: {
            position: 'right',
            min: 4,
            max: 9,
            grid: { drawOnChartArea: false },
            title: { display: true, text: 'Mean Score' },
          },
        },
      },
    });

    // 3. Quadrant Scatter (sampled up to 1,000 points for responsiveness)
    const step = Math.max(1, Math.floor(scored.length / 1000));
    const quadColors = {
      Blockbuster: '#10b981',
      'Hidden Gem': '#818cf8',
      'Mainstream Polarizer': '#f59e0b',
      'Long-Tail Niche': '#64748b',
    };
    const groupedScatter = {};
    for (let i = 0; i < scored.length; i += step) {
      const r = scored[i];
      if (!groupedScatter[r.q]) groupedScatter[r.q] = [];
      groupedScatter[r.q].push({
        x: Number(Math.log10(Math.max(r.m, 1)).toFixed(3)),
        y: r.s,
        record: r,
      });
    }
    destroyAndCreate('quadrantChart', {
      type: 'scatter',
      data: {
        datasets: Object.entries(groupedScatter).map(([qName, pts]) => ({
          label: qName,
          data: pts,
          backgroundColor: quadColors[qName] || '#94a3b8',
          pointRadius: 3.2,
        })),
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        onClick: (_, elements, chart) => {
          if (!elements.length) return;
          const el = elements[0];
          const pt = chart.data.datasets[el.datasetIndex].data[el.index];
          if (pt && pt.record) openModal(pt.record);
        },
        plugins: {
          tooltip: {
            callbacks: {
              label: (ctx) => {
                const rec = ctx.raw.record;
                return `${rec.t}: Score ${rec.s}, Members ${rec.m.toLocaleString()}`;
              },
            },
          },
        },
        scales: {
          x: { title: { display: true, text: 'Log10(Members)' } },
          y: { title: { display: true, text: 'Score' }, min: 1, max: 10 },
        },
      },
    });

    // 4. Episode Format Performance
    const epOrder = [
      '1 (Movie/Special)',
      '2-6 (OVA/Short)',
      '7-13 (1-Cour)',
      '14-26 (2-Cour)',
      '27-52 (Long)',
      '53+ (Mega-Series)',
    ];
    const epStats = epOrder.map((tier) => {
      const sub = rows.filter((r) => r.et === tier);
      const subSc = sub.filter((r) => r.s !== null);
      return {
        tier,
        count: sub.length,
        mean: subSc.length
          ? Number((subSc.reduce((a, b) => a + b.s, 0) / subSc.length).toFixed(2))
          : 0,
      };
    });
    destroyAndCreate('episodeChart', {
      type: 'bar',
      data: {
        labels: epStats.map((x) => x.tier),
        datasets: [
          {
            label: 'Title Count',
            data: epStats.map((x) => x.count),
            backgroundColor: 'rgba(56, 189, 248, 0.55)',
            yAxisID: 'y',
            borderRadius: 4,
          },
          {
            label: 'Mean Score',
            data: epStats.map((x) => x.mean),
            type: 'line',
            borderColor: '#f59e0b',
            backgroundColor: '#f59e0b',
            yAxisID: 'y1',
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          y: { position: 'left' },
          y1: { position: 'right', min: 5, max: 8.5, grid: { drawOnChartArea: false } },
        },
      },
    });

    // 5. Historical Trend (1970-2020)
    const yrAgg = {};
    rows.forEach((r) => {
      if (!r.y || r.y < 1970 || r.y > 2020) return;
      if (!yrAgg[r.y]) yrAgg[r.y] = { count: 0, sum: 0, scored: 0 };
      yrAgg[r.y].count += 1;
      if (r.s !== null) {
        yrAgg[r.y].sum += r.s;
        yrAgg[r.y].scored += 1;
      }
    });
    const years = Object.keys(yrAgg)
      .map(Number)
      .sort((a, b) => a - b);
    destroyAndCreate('trendChart', {
      type: 'bar',
      data: {
        labels: years,
        datasets: [
          {
            label: 'Releases',
            data: years.map((y) => yrAgg[y].count),
            backgroundColor: 'rgba(99, 102, 241, 0.45)',
            yAxisID: 'y',
          },
          {
            label: 'Mean Score',
            data: years.map((y) =>
              yrAgg[y].scored ? Number((yrAgg[y].sum / yrAgg[y].scored).toFixed(2)) : null
            ),
            type: 'line',
            borderColor: '#f43f5e',
            pointRadius: 1.5,
            yAxisID: 'y1',
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          y: { position: 'left' },
          y1: { position: 'right', min: 4.5, max: 8.5, grid: { drawOnChartArea: false } },
        },
      },
    });

    // 6. Seasonal Premiere Breakdown
    const seasons = ['Winter', 'Spring', 'Summer', 'Fall'];
    const seasonData = seasons.map((sn) => {
      const sub = rows.filter((r) => r.sn === sn);
      return {
        sn,
        count: sub.length,
        medMembers: sub.length ? Math.round(median(sub.map((x) => x.m))) : 0,
      };
    });
    destroyAndCreate('seasonChart', {
      type: 'bar',
      data: {
        labels: seasonData.map((s) => s.sn),
        datasets: [
          {
            label: 'Premieres',
            data: seasonData.map((s) => s.count),
            backgroundColor: ['#38bdf8', '#10b981', '#f59e0b', '#a855f7'],
            borderRadius: 6,
            yAxisID: 'y',
          },
          {
            label: 'Median Members',
            data: seasonData.map((s) => s.medMembers),
            type: 'line',
            borderColor: '#f1f5f9',
            backgroundColor: '#f1f5f9',
            yAxisID: 'y1',
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          y: { position: 'left' },
          y1: { position: 'right', grid: { drawOnChartArea: false } },
        },
      },
    });
  }

  function quadrantClass(q) {
    if (q === 'Blockbuster') return 'pill-blockbuster';
    if (q === 'Hidden Gem') return 'pill-hiddengem';
    if (q === 'Mainstream Polarizer') return 'pill-polarizer';
    if (q === 'Unscored') return 'pill-unscored';
    return 'pill-niche';
  }

  function renderTable() {
    const total = state.filtered.length;
    const totalPages = Math.max(1, Math.ceil(total / state.pageSize));
    if (state.page > totalPages) state.page = totalPages;

    const start = (state.page - 1) * state.pageSize;
    const slice = state.filtered.slice(start, start + state.pageSize);

    els.tableCountLabel.textContent = `${total.toLocaleString()} matching titles`;
    els.pageInfo.textContent = `Page ${state.page} of ${totalPages}`;
    els.prevPageBtn.disabled = state.page <= 1;
    els.nextPageBtn.disabled = state.page >= totalPages;

    els.tableBody.innerHTML = '';
    slice.forEach((row) => {
      const tr = document.createElement('tr');
      tr.addEventListener('click', () => openModal(row));
      const genrePills = row.g
        .slice(0, 3)
        .map((gn) => `<span class="genre-tag">${escapeHtml(gn)}</span>`)
        .join('');
      const imgTag = row.img
        ? `<img class="thumb" src="${escapeHtml(row.img)}" alt="" loading="lazy" />`
        : `<div class="thumb"></div>`;
      tr.innerHTML = `
        <td><div class="title-cell">${imgTag}<span>${escapeHtml(row.t)}</span></div></td>
        <td><strong>${row.s !== null ? row.s.toFixed(2) : '—'}</strong></td>
        <td>${row.w !== null ? row.w.toFixed(2) : '—'}</td>
        <td>${row.m.toLocaleString()}</td>
        <td>#${row.p.toLocaleString()}</td>
        <td>${row.e !== null ? row.e : '—'}</td>
        <td>${row.y !== null ? row.y : '—'}</td>
        <td><span class="pill ${quadrantClass(row.q)}">${escapeHtml(row.q)}</span></td>
        <td>${genrePills}</td>
      `;
      els.tableBody.appendChild(tr);
    });
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function openModal(row) {
    document.getElementById('modalTitle').textContent = row.t;
    document.getElementById('modalMetaLine').textContent =
      `UID ${row.u} · ${row.y || 'Year N/A'} · ${row.sn} Season · ${row.et}`;
    const poster = document.getElementById('modalPoster');
    poster.src = row.img || '';
    poster.style.display = row.img ? 'block' : 'none';

    document.getElementById('modalStats').innerHTML = `
      <div class="stat-chip"><small>Score</small><strong>${row.s !== null ? row.s.toFixed(2) : 'N/A'}</strong></div>
      <div class="stat-chip"><small>Weighted Score</small><strong>${row.w !== null ? row.w.toFixed(2) : 'N/A'}</strong></div>
      <div class="stat-chip"><small>Members</small><strong>${row.m.toLocaleString()}</strong></div>
      <div class="stat-chip"><small>Popularity Rank</small><strong>#${row.p.toLocaleString()}</strong></div>
      <div class="stat-chip"><small>Score Rank</small><strong>${row.r !== null ? '#' + row.r.toLocaleString() : 'Unranked'}</strong></div>
      <div class="stat-chip"><small>Episodes</small><strong>${row.e !== null ? row.e : 'N/A'}</strong></div>
    `;
    document.getElementById('modalGenres').innerHTML = row.g
      .map((gn) => `<span class="genre-tag">${escapeHtml(gn)}</span>`)
      .join('');
    document.getElementById('modalSynopsis').textContent = row.syn + (row.syn.length >= 240 ? '...' : '');
    document.getElementById('modalLink').href = row.l;
    els.modal.classList.add('open');
  }

  function exportFilteredCsv() {
    const headers = ['uid', 'title', 'score', 'weighted_score', 'members', 'popularity', 'ranked', 'episodes', 'start_year', 'season', 'quadrant', 'genres'];
    const csvRows = [headers.join(',')];
    state.filtered.forEach((r) => {
      const vals = [
        r.u,
        `"${r.t.replace(/"/g, '""')}"`,
        r.s ?? '',
        r.w ?? '',
        r.m,
        r.p,
        r.r ?? '',
        r.e ?? '',
        r.y ?? '',
        r.sn,
        `"${r.q}"`,
        `"${r.g.join('|')}"`,
      ];
      csvRows.push(vals.join(','));
    });
    const blob = new Blob([csvRows.join('\n')], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'anime_analytics_filtered.csv';
    a.click();
    URL.revokeObjectURL(url);
  }

  function bindEvents() {
    let searchTimer;
    els.searchInput.addEventListener('input', (e) => {
      clearTimeout(searchTimer);
      searchTimer = setTimeout(() => {
        state.search = e.target.value;
        applyFilters();
      }, 180);
    });
    els.genreSelect.addEventListener('change', (e) => { state.genre = e.target.value; applyFilters(); });
    els.decadeSelect.addEventListener('change', (e) => { state.decade = e.target.value; applyFilters(); });
    els.episodeSelect.addEventListener('change', (e) => { state.episodeTier = e.target.value; applyFilters(); });
    els.quadrantSelect.addEventListener('change', (e) => { state.quadrant = e.target.value; applyFilters(); });
    els.adultSelect.addEventListener('change', (e) => { state.adultSegment = e.target.value; applyFilters(); });
    els.minScoreRange.addEventListener('input', (e) => {
      state.minScore = Number(e.target.value);
      els.minScoreLabel.textContent = state.minScore.toFixed(1);
      applyFilters();
    });

    els.resetBtn.addEventListener('click', () => {
      state.search = '';
      state.genre = 'ALL';
      state.decade = 'ALL';
      state.episodeTier = 'ALL';
      state.quadrant = 'ALL';
      state.adultSegment = 'ALL';
      state.minScore = 0;
      els.searchInput.value = '';
      els.genreSelect.value = 'ALL';
      els.decadeSelect.value = 'ALL';
      els.episodeSelect.value = 'ALL';
      els.quadrantSelect.value = 'ALL';
      els.adultSelect.value = 'ALL';
      els.minScoreRange.value = 0;
      els.minScoreLabel.textContent = '0.0';
      applyFilters();
    });

    document.querySelectorAll('th[data-sort]').forEach((th) => {
      th.addEventListener('click', () => {
        const field = th.dataset.sort;
        if (state.sortField === field) {
          state.sortAsc = !state.sortAsc;
        } else {
          state.sortField = field;
          state.sortAsc = field === 't' || field === 'p';
        }
        applyFilters();
      });
    });

    els.prevPageBtn.addEventListener('click', () => {
      if (state.page > 1) {
        state.page -= 1;
        renderTable();
      }
    });
    els.nextPageBtn.addEventListener('click', () => {
      state.page += 1;
      renderTable();
    });
    els.exportBtn.addEventListener('click', exportFilteredCsv);
    els.closeModalBtn.addEventListener('click', () => els.modal.classList.remove('open'));
    els.modal.addEventListener('click', (e) => {
      if (e.target === els.modal) els.modal.classList.remove('open');
    });
  }

  populateDropdowns();
  renderStatisticalCards();
  bindEvents();
  applyFilters();
})();
