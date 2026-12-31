"""Email the PDF report. SMTP settings come from Streamlit Secrets ([smtp]); nothing is stored in the code."""
import re
import smtplib
from email.message import EmailMessage

OWNER = "civil.engr.fazal@outlook.com"
_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")


def valid_email(addr):
    return bool(_EMAIL.match((addr or "").strip()))


def smtp_settings(secrets):
    try:
        s = dict(secrets["smtp"])
        if s.get("host") and s.get("user") and s.get("password"):
            return s
    except Exception:
        pass
    return None


def send_report(cfg, to_addr, pdf_bytes, filename, summary, bcc_owner=True):
    msg = EmailMessage()
    msg["Subject"] = "Your construction quantity & cost estimate - Engr. Fazal Wazir"
    msg["From"] = f"Engr. Fazal Wazir <{cfg.get('from_addr') or cfg['user']}>"
    msg["To"] = to_addr.strip()
    msg["Reply-To"] = OWNER
    msg.set_content(
        "Assalam o Alaikum,\n\nYour estimate is attached as a PDF.\n\n" + summary +
        "\n\nThis is an estimate based on the sizes you entered. For an exact estimate from your drawings, "
        f"contact Engr. Fazal Wazir: {OWNER}\n"
    )
    msg.add_attachment(pdf_bytes, maintype="application", subtype="pdf", filename=filename)
    recipients = [to_addr.strip()] + ([OWNER] if bcc_owner else [])
    port = int(cfg.get("port", 587))
    if port == 465:
        server = smtplib.SMTP_SSL(cfg["host"], port, timeout=20)
    else:
        server = smtplib.SMTP(cfg["host"], port, timeout=20)
        server.starttls()
    try:
        server.login(cfg["user"], cfg["password"])
        server.send_message(msg, to_addrs=recipients)
    finally:
        server.quit()


def error_code(exc):
    """Short code for a failed send, safe to show to the user (never contains the password or the message text)."""
    code = getattr(exc, "smtp_code", None)
    name = type(exc).__name__
    return f"{name} {code}" if code else name
