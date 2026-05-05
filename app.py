import streamlit as st
import pandas as pd
import json
import tempfile
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "modules"))

from ingestion import ingest_document
from extraction import extract_entities
from risk_mapper import map_risks
from scorer import score_risk
from benchmarker import benchmark_entity
from llm_insights import generate_advisory
from similarity import find_similar_suppliers

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Supply Chain Risk Analyzer",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────
# GLOBAL CSS — refined corporate aesthetic
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@300;400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'IBM Plex Sans', sans-serif;
}

/* Hide default Streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 2rem 2.5rem 4rem 2.5rem; max-width: 1400px; }

/* ── Top header bar ── */
.app-header {
    border-bottom: 1px solid #e2e2e2;
    padding-bottom: 1.2rem;
    margin-bottom: 2rem;
}
.app-header h1 {
    font-size: 1.25rem;
    font-weight: 600;
    letter-spacing: 0.04em;
    color: #0f1923;
    margin: 0;
    text-transform: uppercase;
}
.app-header p {
    font-size: 0.8rem;
    color: #6b7280;
    margin: 0.2rem 0 0 0;
    letter-spacing: 0.02em;
}
.marsh-tag {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.68rem;
    color: #9ca3af;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}

/* ── Section labels ── */
.section-label {
    font-size: 0.68rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #6b7280;
    margin-bottom: 0.75rem;
    padding-bottom: 0.4rem;
    border-bottom: 1px solid #f0f0f0;
}

/* ── Card containers ── */
.card {
    background: #ffffff;
    border: 1px solid #e8e8e8;
    border-radius: 4px;
    padding: 1.4rem 1.6rem;
    margin-bottom: 1rem;
}
.card-dark {
    background: #0f1923;
    border: 1px solid #1e2d3d;
    border-radius: 4px;
    padding: 1.4rem 1.6rem;
    margin-bottom: 1rem;
}

/* ── Score display ── */
.score-display {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 3.6rem;
    font-weight: 500;
    line-height: 1;
    color: #0f1923;
    margin-bottom: 0.25rem;
}
.score-label {
    font-size: 0.72rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #6b7280;
}

/* ── Risk badges ── */
.badge {
    display: inline-block;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.72rem;
    font-weight: 500;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 0.3rem 0.75rem;
    border-radius: 2px;
}
.badge-low    { background: #f0fdf4; color: #166534; border: 1px solid #bbf7d0; }
.badge-medium { background: #fffbeb; color: #92400e; border: 1px solid #fde68a; }
.badge-high   { background: #fff7ed; color: #9a3412; border: 1px solid #fed7aa; }
.badge-critical { background: #fef2f2; color: #7f1d1d; border: 1px solid #fecaca; }

/* ── Category bar ── */
.cat-row { margin-bottom: 0.6rem; }
.cat-label {
    font-size: 0.72rem;
    letter-spacing: 0.06em;
    color: #374151;
    text-transform: uppercase;
    margin-bottom: 0.2rem;
}
.cat-bar-bg {
    background: #f3f4f6;
    border-radius: 1px;
    height: 6px;
    width: 100%;
}
.cat-bar-fill {
    background: #0f1923;
    border-radius: 1px;
    height: 6px;
}
.cat-score {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.7rem;
    color: #6b7280;
    margin-top: 0.1rem;
    text-align: right;
}

/* ── Advisory box ── */
.advisory-box {
    background: #f9fafb;
    border-left: 3px solid #0f1923;
    padding: 1.1rem 1.4rem;
    border-radius: 0 4px 4px 0;
    font-size: 0.9rem;
    line-height: 1.75;
    color: #1f2937;
}

/* ── Benchmark bullets ── */
.benchmark-item {
    display: flex;
    align-items: flex-start;
    gap: 0.6rem;
    padding: 0.45rem 0;
    border-bottom: 1px solid #f3f4f6;
    font-size: 0.85rem;
    color: #374151;
    line-height: 1.4;
}
.benchmark-item:last-child { border-bottom: none; }
.benchmark-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #9ca3af;
    flex-shrink: 0;
    margin-top: 0.45rem;
}

/* ── Upload zone ── */
.upload-label {
    font-size: 0.72rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #6b7280;
    margin-bottom: 0.5rem;
}

/* ── Entity key-value table ── */
.entity-row {
    display: flex;
    justify-content: space-between;
    padding: 0.55rem 0;
    border-bottom: 1px solid #f3f4f6;
    font-size: 0.85rem;
}
.entity-row:last-child { border-bottom: none; }
.entity-key {
    color: #6b7280;
    font-size: 0.72rem;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    flex: 0 0 140px;
}
.entity-val {
    color: #111827;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.78rem;
    text-align: right;
    flex: 1;
}

/* ── Divider ── */
.divider {
    border: none;
    border-top: 1px solid #e8e8e8;
    margin: 1.5rem 0;
}

/* ── Similarity table ── */
.sim-header {
    display: grid;
    grid-template-columns: 1fr 1fr 1fr 90px;
    gap: 0.5rem;
    padding: 0.4rem 0;
    border-bottom: 1px solid #e2e2e2;
}
.sim-row {
    display: grid;
    grid-template-columns: 1fr 1fr 1fr 90px;
    gap: 0.5rem;
    padding: 0.55rem 0;
    border-bottom: 1px solid #f3f4f6;
    font-size: 0.82rem;
    color: #1f2937;
}
.sim-row:last-child { border-bottom: none; }
.sim-th {
    font-size: 0.65rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #9ca3af;
}
.sim-score {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.78rem;
    color: #374151;
}

/* ── Risk flag pills ── */
.flag-group { margin-bottom: 0.9rem; }
.flag-category {
    font-size: 0.65rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #6b7280;
    margin-bottom: 0.4rem;
}
.flag-pill {
    display: inline-block;
    background: #f3f4f6;
    color: #374151;
    font-size: 0.72rem;
    padding: 0.25rem 0.6rem;
    border-radius: 2px;
    margin: 0.15rem 0.15rem 0.15rem 0;
    line-height: 1.4;
}

/* ── Status message ── */
.status-idle {
    text-align: center;
    padding: 3rem 2rem;
    color: #9ca3af;
    font-size: 0.85rem;
    letter-spacing: 0.04em;
    border: 1px dashed #e2e2e2;
    border-radius: 4px;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────
st.markdown("""
<div class="app-header">
    <h1>Supply Chain Risk Analyzer</h1>
    <p>Document-driven risk intelligence — inspired by Marsh McLennan Sentrisk</p>
    <span class="marsh-tag">IMEA OPEX Analytics · Knowledge Services</span>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────
def get_badge_class(level: str) -> str:
    return {
        "Low": "badge-low",
        "Medium": "badge-medium",
        "High": "badge-high",
        "Critical": "badge-critical",
    }.get(level, "badge-medium")


def render_entity_table(entities: dict):
    labels = {
        "supplier": "Supplier",
        "location": "Location",
        "product": "Product",
        "route": "Route",
        "lead_time": "Lead Time",
        "value": "Contract Value",
    }
    rows = ""
    for key, label in labels.items():
        val = entities.get(key)
        display = f"{val} days" if key == "lead_time" and val else (str(val) if val else "—")
        rows += f"""
        <div class="entity-row">
            <span class="entity-key">{label}</span>
            <span class="entity-val">{display}</span>
        </div>"""
    return rows


def render_category_bars(category_scores: dict):
    html = ""
    for cat, score in category_scores.items():
        pct = min(score, 100)
        html += f"""
        <div class="cat-row">
            <div class="cat-label">{cat}</div>
            <div class="cat-bar-bg">
                <div class="cat-bar-fill" style="width:{pct}%"></div>
            </div>
            <div class="cat-score">{score} / 100</div>
        </div>"""
    return html


def render_risk_flags(risks: dict):
    html = ""
    for cat, flags in risks.items():
        if not flags:
            continue
        pills = "".join(f'<span class="flag-pill">{f}</span>' for f in flags)
        html += f"""
        <div class="flag-group">
            <div class="flag-category">{cat}</div>
            {pills}
        </div>"""
    return html


def render_similarity_table(results: list):
    rows = ""
    for r in results:
        score_pct = int(r["similarity_score"] * 100)
        rows += f"""
        <div class="sim-row">
            <span>{r.get("supplier", "—")}</span>
            <span>{r.get("product", "—")}</span>
            <span>{r.get("location", "—")}</span>
            <span class="sim-score">{score_pct}%</span>
        </div>"""
    return rows


def build_download_payload(entities, risks, score, similar, insights):
    payload = {
        "entities": entities,
        "risk_flags": risks,
        "risk_score": score,
        "similar_suppliers": similar,
        "benchmark_insights": insights,
    }
    return json.dumps(payload, indent=2)


# ─────────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────────
for key in ["entities", "risks", "score", "insights", "advisory", "similar", "processed"]:
    if key not in st.session_state:
        st.session_state[key] = None

if "processed" not in st.session_state:
    st.session_state.processed = False


# ─────────────────────────────────────────────
# LAYOUT — two columns (upload left, results right)
# ─────────────────────────────────────────────
left_col, right_col = st.columns([1, 2.4], gap="large")

# ─────────────────────────────────────────────
# LEFT COLUMN — Upload + entity summary
# ─────────────────────────────────────────────
with left_col:

    st.markdown('<div class="section-label">Document Input</div>', unsafe_allow_html=True)

    uploaded_file = st.file_uploader(
        label="",
        type=["pdf", "txt"],
        help="Upload a supply chain document (PDF or TXT)",
        label_visibility="collapsed",
    )

    if uploaded_file:
        with st.spinner("Processing document..."):
            try:
                suffix = "." + uploaded_file.name.split(".")[-1]
                with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                    tmp.write(uploaded_file.read())
                    tmp_path = tmp.name

                text = ingest_document(tmp_path)
                entities = extract_entities(text)
                risks = map_risks(entities)
                score = score_risk(risks)
                insights = benchmark_entity(entities)
                try:
                    advisory = generate_advisory(entities, score, insights)
                except:
                    advisory = "Advisory unavailable (LLM quota exceeded)"
                similar = find_similar_suppliers(entities)

                st.session_state.entities = entities
                st.session_state.risks = risks
                st.session_state.score = score
                st.session_state.insights = insights
                st.session_state.advisory = advisory
                st.session_state.similar = similar
                st.session_state.processed = True

                os.unlink(tmp_path)

            except Exception as e:
                st.error(f"Processing failed: {str(e)}")
                st.session_state.processed = False

    # ── Entity Table ──
    st.markdown("<hr class='divider'>", unsafe_allow_html=True)
    st.markdown('<div class="section-label">Extracted Entities</div>', unsafe_allow_html=True)

    if st.session_state.processed and st.session_state.entities:
        st.markdown(
            f'<div class="card">{render_entity_table(st.session_state.entities)}</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<div class="status-idle">Upload a document to begin analysis</div>',
            unsafe_allow_html=True,
        )

    # ── Download ──
    if st.session_state.processed:
        st.markdown("<hr class='divider'>", unsafe_allow_html=True)
        st.markdown('<div class="section-label">Export</div>', unsafe_allow_html=True)
        payload = build_download_payload(
            st.session_state.entities,
            st.session_state.risks,
            st.session_state.score,
            st.session_state.similar,
            st.session_state.insights,
        )
        st.download_button(
            label="⬇ Download Full Report (JSON)",
            data=payload,
            file_name="risk_analysis_report.json",
            mime="application/json",
            use_container_width=True,
        )


# ─────────────────────────────────────────────
# RIGHT COLUMN — all analysis outputs
# ─────────────────────────────────────────────
with right_col:

    if not st.session_state.processed:
        st.markdown("""
        <div class="status-idle" style="margin-top:2.5rem; padding: 5rem 2rem;">
            <div style="font-size:1.5rem; margin-bottom:0.5rem;">🔍</div>
            Upload a PDF or TXT supply chain document on the left to run full risk analysis.
        </div>
        """, unsafe_allow_html=True)

    else:
        score_data = st.session_state.score
        risks = st.session_state.risks
        entities = st.session_state.entities

        # ── Row 1: Score + Categories + Flags ──
        row1_a, row1_b, row1_c = st.columns([1, 1.2, 1.4], gap="medium")

        with row1_a:
            st.markdown('<div class="section-label">Risk Score</div>', unsafe_allow_html=True)
            badge_class = get_badge_class(score_data["risk_level"])
            st.markdown(f"""
            <div class="card" style="text-align:center; padding: 1.8rem 1rem;">
                <div class="score-display">{score_data['risk_score']}</div>
                <div class="score-label" style="margin-bottom:0.8rem;">out of 100</div>
                <span class="badge {badge_class}">{score_data['risk_level']}</span>
            </div>
            """, unsafe_allow_html=True)

        with row1_b:
            st.markdown('<div class="section-label">Category Breakdown</div>', unsafe_allow_html=True)
            st.markdown(
                f'<div class="card">{render_category_bars(score_data["category_scores"])}</div>',
                unsafe_allow_html=True,
            )

        with row1_c:
            st.markdown('<div class="section-label">Risk Flags</div>', unsafe_allow_html=True)
            flags_html = render_risk_flags(risks)
            st.markdown(
                f'<div class="card" style="min-height:140px">{flags_html}</div>',
                unsafe_allow_html=True,
            )

        st.markdown("<hr class='divider'>", unsafe_allow_html=True)

        # ── Row 2: Similar Suppliers + Benchmark ──
        row2_a, row2_b = st.columns([1.6, 1], gap="medium")

        with row2_a:
            st.markdown('<div class="section-label">Similar Suppliers</div>', unsafe_allow_html=True)
            sim_rows = render_similarity_table(st.session_state.similar or [])
            st.markdown(f"""
            <div class="card">
                <div class="sim-header">
                    <span class="sim-th">Supplier</span>
                    <span class="sim-th">Product</span>
                    <span class="sim-th">Location</span>
                    <span class="sim-th">Match</span>
                </div>
                {sim_rows}
            </div>
            """, unsafe_allow_html=True)

        with row2_b:
            st.markdown('<div class="section-label">Benchmark Insights</div>', unsafe_allow_html=True)
            bm_items = "".join(
                f'<div class="benchmark-item"><div class="benchmark-dot"></div><span>{item}</span></div>'
                for item in (st.session_state.insights or [])
            )
            st.markdown(
                f'<div class="card">{bm_items}</div>',
                unsafe_allow_html=True,
            )

        st.markdown("<hr class='divider'>", unsafe_allow_html=True)

        # ── Row 3: Advisory ──
        st.markdown('<div class="section-label">Risk Advisory</div>', unsafe_allow_html=True)
        advisory_text = st.session_state.advisory or "Advisory not available."
        st.markdown(
            f'<div class="advisory-box">{advisory_text}</div>',
            unsafe_allow_html=True,
        )
