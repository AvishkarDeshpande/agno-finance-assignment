# report_generator.py
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
import matplotlib.pyplot as plt
import pandas as pd
from io import BytesIO
from tabulate import tabulate

def _plot_series(df: pd.DataFrame, date_col: str, value_col: str):
    fig, ax = plt.subplots(figsize=(6, 3))
    ax.plot(pd.to_datetime(df[date_col]), pd.to_numeric(df[value_col]))
    ax.set_title(f"{value_col} over time")
    ax.set_xlabel("Date")
    ax.set_ylabel(value_col)
    buf = BytesIO()
    fig.tight_layout()
    fig.savefig(buf, format="png")
    plt.close(fig)
    buf.seek(0)
    return buf

def create_pdf_report(output_path: str, dataset_meta: dict, data_sample, data_agent_text: str, risk_agent_text: str, strategist_text: str, key_tables: dict):
    c = canvas.Canvas(output_path, pagesize=A4)
    width, height = A4
    margin = 2*cm
    y = height - margin

    c.setFont("Helvetica-Bold", 16)
    c.drawString(margin, y, "Consolidated Financial Analysis Report")
    y -= 1.2*cm

    c.setFont("Helvetica", 9)
    c.drawString(margin, y, f"Source: {dataset_meta.get('source','N/A')}")
    y -= 0.6*cm
    c.drawString(margin, y, f"Format: {dataset_meta.get('format','N/A')}")
    y -= 0.8*cm

    def draw_block(title, text):
        nonlocal y
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y, title)
        y -= 0.5*cm
        c.setFont("Helvetica", 9)
        for line in str(text).split("\n"):
            # simple wrapping
            for i in range(0, len(line), 110):
                c.drawString(margin, y, line[i:i+110])
                y -= 0.45*cm
                if y < margin + 4*cm:
                    c.showPage()
                    y = height - margin
        y -= 0.2*cm

    draw_block("1) Data Analyst - Summary", data_agent_text)
    draw_block("2) Risk Evaluator - Findings", risk_agent_text)
    draw_block("3) Market Strategist - Recommendations", strategist_text)

    # Add a sample chart if numeric sample exists
    if data_sample is not None:
        try:
            numeric_cols = data_sample.select_dtypes(include=['number']).columns.tolist()
            date_cols = [c for c in data_sample.columns if 'date' in c.lower() or 'month' in c.lower()]
            if numeric_cols:
                val_col = numeric_cols[0]
                date_col = date_cols[0] if date_cols else data_sample.columns[0]
                imgbuf = _plot_series(data_sample, date_col, val_col)
                c.drawImage(ImageReader(imgbuf), margin, y-8*cm, width=12*cm, height=6*cm)
                y -= 8.2*cm
        except Exception:
            pass

    # small tables
    for title, df in key_tables.items():
        if y < margin + 4*cm:
            c.showPage()
            y = height - margin
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y, title)
        y -= 0.6*cm
        c.setFont("Helvetica", 8)
        s = tabulate(df.head(10), headers=df.columns, tablefmt="plain")
        for line in s.split("\n"):
            c.drawString(margin, y, line)
            y -= 0.45*cm
            if y < margin + 4*cm:
                c.showPage()
                y = height - margin

    c.save()
    return output_path
