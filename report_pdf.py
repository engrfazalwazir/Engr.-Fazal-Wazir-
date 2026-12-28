"""PDF report. Shows quantities and costs only (no rates, no formulas)."""
import io
from datetime import date
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

# --- COLORS SETTING ---
BLUE = colors.HexColor("#0e5a8a")          # Table Header color
HEADING_COLOR = colors.HexColor("#d4560f") # Headings aur Main Title ka color (Yahan se apni marzi ka color code badal sakte hain)
ORANGE = colors.HexColor("#d4560f")        # Line bar color
CONTACT = "civil.engr.fazal@outlook.com"


def _table(data, widths=None, bold_last=False):
    t = Table(data, colWidths=widths, repeatRows=1)
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), BLUE),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#b9c2c9")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f5f7")]),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]
    if bold_last:
        style += [
            ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
            ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#e7f0f6")),
        ]
    t.setStyle(TableStyle(style))
    return t


def build_pdf(res, note=None, project="", client="", show_rates=False):
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=16 * mm,
        rightMargin=16 * mm,
        topMargin=14 * mm,
        bottomMargin=14 * mm,
        title="Total Quantity and Cost Estimation - Engr. Fazal Wazir",
        author="Engr. Fazal Wazir",
    )
    ss = getSampleStyleSheet()

    # Tamam styles mein alignment=1 (Center) laga diya gaya hai
    title = ParagraphStyle(
        "t",
        parent=ss["Title"],
        fontName="Helvetica-Bold",
        fontSize=22,
        leading=28,
        textColor=HEADING_COLOR,
        alignment=1,  # Center aligned
        spaceAfter=4,
    )
    sub = ParagraphStyle(
        "s",
        parent=ss["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#5b6770"),
        alignment=1,  # Center aligned
    )
    h = ParagraphStyle(
        "h",
        parent=ss["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12,
        textColor=HEADING_COLOR,
        alignment=1,  # Center aligned
        spaceBefore=12,
        spaceAfter=4,
    )
    small = ParagraphStyle(
        "sm",
        parent=ss["Normal"],
        fontSize=8,
        textColor=colors.HexColor("#5b6770"),
        alignment=1,  # Center aligned
    )

    o = res["order"]
    el = [
        Paragraph("Total Quantity and Cost Estimation", title),
        Paragraph("Prepared by: <b>Engr. Fazal Wazir</b>", sub),
        Paragraph(f"Contact: {CONTACT} &middot; Date: {date.today():%d %B %Y}", sub),
    ]

    bar = Table([[""]], colWidths=[178 * mm], rowHeights=[2])
    bar.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), ORANGE)]))
    el += [Spacer(1, 4), bar]

    info = " | ".join(
        x for x in [f"Project: {project}" if project else "", f"Prepared for: {client}" if client else ""] if x
    )
    if info:
        el.append(Spacer(1, 6))
        el.append(Paragraph(info, sub))

    if note:
        el.append(Spacer(1, 4))
        el.append(Paragraph(note, sub))

    el.append(Paragraph("Summary (including wastage)", h))
    el.append(
        _table(
            [
                ["Item", "Quantity", "Unit"],
                ["Cement", f"{o['c']:,}", "bags (50 kg)"],
                ["Sand", f"{o['s']:,.0f}", "cft"],
                ["Crush", f"{o['a']:,.0f}", "cft"],
                ["Bricks", f"{o['b']:,}", "nos"],
                ["Steel", f"{o['st']:,.0f}", f"kg ({o['st'] / 1000:.2f} tons)"],
                ["Total cost", f"Rs {res['total']:,.0f}", ""],
            ],
            [70 * mm, 55 * mm, 53 * mm],
            bold_last=True,
        )
    )

    if res["rows"]:
        el.append(Paragraph("Quantity of each item", h))
        d = [["Element", "Qty", "Cement bags", "Sand cft", "Crush cft", "Bricks", "Steel kg"]]
        for r in res["rows"]:
            d.append([
                r["Element"],
                f"{r['Qty']:,.1f} {r['Unit']}",
                f"{r['Cement_bags']:,.1f}" if r["Cement_bags"] else "-",
                f"{r['Sand_cft']:,.1f}" if r["Sand_cft"] else "-",
                f"{r['Crush_cft']:,.1f}" if r["Crush_cft"] else "-",
                f"{r['Bricks']:,.0f}" if r["Bricks"] else "-",
                f"{r['Steel_kg']:,.0f}" if r["Steel_kg"] else "-",
            ])
        d.append([
            "Order quantity",
            "",
            f"{o['c']:,}",
            f"{o['s']:,.0f}",
            f"{o['a']:,.0f}",
            f"{o['b']:,}",
            f"{o['st']:,.0f}",
        ])
        el.append(
            _table(
                d,
                [38 * mm, 32 * mm, 24 * mm, 22 * mm, 22 * mm, 20 * mm, 20 * mm],
                bold_last=True,
            )
        )

    if res["walls"]:
        el.append(Paragraph("Bricks by wall: volume and number of bricks", h))
        d = [["Wall", "Thick (in)", "Net area sq ft", "Volume cft", "Bricks net", "Bricks + wastage", "Cost (Rs)"]]
        for w in res["walls"]:
            d.append([
                w["Wall"],
                f"{w['Thickness (in)']:g}",
                f"{w['Net area (sq ft)']:,.0f}",
                f"{w['Volume (cft)']:,.1f}",
                f"{w['Bricks (net)']:,.0f}",
                f"{w['Bricks (+wastage)']:,.0f}",
                f"{w['Bricks cost (Rs)']:,.0f}",
            ])
        d.append([
            "Total",
            "",
            "",
            f"{sum(w['Volume (cft)'] for w in res['walls']):,.1f}",
            f"{res['tot']['b']:,.0f}",
            f"{o['b']:,}",
            f"{sum(w['Bricks cost (Rs)'] for w in res['walls']):,.0f}",
        ])
        el.append(
            _table(
                d,
                [36 * mm, 18 * mm, 26 * mm, 24 * mm, 24 * mm, 28 * mm, 22 * mm],
                bold_last=True,
            )
        )

    el.append(Paragraph("Bill of quantities (BOQ) and cost", h))
    head = ["Sr", "Item", "Unit", "Quantity"] + (["Rate (Rs)"] if show_rates else []) + ["Amount (Rs)"]
    d = [head]
    n = 0
    for c in res["costs"]:
        if c["Qty"] or c["Amount"]:
            n += 1
            d.append(
                [str(n), c["Item"], c["Unit"], f"{c['Qty']:,.2f}"]
                + ([f"{c['Rate']:,.2f}"] if show_rates else [])
                + [f"{c['Amount']:,.0f}"]
            )
    d.append(["", "Total", "", ""] + ([""] if show_rates else []) + [f"{res['total']:,.0f}"])
    widths = [10, 54, 22, 30, 28, 34] if show_rates else [10, 66, 26, 34, 42]
    bt = _table(d, [w * mm for w in widths], bold_last=True)
    bt.setStyle(TableStyle([("ALIGN", (1, 0), (1, -1), "LEFT")]))
    el.append(bt)

    el += [
        Spacer(1, 10),
        Paragraph(
            "Estimate only. Final quantities depend on drawings and site conditions. "
            "Prepared with the Engr. Fazal Wazir quantity estimator. Contact: " + CONTACT,
            small,
        ),
    ]
    doc.build(el)
    return buf.getvalue()
