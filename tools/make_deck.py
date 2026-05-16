from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.units import inch
from reportlab.pdfgen.canvas import Canvas


REPO_ROOT = Path(__file__).resolve().parents[1]
DATASET_PATH = REPO_ROOT / "dataset" / "weather_data.csv"
REPORT_DIR = REPO_ROOT / "report"

PROJECT_META = {
    "student_name": "Satyam Keshari",
    "enrollment_no": "2301330100179",
    "institute": "Noida Institute of Engineering and Technology, Greater Noida",
    "degree": "B.Tech (Computer Science & Engineering)",
    "project_type": "Advanced Project / Final Year Project",
}


@dataclass(frozen=True)
class Theme:
    bg: RGBColor = RGBColor(0x0B, 0x12, 0x20)
    card: RGBColor = RGBColor(0x14, 0x1B, 0x2B)
    stroke: RGBColor = RGBColor(0x2A, 0x33, 0x49)
    text: RGBColor = RGBColor(0xF2, 0xF5, 0xFF)
    muted: RGBColor = RGBColor(0xB7, 0xC0, 0xD8)
    primary: RGBColor = RGBColor(0x7C, 0x5C, 0xFF)
    accent: RGBColor = RGBColor(0x00, 0xD4, 0xFF)
    ok: RGBColor = RGBColor(0x2E, 0xE5, 0x9D)
    warn: RGBColor = RGBColor(0xFF, 0xB0, 0x20)
    danger: RGBColor = RGBColor(0xFF, 0x4D, 0x6D)


THEME = Theme()


def _ensure_dirs() -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)


def _load_df() -> pd.DataFrame:
    df = pd.read_csv(DATASET_PATH)
    df["date"] = pd.to_datetime(df["date"])
    return df


def _make_charts(df: pd.DataFrame) -> dict[str, Path]:
    out: dict[str, Path] = {}

    # 1) Monthly avg temp trend (multi-city)
    temp = df.copy()
    temp["month"] = temp["date"].dt.to_period("M").dt.to_timestamp()
    g = temp.groupby(["city", "month"], as_index=False)["avg_temp"].mean()
    plt.figure(figsize=(12, 5))
    for city, sub in g.groupby("city"):
        sub = sub.sort_values("month")
        plt.plot(sub["month"], sub["avg_temp"], linewidth=1.5, label=city)
    plt.title("Monthly Average Temperature Trend (City-wise)")
    plt.xlabel("Month")
    plt.ylabel("Avg Temp (°C)")
    plt.grid(alpha=0.25)
    plt.legend(ncol=4, fontsize=8)
    p = REPORT_DIR / "deck_temp_trend.png"
    plt.tight_layout()
    plt.savefig(p, dpi=170)
    plt.close()
    out["temp_trend"] = p

    # 2) Rainfall distribution by season
    plt.figure(figsize=(10, 5))
    order = ["Winter", "Summer", "Monsoon", "Autumn"]
    seasons = [s for s in order if s in df["season"].unique().tolist()]
    data = [df.loc[df["season"] == s, "rainfall_mm"].values for s in seasons]
    plt.boxplot(data, tick_labels=seasons, showfliers=False)
    plt.title("Rainfall Distribution by Season")
    plt.xlabel("Season")
    plt.ylabel("Rainfall (mm)")
    plt.grid(axis="y", alpha=0.25)
    p = REPORT_DIR / "deck_rainfall_box.png"
    plt.tight_layout()
    plt.savefig(p, dpi=170)
    plt.close()
    out["rain_box"] = p

    return out


def _set_slide_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def _add_header(slide, title: str, subtitle: str | None = None) -> None:
    # Header card
    shape = slide.shapes.add_shape(
        1,  # MSO_AUTO_SHAPE_TYPE.RECTANGLE (avoid import)
        Inches(0.5),
        Inches(0.35),
        Inches(12.33),
        Inches(1.05),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = THEME.card
    shape.line.color.rgb = THEME.stroke
    shape.line.width = Pt(1)

    tf = shape.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = title
    run.font.size = Pt(28)
    run.font.bold = True
    run.font.color.rgb = THEME.text
    p.alignment = PP_ALIGN.LEFT

    if subtitle:
        p2 = tf.add_paragraph()
        p2.text = subtitle
        p2.font.size = Pt(14)
        p2.font.color.rgb = THEME.muted


def _add_bullets(slide, heading: str, bullets: list[str], x: float, y: float, w: float, h: float) -> None:
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    p0 = tf.paragraphs[0]
    p0.text = heading
    p0.font.size = Pt(18)
    p0.font.bold = True
    p0.font.color.rgb = THEME.accent
    for b in bullets:
        p = tf.add_paragraph()
        p.text = b
        p.level = 0
        p.font.size = Pt(14)
        p.font.color.rgb = THEME.text
    return None


def build_pptx(out_path: Path, charts: dict[str, Path]) -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)

    def new_slide(title: str, subtitle: str | None = None):
        slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank
        _set_slide_bg(slide, THEME.bg)
        _add_header(slide, title, subtitle)
        return slide

    # 1) Title
    s = new_slide(
        "Weather Forecasting & Analysis System",
        "Machine Learning · Flask · Interactive Dashboard · R · Tableau",
    )
    _add_bullets(
        s,
        "Student / Project Info",
        [
            f"Student: {PROJECT_META['student_name']} ({PROJECT_META['enrollment_no']})",
            f"Institute: {PROJECT_META['institute']}",
            f"Program: {PROJECT_META['degree']}",
            f"Type: {PROJECT_META['project_type']}",
            "City-wise Indian weather dataset → insights + predictions.",
            "Locally runnable demo for viva & portfolio.",
        ],
        x=0.7,
        y=1.7,
        w=12.0,
        h=2.2,
    )

    # 2) Problem + Need
    s = new_slide("Problem Statement & Need")
    _add_bullets(
        s,
        "Problem",
        [
            "Raw weather values are available, but not connected with trends + prediction + interactive UI in one system.",
            "Academic evaluation needs both technical depth and strong presentation.",
        ],
        x=0.7,
        y=1.65,
        w=6.1,
        h=5.5,
    )
    _add_bullets(
        s,
        "Need",
        [
            "Unified dashboard for analysis + forecasting.",
            "City/season/date filters for quick comparison.",
            "Visual map + report-ready outputs (R/Tableau).",
        ],
        x=7.0,
        y=1.65,
        w=5.9,
        h=5.5,
    )

    # 3) Objectives
    s = new_slide("Objectives")
    _add_bullets(
        s,
        "What we built",
        [
            "City-wise dashboard with cards, charts, table and interactive map.",
            "Predict average temperature (Linear Regression).",
            "Predict rainfall probability (Random Forest Regressor).",
            "Generate R graphs and provide Tableau dashboard steps.",
        ],
        x=0.7,
        y=1.65,
        w=12.0,
        h=5.6,
    )

    # 4) Architecture
    s = new_slide("System Architecture")
    _add_bullets(
        s,
        "Layered design",
        [
            "Dataset layer: CSV weather records.",
            "ML layer: preprocessing + train + predict.",
            "Backend layer: Flask APIs serving JSON payloads.",
            "Frontend layer: modern dashboard UI.",
            "Visualization layer: R charts + Tableau dashboard.",
        ],
        x=0.7,
        y=1.65,
        w=12.0,
        h=5.6,
    )

    # 5) Dataset
    s = new_slide("Dataset")
    _add_bullets(
        s,
        "CSV fields (used in ML + dashboard)",
        [
            "date (YYYY-MM-DD), city, season",
            "avg_temp (target for temperature model)",
            "rainfall_mm (used to derive rainfall probability)",
            "humidity, wind_speed (predictive features)",
        ],
        x=0.7,
        y=1.65,
        w=12.0,
        h=5.6,
    )

    # 6) Feature Engineering
    s = new_slide("Feature Engineering & Preprocessing")
    _add_bullets(
        s,
        "Key transformations",
        [
            "date → month, day-of-year",
            "is_weekend flag",
            "city + season → one-hot encoding",
            "rainfall_mm → rainfall_probability (0–100%)",
        ],
        x=0.7,
        y=1.65,
        w=12.0,
        h=5.6,
    )

    # 7) ML Models
    s = new_slide("Machine Learning Models")
    _add_bullets(
        s,
        "Models used",
        [
            "Temperature: Linear Regression (simple, explainable).",
            "Rainfall probability: Random Forest Regressor (non-linear patterns).",
            "Evaluation: MAE and R² on train/test split.",
        ],
        x=0.7,
        y=1.65,
        w=12.0,
        h=3.0,
    )
    # Add charts
    s.shapes.add_picture(str(charts["temp_trend"]), Inches(0.7), Inches(4.05), height=Inches(3.0))

    # 8) Frontend Dashboard
    s = new_slide("Frontend Dashboard (Modern UI)")
    _add_bullets(
        s,
        "UI components",
        [
            "Filters: city, season, date, forecast window.",
            "KPI cards: current values + next-day predictions + alert.",
            "Trend chart: predicted temperature + rain probability.",
            "Forecast table: multi-day forecast view.",
        ],
        x=0.7,
        y=1.65,
        w=6.2,
        h=5.6,
    )
    s.shapes.add_picture(str(charts["rain_box"]), Inches(7.0), Inches(2.05), height=Inches(4.8))

    # 9) Advanced Map
    s = new_slide("Advanced Map (Interactive)")
    _add_bullets(
        s,
        "Map behavior",
        [
            "Leaflet-based map with city markers (lat/lon).",
            "Marker color shows alert level: Normal / Warning / Danger.",
            "City search → city becomes active, marker highlighted, dashboard updates.",
        ],
        x=0.7,
        y=1.65,
        w=12.0,
        h=5.6,
    )

    # 10) APIs
    s = new_slide("Backend APIs (Flask)")
    _add_bullets(
        s,
        "Routes",
        [
            "GET / → dashboard page",
            "GET /api/metadata → cities, seasons, date range, model metrics",
            "GET /api/dashboard?city=...&season=...&date=...&days=... → full dashboard JSON",
        ],
        x=0.7,
        y=1.65,
        w=12.0,
        h=5.6,
    )

    # 11) R + Tableau
    s = new_slide("R & Tableau Integration")
    _add_bullets(
        s,
        "R (ggplot2)",
        [
            "Generates report-ready images (temperature trend, rainfall distribution).",
            "Saved into report/ folder for documentation/presentation use.",
        ],
        x=0.7,
        y=1.65,
        w=6.1,
        h=5.6,
    )
    _add_bullets(
        s,
        "Tableau",
        [
            "Connect to dataset/weather_data.csv directly.",
            "Build city-wise charts + filters + dashboard storytelling.",
        ],
        x=7.0,
        y=1.65,
        w=5.9,
        h=5.6,
    )

    # 12) Testing + Results + Future
    s = new_slide("Testing, Results & Future Scope")
    _add_bullets(
        s,
        "Testing",
        [
            "API responses validated (metadata + dashboard payload).",
            "ML service initialization and prediction checks.",
            "Frontend: filters, hover/click, map interactions.",
        ],
        x=0.7,
        y=1.65,
        w=6.1,
        h=5.6,
    )
    _add_bullets(
        s,
        "Future scope",
        [
            "Integrate live weather API.",
            "Bigger public dataset + better models (XGBoost/Prophet/LSTM).",
            "Export PDF/report from dashboard + role-based views.",
        ],
        x=7.0,
        y=1.65,
        w=5.9,
        h=5.6,
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))


def build_pdf(out_path: Path, charts: dict[str, Path]) -> None:
    # Simple slide-like PDF, one page per topic.
    pagesize = landscape(letter)
    c = Canvas(str(out_path), pagesize=pagesize)
    W, H = pagesize

    def page(title: str, bullets: list[str], img: Path | None = None):
        c.setFillColorRGB(0x0B / 255, 0x12 / 255, 0x20 / 255)
        c.rect(0, 0, W, H, fill=1, stroke=0)

        c.setFillColorRGB(1, 1, 1)
        c.setFont("Helvetica-Bold", 26)
        c.drawString(0.7 * inch, H - 0.9 * inch, title)

        c.setFont("Helvetica", 14)
        y = H - 1.5 * inch
        for b in bullets:
            c.drawString(0.9 * inch, y, f"• {b}")
            y -= 0.35 * inch
            if y < 1.2 * inch:
                break

        if img and img.exists():
            # Fit image into a box
            img_w = W - 1.4 * inch
            img_h = 3.2 * inch
            c.drawImage(str(img), 0.7 * inch, 0.7 * inch, width=img_w, height=img_h, preserveAspectRatio=True, anchor="c")

        c.showPage()

    page(
        "Weather Forecasting & Analysis System",
        [
            "City-wise Indian weather analytics + predictions",
            "ML: Linear Regression (temperature), Random Forest (rain probability)",
            "Flask APIs + modern dashboard + map",
            "R graphs + Tableau dashboard steps",
        ],
    )
    page(
        "Problem Statement & Need",
        [
            "Weather values are available but not integrated with trends + prediction + UI in one local system",
            "Project requires technical depth and strong presentation for viva",
            "Unified dashboard makes analysis faster and clearer",
        ],
    )
    page(
        "System Architecture",
        [
            "Dataset layer: CSV weather records",
            "ML layer: preprocess, train, predict",
            "Backend: Flask routes returning JSON",
            "Frontend: filters, cards, charts, table, map",
            "Visualization: R + Tableau",
        ],
    )
    page(
        "Dataset & Features",
        [
            "Fields: date, city, season, avg_temp, rainfall_mm, humidity, wind_speed",
            "Feature engineering: month, day-of-year, weekend flag",
            "One-hot encoding for city/season",
            "Rainfall probability derived from rainfall_mm (0–100%)",
        ],
    )
    page(
        "Machine Learning Models",
        [
            "Temperature: Linear Regression (explainable)",
            "Rain probability: Random Forest (non-linear patterns)",
            "Metrics: MAE and R² shown on dashboard",
        ],
        img=charts.get("temp_trend"),
    )
    page(
        "Frontend Dashboard",
        [
            "Filters: city, season, date, days",
            "KPI cards: current + next-day prediction + alert",
            "Trend chart + forecast table",
            "Interactive map: click marker to change city",
        ],
        img=charts.get("rain_box"),
    )
    page(
        "Advanced Map",
        [
            "Leaflet map with city coordinates",
            "Marker color shows alert level",
            "City search activates that city and updates dashboard",
        ],
    )
    page(
        "Backend APIs (Flask)",
        [
            "GET / (dashboard)",
            "GET /api/metadata (cities, seasons, date-range, metrics)",
            "GET /api/dashboard (full payload for UI)",
        ],
    )
    page(
        "R & Tableau Integration",
        [
            "R script generates report graphs (ggplot2)",
            "Tableau can connect directly to the same CSV",
            "Useful for reporting + storytelling dashboards",
        ],
    )
    page(
        "Testing, Limitations & Future Scope",
        [
            "Testing: API validation, ML prediction checks, UI interactions",
            "Limitations: curated dataset (not live), short-range forecasting",
            "Future: live APIs, bigger dataset, advanced models, export to PDF",
        ],
    )

    c.save()


def main() -> None:
    _ensure_dirs()
    df = _load_df()
    charts = _make_charts(df)

    pptx_path = REPORT_DIR / "Weather_Forecasting_Presentation.pptx"
    pdf_path = REPORT_DIR / "Weather_Forecasting_Presentation.pdf"

    build_pptx(pptx_path, charts)
    build_pdf(pdf_path, charts)

    print("generated:", pptx_path)
    print("generated:", pdf_path)


if __name__ == "__main__":
    main()
