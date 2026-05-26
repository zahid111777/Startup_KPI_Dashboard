import io
import json
from typing import Dict, Any, List
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT


def generate_investor_pdf(
    company_name: str,
    period: str,
    kpis: Dict[str, Any],
    narrative: str,
    alerts: List[Dict],
    scenarios: Dict = None,
    cohort_data: Dict = None,
) -> io.BytesIO:
    """Generate investor update PDF using reportlab."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.75 * inch, bottomMargin=0.75 * inch)
    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle("CustomTitle", parent=styles["Title"], fontSize=24,
                                  spaceAfter=6, textColor=colors.HexColor("#1E293B"))
    subtitle_style = ParagraphStyle("CustomSubtitle", parent=styles["Normal"], fontSize=14,
                                     spaceAfter=20, textColor=colors.HexColor("#6B7280"), alignment=TA_CENTER)
    heading_style = ParagraphStyle("CustomHeading", parent=styles["Heading2"], fontSize=16,
                                    spaceAfter=10, textColor=colors.HexColor("#059669"))
    body_style = ParagraphStyle("CustomBody", parent=styles["Normal"], fontSize=11,
                                 spaceAfter=8, leading=14)
    footer_style = ParagraphStyle("Footer", parent=styles["Normal"], fontSize=8,
                                   textColor=colors.HexColor("#9CA3AF"), alignment=TA_CENTER)

    elements = []
    current = kpis.get("current", {})
    monthly = kpis.get("monthly", [])

    # === COVER PAGE ===
    elements.append(Spacer(1, 2 * inch))
    elements.append(Paragraph(company_name, title_style))
    elements.append(Paragraph(f"Investor Update — {period}", subtitle_style))
    elements.append(Spacer(1, 0.5 * inch))
    elements.append(HRFlowable(width="80%", color=colors.HexColor("#059669"), thickness=2))
    elements.append(Spacer(1, 0.3 * inch))

    if current:
        summary_text = f"MRR: ${current.get('mrr', 0):,.0f} | ARR: ${current.get('arr', 0):,.0f} | Runway: {_format_runway(current.get('runway_months'))} months"
        elements.append(Paragraph(summary_text, ParagraphStyle("Summary", parent=body_style, alignment=TA_CENTER, fontSize=13)))

    elements.append(PageBreak())

    # === EXECUTIVE SUMMARY ===
    elements.append(Paragraph("Executive Summary", heading_style))
    for para in narrative.split("\n\n"):
        if para.strip():
            elements.append(Paragraph(para.strip(), body_style))
    elements.append(Spacer(1, 0.3 * inch))

    # === KPI SUMMARY TABLE ===
    elements.append(Paragraph("Key Performance Indicators", heading_style))
    if current:
        prev = monthly[-2] if len(monthly) >= 2 else {}
        kpi_data = [
            ["Metric", "Current", "Previous", "Change"],
            ["MRR", f"${current.get('mrr', 0):,.0f}", f"${prev.get('mrr', 0):,.0f}", _change_arrow(current.get('mrr', 0), prev.get('mrr', 0))],
            ["ARR", f"${current.get('arr', 0):,.0f}", f"${prev.get('arr', 0):,.0f}", _change_arrow(current.get('arr', 0), prev.get('arr', 0))],
            ["Growth Rate", f"{current.get('mom_growth_rate', 0):.1f}%", f"{prev.get('mom_growth_rate', 0):.1f}%", ""],
            ["Churn Rate", f"{current.get('churn_rate', 0):.1f}%", f"{prev.get('churn_rate', 0):.1f}%", _change_arrow(prev.get('churn_rate', 0), current.get('churn_rate', 0))],
            ["Customers", str(current.get('total_customers', 0)), str(prev.get('total_customers', 0)), _change_arrow(current.get('total_customers', 0), prev.get('total_customers', 0))],
            ["CAC", f"${current.get('cac', 0):,.0f}", f"${prev.get('cac', 0):,.0f}", _change_arrow(prev.get('cac', 0), current.get('cac', 0))],
            ["LTV", f"${current.get('ltv', 0):,.0f}", f"${prev.get('ltv', 0):,.0f}", _change_arrow(current.get('ltv', 0), prev.get('ltv', 0))],
            ["LTV:CAC", f"{current.get('ltv_cac_ratio', 0):.1f}:1", f"{prev.get('ltv_cac_ratio', 0):.1f}:1", ""],
            ["Burn Rate", f"${current.get('burn_rate', 0):,.0f}", f"${prev.get('burn_rate', 0):,.0f}", ""],
            ["Runway", f"{_format_runway(current.get('runway_months'))} mo", "", ""],
        ]

        table = Table(kpi_data, colWidths=[1.8 * inch, 1.5 * inch, 1.5 * inch, 1.2 * inch])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#059669")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E5E7EB")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F0FDF4")]),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        elements.append(table)
    elements.append(Spacer(1, 0.3 * inch))

    # === ALERTS ===
    if alerts:
        elements.append(Paragraph("Active Alerts", heading_style))
        for alert in alerts:
            severity_color = {"CRITICAL": "#EF4444", "WARNING": "#EAB308", "INFO": "#6B7280"}.get(alert["severity"], "#6B7280")
            alert_text = f'<font color="{severity_color}"><b>[{alert["severity"]}]</b></font> {alert["message"]}'
            elements.append(Paragraph(alert_text, body_style))
        elements.append(Spacer(1, 0.3 * inch))

    # === SCENARIOS ===
    if scenarios:
        elements.append(Paragraph("Scenario Analysis", heading_style))
        for scenario_type in ["optimistic", "realistic", "pessimistic"]:
            s = scenarios.get(scenario_type, {})
            if s:
                elements.append(Paragraph(
                    f"<b>{scenario_type.title()}</b>: Break-even Month {s.get('breakeven_month', 'N/A')} | "
                    f"Cash-out Month {s.get('cashout_month', 'N/A')} | "
                    f"12-month Revenue ${s.get('revenue_month_12', 0):,.0f}",
                    body_style
                ))
        elements.append(Spacer(1, 0.3 * inch))

    # === COHORT DATA ===
    if cohort_data and cohort_data.get("matrix"):
        elements.append(Paragraph("Cohort Retention", heading_style))
        stats = cohort_data.get("stats", {})
        if stats:
            elements.append(Paragraph(
                f"Avg M1 Retention: {stats.get('avg_retention_m1', 'N/A')}% | "
                f"Avg M3: {stats.get('avg_retention_m3', 'N/A')}% | "
                f"Best Cohort: {stats.get('best_cohort', 'N/A')}",
                body_style
            ))
        elements.append(Spacer(1, 0.3 * inch))

    # === RAW DATA APPENDIX ===
    if monthly:
        elements.append(PageBreak())
        elements.append(Paragraph("Appendix: Monthly Data", heading_style))
        raw_data = [["Period", "MRR", "Customers", "Churn", "Burn", "Cash"]]
        for m in monthly[-12:]:
            raw_data.append([
                f"{m.get('year')}-{m.get('month'):02d}",
                f"${m.get('mrr', 0):,.0f}",
                str(m.get('total_customers', 0)),
                f"{m.get('churn_rate', 0):.1f}%",
                f"${m.get('burn_rate', 0):,.0f}",
                f"${m.get('cash_in_bank', 0):,.0f}" if m.get('cash_in_bank') else "N/A",
            ])
        raw_table = Table(raw_data, colWidths=[1 * inch] * 6)
        raw_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E293B")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E5E7EB")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        elements.append(raw_table)

    # === FOOTER ===
    elements.append(Spacer(1, 0.5 * inch))
    elements.append(HRFlowable(width="100%", color=colors.HexColor("#E5E7EB"), thickness=1))
    elements.append(Paragraph("Confidential — Generated by Startup KPI Dashboard", footer_style))

    doc.build(elements)
    buffer.seek(0)
    return buffer


def _format_runway(runway):
    if runway is None:
        return "N/A"
    if runway is not None and runway >= 9999:
        return "∞"
    return f"{runway:.1f}"


def _change_arrow(current, previous):
    if not current or not previous:
        return ""
    if current > previous:
        return "↑"
    elif current < previous:
        return "↓"
    return "→"
