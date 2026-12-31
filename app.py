import math
import urllib.parse
import requests
import pandas as pd
import streamlit as st

import dxf_import as dxf
from emailer import OWNER, error_code, send_report, smtp_settings, valid_email
from report_pdf import build_pdf
from calc import DEFAULT_R, DEFAULT_S, MIXC, MIXM, compute, report_text
from lang import UR as UR_WORDS, make_t
from rates import PROVINCES, get_rates

st.set_page_config(page_title="Engr. Fazal Wazir BOQ", page_icon="🏗️", layout="wide")

# ---------------- FIREBASE AUTHENTICATION (PERSISTENT LOGIN) ----------------
FIREBASE_API_KEY = "AIzaSyCrRA70vAVb2O-_b0vP529ts4hD4D9RdWk"
HOST = "identitytoolkit" + "." + "googleapis" + "." + "com"

def login_user(email, password):
    url = f"https://{HOST}/v1/accounts:signInWithPassword?key={FIREBASE_API_KEY}"
    payload = {"email": email, "password": password, "returnSecureToken": True}
    return requests.post(url, json=payload).json()

def signup_user(email, password):
    url = f"https://{HOST}/v1/accounts:signUp?key={FIREBASE_API_KEY}"
    payload = {"email": email, "password": password, "returnSecureToken": True}
    return requests.post(url, json=payload).json()

# URL se purana login check karein taake refresh par logout na ho
if "user" in st.query_params and st.query_params["user"]:
    st.session_state.logged_in = True
    st.session_state.user_email = st.query_params["user"]

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    st.title("Engr. Fazal Wazir BOQ - Login")
    tab1, tab2 = st.tabs(["Login", "Sign Up"])

    with tab1:
        email = st.text_input("Email", key="login_email")
        password = st.text_input("Password", type="password", key="login_pass")
        if st.button("Login"):
            res = login_user(email, password)
            if "idToken" in res:
                st.session_state.logged_in = True
                st.session_state.user_email = email
                st.query_params["user"] = email
                st.rerun()
            else:
                st.error(res.get("error", {}).get("message", "Ghalat Email ya Password!"))

    with tab2:
        new_email = st.text_input("Email", key="signup_email")
        new_pass = st.text_input("Password (kam az kam 6 characters)", type="password", key="signup_pass")
        if st.button("Sign Up"):
            res = signup_user(new_email, new_pass)
            if "idToken" in res:
                st.success("Account ban gaya! Ab Login tab par click karke login karein.")
            else:
                st.error(res.get("error", {}).get("message", "Error"))

    st.stop()

# ---------------- AAP KA ASLI BOQ APP CODE ----------------
VERSION = "31-Dec-A"

# ---------------- three-line menu, top left ----------------
with st.container(key="fwmenu"):
    menu = st.popover("☰")
with menu:
    st.caption(f"Logged in: {st.session_state.get('user_email', '')}")
    if st.button("Logout", key="logout_btn"):
        st.session_state.logged_in = False
        st.session_state.pop("user_email", None)
        st.query_params.clear()
        st.rerun()
    st.divider()
    lang_choice = st.radio("Language / زبان", ["English", "اردو"], horizontal=True, key="lang")
UR = lang_choice == "اردو"
T = make_t("ur" if UR else "en")
with menu:
    st.markdown(f"**{T('Upload drawing (DXF)')}**")
    drawing = st.file_uploader(T("Upload drawing (DXF)"), type=["dxf", "dwg"], label_visibility="collapsed", key="drawing")
    st.caption(T("AutoCAD drawing: use Save As and choose DXF. The reading appears on the main page."))
    st.divider()
    report_menu = st.container()
    st.divider()
    st.markdown(f"**{T('Contact')}**")
    st.markdown(f"Engr. Fazal Wazir  \n[{OWNER}](mailto:{OWNER})")
    st.caption(T("For any question or an exact estimate from your drawings, email me."))
    st.markdown("[Hosted with Streamlit](https://streamlit.io)")


def BL(s):
    return f"{s} / {UR_WORDS[s]}"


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
@import url('https://googleapis.com');
#MainMenu{visibility:hidden}footer{visibility:hidden}[data-testid="stToolbar"]{display:none}[data-testid="stHeader"]{display:none}
html,body,[class*="css"],.stApp{font-family:'IBM Plex Sans',system-ui,sans-serif}
.block-container{max-width:1000px;padding-top:3.8rem;padding-bottom:5rem}
.st-key-fwmenu{position:fixed;top:8px;left:8px;z-index:1000;width:auto!important}
.st-key-fwmenu button{background:#17222b;color:#fff;border:0;font-size:22px;min-height:42px}
.fw-head{background:#0e5a8a;color:#fff;padding:16px 20px;border-bottom:4px solid #d4560f}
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

S = dict(DEFAULT_S)


