import streamlit as st
from components.styles import inject_custom_css
from views import (
    overview,
    discovery,
    profiles,
    comparison,
    similar,
    shortlists,
    squad,
    clustering,
    insights,
    reports,
)

st.set_page_config(
    page_title="ScoutIQ — Football Intelligence",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_custom_css()

NAV_SECTIONS = {
    "OVERVIEW": [
        ("Dashboard", "📊", overview.render),
    ],
    "SCOUTING": [
        ("Player Discovery", "🔎", discovery.render),
        ("Player Profiles", "🪪", profiles.render),
        ("Player Comparison", "⚖️", comparison.render),
        ("Similar Players", "🧬", similar.render),
        ("Shortlists", "⭐", shortlists.render),
    ],
    "ANALYTICS": [
        ("Squad Analysis", "🏟️", squad.render),
        ("Playing Styles", "🧩", clustering.render),
        ("Model Insights", "🧠", insights.render),
    ],
    "REPORTING": [
        ("Scouting Reports", "📄", reports.render),
    ],
}

if "nav_page" not in st.session_state:
    st.session_state["nav_page"] = "Dashboard"

with st.sidebar:
    st.markdown(
        """
        <div style="padding:4px 0 12px 4px;">
            <div style="font-size:1.35rem;font-weight:800;letter-spacing:0.06em;color:#F4F7F5;">
                SCOUT<span style="color:#36D399;">IQ</span>
            </div>
            <div style="font-size:0.78rem;color:#9AA8A0;">Football Intelligence</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    active_render = overview.render
    for section, items in NAV_SECTIONS.items():
        st.markdown(f"<div class='nav-section-label'>{section}</div>", unsafe_allow_html=True)
        for label, icon, render_fn in items:
            is_active = st.session_state["nav_page"] == label
            btn_type = "primary" if is_active else "secondary"
            if st.button(f"{icon}  {label}", key=f"nav_{label}", type=btn_type, use_container_width=True):
                st.session_state["nav_page"] = label
                st.rerun()
            if is_active:
                active_render = render_fn

    st.markdown("---")
    st.caption("**Dataset:** Premier League 2025/26 (MD 35)")
    st.caption("**Models:** KNN + K-Means (526 players)")
    st.caption("**Version:** 2.0.0")

active_render()
