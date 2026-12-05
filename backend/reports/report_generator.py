from io import BytesIO
from datetime import datetime, timezone
from xml.sax.saxutils import escape
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT


def generate_report(events, analysis=None, workflow=None, folder=None, started_at=None):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=34, leftMargin=34, topMargin=38, bottomMargin=38)
    styles = getSampleStyleSheet()
    small = ParagraphStyle("SmallCell", parent=styles["BodyText"], fontSize=7, leading=9, alignment=TA_LEFT, wordWrap="CJK")
    story = [Paragraph("RansomShield AI — Security Activity Report", styles["Title"]),
             Paragraph("Generated: " + datetime.now(timezone.utc).strftime("%d %b %Y, %H:%M UTC"), styles["Normal"]), Spacer(1, 12)]
    analysis = analysis or {}
    summary_rows = [["Metric", "Value"], ["Events recorded", str(len(events))],
                    ["Risk indicator", str(analysis.get("risk_level", "Not analysed"))],
                    ["Risk score", f"{analysis.get('risk_score', '—')}/100" if analysis.get("risk_score") is not None else "—"],
                    ["Monitored folder", str(folder or "Not supplied")],
                    ["Monitoring started", str(started_at or "Not supplied")]]
    summary = Table(summary_rows, colWidths=[130, 380])
    summary.setStyle(TableStyle([("BACKGROUND", (0,0),(-1,0), colors.HexColor("#123047")), ("TEXTCOLOR",(0,0),(-1,0),colors.white), ("GRID",(0,0),(-1,-1),.35,colors.lightgrey), ("FONTSIZE",(0,0),(-1,-1),8), ("VALIGN",(0,0),(-1,-1),"TOP"), ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#f2f6f9")])]))
    story += [Paragraph("Session summary", styles["Heading2"]), summary, Spacer(1, 12)]
    if analysis.get("reasons"):
        story.append(Paragraph("Why the risk score was assigned", styles["Heading2"]))
        for reason in analysis["reasons"]:
            story.append(Paragraph("• " + escape(str(reason)), styles["BodyText"]))
        story.append(Spacer(1, 8))
    if workflow:
        behaviour = workflow.get("behaviour", {})
        story.append(Paragraph("Behaviour summary", styles["Heading2"]))
        story.append(Paragraph(escape(f"Created: {behaviour.get('created_files', 0)} | Modified: {behaviour.get('modified_files', 0)} | Deleted: {behaviour.get('deleted_files', 0)} | Renamed: {behaviour.get('renamed_files', 0)} | Unique paths: {behaviour.get('unique_files', 0)}"), styles["BodyText"]))
        ml = workflow.get("ml_prediction", {})
        story.append(Paragraph(escape(f"Teaching classifier: {ml.get('prediction', 'N/A')} ({ml.get('confidence', 'N/A')}% confidence)"), styles["BodyText"]))
        story.append(Paragraph("Recommended actions", styles["Heading2"]))
        for action in workflow.get("response", {}).get("recommended_actions", []):
            story.append(Paragraph("• " + escape(str(action)), styles["BodyText"]))
        story.append(Spacer(1, 8))
    story.append(Paragraph("Captured file activity (latest 250 events)", styles["Heading2"]))
    rows = [[Paragraph("Time", small), Paragraph("Activity", small), Paragraph("Path", small), Paragraph("Destination", small)]]
    for event in events[:250]:
        rows.append([Paragraph(escape(str(event.get("timestamp", ""))[:25]), small),
                     Paragraph(escape(str(event.get("event_type", ""))), small),
                     Paragraph(escape(str(event.get("path", ""))), small),
                     Paragraph(escape(str(event.get("destination") or "")), small)])
    if len(rows) == 1:
        rows.append([Paragraph("No events recorded", small), "", "", ""])
    table = Table(rows, repeatRows=1, colWidths=[95, 62, 220, 135])
    table.setStyle(TableStyle([("BACKGROUND", (0,0),(-1,0), colors.HexColor("#123047")), ("TEXTCOLOR",(0,0),(-1,0),colors.white), ("GRID",(0,0),(-1,-1),.3,colors.lightgrey), ("VALIGN",(0,0),(-1,-1),"TOP"), ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#f2f6f9")]), ("LEFTPADDING",(0,0),(-1,-1),4), ("RIGHTPADDING",(0,0),(-1,-1),4), ("TOPPADDING",(0,0),(-1,-1),4), ("BOTTOMPADDING",(0,0),(-1,-1),4)]))
    story.append(table)
    story += [Spacer(1, 12), Paragraph("Important: This educational tool reports file-system behaviour indicators. A score is not proof of infection and should not trigger automatic deletion or quarantine. Validate findings with trusted security tools and incident-response procedures.", styles["Italic"])]
    doc.build(story)
    buffer.seek(0)
    return buffer
