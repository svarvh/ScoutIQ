import streamlit as st
import pandas as pd
from components.styles import render_header, render_kpi_card
from components.charts import radar_chart_single
from utils.data_loader import load_position_data, compute_percentiles
from utils.config import FEATURES, METRIC_LABELS, POSITION_NAMES, MIN_ELIGIBLE_MINUTES, PALETTE
from database.shortlist_db import add_to_shortlist, is_shortlisted


def render():
    render_header(
        "SCOUTING / PLAYER PROFILES",
        "Player Scouting Dossier",
        "Detailed statistical profile, positional percentiles, and custom recruitment fit score.",
    )

    default_pos = st.session_state.get("selected_pos", "F")
    pos_list = ["F", "M", "D", "G"]
    c1, c2 = st.columns([1, 2])
    pos = c1.selectbox("Position", pos_list, index=pos_list.index(default_pos), format_func=lambda x: POSITION_NAMES[x])
    df_pos = load_position_data(pos)
    players = sorted(df_pos["player_name"].unique().tolist())

    default_player = st.session_state.get("selected_player", players[0])
    if default_player not in players:
        default_player = players[0]
    player_name = c2.selectbox("Select Player", players, index=players.index(default_player))

    row = df_pos[df_pos["player_name"] == player_name].iloc[0]
    feats = FEATURES[pos]
    percentiles = compute_percentiles(df_pos, row, pos)

    # Hero Section
    h1, h2 = st.columns([2.5, 1.5])
    with h1:
        elig_badge = (
            "<span class='badge-green'>Eligible (450+ mins)</span>"
            if row["minutesPlayed"] >= MIN_ELIGIBLE_MINUTES
            else "<span class='badge-warn'>Low Sample (&lt;450 mins)</span>"
        )
        st.markdown(
            f"""
            <div class="scout-card">
                <div style="font-size:1.6rem;font-weight:700;color:{PALETTE['text_primary']};">{row['player_name']}</div>
                <div style="color:{PALETTE['text_secondary']};margin:4px 0 8px 0;">
                    {row['team_name']} &nbsp;•&nbsp; {POSITION_NAMES[pos]} &nbsp;•&nbsp; Cluster {int(row['cluster'])}
                </div>
                {elig_badge}
            </div>
            """,
            unsafe_allow_html=True,
        )

    with h2:
        b1, b2, b3 = st.columns(3)
        if b1.button("Shortlist" if not is_shortlisted(player_name) else "Shortlisted", use_container_width=True, type="primary"):
            if add_to_shortlist(row["player_name"], row["team_name"], pos):
                st.toast(f"Added {player_name} to shortlist!", icon="✅")
            else:
                st.toast(f"{player_name} is already shortlisted.", icon="ℹ️")
        if b2.button("Compare", use_container_width=True):
            st.session_state["compare_p1"] = player_name
            st.session_state["compare_pos"] = pos
            st.session_state["nav_page"] = "Player Comparison"
            st.rerun()
        if b3.button("Report", use_container_width=True):
            st.session_state["report_player"] = player_name
            st.session_state["report_pos"] = pos
            st.session_state["nav_page"] = "Scouting Reports"
            st.rerun()

    # 4 KPI Cards
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Appearances", int(row["appearances"]), "Matches played")
    with k2:
        render_kpi_card("Minutes Played", int(row["minutesPlayed"]), "Total minutes")
    with k3:
        m3 = feats[0]
        render_kpi_card(METRIC_LABELS.get(m3, m3), round(float(row[m3]), 2), f"{percentiles[m3]}th percentile")
    with k4:
        m4 = feats[1]
        render_kpi_card(METRIC_LABELS.get(m4, m4), round(float(row[m4]), 2), f"{percentiles[m4]}th percentile")

    # Two-column content
    left, right = st.columns([1.1, 1])
    with left:
        st.subheader("Positional Radar (Percentile Rank)")
        st.caption(f"Compared against all {len(df_pos)} {POSITION_NAMES[pos].lower()}s in the dataset.")
        st.plotly_chart(
            radar_chart_single(feats, [percentiles[f] for f in feats], player_name),
            use_container_width=True,
        )

    with right:
        st.subheader("Percentile Rankings")
        for f in feats:
            pct = percentiles[f]
            bar_color = PALETTE["accent"] if pct >= 65 else PALETTE["text_secondary"]
            st.markdown(
                f"""
                <div style="margin-bottom:10px;">
                    <div style="display:flex;justify-content:space-between;font-size:0.85rem;">
                        <span>{METRIC_LABELS.get(f, f)}</span>
                        <span style="color:{bar_color};font-weight:600;">{pct:.0f}th pct ({row[f]:.2f})</span>
                    </div>
                    <div style="background:{PALETTE['border']};height:7px;border-radius:4px;margin-top:4px;">
                        <div style="background:{bar_color};width:{pct}%;height:7px;border-radius:4px;"></div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # Recruitment Fit Score
    with st.expander("Recruitment Fit Score (User-Configured)", expanded=False):
        st.caption("This is a user-configured statistical fit score based on positional percentiles, not an objective measure of overall player quality.")
        w_cols = st.columns(len(feats))
        weights = {}
        for idx, f in enumerate(feats):
            weights[f] = w_cols[idx].slider(METRIC_LABELS.get(f, f), 0.0, 2.0, 1.0, 0.1, key=f"fit_{pos}_{f}")
        total_w = sum(weights.values())
        if total_w > 0:
            fit_score = sum(percentiles[f] * weights[f] for f in feats) / total_w
            st.metric("Configured Recruitment Fit Score", f"{fit_score:.1f} / 100")
        else:
            st.warning("Set at least one metric weight above 0.")
