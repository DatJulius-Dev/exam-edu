import os, logging
import streamlit as st
import streamlit.components.v1 as components
from backend import Backend, ROOT

st.set_page_config(
    page_title="EduExam Pro • THPT Tân Trụ",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="collapsed",
)
st.markdown(
    """<style>
header[data-testid=stHeader], [data-testid=stToolbar], #MainMenu, footer, .stAppDeployButton {display:none !important}
.stMainBlockContainer,.block-container{padding:0!important;max-width:none!important}
.stMain, [data-testid=stAppViewContainer]{overflow:hidden!important}
iframe[title*="educlassic"]{display:block!important;width:100%!important;height:100vh!important;height:100dvh!important;border:none!important}
[data-testid=stVerticalBlock]{gap:0!important}
[data-stale=true]{opacity:1!important;filter:none!important}
</style>""",
    unsafe_allow_html=True,
)


def env(k):
    try:
        return st.secrets.get(k, os.getenv(k, ""))
    except FileNotFoundError:
        return os.getenv(k, "")


@st.cache_resource
def connect(url, secret):
    db = Backend(url)
    db.setup(secret or "Admin@2026!", not secret and not url)
    return db


url = env("DATABASE_URL")
secret = env("ADMIN_PASSWORD")
if url and not secret:
    st.error("Chưa cấu hình ADMIN_PASSWORD.")
    st.stop()
db = connect(url, secret)
s = st.session_state
token = st.query_params.get("de")
if s.get("inviteToken") != token:
    for field in ("guest", "login", "auth", "initial", "reply", "inviteToken"):
        s.pop(field, None)
    if token is not None:
        s["inviteToken"] = token
if "initial" not in s:
    s.initial = dict(
        classes=db.classes() if token is None else [],
        invite=db.invite_info(token) if token is not None else None,
        publicUrl=env("PUBLIC_URL") if token is None else "",
        lan=env("EDUEXAM_LAN") if token is None else "",
        settings=db.settings()["settings"],
        storage="PostgreSQL" if url else "SQLite",
        demo=not secret,
    )
component = components.declare_component("educlassic", path=str(ROOT / "web"))
msg = component(key="classic", initial=s.initial, reply=s.get("reply"), default=None)
if msg and msg.get("id") != s.get("reply", {}).get("id"):
    reply = {"id": msg["id"]}
    try:
        reply["data"] = db.dispatch(s, msg["op"], msg["payload"])
    except ValueError as err:
        reply["error"] = str(err)
    except Exception:
        logging.exception("EduExam request failed")
        reply["error"] = "Không thể hoàn tất thao tác. Kiểm tra kết nối và thử lại."
    s.reply = reply
    st.rerun()
