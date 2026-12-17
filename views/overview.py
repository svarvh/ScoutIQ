import streamlit as st
from components.styles import render_header, render_kpi_card
from components.charts import bar_chart_horizontal, donut_chart
from utils.data_loader import load_all_players, load_position_data
from database.shortlist_db import get_shortlist
from utils.config import MIN_ELIGIBLE_MINUTES


def render():
    render_header(
        "OVERVIEW / DASHBOARD",
        "Football Intelligence Centre",
        "Your Premier League scouting overview — Season 2025/26 (through Matchday 35).",
    )

    df_all = load_all_players()
    counts = df_all["position"].value_counts()

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1:
        render_kpi_card("Total Players", len(df_all), f"Avg {int(df_all['minutesPlayed'].mean())} mins", "👥")
    with c2:
        render_kpi_card("Teams Covered", df_all["team_name"].nunique(), "Premier League", "🏟️")
    with c3:
        render_kpi_card("Forwards", int(counts.get("F", 0)), "Attacking unit", "⚡")
    with c4:
        render_kpi_card("Midfielders", int(counts.get("M", 0)), "Engine room", "🎯")
    with c5:
        render_kpi_card("Defenders", int(counts.get("D", 0)), "Backline", "🛡️")
    with c6:
        render_kpi_card("Goalkeepers", int(counts.get("G", 0)), "Shot stoppers", "🧤")

    col_left, col_right = st.columns([1.2, 1])
    with col_left:
        pos_labels = ["Forwards", "Midfielders", "Defenders", "Goalkeepers"]
        pos_vals = [int(counts.get(p, 0)) for p in ["F", "M", "D", "G"]]
        st.plotly_chart(donut_chart(pos_labels, pos_vals, "Position Distribution"), use_container_width=True)

    with col_right:
        team_counts = df_all["team_name"].value_counts().head(10)
        st.plotly_chart(
            bar_chart_horizontal(team_counts.index.tolist(), team_counts.values.tolist(), "Top 10 Squads by Player Count"),
            use_container_width=True,
        )

    att_col, def_col = st.columns(2)
    with att_col:
        st.subheader("Top Attacking Performers (Goals / 90, 450+ mins)")
        df_f = load_position_data("F")
        top_att = (
            df_f[df_f["minutesPlayed"] >= MIN_ELIGIBLE_MINUTES]
            .sort_values("goals_per_90", ascending=False)
            .head(5)[["player_name", "team_name", "minutesPlayed", "goals_per_90", "assists_per_90"]]
        )
        st.dataframe(top_att.round(2), use_container_width=True, hide_index=True)

    with def_col:
        st.subheader("Top Defensive Performers (Tackles / 90, 450+ mins)")
        df_d = load_position_data("D")
        top_def = (
            df_d[df_d["minutesPlayed"] >= MIN_ELIGIBLE_MINUTES]
            .sort_values("tackles_per_90", ascending=False)
            .head(5)[["player_name", "team_name", "minutesPlayed", "tackles_per_90", "interceptions_per_90"]]
        )
        st.dataframe(top_def.round(2), use_container_width=True, hide_index=True)

    st.subheader("Recently Saved Scouting Targets")
    shortlist_df = get_shortlist()
    if shortlist_df.empty:
        st.info("No players in your shortlist yet. Visit Player Discovery or Player Profiles to add targets.")
    else:
        st.dataframe(
            shortlist_df[["player_name", "team_name", "position", "priority", "status", "added_date"]].head(5),
            use_container_width=True,
            hide_index=True,
        )

    q1, q2 = st.columns(2)
    if q1.button("Open Player Discovery", type="primary", use_container_width=True):
        st.session_state["nav_page"] = "Player Discovery"
        st.rerun()
    if q2.button("Open Similar Players", use_container_width=True):
        st.session_state["nav_page"] = "Similar Players"
        st.rerun()
