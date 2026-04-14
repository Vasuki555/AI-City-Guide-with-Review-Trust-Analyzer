"""
AI City Guide — Review Trust Analyzer
Production UI: fixed alignment, spacing, visibility, responsiveness
"""
import os, json, time
import requests
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

API = os.getenv("BACKEND_URL", "http://localhost:8000")

st.set_page_config(
    page_title="AI City Guide",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

/* ══════════════════════════════════════════════════════
   DARK THEME — force every Streamlit container dark
   ══════════════════════════════════════════════════════ */
html, body { background: #080c18 !important; color: #e2e8f0 !important; }

/* All top-level Streamlit wrappers */
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stMainBlockContainer"],
[data-testid="block-container"],
.main,
.main > div,
section.main,
section.main > div,
.css-1d391kg, .css-18e3th9,
.css-fg4pbf, .css-1y4p8pa { background: #080c18 !important; color: #e2e8f0 !important; }

/* Block container padding & width */
.block-container,
[data-testid="stMainBlockContainer"] {
    padding: 2.5rem 2rem 3rem 2rem !important;
    max-width: 1280px !important;
    margin: 0 auto !important;
    overflow: visible !important;
    background: #080c18 !important;
}

/* Allow scroll on main containers — do NOT set overflow:visible on these */
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stMainBlockContainer"],
section.main {
    overflow: auto !important;
}
/* Only inner content divs get visible overflow so cards don't clip */
section.main > div,
section.main > div > div {
    overflow: visible !important;
}

/* Every generic div inside main — prevent white flash */
section.main div:not([class*="stButton"]):not([class*="stAlert"]):not([class*="stDataFrame"]) {
    color: inherit;
}

/* ══════════════════════════════════════════════════════
   SIDEBAR
   ══════════════════════════════════════════════════════ */
[data-testid="stSidebar"],
[data-testid="stSidebar"] > div,
[data-testid="stSidebar"] > div > div {
    background: #0d1224 !important;
    border-right: 1px solid rgba(99,102,241,.2) !important;
}
[data-testid="stSidebar"] * { color: #94a3b8; }

/* Kill Streamlit's default large gaps between sidebar elements */
[data-testid="stSidebar"] .element-container {
    margin-bottom: 0 !important;
    padding-bottom: 0 !important;
}
[data-testid="stSidebar"] .stMarkdown {
    margin-bottom: 0 !important;
}
[data-testid="stSidebar"] .stButton {
    margin-bottom: 2px !important;
}

/* Sidebar nav buttons */
[data-testid="stSidebar"] .stButton > button {
    background: transparent !important;
    color: #94a3b8 !important;
    border: 1px solid transparent !important;
    border-radius: 8px !important;
    font-weight: 500 !important;
    font-size: .85rem !important;
    padding: .42rem .75rem !important;
    box-shadow: none !important;
    transition: all .15s !important;
    width: 100% !important;
    opacity: 1 !important;
    text-align: left !important;
    height: auto !important;
    min-height: unset !important;
}
[data-testid="stSidebar"] .stButton > button *,
[data-testid="stSidebar"] .stButton > button p {
    color: #94a3b8 !important;
    opacity: 1 !important;
    font-size: .85rem !important;
}
[data-testid="stSidebar"] .stButton > button:hover {
    background: rgba(99,102,241,.14) !important;
    border-color: rgba(99,102,241,.3) !important;
}
[data-testid="stSidebar"] .stButton > button:hover *,
[data-testid="stSidebar"] .stButton > button:hover p {
    color: #a5b4fc !important;
}

/* ══════════════════════════════════════════════════════
   MAIN CONTENT BUTTONS — always white text, always visible
   ══════════════════════════════════════════════════════ */
section.main .stButton > button {
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: .9rem !important;
    padding: .6rem 1.2rem !important;
    transition: all .2s ease !important;
    box-shadow: 0 4px 14px rgba(99,102,241,.3) !important;
    width: 100% !important;
    opacity: 1 !important;
    -webkit-text-fill-color: #ffffff !important;
}
section.main .stButton > button *,
section.main .stButton > button p,
section.main .stButton > button span {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    font-weight: 600 !important;
    opacity: 1 !important;
}
section.main .stButton > button:hover {
    background: linear-gradient(135deg, #818cf8, #a78bfa) !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(99,102,241,.45) !important;
}
section.main .stButton > button:hover *,
section.main .stButton > button:hover p {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}
section.main .stButton > button:active,
section.main .stButton > button:focus {
    background: linear-gradient(135deg, #4f46e5, #7c3aed) !important;
    box-shadow: 0 0 0 3px rgba(99,102,241,.3) !important;
    transform: translateY(0) !important;
}

/* ══════════════════════════════════════════════════════
   TABS
   ══════════════════════════════════════════════════════ */
.stTabs [data-baseweb="tab-list"] {
    background: rgba(255,255,255,.04) !important;
    border-radius: 12px; padding: 4px; gap: 4px;
    border: 1px solid rgba(255,255,255,.08);
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px !important;
    color: #64748b !important;
    font-weight: 500 !important;
    font-size: .87rem !important;
    padding: .45rem 1.1rem !important;
    background: transparent !important;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    color: #ffffff !important;
}
.stTabs [aria-selected="true"] * { color: #ffffff !important; }
/* Remove extra padding inside tab panels */
.stTabs [data-baseweb="tab-panel"] {
    padding: 0 !important;
    background: transparent !important;
}

/* ══════════════════════════════════════════════════════
   INPUTS — dark background, white text, always visible
   ══════════════════════════════════════════════════════ */
.stTextArea textarea,
.stTextInput input {
    background: #1e293b !important;
    border: 1px solid rgba(99,102,241,.35) !important;
    border-radius: 10px !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    font-size: .9rem !important;
    font-family: 'Inter', sans-serif !important;
    caret-color: #a5b4fc !important;
}
.stTextArea textarea::placeholder,
.stTextInput input::placeholder {
    color: #64748b !important;
    -webkit-text-fill-color: #64748b !important;
    opacity: 1 !important;
}
.stTextArea textarea:focus,
.stTextInput input:focus {
    background: #1e293b !important;
    border-color: #6366f1 !important;
    box-shadow: 0 0 0 3px rgba(99,102,241,.2) !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}
.stTextInput label, .stTextArea label,
.stSelectbox label, .stSlider label {
    color: #94a3b8 !important;
    font-size: .82rem !important;
    font-weight: 500 !important;
}

/* ══════════════════════════════════════════════════════
   SELECTBOX
   ══════════════════════════════════════════════════════ */
.stSelectbox [data-baseweb="select"] > div,
.stSelectbox [data-baseweb="select"] > div:hover {
    background: #1e293b !important;
    border: 1px solid rgba(99,102,241,.3) !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
}
.stSelectbox [data-baseweb="select"] span,
.stSelectbox [data-baseweb="select"] div {
    color: #e2e8f0 !important;
    background: transparent !important;
}
/* Dropdown menu */
[data-baseweb="popover"] ul,
[data-baseweb="menu"] {
    background: #1e293b !important;
    border: 1px solid rgba(99,102,241,.2) !important;
    border-radius: 10px !important;
}
[data-baseweb="menu"] li {
    background: transparent !important;
    color: #e2e8f0 !important;
}
[data-baseweb="menu"] li:hover {
    background: rgba(99,102,241,.15) !important;
    color: #a5b4fc !important;
}

/* ══════════════════════════════════════════════════════
   SLIDER / TOGGLE
   ══════════════════════════════════════════════════════ */
.stSlider [data-baseweb="slider"] { padding: 0 !important; }
.stSlider [data-testid="stTickBarMin"],
.stSlider [data-testid="stTickBarMax"] { color: #475569 !important; }
.stToggle label { color: #94a3b8 !important; font-size: .85rem !important; }

/* ══════════════════════════════════════════════════════
   EXPANDER
   ══════════════════════════════════════════════════════ */
[data-testid="stExpander"] {
    background: rgba(255,255,255,.03) !important;
    border: 1px solid rgba(255,255,255,.08) !important;
    border-radius: 10px !important;
}
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary p {
    color: #94a3b8 !important;
    font-size: .85rem !important;
}
[data-testid="stExpander"] > div > div {
    background: transparent !important;
}

/* ══════════════════════════════════════════════════════
   DATAFRAME
   ══════════════════════════════════════════════════════ */
.stDataFrame { border-radius: 12px; overflow: hidden; }
.stDataFrame iframe { border-radius: 12px; }

/* ══════════════════════════════════════════════════════
   ALERTS
   ══════════════════════════════════════════════════════ */
.stAlert { border-radius: 10px !important; }
[data-testid="stNotification"],
div[data-baseweb="notification"] {
    background: #0f172a !important;
    border-radius: 10px !important;
}
.stSuccess, [data-testid="stSuccess"] {
    background: rgba(16,185,129,.12) !important;
    border-color: rgba(16,185,129,.35) !important;
    color: #6ee7b7 !important;
}
.stError, [data-testid="stError"] {
    background: rgba(239,68,68,.12) !important;
    border-color: rgba(239,68,68,.35) !important;
    color: #fca5a5 !important;
}
.stWarning, [data-testid="stWarning"] {
    background: rgba(245,158,11,.12) !important;
    border-color: rgba(245,158,11,.35) !important;
    color: #fcd34d !important;
}
.stInfo, [data-testid="stInfo"] {
    background: rgba(99,102,241,.12) !important;
    border-color: rgba(99,102,241,.35) !important;
    color: #a5b4fc !important;
}

/* ══════════════════════════════════════════════════════
   DOWNLOAD BUTTON
   ══════════════════════════════════════════════════════ */
.stDownloadButton > button {
    background: rgba(99,102,241,.15) !important;
    color: #a5b4fc !important;
    -webkit-text-fill-color: #a5b4fc !important;
    border: 1px solid rgba(99,102,241,.3) !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    box-shadow: none !important;
    opacity: 1 !important;
}
.stDownloadButton > button *,
.stDownloadButton > button p {
    color: #a5b4fc !important;
    -webkit-text-fill-color: #a5b4fc !important;
    opacity: 1 !important;
}
.stDownloadButton > button:hover {
    background: rgba(99,102,241,.28) !important;
    transform: none !important;
}

/* ══════════════════════════════════════════════════════
   FORM SUBMIT BUTTON
   ══════════════════════════════════════════════════════ */
.stFormSubmitButton > button {
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    box-shadow: 0 4px 14px rgba(99,102,241,.3) !important;
    width: 100% !important;
    opacity: 1 !important;
}
.stFormSubmitButton > button *,
.stFormSubmitButton > button p {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    font-weight: 600 !important;
    opacity: 1 !important;
}

/* ══════════════════════════════════════════════════════
   MISC
   ══════════════════════════════════════════════════════ */
.stSpinner > div { border-top-color: #6366f1 !important; }
hr { border-color: rgba(255,255,255,.07) !important; margin: .8rem 0 !important; }
.element-container { overflow: visible !important; }
.stMarkdown { overflow: visible !important; }

/* Column gaps */
[data-testid="column"] { padding: 0 .4rem !important; }
[data-testid="column"]:first-child { padding-left: 0 !important; }
[data-testid="column"]:last-child  { padding-right: 0 !important; }

/* Scrollbar — style the page scrollbar */
html { scrollbar-width: thin; scrollbar-color: rgba(99,102,241,.5) #080c18; }
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: #080c18; }
::-webkit-scrollbar-thumb { background: rgba(99,102,241,.5); border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: rgba(99,102,241,.8); }

/* Responsive */
@media (max-width: 768px) {
    .block-container { padding: 1rem !important; }
}
</style>
""", unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────────────────────────
def ss(k, v):
    if k not in st.session_state: st.session_state[k] = v

ss("token", None); ss("user", None); ss("page", "home"); ss("selected_place", None)

def hdrs():
    return {"Authorization": f"Bearer {st.session_state.token}"} if st.session_state.token else {}

# ── Helpers ───────────────────────────────────────────────────────────────────
def card(html, pad="1.3rem 1.4rem", extra=""):
    st.markdown(f"""
    <div style="background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.08);
         border-radius:16px;padding:{pad};margin-bottom:.75rem;overflow:visible;{extra}">
        {html}
    </div>""", unsafe_allow_html=True)

def stat_card(val, label, color="#6366f1", icon=""):
    st.markdown(f"""
    <div style="background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.08);
         border-radius:14px;padding:1.1rem .8rem;text-align:center;height:110px;
         display:flex;flex-direction:column;align-items:center;justify-content:center">
        <div style="font-size:1.4rem;line-height:1;margin-bottom:.25rem">{icon}</div>
        <div style="font-size:1.7rem;font-weight:800;color:{color};line-height:1.1">{val}</div>
        <div style="font-size:.68rem;color:#475569;text-transform:uppercase;
             letter-spacing:.07em;margin-top:.25rem;line-height:1.3">{label}</div>
    </div>""", unsafe_allow_html=True)

def badge_result(result, conf=None):
    if result == "Real":   bg, col, ic = "rgba(16,185,129,.15)", "#10b981", "✅"
    elif result == "Fake": bg, col, ic = "rgba(239,68,68,.15)",  "#ef4444", "🚨"
    else:                  bg, col, ic = "rgba(100,116,139,.15)","#94a3b8", "❓"
    cs = f" · {conf*100:.0f}%" if conf else ""
    return (f'<span style="background:{bg};color:{col};border:1px solid {col}40;'
            f'padding:3px 11px;border-radius:20px;font-size:.76rem;font-weight:700;'
            f'white-space:nowrap">{ic} {result}{cs}</span>')

def stars(r):
    f = int(r); h = 1 if r - f >= .5 else 0
    return "⭐"*f + ("✨" if h else "") + "☆"*(5-f-h)

def cat_icon(c): return {"restaurant":"🍽️","hotel":"🏨","tourist":"🏛️"}.get(c,"📍")
def cat_col(c):  return {"restaurant":"#f59e0b","hotel":"#6366f1","tourist":"#10b981"}.get(c,"#94a3b8")

def section_title(t):
    st.markdown(f'<div style="font-size:1.3rem;font-weight:800;color:#e2e8f0;'
                f'margin:0.2rem 0 1.2rem;padding-bottom:.5rem;'
                f'border-bottom:1px solid rgba(255,255,255,.06)">{t}</div>',
                unsafe_allow_html=True)

def place_card_html(p):
    cc = cat_col(p["category"])
    tags = json.loads(p.get("tags","[]"))
    tags_html = "".join([
        f'<span style="background:rgba(99,102,241,.12);color:#a5b4fc;'
        f'padding:2px 7px;border-radius:6px;font-size:.68rem;margin-right:3px">{t}</span>'
        for t in tags[:3]
    ])
    return f"""
    <div style="background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.08);
         border-radius:16px;padding:1.2rem;height:100%;display:flex;flex-direction:column;gap:.5rem">
        <div style="display:flex;justify-content:space-between;align-items:flex-start">
            <span style="font-size:2.4rem;line-height:1">{p['image_emoji']}</span>
            <span style="background:{cc}22;color:{cc};border:1px solid {cc}44;
                  padding:2px 9px;border-radius:20px;font-size:.7rem;font-weight:600;white-space:nowrap">
                {cat_icon(p['category'])} {p['category'].title()}
            </span>
        </div>
        <div style="font-weight:700;color:#e2e8f0;font-size:.95rem;line-height:1.3">{p['name']}</div>
        <div style="font-size:.76rem;color:#64748b">📍 {p['city']}</div>
        <div style="font-size:.81rem;color:#94a3b8;line-height:1.55;flex:1;
             overflow:hidden;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical">
            {p['description']}
        </div>
        <div style="display:flex;justify-content:space-between;align-items:center;margin-top:.2rem">
            <div style="font-size:.83rem">{stars(p['rating'])}
                <span style="color:#f59e0b;font-weight:700;margin-left:3px">{p['rating']}</span>
            </div>
            <div style="display:flex;flex-wrap:wrap;gap:2px;justify-content:flex-end">{tags_html}</div>
        </div>
    </div>"""

# ── Cached API helpers ───────────────────────────────────────────────────────
@st.cache_data(ttl=60)
def _get_places():
    return requests.get(f"{API}/places", timeout=6).json()

@st.cache_data(ttl=30)
def _get_stats():
    return requests.get(f"{API}/stats", timeout=6).json()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    # Brand
    st.markdown("""
    <div style="display:flex;align-items:center;gap:9px;padding:.4rem 0 .8rem">
        <span style="font-size:1.6rem;line-height:1">🏙️</span>
        <div>
            <div style="font-size:.98rem;font-weight:800;
                 background:linear-gradient(135deg,#6366f1,#06b6d4);
                 -webkit-background-clip:text;-webkit-text-fill-color:transparent;
                 line-height:1.2">AI City Guide</div>
            <div style="font-size:.62rem;color:#334155;margin-top:1px;
                 letter-spacing:.03em">Review Trust Analyzer</div>
        </div>
    </div>""", unsafe_allow_html=True)

    st.markdown('<hr style="margin:.2rem 0 .6rem;border-color:rgba(255,255,255,.07)">', unsafe_allow_html=True)

    # Nav — all items rendered as HTML for consistent spacing, buttons only for inactive
    nav = [("🏠", "Home", "home"), ("🔍", "Explore", "explore"),
           ("📊", "Dashboard", "dashboard"), ("📜", "History", "history")]

    for icon, label, key in nav:
        active = st.session_state.page == key
        if active:
            st.markdown(f"""
            <div style="display:flex;align-items:center;gap:.5rem;
                 background:rgba(99,102,241,.18);border:1px solid rgba(99,102,241,.35);
                 border-radius:8px;padding:.42rem .75rem;margin-bottom:2px">
                <span style="font-size:.95rem;line-height:1">{icon}</span>
                <span style="color:#a5b4fc;font-weight:700;font-size:.85rem">{label}</span>
            </div>""", unsafe_allow_html=True)
        else:
            # Invisible button overlaid — use CSS to make it look like a nav item
            st.markdown(f"""
            <style>
            div[data-testid="stButton"] button[kind="secondary"]#nav_{key}_btn {{
                background:transparent!important;text-align:left!important;
            }}
            </style>""", unsafe_allow_html=True)
            if st.button(f"{icon}  {label}", key=f"nav_{key}",
                         use_container_width=True):
                st.session_state.page = key
                st.session_state.selected_place = None
                st.rerun()

    st.markdown('<hr style="margin:.5rem 0;border-color:rgba(255,255,255,.07)">', unsafe_allow_html=True)

    # User profile
    if st.session_state.user:
        u = st.session_state.user
        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:.5rem;
             background:rgba(99,102,241,.08);border:1px solid rgba(99,102,241,.18);
             border-radius:8px;padding:.4rem .6rem;margin-bottom:.4rem">
            <span style="font-size:1rem;line-height:1;flex-shrink:0">{u['avatar']}</span>
            <div style="min-width:0;flex:1;overflow:hidden">
                <div style="font-weight:600;color:#e2e8f0;font-size:.76rem;
                     white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{u['name']}</div>
                <div style="font-size:.65rem;color:#475569;
                     white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{u['email']}</div>
            </div>
        </div>""", unsafe_allow_html=True)
        if st.button("🚪  Sign Out", use_container_width=True, key="signout"):
            st.session_state.token = None
            st.session_state.user  = None
            st.session_state.page  = "home"
            st.rerun()
    else:
        if st.button("🔐  Login / Sign Up", use_container_width=True, key="login_nav"):
            st.session_state.page = "auth"
            st.rerun()

    st.markdown('<hr style="margin:.5rem 0;border-color:rgba(255,255,255,.07)">', unsafe_allow_html=True)

    # API status
    try:
        requests.get(f"{API}/health", timeout=2)
        st.markdown('<span style="color:#10b981;font-size:.72rem">● API Online</span>', unsafe_allow_html=True)
    except Exception:
        st.markdown('<span style="color:#ef4444;font-size:.72rem">● API Offline</span>', unsafe_allow_html=True)
    st.markdown('<div style="font-size:.62rem;color:#1e293b;margin-top:.3rem">v1.0.0</div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# AUTH PAGE
# ══════════════════════════════════════════════════════════════════════════════
def page_auth():
    st.markdown("""
    <style>
    /* ── Auth page layout ── */
    .auth-outer {
        display: flex;
        border-radius: 20px;
        overflow: hidden;
        box-shadow: 0 32px 80px rgba(0,0,0,.6);
        min-height: 540px;
        margin-top: 1rem;
    }
    /* Left panel — city image with overlay */
    .auth-left {
        flex: 1.1;
        background-image: url('https://images.unsplash.com/photo-1477959858617-67f85cf4f1df?w=900&q=85');
        background-size: cover;
        background-position: center;
        position: relative;
        min-height: 480px;
    }
    .auth-left::before {
        content: '';
        position: absolute;
        inset: 0;
        background: linear-gradient(160deg,
            rgba(8,12,24,.55) 0%,
            rgba(99,102,241,.45) 60%,
            rgba(0,188,212,.35) 100%);
    }
    .auth-left-content {
        position: absolute;
        inset: 0;
        display: flex;
        flex-direction: column;
        justify-content: flex-end;
        padding: 2.2rem;
        z-index: 1;
    }
    /* Right panel — form */
    .auth-right {
        flex: 1;
        background: #131929;
        padding: 2.8rem 2.4rem;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
    /* Tab pill style */
    .auth-right-wrap .stTabs [data-baseweb="tab-list"] {
        background: #0d1224 !important;
        border-radius: 50px !important;
        padding: 4px !important;
        border: none !important;
        gap: 0 !important;
        margin-bottom: 1.4rem !important;
    }
    .auth-right-wrap .stTabs [data-baseweb="tab"] {
        border-radius: 50px !important;
        font-size: .9rem !important;
        font-weight: 700 !important;
        padding: .5rem 1.4rem !important;
        color: #475569 !important;
        flex: 1 !important;
        justify-content: center !important;
    }
    .auth-right-wrap .stTabs [aria-selected="true"] {
        background: #00bcd4 !important;
        color: #0a0e1a !important;
    }
    .auth-right-wrap .stTabs [aria-selected="true"] * {
        color: #0a0e1a !important;
        -webkit-text-fill-color: #0a0e1a !important;
    }
    .auth-right-wrap .stTabs [data-baseweb="tab-panel"] { padding: 0 !important; }
    /* Inputs */
    .auth-right-wrap .stTextInput input {
        background: #1e293b !important;
        border: 1px solid rgba(99,102,241,.25) !important;
        border-radius: 12px !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        font-size: .95rem !important;
        height: 50px !important;
        caret-color: #00bcd4 !important;
    }
    .auth-right-wrap .stTextInput input::placeholder {
        color: #475569 !important;
        -webkit-text-fill-color: #475569 !important;
    }
    .auth-right-wrap .stTextInput input:focus {
        border-color: #00bcd4 !important;
        box-shadow: 0 0 0 3px rgba(0,188,212,.15) !important;
    }
    .auth-right-wrap .stTextInput label { display: none !important; }
    /* Button */
    .auth-right-wrap .stButton > button {
        background: #00bcd4 !important;
        color: #0a0e1a !important;
        -webkit-text-fill-color: #0a0e1a !important;
        border: none !important;
        border-radius: 12px !important;
        font-size: 1rem !important;
        font-weight: 800 !important;
        height: 50px !important;
        box-shadow: 0 4px 18px rgba(0,188,212,.3) !important;
        margin-top: .3rem !important;
    }
    .auth-right-wrap .stButton > button * {
        color: #0a0e1a !important;
        -webkit-text-fill-color: #0a0e1a !important;
        font-weight: 800 !important;
    }
    .auth-right-wrap .stButton > button:hover {
        background: #26c6da !important;
        transform: translateY(-1px) !important;
        box-shadow: 0 6px 24px rgba(0,188,212,.45) !important;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("<div style='height:.5rem'></div>", unsafe_allow_html=True)

    # Two-column layout
    left_col, right_col = st.columns([1.1, 1], gap="small")

    # ── Left: image panel ─────────────────────────────────────────────────────
    with left_col:
        st.markdown("""
        <div class="auth-left">
            <div class="auth-left-content">
                <div style="font-size:.65rem;color:#67e8f9;font-weight:700;
                     letter-spacing:.16em;text-transform:uppercase;margin-bottom:.5rem">
                    🤖 AI-Powered Platform
                </div>
                <div style="font-size:1.9rem;font-weight:900;color:#ffffff;
                     line-height:1.15;margin-bottom:.6rem;
                     text-shadow:0 2px 16px rgba(0,0,0,.6)">
                    Explore Cities.<br>
                    <span style="color:#67e8f9">Trust Reviews.</span>
                </div>
                <div style="font-size:.82rem;color:#cbd5e1;line-height:1.6;
                     margin-bottom:1.2rem;max-width:300px">
                    Discover restaurants, hotels &amp; tourist spots.
                    Verify reviews with AI fake-detection.
                </div>
                <div style="display:flex;gap:.4rem;flex-wrap:wrap">
                    <span style="background:rgba(245,158,11,.2);border:1px solid rgba(245,158,11,.4);
                          color:#fcd34d;padding:3px 10px;border-radius:20px;font-size:.72rem;font-weight:600">
                        🍽️ Restaurants
                    </span>
                    <span style="background:rgba(99,102,241,.2);border:1px solid rgba(99,102,241,.4);
                          color:#a5b4fc;padding:3px 10px;border-radius:20px;font-size:.72rem;font-weight:600">
                        🏨 Hotels
                    </span>
                    <span style="background:rgba(16,185,129,.2);border:1px solid rgba(16,185,129,.4);
                          color:#6ee7b7;padding:3px 10px;border-radius:20px;font-size:.72rem;font-weight:600">
                        🏛️ Tourist Spots
                    </span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # ── Right: form panel ─────────────────────────────────────────────────────
    with right_col:
        st.markdown('<div class="auth-right-wrap">', unsafe_allow_html=True)

        # Header
        st.markdown("""
        <div style="text-align:center;margin-bottom:1.6rem">
            <div style="font-size:2rem;margin-bottom:.4rem">🏙️</div>
            <div style="font-size:1.5rem;font-weight:900;color:#00bcd4;
                 line-height:1.15;margin-bottom:.25rem">AI City Guide</div>
            <div style="font-size:.78rem;color:#475569">Powered by Machine Learning</div>
        </div>
        """, unsafe_allow_html=True)

        tab_in, tab_up = st.tabs(["  Login  ", "  Register  "])

        with tab_in:
            st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
            email = st.text_input("e", placeholder="Email address", key="li_email",
                                  label_visibility="collapsed")
            pwd   = st.text_input("p", type="password", placeholder="Password",
                                  key="li_pwd", label_visibility="collapsed")
            if st.button("Login", use_container_width=True, key="li_btn"):
                if email and pwd:
                    with st.spinner(""):
                        try:
                            r = requests.post(f"{API}/auth/login",
                                              json={"email": email, "password": pwd},
                                              timeout=8)
                            if r.status_code == 200:
                                d = r.json()
                                st.session_state.token = d["access_token"]
                                st.session_state.user  = d["user"]
                                st.session_state.page  = "home"
                                st.rerun()
                            else:
                                st.error(r.json().get("detail", "Invalid email or password"))
                        except Exception as e:
                            st.error(f"Cannot reach server: {e}")
                else:
                    st.warning("Please fill in all fields.")

        with tab_up:
            st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
            name   = st.text_input("n", placeholder="Full Name", key="rg_name",
                                   label_visibility="collapsed")
            email2 = st.text_input("e2", placeholder="Email address", key="rg_email",
                                   label_visibility="collapsed")
            pwd2   = st.text_input("p2", type="password",
                                   placeholder="Password (min 6 chars)",
                                   key="rg_pwd", label_visibility="collapsed")
            if st.button("Create Account", use_container_width=True, key="rg_btn"):
                if name and email2 and pwd2:
                    with st.spinner(""):
                        try:
                            r = requests.post(f"{API}/auth/register",
                                              json={"name": name, "email": email2,
                                                    "password": pwd2}, timeout=8)
                            if r.status_code == 200:
                                d = r.json()
                                st.session_state.token = d["access_token"]
                                st.session_state.user  = d["user"]
                                st.session_state.page  = "home"
                                st.rerun()
                            else:
                                st.error(r.json().get("detail", "Registration failed"))
                        except Exception as e:
                            st.error(f"Cannot reach server: {e}")
                else:
                    st.warning("Please fill in all fields.")

        st.markdown("</div>", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# HOME PAGE
# ══════════════════════════════════════════════════════════════════════════════
def page_home():
    # Hero — CSS background-image bypasses Streamlit's img tag sanitizer
    st.markdown("""
    <style>
    .hero-section {
        background-image: url('https://images.unsplash.com/photo-1524492412937-b28074a5d7da?w=1400&q=90');
        background-size: cover;
        background-position: center 40%;
        border-radius: 20px;
        height: 360px;
        position: relative;
        overflow: hidden;
        margin-bottom: 1.8rem;
    }
    .hero-section::before {
        content: '';
        position: absolute;
        inset: 0;
        background: linear-gradient(100deg,
            rgba(8,12,24,.93) 0%,
            rgba(8,12,24,.80) 38%,
            rgba(8,12,24,.40) 65%,
            rgba(8,12,24,.10) 100%);
    }
    .hero-inner {
        position: absolute;
        inset: 0;
        display: flex;
        flex-direction: column;
        justify-content: center;
        padding: 2.5rem 3rem;
        z-index: 1;
    }
    </style>
    <div class="hero-section">
        <div class="hero-inner">
            <div style="font-size:.68rem;color:#00bcd4;font-weight:700;
                 letter-spacing:.18em;text-transform:uppercase;margin-bottom:.7rem">
                🤖 AI-Powered Review Intelligence
            </div>
            <div style="font-size:2.9rem;font-weight:900;line-height:1.1;
                 color:#ffffff;margin-bottom:.8rem;
                 text-shadow:0 2px 24px rgba(0,0,0,.7);max-width:520px">
                Explore Cities.<br>
                <span style="color:#67e8f9">Trust Reviews.</span>
            </div>
            <div style="color:#cbd5e1;font-size:.92rem;max-width:420px;
                 line-height:1.65;margin-bottom:1.4rem;
                 text-shadow:0 1px 8px rgba(0,0,0,.6)">
                Discover restaurants, hotels &amp; tourist spots &#8212;
                then verify reviews with our AI fake-detector.
            </div>
            <div style="display:flex;gap:.5rem;flex-wrap:wrap">
                <span style="background:rgba(245,158,11,.22);border:1px solid rgba(245,158,11,.55);
                      color:#fcd34d;padding:5px 14px;border-radius:20px;
                      font-size:.78rem;font-weight:600">🍽️ Restaurants</span>
                <span style="background:rgba(99,102,241,.22);border:1px solid rgba(99,102,241,.55);
                      color:#a5b4fc;padding:5px 14px;border-radius:20px;
                      font-size:.78rem;font-weight:600">🏨 Hotels</span>
                <span style="background:rgba(16,185,129,.22);border:1px solid rgba(16,185,129,.55);
                      color:#6ee7b7;padding:5px 14px;border-radius:20px;
                      font-size:.78rem;font-weight:600">🏛️ Tourist Spots</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Category buttons
    b1, b2, b3 = st.columns(3, gap="medium")
    with b1:
        if st.button("🍽️  Restaurants", use_container_width=True, key="h_rest"):
            st.session_state.page = "explore"
            st.session_state["filter_cat"] = "restaurant"
            st.rerun()
    with b2:
        if st.button("🏨  Hotels", use_container_width=True, key="h_hotel"):
            st.session_state.page = "explore"
            st.session_state["filter_cat"] = "hotel"
            st.rerun()
    with b3:
        if st.button("🏛️  Tourist Spots", use_container_width=True, key="h_tour"):
            st.session_state.page = "explore"
            st.session_state["filter_cat"] = "tourist"
            st.rerun()

    st.markdown("<div style='height:1.5rem'></div>", unsafe_allow_html=True)

    # Featured places — cached
    st.markdown('<div style="font-size:1rem;font-weight:700;color:#e2e8f0;'
                'margin-bottom:1rem">✨ Featured Places</div>', unsafe_allow_html=True)
    try:
        places = _get_places()[:6]
    except Exception as e:
        st.error(f"Could not load places: {e}")
        return

    cols = st.columns(3, gap="medium")
    for i, p in enumerate(places):
        with cols[i % 3]:
            st.markdown(place_card_html(p), unsafe_allow_html=True)
            if st.button("View Details →", key=f"hp_{p['id']}", use_container_width=True):
                st.session_state.selected_place = p
                st.session_state.page = "place_detail"
                st.rerun()

    st.markdown("<div style='height:1.5rem'></div>", unsafe_allow_html=True)

    # Stats strip — cached
    try:
        stats      = _get_stats()
        places_all = _get_places()
        s1, s2, s3, s4 = st.columns(4, gap="medium")
        with s1: stat_card(len(places_all), "Places Listed",  "#6366f1", "🏙️")
        with s2: stat_card(stats["total_reviews"], "Total Reviews", "#06b6d4", "💬")
        with s3: stat_card(stats["real_count"],  "Verified Real",  "#10b981", "✅")
        with s4: stat_card(stats["fake_count"],  "Detected Fake",  "#ef4444", "🚨")
    except Exception:
        pass

# ══════════════════════════════════════════════════════════════════════════════
# EXPLORE PAGE
# ══════════════════════════════════════════════════════════════════════════════
def page_explore():
    section_title("🔍 Explore Places")

    # Load ALL places once (cached) — filter client-side so search is instant
    try:
        all_places = _get_places()
    except Exception as e:
        st.error(f"Could not load places: {e}")
        return

    # Filter bar
    f1, f2, f3 = st.columns([2, 1.2, 1.2], gap="small")
    with f1:
        search = st.text_input("Search", placeholder="Search places by name or city...",
                               label_visibility="collapsed", key="exp_search")
    with f2:
        default_cat = st.session_state.get("filter_cat", "all")
        opts = ["All Categories","🍽️ Restaurants","🏨 Hotels","🏛️ Tourist Spots"]
        cat_map = {"All Categories":"all","🍽️ Restaurants":"restaurant",
                   "🏨 Hotels":"hotel","🏛️ Tourist Spots":"tourist"}
        rev_map = {v: k for k, v in cat_map.items()}
        default_label = rev_map.get(default_cat, "All Categories")
        cat_idx = opts.index(default_label) if default_label in opts else 0
        cat = st.selectbox("Category", opts, index=cat_idx,
                           label_visibility="collapsed", key="exp_cat")
        cat_val = cat_map[cat]
        # Sync back so category buttons on home page work
        st.session_state["filter_cat"] = cat_val
    with f3:
        sort = st.selectbox("Sort", ["⭐ Highest Rated","🆕 Newest"],
                            label_visibility="collapsed", key="exp_sort")

    # ── Client-side filtering — instant, no API call ──────────────────────────
    places = all_places

    if cat_val != "all":
        places = [p for p in places if p["category"] == cat_val]

    if search.strip():
        q = search.strip().lower()
        places = [p for p in places
                  if q in p["name"].lower()
                  or q in p.get("city","").lower()
                  or q in p.get("description","").lower()]

    if sort == "⭐ Highest Rated":
        places = sorted(places, key=lambda x: x["rating"], reverse=True)

    if not places:
        if search.strip():
            st.markdown(f"""
            <div style="background:rgba(99,102,241,.08);border:1px solid rgba(99,102,241,.2);
                 border-radius:12px;padding:1.5rem;text-align:center;margin-top:.5rem">
                <div style="font-size:1.5rem;margin-bottom:.4rem">🔍</div>
                <div style="color:#94a3b8;font-size:.9rem">
                    No places found for <b style="color:#a5b4fc">"{search}"</b>
                </div>
                <div style="color:#475569;font-size:.78rem;margin-top:.3rem">
                    Try searching for a city name, cuisine type, or place name
                </div>
            </div>""", unsafe_allow_html=True)
        else:
            st.info("No places found. Try a different category.")
        return

    st.markdown(f'<div style="font-size:.78rem;color:#475569;margin:.4rem 0 1rem">'
                f'{len(places)} place(s) found</div>', unsafe_allow_html=True)

    cols = st.columns(3, gap="medium")
    for i, p in enumerate(places):
        with cols[i % 3]:
            st.markdown(place_card_html(p), unsafe_allow_html=True)
            if st.button("View & Reviews →", key=f"ep_{p['id']}", use_container_width=True):
                st.session_state.selected_place = p
                st.session_state.page = "place_detail"
                st.rerun()

# ══════════════════════════════════════════════════════════════════════════════
# PLACE DETAIL PAGE
# ══════════════════════════════════════════════════════════════════════════════
def page_place_detail():
    p = st.session_state.selected_place
    if not p:
        st.session_state.page = "explore"; st.rerun()

    if st.button("← Back to Explore", key="back_btn"):
        st.session_state.page = "explore"
        st.session_state.selected_place = None
        st.rerun()

    st.markdown("<div style='height:.8rem'></div>", unsafe_allow_html=True)

    # Place header card
    cc   = cat_col(p["category"])
    tags = json.loads(p.get("tags","[]"))
    tags_html = "".join([
        f'<span style="background:rgba(99,102,241,.15);color:#a5b4fc;'
        f'padding:3px 10px;border-radius:8px;font-size:.76rem;margin-right:4px">{t}</span>'
        for t in tags
    ])
    st.markdown(f"""
    <div style="background:linear-gradient(135deg,rgba(99,102,241,.1),rgba(6,182,212,.07));
         border:1px solid rgba(99,102,241,.18);border-radius:18px;
         padding:1.8rem;margin-bottom:1.5rem">
        <div style="display:flex;align-items:flex-start;gap:1.2rem;flex-wrap:wrap">
            <div style="font-size:3.5rem;line-height:1;flex-shrink:0">{p['image_emoji']}</div>
            <div style="flex:1;min-width:200px">
                <div style="margin-bottom:.5rem">
                    <span style="background:{cc}22;color:{cc};border:1px solid {cc}44;
                          padding:2px 10px;border-radius:20px;font-size:.74rem;font-weight:600">
                        {cat_icon(p['category'])} {p['category'].title()}
                    </span>
                </div>
                <div style="font-size:1.6rem;font-weight:800;color:#e2e8f0;
                     margin-bottom:.3rem;line-height:1.2">{p['name']}</div>
                <div style="font-size:.82rem;color:#64748b;margin-bottom:.6rem">
                    📍 {p['address']}, {p['city']}
                </div>
                <div style="font-size:.88rem;color:#94a3b8;line-height:1.6;
                     margin-bottom:.8rem">{p['description']}</div>
                <div style="display:flex;align-items:center;gap:.8rem;flex-wrap:wrap">
                    <div style="font-size:1rem">{stars(p['rating'])}
                        <span style="color:#f59e0b;font-weight:700;margin-left:4px">{p['rating']}</span>
                    </div>
                    <div>{tags_html}</div>
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Two-column layout: reviews left, write review right
    left, right = st.columns([1.65, 1], gap="large")

    # ── Reviews ──────────────────────────────────────────────────────────────
    with left:
        st.markdown('<div style="font-size:.95rem;font-weight:700;color:#e2e8f0;'
                    'margin-bottom:.9rem">💬 Reviews</div>', unsafe_allow_html=True)
        try:
            reviews = requests.get(f"{API}/reviews",
                                   params={"place_id": p["id"]}, timeout=6).json()
        except Exception:
            reviews = []

        if not reviews:
            st.markdown("""
            <div style="background:rgba(255,255,255,.03);border:1px solid rgba(255,255,255,.06);
                 border-radius:12px;padding:2rem;text-align:center;color:#475569;font-size:.88rem">
                No reviews yet — be the first to review!
            </div>""", unsafe_allow_html=True)
        else:
            for rev in reviews:
                r_html = badge_result(rev["result"], rev.get("confidence")) \
                    if rev.get("result") else \
                    '<span style="color:#334155;font-size:.74rem;font-style:italic">Not analyzed</span>'
                reasons = []
                if rev.get("reasons"):
                    try: reasons = json.loads(rev["reasons"])
                    except: pass

                st.markdown(f"""
                <div style="background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.07);
                     border-radius:14px;padding:1rem 1.2rem;margin-bottom:.65rem">
                    <div style="display:flex;justify-content:space-between;
                         align-items:flex-start;margin-bottom:.55rem;gap:.5rem;flex-wrap:wrap">
                        <div style="display:flex;align-items:center;gap:.55rem">
                            <span style="font-size:1.25rem;line-height:1">{rev.get('user_avatar','👤')}</span>
                            <div>
                                <div style="font-weight:600;color:#e2e8f0;font-size:.86rem">
                                    {rev.get('user_name','User')}</div>
                                <div style="font-size:.7rem;color:#475569">
                                    {"⭐"*rev['rating']} · {rev['created_at'][:10]}</div>
                            </div>
                        </div>
                        <div style="flex-shrink:0">{r_html}</div>
                    </div>
                    <div style="font-size:.85rem;color:#94a3b8;line-height:1.6">
                        {rev['review_text']}
                    </div>
                </div>
                """, unsafe_allow_html=True)

                if reasons:
                    with st.expander("📋 View Analysis Reasons"):
                        rc = "#10b981" if rev.get("result") == "Real" else "#ef4444"
                        for reason in reasons:
                            st.markdown(
                                f'<div style="background:{rc}0f;border-left:3px solid {rc};'
                                f'padding:6px 10px;border-radius:0 6px 6px 0;'
                                f'font-size:.81rem;color:#94a3b8;margin:3px 0">{reason}</div>',
                                unsafe_allow_html=True)

                if not rev.get("analyzed"):
                    if st.session_state.token:
                        if st.button("🔍 Check Trust", key=f"chk_{rev['id']}",
                                     use_container_width=True):
                            with st.spinner("Analyzing with AI..."):
                                try:
                                    resp = requests.post(
                                        f"{API}/analyze-review",
                                        json={"review_id": rev["id"]},
                                        headers=hdrs(), timeout=20)
                                    if resp.status_code == 200:
                                        d = resp.json()
                                        col = "#10b981" if d["result"]=="Real" else "#ef4444"
                                        st.success(f"{d['result']} · {d['confidence']*100:.0f}% confidence")
                                        time.sleep(.4); st.rerun()
                                    else:
                                        st.error(resp.json().get("detail","Analysis failed"))
                                except Exception as e:
                                    st.error(str(e))
                    else:
                        st.caption("🔐 Login to analyze this review")

    # ── Write Review ─────────────────────────────────────────────────────────
    with right:
        st.markdown('<div style="font-size:.95rem;font-weight:700;color:#e2e8f0;'
                    'margin-bottom:.9rem">✍️ Write a Review</div>', unsafe_allow_html=True)

        if st.session_state.token:
            with st.form(f"rf_{p['id']}"):
                rev_text = st.text_area(
                    "Your experience",
                    height=140,
                    placeholder="Describe your experience in detail...\n\nMention: food quality, staff, ambiance, value for money, specific dishes or rooms.",
                )
                rev_rating = st.slider("Your Rating", 1, 5, 4)
                st.markdown(
                    f'<div style="font-size:.95rem;margin:.2rem 0 .5rem">'
                    f'{"⭐"*rev_rating}{"☆"*(5-rev_rating)}</div>',
                    unsafe_allow_html=True)
                submitted = st.form_submit_button("Submit Review →",
                                                  use_container_width=True)
                if submitted:
                    if len(rev_text.strip()) < 10:
                        st.warning("Please write at least 10 characters.")
                    else:
                        try:
                            resp = requests.post(
                                f"{API}/add-review",
                                json={"place_id": p["id"],
                                      "review_text": rev_text,
                                      "rating": rev_rating},
                                headers=hdrs(), timeout=10)
                            if resp.status_code == 200:
                                st.success("✅ Review submitted!")
                                time.sleep(.4); st.rerun()
                            else:
                                st.error(resp.json().get("detail","Failed to submit"))
                        except Exception as e:
                            st.error(str(e))
        else:
            st.markdown("""
            <div style="background:rgba(99,102,241,.08);border:1px solid rgba(99,102,241,.2);
                 border-radius:14px;padding:1.8rem 1.2rem;text-align:center">
                <div style="font-size:2rem;margin-bottom:.6rem">🔐</div>
                <div style="color:#94a3b8;font-size:.86rem;margin-bottom:1rem;line-height:1.5">
                    Sign in to share your experience and help others make better decisions.
                </div>
            </div>""", unsafe_allow_html=True)
            st.markdown("<div style='height:.5rem'></div>", unsafe_allow_html=True)
            if st.button("Sign In to Review →", use_container_width=True, key="dl_login"):
                st.session_state.page = "auth"; st.rerun()

# ══════════════════════════════════════════════════════════════════════════════
# DASHBOARD PAGE
# ══════════════════════════════════════════════════════════════════════════════
def page_dashboard():
    section_title("📊 Analytics Dashboard")

    try:
        stats   = requests.get(f"{API}/stats", timeout=6).json()
        reviews = requests.get(f"{API}/reviews", params={"limit":200}, timeout=6).json()
    except Exception as e:
        st.error(f"Could not load data: {e}"); return

    # ── KPI row — 5 equal cards ───────────────────────────────────────────────
    k1, k2, k3, k4, k5 = st.columns(5, gap="medium")
    with k1: stat_card(stats["total_reviews"],  "Total Reviews",  "#6366f1", "💬")
    with k2: stat_card(stats["analyzed_reviews"],"Analyzed",      "#06b6d4", "🔍")
    with k3: stat_card(stats["real_count"],      "Real Reviews",  "#10b981", "✅")
    with k4: stat_card(stats["fake_count"],      "Fake Reviews",  "#ef4444", "🚨")
    with k5: stat_card(f"{stats['avg_confidence']*100:.0f}%","Avg Confidence","#f59e0b","🎯")

    st.markdown("<div style='height:1.2rem'></div>", unsafe_allow_html=True)

    # ── Charts row — 3 equal columns ─────────────────────────────────────────
    ch1, ch2, ch3 = st.columns(3, gap="medium")

    CHART_H = 260  # consistent height for all charts

    def chart_wrap(title, content_fn):
        st.markdown(f"""
        <div style="background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.07);
             border-radius:16px;padding:1.1rem 1.2rem .4rem">
            <div style="font-size:.75rem;font-weight:700;color:#475569;
                 text-transform:uppercase;letter-spacing:.07em;margin-bottom:.6rem">{title}</div>
        </div>""", unsafe_allow_html=True)
        content_fn()

    with ch1:
        st.markdown("""<div style="background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.07);
             border-radius:16px;padding:1.1rem 1.2rem .2rem">
            <div style="font-size:.75rem;font-weight:700;color:#475569;
                 text-transform:uppercase;letter-spacing:.07em;margin-bottom:.2rem">Real vs Fake</div>""",
            unsafe_allow_html=True)
        unanalyzed = max(0, stats["total_reviews"] - stats["analyzed_reviews"])
        fig1 = go.Figure(go.Pie(
            labels=["Real","Fake","Unanalyzed"],
            values=[stats["real_count"], stats["fake_count"], unanalyzed],
            hole=0.58,
            marker=dict(colors=["#10b981","#ef4444","#1e293b"]),
            textfont=dict(color="white", size=11),
            hovertemplate="%{label}: %{value}<extra></extra>",
        ))
        fig1.update_layout(
            height=CHART_H, margin=dict(t=10,b=10,l=10,r=10),
            paper_bgcolor="rgba(0,0,0,0)",
            legend=dict(font=dict(color="#94a3b8",size=10),
                        orientation="h", y=-0.08, x=0.5, xanchor="center"),
            annotations=[dict(
                text=f"<b>{stats['analyzed_reviews']}</b><br><span style='font-size:9px'>analyzed</span>",
                x=0.5, y=0.5, font=dict(size=13,color="#e2e8f0"), showarrow=False)],
        )
        st.plotly_chart(fig1, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with ch2:
        st.markdown("""<div style="background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.07);
             border-radius:16px;padding:1.1rem 1.2rem .2rem">
            <div style="font-size:.75rem;font-weight:700;color:#475569;
                 text-transform:uppercase;letter-spacing:.07em;margin-bottom:.2rem">By Category</div>""",
            unsafe_allow_html=True)
        by_cat = stats.get("by_category", {})
        cats   = list(by_cat.keys())
        fig2 = go.Figure()
        fig2.add_trace(go.Bar(name="Real", x=[f"{cat_icon(c)} {c.title()}" for c in cats],
                              y=[by_cat[c]["real"] for c in cats],
                              marker_color="#10b981", marker_line_width=0))
        fig2.add_trace(go.Bar(name="Fake", x=[f"{cat_icon(c)} {c.title()}" for c in cats],
                              y=[by_cat[c]["fake"] for c in cats],
                              marker_color="#ef4444", marker_line_width=0))
        fig2.update_layout(
            barmode="group", height=CHART_H,
            margin=dict(t=10,b=30,l=20,r=10),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(color="#475569", gridcolor="rgba(255,255,255,.04)", tickfont=dict(size=11)),
            yaxis=dict(color="#475569", gridcolor="rgba(255,255,255,.05)"),
            legend=dict(font=dict(color="#94a3b8",size=10), orientation="h",
                        y=-0.2, x=0.5, xanchor="center"),
        )
        st.plotly_chart(fig2, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with ch3:
        st.markdown("""<div style="background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.07);
             border-radius:16px;padding:1.1rem 1.2rem .2rem">
            <div style="font-size:.75rem;font-weight:700;color:#475569;
                 text-transform:uppercase;letter-spacing:.07em;margin-bottom:.2rem">Confidence Distribution</div>""",
            unsafe_allow_html=True)
        analyzed = [r for r in reviews if r.get("analyzed") and r.get("confidence")]
        if analyzed:
            confs = [r["confidence"]*100 for r in analyzed]
            fig3 = go.Figure(go.Histogram(
                x=confs, nbinsx=12,
                marker=dict(color="#6366f1", opacity=.85, line=dict(width=0)),
            ))
            fig3.update_layout(
                height=CHART_H, margin=dict(t=10,b=30,l=30,r=10),
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                xaxis=dict(title="Confidence %", color="#475569",
                           gridcolor="rgba(255,255,255,.04)", tickfont=dict(size=11)),
                yaxis=dict(color="#475569", gridcolor="rgba(255,255,255,.05)"),
                bargap=0.06,
            )
            st.plotly_chart(fig3, use_container_width=True)
        else:
            st.markdown(
                '<div style="height:200px;display:flex;align-items:center;justify-content:center;'
                'color:#334155;font-size:.85rem">No analyzed reviews yet</div>',
                unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

    # ── Recent analyzed reviews ───────────────────────────────────────────────
    st.markdown('<div style="font-size:.82rem;font-weight:700;color:#475569;'
                'text-transform:uppercase;letter-spacing:.07em;'
                'margin-bottom:.8rem">Recent Analyzed Reviews</div>',
                unsafe_allow_html=True)

    recent = [r for r in reviews if r.get("analyzed")][:8]
    if not recent:
        st.info("No analyzed reviews yet. Go to a place and click 'Check Trust'.")
        return

    for rev in recent:
        rc   = "#10b981" if rev.get("result")=="Real" else "#ef4444"
        ic   = "✅" if rev.get("result")=="Real" else "🚨"
        conf = f"{rev['confidence']*100:.0f}%" if rev.get("confidence") else "—"
        preview = rev["review_text"][:95] + ("…" if len(rev["review_text"])>95 else "")
        st.markdown(f"""
        <div style="background:rgba(255,255,255,.03);border:1px solid rgba(255,255,255,.06);
             border-radius:12px;padding:.85rem 1.1rem;margin-bottom:.45rem;
             display:flex;justify-content:space-between;align-items:center;gap:1rem">
            <div style="flex:1;min-width:0;overflow:hidden">
                <div style="font-size:.84rem;color:#e2e8f0;
                     white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{preview}</div>
                <div style="font-size:.7rem;color:#475569;margin-top:.2rem">
                    {rev.get('user_name','User')} · {rev['created_at'][:10]}
                </div>
            </div>
            <div style="text-align:right;flex-shrink:0">
                <div style="color:{rc};font-weight:700;font-size:.88rem">{ic} {rev.get('result','')}</div>
                <div style="font-size:.72rem;color:#475569">{conf} confidence</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# HISTORY PAGE
# ══════════════════════════════════════════════════════════════════════════════
def page_history():
    section_title("📜 Review History")

    # Controls row — properly aligned
    c1, c2, c3 = st.columns([2.2, 1.1, 1], gap="small")
    with c1:
        search = st.text_input("Search", placeholder="Search review text...",
                               label_visibility="collapsed", key="hist_search")
    with c2:
        result_filter = st.selectbox("Filter", ["All","Real","Fake","Unanalyzed"],
                                     label_visibility="collapsed", key="hist_filter")
    with c3:
        show_reasons = st.toggle("Show Reasons", value=True, key="hist_reasons")

    # Fetch
    try:
        params = {"limit": 500}
        if result_filter not in ("All","Unanalyzed"):
            params["result_filter"] = result_filter
        if search:
            params["search"] = search
        reviews = requests.get(f"{API}/reviews", params=params, timeout=8).json()
        if result_filter == "Unanalyzed":
            reviews = [r for r in reviews if not r.get("analyzed")]
    except Exception as e:
        st.error(f"Could not load history: {e}"); return

    if not reviews:
        st.markdown("""
        <div style="background:rgba(255,255,255,.03);border:1px solid rgba(255,255,255,.06);
             border-radius:14px;padding:3rem;text-align:center">
            <div style="font-size:2.5rem;opacity:.25;margin-bottom:.8rem">📜</div>
            <div style="color:#475569;font-size:.88rem">No reviews found.</div>
        </div>""", unsafe_allow_html=True)
        return

    st.markdown(f'<div style="font-size:.76rem;color:#475569;margin:.3rem 0 .8rem">'
                f'{len(reviews)} record(s)</div>', unsafe_allow_html=True)

    for rev in reviews:
        result   = rev.get("result")
        conf     = rev.get("confidence")
        rc       = "#10b981" if result=="Real" else "#ef4444" if result=="Fake" else "#475569"
        ic       = "✅" if result=="Real" else "🚨" if result=="Fake" else "❓"
        conf_str = f"{conf*100:.0f}%" if conf else "—"
        reasons  = []
        if rev.get("reasons"):
            try: reasons = json.loads(rev["reasons"])
            except: pass

        preview = rev["review_text"][:80] + ("…" if len(rev["review_text"])>80 else "")
        with st.expander(f"{ic}  {preview}"):
            # Metadata row
            m1, m2, m3, m4 = st.columns(4, gap="small")
            with m1:
                st.markdown(
                    f'<div style="font-size:.68rem;color:#475569;text-transform:uppercase;'
                    f'letter-spacing:.06em;margin-bottom:.3rem">Result</div>'
                    f'<div>{badge_result(result, conf) if result else "<span style=color:#334155;font-size:.78rem>Not analyzed</span>"}</div>',
                    unsafe_allow_html=True)
            with m2:
                st.markdown(
                    f'<div style="font-size:.68rem;color:#475569;text-transform:uppercase;'
                    f'letter-spacing:.06em;margin-bottom:.3rem">Confidence</div>'
                    f'<div style="font-size:1.15rem;font-weight:700;color:{rc}">{conf_str}</div>',
                    unsafe_allow_html=True)
            with m3:
                st.markdown(
                    f'<div style="font-size:.68rem;color:#475569;text-transform:uppercase;'
                    f'letter-spacing:.06em;margin-bottom:.3rem">Rating</div>'
                    f'<div style="font-size:.9rem">{"⭐"*rev["rating"]}</div>',
                    unsafe_allow_html=True)
            with m4:
                st.markdown(
                    f'<div style="font-size:.68rem;color:#475569;text-transform:uppercase;'
                    f'letter-spacing:.06em;margin-bottom:.3rem">Date</div>'
                    f'<div style="font-size:.82rem;color:#94a3b8">{rev["created_at"][:10]}</div>',
                    unsafe_allow_html=True)

            # Full review text
            st.markdown(
                f'<div style="font-size:.85rem;color:#94a3b8;margin:.8rem 0;line-height:1.65;'
                f'background:rgba(255,255,255,.03);border:1px solid rgba(255,255,255,.06);'
                f'padding:.8rem 1rem;border-radius:8px">{rev["review_text"]}</div>',
                unsafe_allow_html=True)

            # Reasons
            if show_reasons and reasons:
                st.markdown(
                    '<div style="font-size:.7rem;color:#475569;margin-bottom:.35rem;'
                    'text-transform:uppercase;letter-spacing:.06em">Analysis Reasons</div>',
                    unsafe_allow_html=True)
                for reason in reasons:
                    st.markdown(
                        f'<div style="background:{rc}0f;border-left:3px solid {rc};'
                        f'padding:6px 10px;border-radius:0 6px 6px 0;'
                        f'font-size:.81rem;color:#94a3b8;margin:3px 0">{reason}</div>',
                        unsafe_allow_html=True)

            # Analyze button for unanalyzed
            if not rev.get("analyzed") and st.session_state.token:
                if st.button("🔍 Analyze Now", key=f"ha_{rev['id']}",
                             use_container_width=True):
                    with st.spinner("Analyzing..."):
                        try:
                            resp = requests.post(
                                f"{API}/analyze-review",
                                json={"review_id": rev["id"]},
                                headers=hdrs(), timeout=20)
                            if resp.status_code == 200:
                                st.success("Analysis complete!")
                                time.sleep(.3); st.rerun()
                            else:
                                st.error(resp.json().get("detail","Failed"))
                        except Exception as e:
                            st.error(str(e))

    # Export
    st.markdown("<div style='height:.8rem'></div>", unsafe_allow_html=True)
    df = pd.DataFrame([{
        "Review":     r["review_text"],
        "Rating":     r["rating"],
        "Result":     r.get("result",""),
        "Confidence": f"{r['confidence']*100:.0f}%" if r.get("confidence") else "",
        "Date":       r["created_at"][:10],
        "User":       r.get("user_name",""),
    } for r in reviews])
    st.download_button("⬇️  Export to CSV",
                       df.to_csv(index=False).encode(),
                       "review_history.csv", "text/csv")


# ══════════════════════════════════════════════════════════════════════════════
# ROUTER
# ══════════════════════════════════════════════════════════════════════════════
_page = st.session_state.page
if   _page == "auth":         page_auth()
elif _page == "home":         page_home()
elif _page == "explore":      page_explore()
elif _page == "place_detail": page_place_detail()
elif _page == "dashboard":    page_dashboard()
elif _page == "history":      page_history()
else:                         page_home()
