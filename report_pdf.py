"""PDF report: Total Quantity and Cost Estimation. Font sizes are set at the top and easy to change."""
import io
from datetime import datetime, timedelta, timezone

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

TITLE_SIZE = 14      # main title (bold, centred)
NAME_SIZE = 13       # "Prepared by Engr. Fazal Wazir" (bold, centred)
HEAD_SIZE = 14       # section headings
TABLE_SIZE = 12      # table text; first row bold
TOTAL_SIZE = 13      # last (total) row, bold
SMALL_SIZE = 9

BLUE = colors.HexColor("#0e5a8a")
ORANGE = colors.HexColor("#d4560f")
GRID = colors.HexColor("#9fb0bc")
CONTACT = "civil.engr.fazal@outlook.com"
PKT = timezone(timedelta(hours=5))   # Pakistan time


def _style(name, size, bold=False, align=TA_LEFT, color=colors.black, leading=None):
    return ParagraphStyle(name, fontName="Helvetica-Bold" if bold else "Helvetica", fontSize=size,
                          leading=leading or size * 1.25, alignment=align, textColor=color)


def _cell(text, size, bold=False, align=TA_LEFT, color=colors.black):
    return Paragraph(str(text), _style("c", size, bold, align, color))


def _table(header, rows, total, widths, aligns):
    """header/rows/total are lists of strings. aligns: one of 'L' or 'R' per column."""
    al = {"L": TA_LEFT, "R": TA_RIGHT, "C": TA_CENTER}
    data = [[_cell(h, TABLE_SIZE, True, TA_CENTER, colors.white) for h in header]]
    for r in rows:
        data.append([_cell(v, TABLE_SIZE, False, al[a]) for v, a in zip(r, aligns)])
    data.append([_cell(v, TOTAL_SIZE, True, al[a]) for v, a in zip(total, aligns)])
    t = Table(data, colWidths=[w * mm for w in widths], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BLUE),
        ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#e7f0f6")),
        ("GRID", (0, 0), (-1, -1), 0.5, GRID),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3),
    ]))
    return t


def _n(x, d=0):
    return f"{x:,.{d}f}"


def _cols7(show_rates):
    """Sr No, Description, No, Qty, Unit, Rate, Total amount (rate column optional)."""
    if show_rates:
        return (["Sr. No", "Description", "No", "Qty", "Unit", "Rate (Rs)", "Total Amount (Rs)"],
                [12, 54, 14, 26, 16, 24, 36], ["C", "L", "R", "R", "L", "R", "R"])
    return (["Sr. No", "Description", "No", "Qty", "Unit", "Total Amount (Rs)"],
            [12, 64, 16, 32, 20, 38], ["C", "L", "R", "R", "L", "R"])


def _row7(sr, desc, no, qty, unit, rate, amount, show_rates):
    base = [str(sr), desc, no, qty, unit]
    return base + ([rate] if show_rates else []) + [amount]


def build_pdf(res, note=None, project="", client="", show_rates=True):
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=14 * mm, rightMargin=14 * mm, topMargin=14 * mm,
                            bottomMargin=14 * mm, title="Total Quantity and Cost Estimation - Engr. Fazal Wazir",
                            author="Engr. Fazal Wazir")
    now = datetime.now(PKT)
    o = res["order"]
    head = _style("h", HEAD_SIZE, True, TA_LEFT, BLUE)
    el = [
        Paragraph("Total Quantity and Cost Estimation", _style("t", TITLE_SIZE, True, TA_CENTER, BLUE)),
        Spacer(1, 4),
        Paragraph("Prepared by <b>Engr. Fazal Wazir</b>", _style("p", NAME_SIZE, True, TA_CENTER)),
        Spacer(1, 3),
        Paragraph(f"Downloaded: {now:%d %B %Y}, {now:%I:%M %p} (PKT)", _style("d", TABLE_SIZE, False, TA_CENTER)),
        Paragraph(f"Contact: {CONTACT}", _style("e", TABLE_SIZE, False, TA_CENTER)),
    ]
    info = " | ".join(x for x in [f"Project: {project}" if project else "", f"Prepared for: {client}" if client else ""] if x)
    if info:
        el.append(Paragraph(info, _style("i", TABLE_SIZE, False, TA_CENTER)))
    if note:
        el.append(Paragraph(note, _style("n", SMALL_SIZE + 1, False, TA_CENTER, colors.HexColor("#5b6770"))))
    bar = Table([[""]], colWidths=[182 * mm], rowHeights=[2])
    bar.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), ORANGE)]))
    el += [Spacer(1, 6), bar, Spacer(1, 8)]

    header, widths, aligns = _cols7(show_rates)

    # ---- table 1: item-wise estimate
    el.append(Paragraph("Item-wise quantity and cost", head))
    el.append(Spacer(1, 3))
    rows, sr = [], 0
    for r in res["rows"]:
        sr += 1
        rows.append(_row7(sr, r["Element"], _n(r["No"]) if r.get("No") else "-", _n(r["Qty"], 1), r["Unit"],
                          _n(r["Rate"], 2), _n(r["Amount"]), show_rates))
    for c in res.get("others", []):
        sr += 1
        rows.append(_row7(sr, c["Item"], "-", _n(c["Qty"], 2), c["Unit"], _n(c["Rate"], 2), _n(c["Amount"]), show_rates))
    if abs(res.get("rounding", 0)) >= 0.5:
        sr += 1
        rows.append(_row7(sr, "Rounding to whole bags and bricks", "-", "-", "-", "-", _n(res["rounding"]), show_rates))
    if rows:
        total = ["", "Total", "", "", ""] + ([""] if show_rates else []) + [_n(res["total"])]
        el.append(_table(header, rows, total, widths, aligns))

    # ---- table 2: material quantities
    el.append(Spacer(1, 12))
    el.append(Paragraph("Material quantity and cost (including wastage)", head))
    el.append(Spacer(1, 3))
    rate = {c["Item"]: c["Rate"] for c in res["costs"]}
    amt = {c["Item"]: c["Amount"] for c in res["costs"]}
    mats = [("Cement", o["c"], "bags", rate.get("Cement", 0), amt.get("Cement", 0), 0),
            ("Sand", o["s"], "cft", rate.get("Sand", 0), amt.get("Sand", 0), 0),
            ("Crush", o["a"], "cft", rate.get("Crush", 0), amt.get("Crush", 0), 0),
            ("Bricks", o["b"], "nos", rate.get("Bricks", 0) / 1000, amt.get("Bricks", 0), 0),
            ("Steel", o["st"], "kg", rate.get("Steel", 0), amt.get("Steel", 0), 0)]
    mrows = [_row7(i + 1, m[0], "-", _n(m[1]), m[2], _n(m[3], 2), _n(m[4]), show_rates) for i, m in enumerate(mats)]
    mtotal = ["", "Total material cost", "", "", ""] + ([""] if show_rates else []) + [_n(res["material"])]
    el.append(_table(header, mrows, mtotal, widths, aligns))

    # ---- table 3: bricks by wall
    if res["walls"]:
        el.append(Spacer(1, 12))
        el.append(Paragraph("Bricks: volume and number of bricks", head))
        el.append(Spacer(1, 3))
        bh = ["Sr. No", "Wall", "Thick (in)", "Volume (cft)", "Number of bricks", "Bricks + wastage", "Cost (Rs)"]
        brows = [[str(i + 1), w["Wall"], f"{w['Thickness (in)']:g}", _n(w["Volume (cft)"], 1), _n(w["Bricks (net)"]),
                  _n(w["Bricks (+wastage)"]), _n(w["Bricks cost (Rs)"])] for i, w in enumerate(res["walls"])]
        btotal = ["", "Total", "", _n(sum(w["Volume (cft)"] for w in res["walls"]), 1), _n(res["tot"]["b"]), _n(o["b"]),
                  _n(sum(w["Bricks cost (Rs)"] for w in res["walls"]))]
        el.append(_table(bh, brows, btotal, [12, 44, 18, 28, 30, 28, 22], ["C", "L", "R", "R", "R", "R", "R"]))

    # ---- table 4: labour
    labour = [c for c in res["costs"] if c["Item"].endswith("labour") or c["Item"] == "Steel fixing"]
    labour = [c for c in labour if c["Qty"] or c["Amount"]]
    if labour:
        el.append(Spacer(1, 12))
        el.append(Paragraph("Labour cost", head))
        el.append(Spacer(1, 3))
        lrows = [_row7(i + 1, c["Item"], "-", _n(c["Qty"], 1), c["Unit"], _n(c["Rate"], 2), _n(c["Amount"]), show_rates)
                 for i, c in enumerate(labour)]
        ltotal = ["", "Total labour cost", "", "", ""] + ([""] if show_rates else []) + [_n(sum(c["Amount"] for c in labour))]
        el.append(_table(header, lrows, ltotal, widths, aligns))

    el += [Spacer(1, 12), Paragraph("Estimate only. Final quantities depend on drawings and site conditions.",
                                    _style("f", SMALL_SIZE, False, TA_CENTER, colors.HexColor("#5b6770")))]
    doc.build(el)
    return buf.getvalue()
