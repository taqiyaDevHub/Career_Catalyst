import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px

# ── Page Config (MUST be first Streamlit call) ────────────────────────────────
st.set_page_config(
    page_title="Career Catalyst",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Import your existing modules ──────────────────────────────────────────────
from data_loader import load_skills_data, get_available_careers, get_skills_for_career
from gap_analyzer import TechCareerPath, GapAnalyzer
from roadmap import RoadmapGenerator

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Syne:wght@400;600;700;800&display=swap');

/* ── Root Variables ── */
:root {
    --bg:        #0b0f1a;
    --surface:   #111827;
    --card:      #1a2235;
    --border:    #2a3a55;
    --accent:    #00e5ff;
    --accent2:   #7c3aed;
    --green:     #00ff9d;
    --red:       #ff4757;
    --yellow:    #ffd32a;
    --text:      #e2e8f0;
    --muted:     #64748b;
    --font-head: 'Syne', sans-serif;
    --font-mono: 'Space Mono', monospace;
}

/* ── Global ── */
html, body, .stApp {
    background: var(--bg) !important;
    color: var(--text) !important;
    font-family: var(--font-mono) !important;
}

/* Hide Streamlit branding */
#MainMenu, footer, header { visibility: hidden; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border) !important;
}
[data-testid="stSidebar"] * { color: var(--text) !important; }

/* ── Selectbox ── */
.stSelectbox > div > div {
    background: var(--card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    color: var(--text) !important;
}

/* ── Sliders ── */
.stSlider [data-baseweb="slider"] { padding: 8px 0; }
.stSlider [data-testid="stTickBarMin"],
.stSlider [data-testid="stTickBarMax"] {
    color: var(--muted) !important;
    font-family: var(--font-mono) !important;
    font-size: 11px !important;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, var(--accent2), var(--accent)) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: var(--font-mono) !important;
    font-weight: 700 !important;
    letter-spacing: 1px !important;
    padding: 0.6rem 2rem !important;
    transition: opacity 0.2s !important;
    text-transform: uppercase !important;
}
.stButton > button:hover { opacity: 0.85 !important; }

/* ── Download button ── */
.stDownloadButton > button {
    background: var(--card) !important;
    color: var(--accent) !important;
    border: 1px solid var(--accent) !important;
    border-radius: 8px !important;
    font-family: var(--font-mono) !important;
    font-weight: 700 !important;
    text-transform: uppercase !important;
    letter-spacing: 1px !important;
}

/* ── Metric cards ── */
[data-testid="stMetric"] {
    background: var(--card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    padding: 1rem 1.4rem !important;
}
[data-testid="stMetricLabel"] { color: var(--muted) !important; font-size: 12px !important; }
[data-testid="stMetricValue"] { color: var(--accent) !important; font-family: var(--font-head) !important; font-size: 2rem !important; }

/* ── Expander ── */
.streamlit-expanderHeader {
    background: var(--card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    color: var(--text) !important;
    font-family: var(--font-mono) !important;
}

/* ── Divider ── */
hr { border-color: var(--border) !important; }

/* ── DataFrames ── */
.stDataFrame { border-radius: 8px !important; overflow: hidden !important; }

/* ── Alert boxes ── */
.stAlert { border-radius: 8px !important; }

/* ── Custom card ── */
.cc-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.2rem 1.5rem;
    margin-bottom: 1rem;
}
.cc-badge-green {
    display: inline-block;
    background: rgba(0,255,157,0.15);
    color: var(--green);
    border: 1px solid var(--green);
    border-radius: 4px;
    padding: 2px 8px;
    font-size: 11px;
    font-family: var(--font-mono);
}
.cc-badge-red {
    display: inline-block;
    background: rgba(255,71,87,0.15);
    color: var(--red);
    border: 1px solid var(--red);
    border-radius: 4px;
    padding: 2px 8px;
    font-size: 11px;
    font-family: var(--font-mono);
}
.cc-badge-yellow {
    display: inline-block;
    background: rgba(255,211,42,0.15);
    color: var(--yellow);
    border: 1px solid var(--yellow);
    border-radius: 4px;
    padding: 2px 8px;
    font-size: 11px;
    font-family: var(--font-mono);
}
.roadmap-step {
    background: var(--card);
    border-left: 3px solid var(--accent);
    border-radius: 0 12px 12px 0;
    padding: 1rem 1.5rem;
    margin-bottom: 0.8rem;
}
.roadmap-step-high {
    border-left-color: var(--red);
}
.roadmap-step-med {
    border-left-color: var(--yellow);
}
</style>
""", unsafe_allow_html=True)


# ── Helper: load data (cached) ────────────────────────────────────────────────
@st.cache_data
def get_data():
    return load_skills_data()


# ── Helper: Plotly theme ──────────────────────────────────────────────────────
PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Space Mono, monospace", color="#e2e8f0"),
    margin=dict(l=20, r=20, t=40, b=20),
)


# ── Radar chart ───────────────────────────────────────────────────────────────
def radar_chart(skill_names, user_vals, req_vals):
    cats = skill_names + [skill_names[0]]
    user = user_vals + [user_vals[0]]
    req  = req_vals  + [req_vals[0]]

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=req, theta=cats, fill="toself",
        name="Required", line=dict(color="#7c3aed", width=2),
        fillcolor="rgba(124,58,237,0.15)"
    ))
    fig.add_trace(go.Scatterpolar(
        r=user, theta=cats, fill="toself",
        name="You", line=dict(color="#00e5ff", width=2),
        fillcolor="rgba(0,229,255,0.15)"
    ))
    fig.update_layout(
        **PLOTLY_LAYOUT,
        polar=dict(
            bgcolor="rgba(17,24,39,0.8)",
            radialaxis=dict(range=[0, 5], visible=True,
                            color="#64748b", gridcolor="#2a3a55"),
            angularaxis=dict(color="#64748b", gridcolor="#2a3a55"),
        ),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#e2e8f0")),
        height=400,
    )
    return fig


# ── Gap bar chart ─────────────────────────────────────────────────────────────
def gap_bar_chart(skills):
    names  = [s["skill"] for s in skills]
    you    = [s["user_level"] for s in skills]
    req    = [s["required_level"] for s in skills]
    colors = ["#00ff9d" if s["gap"] == 0 else "#ff4757" for s in skills]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Required", x=names, y=req,
        marker_color="rgba(124,58,237,0.5)",
        marker_line=dict(color="#7c3aed", width=1.5),
    ))
    fig.add_trace(go.Bar(
        name="You", x=names, y=you,
        marker_color=colors,
        marker_line=dict(color="rgba(0,0,0,0.3)", width=1),
    ))
    fig.update_layout(
        **PLOTLY_LAYOUT,
        barmode="overlay",
        xaxis=dict(gridcolor="#2a3a55", tickfont=dict(size=10)),
        yaxis=dict(range=[0, 5.5], gridcolor="#2a3a55", title="Level (1–5)"),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
        height=380,
    )
    return fig


# ── Weighted gauge ────────────────────────────────────────────────────────────
def gauge_chart(value, reference, title):
    color = "#00ff9d" if value >= reference else "#ff4757"
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=value,
        delta=dict(reference=reference, valueformat=".2f"),
        title=dict(text=title, font=dict(size=13, color="#e2e8f0")),
        number=dict(font=dict(color=color, size=36), valueformat=".2f"),
        gauge=dict(
            axis=dict(range=[0, 5], tickcolor="#64748b"),
            bar=dict(color=color, thickness=0.25),
            bgcolor="rgba(42,58,85,0.4)",
            bordercolor="#2a3a55",
            steps=[
                dict(range=[0, reference], color="rgba(124,58,237,0.2)"),
            ],
            threshold=dict(
                line=dict(color="#7c3aed", width=3),
                thickness=0.85, value=reference
            ),
        ),
    ))
    fig.update_layout(**PLOTLY_LAYOUT, height=250)
    return fig


# ═══════════════════════════════════════════════════════════════════════════════
#  MAIN APP
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    # ── Banner ────────────────────────────────────────────────────────────────
    st.markdown("""
    <div style="text-align:center; padding: 2rem 0 1rem;">
        <div style="font-family:'Syne',sans-serif; font-size:3rem; font-weight:800;
                    background:linear-gradient(135deg,#00e5ff,#7c3aed);
                    -webkit-background-clip:text; -webkit-text-fill-color:transparent;">
            🚀 CAREER CATALYST
        </div>
        <div style="color:#64748b; font-family:'Space Mono',monospace;
                    font-size:0.8rem; letter-spacing:3px; margin-top:0.3rem;">
            DATA-DRIVEN SKILL GAP DASHBOARD
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Load data ─────────────────────────────────────────────────────────────
    df = get_data()
    if df is None:
        st.error("❌ Could not load `skills_data.csv`. Make sure it's in the same folder as `app.py`.")
        st.stop()

    careers = get_available_careers(df)

    # ══════════════════════════════════════════════════════════════════════════
    #  SIDEBAR — career selection & skill ratings
    # ══════════════════════════════════════════════════════════════════════════
    with st.sidebar:
        st.markdown("""
        <div style="font-family:'Syne',sans-serif; font-size:1.1rem;
                    font-weight:700; color:#00e5ff; margin-bottom:0.5rem;">
            ⚙️ CONFIGURE
        </div>
        """, unsafe_allow_html=True)

        chosen_career = st.selectbox(
            "🎯 Target Career Path",
            careers,
            help="Select the job role you are aiming for."
        )

        career_df = get_skills_for_career(df, chosen_career)
        career    = TechCareerPath(chosen_career, career_df)

        st.markdown("---")
        st.markdown("""
        <div style="font-family:'Syne',sans-serif; font-size:0.9rem;
                    font-weight:700; color:#e2e8f0; margin-bottom:0.8rem;">
            📊 RATE YOUR SKILLS
        </div>
        <div style="color:#64748b; font-size:0.7rem; margin-bottom:1rem;">
            1 = Beginner &nbsp;|&nbsp; 3 = Intermediate &nbsp;|&nbsp; 5 = Expert
        </div>
        """, unsafe_allow_html=True)

        user_scores = {}
        for skill in career.skill_names:
            user_scores[skill] = st.slider(
                skill,
                min_value=1, max_value=5, value=3,
                key=f"slider_{chosen_career}_{skill}"
            )

        st.markdown("---")
        analyse_btn = st.button("🔍 ANALYSE MY GAP", use_container_width=True)

    # ══════════════════════════════════════════════════════════════════════════
    #  DEFAULT STATE — show placeholder until button pressed
    # ══════════════════════════════════════════════════════════════════════════
    if not analyse_btn and "last_summary" not in st.session_state:
        st.markdown("""
        <div style="text-align:center; padding:6rem 2rem; color:#2a3a55;">
            <div style="font-size:4rem;">🎯</div>
            <div style="font-family:'Syne',sans-serif; font-size:1.5rem;
                        font-weight:700; margin:1rem 0 0.5rem; color:#64748b;">
                Select a career & rate your skills
            </div>
            <div style="color:#3a4a65; font-size:0.8rem;">
                Then click <strong style="color:#7c3aed;">ANALYSE MY GAP</strong> in the sidebar
            </div>
        </div>
        """, unsafe_allow_html=True)
        return

    # ══════════════════════════════════════════════════════════════════════════
    #  COMPUTE — run analysis when button clicked
    # ══════════════════════════════════════════════════════════════════════════
    if analyse_btn:
        analyzer    = GapAnalyzer(career)
        gap_summary = analyzer.get_gap_summary(user_scores)
        generator   = RoadmapGenerator(career_df)
        roadmap     = generator.generate(gap_summary)
        job_ready   = career.is_job_ready(user_scores)

        # Cache in session so results persist on widget interaction
        st.session_state["last_summary"]  = gap_summary
        st.session_state["last_roadmap"]  = roadmap
        st.session_state["last_ready"]    = job_ready
        st.session_state["last_career"]   = chosen_career
        st.session_state["last_scores"]   = user_scores
        st.session_state["last_generator"]= generator

    # Use cached results
    gap_summary = st.session_state["last_summary"]
    roadmap     = st.session_state["last_roadmap"]
    job_ready   = st.session_state["last_ready"]
    generator   = st.session_state["last_generator"]
    skills      = gap_summary["skills"]

    # ══════════════════════════════════════════════════════════════════════════
    #  SECTION 1 — Job-Readiness Banner
    # ══════════════════════════════════════════════════════════════════════════
    if job_ready:
        st.markdown("""
        <div style="background:linear-gradient(135deg,rgba(0,255,157,0.15),rgba(0,229,255,0.1));
                    border:1px solid #00ff9d; border-radius:12px; padding:1.2rem 1.8rem;
                    text-align:center; margin-bottom:1.5rem;">
            <span style="font-family:'Syne',sans-serif; font-size:1.4rem; font-weight:800;
                         color:#00ff9d;">
                🎉 JOB-READY!
            </span>
            <span style="color:#e2e8f0; margin-left:1rem; font-size:0.85rem;">
                \nYour weighted skill score meets the requirement for this role.
            </span>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div style="background:linear-gradient(135deg,rgba(255,71,87,0.12),rgba(124,58,237,0.1));
                    border:1px solid #ff4757; border-radius:12px; padding:1.2rem 1.8rem;
                    text-align:center; margin-bottom:1.5rem;">
            <span style="font-family:'Syne',sans-serif; font-size:1.4rem; font-weight:800;
                         color:#ff4757;">
                📚 GAP DETECTED
            </span>
            <span style="color:#e2e8f0; margin-left:1rem; font-size:0.85rem;">
                \nFollow the roadmap below to reach job-ready status for
                <strong style="color:#00e5ff;">{gap_summary['career']}</strong>.
            </span>
        </div>
        """, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    #  SECTION 2 — KPI Metrics Row
    # ══════════════════════════════════════════════════════════════════════════
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Skills",       gap_summary["total_skills"])
    c2.metric("✅ On Track",         gap_summary["skills_on_track"])
    c3.metric("⚠️ Need Work",        gap_summary["skills_to_improve"])
    c4.metric("Avg Gap",            f"{gap_summary['avg_gap']}")
    c5.metric("Max Gap",            f"{gap_summary['max_gap']}")

    st.markdown("<br>", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    #  SECTION 3 — Charts Row
    # ══════════════════════════════════════════════════════════════════════════
    col_radar, col_gauge = st.columns([3, 2], gap="large")

    with col_radar:
        st.markdown("""
        <div style="font-family:'Syne',sans-serif; font-weight:700;
                    font-size:0.9rem; color:#00e5ff; letter-spacing:2px;
                    margin-bottom:0.5rem;">
            SKILL RADAR
        </div>
        """, unsafe_allow_html=True)
        skill_names = [s["skill"] for s in skills]
        user_vals   = [s["user_level"] for s in skills]
        req_vals    = [s["required_level"] for s in skills]
        st.plotly_chart(
            radar_chart(skill_names, user_vals, req_vals),
            use_container_width=True, config={"displayModeBar": False}
        )

    with col_gauge:
        st.markdown("""
        <div style="font-family:'Syne',sans-serif; font-weight:700;
                    font-size:0.9rem; color:#00e5ff; letter-spacing:2px;
                    margin-bottom:0.5rem;">
            WEIGHTED SCORE
        </div>
        """, unsafe_allow_html=True)
        st.plotly_chart(
            gauge_chart(
                gap_summary["user_weighted_avg"],
                gap_summary["req_weighted_avg"],
                "Your Score vs Required"
            ),
            use_container_width=True, config={"displayModeBar": False}
        )
        # small legend
        st.markdown(f"""
        <div style="text-align:center; font-size:0.75rem; color:#64748b; margin-top:-1rem;">
            Purple line = required threshold ({gap_summary['req_weighted_avg']}/5)
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Bar chart full-width ──────────────────────────────────────────────────
    st.markdown("""
    <div style="font-family:'Syne',sans-serif; font-weight:700;
                font-size:0.9rem; color:#00e5ff; letter-spacing:2px;
                margin-bottom:0.5rem;">
        SKILL-BY-SKILL COMPARISON
    </div>
    """, unsafe_allow_html=True)
    st.plotly_chart(
        gap_bar_chart(skills),
        use_container_width=True, config={"displayModeBar": False}
    )

    st.markdown("---")

    # ══════════════════════════════════════════════════════════════════════════
    #  SECTION 4 — Skill Detail Table
    # ══════════════════════════════════════════════════════════════════════════
    st.markdown("""
    <div style="font-family:'Syne',sans-serif; font-weight:700;
                font-size:0.9rem; color:#00e5ff; letter-spacing:2px;
                margin-bottom:0.8rem;">
        DETAILED BREAKDOWN
    </div>
    """, unsafe_allow_html=True)

    table_rows = []
    for s in skills:
        status_icon = "✅ Met" if s["status"] == "✓ Met" else "❌ Gap"
        bar_you  = "█" * s["user_level"]     + "░" * (5 - s["user_level"])
        bar_req  = "█" * s["required_level"] + "░" * (5 - s["required_level"])
        table_rows.append({
            "Skill":        s["skill"],
            "You":          f"{bar_you} ({s['user_level']}/5)",
            "Required":     f"{bar_req} ({s['required_level']}/5)",
            "Weight":       s["weight"],
            "Gap":          int(s["gap"]),
            "Status":       status_icon,
        })

    st.dataframe(
        pd.DataFrame(table_rows),
        use_container_width=True,
        hide_index=True,
        column_config={
            "Gap": st.column_config.NumberColumn(format="%d"),
            "Weight": st.column_config.NumberColumn(format="%.1f"),
        }
    )

    st.markdown("---")

    # ══════════════════════════════════════════════════════════════════════════
    #  SECTION 5 — Learning Roadmap
    # ══════════════════════════════════════════════════════════════════════════
    st.markdown("""
    <div style="font-family:'Syne',sans-serif; font-weight:700;
                font-size:0.9rem; color:#00e5ff; letter-spacing:2px;
                margin-bottom:1rem;">
        🗺️ YOUR PERSONALIZED LEARNING ROADMAP
    </div>
    """, unsafe_allow_html=True)

    if not roadmap:
        st.markdown("""
        <div style="background:rgba(0,255,157,0.08); border:1px solid #00ff9d;
                    border-radius:12px; padding:1.5rem; text-align:center;">
            <span style="font-size:2rem;">🎉</span><br>
            <span style="color:#00ff9d; font-family:'Syne',sans-serif; font-weight:700;">
                You already meet ALL requirements!
            </span>
        </div>
        """, unsafe_allow_html=True)
    else:
        for step in roadmap:
            is_high    = "High" in step["priority"]
            step_color = "#ff4757" if is_high else "#ffd32a"
            label      = "🔴 HIGH PRIORITY" if is_high else "🟡 MEDIUM PRIORITY"

            st.markdown(f"""
            <div style="background:#1a2235; border-left:3px solid {step_color};
                        border-radius:0 12px 12px 0; padding:1rem 1.5rem;
                        margin-bottom:0.8rem;">
                <div style="display:flex; justify-content:space-between;
                             align-items:center; margin-bottom:0.5rem;">
                    <span style="font-family:'Syne',sans-serif; font-weight:800;
                                 font-size:1rem; color:#e2e8f0;">
                        STEP {step['step']} — {step['skill'].upper()}
                    </span>
                    <span style="font-size:0.7rem; color:{step_color};
                                 font-family:'Space Mono',monospace; letter-spacing:1px;">
                        {label}
                    </span>
                </div>
                <div style="color:#64748b; font-size:0.8rem; margin-bottom:0.4rem;">
                    Level {step['your_level']} → Level {step['target_level']}
                    &nbsp;|&nbsp; Gap: {step['gap']} point{'s' if step['gap'] > 1 else ''}
                    &nbsp;|&nbsp; Weight: {step['weight']}
                </div>
                <div>
                    <a href="{step['resource']}" target="_blank"
                       style="color:#00e5ff; font-size:0.78rem;
                              text-decoration:none; letter-spacing:0.5px;">
                        📚 START LEARNING →
                    </a>
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════════
    #  SECTION 6 — Export
    # ══════════════════════════════════════════════════════════════════════════
    if roadmap:
        st.markdown("""
        <div style="font-family:'Syne',sans-serif; font-weight:700;
                    font-size:0.9rem; color:#00e5ff; letter-spacing:2px;
                    margin-bottom:0.8rem;">
            💾 EXPORT ROADMAP
        </div>
        """, unsafe_allow_html=True)

        roadmap_df  = generator.get_roadmap_dataframe(gap_summary)
        csv_bytes   = roadmap_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="⬇ DOWNLOAD ROADMAP CSV",
            data=csv_bytes,
            file_name=f"roadmap_{gap_summary['career'].replace(' ', '_')}.csv",
            mime="text/csv",
            use_container_width=False,
        )

    # ── Footer ────────────────────────────────────────────────────────────────
    st.markdown("""
    <div style="text-align:center; margin-top:4rem; padding-top:1.5rem;
                border-top:1px solid #2a3a55; color:#2a3a55;
                font-size:0.7rem; letter-spacing:2px;">
        CAREER CATALYST &nbsp;•&nbsp; PROGRAMMING FOR AI PROJECT &nbsp;•&nbsp; 2026
    </div>
    """, unsafe_allow_html=True)


# ── Entry ─────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    main()