from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch


REPO_ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = REPO_ROOT / "report"


def _box(ax, x, y, w, h, text: str, fc: str, ec: str = "#2A3349") -> None:
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.02,rounding_size=0.04",
        linewidth=1.2,
        edgecolor=ec,
        facecolor=fc,
    )
    ax.add_patch(patch)
    ax.text(
        x + w / 2,
        y + h / 2,
        text,
        ha="center",
        va="center",
        fontsize=12,
        color="#F2F5FF",
        fontweight="bold",
        wrap=True,
    )


def _arrow(ax, x1, y1, x2, y2) -> None:
    ax.annotate(
        "",
        xy=(x2, y2),
        xytext=(x1, y1),
        arrowprops=dict(arrowstyle="->", color="#B7C0D8", lw=1.6),
    )


def make_system_flow(out_path: Path) -> None:
    fig, ax = plt.subplots(figsize=(14, 6))
    fig.patch.set_facecolor("#0B1220")
    ax.set_facecolor("#0B1220")
    ax.axis("off")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)

    ax.text(
        0.02,
        0.95,
        "System Flow (End-to-End)",
        color="#00D4FF",
        fontsize=18,
        fontweight="bold",
        ha="left",
        va="top",
    )

    _box(ax, 0.05, 0.62, 0.18, 0.18, "User\n(Select City/Season/Date)", fc="#141B2B")
    _box(ax, 0.30, 0.62, 0.18, 0.18, "Frontend Dashboard\n(HTML/CSS/JS)", fc="#172038")
    _box(ax, 0.55, 0.62, 0.18, 0.18, "Flask Backend APIs\n(/api/metadata, /api/dashboard)", fc="#172038")
    _box(ax, 0.80, 0.62, 0.16, 0.18, "ML Service\n(Train + Predict)", fc="#1A2440")

    _box(ax, 0.30, 0.25, 0.18, 0.18, "Dataset (CSV)\nCity-wise Indian data", fc="#141B2B")
    _box(ax, 0.55, 0.25, 0.18, 0.18, "Preprocessing + Features\nmonth, day-of-year, weekend,\none-hot encoding", fc="#1A2440")
    _box(ax, 0.80, 0.25, 0.16, 0.18, "Predictions\nTemp + Rain Probability\n+ Metrics", fc="#1A2440")

    _arrow(ax, 0.23, 0.71, 0.30, 0.71)
    _arrow(ax, 0.48, 0.71, 0.55, 0.71)
    _arrow(ax, 0.73, 0.71, 0.80, 0.71)

    _arrow(ax, 0.39, 0.62, 0.39, 0.43)
    _arrow(ax, 0.48, 0.34, 0.55, 0.34)
    _arrow(ax, 0.73, 0.34, 0.80, 0.34)

    _arrow(ax, 0.88, 0.62, 0.88, 0.43)
    _arrow(ax, 0.88, 0.25, 0.73, 0.34)
    _arrow(ax, 0.64, 0.43, 0.64, 0.62)

    ax.text(
        0.02,
        0.07,
        "Output: KPI cards + charts + forecast table + interactive map + (optional) R/Tableau reporting",
        color="#B7C0D8",
        fontsize=12,
        ha="left",
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(out_path, dpi=200)
    plt.close(fig)


def make_system_architecture(out_path: Path) -> None:
    fig, ax = plt.subplots(figsize=(14, 7))
    fig.patch.set_facecolor("#0B1220")
    ax.set_facecolor("#0B1220")
    ax.axis("off")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)

    ax.text(
        0.02,
        0.95,
        "System Architecture (Layered)",
        color="#00D4FF",
        fontsize=18,
        fontweight="bold",
        ha="left",
        va="top",
    )

    # Layers
    _box(ax, 0.10, 0.73, 0.80, 0.16, "Frontend Layer\nDashboard UI (Cards, Filters, Charts, Table, Map)", fc="#172038")
    _box(ax, 0.10, 0.52, 0.80, 0.16, "Backend Layer\nFlask App + REST APIs + JSON Payloads", fc="#141B2B")
    _box(ax, 0.10, 0.31, 0.80, 0.16, "Machine Learning Layer\nPreprocessing + Training + Forecasting + Metrics", fc="#1A2440")
    _box(ax, 0.10, 0.10, 0.80, 0.16, "Dataset Layer\nCSV data (city, season, date, temp, rainfall, humidity, wind)", fc="#141B2B")

    # Side visualization tools
    _box(ax, 0.75, 0.31, 0.22, 0.16, "Visualization Tools\nR (ggplot2)\nTableau Dashboard", fc="#172038")

    # Arrows between layers
    _arrow(ax, 0.50, 0.73, 0.50, 0.68)
    _arrow(ax, 0.50, 0.52, 0.50, 0.47)
    _arrow(ax, 0.50, 0.31, 0.50, 0.26)

    # Link ML to tools
    _arrow(ax, 0.78, 0.39, 0.73, 0.39)

    ax.text(
        0.02,
        0.04,
        "Key idea: modular layers → easy to maintain and extend (live APIs, bigger dataset, advanced models).",
        color="#B7C0D8",
        fontsize=12,
        ha="left",
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(out_path, dpi=200)
    plt.close(fig)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    make_system_flow(OUT_DIR / "System_Flow_Diagram.png")
    make_system_architecture(OUT_DIR / "System_Architecture_Diagram.png")
    print("generated:", OUT_DIR / "System_Flow_Diagram.png")
    print("generated:", OUT_DIR / "System_Architecture_Diagram.png")


if __name__ == "__main__":
    main()

