from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4


def build_pdf_report(filename, facts, charts=None, narrative=""):
    """Generate a PDF matching the UI report.

    This lightweight builder lists KPIs, chart titles, and narrative text.
    Charts are not drawn; instead their titles are shown. The function is
    intentionally generic to support the purchase quantity trend report.
    """
    styles = getSampleStyleSheet()
    story = []

    # Title
    story.append(Paragraph("Purchase Quantity Trend Report", styles["Title"]))
    story.append(Spacer(1, 12))

    # KPI section
    story.append(Paragraph("KPIs", styles["Heading2"]))
    kpis = facts.get("kpis", {})
    if kpis:
        table_data = [[k.replace("_", " ").title(), v] for k, v in kpis.items()]
        story.append(Table(table_data))
        story.append(Spacer(1, 12))

    # Chart titles section
    if charts:
        story.append(Paragraph("Charts", styles["Heading2"]))
        for c in charts:
            story.append(Paragraph(c.get("title", ""), styles.get("Heading3")))
        story.append(Spacer(1, 12))

    # Narrative/insights
    if narrative:
        story.append(Paragraph("Narrative & Insights", styles["Heading2"]))
        story.append(Paragraph(narrative.replace("\n", "<br/>"), styles["BodyText"]))
        story.append(Spacer(1, 12))

    doc = SimpleDocTemplate(filename, pagesize=A4)
    doc.build(story)
