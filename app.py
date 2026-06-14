import streamlit as st
import sys
import os
import time

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from src.nudge_graph import app as nudge_agent_app

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="SBI Nudge",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Global styles ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

/* ── Hide all Streamlit chrome ── */
#MainMenu, footer, header,
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
[data-testid="collapsedControl"],
[data-testid="stSidebarNav"] { display:none !important; }

.block-container { padding:0 !important; max-width:100% !important; }
.stApp { background:#F1F4F9; font-family:'Inter',sans-serif; }
[data-testid="stAlert"] { display:none !important; }

/* ── Top nav ── */
.top-nav {
    height:64px; background:#002D72;
    display:flex; align-items:center; justify-content:space-between;
    padding:0 36px; position:sticky; top:0; z-index:999;
}
.nav-brand { display:flex; align-items:center; gap:14px; }
.nav-logo {
    width:36px; height:36px; background:white;
    border-radius:8px; display:flex; align-items:center; justify-content:center;
}
.nav-logo-inner { width:20px; height:20px; background:#002D72; border-radius:3px; }
.nav-title { font-size:16px; font-weight:700; color:white; letter-spacing:0.02em; }
.nav-sub { font-size:11px; color:rgba(255,255,255,0.5); letter-spacing:0.04em; text-transform:uppercase; margin-top:1px; }
.live-badge {
    background:rgba(22,163,74,0.18); border:1px solid rgba(22,163,74,0.4);
    color:#4ade80; font-size:10px; font-weight:700;
    letter-spacing:0.1em; padding:5px 12px; border-radius:999px;
}

/* ── Panel ── */
.panel { background:white; border-radius:14px; border:1px solid #E5EAF2; overflow:hidden; margin-bottom:16px; }
.panel-header {
    padding:14px 20px; border-bottom:1px solid #F0F3F8;
    font-size:10px; font-weight:700; letter-spacing:0.09em;
    color:#94A3B8; text-transform:uppercase;
}

/* ── Customer cards ── */
.customer-list { padding:10px; display:flex; flex-direction:column; gap:6px; }
.cust-card {
    padding:13px 15px; border-radius:10px;
    border:1.5px solid #E5EAF2; background:white;
    pointer-events:none;
}
.cust-card.selected { border-color:#002D72; background:#EEF2FF; }
.cust-name { font-size:13px; font-weight:600; color:#0F172A; margin-bottom:2px; }
.cust-segment { font-size:11px; color:#64748B; }
.cust-account { font-size:11px; color:#94A3B8; margin-top:5px; font-family:monospace; letter-spacing:0.04em; }

/* ── Customer select buttons (styled as cards via st.button) ── */
div[data-testid="stButton"].cust-btn > button {
    width:100%; text-align:left; padding:13px 15px;
    border-radius:10px; border:1.5px solid #E5EAF2;
    background:white; color:#0F172A;
    font-size:13px; font-weight:500;
    box-shadow:none; transition:all 0.15s;
    height:auto; white-space:normal; line-height:1.5;
}
div[data-testid="stButton"].cust-btn > button:hover {
    border-color:#002D72; background:#F7F9FF;
}

/* ── Profile ── */
.profile-section { padding:18px 20px; }
.profile-name { font-size:19px; font-weight:700; color:#0F172A; margin-bottom:4px; }
.profile-pill {
    display:inline-block; background:#EEF2FF; color:#3730A3;
    font-size:10px; font-weight:600; padding:3px 10px;
    border-radius:999px; letter-spacing:0.06em; margin-bottom:16px;
}
.metric-grid { display:grid; grid-template-columns:1fr 1fr; gap:10px; }
.metric-item { background:#F8FAFC; border-radius:8px; padding:11px 13px; border:1px solid #F0F3F8; }
.metric-lbl { font-size:9px; font-weight:700; color:#94A3B8; letter-spacing:0.09em; text-transform:uppercase; margin-bottom:3px; }
.metric-val { font-size:13px; font-weight:600; color:#0F172A; }

/* ── Pipeline steps ── */
.pipeline-wrap { padding:14px 18px; display:flex; flex-direction:column; gap:10px; }
.pipeline-step {
    display:flex; align-items:center; gap:14px;
    padding:15px 17px; border-radius:10px;
    border:1px solid #E5EAF2; background:white;
}
.pipeline-step.idle  { border-left:4px solid #CBD5E1; opacity:0.6; }
.pipeline-step.running { border-left:4px solid #002D72; background:#F7F9FF; }
.pipeline-step.done  { border-left:4px solid #16A34A; background:#F0FDF4; }
.step-num {
    width:28px; height:28px; border-radius:50%;
    display:flex; align-items:center; justify-content:center;
    font-size:11px; font-weight:700; flex-shrink:0;
}
.idle  .step-num { background:#F1F5F9; color:#94A3B8; }
.running .step-num { background:#002D72; color:white; }
.done  .step-num { background:#16A34A; color:white; }
.step-body { flex:1; }
.step-title { font-size:13px; font-weight:600; color:#0F172A; margin-bottom:2px; }
.step-desc  { font-size:11px; color:#64748B; }
.step-badge { font-size:9px; font-weight:700; letter-spacing:0.07em; padding:3px 9px; border-radius:999px; }
.idle  .step-badge { color:#94A3B8; background:#F1F5F9; }
.running .step-badge { color:#002D72; background:#DBEAFE; }
.done  .step-badge { color:#15803D; background:#DCFCE7; }

/* ── Generate button ── */
.gen-wrap { padding:14px 18px 18px; border-top:1px solid #F0F3F8; }
div[data-testid="stButton"].gen-btn > button {
    width:100%; height:48px;
    background:#002D72 !important; color:white !important;
    border:none !important; border-radius:10px !important;
    font-size:13px !important; font-weight:600 !important;
    letter-spacing:0.03em !important;
    box-shadow:0 2px 8px rgba(0,45,114,0.25) !important;
    transition:background 0.15s !important;
}
div[data-testid="stButton"].gen-btn > button:hover { background:#003a91 !important; }

/* ── Phone ── */
.phone-wrap { display:flex; flex-direction:column; align-items:center; padding:20px 16px; }
.phone-frame {
    width:270px; height:560px; background:#0F172A;
    border-radius:40px; padding:9px;
    box-shadow:0 28px 56px rgba(0,0,0,0.22), 0 0 0 1px rgba(255,255,255,0.07);
}
.phone-screen { width:100%; height:100%; background:#1C1C1E; border-radius:32px; overflow:hidden; display:flex; flex-direction:column; }
.phone-notch { height:26px; background:#0F172A; display:flex; align-items:center; justify-content:center; }
.phone-notch-pill { width:64px; height:9px; background:#1a1a1a; border-radius:999px; border:1px solid #2a2a2a; }
.phone-status { padding:5px 15px; display:flex; justify-content:space-between; align-items:center; }
.phone-time { font-size:13px; font-weight:600; color:white; }
.phone-sig { display:flex; gap:2px; align-items:flex-end; }
.sig-bar { width:3px; background:white; border-radius:1px; }
.phone-batt { width:17px; height:9px; border:1.5px solid white; border-radius:2px; position:relative; margin-left:4px; }
.phone-batt::after { content:''; position:absolute; right:-3px; top:1.5px; width:2px; height:4px; background:white; border-radius:0 1px 1px 0; }
.batt-fill { width:68%; height:100%; background:white; border-radius:1px; }
.phone-body { flex:1; padding:8px 11px; overflow:hidden; }
.phone-empty { display:flex; flex-direction:column; align-items:center; justify-content:center; height:100%; gap:10px; }
.phone-empty-dot { width:38px; height:38px; border-radius:10px; background:rgba(255,255,255,0.05); border:1px solid rgba(255,255,255,0.09); }
.phone-empty-txt { font-size:11px; color:rgba(255,255,255,0.22); text-align:center; line-height:1.55; max-width:150px; }
.notif-card { background:rgba(255,255,255,0.08); border-radius:14px; padding:13px; border:1px solid rgba(255,255,255,0.07); margin-top:6px; }
.notif-hdr { display:flex; align-items:center; gap:8px; margin-bottom:9px; }
.notif-icon { width:28px; height:28px; background:#002D72; border-radius:7px; display:flex; align-items:center; justify-content:center; font-size:10px; font-weight:800; color:white; flex-shrink:0; }
.notif-app { font-size:11px; font-weight:700; color:rgba(255,255,255,0.88); letter-spacing:0.04em; }
.notif-when { font-size:9px; color:rgba(255,255,255,0.3); margin-top:1px; }
.notif-title { font-size:12px; font-weight:700; color:white; margin-bottom:5px; }
.notif-body { font-size:11px; color:rgba(255,255,255,0.62); line-height:1.55; }
.notif-div { height:1px; background:rgba(255,255,255,0.07); margin:9px 0; }
.notif-acts { display:flex; gap:5px; }
.notif-act { flex:1; text-align:center; font-size:10px; font-weight:600; padding:6px 0; background:rgba(255,255,255,0.05); border-radius:7px; }
.notif-act.p { color:#60A5FA; }
.notif-act.s { color:rgba(255,255,255,0.3); }
.preview-lbl { font-size:10px; font-weight:600; color:#94A3B8; letter-spacing:0.08em; text-transform:uppercase; text-align:center; margin-top:12px; }
</style>
""", unsafe_allow_html=True)

# ── Data ───────────────────────────────────────────────────────────────────────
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
    ("01", "Profile Extractor",   "Fetches account and behavioural signals"),
    ("02", "Vector Matcher",      "Ranks products by similarity score"),
    ("03", "Message Synthesiser", "Generates personalised nudge via LLM"),
]

# ── Session state ──────────────────────────────────────────────────────────────
for k, v in [("selected", "Aarav Sharma"), ("nudge", None), ("pipeline_done", False), ("pipeline_step", -1)]:
    if k not in st.session_state:
        st.session_state[k] = v

# ── Top nav ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="top-nav">
  <div class="nav-brand">
    <div class="nav-logo"><div class="nav-logo-inner"></div></div>
    <div>
      <div class="nav-title">SBI Nudge</div>
      <div class="nav-sub">Hyper-Personalisation Engine</div>
    </div>
  </div>
  <div class="live-badge">LIVE</div>
</div>
""", unsafe_allow_html=True)

meta = CUSTOMERS[st.session_state.selected]

# ── Layout ─────────────────────────────────────────────────────────────────────
col_left, col_mid, col_right = st.columns([1, 1.7, 1.2], gap="small")

# ────────────────────────────────────────────────────────────────────────────────
# LEFT COLUMN
# ────────────────────────────────────────────────────────────────────────────────
with col_left:
    # Customer selector using radio styled as cards
    st.markdown('<div class="panel"><div class="panel-header">Customers</div>', unsafe_allow_html=True)

    for cname, cdata in CUSTOMERS.items():
        sel = "selected" if st.session_state.selected == cname else ""
        st.markdown(f"""
        <div class="cust-card {sel}">
          <div class="cust-name">{cdata['name']}</div>
          <div class="cust-segment">{cdata['segment']}</div>
          <div class="cust-account">{cdata['account']}</div>
        </div>
        """, unsafe_allow_html=True)
        # Thin visible button below each card — hidden label, full width
        if st.button(f"Select {cdata['name']}", key=f"sel_{cname}", use_container_width=True):
            if st.session_state.selected != cname:
                st.session_state.selected = cname
                st.session_state.nudge = None
                st.session_state.pipeline_done = False
                st.session_state.pipeline_step = -1
            st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)

    # Profile card
    st.markdown(f"""
    <div class="panel">
      <div class="panel-header">Profile</div>
      <div class="profile-section">
        <div class="profile-name">{meta['name']}</div>
        <div class="profile-pill">{meta['segment'].upper()}</div>
        <div class="metric-grid">
          <div class="metric-item">
            <div class="metric-lbl">Account</div>
            <div class="metric-val" style="font-family:monospace;">{meta['account']}</div>
          </div>
          <div class="metric-item">
            <div class="metric-lbl">Affinity</div>
            <div class="metric-val">{meta['affinity']}</div>
          </div>
          <div class="metric-item" style="grid-column:1/-1;">
            <div class="metric-lbl">Target Product</div>
            <div class="metric-val">{meta['target_product']}</div>
          </div>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

# ────────────────────────────────────────────────────────────────────────────────
# MIDDLE COLUMN — Pipeline
# ────────────────────────────────────────────────────────────────────────────────
with col_mid:
    st.markdown('<div class="panel"><div class="panel-header">Agent Pipeline</div>', unsafe_allow_html=True)

    step = st.session_state.pipeline_step
    done = st.session_state.pipeline_done

    html = '<div class="pipeline-wrap">'
    for i, (num, title, desc) in enumerate(PIPELINE_NODES):
        if done or i < step:
            css, badge = "done",    "COMPLETE"
        elif i == step:
            css, badge = "running", "RUNNING"
        else:
            css, badge = "idle",    "IDLE"
        html += f"""
        <div class="pipeline-step {css}">
          <div class="step-num">{num}</div>
          <div class="step-body">
            <div class="step-title">{title}</div>
            <div class="step-desc">{desc}</div>
          </div>
          <div class="step-badge">{badge}</div>
        </div>"""
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)

    st.markdown('<div class="gen-wrap">', unsafe_allow_html=True)
    generate = st.button("Generate Personalised Nudge", key="run_pipeline", use_container_width=True)
    st.markdown('</div></div>', unsafe_allow_html=True)

# ────────────────────────────────────────────────────────────────────────────────
# RIGHT COLUMN — Phone preview
# ────────────────────────────────────────────────────────────────────────────────
with col_right:
    st.markdown('<div class="panel"><div class="panel-header">Notification Preview</div>', unsafe_allow_html=True)

    nudge_text = st.session_state.nudge

    if nudge_text:
        body_html = f"""
        <div class="notif-card">
          <div class="notif-hdr">
            <div class="notif-icon">SBI</div>
            <div>
              <div class="notif-app">SBI Nudge</div>
              <div class="notif-when">Just now</div>
            </div>
          </div>
          <div class="notif-title">Personalised Recommendation</div>
          <div class="notif-body">{nudge_text}</div>
          <div class="notif-div"></div>
          <div class="notif-acts">
            <div class="notif-act p">View Offer</div>
            <div class="notif-act s">Dismiss</div>
          </div>
        </div>"""
    else:
        body_html = """
        <div class="phone-empty">
          <div class="phone-empty-dot"></div>
          <div class="phone-empty-txt">Run the pipeline to preview the personalised notification</div>
        </div>"""

    st.markdown(f"""
    <div class="phone-wrap">
      <div class="phone-frame">
        <div class="phone-screen">
          <div class="phone-notch"><div class="phone-notch-pill"></div></div>
          <div class="phone-status">
            <div class="phone-time">9:41</div>
            <div style="display:flex;align-items:center;gap:4px;">
              <div class="phone-sig">
                <div class="sig-bar" style="height:4px;"></div>
                <div class="sig-bar" style="height:7px;"></div>
                <div class="sig-bar" style="height:10px;"></div>
                <div class="sig-bar" style="height:12px;opacity:0.35;"></div>
              </div>
              <div class="phone-batt"><div class="batt-fill"></div></div>
            </div>
          </div>
          <div class="phone-body">{body_html}</div>
        </div>
      </div>
      <div class="preview-lbl">{meta['name']} · {meta['segment']}</div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ────────────────────────────────────────────────────────────────────────────────
# Pipeline execution logic (outside columns so generate is always in scope)
# ────────────────────────────────────────────────────────────────────────────────
if generate:
    st.session_state.pipeline_step = 0
    st.session_state.pipeline_done = False
    st.session_state.nudge = None
    st.rerun()

if 0 <= st.session_state.pipeline_step <= 2 and not st.session_state.pipeline_done:
    time.sleep(0.75)
    if st.session_state.pipeline_step < 2:
        st.session_state.pipeline_step += 1
        st.rerun()
    else:
        output = nudge_agent_app.invoke({"user_id": meta["id"]})
        nudge = output.get("generated_nudge", "We have a tailored offer for you.").strip('"')
        st.session_state.nudge = nudge
        st.session_state.pipeline_done = True
        st.session_state.pipeline_step = -1
        st.rerun()