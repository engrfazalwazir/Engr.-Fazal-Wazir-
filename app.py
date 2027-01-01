import math
import urllib.parse

import pandas as pd
import streamlit as st

from fw_auth import require_login
import dxf
from emailer import error_code, send_report, smtp_settings, valid_email
from report_pdf import build_pdf
from calc import DEFAULT_R, DEFAULT_S, MIXC, MIXM, compute, report_text
from lang import UR as UR_WORDS, make_t
from rates import PROVINCES, get_rates
from doors_windows import doors_windows_section, doors_windows_lines
dw = doors_windows_section(province)
VERSION = "31-Dec-A"

st.set_page_config(page_title="Engr. Fazal Wazir | Quantity & Cost Estimator", page_icon="🏗️", layout="wide",
                   initial_sidebar_state="auto")

# ---- the ☰ menu (sidebar). Containers are created first so the order stays the same even when the page stops early. ----
sb_lang, sb_dxf, sb_report, sb_contact, sb_account = (st.sidebar.container() for _ in range(5))
with sb_lang:
    lang_choice = st.radio("Language / زبان", ["English", "اردو"], horizontal=True, key="lang")
UR = lang_choice == "اردو"
T = make_t("ur" if UR else "en")


def BL(s):
    """Grid column headers stay the same in both languages (English / اردو), so typed values are never lost on a language switch."""
    return f"{s} / {UR_WORDS[s]}"

# ---------------- Terms & Conditions ----------------
TERMS = {
    "en": [
        ("1. About this estimator", "This tool gives approximate quantities (bricks, cement, sand, crush, steel) and cost for building work. It is prepared by Engr. Fazal Wazir."),
        ("2. Estimate only", "Results are approximate. They come from standard formulas and from the sizes you enter or the drawing you upload. They are not a structural design, not a drawing and not a tender document."),
        ("3. Quick estimate", "The quick estimate uses standard sizes (column spacing, footing size, wall height, steel percentages). Your real building may differ. For an exact estimate from your drawings, contact Engr. Fazal Wazir."),
        ("4. Wastage and rounding", "Quantities include standard wastage (bricks 5%, cement 3%, sand 5%, crush 5%, steel 5%). Cement is rounded up to whole bags and bricks to whole bricks."),
        ("5. Rates", "Costs use the province-wise rates set by Engr. Fazal Wazir. Rates are indicative only. Market and labour rates change often, so get supplier and contractor quotes before you buy or sign a contract."),
        ("6. Drawing (DXF) upload", "The app reads lines and shapes from your DXF file. You must confirm the drawing unit and size. A wrong unit, wrong layer choice or shapes that are not closed give wrong quantities. Doors and windows are only what you enter."),
        ("7. Your responsibility", "Check quantities and costs before you buy material, sign a contract or take a loan. For structural design and safety, consult a registered engineer."),
        ("8. Report status", "The PDF report is marked 'Not Authorized'. It is not a certified or approved document unless it is signed and stamped by Engr. Fazal Wazir."),
        ("9. No liability", "To the extent allowed by law, Engr. Fazal Wazir is not responsible for any loss or extra cost that results from using this estimate."),
        ("10. Your data", "Your email is used only to log you in and to send you your report. A copy of an emailed report goes to Engr. Fazal Wazir. The app keeps you logged in with a cookie in your browser until you press Log out. We do not sell your data."),
        ("11. Changes", "The app, the rates and these terms may change at any time without notice."),
        ("12. Contact and law", "Questions: civil.engr.fazal@outlook.com. These terms follow the laws of Pakistan."),
    ],
    "ur": [
        ("1. اس تخمینے کے بارے میں", "یہ ٹول عمارتی کام کی اندازاً مقدار (اینٹیں، سیمنٹ، ریت، کرش، سریا) اور لاگت بتاتا ہے۔ اسے انجینئر فضل وزیر نے تیار کیا ہے۔"),
        ("2. صرف تخمینہ", "نتائج اندازاً ہیں۔ یہ معیاری فارمولوں اور آپ کے دیے ہوئے سائز یا اپلوڈ کی ہوئی ڈرائنگ سے نکلتے ہیں۔ یہ سٹرکچرل ڈیزائن، نقشہ یا ٹینڈر دستاویز نہیں ہیں۔"),
        ("3. فوری تخمینہ", "فوری تخمینہ معیاری سائز (کالموں کا فاصلہ، فُٹنگ کا سائز، دیوار کی اونچائی، سریے کا فیصد) پر بنتا ہے۔ آپ کی اصل عمارت مختلف ہو سکتی ہے۔ اپنے نقشے کے مطابق درست تخمینے کے لیے انجینئر فضل وزیر سے رابطہ کریں۔"),
        ("4. ضیاع اور راؤنڈنگ", "مقداروں میں معیاری ضیاع شامل ہے (اینٹیں 5%، سیمنٹ 3%، ریت 5%، کرش 5%، سریا 5%)۔ سیمنٹ پورے تھیلوں اور اینٹیں پوری اینٹوں تک اوپر کی طرف راؤنڈ ہوتی ہیں۔"),
        ("5. ریٹ", "لاگت انجینئر فضل وزیر کے مقرر کردہ صوبے کے ریٹ پر بنتی ہے۔ ریٹ صرف رہنمائی کے لیے ہیں۔ مارکیٹ اور مزدوری کے ریٹ بدلتے رہتے ہیں، اس لیے خریداری یا ٹھیکے سے پہلے سپلائر اور ٹھیکیدار سے اصل ریٹ لیں۔"),
        ("6. ڈرائنگ (DXF) اپلوڈ", "ایپ آپ کی DXF فائل سے لائنیں اور شکلیں پڑھتی ہے۔ ڈرائنگ کا یونٹ اور سائز آپ کو خود تصدیق کرنا ہوتا ہے۔ غلط یونٹ، غلط لیئر یا بند نہ ہونے والی شکلوں سے مقدار غلط آتی ہے۔ دروازے کھڑکیاں صرف وہی ہیں جو آپ لکھیں۔"),
        ("7. آپ کی ذمہ داری", "میٹیریل خریدنے، ٹھیکہ کرنے یا قرض لینے سے پہلے مقداریں اور لاگت خود چیک کریں۔ سٹرکچرل ڈیزائن اور حفاظت کے لیے رجسٹرڈ انجینئر سے مشورہ لیں۔"),
        ("8. رپورٹ کی حیثیت", "پی ڈی ایف رپورٹ پر 'Not Authorized' لکھا ہوتا ہے۔ جب تک اس پر انجینئر فضل وزیر کے دستخط اور مہر نہ ہو، یہ مصدقہ یا منظور شدہ دستاویز نہیں۔"),
        ("9. ذمہ داری سے استثنا", "قانون جہاں تک اجازت دے، اس تخمینے کے استعمال سے ہونے والے کسی نقصان یا اضافی خرچ کی ذمہ داری انجینئر فضل وزیر پر نہیں ہو گی۔"),
        ("10. آپ کا ڈیٹا", "آپ کی ای میل صرف لاگ اِن کرنے اور آپ کو رپورٹ بھیجنے کے لیے استعمال ہوتی ہے۔ ای میل کی گئی رپورٹ کی ایک کاپی انجینئر فضل وزیر کو بھی جاتی ہے۔ لاگ آؤٹ کرنے تک ایپ آپ کے براؤزر کی کوکی سے آپ کو لاگ اِن رکھتی ہے۔ ہم آپ کا ڈیٹا فروخت نہیں کرتے۔"),
        ("11. تبدیلیاں", "ایپ، ریٹ اور یہ شرائط کسی بھی وقت بغیر اطلاع بدل سکتے ہیں۔"),
        ("12. رابطہ اور قانون", "سوالات کے لیے: civil.engr.fazal@outlook.com۔ یہ شرائط پاکستان کے قوانین کے تحت ہیں۔"),
    ],
}


def show_terms():
    for title, body in TERMS["ur" if UR else "en"]:
        st.markdown(f"**{title}**  \n{body}")
    st.caption("Last updated: 1 January 2027")

with sb_contact:
    st.divider()
    st.markdown(f"**{T('Contact Engr. Fazal Wazir')}**")
    st.caption(T("For any query, or for an exact estimate from your drawings, write to:"))
    st.code("civil.engr.fazal@outlook.com", language=None)
    st.link_button("✉ Email", "mailto:civil.engr.fazal@outlook.com?subject=Estimate%20query")
    st.caption(f"{T('Hosted with Streamlit')} · version {VERSION}")

URDU_CSS = """
<style>
[data-testid="stMarkdownContainer"],[data-testid="stWidgetLabel"],[data-testid="stCaptionContainer"],[data-testid="stAlert"],
.fw-head,.fw-tile,.fw-bar,.stRadio label,.stCheckbox label,.stButton button,.stDownloadButton button,.stLinkButton a,
[data-testid="stExpander"] summary,[data-testid="stTab"]{direction:rtl;text-align:right;font-family:'Noto Naskh Arabic','IBM Plex Sans',serif!important;line-height:1.9}
.fw-brand{font-family:'Barlow Condensed',sans-serif}
h1,h2,h3{text-transform:none!important;font-family:'Noto Naskh Arabic',serif!important}
table.fw-res{direction:rtl}.fw-res th,.fw-res td,.fw-res th:first-child,.fw-res td:first-child{text-align:right}
.fw-tile .k,.fw-res thead th{text-transform:none;letter-spacing:0}
</style>
""" if UR else ""
st.markdown(URDU_CSS, unsafe_allow_html=True)

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700&family=IBM+Plex+Sans:wght@400;500;600&family=Noto+Naskh+Arabic:wght@400;600&display=swap');
#MainMenu{visibility:hidden}footer{visibility:hidden}[data-testid="stToolbarActions"],[data-testid="stMainMenu"],[data-testid="stAppDeployButton"],[data-testid="stDecoration"],[data-testid="stStatusWidget"]{display:none}
[data-testid="stToolbar"]{pointer-events:none;background:transparent}
[data-testid="stHeader"]{background:transparent;height:0;min-height:0;pointer-events:none}
[data-testid="stExpandSidebarButton"],[data-testid="stSidebarCollapsedControl"]{pointer-events:auto;position:fixed;top:10px;left:10px;z-index:1000002;
  background:#17222b;border-radius:6px;width:44px;height:44px;display:flex;align-items:center;justify-content:center;margin:0;padding:0}
[data-testid="stExpandSidebarButton"] *,[data-testid="stSidebarCollapsedControl"] *{visibility:hidden}
[data-testid="stExpandSidebarButton"],[data-testid="stSidebarCollapsedControl"]{
  background-image:linear-gradient(#fff,#fff),linear-gradient(#fff,#fff),linear-gradient(#fff,#fff);
  background-size:24px 3px;background-repeat:no-repeat;background-position:center 12px,center 20px,center 28px}
html,body,[class*="css"],.stApp{font-family:'IBM Plex Sans',system-ui,sans-serif}
.block-container{max-width:1000px;padding-top:1rem;padding-bottom:5rem}
.fw-head{background:#0e5a8a;color:#fff;padding:16px 20px 16px 66px;border-bottom:4px solid #d4560f}
.fw-brand{font-family:'Barlow Condensed',sans-serif;font-size:28px;font-weight:700;line-height:1;text-transform:uppercase;letter-spacing:1px}
.fw-sub{opacity:.9;margin-top:4px;font-size:14px}
h1,h2,h3{font-family:'Barlow Condensed',sans-serif!important;text-transform:uppercase;color:#17222b!important;letter-spacing:.2px}
.fw-tiles{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:12px 0}
@media (min-width:700px){.fw-tiles{grid-template-columns:repeat(3,minmax(0,1fr))}}
.fw-tile{background:#fbfbf8;border:1px solid #cfd4cc;border-left:4px solid #0e5a8a;padding:10px 12px;min-width:0}
.fw-tile .k{font-size:12px;color:#5b6770;text-transform:uppercase;letter-spacing:.6px}
.fw-tile .v{font-family:'Barlow Condensed',sans-serif;font-size:30px;font-weight:700;line-height:1.1;color:#17222b;overflow-wrap:anywhere}
.fw-tile .u{font-size:12px;color:#5b6770}
.fw-tile.total{grid-column:1/-1;border-left-color:#d4560f;background:#e7f0f6}
.fw-tile.total .v{font-size:40px;color:#d4560f}
.fw-scroll{overflow-x:auto;margin-bottom:12px}
table.fw-res{border-collapse:collapse;width:100%;min-width:560px;font-size:14px;background:#fbfbf8;color:#17222b}
.fw-res th,.fw-res td{padding:6px 8px;border-bottom:1px solid #cfd4cc;text-align:right;white-space:nowrap}
.fw-res th:first-child,.fw-res td:first-child{text-align:left}
.fw-res thead th{font-size:12px;text-transform:uppercase;letter-spacing:.5px;color:#5b6770}
.fw-res tr.sum td{font-weight:600;border-top:2px solid #17222b}
.fw-res tr.order td{font-weight:700;background:#e7f0f6}
.fw-bar{position:fixed;left:0;right:0;bottom:0;background:#17222b;color:#eceee9;display:flex;justify-content:space-between;align-items:center;gap:10px;padding:10px 16px;z-index:999;font-size:14px}
.fw-bar b{font-family:'Barlow Condensed',sans-serif;font-size:22px}
</style>
<div class="fw-head"><div class="fw-brand">Engr. Fazal Wazir BOQ</div>
<div class="fw-sub">__SUB__</div></div>""".replace("__SUB__", T("Civil quantity & cost estimator · cement, sand, crush, bricks, steel").replace("&", "&amp;")),
    unsafe_allow_html=True,
)


def fmt(n, d=0):
    return f"{n:,.{d}f}"


def tile(k, v, u, cls=""):
    return f'<div class="fw-tile {cls}"><div class="k">{k}</div><div class="v">{v}</div><div class="u">{u}</div></div>'


def html_table(headers, rows, last=None):
    h = "<div class='fw-scroll'><table class='fw-res'><thead><tr>" + "".join(f"<th>{x}</th>" for x in headers) + "</tr></thead><tbody>"
    for r in rows:
        h += "<tr>" + "".join(f"<td>{x}</td>" for x in r) + "</tr>"
    if last:
        h += "<tr class='order'>" + "".join(f"<td>{x}</td>" for x in last) + "</tr>"
    return h + "</tbody></table></div>"


# ---------------- sample data ----------------
SAMPLE = {
    "foot": [dict(name="F1", qty=12, l=4.0, w=4.0, t=12.0, dep=4.0, mix="1:2:4", st=0.8)],
    "cols": [dict(name="C1", qty=12, b=9.0, h=12.0, ht=10.0, mix="1:2:4", nb=6, dia=16.0, td=8.0, sp=6.0)],
    "beams": [dict(name="Plinth beam", len=140.0, w=9.0, d=12.0, mix="1:2:4", st=1.5),
              dict(name="Roof beam", len=140.0, w=9.0, d=15.0, mix="1:2:4", st=1.5)],
    "slabs": [dict(name="Roof slab", area=800.0, t=5.0, mix="1:2:4", st=0.8)],
    "walls": [dict(name="External 9 in", len=140.0, ht=10.0, thk="9", open="1*(3*7)+4*(4*4)", sides="2"),
              dict(name="Internal 4.5 in", len=90.0, ht=10.0, thk="4.5", open="5*(3*7)", sides="2")],
    "other": [dict(name="Floor tiles", qty=750.0, unit="sq ft", rate=160.0)],
}
EMPTY_COLS = {
    "foot": ["name", "qty", "l", "w", "t", "dep", "mix", "st"],
    "cols": ["name", "qty", "b", "h", "ht", "mix", "nb", "dia", "td", "sp"],
    "beams": ["name", "len", "w", "d", "mix", "st"],
    "slabs": ["name", "area", "t", "mix", "st"],
    "walls": ["name", "len", "ht", "thk", "open", "sides"],
    "other": ["name", "qty", "unit", "rate"],
}


TEXT_COLS = {"name", "mix", "thk", "open", "sides", "unit"}


def _blank_frame(k):
    cols = EMPTY_COLS[k]
    return pd.DataFrame({c: pd.Series(dtype="object" if c in TEXT_COLS else "float64") for c in cols})


def load(kind):
    st.session_state["data"] = {k: pd.DataFrame(v, columns=EMPTY_COLS[k]) for k, v in SAMPLE.items()} if kind == "sample" \
        else {k: _blank_frame(k) for k in EMPTY_COLS}
    st.session_state["ver"] = st.session_state.get("ver", 0) + 1


if "data" not in st.session_state:
    load("blank")
data = st.session_state["data"]
EDITED = {}
ver = st.session_state["ver"]


# ---------------- fixed settings and rates (owner only) ----------------
# Users never see or change these. Rates come from Streamlit Secrets ([rates] section), so they are not in the GitHub code.
S = dict(DEFAULT_S)

# ---------------- mode: quick estimate or detailed BOQ (both open to everyone) ----------------
def secret_flag(name, default=False):
    try:
        return bool(st.secrets[name])
    except Exception:
        return default


SHOW_RATES = secret_flag("show_rates", True)
USER_EMAIL = require_login(T, st.secrets, account=sb_account, terms=show_terms)  # stops here until the visitor has logged in (if login is configured)
with sb_dxf:
    st.divider()
    st.markdown(f"**{T('Import from DXF drawing')}**")
    drawing = st.file_uploader(T("Upload DXF file"), type=["dxf", "dwg"], key="dxf_file")
    st.caption(T("The drawing unit is read from the file and you confirm it before anything is imported. DWG files must be saved as DXF first."))
pc1, pc2 = st.columns(2)
project = pc1.text_input(T("Project name (optional)"), key="project")
client = pc2.text_input(T("Prepared for (optional)"), key="client")
province = st.selectbox(T("Project location (province)"), list(PROVINCES), index=None, key="province",
                        format_func=lambda k: PROVINCES[k][1], placeholder=T("Choose province"))
province = st.selectbox("Province", ["Punjab", "KPK", "Sindh", "Balochistan"])
dw = doors_windows_section(province.lower())
province = st.selectbox(
    "Province",
    ["Punjab", "KPK", "Sindh", "Balochistan"],
)
dw = doors_windows_section(province.lower())
if province is None:
    with sb_report:
        st.divider()
        st.caption(T("Choose the province to get the report."))
    if drawing is not None:
        st.success(T("Drawing received. Choose the province to read it."))
    st.info(T("Please choose the project province first. The rates of that province are used for the estimate."))
    st.caption(f"Engr. Fazal Wazir · version {VERSION}")
    st.stop()
PROV_NAME = PROVINCES[province][0]
R, rate_src = get_rates(province, st.secrets)


def load_drawing(tables_from_drawing):
    st.session_state["data"] = {k: pd.DataFrame(tables_from_drawing[k], columns=EMPTY_COLS[k]) if tables_from_drawing.get(k)
                                else _blank_frame(k) for k in EMPTY_COLS}
    st.session_state["ver"] = st.session_state.get("ver", 0) + 1
    st.session_state["mode"] = "detailed"
    st.session_state["drawing_loaded"] = True


@st.cache_data(show_spinner=False, max_entries=3)
def read_drawing(raw):
    return dxf.read_dxf(raw)


def drawing_panel(file):
    if file.name.lower().endswith(".dwg"):
        st.warning(T("DWG files cannot be read. In AutoCAD use Save As, choose DXF, then upload the DXF file."))
        return
    if file.size > 15 * 1024 * 1024:
        st.error(T("The file is larger than 15 MB. Keep only the needed layers and save again."))
        return
    try:
        unit_in_file, layers = read_drawing(file.getvalue())
    except ValueError:
        st.warning(T("DWG files cannot be read. In AutoCAD use Save As, choose DXF, then upload the DXF file."))
        return
    except Exception:
        st.error(T("This drawing could not be read. Save it again as DXF and retry."))
        return
    if not layers:
        st.error(T("No lines or shapes were found in this drawing."))
        return
    fid = file.file_id
    units = list(dxf.UNITS)
    unit = st.selectbox(T("Unit used in the drawing"), units, index=units.index(unit_in_file) if unit_in_file else None,
                        placeholder=T("Choose unit"), key=f"dxf-unit-{fid}")
    if unit_in_file:
        st.caption(T("The file says its unit is: {u}. Check the size below.").format(u=unit_in_file))
    else:
        st.warning(T("The file does not say which unit it uses. Please choose it."))
    if unit is None:
        return

    names = sorted(layers)
    guess = dxf.guess_layers(names)
    labels = {"foot": "Footing layers", "cols": "Column layers", "beams": "Beam layers", "slabs": "Slab layers",
              "wall9": "9 in wall layers", "wall45": "4.5 in wall layers"}
    cols = st.columns(2)
    pick = {k: cols[i % 2].multiselect(T(v), names, default=guess[k], key=f"dxf-{k}-{fid}") for i, (k, v) in enumerate(labels.items())}
    chosen = [n for v in pick.values() for n in v]
    if not chosen:
        st.info(T("Choose which layers hold footings, columns, beams, slabs and walls."))
        return
    if len(chosen) != len(set(chosen)):
        st.error(T("The same layer is chosen twice. Each layer can be used only once."))
        return

    faces = ["Single centre line", "Two lines (both faces)"]
    a, b = st.columns(2)
    wall_two = a.radio(T("Walls are drawn as"), faces, index=1, format_func=T, key=f"dxf-wf-{fid}") == faces[1]
    beam_two = b.radio(T("Beams are drawn as"), faces, index=1, format_func=T, key=f"dxf-bf-{fid}") == faces[1]
    st.caption(T("A plan does not show heights and thickness. Enter them here (feet and inches)."))
    a, b, c, d = st.columns(4)
    wall_ht = a.number_input(T("Wall height (ft)"), 1.0, 30.0, 10.0, 0.5, key="dxf_wall_ht")
    col_ht = b.number_input(T("Column height (ft)"), 1.0, 60.0, 10.0, 0.5, key="dxf_col_ht")
    slab_t = c.number_input(T("Slab thickness (in)"), 3.0, 18.0, 5.0, 0.5, key="dxf_slab_t")
    beam_d = d.number_input(T("Beam depth (in)"), 6.0, 48.0, 15.0, 1.0, key="dxf_beam_d")
    a, b, c, d = st.columns(4)
    foot_t = a.number_input(T("Footing thickness (in)"), 6.0, 48.0, 12.0, 1.0, key="dxf_foot_t")
    foot_dep = b.number_input(T("Excavation depth (ft)"), 1.0, 20.0, 4.0, 0.5, key="dxf_foot_dep")
    beam_w = c.number_input(T("Beam width (in)"), 6.0, 36.0, 9.0, 1.0, key="dxf_beam_w")
    openings = d.number_input(T("Total openings, all walls (sq ft)"), 0.0, 100000.0, 0.0, 10.0, key="dxf_open")

    out = {"foot": [], "cols": [], "beams": [], "slabs": [], "walls": []}
    found, ignored = [], 0
    rects, skip = dxf.rectangles(layers, pick["foot"], unit)
    ignored += skip
    for i, (s_, l_, n_) in enumerate(rects, 1):
        out["foot"].append(dict(name=f"F{i}", qty=n_, l=round(l_, 3), w=round(s_, 3), t=foot_t, dep=foot_dep, mix="1:2:4", st=0.8))
        found.append([T("Footings"), f"F{i}: {n_} × ({l_:.2f} ft × {s_:.2f} ft)"])
    rects, skip = dxf.rectangles(layers, pick["cols"], unit)
    ignored += skip
    for i, (s_, l_, n_) in enumerate(rects, 1):
        out["cols"].append(dict(name=f"C{i}", qty=n_, b=round(s_ * 12, 2), h=round(l_ * 12, 2), ht=col_ht, mix="1:2:4",
                                nb=6, dia=16.0, td=8.0, sp=6.0))
        found.append([T("Columns"), f"C{i}: {n_} × ({s_ * 12:.1f} in × {l_ * 12:.1f} in)"])
    slabs, skip = dxf.areas(layers, pick["slabs"], unit)
    ignored += skip
    for i, ar in enumerate(slabs, 1):
        out["slabs"].append(dict(name=f"S{i}", area=round(ar, 1), t=slab_t, mix="1:2:4", st=0.8))
        found.append([T("Slabs"), f"S{i}: {ar:,.1f} sq ft"])
    blen = dxf.length(layers, pick["beams"], unit, beam_two)
    if blen:
        out["beams"].append(dict(name="Beams", len=round(blen, 1), w=beam_w, d=beam_d, mix="1:2:4", st=1.5))
        found.append([T("Beams"), f"{blen:,.1f} ft"])
    wlen = {k: dxf.length(layers, pick[k], unit, wall_two) for k in ("wall9", "wall45")}
    total_len = sum(wlen.values())
    for key, thk, label in (("wall9", "9", "Wall 9 in"), ("wall45", "4.5", "Wall 4.5 in")):
        if wlen[key]:
            share = openings * wlen[key] / total_len
            out["walls"].append(dict(name=label, len=round(wlen[key], 1), ht=wall_ht, thk=thk, open=f"{share:.1f}", sides="2"))
            found.append([T("Walls & plaster"), f"{thk} in: {wlen[key]:,.1f} ft"])

    wft, hft = dxf.extents(layers, chosen, unit)
    st.info(T("Size of the chosen layers: {w} ft x {h} ft. Compare it with the dimensions on your drawing.").format(
        w=f"{wft:,.1f}", h=f"{hft:,.1f}"))
    if max(wft, hft) > 600:
        st.warning(T("This size is too big for a building. Check the unit."))
    if ignored:
        st.warning(T("{n} shapes on footing, column or slab layers were not counted. Draw them as closed rectangles (footings, columns) or closed polylines (slabs).").format(n=ignored))
    if not found:
        st.warning(T("Nothing could be measured on the chosen layers."))
        return
    st.markdown(html_table([T("Item"), T("Quantity")], found), unsafe_allow_html=True)
    ok = st.checkbox(T("I checked: the size and unit are correct"), key=f"dxf-ok-{fid}-{unit}")
    st.button(T("Use these values (replaces the detailed tables)"), disabled=not ok, on_click=load_drawing, args=(out,), type="primary")


if drawing is not None:
    with st.expander(T("Reading of the drawing"), expanded=True):
        drawing_panel(drawing)
    if st.session_state.get("drawing_loaded"):
        st.success(T("Values are in the detailed tables below. Check steel, mix and openings before using the result."))
else:
    st.session_state.pop("drawing_loaded", None)

mode = st.radio(T("How do you want to enter the work?"), ["quick", "detailed"], horizontal=True,
                format_func=lambda m: T("Approximate Estimation") if m == "quick" else T("Detail engineering design DED (Engineer)"), key="mode")

note = None
if mode == "quick":
    st.subheader(T("Put your quantities"))
    q1, q2 = st.columns(2)
    L = q1.number_input(T("Plot length (ft)"), 10.0, 200.0, 45.0, 1.0, key="q_plot_length_ft")
    W = q2.number_input(T("Plot width (ft)"), 10.0, 200.0, 25.0, 1.0, key="q_plot_width_ft")
    q3, q4 = st.columns(2)
    floors = int(q3.selectbox(T("Number of floors"), [1, 2, 3], index=0, key="q_floors"))
    rooms = int(q4.number_input(T("Rooms on one floor (with kitchen and baths)"), 1, 30, 6, key="q_rooms"))
    plaster = st.checkbox(T("Include plaster on walls"), value=True, key="q_include_plaster_on_walls")
    with st.expander(T("Change standard sizes and steel (optional)")):
        e1, e2, e3 = st.columns(3)
        ht = e1.number_input(T("Wall height (ft)"), 8.0, 20.0, 10.0, 0.5, key="q_wall_height_ft")
        span = e2.number_input(T("Column spacing (ft)"), 8.0, 25.0, 13.0, 0.5, key="q_column_spacing_ft")
        mix = e3.selectbox(T("Concrete mix"), MIXC, index=1, key="q_concrete_mix")
        f1, f2, f3, f4 = st.columns(4)
        colb = f1.number_input(T("Column width (in)"), 6.0, 36.0, 9.0, 1.0, key="q_column_width_in")
        colh = f2.number_input(T("Column depth (in)"), 6.0, 36.0, 12.0, 1.0, key="q_column_depth_in")
        nb = int(f3.number_input(T("Column main bars"), 4, 24, 6, key="q_column_main_bars"))
        dia = f4.number_input(T("Main bar dia (mm)"), 10.0, 32.0, 16.0, 2.0, key="q_main_bar_dia_mm")
        g1, g2 = st.columns(2)
        td = g1.number_input(T("Tie dia (mm)"), 6.0, 12.0, 8.0, 1.0, key="q_tie_dia_mm")
        sp = g2.number_input(T("Tie spacing (in)"), 3.0, 12.0, 6.0, 1.0, key="q_tie_spacing_in")
        h1, h2, h3, h4 = st.columns(4)
        ftsz = h1.number_input(T("Footing size (ft)"), 2.0, 12.0, 4.0, 0.5, key="q_footing_size_ft")
        ftt = h2.number_input(T("Footing thickness (in)"), 6.0, 36.0, 12.0, 1.0, key="q_footing_thickness_in")
        fdep = h3.number_input(T("Excavation depth (ft)"), 2.0, 15.0, 4.0, 0.5, key="q_excavation_depth_ft")
        slab_t = h4.number_input(T("Slab thickness (in)"), 4.0, 12.0, 5.0, 0.5, key="q_slab_thickness_in")
        i1, i2, i3, i4 = st.columns(4)
        pbd = i1.number_input(T("Plinth beam depth (in)"), 9.0, 36.0, 12.0, 1.0, key="q_plinth_beam_depth_in")
        rbd = i2.number_input(T("Roof beam depth (in)"), 9.0, 36.0, 15.0, 1.0, key="q_roof_beam_depth_in")
        bw = i3.number_input(T("Beam width (in)"), 9.0, 18.0, 9.0, 1.0, key="q_beam_width_in")
        intl = i4.number_input(T("Internal wall per room (ft)"), 4.0, 30.0, 12.0, 1.0, key="q_internal_wall_per_room_ft")
        j1, j2, j3 = st.columns(3)
        st_foot = j1.number_input(T("Footing steel (% of concrete)"), 0.1, 3.0, 0.8, 0.1, key="q_footing_steel_of_concrete")
        st_beam = j2.number_input(T("Beam steel (% of concrete)"), 0.1, 4.0, 1.5, 0.1, key="q_beam_steel_of_concrete")
        st_slab = j3.number_input(T("Slab steel (% of concrete)"), 0.1, 3.0, 0.8, 0.1, key="q_slab_steel_of_concrete")
    nx, ny = math.ceil(L / span), math.ceil(W / span)
    ncol = (nx + 1) * (ny + 1)
    beam_len = (ny + 1) * L + (nx + 1) * W
    fsz = ftsz + 0.5 * (floors - 1)
    tables = {
        "foot": [dict(name="Footing", qty=ncol, l=fsz, w=fsz, t=ftt, dep=fdep, mix=mix, st=st_foot)],
        "cols": [dict(name="Column", qty=ncol * floors, b=colb, h=colh, ht=ht, mix=mix, nb=nb, dia=dia, td=td, sp=sp)],
        "beams": [dict(name="Plinth beam", len=beam_len, w=bw, d=pbd, mix=mix, st=st_beam),
                  dict(name="Floor/roof beams", len=beam_len * floors, w=bw, d=rbd, mix=mix, st=st_beam)],
        "slabs": [dict(name="Slabs", area=L * W * floors, t=slab_t, mix=mix, st=st_slab)],
        "walls": [dict(name="External wall 9 in", len=2 * (L + W) * floors, ht=ht, thk="9",
                       open=f"{floors}*(3*7)+{rooms * floors}*(4*4)", sides="2" if plaster else "0"),
                  dict(name="Internal wall 4.5 in", len=rooms * intl * floors, ht=ht, thk="4.5",
                       open=f"{rooms * floors}*(3*7)", sides="2" if plaster else "0")],
        "other": [],
    }
    note = T("Quick estimate for a {L} x {W} ft building, {f} floor(s), {r} rooms per floor.").format(L=f"{L:g}", W=f"{W:g}", f=floors, r=rooms)
    st.caption(T("This is a quick estimate with standard sizes. For an exact estimate from your drawings, "
                 "contact Engr. Fazal Wazir: civil.engr.fazal@outlook.com"))
else:
    # ---------------- input tabs ----------------
    st.subheader(T("Fill the required blanks from your DED"))
    tabs = st.tabs([T(x) for x in ["Footings", "Columns", "Beams", "Slabs", "Walls & plaster", "Other items"]])
    N = st.column_config.NumberColumn
    TX = st.column_config.TextColumn
    MIX = st.column_config.SelectboxColumn(BL("Mix"), options=MIXC, default="1:2:4", required=True)


    def editor(key, cfg, help_text):
        st.caption(help_text)
        df = st.data_editor(data[key], num_rows="dynamic", width="stretch",
                            column_config=cfg, key=f"ed-{key}-{ver}", hide_index=True)
        EDITED[key] = df
        return df


    with tabs[0]:
        editor("foot", {"name": TX(BL("Name")), "qty": N(BL("Nos"), min_value=0, default=1), "l": N(BL("Length (ft)"), min_value=0),
                        "w": N(BL("Width (ft)"), min_value=0), "t": N(BL("Thickness (in)"), min_value=0, default=12),
                        "dep": N(BL("Excavation depth (ft)"), min_value=0, default=4), "mix": MIX,
                        "st": N(BL("Steel % of concrete"), min_value=0, default=0.8)},
               T("Isolated footings. Excavation and PCC come from the same size. Add rows with the + at the bottom."))
    with tabs[1]:
        editor("cols", {"name": TX(BL("Name")), "qty": N(BL("Nos"), min_value=0, default=1), "b": N(BL("Width (in)"), min_value=0, default=9),
                        "h": N(BL("Depth (in)"), min_value=0, default=12), "ht": N(BL("Height (ft)"), min_value=0, default=10),
                        "mix": MIX, "nb": N(BL("Main bars"), min_value=0, default=6), "dia": N(BL("Bar dia (mm)"), min_value=0, default=16),
                        "td": N(BL("Tie dia (mm)"), min_value=0, default=8), "sp": N(BL("Tie spacing (in)"), min_value=1, default=6)},
               T("Column steel is exact: main bars with lap, and ties counted from spacing."))
    with tabs[2]:
        editor("beams", {"name": TX(BL("Name")), "len": N(BL("Total length (ft)"), min_value=0), "w": N(BL("Width (in)"), min_value=0, default=9),
                         "d": N(BL("Depth (in)"), min_value=0, default=15), "mix": MIX,
                         "st": N(BL("Steel % of concrete"), min_value=0, default=1.5)},
               T("Total running length of each beam type (plinth, roof, lintel)."))
    with tabs[3]:
        editor("slabs", {"name": TX(BL("Name")), "area": N(BL("Area (sq ft)"), min_value=0), "t": N(BL("Thickness (in)"), min_value=0, default=5),
                         "mix": MIX, "st": N(BL("Steel % of concrete"), min_value=0, default=0.8)},
               T("Roof or floor slab. For exact steel use your bar bending schedule."))
    with tabs[4]:
        editor("walls", {"name": TX(BL("Name")), "len": N(BL("Length (ft)"), min_value=0), "ht": N(BL("Height (ft)"), min_value=0, default=10),
                         "thk": st.column_config.SelectboxColumn(BL("Thickness (in)"), options=["4.5", "9", "13.5"], default="9", required=True),
                         "open": TX(BL("Openings sq ft"), default="0"),
                         "sides": st.column_config.SelectboxColumn(BL("Plaster sides"), options=["0", "1", "2"], default="2", required=True)},
               T("Running length of each wall type. Openings are subtracted from the wall area. Openings can be added up, e.g. 3*3*7+4*4*4."))
    with tabs[5]:
        editor("other", {"name": TX(BL("Item")), "qty": N(BL("Quantity"), min_value=0), "unit": TX(BL("Unit"), default="sq ft"),
                         "rate": N(BL("Rate (Rs)"), min_value=0)}, T("Tiles, paint, doors, electrical: quantity times rate."))

    # ---------------- calculate ----------------
    tables = {k: EDITED.get(k, data[k]).fillna("").to_dict("records") for k in data}
    for k in ("foot", "cols", "beams", "slabs"):
        for r in tables[k]:
            if not r.get("mix"):
                r["mix"] = "1:2:4"
    for r in tables["walls"]:
        r["thk"] = r.get("thk") or "9"
        r["sides"] = r.get("sides") or "2"

res = compute(tables, S, R)
o = res["order"]

st.subheader(T("Result"))
st.caption(T("Rates applied: {p}").format(p=PROVINCES[province][1] if UR else PROV_NAME))
if rate_src != "province":
    st.caption(T("Rates for this province are not fully set yet. Standard rates are used for the missing items."))
per_sqft = T("Rs {a} per sq ft of slab area").format(a=fmt(res["total"] / res["slab_area"])) if res["slab_area"] \
    else T("Add a slab to see rate per sq ft")
st.markdown(
    '<div class="fw-tiles">'
    + tile(T("Total cost"), f"Rs {fmt(res['total'])}", per_sqft, "total")
    + tile(T("Cement"), fmt(o["c"]), T("bags (50 kg), incl. wastage"))
    + tile(T("Sand"), fmt(o["s"]), T("cft, incl. wastage"))
    + tile(T("Crush"), fmt(o["a"]), T("cft, incl. wastage"))
    + tile(T("Bricks"), fmt(o["b"]), T("nos, incl. wastage"))
    + tile(T("Steel"), fmt(o["st"]), T("kg ({t} tons), incl. wastage").format(t=f"{o['st'] / 1000:.2f}"))
    + "</div>",
    unsafe_allow_html=True,
)

st.subheader(T("Quantity of items"))
if res["rows"]:
    rows = [[T(r["Element"]), f"{fmt(r['Qty'], 1)} {r['Unit']}", fmt(r["Cement_bags"], 1) if r["Cement_bags"] else "-",
             fmt(r["Sand_cft"], 1) if r["Sand_cft"] else "-", fmt(r["Crush_cft"], 1) if r["Crush_cft"] else "-",
             fmt(r["Bricks"]) if r["Bricks"] else "-", fmt(r["Steel_kg"]) if r["Steel_kg"] else "-"] for r in res["rows"]]
    st.markdown(html_table([T(x) for x in ["Element", "Qty", "Cement bags", "Sand cft", "Crush cft", "Bricks", "Steel kg"]], rows,
                           [T("Order quantity"), "", fmt(o["c"]), fmt(o["s"]), fmt(o["a"]), fmt(o["b"]), fmt(o["st"])]),
                unsafe_allow_html=True)
else:
    st.info(T("Add footings, columns, beams, slabs or walls above."))

st.subheader(T("Bricks"))
if res["walls"]:
    wr = [[w["Wall"], f"{w['Thickness (in)']:g} in", fmt(w["Net area (sq ft)"]), fmt(w["Volume (cft)"], 1), fmt(w["Bricks (net)"]),
           fmt(w["Bricks (+wastage)"]), f"{w['Bricks per sq ft']:.1f}", fmt(w["Bricks cost (Rs)"])] for w in res["walls"]]
    tvol = sum(w["Volume (cft)"] for w in res["walls"])
    st.markdown(html_table([T(x) for x in ["Wall", "Thick", "Net area sq ft", "Brick volume cft", "Number of bricks (net)",
                                           "Bricks + wastage", "Per sq ft", "Cost (Rs)"]], wr,
                           [T("Total"), "", "", fmt(tvol, 1), fmt(res["tot"]["b"]), fmt(o["b"]), "",
                            fmt(o["b"] / 1000 * R["brick"])]), unsafe_allow_html=True)
else:
    st.info(T("Add brick walls above to see the number of bricks."))

st.subheader(T("Cost sheet"))
cr = [[T(c["Item"]), fmt(c["Qty"], 2), c["Unit"], fmt(c["Amount"])] for c in res["costs"] if c["Qty"] or c["Amount"]]
if cr:
    st.markdown(html_table([T(x) for x in ["Item", "Quantity", "Unit", "Amount (Rs)"]], cr,
                           [T("Total"), "", "", fmt(res["total"])]), unsafe_allow_html=True)
st.write(f"{T('Materials')}: **Rs {fmt(res['material'])}**")
st.caption(T("Estimate only. Final quantities depend on drawings and site conditions."))
st.markdown(
    f'<div class="fw-bar"><span>{T("Total")} <b>Rs {fmt(res["total"])}</b></span>'
    f'<span>{T("{c} bags | {b} bricks | {s} kg").format(c=fmt(o["c"]), b=fmt(o["b"]), s=fmt(o["st"]))}</span></div>',
    unsafe_allow_html=True,
)

rep = report_text(res, PROV_NAME, T)
pdf_bytes = build_pdf(res, note, project, client, SHOW_RATES, PROV_NAME, "ur" if UR else "en")
pdf_name = "Engr-Fazal-Wazir-BOQ-Urdu.pdf" if UR else "Engr-Fazal-Wazir-BOQ.pdf"
st.info(T("Download, share or email the report from the ☰ menu at the top-left."))

# ---- report actions live in the ☰ menu ----
with sb_report:
    st.divider()
    st.markdown(f"**{T('Report')}**")
    st.download_button(T("📄 Download PDF report"), data=pdf_bytes, file_name=pdf_name, mime="application/pdf", key="dl_pdf")
    st.link_button(T("📲 Send report on WhatsApp"), "https://wa.me/?text=" + urllib.parse.quote(rep))
    with st.expander(T("Email me the PDF report")):
        mail_to = st.text_input(T("Your email address"), key="mail_to", placeholder="name@example.com")
        st.caption(T("Your email is used only to send you this report. A copy goes to Engr. Fazal Wazir."))
        if st.button(T("Send email"), key="mail_btn"):
            cfg = smtp_settings(st.secrets)
            if st.session_state.get("sent", 0) >= 3:
                st.warning(T("Email limit reached for this visit. Please use the download button."))
            elif not valid_email(mail_to):
                st.error(T("Please enter a valid email address."))
            elif cfg is None:
                st.info(T("Email sending is not available right now. Please download the PDF."))
            else:
                try:
                    send_report(cfg, mail_to, pdf_bytes, pdf_name, rep)
                    st.session_state["sent"] = st.session_state.get("sent", 0) + 1
                    st.success(T("Report sent to {e}. Please check your inbox and spam folder.").format(e=mail_to.strip()))
                except Exception as exc:
                    st.error(T("Could not send the email. Please download the PDF instead.") + f" ({error_code(exc)})")
    with st.expander(T("Report text (copy)")):
        st.code(rep, language=None)

st.caption(f"Engr. Fazal Wazir · {T('Bill of quantity BOQ')} · version {VERSION}")
