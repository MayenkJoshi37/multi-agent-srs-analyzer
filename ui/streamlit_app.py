import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import tempfile

from tools.document_parser import parse_multiple_files
from tools.chunking import chunk_text
from crew.crew_setup import run_pipeline
from tools.pdf_generator import markdown_to_pdf
from tools.diagram_generator import generate_architecture_diagram

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="SRS Analyzer",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,500;1,9..40,300&display=swap');

    /* ── Global Reset & Base ── */
    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp {
        background-color: #0a0a0f;
        background-image:
            radial-gradient(ellipse 80% 60% at 20% -10%, rgba(99,102,241,0.18) 0%, transparent 60%),
            radial-gradient(ellipse 60% 50% at 80% 110%, rgba(16,185,129,0.12) 0%, transparent 55%);
    }

    /* ── Sidebar ── */
    [data-testid="stSidebar"] {
        background: rgba(15, 15, 25, 0.95) !important;
        border-right: 1px solid rgba(99,102,241,0.2) !important;
        backdrop-filter: blur(20px);
    }

    [data-testid="stSidebar"] .block-container {
        padding-top: 2rem;
    }

    /* ── Sidebar Labels & Headings ── */
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        font-family: 'Syne', sans-serif !important;
        color: #e2e8f0 !important;
        letter-spacing: -0.02em;
    }

    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] .stSelectbox label,
    [data-testid="stSidebar"] .stNumberInput label,
    [data-testid="stSidebar"] .stTextInput label {
        color: #94a3b8 !important;
        font-size: 11px !important;
        text-transform: uppercase !important;
        letter-spacing: 0.1em !important;
        font-weight: 500 !important;
    }

    /* Sidebar select / input boxes */
    [data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] > div,
    [data-testid="stSidebar"] .stTextInput input,
    [data-testid="stSidebar"] .stNumberInput input {
        background: rgba(255,255,255,0.05) !important;
        border: 1px solid rgba(99,102,241,0.25) !important;
        border-radius: 8px !important;
        color: #e2e8f0 !important;
        font-family: 'DM Sans', sans-serif !important;
    }

    [data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] > div:hover {
        border-color: rgba(99,102,241,0.6) !important;
    }

    /* Sidebar divider */
    [data-testid="stSidebar"] hr {
        border-color: rgba(99,102,241,0.2) !important;
        margin: 1.2rem 0 !important;
    }

    /* ── Main Content ── */
    .block-container {
        padding: 2.5rem 2.5rem 2rem !important;
        max-width: 1200px !important;
    }

    /* ── Hero Header ── */
    .hero-wrapper {
        margin-bottom: 2.5rem;
        padding-bottom: 2rem;
        border-bottom: 1px solid rgba(99,102,241,0.15);
    }

    .hero-eyebrow {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: rgba(99,102,241,0.12);
        border: 1px solid rgba(99,102,241,0.3);
        border-radius: 100px;
        padding: 4px 14px;
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: #818cf8;
        margin-bottom: 1.2rem;
    }

    .hero-eyebrow::before {
        content: '';
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: #10b981;
        box-shadow: 0 0 8px #10b981;
        animation: pulse-dot 2s ease-in-out infinite;
    }

    @keyframes pulse-dot {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.3; }
    }

    .hero-title {
        font-family: 'Syne', sans-serif;
        font-size: 42px;
        font-weight: 800;
        line-height: 1.1;
        letter-spacing: -0.03em;
        background: linear-gradient(135deg, #e2e8f0 0%, #818cf8 50%, #10b981 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin: 0 0 0.5rem 0;
    }

    .hero-sub {
        color: #94a3b8;
        font-size: 15px;
        font-weight: 300;
        line-height: 1.6;
        max-width: 560px;
    }

    /* ── Section Labels ── */
    .section-label {
        font-family: 'Syne', sans-serif;
        font-size: 11px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.15em;
        color: #7c8fa6;
        margin-bottom: 0.75rem;
    }

    /* ── Upload Zone ── */
    .upload-zone-wrapper {
        background: rgba(15,15,30,0.6);
        border: 1.5px dashed rgba(99,102,241,0.3);
        border-radius: 16px;
        padding: 0.5rem;
        transition: border-color 0.3s ease;
        margin-bottom: 1.5rem;
    }

    .upload-zone-wrapper:hover {
        border-color: rgba(99,102,241,0.6);
    }

    [data-testid="stFileUploader"] {
        background: transparent !important;
    }

    [data-testid="stFileUploader"] label {
        color: #94a3b8 !important;
        font-size: 13px !important;
    }

    [data-testid="stFileUploaderDropzone"] {
        background: transparent !important;
        border: none !important;
    }

    [data-testid="stFileUploaderDropzone"] p {
        color: #94a3b8 !important;
    }

    /* ── Pipeline Steps Container ── */
    .pipeline-card {
        background: rgba(15,15,30,0.7);
        border: 1px solid rgba(99,102,241,0.15);
        border-radius: 16px;
        padding: 1.25rem 1.5rem;
        backdrop-filter: blur(10px);
    }

    /* ── Step Items ── */
    .step-row {
        display: flex;
        align-items: center;
        gap: 14px;
        padding: 11px 12px;
        border-radius: 10px;
        margin-bottom: 4px;
        transition: background 0.2s ease;
    }

    .step-row.pending { background: transparent; }
    .step-row.active  { background: rgba(139,92,246,0.08); }
    .step-row.done    { background: rgba(20,184,166,0.06); }

    .step-icon {
        width: 32px;
        height: 32px;
        border-radius: 9px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 13px;
        flex-shrink: 0;
        font-weight: 700;
    }

    .step-icon.pending {
        background: rgba(148,163,184,0.08);
        color: #94a3b8;
        border: 1px solid rgba(148,163,184,0.18);
    }

    .step-icon.active {
        background: linear-gradient(135deg, rgba(139,92,246,0.35), rgba(99,102,241,0.25));
        color: #c4b5fd;
        border: 1px solid rgba(139,92,246,0.55);
        box-shadow: 0 0 16px rgba(139,92,246,0.4), inset 0 1px 0 rgba(255,255,255,0.1);
    }

    .step-icon.done {
        background: linear-gradient(135deg, rgba(20,184,166,0.25), rgba(16,185,129,0.18));
        color: #5eead4;
        border: 1px solid rgba(20,184,166,0.45);
        box-shadow: 0 0 10px rgba(20,184,166,0.2);
    }

    .step-label {
        font-size: 13px;
        font-weight: 400;
        flex: 1;
    }

    .step-label.pending { color: #94a3b8; }
    .step-label.active  { color: #ddd6fe; font-weight: 600; }
    .step-label.done    { color: #99f6e4; }

    .step-badge {
        font-size: 10px;
        padding: 3px 10px;
        border-radius: 100px;
        font-weight: 700;
        letter-spacing: 0.06em;
        text-transform: uppercase;
    }

    .step-badge.active {
        background: rgba(139,92,246,0.2);
        color: #c4b5fd;
        border: 1px solid rgba(139,92,246,0.45);
        animation: blink 1.4s ease-in-out infinite;
    }

    .step-badge.done {
        background: rgba(20,184,166,0.15);
        color: #5eead4;
        border: 1px solid rgba(20,184,166,0.35);
    }

    @keyframes blink {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.45; }
    }

    /* ── Output Card ── */
    .output-card {
        background: rgba(15,15,30,0.7);
        border: 1px solid rgba(16,185,129,0.2);
        border-radius: 16px;
        padding: 1.25rem 1.5rem;
        backdrop-filter: blur(10px);
        height: 100%;
    }

    /* ── Progress Bar ── */
    .stProgress > div > div {
        background: linear-gradient(90deg, #6366f1, #10b981) !important;
        border-radius: 100px !important;
    }

    .stProgress > div {
        background: rgba(255,255,255,0.06) !important;
        border-radius: 100px !important;
        height: 6px !important;
    }

    /* ── Run Button ── */
    .stButton > button {
        background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        height: 52px !important;
        width: 100% !important;
        font-family: 'Syne', sans-serif !important;
        font-weight: 700 !important;
        font-size: 14px !important;
        letter-spacing: 0.08em !important;
        text-transform: uppercase !important;
        box-shadow: 0 4px 24px rgba(99,102,241,0.35) !important;
        transition: all 0.2s ease !important;
        cursor: pointer !important;
    }

    .stButton > button:hover {
        box-shadow: 0 6px 32px rgba(99,102,241,0.55) !important;
        transform: translateY(-1px) !important;
    }

    .stButton > button:active {
        transform: translateY(0) !important;
    }

    /* ── Download Button ── */
    .stDownloadButton > button {
        background: linear-gradient(135deg, #059669 0%, #10b981 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        height: 48px !important;
        width: 100% !important;
        font-family: 'Syne', sans-serif !important;
        font-weight: 700 !important;
        font-size: 13px !important;
        letter-spacing: 0.08em !important;
        text-transform: uppercase !important;
        box-shadow: 0 4px 20px rgba(16,185,129,0.35) !important;
    }

    .stDownloadButton > button:hover {
        box-shadow: 0 6px 28px rgba(16,185,129,0.55) !important;
    }

    /* ── Code Preview ── */
    .stCode, [data-testid="stCode"] {
        background: rgba(10,10,20,0.8) !important;
        border: 1px solid rgba(99,102,241,0.15) !important;
        border-radius: 12px !important;
        font-size: 12px !important;
    }

    /* ── Tabs ── */
    .stTabs [data-baseweb="tab-list"] {
        background: transparent !important;
        gap: 4px !important;
        border-bottom: 1px solid rgba(255,255,255,0.06) !important;
    }

    .stTabs [data-baseweb="tab"] {
        background: transparent !important;
        color: #7c8fa6 !important;
        font-family: 'Syne', sans-serif !important;
        font-weight: 600 !important;
        font-size: 13px !important;
        letter-spacing: 0.05em !important;
        border-radius: 8px 8px 0 0 !important;
        padding: 8px 20px !important;
        transition: all 0.2s !important;
    }

    .stTabs [aria-selected="true"] {
        color: #e2e8f0 !important;
        background: rgba(99,102,241,0.1) !important;
        border-bottom: 2px solid #6366f1 !important;
    }

    /* ── Success / Error ── */
    .stAlert {
        border-radius: 12px !important;
        border: none !important;
    }

    /* ── Spinner ── */
    .stSpinner > div {
        border-top-color: #6366f1 !important;
    }

    /* ── Headings in main area ── */
    h1, h2, h3, h4 {
        font-family: 'Syne', sans-serif !important;
        color: #e2e8f0 !important;
        letter-spacing: -0.02em !important;
    }

    /* ── General text ── */
    p, li, span {
        color: #94a3b8;
    }

    /* ── Sidebar brand ── */
    .sidebar-brand {
        display: flex;
        align-items: center;
        gap: 10px;
        margin-bottom: 1.5rem;
    }

    .sidebar-brand-icon {
        width: 36px;
        height: 36px;
        border-radius: 10px;
        background: linear-gradient(135deg, #6366f1, #10b981);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 18px;
    }

    .sidebar-brand-name {
        font-family: 'Syne', sans-serif;
        font-weight: 800;
        font-size: 15px;
        color: #e2e8f0;
        letter-spacing: -0.01em;
    }

    .sidebar-brand-sub {
        font-size: 10px;
        color: #475569;
        letter-spacing: 0.05em;
        text-transform: uppercase;
    }

    /* Config badge */
    .config-section-title {
        font-family: 'Syne', sans-serif;
        font-size: 10px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.15em;
        color: #7c8fa6;
        padding: 0.4rem 0;
        margin-bottom: 0.6rem;
    }

    /* Stat chips */
    .stat-row {
        display: flex;
        gap: 8px;
        margin-top: 1rem;
        flex-wrap: wrap;
    }

    .stat-chip {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 8px;
        padding: 6px 12px;
        font-size: 11px;
        color: #94a3b8;
    }

    .stat-chip strong {
        color: #c8d5e8;
        font-weight: 600;
    }

</style>
""", unsafe_allow_html=True)


# ─────────────────────── SIDEBAR ───────────────────────
with st.sidebar:
    st.markdown("""
    <div class="sidebar-brand">
        <div class="sidebar-brand-icon">⚡</div>
        <div>
            <div class="sidebar-brand-name">SRS Analyzer</div>
            <div class="sidebar-brand-sub">Multi-Agent AI</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="config-section-title">Model Provider</div>', unsafe_allow_html=True)
    model_provider = st.selectbox("Model Provider", ["Ollama", "Groq"], label_visibility="collapsed")

    st.markdown("---")

    st.markdown('<div class="config-section-title">Company Profile</div>', unsafe_allow_html=True)

    company_size = st.selectbox("Company Size", ["small", "medium", "large"])
    team_size    = st.number_input("Team Size", 1, 50, 6)
    skill_level  = st.selectbox("Skill Level", ["beginner", "intermediate", "advanced"])
    cloud_pref   = st.selectbox("Cloud Provider", ["aws", "gcp", "azure", "none"])
    budget       = st.selectbox("Budget", ["low", "medium", "high"])
    deadline     = st.text_input("Deadline", placeholder="e.g. 6 months")
    devops       = st.selectbox("DevOps Maturity", ["none", "basic", "advanced"])


# ─────────────────────── HEADER ───────────────────────
st.markdown("""
<div class="hero-wrapper">
    <div class="hero-eyebrow">Multi-Agent AI System</div>
    <div class="hero-title">Software Requirement<br>Analysis</div>
    <div class="hero-sub">
        Upload your documents and let AI agents extract structured SRS,
        architecture decisions, and engineering recommendations — tailored
        to your team profile.
    </div>
    <div class="stat-row">
        <div class="stat-chip">⚙️ <strong>6</strong> AI Agents</div>
        <div class="stat-chip">📄 Multi-format docs</div>
        <div class="stat-chip">🏗️ Auto diagrams</div>
        <div class="stat-chip">📑 PDF export</div>
    </div>
</div>
""", unsafe_allow_html=True)


# ─────────────────────── LAYOUT ───────────────────────
left, right = st.columns([3, 2], gap="large")

with left:
    st.markdown('<div class="section-label">📁 Upload Documents</div>', unsafe_allow_html=True)
    st.markdown('<div class="upload-zone-wrapper">', unsafe_allow_html=True)
    uploaded_files = st.file_uploader(
        "Drop your SRS, BRD, or design docs here",
        accept_multiple_files=True,
        help="Supports PDF, DOCX, TXT, and more"
    )
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-label" style="margin-top:1.5rem;">⚡ Pipeline Progress</div>', unsafe_allow_html=True)
    st.markdown('<div class="pipeline-card">', unsafe_allow_html=True)
    steps_container = st.empty()
    # Default idle state
    steps_container.markdown("""
    <div class="step-row pending"><div class="step-icon pending">1</div><span class="step-label pending">Save uploaded files</span></div>
    <div class="step-row pending"><div class="step-icon pending">2</div><span class="step-label pending">Parse documents</span></div>
    <div class="step-row pending"><div class="step-icon pending">3</div><span class="step-label pending">Chunk content</span></div>
    <div class="step-row pending"><div class="step-icon pending">4</div><span class="step-label pending">Run AI agents</span></div>
    <div class="step-row pending"><div class="step-icon pending">5</div><span class="step-label pending">Generate report</span></div>
    <div class="step-row pending"><div class="step-icon pending">6</div><span class="step-label pending">Render PDF</span></div>
    """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    run_btn = st.button("⚡  Run Analysis", use_container_width=True)

with right:
    st.markdown('<div class="section-label">📊 Output</div>', unsafe_allow_html=True)
    st.markdown('<div class="output-card">', unsafe_allow_html=True)
    preview_box  = st.empty()
    download_box = st.empty()
    preview_box.markdown(
        "<p style='color:#64748b;font-size:13px;padding:1rem 0;'>Output will appear here after analysis runs.</p>",
        unsafe_allow_html=True
    )
    st.markdown('</div>', unsafe_allow_html=True)


# ─────────────────────── PROGRESS HELPER ───────────────────────
STEPS = [
    ("Save uploaded files",  "💾"),
    ("Parse documents",      "📄"),
    ("Chunk content",        "✂️"),
    ("Run AI agents",        "🤖"),
    ("Generate report",      "📝"),
    ("Render PDF",           "🖨️"),
]

def update_progress(step_container, progress_bar, step_index, progress_value):
    rows = ""
    for i, (label, icon) in enumerate(STEPS):
        if i < step_index:
            status = "done"
            icon_inner = "✓"
            badge = f'<span class="step-badge done">Done</span>'
        elif i == step_index:
            status = "active"
            icon_inner = icon
            badge = f'<span class="step-badge active">Running</span>'
        else:
            status = "pending"
            icon_inner = str(i + 1)
            badge = ""
        rows += f"""
        <div class="step-row {status}">
            <div class="step-icon {status}">{icon_inner}</div>
            <span class="step-label {status}">{label}</span>
            {badge}
        </div>"""

    step_container.markdown(rows, unsafe_allow_html=True)
    progress_bar.progress(progress_value)


# ─────────────────────── RUN ───────────────────────
if run_btn:
    if not uploaded_files:
        st.warning("⚠️  Please upload at least one document to continue.")
        st.stop()

    progress = st.progress(0)

    try:
        with st.spinner("Running AI pipeline (this may take 10–30 seconds)..."):

            temp_paths = []

            update_progress(steps_container, progress, 0, 10)
            for uploaded_file in uploaded_files:
                suffix = os.path.splitext(uploaded_file.name)[1]
                temp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
                temp.write(uploaded_file.read())
                temp.close()
                temp_paths.append(temp.name)

            update_progress(steps_container, progress, 1, 25)
            raw_text = parse_multiple_files(temp_paths)

            update_progress(steps_container, progress, 2, 40)
            chunks = chunk_text(raw_text)

            company_profile = {
                "company_size": company_size,
                "team_size": team_size,
                "developer_skill_level": skill_level,
                "cloud_preference": cloud_pref,
                "budget": budget,
                "project_deadline": deadline,
                "devops_capability": devops,
            }

            update_progress(steps_container, progress, 3, 60)
            provider = "ollama" if model_provider.lower() == "ollama" else "groq"

            result = run_pipeline(chunks, company_profile, model_provider=provider)

            report_text = result["report"]
            decision_json = result["decision"]

            update_progress(steps_container, progress, 4, 80)

            os.makedirs("outputs", exist_ok=True)
            with open("outputs/final_report.txt", "w", encoding="utf-8") as f:
                f.write(report_text)

            # PDF
            pdf_path = markdown_to_pdf(report_text)

            # Diagram (dynamic)
            arch_path = generate_architecture_diagram(decision_json)

            update_progress(steps_container, progress, 5, 100)
            
        st.success("✅  Analysis complete — your report is ready.")

        st.image(arch_path, use_container_width=True)

        # ── Preview ──
        preview_box.markdown("#### Preview")
        preview_box.code(report_text[:1500], language="markdown")

        # ── Download ──
        with open(pdf_path, "rb") as pdf_file:
            download_box.download_button(
                label="⬇️  Download PDF Report",
                data=pdf_file,
                file_name="software_report.pdf",
                mime="application/pdf"
            )

        # ── Diagrams ──
        st.markdown("---")
        st.markdown("### 🏗️ Generated System Architecture")

    except Exception as e:
        progress.empty()
        st.error(f"❌  Pipeline error: {e}")

    finally:
        for p in locals().get("temp_paths", []):
            try:
                os.unlink(p)
            except Exception:
                pass