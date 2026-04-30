import streamlit as st
import time
from datetime import datetime
from utils.database import init_db, get_stats, get_setting, set_setting

st.set_page_config(
    page_title="PrepIQ",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_db()

# ── Global CSS (Zen-Brutalism) ──────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Outfit:wght@400;600;800&display=swap');

/* Custom Scrollbar */
::-webkit-scrollbar { width: 8px; }
::-webkit-scrollbar-track { background: #E2E8E4; }
::-webkit-scrollbar-thumb { background: #9F7AEA; border-radius: 10px; border: 2px solid #E2E8E4; }

/* Base Reset & Serene Background */
html, body, [class*="css"] { font-family: 'Outfit', sans-serif; letter-spacing: -0.2px; }
.stApp { 
    background-color: #E2E8E4; 
    background-image: 
        radial-gradient(at 0% 0%, hsla(132,10%,85%,1) 0, transparent 50%), 
        radial-gradient(at 50% 0%, hsla(259,60%,75%,0.1) 0, transparent 50%), 
        radial-gradient(at 100% 0%, hsla(132,10%,85%,1) 0, transparent 50%);
    color: #1A202C; 
}

/* Centralized Grid Layout */
[data-testid="stAppViewContainer"] > section > div {
    max-width: 950px !important;
    margin: 0 auto !important;
    padding: 80px 40px !important;
}

/* Force Text Contrast (Deep Midnight Slate) */
h1, h2, h3, h4, h5, h6, p, span, label, li, .stMarkdown, [data-testid="stWidgetLabel"] p { color: #1A202C !important; }

/* Sidebar - Modern Zen Brutalist */
[data-testid="stSidebar"] { 
    background: #F8F9FA !important; 
    border-right: 3px solid #1A202C !important; 
    box-shadow: 10px 0px 0px rgba(26, 32, 44, 0.05);
}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    padding: 30px 15px !important;
    gap: 0px !important;
}

/* Sidebar Header Container */
.sidebar-header {
    background: #E2E8E4;
    padding: 30px 20px;
    border: 3px solid #1A202C;
    border-radius: 24px;
    box-shadow: 5px 5px 0px #1A202C;
    margin-bottom: 40px;
    text-align: center;
}

/* Branding */
.piq-logo { 
    font-family:'Outfit',sans-serif; font-size:40px; font-weight:800;
    color:#1A202C; letter-spacing:-2px; line-height:1;
    text-shadow: 4px 4px 0px #9F7AEA; margin-bottom: 0px;
    white-space: nowrap !important; display: block !important;
}
.piq-tagline { 
    font-size:10px; color:#1A202C; font-weight:800;
    text-transform:uppercase; letter-spacing: 1px;
    background: #9F7AEA; padding: 6px 12px; display: inline-block;
    border: 2px solid #1A202C; box-shadow: 2px 2px 0px #1A202C;
    border-radius: 8px;
}

.page-title { 
    font-family:'Outfit',sans-serif; font-size:62px; font-weight:800;
    color:#1A202C; margin-bottom:20px; line-height:1;
    text-align: center; letter-spacing: -2px;
}
.page-sub { 
    font-size:20px; color:#4A5568 !important; margin-bottom:60px; font-weight:500;
    text-align: center; max-width: 700px; margin-left: auto; margin-right: auto;
    line-height: 1.5;
}

.section-label { 
    font-size:11px; color:#FFFFFF !important; text-transform:uppercase;
    letter-spacing:2px; font-weight:800; margin-bottom:25px; margin-top: 15px;
    background: #1A202C; padding: 10px 18px;
    border: 2px solid #1A202C; box-shadow: 3px 3px 0px #7DA8D1;
    display: inline-block; border-radius: 10px;
}

/* Badges - Soft Brutalist */
.badge-container { display: flex; flex-wrap: wrap; gap: 14px; margin-bottom: 30px; justify-content: center; }
.badge { 
    display:inline-block; font-size:12px; padding:10px 22px;
    border-radius:14px; font-weight:700; border: 2px solid #1A202C;
    box-shadow: 4px 4px 0px #1A202C; margin: 0 !important;
}
.badge-mcq       { background: #7DA8D1; }
.badge-fill      { background: #C1D0CF; }
.badge-short     { background: #9F7AEA; }

/* Cards - Enhanced Layered Geometry */
.q-text { 
    font-size:28px; font-weight:700; color:#1A202C !important; line-height:1.4; 
    margin:40px 0; padding: 60px; 
    background: linear-gradient(135deg, #F8F9FA 0%, #F1F3F5 100%);
    border: 3px solid #1A202C; 
    box-shadow: 12px 12px 0px rgba(26, 32, 44, 0.1), 8px 8px 0px #1A202C;
    text-align: left; border-radius: 32px;
    transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
}
.q-text:hover { 
    transform: translateY(-10px) scale(1.005); 
    box-shadow: 20px 20px 0px rgba(26, 32, 44, 0.06), 12px 12px 0px #9F7AEA;
}

.exp-box { 
    background:#F8F9FA; border: 2px solid #1A202C;
    box-shadow: 6px 6px 0px rgba(26, 32, 44, 0.08); padding:40px;
    font-size:18px; color:#1A202C !important; line-height:1.7; 
    margin-top:35px; border-radius: 24px;
}

/* Interactive Elements */
.stButton button {
    background:#9F7AEA !important;
    color:#1A202C !important; border: 2px solid #1A202C !important; 
    border-radius:18px !important; font-weight:800 !important;
    font-size:18px !important; text-transform: uppercase !important;
    box-shadow: 6px 6px 0px #1A202C !important;
    padding: 18px 40px !important;
    display: block; width: 100% !important;
    transition: all 0.2s cubic-bezier(0.175, 0.885, 0.32, 1.275) !important;
}
.stButton button:hover { 
    background:#F8F9FA !important; transform: translate(-4px, -4px) !important;
    box-shadow: 10px 10px 0px #1A202C !important;
}
.stButton button:active {
    transform: translate(2px, 2px) !important;
    box-shadow: 0px 0px 0px #1A202C !important;
}

.stTextInput input, .stTextArea textarea, [data-baseweb="select"] {
    background:#F8F9FA !important; border: 2px solid #1A202C !important;
    border-radius:18px !important; color:#1A202C !important;
    box-shadow: 4px 4px 0px #1A202C !important; font-weight: 700 !important;
    padding: 18px 22px !important;
    transition: all 0.2s ease !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
    box-shadow: 6px 6px 0px #9F7AEA !important;
    border-color: #9F7AEA !important;
}
/* Placeholder visibility */
::placeholder { color: #4A5568 !important; opacity: 0.7 !important; }

/* Dropdown/Selectbox Content */
[data-baseweb="select"] > div { background: #F8F9FA !important; color: #1A202C !important; font-weight: 700 !important; }
[data-testid="stSelectbox"] label, [data-testid="stMultiSelect"] label { color: #1A202C !important; font-weight: 800 !important; }

/* Multiselect Tags */
[data-baseweb="tag"] { 
    background: #9F7AEA !important; 
    border: 2px solid #1A202C !important; 
    border-radius: 8px !important;
    color: #1A202C !important;
    font-weight: 800 !important;
}
[data-baseweb="tag"] span { color: #1A202C !important; }
[data-baseweb="tag"] [role="button"] { color: #1A202C !important; }
[data-baseweb="tag"] [role="button"]:hover { background: rgba(0,0,0,0.1) !important; }

/* Slider Styling */
[data-testid="stSlider"] [data-testid="stMarkdownContainer"] p { color: #1A202C !important; font-weight: 800 !important; }
[data-testid="stSlider"] > div > div > div > div { background-color: #9F7AEA !important; } /* Track */
[data-testid="stSlider"] [role="slider"] { 
    background-color: #F8F9FA !important; 
    border: 3px solid #1A202C !important; 
    box-shadow: 3px 3px 0px #1A202C !important;
}
[data-testid="stThumbValue"] { color: #1A202C !important; font-weight: 800 !important; background: #F8F9FA !important; border: 2px solid #1A202C !important; border-radius: 8px !important; }
[data-testid="stTickBarMin"], [data-testid="stTickBarMax"] { color: #4A5568 !important; font-weight: 700 !important; }

/* Metrics */
[data-testid="metric-container"] { 
    background:#F8F9FA; border: 2px solid #1A202C;
    border-radius:28px; padding:45px !important;
    box-shadow: 8px 8px 0px rgba(26, 32, 44, 0.05);
    text-align: center;
}
[data-testid="stMetricValue"] { font-family:'Outfit',sans-serif !important; font-weight:800 !important; color:#1A202C !important; font-size: 42px !important; }

/* Alerts */
.stSuccess, .stInfo, .stWarning { 
    background:#F8F9FA !important; border: 2px solid #1A202C !important; 
    color: #1A202C !important; border-radius: 20px !important; 
    box-shadow: 5px 5px 0px #9F7AEA; padding: 20px !important;
}
.stError { 
    background:#F8F9FA !important; border: 2px solid #1A202C !important; 
    color: #1A202C !important; border-radius: 20px !important; 
    box-shadow: 5px 5px 0px #FF6B6B; padding: 20px !important;
}

hr { border-top: 3px solid #1A202C !important; opacity: 0.1 !important; margin: 60px 0 !important; }

/* File Uploader & Tabs Visibility Fix */
[data-testid="stFileUploader"] section { 
    background: #F8F9FA !important; 
    border: 3px dashed #1A202C !important; 
    border-radius: 24px !important; 
    padding: 30px !important; 
    transition: all 0.2s ease !important;
}
[data-testid="stFileUploader"] section:hover { border-color: #9F7AEA !important; background: #F1F3F5 !important; }
[data-testid="stFileUploader"] [data-testid="stMarkdownContainer"] p { color: #1A202C !important; font-weight: 700 !important; font-size: 16px !important; }
[data-testid="stFileUploader"] small { color: #4A5568 !important; font-weight: 600 !important; font-size: 12px !important; }
[data-testid="stFileUploader"] button { 
    background: #F8F9FA !important; 
    border: 2px solid #1A202C !important; 
    color: #1A202C !important; 
    border-radius: 12px !important;
    font-weight: 800 !important;
    box-shadow: 3px 3px 0px #1A202C !important;
}

/* Tabs Contrast */
[data-baseweb="tab-list"] { gap: 20px !important; }
[data-baseweb="tab"] { 
    background: transparent !important; 
    border: none !important; 
    color: #4A5568 !important; 
    font-weight: 800 !important; 
    font-size: 15px !important;
    padding: 10px 0 !important;
}
[data-baseweb="tab"][aria-selected="true"] { color: #1A202C !important; border-bottom: 4px solid #9F7AEA !important; }
[data-baseweb="tab-highlight"] { display: none !important; }

</style>
""", unsafe_allow_html=True)

# ── Sidebar ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('''
        <div class="sidebar-header">
            <div class="piq-logo">PrepIQ</div>
        </div>
    ''', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)


    # API Settings
    st.markdown('<div class="section-label">API Settings</div>', unsafe_allow_html=True)
    api_options = ["Google Gemini", "OpenAI", "Anthropic", "Groq"]
    saved_provider = get_setting("last_api_provider", "Google Gemini")
    try: saved_idx = api_options.index(saved_provider)
    except: saved_idx = 0

    api_provider = st.selectbox("API Provider", options=api_options, index=saved_idx, label_visibility="collapsed")
    if api_provider != saved_provider: set_setting("last_api_provider", api_provider)
    st.session_state["api_provider"] = api_provider

    saved_key = get_setting(f"api_key_{api_provider.lower()}", "")
    api_key = st.text_input("API Key", type="password", value=saved_key, label_visibility="collapsed")
    if api_key != saved_key: set_setting(f"api_key_{api_provider.lower()}", api_key)
    st.session_state["api_key"] = api_key

    if not api_key: st.info(f"🔑 Enter your {api_provider} API key")
    else: st.success(f"{api_provider} key saved ✓")

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-label">Navigation</div>', unsafe_allow_html=True)

    if "page" not in st.session_state: st.session_state["page"] = "generate"
    if st.button("📝  Generate Questions", width="stretch"): st.session_state["page"] = "generate"; st.rerun()
    if st.button("🎯  Practice", width="stretch"): st.session_state["page"] = "practice"; st.rerun()
    if st.button("🔁  Spaced Repetition", width="stretch"): st.session_state["page"] = "review"; st.rerun()
    if st.button("📊  Progress Charts", width="stretch"): st.session_state["page"] = "progress"; st.rerun()
    if st.button("📋  History", width="stretch"): st.session_state["page"] = "history"; st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-label">Mastery Snapshot</div>', unsafe_allow_html=True)
    try:
        stats = get_stats()
        st.markdown(f"""
        <div style="background:#F8F9FA; border:2px solid #1A202C; border-radius:20px; padding:20px; box-shadow: 4px 4px 0px #1A202C;">
          <div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:10px;"><span style="color:#4A5568;">Total Depth</span><span style="font-weight:800;color:#1A202C;">{stats['sessions']} Sessions</span></div>
          <div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:10px;"><span style="color:#4A5568;">Mastery Level</span><span style="font-weight:800;color:#9F7AEA;">{stats['avg_score']}%</span></div>
          <div style="display:flex;justify-content:space-between;font-size:13px;"><span style="color:#4A5568;">Review Debt</span><span style="color:#FF6B6B;font-weight:800;">{stats['due_reviews']} Due</span></div>
        </div>
        """, unsafe_allow_html=True)
    except: st.caption("Start learning to see stats.")

    # 💡 Mastery Tips (Additive Enhancement)
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-label">Mastery Tip</div>', unsafe_allow_html=True)
    tips = [
        "**The Feynman Technique**: Explain a concept as if you were teaching it to a child.",
        "**Active Recall**: Test yourself BEFORE you feel ready. It's the struggle that builds the memory.",
        "**Spaced Repetition**: Reviewing a concept just as you're about to forget it is 10x more effective.",
        "**Interleaving**: Study two related topics together to help your brain see the differences."
    ]
    import random
    daily_tip = tips[hash(datetime.now().strftime("%Y-%m-%d")) % len(tips)]
    st.markdown(f"""
    <div style="background:#FFFFFF; border:2px solid #1A202C; border-radius:18px; padding:15px; font-size:12px; color:#1A202C; line-height:1.4;">
        💡 {daily_tip}
    </div>
    """, unsafe_allow_html=True)

# ── Main content area ────────────────────────────────────────────────────────
from pages_modules import generate, practice, review, progress, history
page = st.session_state.get("page", "generate")
if   page == "generate": generate.show()
elif page == "practice": practice.show()
elif page == "review":   review.show()
elif page == "progress": progress.show()
elif page == "history":  history.show()