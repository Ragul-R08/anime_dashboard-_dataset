"""PowerPoint presentation generator for Anime Analytics.

Builds a polished 17-slide widescreen (16:9) project report (.pptx) grounded
in actual pipeline results, generated Matplotlib/Seaborn charts, and project
screenshots.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


# Color Palette (Executive Midnight & Slate Theme)
NAVY = RGBColor(11, 17, 32)       # #0B1120
DARK_CARD = RGBColor(22, 32, 51)  # #162033
SLATE_BG = RGBColor(248, 250, 252)  # #F8FAFC
WHITE = RGBColor(255, 255, 255)
TEXT_DARK = RGBColor(15, 23, 42)  # #0F172A
TEXT_MUTED = RGBColor(71, 85, 105)  # #475569
LIGHT_MUTED = RGBColor(148, 163, 184)  # #94A3B8
BORDER = RGBColor(203, 213, 225)  # #CBD5E1
CYAN = RGBColor(56, 189, 248)     # #38BDF8
BLUE = RGBColor(37, 99, 235)      # #2563EB
INDIGO = RGBColor(99, 102, 241)   # #6366F1
EMERALD = RGBColor(16, 185, 129)  # #10B981
AMBER = RGBColor(245, 158, 11)    # #F59E0B

FONT_NAME = "Segoe UI"
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


def _set_slide_bg(slide: Any, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def _add_rect(
    slide: Any,
    left: float,
    top: float,
    width: float,
    height: float,
    fill_color: RGBColor,
    line_color: RGBColor | None = None,
    rounded: bool = True,
) -> Any:
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(
        shape_type, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if line_color is not None:
        shape.line.color.rgb = line_color
        shape.line.width = Pt(1)
    else:
        shape.line.fill.background()
    if rounded and len(shape.adjustments) > 0:
        shape.adjustments[0] = 0.04
    return shape


def _add_textbox(
    slide: Any,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    font_size: int = 13,
    bold: bool = False,
    color: RGBColor = TEXT_DARK,
    align: PP_ALIGN = PP_ALIGN.LEFT,
) -> Any:
    tb = slide.shapes.add_textbox(
        Inches(left), Inches(top), Inches(width), Inches(height)
    )
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = FONT_NAME
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color
    return tb


def _add_bullets(
    slide: Any,
    left: float,
    top: float,
    width: float,
    height: float,
    items: list[tuple[str, str]],
    font_size: int = 12,
    text_color: RGBColor = TEXT_DARK,
    accent_color: RGBColor = BLUE,
) -> None:
    tb = slide.shapes.add_textbox(
        Inches(left), Inches(top), Inches(width), Inches(height)
    )
    tf = tb.text_frame
    tf.word_wrap = True
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(7)
        p.line_spacing = 1.18
        r_bullet = p.add_run()
        r_bullet.text = "▪ "
        r_bullet.font.name = FONT_NAME
        r_bullet.font.size = Pt(font_size)
        r_bullet.font.bold = True
        r_bullet.font.color.rgb = accent_color

        if lead:
            r_lead = p.add_run()
            r_lead.text = lead + " "
            r_lead.font.name = FONT_NAME
            r_lead.font.size = Pt(font_size)
            r_lead.font.bold = True
            r_lead.font.color.rgb = text_color

        r_body = p.add_run()
        r_body.text = body
        r_body.font.name = FONT_NAME
        r_body.font.size = Pt(font_size)
        r_body.font.color.rgb = text_color


def _add_header_footer(
    slide: Any,
    title: str,
    subtitle: str,
    slide_num: int,
    total_slides: int,
) -> None:
    _set_slide_bg(slide, SLATE_BG)
    # Top banner bar
    _add_rect(slide, 0, 0, 13.333, 1.05, NAVY, rounded=False)
    _add_rect(slide, 0, 1.05, 13.333, 0.05, CYAN, rounded=False)
    _add_textbox(slide, 0.55, 0.14, 11.5, 0.46, title, font_size=22, bold=True, color=WHITE)
    _add_textbox(slide, 0.55, 0.62, 11.5, 0.32, subtitle, font_size=11.5, color=LIGHT_MUTED)
    # Footer
    _add_rect(slide, 0, 7.12, 13.333, 0.38, WHITE, line_color=BORDER, rounded=False)
    _add_textbox(
        slide,
        0.55,
        7.17,
        8.0,
        0.25,
        "Anime Analytics  |  End-to-End Industry Data Analysis & BI Report",
        font_size=9.5,
        color=TEXT_MUTED,
    )
    _add_textbox(
        slide,
        11.2,
        7.17,
        1.6,
        0.25,
        f"Slide {slide_num} of {total_slides}",
        font_size=9.5,
        bold=True,
        color=BLUE,
        align=PP_ALIGN.RIGHT,
    )


def _add_picture_fit(
    slide: Any,
    image_path: Path,
    left: float,
    top: float,
    max_w: float,
    max_h: float,
) -> None:
    """Insert an image scaled proportionally within the target bounding box."""
    with Image.open(image_path) as im:
        px_w, px_h = im.size
    aspect = px_w / px_h
    box_aspect = max_w / max_h
    if aspect >= box_aspect:
        w = max_w
        h = max_w / aspect
        x = left
        y = top + (max_h - h) / 2.0
    else:
        h = max_h
        w = max_h * aspect
        x = left + (max_w - w) / 2.0
        y = top
    slide.shapes.add_picture(str(image_path), Inches(x), Inches(y), Inches(w), Inches(h))


def _add_styled_table(
    slide: Any,
    left: float,
    top: float,
    width: float,
    height: float,
    headers: list[str],
    rows: list[list[str]],
    col_widths: list[float] | None = None,
    font_size: int = 10.5,
) -> None:
    shape = slide.shapes.add_table(
        len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height)
    )
    table = shape.table
    if col_widths:
        for i, cw in enumerate(col_widths):
            table.columns[i].width = Inches(cw)

    for c_idx, h_text in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        run = p.add_run()
        run.text = h_text
        run.font.name = FONT_NAME
        run.font.size = Pt(font_size)
        run.font.bold = True
        run.font.color.rgb = WHITE

    for r_idx, row in enumerate(rows):
        bg_c = WHITE if r_idx % 2 == 0 else RGBColor(241, 245, 249)
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx + 1, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg_c
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            run = p.add_run()
            run.text = str(val)
            run.font.name = FONT_NAME
            run.font.size = Pt(font_size)
            run.font.bold = c_idx == 0
            run.font.color.rgb = TEXT_DARK


def build_presentation(
    project_root: Path,
    presenter_name: str,
    department: str,
    email_id: str,
    college_name: str,
    github_url: str,
    screenshots: list[Path],
    output_path: Path,
) -> Path:
    """Create the 18-slide Anime Analytics PowerPoint report."""
    results_path = project_root / "backend" / "data" / "analysis_results.json"
    results: dict[str, Any] = json.loads(results_path.read_text(encoding="utf-8"))
    charts_dir = project_root / "frontend" / "assets" / "charts"

    audit = results["cleaning_audit"]
    desc = results["descriptive"]
    kpis = desc["kpis"]
    diag = results["diagnostic"]
    stat = results["statistical"]

    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank_layout = prs.slide_layouts[6]
    total_slides = 18

    # ------------------------------------------------------------------
    # SLIDE 1: Cover Page with College, Presenter, Title, Objective, Path & GitHub
    # ------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank_layout)
    _set_slide_bg(s1, NAVY)
    _add_rect(s1, 0, 0, 0.28, 7.5, CYAN, rounded=False)
    _add_rect(s1, 0.28, 0, 0.08, 7.5, INDIGO, rounded=False)

    _add_rect(s1, 0.8, 0.42, 6.2, 0.38, DARK_CARD, line_color=CYAN)
    _add_textbox(
        s1, 0.92, 0.48, 5.95, 0.28,
        college_name.upper(),
        font_size=10.5, bold=True, color=CYAN,
    )

    _add_textbox(
        s1, 0.8, 0.92, 11.8, 0.78,
        "ANIME ANALYTICS",
        font_size=38, bold=True, color=WHITE,
    )
    _add_textbox(
        s1, 0.8, 1.66, 11.8, 0.48,
        "End-to-End Industry Data Analysis, Statistical Modeling & Interactive Dashboard",
        font_size=17, bold=False, color=LIGHT_MUTED,
    )

    # Required Details Card on Page 1
    _add_rect(s1, 0.8, 2.28, 11.75, 4.68, DARK_CARD, line_color=RGBColor(51, 65, 85))

    fields_s1 = [
        (
            "1. NAME, DEPARTMENT, COLLEGE & EMAIL ID",
            f"Name: {presenter_name}   |   Department: {department}\n"
            f"Email ID: {email_id}   |   Institution: {college_name}",
        ),
        ("2. PROJECT TITLE", "Anime Analytics — Complete Data Analysis & Interactive Dashboard Development"),
        (
            "3. PROJECT OBJECTIVE",
            "Analyze the anime industry catalog (19,311 raw records / 16,216 unique titles) to uncover rating drivers, "
            "audience engagement patterns, genre saturation vs. quality gaps, episode-format ROI, and actionable business "
            "insights via a reproducible Python pipeline and an interactive HTML5/Chart.js dashboard.",
        ),
        (
            "4. PROJECT DATASET PATH",
            r"Raw Source: d:\project 1\datasets\animes.csv   |   Project Path: Anime_Analytics\backend\data\anime.csv",
        ),
        (
            "5. GITHUB REPOSITORY",
            github_url,
        ),
    ]
    y_cursor = 2.44
    for label, val in fields_s1:
        _add_textbox(s1, 1.08, y_cursor, 11.2, 0.24, label, font_size=9.5, bold=True, color=CYAN)
        _add_textbox(s1, 1.08, y_cursor + 0.22, 11.2, 0.58, val, font_size=11.5, bold=(label.startswith("2.") or label.startswith("5.")), color=WHITE)
        y_cursor += 0.98 if "3." in label else 0.84

    _add_textbox(
        s1, 0.8, 7.08, 11.75, 0.3,
        f"Slide 1 of {total_slides}  |  {college_name}  |  {github_url}",
        font_size=9.5, color=LIGHT_MUTED, align=PP_ALIGN.RIGHT,
    )

    # ------------------------------------------------------------------
    # SLIDE 2: Executive Summary & Core Catalog KPIs
    # ------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank_layout)
    _add_header_footer(
        s2,
        "Executive Summary & Catalog KPIs",
        "High-level scale, quality, and audience metrics across the deduplicated catalog",
        2, total_slides,
    )
    kpi_cards = [
        ("UNIQUE ANIME", f"{kpis['total_unique_anime']:,}", f"From {audit['raw_rows']:,} raw rows", BLUE),
        ("MEAN / MEDIAN SCORE", f"{kpis['mean_score']:.2f} / {kpis['median_score']:.2f}", f"{kpis['scored_anime_count']:,} scored titles", EMERALD),
        ("TOTAL MEMBERS", f"{kpis['total_members_sum']/1e6:.1f}M", f"Median: {kpis['median_members']:,} / title", INDIGO),
        ("HIDDEN GEMS", f"{kpis['hidden_gems_count']:,}", "Top-quartile score, lower hype", AMBER),
        ("CATALOG COVERAGE", f"{kpis['year_min']}–{kpis['year_max']}", f"{kpis['unique_genres']} distinct genres", CYAN),
    ]
    for i, (lbl, val, sub, accent) in enumerate(kpi_cards):
        cx = 0.55 + i * 2.48
        _add_rect(s2, cx, 1.35, 2.32, 1.55, WHITE, line_color=BORDER)
        _add_rect(s2, cx, 1.35, 2.32, 0.08, accent, rounded=False)
        _add_textbox(s2, cx + 0.12, 1.52, 2.08, 0.25, lbl, font_size=9, bold=True, color=TEXT_MUTED)
        _add_textbox(s2, cx + 0.12, 1.82, 2.08, 0.5, val, font_size=22, bold=True, color=TEXT_DARK)
        _add_textbox(s2, cx + 0.12, 2.42, 2.08, 0.3, sub, font_size=9.5, color=accent, bold=True)

    _add_rect(s2, 0.55, 3.15, 12.23, 3.7, WHITE, line_color=BORDER)
    _add_textbox(s2, 0.8, 3.3, 11.7, 0.35, "Key Executive Takeaways", font_size=15, bold=True, color=NAVY)
    _add_bullets(
        s2, 0.8, 3.75, 11.7, 2.95,
        [
            ("Deterministic Data Hygiene:", "Resolved 3,095 duplicate UID records (including 304 snapshot-drift rows) without discarding valid unranked/unscored catalog entries."),
            ("Quality vs. Visibility Gap:", "Community size (log_members) correlates strongly with score (Spearman rho = 0.6817), yet 1,317 Hidden Gems achieve top-quartile ratings with modest visibility."),
            ("Optimal Broadcast Formats:", "2-Cour (14–26 ep) achieves the highest mean score (6.81), while 1-Cour (7–13 ep) captures peak median reach (24,427.5 members)."),
            ("Multi-Genre Synergy:", "Titles spanning 3+ genres achieve a 6.76 median score vs. 5.94 for 1–2 genres (Mann-Whitney U p < 1e-300)."),
            ("Predictive & Cluster Modeling:", "Random Forest predicts score with RMSE = 0.624 (R² = 0.587), and K-Means (k=4) segments the catalog into four actionable archetypes."),
        ],
        font_size=12.5,
    )

    # ------------------------------------------------------------------
    # SLIDE 3: Industry Domain Context & Business Objectives
    # ------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank_layout)
    _add_header_footer(
        s3,
        "Industry Domain Context & Business Objectives",
        "Aligning anime licensing and production economics with analytical goals",
        3, total_slides,
    )
    _add_rect(s3, 0.55, 1.35, 5.2, 5.5, WHITE, line_color=BORDER)
    _add_textbox(s3, 0.8, 1.52, 4.7, 0.35, "Anime Industry Dynamics", font_size=15, bold=True, color=NAVY)
    _add_bullets(
        s3, 0.8, 1.98, 4.7, 4.6,
        [
            ("Broadcast Cour Structure:", "Series are commissioned in 12–13 ep (1-cour) or 24–26 ep (2-cour) blocks with high upfront capital commitment."),
            ("Seasonal Premieres:", "Four annual broadcast windows (Winter, Spring, Summer, Fall) drive intense competition for viewer share."),
            ("Popularity vs. Score:", "Watchlist size (members) measures reach/hype, whereas score reflects critical viewer satisfaction."),
            ("Long-Tail Catalog ROI:", "Under-discovered Hidden Gems improve platform retention at far lower licensing cost than saturated blockbusters."),
        ],
        font_size=11.5,
    )

    _add_styled_table(
        s3, 6.0, 1.35, 6.78, 5.5,
        ["Obj ID", "Business Objective", "Target Outcome", "Success Metric"],
        [
            ["BO-1", "Catalog Benchmarking", "Deduplicated quality & reach baselines", "Mean/median score, weighted score"],
            ["BO-2", "Genre & Hybrid Strategy", "Spot oversupplied vs. high-ROI niches", "Genre share %, mean score, pair uplift"],
            ["BO-3", "Engagement & Discovery", "Separate hype from critical acclaim", "4 strategic quadrants, Spearman rho"],
            ["BO-4", "Format & Release ROI", "Optimize episode counts & era planning", "Episode-tier & decade trends"],
            ["BO-5", "Interactive BI Delivery", "Self-service explorer for decision makers", "HTML5/Chart.js live dashboard"],
        ],
        col_widths=[0.8, 1.85, 2.25, 1.88],
        font_size=10.5,
    )

    # ------------------------------------------------------------------
    # SLIDE 4: Business Problems & 6 Question Categories
    # ------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank_layout)
    _add_header_footer(
        s4,
        "Business Problems & Analytical Question Framework",
        "Six core industry pain points mapped to 18 structured business questions",
        4, total_slides,
    )
    _add_styled_table(
        s4, 0.55, 1.35, 6.1, 5.5,
        ["ID", "Core Business Problem", "Resolution"],
        [
            ["BP-1", "3,095 duplicate scrape rows & snapshot drift", "UID dedup keeping max members"],
            ["BP-2", "Popularity vs. score misalignment (hype traps)", "Quadrants & rank divergence"],
            ["BP-3", "Genre saturation (Comedy/Action) vs. demand", "Multi-label genre explosion"],
            ["BP-4", "Uncertain 1-cour vs. 2-cour episode ROI", "6 episode-tier comparisons"],
            ["BP-5", "Heterogeneous aired strings & null ranked", "Regex parsing & missing flags"],
            ["BP-6", "Static notebooks inaccessible to managers", "Interactive BI web dashboard"],
        ],
        col_widths=[0.65, 3.05, 2.4],
        font_size=10.5,
    )

    _add_rect(s4, 6.9, 1.35, 5.88, 5.5, WHITE, line_color=BORDER)
    _add_textbox(s4, 7.15, 1.52, 5.4, 0.35, "6 Business Question Categories (BQ-01 to BQ-18)", font_size=14, bold=True, color=NAVY)
    _add_bullets(
        s4, 7.15, 1.98, 5.4, 4.6,
        [
            ("1. Anime Performance Analysis:", "Catalog baselines, leaderboards, K-Means archetypes."),
            ("2. Genre Analysis:", "Supply share vs. quality, reach, 2-genre synergies."),
            ("3. Audience Engagement Analysis:", "Membership concentration, synopsis depth, Hentai vs. mainstream."),
            ("4. Rating & Popularity Analysis:", "Score normality, correlations, Hidden Gems vs. Polarizers."),
            ("5. Episode & Release Analysis:", "Episode format ROI, 1917–2021 trends, seasonal cadence."),
            ("6. Growth & Recommendations:", "Licensing shortlists, studio greenlight strategy, BI governance."),
        ],
        font_size=11.5,
    )

    # ------------------------------------------------------------------
    # SLIDE 5: System Architecture & End-to-End Data Flow
    # ------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank_layout)
    _add_header_footer(
        s5,
        "System Architecture & End-to-End Data Flow",
        "Decoupled Python ETL, statistical modeling, and zero-server interactive frontend",
        5, total_slides,
    )
    stages = [
        ("1. Raw Ingestion", "anime.csv\n19,311 rows\n12 columns", BLUE),
        ("2. Cleaning", "UID dedup\n16,216 unique\nMissing flags", CYAN),
        ("3. Transform", "Regex aired\n43 genres\nLog scales", INDIGO),
        ("4. Features", "Weighted score\nQuadrants\nEpisode tiers", EMERALD),
        ("5. Analytics", "Descriptive\nDiagnostic\nStats & ML", AMBER),
        ("6. Delivery", "8 PNG charts\nJSON/JS bundle\nHTML5 BI UI", NAVY),
    ]
    for i, (st_title, st_body, st_col) in enumerate(stages):
        sx = 0.55 + i * 2.08
        _add_rect(s5, sx, 1.55, 1.85, 2.05, WHITE, line_color=st_col)
        _add_rect(s5, sx, 1.55, 1.85, 0.42, st_col, rounded=False)
        _add_textbox(s5, sx + 0.08, 1.62, 1.7, 0.28, st_title, font_size=11, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        _add_textbox(s5, sx + 0.1, 2.1, 1.65, 1.35, st_body, font_size=10.5, color=TEXT_DARK, align=PP_ALIGN.CENTER)
        if i < len(stages) - 1:
            _add_textbox(s5, sx + 1.85, 2.35, 0.25, 0.35, "→", font_size=16, bold=True, color=BLUE, align=PP_ALIGN.CENTER)

    _add_styled_table(
        s5, 0.55, 3.95, 12.23, 2.9,
        ["Layer / Folder", "Key Files", "Responsibility & Output Artifacts"],
        [
            ["business/", "business_requirements.md, problems, questions, scope", "Domain context, stakeholders, 18 column-mapped questions"],
            ["backend/preprocessing/", "data_cleaning.py, data_transformation.py, feature_engineering.py", "cleaned_anime.csv, anime_genres_exploded.csv, engineered_anime.csv"],
            ["backend/analysis/", "descriptive_analysis.py, diagnostic_analysis.py, statistical_analysis.py", "analysis_results.json (KPIs, hypothesis tests, regression, K-Means)"],
            ["backend/visualization/", "visualizations.py, main.py, generate_ppt.py", "8 PNG charts + dashboard_data.json / dashboard_data.js + PPT report"],
            ["frontend/", "index.html, dashboard.html, css/style.css, js/dashboard.js", "Executive landing page & live filterable 16,216-title Chart.js explorer"],
        ],
        col_widths=[2.3, 4.7, 5.23],
        font_size=10.5,
    )

    # ------------------------------------------------------------------
    # SLIDE 6: Data Cleaning & Before/After Audit
    # ------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank_layout)
    _add_header_footer(
        s6,
        "Data Cleaning & Quality Audit (Before vs. After)",
        "Non-destructive preprocessing preserving valid catalog entries with auditable flags",
        6, total_slides,
    )
    _add_styled_table(
        s6, 0.55, 1.35, 7.2, 5.5,
        ["Quality Metric", "Raw Dataset", "Cleaned Dataset", "Cleaning Action"],
        [
            ["Total Rows", f"{audit['raw_rows']:,}", f"{audit['clean_rows']:,}", "Deduplicated deterministically by UID"],
            ["Exact Duplicates", f"{audit['exact_duplicate_rows']:,}", "0", "Removed exact scrape repeats"],
            ["Conflicting Snapshots", f"{audit['conflicting_snapshot_rows']:,}", "0", "Kept max members & completeness"],
            ["Synopsis Nulls", f"{audit['raw_null_counts']['synopsis']:,}", "0 (flagged)", "has_synopsis flag + standard placeholder"],
            ["Episodes Nulls", f"{audit['raw_null_counts']['episodes']:,}", f"{audit['clean_null_counts']['episodes']:,}", "Retained NaN + has_episodes flag"],
            ["Ranked Nulls", f"{audit['raw_null_counts']['ranked']:,}", f"{audit['clean_null_counts']['ranked']:,}", "Retained NaN + is_ranked flag"],
            ["Score Nulls", f"{audit['raw_null_counts']['score']:,}", f"{audit['clean_null_counts']['score']:,}", "Retained NaN + is_scored flag"],
            ["Empty Genre '[]'", "82 raw", "0 unparsed", "Mapped to ['Unknown'] (genre_count=0)"],
            ["Non-Positive Values", "0", "0", "Validated > 0 domain invariants"],
        ],
        col_widths=[1.8, 1.15, 1.35, 2.9],
        font_size=10.2,
    )

    _add_rect(s6, 8.0, 1.35, 4.78, 5.5, WHITE, line_color=BORDER)
    _add_textbox(s6, 8.25, 1.52, 4.3, 0.35, "Diagnostic: Why is `ranked` Null?", font_size=14, bold=True, color=NAVY)
    miss = diag["missing_ranked_diagnosis"]
    _add_bullets(
        s6, 8.25, 1.98, 4.3, 4.6,
        [
            ("Total Unranked:", f"{miss['total_unranked']:,} unique titles lack official score rank."),
            ("Hentai Category:", f"{miss['unranked_with_hentai_tag']:,} titles ({miss['hentai_unranked_pct']}%) carry the Hentai tag — excluded from public rankings despite having scores."),
            ("Unscored Entries:", f"{miss['unranked_without_score']:,} titles lack a user score (e.g., upcoming or too few votes)."),
            ("Lesson:", "Blindly calling dropna() on ranked would silently erase 100% of adult titles and bias genre benchmarks."),
        ],
        font_size=11.5,
    )

    # ------------------------------------------------------------------
    # SLIDE 7: Feature Engineering & Code Implementation (Screenshot 1)
    # ------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank_layout)
    _add_header_footer(
        s7,
        "Feature Engineering Implementation (Project Screenshot 1)",
        "Domain tiers, Bayesian weighted scores, and strategic quadrants in feature_engineering.py",
        7, total_slides,
    )
    _add_rect(s7, 0.55, 1.35, 4.45, 5.5, WHITE, line_color=BORDER)
    _add_textbox(s7, 0.78, 1.52, 4.0, 0.35, "Engineered Analytical Columns", font_size=14, bold=True, color=NAVY)
    _add_bullets(
        s7, 0.78, 1.96, 4.0, 4.7,
        [
            ("episode_tier:", "6 broadcast formats (Movie/Special, OVA/Short, 1-Cour, 2-Cour, Long, Mega-Series)."),
            ("weighted_score:", "Bayesian rating WR = (v/(v+m))*R + (m/(v+m))*C (m=11,600) preventing low-sample outliers."),
            ("strategic_quadrant:", "75th-percentile split into Blockbuster, Hidden Gem, Mainstream Polarizer, Long-Tail Niche."),
            ("rank_divergence:", "popularity - ranked identifying cult classics vs. overhyped titles."),
            ("synopsis_word_count:", "Text richness metric correlated with audience engagement."),
        ],
        font_size=11,
    )
    _add_rect(s7, 5.2, 1.35, 7.58, 5.5, DARK_CARD, line_color=CYAN)
    _add_picture_fit(s7, screenshots[0], 5.3, 1.45, 7.38, 5.05)
    _add_textbox(
        s7, 5.3, 6.53, 7.38, 0.25,
        "Screenshot 1: Anime_Analytics/backend/preprocessing/feature_engineering.py in VS Code",
        font_size=9.5, color=CYAN, align=PP_ALIGN.CENTER,
    )

    # ------------------------------------------------------------------
    # SLIDE 8: Backend Pipeline Orchestration (Screenshot 3)
    # ------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank_layout)
    _add_header_footer(
        s8,
        "End-to-End Pipeline Orchestrator (Project Screenshot 3)",
        "Single-command execution in main.py connecting preprocessing, analysis, charts, and BI export",
        8, total_slides,
    )
    _add_rect(s8, 0.55, 1.35, 7.58, 5.5, DARK_CARD, line_color=CYAN)
    _add_picture_fit(s8, screenshots[2], 0.65, 1.45, 7.38, 5.05)
    _add_textbox(
        s8, 0.65, 6.53, 7.38, 0.25,
        "Screenshot 3: Anime_Analytics/backend/main.py Pipeline Orchestrator in VS Code",
        font_size=9.5, color=CYAN, align=PP_ALIGN.CENTER,
    )

    _add_rect(s8, 8.33, 1.35, 4.45, 5.5, WHITE, line_color=BORDER)
    _add_textbox(s8, 8.55, 1.52, 4.0, 0.35, "6-Stage Pipeline Execution", font_size=14, bold=True, color=NAVY)
    _add_bullets(
        s8, 8.55, 1.98, 4.0, 4.6,
        [
            ("Step 1 – Clean:", "Reads anime.csv -> outputs cleaned_anime.csv + cleaning_audit.json."),
            ("Step 2 – Transform:", "Extracts temporal features & outputs anime_genres_exploded.csv."),
            ("Step 3 – Engineer:", "Adds Bayesian ratings, quadrants, and tiers -> engineered_anime.csv."),
            ("Step 4 – Analyze:", "Runs descriptive, diagnostic & statistical/ML modules -> analysis_results.json."),
            ("Step 5 – Visualize:", "Generates 8 high-DPI PNG charts into frontend/assets/charts/."),
            ("Step 6 – Export:", "Writes dashboard_data.json & dashboard_data.js for zero-server BI."),
        ],
        font_size=11,
    )

    # ------------------------------------------------------------------
    # SLIDE 9: EDA – Score Distribution
    # ------------------------------------------------------------------
    s9 = prs.slides.add_slide(blank_layout)
    _add_header_footer(
        s9,
        "EDA: Anime Score Distribution & Quality Tiers",
        "Chart 01 — Evaluating central tendency, dispersion, and normality across 15,875 scored titles",
        9, total_slides,
    )
    _add_rect(s9, 0.55, 1.35, 7.65, 5.5, WHITE, line_color=BORDER)
    _add_picture_fit(s9, charts_dir / "01_score_distribution.png", 0.68, 1.48, 7.4, 5.25)

    sc = desc["numeric_profiles"]["score"]
    _add_rect(s9, 8.4, 1.35, 4.38, 5.5, WHITE, line_color=BORDER)
    _add_textbox(s9, 8.62, 1.52, 3.95, 0.35, "Key Statistical Observations", font_size=14, bold=True, color=NAVY)
    _add_bullets(
        s9, 8.62, 1.98, 3.95, 4.6,
        [
            ("Central Tendency:", f"Mean = {sc['mean']:.3f}, Median = {sc['median']:.2f}, Std Dev = {sc['std']:.3f}."),
            ("Range & Quartiles:", f"Min {sc['min']} to Max {sc['max']} (Q25={sc['q25']}, Q75={sc['q75']}, P90={sc['p90']})."),
            ("Skewness & Normality:", f"Mild negative skew ({sc['skewness']}); D'Agostino test rejects strict normality (p < 0.001)."),
            ("Raw Outlier Trap:", "Quiz de Manabu Pinocchio scores 9.08 with only 90 members—Bayesian weighted_score elevates Fullmetal Alchemist: Brotherhood (9.23, 1.62M members)."),
        ],
        font_size=11.2,
    )

    # ------------------------------------------------------------------
    # SLIDE 10: Genre Supply vs. Critical Quality
    # ------------------------------------------------------------------
    s10 = prs.slides.add_slide(blank_layout)
    _add_header_footer(
        s10,
        "Genre Analysis: Catalog Supply vs. Critical Quality",
        "Chart 02 — Comparing title volume saturation against mean critical score across 43 genres",
        10, total_slides,
    )
    _add_rect(s10, 0.55, 1.35, 8.2, 5.5, WHITE, line_color=BORDER)
    _add_picture_fit(s10, charts_dir / "02_top_genres_supply_vs_quality.png", 0.65, 1.45, 8.0, 5.3)

    _add_rect(s10, 8.95, 1.35, 3.83, 5.5, WHITE, line_color=BORDER)
    _add_textbox(s10, 9.15, 1.52, 3.45, 0.35, "Genre & Pair Insights", font_size=14, bold=True, color=NAVY)
    _add_bullets(
        s10, 9.15, 1.98, 3.45, 4.6,
        [
            ("Highest Supply:", "Comedy (5,640; 34.8%) & Action (3,572; 22.0%) lead catalog volume."),
            ("Highest Quality:", "Shounen (7.00), Romance (6.92; 17.3K median members), Drama (6.90), Supernatural (6.89)."),
            ("Supply Drag:", "Music (5.69) and Kids (5.96) pull down catalog averages via promotional shorts."),
            ("Top Genre Pairs (n>=30):", "Psychological + Thriller (7.60), Mystery + Thriller (7.57), Mystery + Shounen (7.56)."),
        ],
        font_size=11,
    )

    # ------------------------------------------------------------------
    # SLIDE 11: Strategic Quadrants & Hidden Gems
    # ------------------------------------------------------------------
    s11 = prs.slides.add_slide(blank_layout)
    _add_header_footer(
        s11,
        "Rating vs. Popularity: Strategic Quadrants & Hidden Gems",
        "Chart 03 — Segmenting 15,875 scored titles at 75th percentiles (score >= 7.04, members >= 11,600)",
        11, total_slides,
    )
    _add_rect(s11, 0.55, 1.35, 7.2, 5.5, WHITE, line_color=BORDER)
    _add_picture_fit(s11, charts_dir / "03_popularity_vs_score_quadrants.png", 0.65, 1.45, 7.0, 5.3)

    quad_rows = [
        [q["quadrant"], f"{q['count']:,} ({q['share_pct']}%)", f"{q['mean_score']:.2f}" if q["mean_score"] else "—", f"{int(q['median_members']):,}"]
        for q in diag["quadrant_summary"]
    ]
    _add_styled_table(
        s11, 7.95, 1.35, 4.83, 2.75,
        ["Quadrant", "Titles", "Mean", "Med. Members"],
        quad_rows,
        col_widths=[1.78, 1.15, 0.75, 1.15],
        font_size=9.8,
    )

    _add_rect(s11, 7.95, 4.25, 4.83, 2.6, WHITE, line_color=BORDER)
    _add_textbox(s11, 8.15, 4.38, 4.45, 0.3, "Acquisition Targets & Hype Traps", font_size=12.5, bold=True, color=NAVY)
    _add_bullets(
        s11, 8.15, 4.72, 4.45, 2.05,
        [
            ("Hidden Gems:", "Bokura no Nanokakan Sensou (8.38, 9.4K members), Quanzhi Gaoshou OVA (8.31, 10.2K)."),
            ("Overhyped Outliers:", "Pupa (125K members, score 3.60) & Ousama Game (138K, score 5.12) show extreme negative rank divergence."),
        ],
        font_size=10.5,
    )

    # ------------------------------------------------------------------
    # SLIDE 12: Episode Format & Seasonal Cadence
    # ------------------------------------------------------------------
    s12 = prs.slides.add_slide(blank_layout)
    _add_header_footer(
        s12,
        "Episode Format ROI & Broadcast Season Cadence",
        "Charts 04 & 07 — Format length drives quality and reach; seasonal timing affects volume",
        12, total_slides,
    )
    _add_rect(s12, 0.55, 1.35, 6.25, 3.8, WHITE, line_color=BORDER)
    _add_picture_fit(s12, charts_dir / "04_episode_tier_performance.png", 0.65, 1.45, 6.05, 3.6)

    _add_rect(s12, 7.0, 1.35, 5.78, 3.8, WHITE, line_color=BORDER)
    _add_picture_fit(s12, charts_dir / "07_seasonal_release_patterns.png", 7.1, 1.45, 5.58, 3.6)

    _add_rect(s12, 0.55, 5.3, 12.23, 1.55, WHITE, line_color=BORDER)
    _add_bullets(
        s12, 0.78, 5.42, 11.75, 1.35,
        [
            ("Format Sweet Spot:", "2-Cour (14–26 ep) achieves peak mean score (6.807) vs. 1-ep Movies/Specials (6.115); 1-Cour (7–13 ep) leads median reach at 24,427.5 members (Kruskal H=1252.86, p=1.04e-268)."),
            ("Seasonal Consistency:", "Fall (3,880 premieres, 2,864.5 median members) leads volume, while mean scores across Winter/Spring/Summer/Fall remain tightly clustered (6.40–6.44, Kruskal p=0.328)."),
        ],
        font_size=11.2,
    )

    # ------------------------------------------------------------------
    # SLIDE 13: Historical Industry Evolution & Correlations
    # ------------------------------------------------------------------
    s13 = prs.slides.add_slide(blank_layout)
    _add_header_footer(
        s13,
        "Historical Release Evolution & Correlation Matrix",
        "Charts 05 & 06 — Five decades of output expansion paired with Spearman rank correlations",
        13, total_slides,
    )
    _add_rect(s13, 0.55, 1.35, 6.4, 3.9, WHITE, line_color=BORDER)
    _add_picture_fit(s13, charts_dir / "05_decade_industry_evolution.png", 0.65, 1.45, 6.2, 3.7)

    _add_rect(s13, 7.15, 1.35, 5.63, 3.9, WHITE, line_color=BORDER)
    _add_picture_fit(s13, charts_dir / "06_correlation_heatmap.png", 7.25, 1.45, 5.43, 3.7)

    _add_rect(s13, 0.55, 5.4, 12.23, 1.45, WHITE, line_color=BORDER)
    _add_bullets(
        s13, 0.78, 5.5, 11.75, 1.25,
        [
            ("Streaming Boom:", "Output grew 5.9x from the 1980s (1,254 titles) to the 2010s (7,433 titles), while median community reach rose from 599 to 3,527 members without quality collapse (mean 6.41)."),
            ("Top Rating Correlates:", "Spearman rho w/ score: ranked (-0.8278), log_members (+0.6817), popularity (-0.6814), genre_count (+0.4635), synopsis_word_count (+0.3515), episodes (+0.2677)."),
        ],
        font_size=11,
    )

    # ------------------------------------------------------------------
    # SLIDE 14: Statistical Hypothesis Tests & Predictive Modeling
    # ------------------------------------------------------------------
    s14 = prs.slides.add_slide(blank_layout)
    _add_header_footer(
        s14,
        "Statistical Hypothesis Testing & Predictive Regression",
        "Non-parametric inference and strict 80/20 train-test split score modeling",
        14, total_slides,
    )
    ht = stat["hypothesis_tests"]
    _add_styled_table(
        s14, 0.55, 1.35, 12.23, 2.75,
        ["Hypothesis Test", "Comparison Groups", "Statistic", "p-value", "Conclusion (alpha = 0.05)"],
        [
            ["Kruskal-Wallis H", "Score across Episode Tiers", f"H = {ht['kruskal_score_by_episode_tier']['statistic']}", "1.04e-268", "Significant: format strongly impacts score"],
            ["Kruskal-Wallis H", "Score across Release Decades", f"H = {ht['kruskal_score_by_decade']['statistic']}", "1.10e-128", "Significant: ratings evolve across eras"],
            ["Kruskal-Wallis H", "Score across Broadcast Seasons", f"H = {ht['kruskal_score_by_season']['statistic']}", "0.3283", "Not significant: quality stable across seasons"],
            ["Mann-Whitney U", f"Multi-Genre (3+, med {ht['mannwhitney_multi_vs_narrow_genre']['multi_genre_median']}) vs 1–2 ({ht['mannwhitney_multi_vs_narrow_genre']['narrow_genre_median']})", f"U = {int(ht['mannwhitney_multi_vs_narrow_genre']['statistic']):,}", "< 1e-300", "Significant: multi-genre titles rate higher"],
            ["Mann-Whitney U", f"Mainstream (med {ht['mannwhitney_mainstream_vs_hentai']['mainstream_median']}) vs Hentai ({ht['mannwhitney_mainstream_vs_hentai']['hentai_median']})", f"U = {int(ht['mannwhitney_mainstream_vs_hentai']['statistic']):,}", "6.12e-14", "Significant: Hentai scores lower & unranked"],
        ],
        col_widths=[1.75, 4.0, 1.65, 1.3, 3.53],
        font_size=10,
    )

    reg = stat["regression_results"]
    models = reg["models"]
    _add_styled_table(
        s14, 0.55, 4.35, 6.2, 2.5,
        ["Score Regression Model (Test n=3,097)", "RMSE", "MAE", "R²"],
        [
            ["Naive Mean Baseline", f"{models['naive_mean_baseline']['rmse']}", f"{models['naive_mean_baseline']['mae']}", f"{models['naive_mean_baseline']['r2']}"],
            ["Ridge Regression (Scaled)", f"{models['ridge_regression']['rmse']}", f"{models['ridge_regression']['mae']}", f"{models['ridge_regression']['r2']}"],
            ["Random Forest Ensemble (30 Trees)", f"{models['random_forest']['rmse']}", f"{models['random_forest']['mae']}", f"{models['random_forest']['r2']}"],
        ],
        col_widths=[3.2, 1.0, 1.0, 1.0],
        font_size=10.5,
    )

    _add_rect(s14, 6.95, 4.35, 5.83, 2.5, WHITE, line_color=BORDER)
    _add_textbox(s14, 7.18, 4.48, 5.4, 0.3, "Top Random Forest Feature Importances", font_size=13, bold=True, color=NAVY)
    imp_items = [
        (f"{f['feature']}:", f"{f['importance']*100:.1f}% importance")
        for f in reg["top_feature_importances"][:5]
    ]
    _add_bullets(s14, 7.18, 4.84, 5.4, 1.9, imp_items, font_size=10.8)

    # ------------------------------------------------------------------
    # SLIDE 15: Unsupervised K-Means Clustering
    # ------------------------------------------------------------------
    s15 = prs.slides.add_slide(blank_layout)
    _add_header_footer(
        s15,
        "Unsupervised Segmentation: K-Means Anime Archetypes",
        "Chart 08 — PCA 2D projection (77.29% variance) uncovering 4 distinct catalog clusters",
        15, total_slides,
    )
    _add_rect(s15, 0.55, 1.35, 6.55, 5.5, WHITE, line_color=BORDER)
    _add_picture_fit(s15, charts_dir / "08_kmeans_anime_archetypes.png", 0.65, 1.45, 6.35, 5.3)

    cl_names = {
        0: "Low-Visibility Shorts",
        1: "High-Craft Flagships",
        2: "Mid-Tier Movies/OVAs",
        3: "Long-Running Series",
    }
    cl_rows = [
        [
            f"C{c['cluster_id']}: {cl_names.get(c['cluster_id'], '')}",
            f"{c['count']:,} ({c['share_pct']}%)",
            f"{c['mean_score']:.2f}",
            f"{int(c['median_members']):,}",
            f"{c['median_episodes']:.0f}",
        ]
        for c in stat["clustering_results"]["cluster_profiles"]
    ]
    _add_styled_table(
        s15, 7.3, 1.35, 5.48, 2.85,
        ["Cluster Archetype", "Share", "Score", "Med. Mem", "Ep"],
        cl_rows,
        col_widths=[1.95, 1.25, 0.72, 0.96, 0.6],
        font_size=9.8,
    )

    _add_rect(s15, 7.3, 4.38, 5.48, 2.47, WHITE, line_color=BORDER)
    _add_textbox(s15, 7.5, 4.5, 5.1, 0.3, "Cluster Takeaways (k=4, Silhouette = 0.2897)", font_size=12.5, bold=True, color=NAVY)
    _add_bullets(
        s15, 7.5, 4.86, 5.1, 1.9,
        [
            ("Cluster 1 Flagships (20.3%):", "Highest mean score (7.37), 54.8K median members, 12 ep median, and richest genre depth (4.84 tags)."),
            ("Cluster 0 Shorts (35.5%):", "Single-episode niche shorts/PVs averaging 5.50 score and only 254 median members."),
        ],
        font_size=10.5,
    )

    # ------------------------------------------------------------------
    # SLIDE 16: Interactive Frontend Dashboard (Screenshot 2)
    # ------------------------------------------------------------------
    s16 = prs.slides.add_slide(blank_layout)
    _add_header_footer(
        s16,
        "Interactive Web Dashboard & BI Interface (Project Screenshot 2)",
        "Responsive HTML5/CSS3/Chart.js frontend dynamically connected to processed backend outputs",
        16, total_slides,
    )
    _add_rect(s16, 0.55, 1.35, 7.58, 5.5, DARK_CARD, line_color=CYAN)
    _add_picture_fit(s16, screenshots[1], 0.65, 1.45, 7.38, 5.05)
    _add_textbox(
        s16, 0.65, 6.53, 7.38, 0.25,
        "Screenshot 2: Anime_Analytics/frontend/index.html Executive Landing Page in VS Code",
        font_size=9.5, color=CYAN, align=PP_ALIGN.CENTER,
    )

    _add_rect(s16, 8.33, 1.35, 4.45, 5.5, WHITE, line_color=BORDER)
    _add_textbox(s16, 8.55, 1.52, 4.0, 0.35, "Frontend BI Capabilities", font_size=14, bold=True, color=NAVY)
    _add_bullets(
        s16, 8.55, 1.98, 4.0, 4.6,
        [
            ("Dual-Page Experience:", "index.html (executive overview + 8-chart gallery) & dashboard.html (live BI workspace)."),
            ("7 Live Filters:", "Title/synopsis search, Genre (43), Decade, Episode Tier, Quadrant, Content Segment, Min Score slider."),
            ("6 Dynamic Charts:", "Chart.js visuals updating in real time alongside 5 live KPI cards."),
            ("16,216-Title Explorer:", "Sortable table with poster thumbnails, clickable scatter points, detail modal, and CSV export."),
            ("Zero-Hardcoding Design:", "Reads generated dashboard_data.js / dashboard_data.json directly from backend/main.py."),
        ],
        font_size=10.8,
    )

    # ------------------------------------------------------------------
    # SLIDE 17: Final Live Dashboard Output (Screenshot 4)
    # ------------------------------------------------------------------
    s17_live = prs.slides.add_slide(blank_layout)
    _add_header_footer(
        s17_live,
        "Final Live Dashboard Output (Web Browser Preview)",
        "Live rendered Anime Analytics platform serving 16,216 unique titles, KPIs, and visual insights",
        17, total_slides,
    )
    _add_rect(s17_live, 0.55, 1.35, 8.2, 5.5, DARK_CARD, line_color=CYAN)
    _add_picture_fit(s17_live, screenshots[3], 0.65, 1.45, 8.0, 5.05)
    _add_textbox(
        s17_live, 0.65, 6.53, 8.0, 0.25,
        "Final Dashboard Output: Live rendered frontend/index.html running at 127.0.0.1:5501",
        font_size=9.5, color=CYAN, align=PP_ALIGN.CENTER,
    )

    _add_rect(s17_live, 8.95, 1.35, 3.83, 5.5, WHITE, line_color=BORDER)
    _add_textbox(s17_live, 9.15, 1.52, 3.45, 0.35, "Live UI Highlights", font_size=14, bold=True, color=NAVY)
    _add_bullets(
        s17_live, 9.15, 1.98, 3.45, 4.6,
        [
            ("Verified KPI Ribbon:", "Displays 16,216 unique titles, 6.346 / 6.37 score, 447.4M members, 1,317 Hidden Gems, and 1917–2021 span."),
            ("Analytical Cards:", "Summarizes data deduplication, Spearman rho (0.6817), and Random Forest R² (0.5869)."),
            ("Visual Gallery:", "Interactive lightbox chart viewer + direct navigation to filterable dashboard.html."),
            ("Source Repository:", f"Available on GitHub: {github_url}"),
        ],
        font_size=10.6,
    )

    # ------------------------------------------------------------------
    # SLIDE 18: Actionable Business Recommendations & Conclusion
    # ------------------------------------------------------------------
    s17 = prs.slides.add_slide(blank_layout)
    _add_header_footer(
        s17,
        "Strategic Business Recommendations & Conclusion",
        "Data-driven roadmap for content licensing, production greenlights, and platform curation",
        18, total_slides,
    )
    recs = [
        (
            "1. License Hidden Gems",
            "Target the 1,317 Hidden Gems (mean score 7.37, median 3,993 members) using weighted_score >= 7.2 and positive rank_divergence to capture high retention at lower licensing cost.",
            EMERALD,
        ),
        (
            "2. Prioritize 1-Cour & 2-Cour Formats",
            "Commit new TV budgets to 7–13 ep (24.4K median reach) and 14–26 ep (peak 6.81 mean score) formats instead of saturated 1-episode specials (6.12 mean score).",
            BLUE,
        ),
        (
            "3. Greenlight Multi-Genre Hybrids",
            "Avoid single-genre Comedy saturation (5,640 titles). Pair Psychological/Mystery/Drama with Shounen or Josei (3+ genres deliver +0.82 median score uplift).",
            INDIGO,
        ),
        (
            "4. Govern Rankings & Metadata",
            "Replace raw scores with Bayesian weighted_score (m=11,600) to suppress 90-member outliers and segment unranked Hentai titles (100% null ranked) separately.",
            AMBER,
        ),
    ]
    for i, (r_title, r_body, r_col) in enumerate(recs):
        col_i = i % 2
        row_i = i // 2
        rx = 0.55 + col_i * 6.22
        ry = 1.38 + row_i * 2.25
        _add_rect(s17, rx, ry, 6.0, 2.05, WHITE, line_color=BORDER)
        _add_rect(s17, rx, ry, 0.12, 2.05, r_col, rounded=False)
        _add_textbox(s17, rx + 0.28, ry + 0.18, 5.5, 0.35, r_title, font_size=14, bold=True, color=NAVY)
        _add_textbox(s17, rx + 0.28, ry + 0.62, 5.5, 1.25, r_body, font_size=11.5, color=TEXT_DARK)

    _add_rect(s17, 0.55, 5.9, 12.23, 0.98, NAVY)
    _add_textbox(
        s17, 0.8, 6.0, 11.75, 0.78,
        f"Conclusion: Anime Analytics unites reproducible Python data engineering, rigorous non-parametric & ML modeling, "
        f"and an interactive Chart.js BI platform ({college_name}).\nGitHub: {github_url}",
        font_size=11.5, bold=False, color=WHITE,
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        prs.save(str(output_path))
        return output_path
    except PermissionError:
        fallback = output_path.with_name(f"{output_path.stem}_Final{output_path.suffix}")
        prs.save(str(fallback))
        return fallback


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Anime Analytics PowerPoint report.")
    parser.add_argument("--name", default="RAGUL R", help="Presenter full name")
    parser.add_argument(
        "--dept",
        default="B.tech INFORMATION TECHNOLOGY",
        help="Academic/org department",
    )
    parser.add_argument(
        "--email",
        default="rajentiranragul@gmail.com",
        help="Contact email ID",
    )
    parser.add_argument(
        "--college",
        default="R P Sarathy Institute of Technology",
        help="College or institution name",
    )
    parser.add_argument(
        "--github",
        default="https://github.com/Ragul-R08/anime_dashboard-_dataset",
        help="GitHub repository URL",
    )
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parents[2]
    screenshots = [
        Path(r"C:\Users\Ragul\.gemini\antigravity\brain\41768f1c-4af0-49bd-895c-27f2ab29939f\.user_uploaded\media_1797065658538_74a80d46.jpg"),
        Path(r"C:\Users\Ragul\.gemini\antigravity\brain\41768f1c-4af0-49bd-895c-27f2ab29939f\.user_uploaded\media_1797065667442_67eacaf2.jpg"),
        Path(r"C:\Users\Ragul\.gemini\antigravity\brain\41768f1c-4af0-49bd-895c-27f2ab29939f\.user_uploaded\media_1797065677657_7616b547.jpg"),
        Path(r"C:\Users\Ragul\.gemini\antigravity\brain\41768f1c-4af0-49bd-895c-27f2ab29939f\.user_uploaded\media_1797066935324_8cfee687.jpg"),
    ]
    out_file = project_root / "reports" / "Anime_Analytics_Project_Report.pptx"
    saved = build_presentation(
        project_root=project_root,
        presenter_name=args.name,
        department=args.dept,
        email_id=args.email,
        college_name=args.college,
        github_url=args.github,
        screenshots=screenshots,
        output_path=out_file,
    )
    print(f"PPTX generated successfully: {saved} ({saved.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
