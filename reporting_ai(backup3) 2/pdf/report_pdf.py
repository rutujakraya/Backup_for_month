from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet
from pathlib import Path


def build_pdf(report_id, chart_path, data):
    pdf_dir = Path("pdf_output")
    pdf_dir.mkdir(exist_ok=True)

    pdf_path = pdf_dir / f"{report_id}.pdf"

    doc = SimpleDocTemplate(str(pdf_path), pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph(f"Report: {report_id}", styles["Title"]))
    story.append(Spacer(1, 12))

    if chart_path:
        story.append(Image(chart_path, width=400, height=250))
        story.append(Spacer(1, 12))

    story.append(Paragraph("Data Table:", styles["Heading2"]))

    for row in data[:10]:
        story.append(Paragraph(str(row), styles["BodyText"]))

    doc.build(story)

    return str(pdf_path)