"""Email the PDF report. SMTP settings come from Streamlit Secrets ([smtp]); nothing is stored in the code."""
import re
import smtplib
import ssl
from email.message import EmailMessage

OWNER = "civil.engr.fazal@outlook.com"
_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")


def valid_email(addr):
    return bool(_EMAIL.match((addr or "").strip()))


def smtp_settings(secrets):
    try:
        s = dict(secrets["smtp"])
        if s.get("host") and s.get("user") and s.get("password"):
            s["user"] = str(s["user"]).strip()
            s["password"] = str(s["password"]).strip()
            if "gmail" in str(s["host"]).lower():  # Google shows app passwords with spaces
                s["password"] = s["password"].replace(" ", "")
            return s
    except Exception:
        pass
    return None


def error_code(exc):
    """Short code shown in the app so the owner knows what to fix. Never contains the password."""
    text = str(exc).lower()
    if "basic authentication is disabled" in text:
        return "SMTP-BASIC-OFF"  # Outlook/Hotmail no longer accept a password here
    if isinstance(exc, smtplib.SMTPAuthenticationError):
        return "SMTP-LOGIN"  # wrong user or app password
    if isinstance(exc, smtplib.SMTPConnectError) or (isinstance(exc, OSError) and not isinstance(exc, smtplib.SMTPException)):
        return "SMTP-CONNECT"  # wrong host/port or no network
    return "SMTP-SEND"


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
        server = smtplib.SMTP_SSL(cfg["host"], port, timeout=20, context=ssl.create_default_context())
    else:
        server = smtplib.SMTP(cfg["host"], port, timeout=20)
        server.starttls(context=ssl.create_default_context())
    try:
        server.login(cfg["user"], cfg["password"])
        server.send_message(msg, to_addrs=recipients)
    finally:
        server.quit()
