"""PowerPoint presentation generator for Anime Analytics.

Builds a streamlined 15-slide widescreen (16:9) project report (.pptx)
grounded in actual pipeline results, generated Matplotlib/Seaborn charts,
project screenshots, and a dedicated GitHub repository showcase slide.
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
NAVY = RGBColor(11, 17, 32)         # #0B1120
DARK_CARD = RGBColor(22, 32, 51)    # #162033
SLATE_BG = RGBColor(248, 250, 252)  # #F8FAFC
WHITE = RGBColor(255, 255, 255)
TEXT_DARK = RGBColor(15, 23, 42)    # #0F172A
TEXT_MUTED = RGBColor(71, 85, 105)  # #475569
LIGHT_MUTED = RGBColor(148, 163, 184)  # #94A3B8
BORDER = RGBColor(203, 213, 225)    # #CBD5E1
CYAN = RGBColor(56, 189, 248)       # #38BDF8
BLUE = RGBColor(37, 99, 235)        # #2563EB
INDIGO = RGBColor(99, 102, 241)     # #6366F1
EMERALD = RGBColor(16, 185, 129)    # #10B981
AMBER = RGBColor(245, 158, 11)      # #F59E0B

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
    hyperlink: str | None = None,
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
    if hyperlink:
        run.hyperlink.address = hyperlink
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
        p.space_after = Pt(6)
        p.line_spacing = 1.15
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
    _add_rect(slide, 0, 0, 13.333, 1.05, NAVY, rounded=False)
    _add_rect(slide, 0, 1.05, 13.333, 0.05, CYAN, rounded=False)
    _add_textbox(slide, 0.55, 0.14, 11.8, 0.46, title, font_size=21, bold=True, color=WHITE)
    _add_textbox(slide, 0.55, 0.62, 11.8, 0.32, subtitle, font_size=11.5, color=LIGHT_MUTED)

    _add_rect(slide, 0, 7.12, 13.333, 0.38, WHITE, line_color=BORDER, rounded=False)
    _add_textbox(
        slide, 0.55, 7.17, 9.0, 0.25,
        "Anime Analytics  |  R P Sarathy Institute of Technology  |  RAGUL R",
        font_size=9.5, color=TEXT_MUTED,
    )
    _add_textbox(
        slide, 11.2, 7.17, 1.6, 0.25,
        f"Slide {slide_num} of {total_slides}",
        font_size=9.5, bold=True, color=BLUE, align=PP_ALIGN.RIGHT,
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
    font_size: int = 10.2,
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
    """Create a focused 15-slide Anime Analytics PowerPoint report."""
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
    total_slides = 15

    # ------------------------------------------------------------------
    # SLIDE 1: Personal Information Cover ONLY (Name, College, Email, Dept)
    # ------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank_layout)
    _set_slide_bg(s1, NAVY)
    _add_rect(s1, 0, 0, 0.28, 7.5, CYAN, rounded=False)
    _add_rect(s1, 0.28, 0, 0.08, 7.5, INDIGO, rounded=False)

    _add_rect(s1, 1.15, 0.95, 11.0, 5.45, DARK_CARD, line_color=CYAN)
    _add_rect(s1, 1.15, 0.95, 11.0, 0.1, CYAN, rounded=False)

    _add_textbox(
        s1, 1.55, 1.28, 10.2, 0.35,
        "STUDENT / PRESENTER INFORMATION",
        font_size=12, bold=True, color=CYAN, align=PP_ALIGN.CENTER,
    )
    _add_textbox(
        s1, 1.55, 1.65, 10.2, 0.6,
        college_name.upper(),
        font_size=22, bold=True, color=WHITE, align=PP_ALIGN.CENTER,
    )

    personal_rows = [
        ("NAME", presenter_name),
        ("DEPARTMENT", department),
        ("COLLEGE", college_name),
        ("EMAIL ID", email_id),
    ]
    py = 2.55
    for p_label, p_val in personal_rows:
        _add_rect(s1, 1.85, py, 9.6, 0.82, RGBColor(15, 23, 42), line_color=RGBColor(51, 65, 85))
        _add_textbox(s1, 2.1, py + 0.1, 2.3, 0.6, p_label, font_size=11.5, bold=True, color=CYAN)
        _add_textbox(s1, 4.45, py + 0.1, 6.75, 0.6, p_val, font_size=15, bold=True, color=WHITE)
        py += 0.94

    _add_textbox(
        s1, 1.15, 6.95, 11.0, 0.3,
        f"Slide 1 of {total_slides}",
        font_size=9.5, color=LIGHT_MUTED, align=PP_ALIGN.RIGHT,
    )

    # ------------------------------------------------------------------
    # SLIDE 2: Project Details (Title, Objective, Dataset Path & Scope)
    # ------------------------------------------------------------------
    s2_proj = prs.slides.add_slide(blank_layout)
    _add_header_footer(
        s2_proj,
        "Project Details & Dataset Overview",
        "Project title, analytical objective, source dataset path, and technical stack",
        2, total_slides,
    )

    _add_rect(s2_proj, 0.55, 1.35, 12.23, 1.18, NAVY, line_color=CYAN)
    _add_textbox(s2_proj, 0.85, 1.48, 11.6, 0.28, "PROJECT TITLE", font_size=10, bold=True, color=CYAN)
    _add_textbox(
        s2_proj, 0.85, 1.78, 11.6, 0.58,
        "ANIME ANALYTICS — Complete Industry Data Analysis & Interactive BI Dashboard Development",
        font_size=20, bold=True, color=WHITE,
    )

    _add_rect(s2_proj, 0.55, 2.75, 12.23, 1.65, WHITE, line_color=BORDER)
    _add_rect(s2_proj, 0.55, 2.75, 0.12, 1.65, BLUE, rounded=False)
    _add_textbox(s2_proj, 0.85, 2.88, 11.6, 0.3, "PROJECT OBJECTIVE", font_size=11.5, bold=True, color=NAVY)
    _add_textbox(
        s2_proj, 0.85, 3.22, 11.6, 1.05,
        "Analyze anime industry catalog data (19,311 raw records deduplicated to 16,216 unique titles across 43 genres) "
        "to uncover critical rating drivers, audience engagement patterns, genre saturation vs. quality gaps, episode-format ROI, "
        "and actionable business recommendations through a reproducible Python pipeline and an interactive HTML5/Chart.js dashboard.",
        font_size=12.5, color=TEXT_DARK,
    )

    _add_rect(s2_proj, 0.55, 4.6, 6.45, 2.25, WHITE, line_color=BORDER)
    _add_rect(s2_proj, 0.55, 4.6, 6.45, 0.08, EMERALD, rounded=False)
    _add_textbox(s2_proj, 0.8, 4.78, 5.95, 0.3, "PROJECT DATASET PATH & SCHEMA", font_size=11.5, bold=True, color=NAVY)
    _add_bullets(
        s2_proj, 0.8, 5.15, 5.95, 1.6,
        [
            ("Raw Dataset:", r"d:\project 1\datasets\animes.csv"),
            ("Project Copy:", r"Anime_Analytics\backend\data\anime.csv"),
            ("Dimensions:", "19,311 raw rows (16,216 unique UIDs) x 12 columns (1917–2021)."),
        ],
        font_size=11,
    )

    _add_rect(s2_proj, 7.2, 4.6, 5.58, 2.25, WHITE, line_color=BORDER)
    _add_rect(s2_proj, 7.2, 4.6, 5.58, 0.08, INDIGO, rounded=False)
    _add_textbox(s2_proj, 7.45, 4.78, 5.1, 0.3, "TECHNOLOGY STACK & DELIVERABLES", font_size=11.5, bold=True, color=NAVY)
    _add_bullets(
        s2_proj, 7.45, 5.15, 5.1, 1.6,
        [
            ("Backend & ML:", "Python 3.15, Pandas, NumPy, SciPy, Matplotlib, Seaborn."),
            ("Frontend BI:", "HTML5, CSS3, JavaScript, Chart.js 4.x (zero-server JSON/JS)."),
            ("Documentation:", "Business docs, FRD/Architecture, Jupyter Notebook & 5 MD reports."),
        ],
        font_size=11,
    )

    # ------------------------------------------------------------------
    # SLIDE 3: Executive Summary, Core KPIs & Business Objectives
    # ------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank_layout)
    _add_header_footer(
        s2,
        "Executive Summary, Catalog KPIs & Business Objectives",
        "Industry domain goals paired with verified scale and quality metrics across 16,216 unique titles",
        3, total_slides,
    )
    kpi_cards = [
        ("UNIQUE ANIME", f"{kpis['total_unique_anime']:,}", f"From {audit['raw_rows']:,} raw rows", BLUE),
        ("MEAN / MEDIAN SCORE", f"{kpis['mean_score']:.2f} / {kpis['median_score']:.2f}", f"{kpis['scored_anime_count']:,} scored titles", EMERALD),
        ("TOTAL MEMBERS", f"{kpis['total_members_sum']/1e6:.1f}M", f"Median: {kpis['median_members']:,} / title", INDIGO),
        ("HIDDEN GEMS", f"{kpis['hidden_gems_count']:,}", "Top-quartile score, lower hype", AMBER),
        ("COVERAGE", f"{kpis['year_min']}–{kpis['year_max']}", f"{kpis['unique_genres']} distinct genres", CYAN),
    ]
    for i, (lbl, val, sub, accent) in enumerate(kpi_cards):
        cx = 0.55 + i * 2.48
        _add_rect(s2, cx, 1.32, 2.32, 1.48, WHITE, line_color=BORDER)
        _add_rect(s2, cx, 1.32, 2.32, 0.08, accent, rounded=False)
        _add_textbox(s2, cx + 0.12, 1.48, 2.08, 0.24, lbl, font_size=9, bold=True, color=TEXT_MUTED)
        _add_textbox(s2, cx + 0.12, 1.76, 2.08, 0.48, val, font_size=21, bold=True, color=TEXT_DARK)
        _add_textbox(s2, cx + 0.12, 2.34, 2.08, 0.28, sub, font_size=9.5, color=accent, bold=True)

    _add_styled_table(
        s2, 0.55, 3.02, 12.23, 3.85,
        ["Obj ID", "Business Objective", "Industry Context & Target Outcome", "Key Analytical Metric"],
        [
            ["BO-1", "Catalog Benchmarking", "Deduplicated baseline across all unique titles & eras", "Mean/median score, weighted score"],
            ["BO-2", "Genre & Hybrid Strategy", "Spot oversupplied genres vs. high-rated 2-genre synergies", "Genre share %, mean score, pair uplift"],
            ["BO-3", "Engagement & Discovery", "Separate mainstream hype from sleeper hits (Hidden Gems)", "4 quadrants, Spearman rho (0.6817)"],
            ["BO-4", "Episode & Release ROI", "Compare 1-cour (7–13 ep) vs. 2-cour (14–26 ep) & specials", "Kruskal-Wallis H, decade trends"],
            ["BO-5", "Interactive BI Delivery", "Self-service explorer for licensing & curation teams", "HTML5/Chart.js live web dashboard"],
        ],
        col_widths=[0.85, 2.35, 5.55, 3.48],
        font_size=10.5,
    )

    # ------------------------------------------------------------------
    # SLIDE 4: Business Problems, Question Categories & Architecture
    # ------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank_layout)
    _add_header_footer(
        s3,
        "Business Problems, Question Framework & System Architecture",
        "6 industry pain points, 6 analytical categories, and decoupled 6-stage Python-to-Web pipeline",
        4, total_slides,
    )
    stages = [
        ("1. Raw CSV", "anime.csv\n19,311 rows", BLUE),
        ("2. Cleaning", "UID dedup\n16,216 rows", CYAN),
        ("3. Transform", "aired dates\n43 genres", INDIGO),
        ("4. Features", "Weighted score\nQuadrants", EMERALD),
        ("5. Analytics", "Stats, ML\nK-Means", AMBER),
        ("6. Delivery", "8 PNGs + JS\nBI Dashboard", NAVY),
    ]
    for i, (st_title, st_body, st_col) in enumerate(stages):
        sx = 0.55 + i * 2.08
        _add_rect(s3, sx, 1.32, 1.85, 1.55, WHITE, line_color=st_col)
        _add_rect(s3, sx, 1.32, 1.85, 0.36, st_col, rounded=False)
        _add_textbox(s3, sx + 0.08, 1.37, 1.7, 0.26, st_title, font_size=10.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        _add_textbox(s3, sx + 0.08, 1.78, 1.7, 0.98, st_body, font_size=10.5, color=TEXT_DARK, align=PP_ALIGN.CENTER)
        if i < len(stages) - 1:
            _add_textbox(s3, sx + 1.85, 1.9, 0.25, 0.35, "→", font_size=16, bold=True, color=BLUE, align=PP_ALIGN.CENTER)

    _add_styled_table(
        s3, 0.55, 3.08, 6.2, 3.82,
        ["ID", "Core Business Problem", "Analytical Fix"],
        [
            ["BP-1", "3,095 duplicate scrape rows & drift", "UID dedup keeping max members"],
            ["BP-2", "Popularity vs. score hype traps", "Quadrants & rank divergence"],
            ["BP-3", "Genre saturation vs. niche demand", "Multi-label genre explosion"],
            ["BP-4", "Uncertain 1-cour vs. 2-cour ROI", "6 episode-tier comparisons"],
            ["BP-5", "Messy aired dates & null ranked", "Regex dates & missing flags"],
            ["BP-6", "Static notebooks siloed from teams", "Live Chart.js BI dashboard"],
        ],
        col_widths=[0.65, 3.15, 2.4],
        font_size=10,
    )

    _add_rect(s3, 6.95, 3.08, 5.83, 3.82, WHITE, line_color=BORDER)
    _add_textbox(s3, 7.18, 3.22, 5.4, 0.32, "6 Business Question Categories (BQ-01–BQ-18)", font_size=13.5, bold=True, color=NAVY)
    _add_bullets(
        s3, 7.18, 3.62, 5.4, 3.18,
        [
            ("1. Anime Performance:", "Catalog baselines, leaderboards, K-Means archetypes."),
            ("2. Genre Analysis:", "Supply share vs. quality, reach, 2-genre pairings."),
            ("3. Audience Engagement:", "Membership skew, synopsis richness, Hentai vs. mainstream."),
            ("4. Rating & Popularity:", "Score normality, correlations, Hidden Gems vs. Polarizers."),
            ("5. Episode & Release:", "Format ROI, 1917–2021 trends, seasonal cadence."),
            ("6. Growth & Recommendations:", "Licensing shortlists, studio strategy, BI governance."),
        ],
        font_size=10.8,
    )

    # ------------------------------------------------------------------
    # SLIDE 5: Data Cleaning & Before/After Audit
    # ------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank_layout)
    _add_header_footer(
        s4,
        "Data Cleaning & Quality Audit (Before vs. After)",
        "Deterministic UID deduplication and non-destructive missingness governance",
        5, total_slides,
    )
    _add_styled_table(
        s4, 0.55, 1.35, 7.25, 5.5,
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
        col_widths=[1.85, 1.15, 1.35, 2.9],
        font_size=10.2,
    )

    miss = diag["missing_ranked_diagnosis"]
    _add_rect(s4, 8.0, 1.35, 4.78, 5.5, WHITE, line_color=BORDER)
    _add_textbox(s4, 8.25, 1.52, 4.3, 0.35, "Diagnostic: Why is `ranked` Null?", font_size=14, bold=True, color=NAVY)
    _add_bullets(
        s4, 8.25, 1.98, 4.3, 4.6,
        [
            ("Total Unranked:", f"{miss['total_unranked']:,} unique titles lack official score rank."),
            ("Hentai Category:", f"{miss['unranked_with_hentai_tag']:,} titles ({miss['hentai_unranked_pct']}%) carry the Hentai tag — excluded from public rankings despite having user scores."),
            ("Unscored Entries:", f"{miss['unranked_without_score']:,} titles lack a score."),
            ("Analytical Safeguard:", "Blindly calling dropna() on ranked would erase 100% of adult titles and introduce selection bias."),
        ],
        font_size=11.5,
    )

    # ------------------------------------------------------------------
    # SLIDE 6: Backend Pipeline & Feature Engineering (Screenshots 1 & 3)
    # ------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank_layout)
    _add_header_footer(
        s5,
        "Backend Feature Engineering & Pipeline Orchestrator (Screenshots 1 & 3)",
        "Constructing Bayesian ratings, strategic quadrants, and 6-stage automated execution",
        6, total_slides,
    )
    _add_rect(s5, 0.55, 1.32, 6.0, 3.85, DARK_CARD, line_color=CYAN)
    _add_picture_fit(s5, screenshots[0], 0.65, 1.4, 5.8, 3.45)
    _add_textbox(
        s5, 0.65, 4.88, 5.8, 0.24,
        "Screenshot 1: backend/preprocessing/feature_engineering.py",
        font_size=9.5, color=CYAN, align=PP_ALIGN.CENTER,
    )

    _add_rect(s5, 6.78, 1.32, 6.0, 3.85, DARK_CARD, line_color=CYAN)
    _add_picture_fit(s5, screenshots[2], 6.88, 1.4, 5.8, 3.45)
    _add_textbox(
        s5, 6.88, 4.88, 5.8, 0.24,
        "Screenshot 3: backend/main.py Pipeline Orchestrator",
        font_size=9.5, color=CYAN, align=PP_ALIGN.CENTER,
    )

    _add_rect(s5, 0.55, 5.3, 12.23, 1.56, WHITE, line_color=BORDER)
    _add_bullets(
        s5, 0.78, 5.4, 11.75, 1.38,
        [
            ("Engineered Features:", "episode_tier (6 broadcast formats), Bayesian weighted_score (m=11,600), strategic_quadrant (Q75 cutoffs), rank_divergence, and synopsis_word_count."),
            ("6-Stage Orchestration (main.py):", "Clean -> Transform & Explode Genres -> Engineer Features -> Run Descriptive/Diagnostic/Statistical ML -> Generate 8 PNGs -> Export dashboard_data.json & .js."),
        ],
        font_size=10.8,
    )

    # ------------------------------------------------------------------
    # SLIDE 7: EDA – Score Distribution (Chart 01)
    # ------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank_layout)
    _add_header_footer(
        s7,
        "EDA: Anime Score Distribution & Outlier Control",
        "Chart 01 — Evaluating central tendency, dispersion, and Bayesian score correction",
        7, total_slides,
    )
    _add_rect(s7, 0.55, 1.35, 7.65, 5.5, WHITE, line_color=BORDER)
    _add_picture_fit(s7, charts_dir / "01_score_distribution.png", 0.68, 1.48, 7.4, 5.25)

    sc = desc["numeric_profiles"]["score"]
    _add_rect(s7, 8.4, 1.35, 4.38, 5.5, WHITE, line_color=BORDER)
    _add_textbox(s7, 8.62, 1.52, 3.95, 0.35, "Key Statistical Observations", font_size=14, bold=True, color=NAVY)
    _add_bullets(
        s7, 8.62, 1.98, 3.95, 4.6,
        [
            ("Central Tendency:", f"Mean = {sc['mean']:.3f}, Median = {sc['median']:.2f}, Std Dev = {sc['std']:.3f}."),
            ("Quartiles:", f"Min {sc['min']} to Max {sc['max']} (Q25={sc['q25']}, Q75={sc['q75']}, P90={sc['p90']})."),
            ("Normality:", f"Mild negative skew ({sc['skewness']}); D'Agostino test p < 0.001."),
            ("Bayesian Correction:", "Suppresses 90-member outliers (Quiz de Manabu Pinocchio 9.08) and elevates Fullmetal Alchemist: Brotherhood (9.23, 1.62M members)."),
        ],
        font_size=11.2,
    )

    # ------------------------------------------------------------------
    # SLIDE 8: Genre Analysis & Strategic Quadrants (Charts 02 & 03)
    # ------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank_layout)
    _add_header_footer(
        s8,
        "Genre Supply vs. Quality & Strategic Quadrants",
        "Charts 02 & 03 — Oversaturated categories vs. 1,317 Hidden Gems & high-synergy pairings",
        8, total_slides,
    )
    _add_rect(s8, 0.55, 1.32, 6.25, 3.88, WHITE, line_color=BORDER)
    _add_picture_fit(s8, charts_dir / "02_top_genres_supply_vs_quality.png", 0.65, 1.42, 6.05, 3.68)

    _add_rect(s8, 6.98, 1.32, 5.8, 3.88, WHITE, line_color=BORDER)
    _add_picture_fit(s8, charts_dir / "03_popularity_vs_score_quadrants.png", 7.08, 1.42, 5.6, 3.68)

    _add_rect(s8, 0.55, 5.34, 12.23, 1.52, WHITE, line_color=BORDER)
    _add_bullets(
        s8, 0.78, 5.44, 11.75, 1.35,
        [
            ("Genre Supply vs. Quality:", "Comedy (5,640) & Action (3,572) lead volume, while Shounen (7.00), Romance (6.92), Drama (6.90) & Psychological+Thriller (7.60) lead ratings; Music (5.69) & Kids (5.96) lag."),
            ("Quadrants (Q75 Cutoffs):", "Blockbusters: 2,697 (16.6%, mean 7.64) | Hidden Gems: 1,317 (8.1%, mean 7.37, med 3,993 members) | Mainstream Polarizers: 1,272 (e.g., Pupa 3.60) | Long-Tail Niche: 10,589."),
        ],
        font_size=10.8,
    )

    # ------------------------------------------------------------------
    # SLIDE 9: Episode Format & Seasonal Cadence (Charts 04 & 07)
    # ------------------------------------------------------------------
    s9 = prs.slides.add_slide(blank_layout)
    _add_header_footer(
        s9,
        "Episode Format ROI & Broadcast Season Cadence",
        "Charts 04 & 07 — Format commitment strongly impacts ratings; premiere season affects volume",
        9, total_slides,
    )
    _add_rect(s9, 0.55, 1.35, 6.25, 3.8, WHITE, line_color=BORDER)
    _add_picture_fit(s9, charts_dir / "04_episode_tier_performance.png", 0.65, 1.45, 6.05, 3.6)

    _add_rect(s9, 7.0, 1.35, 5.78, 3.8, WHITE, line_color=BORDER)
    _add_picture_fit(s9, charts_dir / "07_seasonal_release_patterns.png", 7.1, 1.45, 5.58, 3.6)

    _add_rect(s9, 0.55, 5.3, 12.23, 1.55, WHITE, line_color=BORDER)
    _add_bullets(
        s9, 0.78, 5.42, 11.75, 1.35,
        [
            ("Format Sweet Spot:", "2-Cour (14–26 ep) achieves peak mean score (6.807) vs. 1-ep Movies/Specials (6.115); 1-Cour (7–13 ep) leads median reach at 24,427.5 members (Kruskal H=1252.86, p=1.04e-268)."),
            ("Seasonal Consistency:", "Fall (3,880 premieres, 2,864.5 median members) leads volume, while mean scores across Winter/Spring/Summer/Fall remain tightly clustered (6.40–6.44, Kruskal p=0.328)."),
        ],
        font_size=11.2,
    )

    # ------------------------------------------------------------------
    # SLIDE 10: Historical Evolution & Correlation Matrix (Charts 05 & 06)
    # ------------------------------------------------------------------
    s10 = prs.slides.add_slide(blank_layout)
    _add_header_footer(
        s10,
        "Historical Release Evolution & Correlation Matrix",
        "Charts 05 & 06 — Five decades of output expansion paired with Spearman rank correlations",
        10, total_slides,
    )
    _add_rect(s10, 0.55, 1.35, 6.4, 3.9, WHITE, line_color=BORDER)
    _add_picture_fit(s10, charts_dir / "05_decade_industry_evolution.png", 0.65, 1.45, 6.2, 3.7)

    _add_rect(s10, 7.15, 1.35, 5.63, 3.9, WHITE, line_color=BORDER)
    _add_picture_fit(s10, charts_dir / "06_correlation_heatmap.png", 7.25, 1.45, 5.43, 3.7)

    _add_rect(s10, 0.55, 5.4, 12.23, 1.45, WHITE, line_color=BORDER)
    _add_bullets(
        s10, 0.78, 5.5, 11.75, 1.25,
        [
            ("Streaming Boom:", "Output grew 5.9x from the 1980s (1,254 titles) to the 2010s (7,433 titles), while median community reach rose from 599 to 3,527 members without quality collapse (mean 6.41)."),
            ("Top Rating Correlates:", "Spearman rho w/ score: ranked (-0.8278), log_members (+0.6817), popularity (-0.6814), genre_count (+0.4635), synopsis_word_count (+0.3515), episodes (+0.2677)."),
        ],
        font_size=11,
    )

    # ------------------------------------------------------------------
    # SLIDE 11: Statistical Hypothesis Tests & Predictive Regression
    # ------------------------------------------------------------------
    s11 = prs.slides.add_slide(blank_layout)
    _add_header_footer(
        s11,
        "Statistical Hypothesis Testing & Predictive Regression",
        "Non-parametric inference and strict 80/20 train-test split score modeling",
        11, total_slides,
    )
    ht = stat["hypothesis_tests"]
    _add_styled_table(
        s11, 0.55, 1.35, 12.23, 2.75,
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
        s11, 0.55, 4.35, 6.2, 2.5,
        ["Score Regression Model (Test n=3,097)", "RMSE", "MAE", "R²"],
        [
            ["Naive Mean Baseline", f"{models['naive_mean_baseline']['rmse']}", f"{models['naive_mean_baseline']['mae']}", f"{models['naive_mean_baseline']['r2']}"],
            ["Ridge Regression (Scaled)", f"{models['ridge_regression']['rmse']}", f"{models['ridge_regression']['mae']}", f"{models['ridge_regression']['r2']}"],
            ["Random Forest Ensemble (30 Trees)", f"{models['random_forest']['rmse']}", f"{models['random_forest']['mae']}", f"{models['random_forest']['r2']}"],
        ],
        col_widths=[3.2, 1.0, 1.0, 1.0],
        font_size=10.5,
    )

    _add_rect(s11, 6.95, 4.35, 5.83, 2.5, WHITE, line_color=BORDER)
    _add_textbox(s11, 7.18, 4.48, 5.4, 0.3, "Top Random Forest Feature Importances", font_size=13, bold=True, color=NAVY)
    imp_items = [
        (f"{f['feature']}:", f"{f['importance']*100:.1f}% importance")
        for f in reg["top_feature_importances"][:5]
    ]
    _add_bullets(s11, 7.18, 4.84, 5.4, 1.9, imp_items, font_size=10.8)

    # ------------------------------------------------------------------
    # SLIDE 12: Unsupervised K-Means Clustering (Chart 08)
    # ------------------------------------------------------------------
    s12 = prs.slides.add_slide(blank_layout)
    _add_header_footer(
        s12,
        "Unsupervised Segmentation: K-Means Anime Archetypes",
        "Chart 08 — PCA 2D projection (77.29% variance) uncovering 4 distinct catalog clusters",
        12, total_slides,
    )
    _add_rect(s12, 0.55, 1.35, 6.55, 5.5, WHITE, line_color=BORDER)
    _add_picture_fit(s12, charts_dir / "08_kmeans_anime_archetypes.png", 0.65, 1.45, 6.35, 5.3)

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
        s12, 7.3, 1.35, 5.48, 2.85,
        ["Cluster Archetype", "Share", "Score", "Med. Mem", "Ep"],
        cl_rows,
        col_widths=[1.95, 1.25, 0.72, 0.96, 0.6],
        font_size=9.8,
    )

    _add_rect(s12, 7.3, 4.38, 5.48, 2.47, WHITE, line_color=BORDER)
    _add_textbox(s12, 7.5, 4.5, 5.1, 0.3, "Cluster Takeaways (k=4, Silhouette = 0.2897)", font_size=12.5, bold=True, color=NAVY)
    _add_bullets(
        s12, 7.5, 4.86, 5.1, 1.9,
        [
            ("Cluster 1 Flagships (20.3%):", "Highest mean score (7.37), 54.8K median members, 12 ep median, and richest genre depth (4.84 tags)."),
            ("Cluster 0 Shorts (35.5%):", "Single-episode niche shorts/PVs averaging 5.50 score and only 254 median members."),
        ],
        font_size=10.5,
    )

    # ------------------------------------------------------------------
    # SLIDE 13: Interactive Frontend Code & Architecture (Screenshot 2)
    # ------------------------------------------------------------------
    s13 = prs.slides.add_slide(blank_layout)
    _add_header_footer(
        s13,
        "Interactive Frontend Dashboard Architecture (Screenshot 2)",
        "Responsive HTML5/CSS3/Chart.js frontend dynamically connected to processed backend outputs",
        13, total_slides,
    )
    _add_rect(s13, 0.55, 1.35, 7.58, 5.5, DARK_CARD, line_color=CYAN)
    _add_picture_fit(s13, screenshots[1], 0.65, 1.45, 7.38, 5.05)
    _add_textbox(
        s13, 0.65, 6.53, 7.38, 0.25,
        "Screenshot 2: Anime_Analytics/frontend/index.html Source in VS Code",
        font_size=9.5, color=CYAN, align=PP_ALIGN.CENTER,
    )

    _add_rect(s13, 8.33, 1.35, 4.45, 5.5, WHITE, line_color=BORDER)
    _add_textbox(s13, 8.55, 1.52, 4.0, 0.35, "Frontend BI Capabilities", font_size=14, bold=True, color=NAVY)
    _add_bullets(
        s13, 8.55, 1.98, 4.0, 4.6,
        [
            ("Dual-Page UI:", "index.html (executive overview + 8-chart gallery) & dashboard.html (live BI explorer)."),
            ("7 Live Filters:", "Title search, Genre (43), Decade, Episode Tier, Quadrant, Segment, Min Score slider."),
            ("6 Dynamic Charts:", "Chart.js visuals updating in real time alongside 5 live KPI cards."),
            ("16,216-Title Explorer:", "Sortable table, poster thumbnails, detail modal & CSV export."),
            ("Zero Hardcoding:", "Powered directly by backend-generated dashboard_data.js / .json."),
        ],
        font_size=10.8,
    )

    # ------------------------------------------------------------------
    # SLIDE 14: Final Live Dashboard & Business Recommendations (Screenshot 4)
    # ------------------------------------------------------------------
    s14 = prs.slides.add_slide(blank_layout)
    _add_header_footer(
        s14,
        "Final Live Dashboard Output & Business Recommendations",
        "Rendered BI web platform paired with four actionable data-driven industry recommendations",
        14, total_slides,
    )
    _add_rect(s14, 0.55, 1.35, 7.58, 5.5, DARK_CARD, line_color=CYAN)
    _add_picture_fit(s14, screenshots[3], 0.65, 1.45, 7.38, 5.05)
    _add_textbox(
        s14, 0.65, 6.53, 7.38, 0.25,
        "Screenshot 4: Live Rendered Frontend Dashboard (127.0.0.1:5501/Anime_Analytics/frontend/index.html)",
        font_size=9.5, color=CYAN, align=PP_ALIGN.CENTER,
    )

    _add_rect(s14, 8.33, 1.35, 4.45, 5.5, WHITE, line_color=BORDER)
    _add_textbox(s14, 8.55, 1.52, 4.0, 0.35, "4 Actionable Recommendations", font_size=14, bold=True, color=NAVY)
    _add_bullets(
        s14, 8.55, 1.98, 4.0, 4.65,
        [
            ("1. License Hidden Gems:", "Shortlist the 1,317 Hidden Gems (mean 7.37, med 3,993 members) via weighted_score >= 7.2."),
            ("2. Back 1-Cour & 2-Cour:", "Prioritize 7–13 ep (24.4K reach) & 14–26 ep (6.81 score) over 1-ep specials (6.12)."),
            ("3. Build Multi-Genre Hybrids:", "Pair Mystery/Drama/Psychological with Shounen or Josei (+0.82 median score uplift)."),
            ("4. Govern Score Bias:", "Use Bayesian weighted_score (m=11,600) and isolate unranked Hentai titles."),
        ],
        font_size=10.8,
    )

    # ------------------------------------------------------------------
    # SLIDE 15: Dedicated GitHub Repository & Project Access Page
    # ------------------------------------------------------------------
    s15 = prs.slides.add_slide(blank_layout)
    _set_slide_bg(s15, NAVY)
    _add_rect(s15, 0, 0, 0.28, 7.5, CYAN, rounded=False)
    _add_rect(s15, 0.28, 0, 0.08, 7.5, INDIGO, rounded=False)

    _add_rect(s15, 0.85, 0.6, 3.8, 0.38, DARK_CARD, line_color=CYAN)
    _add_textbox(
        s15, 0.98, 0.66, 3.55, 0.26,
        "SOURCE CODE & REPOSITORY ACCESS",
        font_size=10, bold=True, color=CYAN,
    )

    _add_textbox(
        s15, 0.85, 1.15, 11.6, 0.65,
        "GitHub Repository & Reproducibility Guide",
        font_size=30, bold=True, color=WHITE,
    )
    _add_textbox(
        s15, 0.85, 1.82, 11.6, 0.42,
        "Full Python ETL pipeline, Jupyter notebook, datasets, technical docs, PowerPoint report & interactive dashboard",
        font_size=14, color=LIGHT_MUTED,
    )

    # Clickable GitHub URL Card
    _add_rect(s15, 0.85, 2.52, 11.6, 1.45, DARK_CARD, line_color=CYAN)
    _add_textbox(
        s15, 1.15, 2.68, 11.0, 0.28,
        "OFFICIAL GITHUB REPOSITORY LINK (CLICKABLE)",
        font_size=10.5, bold=True, color=CYAN,
    )
    _add_textbox(
        s15, 1.15, 3.04, 11.0, 0.55,
        github_url,
        font_size=21, bold=True, color=WHITE, hyperlink=github_url,
    )
    _add_textbox(
        s15, 1.15, 3.6, 11.0, 0.26,
        f"Clone Command:  git clone {github_url}.git",
        font_size=10.5, color=LIGHT_MUTED,
    )

    # Two Info Cards below
    _add_rect(s15, 0.85, 4.25, 5.65, 2.45, DARK_CARD, line_color=RGBColor(51, 65, 85))
    _add_textbox(s15, 1.1, 4.42, 5.15, 0.32, "Repository Contents", font_size=13.5, bold=True, color=CYAN)
    _add_bullets(
        s15, 1.1, 4.82, 5.15, 1.75,
        [
            ("backend/:", "Preprocessing, analysis, ML & visualization scripts."),
            ("frontend/:", "index.html, dashboard.html, Chart.js & live JSON."),
            ("business/ & documents/:", "BRD, scope, FRD, data flow & architecture."),
            ("reports/:", "5 analytical MD reports + 15-slide PPTX deck."),
        ],
        font_size=10.5, text_color=WHITE, accent_color=CYAN,
    )

    _add_rect(s15, 6.8, 4.25, 5.65, 2.45, DARK_CARD, line_color=RGBColor(51, 65, 85))
    _add_textbox(s15, 7.05, 4.42, 5.15, 0.32, "Project Author & Institution", font_size=13.5, bold=True, color=CYAN)
    _add_bullets(
        s15, 7.05, 4.82, 5.15, 1.75,
        [
            ("Name:", presenter_name),
            ("Department:", department),
            ("Institution:", college_name),
            ("Email ID:", email_id),
        ],
        font_size=11, text_color=WHITE, accent_color=EMERALD,
    )

    _add_textbox(
        s15, 0.85, 7.02, 11.6, 0.28,
        f"Slide {total_slides} of {total_slides}  |  Thank You!  |  {github_url}",
        font_size=9.5, color=LIGHT_MUTED, align=PP_ALIGN.RIGHT,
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
