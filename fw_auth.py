"""Email + password login for the Streamlit app, using Firebase Authentication (same accounts as the APK).
The API key comes from Streamlit Secrets [firebase]. If it is missing, login is switched off (app stays open)."""
import requests
import streamlit as st

from emailer import valid_email

BASE = "https://identitytoolkit.googleapis.com/v1/accounts:"
REFRESH_URL = "https://securetoken.googleapis.com/v1/token"
STORE_KEY = "fw_rt"         # saved in the browser (localStorage) until the user presses Log out

ERRORS = {  # Firebase error code -> text key (translated by T)
    "EMAIL_NOT_FOUND": "Email or password is wrong.",
    "INVALID_PASSWORD": "Email or password is wrong.",
    "INVALID_LOGIN_CREDENTIALS": "Email or password is wrong.",
    "USER_DISABLED": "This account is disabled. Please contact Engr. Fazal Wazir.",
    "EMAIL_EXISTS": "This email already has an account. Please log in.",
    "WEAK_PASSWORD": "Password must be at least 6 characters.",
    "TOO_MANY_ATTEMPTS_TRY_LATER": "Too many attempts. Please try again after a few minutes.",
    "OPERATION_NOT_ALLOWED": "Login is not enabled yet. Please contact Engr. Fazal Wazir.",
}


def _post(action, key, payload):
    """Call Firebase. Returns (data, error_code). error_code is None on success."""
    try:
        r = requests.post(f"{BASE}{action}", params={"key": key}, json=payload, timeout=15)
        data = r.json()
    except Exception:
        return None, "NETWORK"
    if r.status_code != 200:
        code = str(data.get("error", {}).get("message", "UNKNOWN")).split(" ")[0]
        return None, code
    return data, None


def _config(secrets):
    try:
        fb = secrets["firebase"]
        key = str(fb["api_key"]).strip()
    except Exception:
        return None, False
    try:
        need_verified = bool(fb["require_verified"])
    except Exception:
        need_verified = False
    return (key or None), need_verified


STORE_JS = """
export default function ({ data, setStateValue }) {
  let token = "";
  try {
    if (data.op === "save") localStorage.setItem(data.name, data.value);
    if (data.op === "clear") localStorage.removeItem(data.name);
    if (data.op === "read") token = localStorage.getItem(data.name) || "";
  } catch (e) {}
  if (data.op === "read") setStateValue("token", token);
}
"""
_store = st.components.v2.component("fw_store", js=STORE_JS)


def _browser(op, value=""):
    """Read, save or clear the login token in the visitor's browser. For "read" it returns None until the browser answers."""
    result = _store(key=f"fw_store_{op}", data={"op": op, "value": value, "name": STORE_KEY}, on_token_change=lambda: None)
    return getattr(result, "token", None)


def _restore(key, post, token):
    """Turn a saved token into a logged-in user. Returns (email, new_refresh_token, forget_token)."""
    try:
        r = requests.post(REFRESH_URL, params={"key": key}, data={"grant_type": "refresh_token", "refresh_token": token}, timeout=15)
    except Exception:
        return None, None, False          # no internet: ask for the password, but keep the token for next time
    if r.status_code != 200:
        return None, None, r.status_code == 400   # token revoked or account removed: forget it
    data = r.json()
    info, err = post("lookup", key, {"idToken": data.get("id_token", "")})
    if err or not info or not info.get("users"):
        return None, None, err not in (None, "NETWORK")
    return info["users"][0].get("email", "").lower(), data.get("refresh_token", token), False


def _msg(T, code):
    return T(ERRORS.get(code, "Something went wrong. Please try again."))


def require_login(T, secrets, post=_post, account=None, terms=None):
    """Stops the script until the visitor is logged in. Returns the email, or None if login is not configured."""
    key, need_verified = _config(secrets)
    if key is None:
        return None
    # new visit (or refresh): ask the browser for the saved token
    if "user" not in st.session_state and not st.session_state.get("clear_cookie"):
        token = _browser("read")
        if token and not st.session_state.get("restore_tried"):
            st.session_state["restore_tried"] = True
            em, new_rt, forget = _restore(key, post, token)
            if em:
                st.session_state["user"], st.session_state["rt"] = em, new_rt
                st.session_state.setdefault("mail_to", em)
            elif forget:
                st.session_state["clear_cookie"] = True
                st.rerun()
    email = st.session_state.get("user")
    if email:
        with (account if account is not None else st.container()):  # account = the bottom of the ☰ menu
            st.divider()
            st.caption(f"{T('Signed in as')} {email}")
            if st.button(T("Log out"), key="logout"):
                for k in ("user", "rt"):
                    st.session_state.pop(k, None)
                st.session_state["clear_cookie"] = True
                st.rerun()
        if st.session_state.get("rt"):
            _browser("save", st.session_state["rt"])   # remember him on this browser
        return email
    if st.session_state.get("clear_cookie"):
        _browser("clear")                             # after Log out: remove the token from this browser

    st.subheader(T("Please log in to use the estimator"))
    terms_ok = True
    if terms is not None:  # the visitor must read and accept the Terms & Conditions before logging in or creating an account
        with st.expander(T("Read the Terms & Conditions")):
            terms()
        terms_ok = st.checkbox(T("I have read and agree to the Terms & Conditions"), key="terms_ok")
    t_login, t_new, t_reset = st.tabs([T("Log in"), T("Create account"), T("Forgot password")])

    with t_login:
        with st.form("login_form"):
            e = st.text_input(T("Email"), key="li_email")
            p = st.text_input(T("Password"), type="password", key="li_pass")
            go = st.form_submit_button(T("Log in"))
        if go:
            e = e.strip().lower()
            if not terms_ok:
                st.error(T("Please read and accept the Terms & Conditions first."))
            elif not valid_email(e) or not p:
                st.error(T("Please enter your email and password."))
            else:
                data, err = post("signInWithPassword", key, {"email": e, "password": p, "returnSecureToken": True})
                if err:
                    st.error(_msg(T, err))
                else:
                    ok = True
                    if need_verified:
                        info, err2 = post("lookup", key, {"idToken": data["idToken"]})
                        ok = bool(info and info.get("users") and info["users"][0].get("emailVerified"))
                        if not ok:
                            st.warning(T("Please verify your email first. Check your inbox and spam folder."))
                    if ok:
                        st.session_state["rt"] = data.get("refreshToken")
                        st.session_state.pop("clear_cookie", None)
                        st.session_state["user"] = e
                        st.session_state.setdefault("mail_to", e)
                        st.rerun()

    with t_new:
        with st.form("signup_form"):
            e2 = st.text_input(T("Email"), key="su_email")
            p2 = st.text_input(T("Password"), type="password", key="su_pass")
            go2 = st.form_submit_button(T("Create account"))
        if go2:
            e2 = e2.strip().lower()
            if not terms_ok:
                st.error(T("Please read and accept the Terms & Conditions first."))
            elif not valid_email(e2):
                st.error(T("Please enter a valid email address."))
            elif len(p2) < 6:
                st.error(T("Password must be at least 6 characters."))
            else:
                data, err = post("signUp", key, {"email": e2, "password": p2, "returnSecureToken": True})
                if err:
                    st.error(_msg(T, err))
                else:
                    post("sendOobCode", key, {"requestType": "VERIFY_EMAIL", "idToken": data["idToken"]})
                    if need_verified:
                        st.success(T("Account created. We sent a verification link to your email. Verify it, then log in."))
                    else:
                        st.session_state["rt"] = data.get("refreshToken")
                        st.session_state.pop("clear_cookie", None)
                        st.session_state["user"] = e2
                        st.session_state.setdefault("mail_to", e2)
                        st.rerun()

    with t_reset:
        with st.form("reset_form"):
            e3 = st.text_input(T("Email"), key="rs_email")
            go3 = st.form_submit_button(T("Send password reset link"))
        if go3:
            e3 = e3.strip().lower()
            if not valid_email(e3):
                st.error(T("Please enter a valid email address."))
            else:
                post("sendOobCode", key, {"requestType": "PASSWORD_RESET", "email": e3})
                st.success(T("If this email has an account, a reset link has been sent. Check your inbox and spam folder."))
    st.stop()
