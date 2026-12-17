import streamlit as st
import pandas as pd
from components.styles import render_header
from components.charts import radar_chart_single
from utils.data_loader import load_position_data, compute_percentiles
from utils.config import FEATURES, METRIC_LABELS, POSITION_NAMES, MIN_ELIGIBLE_MINUTES


def render():
    render_header(
        "REPORTING / SCOUTING REPORTS",
        "Player Scouting Report Generator",
        "Generate structured statistical scouting reports with positional percentiles and exportable summaries.",
    )

    default_pos = st.session_state.get("report_pos", "F")
    pos_list = ["F", "M", "D", "G"]
    c1, c2 = st.columns([1, 2])
    pos = c1.selectbox("Position", pos_list, index=pos_list.index(default_pos), format_func=lambda x: POSITION_NAMES[x])
    df_pos = load_position_data(pos)
    players = sorted(df_pos["player_name"].unique().tolist())

    default_player = st.session_state.get("report_player", players[0])
    if default_player not in players:
        default_player = players[0]
    player_name = c2.selectbox("Select Player", players, index=players.index(default_player))

    row = df_pos[df_pos["player_name"] == player_name].iloc[0]
    feats = FEATURES[pos]
    pcts = compute_percentiles(df_pos, row, pos)

    st.subheader(f"Scouting Report: {row['player_name']} ({row['team_name']})")
    st.caption(f"Position: {POSITION_NAMES[pos]} | Appearances: {int(row['appearances'])} | Minutes: {int(row['minutesPlayed'])} | Cluster: {int(row['cluster'])}")

    if row["minutesPlayed"] < MIN_ELIGIBLE_MINUTES:
        st.warning("Low-minute sample (< 450 minutes). Per-90 metrics may be inflated.")

    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(radar_chart_single(feats, [pcts[f] for f in feats], player_name), use_container_width=True)
    with col2:
        table_df = pd.DataFrame({
            "Metric": [METRIC_LABELS.get(f, f) for f in feats],
            "Value": [round(float(row[f]), 2) for f in feats],
            "Positional Percentile": [f"{pcts[f]:.1f}%" for f in feats],
        })
        st.dataframe(table_df, use_container_width=True, hide_index=True)

    strengths = [METRIC_LABELS.get(f, f) for f in feats if pcts[f] >= 75]
    areas = [METRIC_LABELS.get(f, f) for f in feats if pcts[f] < 40]
    st.markdown(f"**Statistical Strengths (>= 75th pct):** {', '.join(strengths) if strengths else 'None above 75th percentile'}")
    st.markdown(f"**Lower-Percentile Metrics (< 40th pct):** {', '.join(areas) if areas else 'None below 40th percentile'}")
    st.caption("Limitations: Based strictly on Premier League 2025/26 matchday 35 player-level stats. Does not capture tactical role, team possession, or injury history.")

    md_report = f"""# ScoutIQ Scouting Report: {row['player_name']}
- **Club:** {row['team_name']}
- **Position:** {POSITION_NAMES[pos]}
- **Appearances:** {int(row['appearances'])}
- **Minutes Played:** {int(row['minutesPlayed'])}
- **Cluster:** {int(row['cluster'])}

## Statistical Profile
{table_df.to_markdown(index=False)}
"""
    d1, d2 = st.columns(2)
    d1.download_button("Download CSV", table_df.to_csv(index=False).encode("utf-8"), f"{player_name}_report.csv", "text/csv", use_container_width=True)
    d2.download_button("Download Markdown Report", md_report.encode("utf-8"), f"{player_name}_report.md", "text/markdown", use_container_width=True)
