import streamlit as st
from components.styles import render_header, render_kpi_card
from components.charts import donut_chart
from utils.data_loader import load_all_players
from utils.config import POSITION_NAMES


def render():
    render_header(
        "ANALYTICS / SQUAD ANALYSIS",
        "Squad & Team Analysis",
        "Inspect squad composition and player-level statistical leaders by club. (Note: underlying data is player-level, not team-level match results.)",
    )

    df_all = load_all_players()
    teams = sorted(df_all["team_name"].unique().tolist())
    team = st.selectbox("Select Club", teams)
    squad = df_all[df_all["team_name"] == team]
    counts = squad["position"].value_counts()

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        render_kpi_card("Total Players", len(squad), team)
    with c2:
        render_kpi_card("Forwards", int(counts.get("F", 0)), "Attack")
    with c3:
        render_kpi_card("Midfielders", int(counts.get("M", 0)), "Midfield")
    with c4:
        render_kpi_card("Defenders", int(counts.get("D", 0)), "Defense")
    with c5:
        render_kpi_card("Goalkeepers", int(counts.get("G", 0)), "GK")

    left, right = st.columns([1, 1.5])
    with left:
        labels = [POSITION_NAMES[p] for p in ["F", "M", "D", "G"]]
        vals = [int(counts.get(p, 0)) for p in ["F", "M", "D", "G"]]
        st.plotly_chart(donut_chart(labels, vals, f"{team} Squad Composition"), use_container_width=True)

    with right:
        st.subheader("Squad Roster & Minutes")
        st.dataframe(
            squad[["player_name", "position_name", "appearances", "minutesPlayed", "goals_per_90", "assists_per_90"]]
            .sort_values("minutesPlayed", ascending=False)
            .round(2),
            use_container_width=True,
            hide_index=True,
        )
