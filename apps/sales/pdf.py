"""Invoice / receipt PDF generation using ReportLab (no external template engine)."""
import io

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer,
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from django.conf import settings


def generate_invoice_pdf(invoice) -> bytes:
    """Builds a professional-looking A4 invoice PDF and returns raw bytes."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        topMargin=20 * mm, bottomMargin=20 * mm, leftMargin=18 * mm, rightMargin=18 * mm,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TitleStyle", parent=styles["Title"], fontSize=22, textColor=colors.HexColor("#1f2937"))
    normal = styles["Normal"]
    small = ParagraphStyle("small", parent=normal, fontSize=9, textColor=colors.grey)
    heading = ParagraphStyle("heading", parent=normal, fontSize=11, fontName="Helvetica-Bold")

    order = invoice.sales_order
    customer = order.customer

    elements = []
    company_name = getattr(settings, "COMPANY_NAME", "Your Company Ltd.")
    company_addr = getattr(settings, "COMPANY_ADDRESS", "")

    header_table = Table([
        [Paragraph(company_name, title_style), Paragraph(f"INVOICE<br/><b>{invoice.invoice_number}</b>", heading)],
        [Paragraph(company_addr, small), Paragraph(f"Issue date: {invoice.issue_date}<br/>Due date: {invoice.due_date or '-'}", small)],
    ], colWidths=[100 * mm, 70 * mm])
    header_table.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    elements.append(header_table)
    elements.append(Spacer(1, 10 * mm))

    bill_to = Paragraph(
        f"<b>Bill To</b><br/>{customer.name}<br/>{customer.company_name or ''}<br/>"
        f"{customer.address or ''}<br/>{customer.email or ''} {customer.phone or ''}",
        normal,
    )
    order_info = Paragraph(
        f"<b>Order</b><br/>Order #: {order.order_number}<br/>Status: {order.get_status_display()}<br/>"
        f"Payment: {invoice.get_status_display()}",
        normal,
    )
    info_table = Table([[bill_to, order_info]], colWidths=[100 * mm, 70 * mm])
    elements.append(info_table)
    elements.append(Spacer(1, 8 * mm))

    data = [["#", "Product", "Qty", "Unit Price", "Tax %", "Line Total"]]
    for idx, item in enumerate(order.items.all(), start=1):
        data.append([
            str(idx), item.product.name, str(item.quantity),
            f"{item.unit_price:.2f}", f"{item.tax_rate:.2f}%", f"{item.line_total_with_tax:.2f}",
        ])

    items_table = Table(data, colWidths=[10 * mm, 65 * mm, 15 * mm, 25 * mm, 20 * mm, 25 * mm])
    items_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#111827")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e5e7eb")),
        ("ALIGN", (2, 0), (-1, -1), "RIGHT"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f9fafb")]),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    elements.append(items_table)
    elements.append(Spacer(1, 6 * mm))

    totals_data = [
        ["Subtotal", f"{order.subtotal:.2f}"],
        ["Tax", f"{order.tax_total:.2f}"],
        ["Discount", f"-{order.discount:.2f}"],
        ["Grand Total", f"{order.grand_total:.2f}"],
        ["Amount Paid", f"{invoice.amount_paid:.2f}"],
        ["Balance Due", f"{invoice.balance_due:.2f}"],
    ]
    totals_table = Table(totals_data, colWidths=[130 * mm, 30 * mm])
    totals_table.setStyle(TableStyle([
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
        ("FONTNAME", (0, 3), (-1, 3), "Helvetica-Bold"),
        ("FONTNAME", (0, 5), (-1, 5), "Helvetica-Bold"),
        ("LINEABOVE", (0, 3), (-1, 3), 0.75, colors.black),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
    ]))
    elements.append(totals_table)
    elements.append(Spacer(1, 10 * mm))
    elements.append(Paragraph("Thank you for your business!", small))

    doc.build(elements)
    return buffer.getvalue()
