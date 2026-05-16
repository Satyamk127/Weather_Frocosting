from __future__ import annotations

from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas


REPO_ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = REPO_ROOT / "report"

TITLE = "WEATHER FORECASTING AND ANALYSIS SYSTEM USING MACHINE LEARNING, R, AND TABLEAU"
SUBTITLE = "Revised report with corrected Index + diagrams"

META = {
    "Student": "Satyam Keshari",
    "Enrollment No.": "2301330100179",
    "Institute": "Noida Institute of Engineering and Technology, Greater Noida",
}


def _try_register_font() -> str:
    """
    Use a nicer font if available; otherwise fall back to Helvetica.
    """
    candidates = [
        Path(r"C:\Windows\Fonts\calibri.ttf"),
        Path(r"C:\Windows\Fonts\segoeui.ttf"),
        Path(r"C:\Windows\Fonts\arial.ttf"),
    ]
    for p in candidates:
        if p.exists():
            name = p.stem
            try:
                pdfmetrics.registerFont(TTFont(name, str(p)))
                return name
            except Exception:
                continue
    return "Helvetica"


def _draw_title_page(c: Canvas, font: str, w: float, h: float) -> None:
    c.setFillColorRGB(0.04, 0.07, 0.13)
    c.rect(0, 0, w, h, fill=1, stroke=0)

    c.setFillColorRGB(1, 1, 1)
    c.setFont(font, 18)
    c.drawString(2 * cm, h - 3.0 * cm, TITLE)
    c.setFillColorRGB(0.72, 0.79, 0.94)
    c.setFont(font, 12)
    c.drawString(2 * cm, h - 4.0 * cm, SUBTITLE)

    c.setFillColorRGB(1, 1, 1)
    y = h - 6.0 * cm
    c.setFont(font, 12)
    for k, v in META.items():
        c.drawString(2 * cm, y, f"{k}: {v}")
        y -= 0.8 * cm

    c.setFillColorRGB(0.72, 0.79, 0.94)
    c.setFont(font, 10)
    c.drawString(2 * cm, 2.2 * cm, "Generated from project sources in Weather_Frocosting/report/")
    c.showPage()


def _draw_index_page(c: Canvas, font: str, w: float, h: float) -> None:
    c.setFillColorRGB(1, 1, 1)
    c.setFont(font, 18)
    c.drawString(2 * cm, h - 2.6 * cm, "Index (Table of Contents)")

    items = [
        "1. Introduction",
        "2. Problem Statement",
        "3. Need for the System",
        "4. Objectives",
        "5. Scope of the Project",
        "6. System Flow",
        "7. Dataset Description",
        "8. Feature Engineering and Preprocessing",
        "9. System Architecture",
        "10. Module Description",
        "11. Machine Learning Methodology",
        "12. Frontend Dashboard Design",
        "13. R and Tableau Integration",
        "14. Implementation Details",
        "15. Results and Analysis",
        "16. Testing and Validation",
        "17. Advantages",
        "18. Limitations",
        "19. Future Scope",
        "20. Conclusion",
    ]
    c.setFont(font, 12)
    y = h - 4.0 * cm
    for it in items:
        c.drawString(2 * cm, y, it)
        y -= 0.65 * cm
        if y < 2.0 * cm:
            break

    c.setFont(font, 10)
    c.setFillColorRGB(0.35, 0.35, 0.35)
    c.drawString(2 * cm, 1.6 * cm, "Note: Page numbers are omitted for simplicity in this generated report.")
    c.showPage()


def _draw_image_page(c: Canvas, font: str, w: float, h: float, title: str, img_path: Path) -> None:
    c.setFont(font, 16)
    c.setFillColorRGB(0, 0, 0)
    c.drawString(2 * cm, h - 2.6 * cm, title)

    if not img_path.exists():
        c.setFont(font, 12)
        c.setFillColorRGB(1, 0, 0)
        c.drawString(2 * cm, h - 4.0 * cm, f"Missing image: {img_path}")
        c.showPage()
        return

    # Fit image in page
    margin_x = 2.0 * cm
    margin_top = 3.4 * cm
    margin_bottom = 2.0 * cm
    box_w = w - 2 * margin_x
    box_h = h - margin_top - margin_bottom
    c.drawImage(str(img_path), margin_x, margin_bottom, width=box_w, height=box_h, preserveAspectRatio=True, anchor="c")
    c.showPage()


def main() -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    out_pdf = REPORT_DIR / "2301330100179_Final_Report_Revised.pdf"

    font = _try_register_font()
    c = Canvas(str(out_pdf), pagesize=A4)
    w, h = A4

    _draw_title_page(c, font, w, h)
    _draw_index_page(c, font, w, h)

    _draw_image_page(
        c,
        font,
        w,
        h,
        "System Flow Diagram",
        REPORT_DIR / "System_Flow_Diagram.png",
    )
    _draw_image_page(
        c,
        font,
        w,
        h,
        "System Architecture Diagram",
        REPORT_DIR / "System_Architecture_Diagram.png",
    )

    _draw_image_page(
        c,
        font,
        w,
        h,
        "Temperature Trend (Chart)",
        REPORT_DIR / "deck_temp_trend.png",
    )
    _draw_image_page(
        c,
        font,
        w,
        h,
        "Rainfall Distribution (Chart)",
        REPORT_DIR / "deck_rainfall_box.png",
    )

    c.save()
    print("generated:", out_pdf)


if __name__ == "__main__":
    main()

