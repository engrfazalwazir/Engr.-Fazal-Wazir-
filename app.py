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

# ---------------- FIREBASE AUTHENTICATION ----------------
FIREBASE_API_KEY = "AIzaSyCrRA70vAVb2O-_b0vP529ts4hD4D9RdWk"

def login_user(email, password):
    url = "https://googleapis.com" + FIREBASE_API_KEY
    payload = {"email": email, "password": password, "returnSecureToken": True}
    return requests.post(url, json=payload).json()

def signup_user(email, password):
    url = "https://googleapis.com" + FIREBASE_API_KEY
    payload = {"email": email, "password": password, "returnSecureToken": True}
    return requests.post(url, json=payload).json()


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
    report_menu = st.container()  # filled after the calculation
    st.divider()
    st.markdown(f"**{T('Contact')}**")
    st.markdown(f"Engr. Fazal Wazir  \n[{OWNER}](mailto:{OWNER})")
    st.caption(T("For any question or an exact estimate from your drawings, email me."))
    st.markdown("[Hosted with Streamlit](https://streamlit.io)")


def BL(s):
    """Grid column headers stay the same in both languages (English / اردو), so typed values are never lost on a language switch."""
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

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700&family=IBM+Plex+Sans:wght@400;500;600&family=Noto+Naskh+Arabic:wght@400;600&display=swap');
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
rep = report_text(res, PROV_NAME, T)
pdf_bytes = build_pdf(res, note, project, client, SHOW_RATES, PROV_NAME, "ur" if UR else "en")
with report_menu:
    st.download_button(T("📄 Download PDF report"), data=pdf_bytes,
                       file_name="Engr-Fazal-Wazir-BOQ-Urdu.pdf" if UR else "Engr-Fazal-Wazir-BOQ.pdf", mime="application/pdf")
    st.link_button(T("📲 Send report on WhatsApp"), "https://wa.me/?text=" + urllib.parse.quote(rep))
    with st.expander(T("Email me the PDF report")):
        mail_to = st.text_input(T("Your email address"), key="mail_to", placeholder="name@example.com")
        st.caption(T("Your email is used only to send you this report. A copy goes to Engr. Fazal Wazir."))
        if st.button(T("Send email")):
            cfg = smtp_settings(st.secrets)
            if st.session_state.get("sent", 0) >= 3:
                st.warning(T("Email limit reached for this visit. Please use the download button."))
            elif not valid_email(mail_to):
                st.error(T("Please enter a valid email address."))
            elif cfg is None:
                st.info(T("Email sending is not available right now. Please download the PDF."))
            else:
                try:
                    send_report(cfg, mail_to, pdf_bytes, "Engr-Fazal-Wazir-BOQ-Urdu.pdf" if UR else "Engr-Fazal-Wazir-BOQ.pdf", rep)
                    st.session_state["sent"] = st.session_state.get("sent", 0) + 1
                    st.success(T("Report sent to {e}. Please check your inbox and spam folder.").format(e=mail_to.strip()))
                except Exception as exc:
                    st.error(T("Could not send the email. Please download the PDF instead.") + f" ({error_code(exc)})")
    with st.expander(T("Report text (copy)")):
        st.code(rep, language=None)

st.caption(f"Engr. Fazal Wazir · {T('Bill of quantity BOQ')} · version {VERSION}")

