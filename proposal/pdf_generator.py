"""
Module 9: PDF Generator.

Builds a formatted PDF of the full proposal (cover page, all sections,
budget table, timeline table, references) using ReportLab, as specified
in the project document. Returns raw PDF bytes so views.py can stream it
as an HttpResponse without touching the filesystem.
"""
import io

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (Image, PageBreak, Paragraph, SimpleDocTemplate,
                                 Spacer, Table, TableStyle)

from .charts import generate_budget_chart_bytes, generate_gantt_chart_bytes


def _styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='CoverTitle', fontSize=22, leading=28,
                               alignment=1, spaceAfter=20, textColor=colors.HexColor('#1a3c6e')))
    styles.add(ParagraphStyle(name='CoverSub', fontSize=13, leading=18,
                               alignment=1, textColor=colors.HexColor('#444444')))
    styles.add(ParagraphStyle(name='SectionHeading', fontSize=14, leading=18,
                               spaceBefore=14, spaceAfter=8, textColor=colors.HexColor('#1a3c6e')))
    styles.add(ParagraphStyle(name='BodyJustify', fontSize=10.5, leading=15,
                               alignment=4, spaceAfter=8))
    return styles


def build_proposal_pdf(research, proposal) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        topMargin=2 * cm, bottomMargin=2 * cm, leftMargin=2 * cm, rightMargin=2 * cm,
        title=research.title,
    )
    styles = _styles()
    story = []

    # ---- Cover Page ----
    story.append(Spacer(1, 4 * cm))
    story.append(Paragraph("DST / SERB Research Proposal", styles['CoverSub']))
    story.append(Spacer(1, 0.5 * cm))
    story.append(Paragraph(research.title, styles['CoverTitle']))
    story.append(Spacer(1, 0.8 * cm))
    story.append(Paragraph(f"Domain: {research.domain}", styles['CoverSub']))
    story.append(Paragraph(f"Keywords: {research.keywords}", styles['CoverSub']))
    story.append(Spacer(1, 2.5 * cm))
    if proposal.quality_score is not None:
        story.append(Paragraph(
            f"Proposal Quality Score: {proposal.quality_score}/100",
            styles['CoverSub']))
    story.append(PageBreak())

    def add_section(title, text):
        story.append(Paragraph(title, styles['SectionHeading']))
        for para in (text or '').split('\n\n'):
            para = para.strip()
            if para:
                story.append(Paragraph(para.replace('\n', '<br/>'), styles['BodyJustify']))

    add_section('1. Abstract', proposal.abstract)
    add_section('2. Introduction', proposal.introduction)
    add_section('3. Problem Statement', proposal.problem_statement)
    add_section('4. Objectives', proposal.objectives)
    add_section('5. Methodology', proposal.methodology)
    add_section('6. Innovation / Novelty', proposal.innovation)
    add_section('7. Expected Outcomes', proposal.expected_outcomes)

    # ---- Budget Table & Chart ----
    story.append(Paragraph('8. Budget Estimate', styles['SectionHeading']))
    budget_data = [['Item', 'Category', 'Cost (INR)']]
    for item in proposal.budget_json:
        budget_data.append([item['item'], item['category'], f"{item['cost']:,}"])
    budget_data.append(['', 'Total', f"{proposal.total_budget():,}"])
    budget_table = Table(budget_data, colWidths=[8 * cm, 4 * cm, 4 * cm])
    budget_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a3c6e')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTSIZE', (0, 0), (-1, -1), 9.5),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#eef2f8')),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('ALIGN', (2, 0), (2, -1), 'RIGHT'),
    ]))
    story.append(budget_table)
    story.append(Spacer(1, 0.5 * cm))

    try:
        b_chart_bytes = generate_budget_chart_bytes(proposal.budget_json)
        if b_chart_bytes:
            b_buf = io.BytesIO(b_chart_bytes)
            story.append(Image(b_buf, width=14 * cm, height=8.5 * cm))
            story.append(Spacer(1, 0.5 * cm))
    except Exception:
        pass

    # ---- Timeline Table & Chart ----
    story.append(Paragraph('9. Project Timeline', styles['SectionHeading']))
    timeline_data = [['Month', 'Activity']]
    for item in proposal.timeline_json:
        timeline_data.append([str(item['month']), item['activity']])
    timeline_table = Table(timeline_data, colWidths=[2.5 * cm, 13.5 * cm])
    timeline_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a3c6e')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTSIZE', (0, 0), (-1, -1), 9.5),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(timeline_table)
    story.append(Spacer(1, 0.5 * cm))

    try:
        t_chart_bytes = generate_gantt_chart_bytes(proposal.timeline_json)
        if t_chart_bytes:
            t_buf = io.BytesIO(t_chart_bytes)
            story.append(Image(t_buf, width=15 * cm, height=7.5 * cm))
            story.append(Spacer(1, 0.5 * cm))
    except Exception:
        pass

    # ---- References ----
    add_section('10. References', proposal.references)

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()

