import streamlit as st
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from src.nudge_graph import app as nudge_agent_app

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="SBI Nudge – Personalisation Engine",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Design tokens & global styles ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

/* ── Reset & base ── */
*, *::before, *::after { box-sizing: border-box; margin: 0; }
html, body, .stApp {
    font-family: 'Inter', sans-serif;
    background: #F5F6FA;
    color: #1A2340;
}
.block-container { padding: 2rem 2.5rem 3rem !important; }

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: #002D72 !important;
    border-right: none !important;
}
section[data-testid="stSidebar"] [role="option"],
section[data-testid="stSidebar"] [data-baseweb="select"] {
    color: #000000 !important;
}
section[data-testid="stSidebar"] .stSelectbox label { color: #8EB8E5 !important; font-size: 11px; font-weight: 600; letter-spacing: .08em; text-transform: uppercase; }
section[data-testid="stSidebar"] select,
section[data-testid="stSidebar"] [data-baseweb="select"] { background: #003A8C !important; border: 1px solid #1255A8 !important; color: #fff !important; border-radius: 8px !important; }

/* ── Sidebar brand mark ── */
.sb-brand {
    padding: 28px 20px 24px;
    border-bottom: 1px solid #1255A8;
    margin-bottom: 20px;
}
.sb-brand-logo { font-size: 20px; font-weight: 700; color: #fff !important; letter-spacing: -.01em; }
.sb-brand-logo span { color: #5BC2F5 !important; }
.sb-brand-sub { font-size: 10px; color: #8EB8E5 !important; text-transform: uppercase; letter-spacing: .12em; margin-top: 4px; }

/* ── Top bar ── */
.top-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #002D72;
    border-radius: 12px;
    padding: 18px 28px;
    margin-bottom: 28px;
}
.top-bar-title { font-size: 17px; font-weight: 700; color: #fff; }
.top-bar-sub { font-size: 12px; color: #8EB8E5; margin-top: 3px; }
.top-bar-badge {
    background: rgba(91, 194, 245, .15);
    color: #5BC2F5;
    font-size: 11px; font-weight: 600;
    padding: 5px 14px; border-radius: 20px;
    border: 1px solid rgba(91, 194, 245, .3);
}

/* ── Cards ── */
.card {
    background: #fff;
    border: 1px solid #E2E8F4;
    border-radius: 12px;
    padding: 24px;
    margin-bottom: 20px;
}
.card-title {
    font-size: 11px; font-weight: 700;
    color: #637592; letter-spacing: .09em; text-transform: uppercase;
    margin-bottom: 18px;
    display: flex; align-items: center; gap: 8px;
}

/* ── Profile rows ── */
.profile-row {
    display: flex; justify-content: space-between; align-items: center;
    padding: 11px 0;
    border-bottom: 1px solid #F0F3FA;
    font-size: 13px;
}
.profile-row:last-child { border-bottom: none; }
.profile-label { color: #637592; }
.profile-value { font-weight: 600; color: #1A2340; }
.profile-value.accent { color: #002D72; }

/* ── Affinity badge ── */
.affinity-pill {
    display: inline-flex; align-items: center; gap: 6px;
    background: #EBF5FF; color: #0066CC;
    font-size: 12px; font-weight: 700;
    padding: 4px 12px; border-radius: 20px;
    border: 1px solid #B3D6F5;
}

/* ── Pipeline nodes ── */
.pipeline-node {
    display: flex; align-items: center; gap: 16px;
    background: #F8FAFD; border: 1px solid #E2E8F4;
    border-radius: 10px; padding: 14px 18px;
    margin-bottom: 10px; transition: all .2s;
}
.pipeline-node.running { background: #EBF5FF; border-color: #5BC2F5; }
.pipeline-node.done    { background: #F0FDF8; border-color: #34D399; }
.pipeline-node.idle    { opacity: .65; }

.node-icon {
    width: 36px; height: 36px; border-radius: 8px;
    display: flex; align-items: center; justify-content: center;
    font-size: 16px; flex-shrink: 0;
    background: #EEF2FF;
}
.pipeline-node.running .node-icon { background: #DBEAFE; }
.pipeline-node.done    .node-icon { background: #D1FAE5; }

.node-meta { flex: 1; }
.node-name { font-size: 13px; font-weight: 600; color: #1A2340; }
.node-desc { font-size: 11px; color: #637592; margin-top: 2px; }

.node-status {
    font-size: 10px; font-weight: 700;
    padding: 4px 10px; border-radius: 20px;
    text-transform: uppercase; letter-spacing: .05em;
}
.status-idle    { background: #F1F5F9; color: #94A3B8; }
.status-running { background: #DBEAFE; color: #2563EB; }
.status-done    { background: #D1FAE5; color: #059669; }

/* ── CTA button override ── */
.stButton > button {
    background: #002D72 !important;
    color: #fff !important;
    border: none !important;
    border-radius: 8px !important;
    font-size: 14px !important; font-weight: 600 !important;
    padding: 14px 20px !important;
    width: 100% !important;
    letter-spacing: .01em;
    transition: background .15s !important;
}
.stButton > button:hover { background: #003A8C !important; }

/* ── Phone shell ── */
.phone-outer {
    background: #1A2340;
    width: 340px; height: 680px;
    border-radius: 46px;
    padding: 12px;
    margin: 0 auto;
    box-shadow: 0 32px 64px rgba(0,0,0,.18);
    position: relative;
}
.phone-notch {
    width: 100px; height: 26px;
    background: #1A2340;
    border-radius: 0 0 18px 18px;
    margin: 0 auto;
    position: absolute; top: 12px; left: 50%; transform: translateX(-50%);
    z-index: 10;
}
.phone-screen {
    background: #F5F6FA;
    width: 100%; height: 100%;
    border-radius: 36px; overflow: hidden;
    display: flex; flex-direction: column;
}
.phone-status {
    height: 44px; background: #002D72;
    padding: 0 22px;
    display: flex; align-items: center; justify-content: space-between;
    font-size: 11px; font-weight: 600; color: #fff;
    flex-shrink: 0;
}
.phone-content { flex: 1; padding: 16px; overflow: hidden; }

/* ── Nudge notification card ── */
.nudge-card {
    background: #fff;
    border-radius: 14px;
    padding: 18px;
    box-shadow: 0 4px 20px rgba(0, 45, 114, .10);
    margin-top: 12px;
}
.nudge-header {
    display: flex; align-items: center; gap: 10px; margin-bottom: 12px;
}
.nudge-logo {
    width: 32px; height: 32px; border-radius: 8px;
    background: #002D72;
    display: flex; align-items: center; justify-content: center;
    font-size: 14px;
}
.nudge-app-name { font-size: 12px; font-weight: 700; color: #002D72; }
.nudge-time     { font-size: 10px; color: #94A3B8; margin-top: 1px; }
.nudge-msg      { font-size: 13px; color: #1A2340; line-height: 1.55; }
.nudge-cta {
    margin-top: 14px; padding-top: 14px;
    border-top: 1px solid #F0F3FA;
    display: flex; gap: 10px;
}
.btn-primary-sm {
    background: #002D72; color: #fff;
    font-size: 11px; font-weight: 600;
    padding: 7px 14px; border-radius: 6px;
}
.btn-ghost-sm {
    background: #F5F6FA; color: #637592;
    font-size: 11px; font-weight: 600;
    padding: 7px 14px; border-radius: 6px;
}

.phone-empty {
    display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    height: 100%; color: #94A3B8; font-size: 13px; text-align: center;
    gap: 10px;
}
.phone-empty-icon { font-size: 32px; opacity: .35; }

/* ── Divider label ── */
.section-label {
    font-size: 11px; font-weight: 700; color: #637592;
    text-transform: uppercase; letter-spacing: .09em;
    margin-bottom: 14px;
    display: flex; align-items: center; gap: 8px;
}
.section-label::after {
    content: ''; flex: 1;
    height: 1px; background: #E2E8F4;
}
</style>
""", unsafe_allow_html=True)


# ── Data ──────────────────────────────────────────────────────────────────────
CUSTOMERS = {
    "Aarav Sharma": {
        "id": 101, "name": "Aarav Sharma",
        "segment": "Retail – Student",
        "account": "XXXX 4821",
        "affinity": "3 / 10",
        "target_product": "Amrit Kalash FD",
    },
    "Priya Nair": {
        "id": 102, "name": "Priya Nair",
        "segment": "HNI – Corporate",
        "account": "XXXX 7703",
        "affinity": "9 / 10",
        "target_product": "Nudge Wealth",
    },
    "Rohan Das": {
        "id": 103, "name": "Rohan Das",
        "segment": "Senior Citizen",
        "account": "XXXX 2295",
        "affinity": "2 / 10",
        "target_product": "Senior Citizen FD",
    },
}

PIPELINE_NODES = [
    ("1", "Profile Extractor",  "Fetches account & behavioural data"),
    ("2", "Vector Matcher",     "Ranks products by similarity score"),
    ("3", "Message Synthesiser", "Generates personalised nudge via LLM"),
]


# ── Sidebar ───────────────────────────────────────────────────────────────────
st.sidebar.markdown("""
<div class="sb-brand">
    <div class="sb-brand-logo">SBI <span>Nudge</span></div>
    <div class="sb-brand-sub">Personalisation Engine · Internal</div>
</div>
""", unsafe_allow_html=True)

selected_name = st.sidebar.selectbox(
    "Select customer profile",
    list(CUSTOMERS.keys()),
    label_visibility="visible",
)
meta = CUSTOMERS[selected_name]


# ── Top bar ───────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="top-bar">
    <div>
        <div class="top-bar-title">Hyper-Personalisation Dashboard</div>
        <div class="top-bar-sub">Generate contextual product nudges for active customers</div>
    </div>
    <div class="top-bar-badge">🟢 Engine Online</div>
</div>
""", unsafe_allow_html=True)


# ── Layout ────────────────────────────────────────────────────────────────────
left, right = st.columns([1.1, 1], gap="large")

with left:
    # Customer profile card
    st.markdown(f"""
    <div class="card">
        <div class="card-title">👤 Customer Profile</div>
        <div class="profile-row">
            <span class="profile-label">Name</span>
            <span class="profile-value">{meta["name"]}</span>
        </div>
        <div class="profile-row">
            <span class="profile-label">Account</span>
            <span class="profile-value">{meta["account"]}</span>
        </div>
        <div class="profile-row">
            <span class="profile-label">Segment</span>
            <span class="profile-value accent">{meta["segment"]}</span>
        </div>
        <div class="profile-row">
            <span class="profile-label">Target Product</span>
            <span class="profile-value">{meta["target_product"]}</span>
        </div>
        <div class="profile-row">
            <span class="profile-label">Product Affinity</span>
            <span class="affinity-pill">{meta["affinity"]}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Pipeline section
    st.markdown('<div class="section-label">Agent Pipeline</div>', unsafe_allow_html=True)

    node_slots = [st.empty() for _ in PIPELINE_NODES]

    def render_nodes(active_idx: int = -1, done_upto: int = -1):
        for i, (icon, name, desc) in enumerate(PIPELINE_NODES):
            if i < done_upto:
                css, status_cls, status_lbl = "done",    "status-done",    "Done"
            elif i == active_idx:
                css, status_cls, status_lbl = "running", "status-running", "Running…"
            else:
                css, status_cls, status_lbl = "idle",    "status-idle",    "Idle"

            node_slots[i].markdown(f"""
            <div class="pipeline-node {css}">
                <div class="node-icon">{icon}</div>
                <div class="node-meta">
                    <div class="node-name">{name}</div>
                    <div class="node-desc">{desc}</div>
                </div>
                <span class="node-status {status_cls}">{status_lbl}</span>
            </div>
            """, unsafe_allow_html=True)

    render_nodes()  # default: all idle

    st.write("")
    trigger = st.button("Run personalisation pipeline")


with right:
    phone_slot = st.empty()

    def render_phone(inner: str = ""):
        empty_state = """
        <div class="phone-empty">
            <div class="phone-empty-icon">📱</div>
            <div>Select a customer and run the pipeline<br>to preview the nudge.</div>
        </div>
        """ if not inner else inner

        phone_slot.markdown(f"""
        <div class="phone-outer">
            <div class="phone-notch"></div>
            <div class="phone-screen">
                <div class="phone-status">
                    <span>9:41 AM</span>
                    <span>📶 🔋</span>
                </div>
                <div class="phone-content">{empty_state}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    render_phone()


# ── Pipeline execution ────────────────────────────────────────────────────────
if trigger:
    import time

    for step in range(len(PIPELINE_NODES)):
        render_nodes(active_idx=step, done_upto=step)
        time.sleep(0.6)

    with st.spinner("Generating nudge…"):
        output = nudge_agent_app.invoke({"user_id": meta["id"]})
        nudge  = output.get("generated_nudge", "We have a great offer for you!").strip('"')

    render_nodes(active_idx=-1, done_upto=len(PIPELINE_NODES))

    render_phone(f"""
    <div class="nudge-card">
        <div class="nudge-header">
            <div class="nudge-logo">🏦</div>
            <div>
                <div class="nudge-app-name">SBI Nudge</div>
                <div class="nudge-time">Just now · Notification</div>
            </div>
        </div>
        <div class="nudge-msg">{nudge}</div>
        <div class="nudge-cta">
            <div class="btn-primary-sm">View Offer</div>
            <div class="btn-ghost-sm">Later</div>
        </div>
    </div>
    """)

    st.success("Nudge delivered to preview.")