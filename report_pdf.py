"""PDF report. Shows quantities and costs only (no rates, no formulas)."""
import functools
import io
import os
import re
from datetime import datetime, timedelta, timezone

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle

from lang import UR as UR_APP

CONTACT = "civil.engr.fazal@outlook.com"
PKT = timezone(timedelta(hours=5))
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------- Urdu support (used only when lang="ur") ----------------
UR_PDF = {
    "QUANTITY & COST ESTIMATION REPORT": "کوانٹٹی اور لاگت کے تخمینے کی رپورٹ",
    "Status: Not Authorized": "اسٹیٹس: غیر مجاز",
    "Prepared by: Engr. Fazal Wazir": "تیار کردہ: انجینئر فضل وزیر",
    "Contact": "رابطہ",
    "Date": "تاریخ",
    "Page {n} of {m}": "صفحہ {n} از {m}",
    "Project": "پروجیکٹ",
    "Prepared for": "کس کے لیے",
    "Location": "لوکیشن",
    "Summary (including wastage)": "خلاصہ (ضیاع سمیت)",
    "Item": "آئٹم",
    "Quantity": "مقدار",
    "Unit": "یونٹ",
    "bags (50 kg)": "تھیلے (50 کلو)",
    "tons": "ٹن",
    "Total cost": "کل لاگت",
    "Quantity of each item": "ہر آئٹم کی مقدار",
    "Bricks by wall: volume and number of bricks": "دیوار کے حساب سے اینٹیں: حجم اور تعداد",
    "Thick (in)": "موٹائی (انچ)",
    "Volume cft": "حجم cft",
    "Bricks net": "اینٹیں (صاف)",
    "Bill of quantities (BOQ) and cost": "بل آف کوانٹٹیز (BOQ) اور لاگت",
    "Sr": "نمبر",
    "External wall 9 in": "بیرونی دیوار 9 انچ",
    "Internal wall 4.5 in": "اندرونی دیوار 4.5 انچ",
    "Estimate only. Final quantities depend on drawings and site conditions. Prepared with the Engr. Fazal Wazir quantity estimator. Contact":
        "یہ صرف تخمینہ ہے۔ حتمی مقدار نقشے اور سائٹ کے حالات پر منحصر ہے۔ یہ رپورٹ انجینئر فضل وزیر کے کوانٹٹی تخمینہ ایپ سے تیار کی گئی۔ رابطہ",
    "Punjab": "پنجاب",
    "Khyber Pakhtunkhwa (KPK)": "خیبر پختونخوا (KPK)",
    "Sindh": "سندھ",
    "Balochistan": "بلوچستان",
    "nos": "عدد",
}
UR_MONTHS = ["جنوری", "فروری", "مارچ", "اپریل", "مئی", "جون", "جولائی", "اگست", "ستمبر", "اکتوبر", "نومبر", "دسمبر"]
_ARABIC = re.compile("[\u0600-\u06FF]")
_fonts_ready = False


def _setup_urdu_fonts():
    global _fonts_ready
    if _fonts_ready:
        return
    pdfmetrics.registerFont(TTFont("Urdu", os.path.join(HERE, "NotoNaskhUrdu-Regular.ttf")))
    pdfmetrics.registerFont(TTFont("Urdu-Bold", os.path.join(HERE, "NotoNaskhUrdu-Bold.ttf")))
    _fonts_ready = True


def _shape(text):
    """Join Urdu letters and put them in visual order so reportlab prints them correctly."""
    if not _ARABIC.search(text):
        return text
    import arabic_reshaper
    from bidi.algorithm import get_display
    return get_display(arabic_reshaper.reshape(text), base_dir="R")


def _tr(text, ur):
    if not ur:
        return text
    return UR_PDF.get(text) or UR_APP.get(text) or text


def _urdu_date(d):
    return f"{d.day} {UR_MONTHS[d.month - 1]} {d.year}"


class NumberedCanvas(canvas.Canvas):
    ur = False

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_header_footer(num_pages)
            super().showPage()
        super().save()

    def draw_header_footer(self, page_count):
        page_width, page_height = A4
        center_x = page_width / 2.0

        ur = self.ur
        FN, FB = ("Urdu", "Urdu-Bold") if ur else ("Helvetica", "Helvetica-Bold")

        def X(t):
            return _shape(_tr(t, ur))

        today = datetime.now(PKT).date()
        date_txt = _urdu_date(today) if ur else f"{today:%d %B %Y}"

        self.saveState()
        self.setFillColor(colors.black)
        self.setStrokeColor(colors.black)

        # --- HAR PAGE KA HEADER ---
        # 1. Main Title
        self.setFont(FB, 16)
        self.drawCentredString(center_x, page_height - 16 * mm, X("QUANTITY & COST ESTIMATION REPORT"))

        # 2. Status (Engr. Fazal Wazir se upar)
        self.setFont(FB, 9.5)
        self.drawCentredString(center_x, page_height - 22 * mm, X("Status: Not Authorized"))

        # 3. Prepared by
        self.setFont(FN, 9.5)
        self.drawCentredString(center_x, page_height - 27 * mm, X("Prepared by: Engr. Fazal Wazir"))

        # 4. Contact & Date
        self.setFont(FN, 8.5)
        self.drawCentredString(
            center_x,
            page_height - 32 * mm,
            _shape(f"{_tr('Contact', ur)}: {CONTACT}  |  {_tr('Date', ur)}: {date_txt}") if ur
            else f"Contact: {CONTACT}  |  Date: {date_txt}",
        )

        # Header ke niche black line
        self.setLineWidth(1.0)
        self.line(16 * mm, page_height - 35 * mm, page_width - 16 * mm, page_height - 35 * mm)

        # --- HAR PAGE KA FOOTER (Page Numbering) ---
        self.setLineWidth(0.5)
        self.line(16 * mm, 16 * mm, page_width - 16 * mm, 16 * mm)

        self.setFont(FN, 8.5)
        self.drawCentredString(center_x, 11 * mm, X("Page {n} of {m}").format(n=self._pageNumber, m=page_count) if not ur
                               else _shape(_tr("Page {n} of {m}", ur).format(n=self._pageNumber, m=page_count)))

        self.restoreState()


def _table(data, widths=None, bold_last=False, fn="Helvetica", fb="Helvetica-Bold", fs=8.5):
    t = Table(data, colWidths=widths, repeatRows=1)
    style = [
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
        ("FONTNAME", (0, 0), (-1, -1), fn),
        ("FONTNAME", (0, 0), (-1, 0), fb),
        ("FONTSIZE", (0, 0), (-1, -1), fs),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.black),
        ("LINEBELOW", (0, 0), (-1, 0), 1.0, colors.black),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    if bold_last:
        style += [
            ("FONTNAME", (0, -1), (-1, -1), fb),
            ("LINEABOVE", (0, -1), (-1, -1), 0.8, colors.black),
        ]
    t.setStyle(TableStyle(style))
    return t


def _wrap(text, font, size, width, ur):
    """Urdu lines must be wrapped before shaping, otherwise the word order of a wrapped line comes out reversed."""
    if not ur:
        return text
    words, lines, cur = text.split(" "), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if cur and pdfmetrics.stringWidth(_shape(trial), font, size) > width:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    lines.append(cur)
    return "<br/>".join(_shape(x) for x in lines)


def build_pdf(res, note=None, project="", client="", show_rates=False, province="", lang="en"):
    ur = lang == "ur"
    if ur:
        _setup_urdu_fonts()
    FN, FB = ("Urdu", "Urdu-Bold") if ur else ("Helvetica", "Helvetica-Bold")

    def X(t):  # translate and shape one short text
        return _shape(_tr(t, ur)) if ur else t

    buf = io.BytesIO()
    page_width, page_height = A4

    # Top aur Bottom margin zyada rakha hai taake har page ke header aur footer ko jagah mile
    doc = BaseDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=16 * mm,
        rightMargin=16 * mm,
        topMargin=38 * mm,
        bottomMargin=20 * mm,
        title="QUANTITY & COST ESTIMATION REPORT - Engr. Fazal Wazir",
        author="Engr. Fazal Wazir",
    )

    frame = Frame(
        doc.leftMargin,
        doc.bottomMargin,
        page_width - doc.leftMargin - doc.rightMargin,
        page_height - doc.topMargin - doc.bottomMargin,
        id="normal",
        leftPadding=0,
        rightPadding=0,
        topPadding=0,
        bottomPadding=0,
    )
    doc.addPageTemplates([PageTemplate(id="report", frames=[frame])])

    ss = getSampleStyleSheet()
    sub = ParagraphStyle(
        "s",
        parent=ss["Normal"],
        fontName=FN,
        leading=15 if ur else 12,  # 12 = reportlab default
        fontSize=10,
        textColor=colors.black,
        alignment=1,
    )
    h = ParagraphStyle(
        "h",
        parent=ss["Heading2"],
        fontName=FB,
        fontSize=11.5,
        leading=20 if ur else 18,  # 18 = reportlab default for Heading2
        textColor=colors.black,
        alignment=1,
        spaceBefore=12,
        spaceAfter=5,
    )
    small = ParagraphStyle(
        "sm",
        parent=ss["Normal"],
        fontName=FN,
        leading=12,
        fontSize=8,
        textColor=colors.black,
        alignment=1,
    )
    full_w = page_width - doc.leftMargin - doc.rightMargin
    TB = functools.partial(_table, fn=FN, fb=FB, fs=10 if ur else 8.5)  # Naskh letters are smaller, so 10 pt matches 8.5 pt Helvetica

    def para(text, style):
        """Paragraph from an English or Urdu text (translated and wrapped for Urdu)."""
        if not ur:
            return Paragraph(text, style)
        return Paragraph(_wrap(_tr(text, ur), style.fontName, style.fontSize, full_w, ur), style)

    o = res["order"]
    el = []

    parts = [(f"{_tr('Project', ur)}: {project}" if project else ""),
             (f"{_tr('Prepared for', ur)}: {client}" if client else ""),
             (f"{_tr('Location', ur)}: {_tr(province, ur)}" if province else "")]
    info = " | ".join(x for x in parts if x)
    if info:
        el.append(para(info, sub) if ur else Paragraph(info, sub))

    if note:
        el.append(Spacer(1, 4))
        el.append(para(note, sub) if ur else Paragraph(note, sub))

    el.append(para("Summary (including wastage)", h))
    el.append(
        TB(
            [
                [X("Item"), X("Quantity"), X("Unit")],
                [X("Cement"), f"{o['c']:,}", X("bags (50 kg)")],
                [X("Sand"), f"{o['s']:,.0f}", "cft"],
                [X("Crush"), f"{o['a']:,.0f}", "cft"],
                [X("Bricks"), f"{o['b']:,}", X("nos")],
                [X("Steel"), f"{o['st']:,.0f}", f"kg ({o['st'] / 1000:.2f} {X('tons')})" if not ur
                 else _shape(f"kg | {o['st'] / 1000:.2f} {_tr('tons', ur)}")],
                [X("Total cost"), f"Rs {res['total']:,.0f}", ""],
            ],
            [70 * mm, 55 * mm, 53 * mm],
            bold_last=True,
        )
    )

    if res["rows"]:
        el.append(para("Quantity of each item", h))
        d = [[X(x) for x in ["Element", "Qty", "Cement bags", "Sand cft", "Crush cft", "Bricks", "Steel kg"]]]
        for r in res["rows"]:
            d.append([
                X(r["Element"]),
                f"{r['Qty']:,.1f} {r['Unit']}",
                f"{r['Cement_bags']:,.1f}" if r["Cement_bags"] else "-",
                f"{r['Sand_cft']:,.1f}" if r["Sand_cft"] else "-",
                f"{r['Crush_cft']:,.1f}" if r["Crush_cft"] else "-",
                f"{r['Bricks']:,.0f}" if r["Bricks"] else "-",
                f"{r['Steel_kg']:,.0f}" if r["Steel_kg"] else "-",
            ])
        d.append([
            X("Order quantity"),
            "",
            f"{o['c']:,}",
            f"{o['s']:,.0f}",
            f"{o['a']:,.0f}",
            f"{o['b']:,}",
            f"{o['st']:,.0f}",
        ])
        el.append(
            TB(
                d,
                [38 * mm, 32 * mm, 24 * mm, 22 * mm, 22 * mm, 20 * mm, 20 * mm],
                bold_last=True,
            )
        )

    if res["walls"]:
        el.append(para("Bricks by wall: volume and number of bricks", h))
        d = [[X(x) for x in ["Wall", "Thick (in)", "Net area sq ft", "Volume cft", "Bricks net", "Bricks + wastage", "Cost (Rs)"]]]
        for w in res["walls"]:
            d.append([
                X(w["Wall"]),
                f"{w['Thickness (in)']:g}",
                f"{w['Net area (sq ft)']:,.0f}",
                f"{w['Volume (cft)']:,.1f}",
                f"{w['Bricks (net)']:,.0f}",
                f"{w['Bricks (+wastage)']:,.0f}",
                f"{w['Bricks cost (Rs)']:,.0f}",
            ])
        d.append([
            X("Total"),
            "",
            "",
            f"{sum(w['Volume (cft)'] for w in res['walls']):,.1f}",
            f"{res['tot']['b']:,.0f}",
            f"{o['b']:,}",
            f"{sum(w['Bricks cost (Rs)'] for w in res['walls']):,.0f}",
        ])
        el.append(
            TB(
                d,
                [36 * mm, 18 * mm, 26 * mm, 24 * mm, 24 * mm, 28 * mm, 22 * mm],
                bold_last=True,
            )
        )

    el.append(para("Bill of quantities (BOQ) and cost", h))
    head = [X(x) for x in ["Sr", "Item", "Unit", "Quantity"] + (["Rate (Rs)"] if show_rates else []) + ["Amount (Rs)"]]
    d = [head]
    n = 0
    for c in res["costs"]:
        if c["Qty"] or c["Amount"]:
            n += 1
            d.append(
                [str(n), X(c["Item"]), X(c["Unit"]), f"{c['Qty']:,.2f}"]
                + ([f"{c['Rate']:,.2f}"] if show_rates else [])
                + [f"{c['Amount']:,.0f}"]
            )
    d.append(["", X("Total"), "", ""] + ([""] if show_rates else []) + [f"{res['total']:,.0f}"])
    widths = [10, 54, 22, 30, 28, 34] if show_rates else [10, 66, 26, 34, 42]
    bt = TB(d, [w * mm for w in widths], bold_last=True)
    bt.setStyle(TableStyle([("ALIGN", (1, 0), (1, -1), "LEFT")]))
    el.append(bt)

    el += [
        Spacer(1, 10),
        (Paragraph(
            "Estimate only. Final quantities depend on drawings and site conditions. "
            "Prepared with the Engr. Fazal Wazir quantity estimator. Contact: " + CONTACT,
            small,
        ) if not ur else Paragraph(
            _wrap(_tr("Estimate only. Final quantities depend on drawings and site conditions. "
                      "Prepared with the Engr. Fazal Wazir quantity estimator. Contact", ur) + ": " + CONTACT,
                  FN, 8, full_w, ur), small)),
    ]

    # NumberedCanvas pass kiya gaya hai taake har page par header aur page number aaye
    canvas_cls = type("PdfCanvas", (NumberedCanvas,), {"ur": ur})
    doc.build(el, canvasmaker=canvas_cls)
    return buf.getvalue()
