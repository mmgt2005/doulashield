from __future__ import annotations

import io
import uuid
from datetime import datetime, timezone

from app.models.client_agreement import ClientAgreement


def render_agreement_pdf(agreement: ClientAgreement) -> bytes:
    """Render agreement HTML to PDF bytes using reportlab Platypus."""
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
        from reportlab.platypus import Table, TableStyle
    except ImportError:
        raise RuntimeError("reportlab is required for PDF generation")

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=inch,
        leftMargin=inch,
        topMargin=inch,
        bottomMargin=inch,
    )

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="AgreementBody", parent=styles["Normal"], spaceAfter=6, fontSize=10))
    styles.add(ParagraphStyle(name="AgreementH1", parent=styles["Heading1"], fontSize=16, spaceAfter=12))
    styles.add(ParagraphStyle(name="AgreementH2", parent=styles["Heading2"], fontSize=13, spaceAfter=8))

    story = []

    merged = agreement.merged_fields or {}

    # Header
    story.append(Paragraph("Doula Service Agreement", styles["AgreementH1"]))
    story.append(Spacer(1, 0.1 * inch))

    story.append(Paragraph(
        f"<b>Agreement Date:</b> {merged.get('Agreement date', datetime.now(timezone.utc).strftime('%B %d, %Y'))}",
        styles["AgreementBody"],
    ))

    doula_name = merged.get("Doula legal name", "")
    if doula_name:
        story.append(Paragraph(f"<b>Doula:</b> {doula_name}", styles["AgreementBody"]))

    client_name = merged.get("Mother legal name", "")
    if client_name:
        story.append(Paragraph(f"<b>Client:</b> {client_name}", styles["AgreementBody"]))

    story.append(Spacer(1, 0.2 * inch))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.grey))
    story.append(Spacer(1, 0.2 * inch))

    # Render HTML as basic paragraphs by stripping tags
    html = agreement.rendered_html or ""
    import re

    # Convert HTML tags to Platypus elements
    for chunk in re.split(r"(<h[123]>.*?</h[123]>|<hr>|<br>)", html, flags=re.DOTALL):
        chunk = chunk.strip()
        if not chunk:
            continue

        h1_match = re.match(r"<h1>(.*?)</h1>", chunk, re.DOTALL)
        h2_match = re.match(r"<h2>(.*?)</h2>", chunk, re.DOTALL)
        h3_match = re.match(r"<h3>(.*?)</h3>", chunk, re.DOTALL)

        if h1_match:
            story.append(Paragraph(h1_match.group(1), styles["AgreementH1"]))
        elif h2_match:
            story.append(Paragraph(h2_match.group(1), styles["AgreementH2"]))
        elif h3_match:
            story.append(Paragraph(h3_match.group(1), styles["Heading3"]))
        elif chunk == "<hr>":
            story.append(HRFlowable(width="100%", thickness=0.5, color=colors.grey))
            story.append(Spacer(1, 0.1 * inch))
        elif chunk == "<br>":
            story.append(Spacer(1, 0.05 * inch))
        else:
            # Strip remaining HTML tags
            text = re.sub(r"<[^>]+>", "", chunk)
            if text.strip():
                story.append(Paragraph(text, styles["AgreementBody"]))

    story.append(Spacer(1, 0.3 * inch))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.black))
    story.append(Spacer(1, 0.2 * inch))

    # Signature lines
    story.append(Paragraph("<b>Signatures</b>", styles["AgreementH2"]))

    sig_data = [
        ["Doula Signature:", "___________________________", "Date:", "_______________"],
        ["", merged.get("Doula legal name", ""), "", ""],
        ["Client Signature:", "___________________________", "Date:", "_______________"],
        ["", merged.get("Mother legal name", ""), "", ""],
    ]
    sig_table = Table(sig_data, colWidths=[1.5 * inch, 2.5 * inch, 0.6 * inch, 1.5 * inch])
    sig_table.setStyle(TableStyle([
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(sig_table)

    story.append(Spacer(1, 0.3 * inch))
    story.append(Paragraph(
        f"<i>Document SHA-256: {agreement.document_sha256 or 'N/A'}</i>",
        styles["AgreementBody"],
    ))

    doc.build(story)
    return buffer.getvalue()
