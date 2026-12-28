import math
import urllib.parse

import pandas as pd
import streamlit as st

from emailer import send_report, smtp_settings, valid_email
from report_pdf import build_pdf
from calc import DEFAULT_R, DEFAULT_S, MIXC, MIXM, compute, report_text

st.set_page_config(page_title="Engr. Fazal Wazir Estimator", page_icon="🏗️", layout="wide")

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700&family=IBM+Plex+Sans:wght@400;500;600&display=swap');
#MainMenu{visibility:hidden}footer{visibility:hidden}[data-testid="stToolbar"]{display:none}[data-testid="stHeader"]{display:none}
html,body,[class*="css"],.stApp{font-family:'IBM Plex Sans',system-ui,sans-serif}
.block-container{max-width:1000px;padding-top:1rem;padding-bottom:5rem}
.fw-head{background:#0e5a8a;color:#fff;padding:16px 20px;border-bottom:4px solid #d4560f}
.fw-brand{font-family:'Barlow Condensed',sans-serif;font-size:28px;font-weight:700;line-height:1;text-transform:uppercase;letter-spacing:1px}
.fw-sub{opacity:.9;margin-top:4px;font-size:14px}
h1,h2,h3{font-family:'Barlow Condensed',sans-serif!important;text-transform:uppercase;color:#0e5a8a!important;letter-spacing:.2px}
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
<div class="fw-head"><div class="fw-brand">Engr. Fazal Wazir</div>
<div class="fw-sub">Civil quantity &amp; cost estimator &middot; cement, sand, crush, bricks, steel</div></div>""",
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
R = dict(DEFAULT_R)
try:
    R.update({k: float(v) for k, v in dict(st.secrets["rates"]).items() if k in R})
except Exception:
    pass

# ---------------- mode: quick estimate or detailed BOQ (both open to everyone) ----------------
def secret_flag(name, default=False):
    try:
        return bool(st.secrets[name])
    except Exception:
        return default


SHOW_RATES = secret_flag("show_rates", True)
pc1, pc2 = st.columns(2)
project = pc1.text_input("Project name (optional)", key="project")
client = pc2.text_input("Prepared for (optional)", key="client")
mode = st.radio("How do you want to enter the work?", ["Quick estimate", "Detailed (engineer)"], horizontal=True)

note = None
if mode == "Quick estimate":
    st.subheader("Answer 5 simple questions")
    q1, q2 = st.columns(2)
    L = q1.number_input("Building length (ft)", 10.0, 200.0, 45.0, 1.0)
    W = q2.number_input("Building width (ft)", 10.0, 200.0, 25.0, 1.0)
    q3, q4 = st.columns(2)
    floors = int(q3.selectbox("Number of floors", [1, 2, 3], index=0))
    rooms = int(q4.number_input("Rooms on one floor (with kitchen and baths)", 1, 30, 6))
    plaster = st.checkbox("Include plaster on walls", value=True)
    with st.expander("Change standard sizes and steel (optional)"):
        e1, e2, e3 = st.columns(3)
        ht = e1.number_input("Wall height (ft)", 8.0, 20.0, 10.0, 0.5)
        span = e2.number_input("Column spacing (ft)", 8.0, 25.0, 13.0, 0.5)
        mix = e3.selectbox("Concrete mix", MIXC, index=1)
        f1, f2, f3, f4 = st.columns(4)
        colb = f1.number_input("Column width (in)", 6.0, 36.0, 9.0, 1.0)
        colh = f2.number_input("Column depth (in)", 6.0, 36.0, 12.0, 1.0)
        nb = int(f3.number_input("Column main bars", 4, 24, 6))
        dia = f4.number_input("Main bar dia (mm)", 10.0, 32.0, 16.0, 2.0)
        g1, g2 = st.columns(2)
        td = g1.number_input("Tie dia (mm)", 6.0, 12.0, 8.0, 1.0)
        sp = g2.number_input("Tie spacing (in)", 3.0, 12.0, 6.0, 1.0)
        h1, h2, h3, h4 = st.columns(4)
        ftsz = h1.number_input("Footing size (ft)", 2.0, 12.0, 4.0, 0.5)
        ftt = h2.number_input("Footing thickness (in)", 6.0, 36.0, 12.0, 1.0)
        fdep = h3.number_input("Excavation depth (ft)", 2.0, 15.0, 4.0, 0.5)
        slab_t = h4.number_input("Slab thickness (in)", 4.0, 12.0, 5.0, 0.5)
        i1, i2, i3, i4 = st.columns(4)
        pbd = i1.number_input("Plinth beam depth (in)", 9.0, 36.0, 12.0, 1.0)
        rbd = i2.number_input("Roof beam depth (in)", 9.0, 36.0, 15.0, 1.0)
        bw = i3.number_input("Beam width (in)", 9.0, 18.0, 9.0, 1.0)
        intl = i4.number_input("Internal wall per room (ft)", 4.0, 30.0, 12.0, 1.0)
        j1, j2, j3 = st.columns(3)
        st_foot = j1.number_input("Footing steel (% of concrete)", 0.1, 3.0, 0.8, 0.1)
        st_beam = j2.number_input("Beam steel (% of concrete)", 0.1, 4.0, 1.5, 0.1)
        st_slab = j3.number_input("Slab steel (% of concrete)", 0.1, 3.0, 0.8, 0.1)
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
    note = f"Quick estimate for a {L:g} x {W:g} ft building, {floors} floor(s), {rooms} rooms per floor."
    st.caption("This is a quick estimate with standard sizes. For an exact estimate from your drawings, "
               "contact Engr. Fazal Wazir: civil.engr.fazal@outlook.com")
else:
    # ---------------- input tabs ----------------
    st.subheader("Enter your quantities")
    tabs = st.tabs(["Footings", "Columns", "Beams", "Slabs", "Walls & plaster", "Other items"])
    N = st.column_config.NumberColumn
    T = st.column_config.TextColumn
    MIX = st.column_config.SelectboxColumn("Mix", options=MIXC, default="1:2:4", required=True)


    def editor(key, cfg, help_text):
        st.caption(help_text)
        df = st.data_editor(data[key], num_rows="dynamic", width="stretch",
                            column_config=cfg, key=f"ed-{key}-{ver}", hide_index=True)
        EDITED[key] = df
        return df


    with tabs[0]:
        editor("foot", {"name": T("Name"), "qty": N("Nos", min_value=0, default=1), "l": N("Length (ft)", min_value=0),
                        "w": N("Width (ft)", min_value=0), "t": N("Thickness (in)", min_value=0, default=12),
                        "dep": N("Excavation depth (ft)", min_value=0, default=4), "mix": MIX,
                        "st": N("Steel % of concrete", min_value=0, default=0.8)},
               "Isolated footings. Excavation and PCC come from the same size. Add rows with the + at the bottom.")
    with tabs[1]:
        editor("cols", {"name": T("Name"), "qty": N("Nos", min_value=0, default=1), "b": N("Width (in)", min_value=0, default=9),
                        "h": N("Depth (in)", min_value=0, default=12), "ht": N("Height (ft)", min_value=0, default=10),
                        "mix": MIX, "nb": N("Main bars", min_value=0, default=6), "dia": N("Bar dia (mm)", min_value=0, default=16),
                        "td": N("Tie dia (mm)", min_value=0, default=8), "sp": N("Tie spacing (in)", min_value=1, default=6)},
               "Column steel is exact: main bars with lap, and ties counted from spacing.")
    with tabs[2]:
        editor("beams", {"name": T("Name"), "len": N("Total length (ft)", min_value=0), "w": N("Width (in)", min_value=0, default=9),
                         "d": N("Depth (in)", min_value=0, default=15), "mix": MIX,
                         "st": N("Steel % of concrete", min_value=0, default=1.5)},
               "Total running length of each beam type (plinth, roof, lintel).")
    with tabs[3]:
        editor("slabs", {"name": T("Name"), "area": N("Area (sq ft)", min_value=0), "t": N("Thickness (in)", min_value=0, default=5),
                         "mix": MIX, "st": N("Steel % of concrete", min_value=0, default=0.8)},
               "Roof or floor slab. For exact steel use your bar bending schedule.")
    with tabs[4]:
        editor("walls", {"name": T("Name"), "len": N("Length (ft)", min_value=0), "ht": N("Height (ft)", min_value=0, default=10),
                         "thk": st.column_config.SelectboxColumn("Thickness (in)", options=["4.5", "9", "13.5"], default="9", required=True),
                         "open": T("Openings sq ft (sums allowed, e.g. 3*3*7+4*4*4)", default="0"),
                         "sides": st.column_config.SelectboxColumn("Plaster sides", options=["0", "1", "2"], default="2", required=True)},
               "Running length of each wall type. Openings are subtracted from the wall area.")
    with tabs[5]:
        editor("other", {"name": T("Item"), "qty": N("Quantity", min_value=0), "unit": T("Unit", default="sq ft"),
                         "rate": N("Rate (Rs)", min_value=0)}, "Tiles, paint, doors, electrical: quantity times rate.")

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

st.subheader("Result")
per_sqft = f"Rs {fmt(res['total'] / res['slab_area'])} per sq ft of slab area" if res["slab_area"] else "Add a slab to see rate per sq ft"
st.markdown(
    '<div class="fw-tiles">'
    + tile("Total cost", f"Rs {fmt(res['total'])}", per_sqft, "total")
    + tile("Cement", fmt(o["c"]), "bags (50 kg), incl. wastage")
    + tile("Sand", fmt(o["s"]), "cft, incl. wastage")
    + tile("Crush", fmt(o["a"]), "cft, incl. wastage")
    + tile("Bricks", fmt(o["b"]), "nos, incl. wastage")
    + tile("Steel", fmt(o["st"]), f"kg ({o['st'] / 1000:.2f} tons), incl. wastage")
    + "</div>",
    unsafe_allow_html=True,
)

st.subheader("Quantity of each item")
if res["rows"]:
    rows = [[r["Element"], f"{fmt(r['Qty'], 1)} {r['Unit']}", fmt(r["Cement_bags"], 1) if r["Cement_bags"] else "-",
             fmt(r["Sand_cft"], 1) if r["Sand_cft"] else "-", fmt(r["Crush_cft"], 1) if r["Crush_cft"] else "-",
             fmt(r["Bricks"]) if r["Bricks"] else "-", fmt(r["Steel_kg"]) if r["Steel_kg"] else "-"] for r in res["rows"]]
    st.markdown(html_table(["Element", "Qty", "Cement bags", "Sand cft", "Crush cft", "Bricks", "Steel kg"], rows,
                           ["Order quantity", "", fmt(o["c"]), fmt(o["s"]), fmt(o["a"]), fmt(o["b"]), fmt(o["st"])]),
                unsafe_allow_html=True)
else:
    st.info("Add footings, columns, beams, slabs or walls above.")

st.subheader("Bricks")
if res["walls"]:
    wr = [[w["Wall"], f"{w['Thickness (in)']:g} in", fmt(w["Net area (sq ft)"]), fmt(w["Volume (cft)"], 1), fmt(w["Bricks (net)"]),
           fmt(w["Bricks (+wastage)"]), f"{w['Bricks per sq ft']:.1f}", fmt(w["Bricks cost (Rs)"])] for w in res["walls"]]
    tvol = sum(w["Volume (cft)"] for w in res["walls"])
    st.markdown(html_table(["Wall", "Thick", "Net area sq ft", "Brick volume cft", "Number of bricks (net)", "Bricks + wastage",
                            "Per sq ft", "Cost (Rs)"], wr,
                           ["Total", "", "", fmt(tvol, 1), fmt(res["tot"]["b"]), fmt(o["b"]), "",
                            fmt(o["b"] / 1000 * R["brick"])]), unsafe_allow_html=True)
else:
    st.info("Add brick walls above to see the number of bricks.")

st.subheader("Cost sheet")
cr = [[c["Item"], fmt(c["Qty"], 2), c["Unit"], fmt(c["Amount"])] for c in res["costs"] if c["Qty"] or c["Amount"]]
if cr:
    st.markdown(html_table(["Item", "Quantity", "Unit", "Amount (Rs)"], cr,
                           ["Total", "", "", fmt(res["total"])]), unsafe_allow_html=True)
st.write(f"Materials: **Rs {fmt(res['material'])}**")
st.caption("Estimate only. Final quantities depend on drawings and site conditions.")
st.markdown(
    f'<div class="fw-bar"><span>Total <b>Rs {fmt(res["total"])}</b></span>'
    f'<span>{fmt(o["c"])} bags | {fmt(o["b"])} bricks | {fmt(o["st"])} kg</span></div>',
    unsafe_allow_html=True,
)

rep = report_text(res)
st.download_button("📄 Download PDF report", data=build_pdf(res, note, project, client, SHOW_RATES), file_name="Engr-Fazal-Wazir-Estimate.pdf",
                   mime="application/pdf")
st.link_button("📲 Send report on WhatsApp", "https://wa.me/?text=" + urllib.parse.quote(rep))
st.markdown("**Email the PDF**")
mail_to = st.text_input("Your email address", key="mail_to", placeholder="name@example.com")
st.caption("Your email is used only to send you this report. A copy goes to Engr. Fazal Wazir.")
if st.button("Email me the PDF report"):
    cfg = smtp_settings(st.secrets)
    if st.session_state.get("sent", 0) >= 3:
        st.warning("Email limit reached for this visit. Please use the download button.")
    elif not valid_email(mail_to):
        st.error("Please enter a valid email address.")
    elif cfg is None:
        st.info("Email sending is not available right now. Please download the PDF.")
    else:
        try:
            send_report(cfg, mail_to, build_pdf(res, note, project, client, SHOW_RATES),
                        "Engr-Fazal-Wazir-Estimate.pdf", rep)
            st.session_state["sent"] = st.session_state.get("sent", 0) + 1
            st.success(f"Report sent to {mail_to.strip()}. Please check your inbox and spam folder.")
        except Exception:
            st.error("Could not send the email. Please download the PDF instead.")

with st.expander("Report text (copy)"):
    st.code(rep, language=None)

st.caption("Engr. Fazal Wazir · Quantity estimator · version 28-Dec-C")
