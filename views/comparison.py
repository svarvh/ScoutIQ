import streamlit as st
import pandas as pd
from components.styles import render_header
from components.charts import radar_chart_compare
from utils.data_loader import load_position_data, compute_percentiles
from utils.config import FEATURES, METRIC_LABELS, POSITION_NAMES, MIN_ELIGIBLE_MINUTES


def render():
    render_header(
        "SCOUTING / PLAYER COMPARISON",
        "Head-to-Head Player Comparison",
        "Compare two players in the same position across per-90 metrics and positional percentiles.",
    )

    default_pos = st.session_state.get("compare_pos", "F")
    pos_list = ["F", "M", "D", "G"]
    pos = st.selectbox("Position", pos_list, index=pos_list.index(default_pos), format_func=lambda x: POSITION_NAMES[x])
    df_pos = load_position_data(pos)
    players = sorted(df_pos["player_name"].unique().tolist())

    default_p1 = st.session_state.get("compare_p1", players[0])
    if default_p1 not in players:
        default_p1 = players[0]

    c1, c_vs, c2 = st.columns([2, 0.4, 2])
    p1 = c1.selectbox("Player A", players, index=players.index(default_p1))
    c_vs.markdown("<div style='text-align:center;padding-top:28px;font-weight:700;color:#36D399;'>VS</div>", unsafe_allow_html=True)
    p2 = c2.selectbox("Player B", players, index=min(1, len(players) - 1))

    r1 = df_pos[df_pos["player_name"] == p1].iloc[0]
    r2 = df_pos[df_pos["player_name"] == p2].iloc[0]

    if abs(int(r1["minutesPlayed"]) - int(r2["minutesPlayed"])) > 900 or min(int(r1["minutesPlayed"]), int(r2["minutesPlayed"])) < MIN_ELIGIBLE_MINUTES:
        st.warning(
            f"Sample size note: {p1} has {int(r1['minutesPlayed'])} mins vs {p2} with {int(r2['minutesPlayed'])} mins. "
            "Large differences in playing time can skew per-90 comparisons."
        )

    feats = FEATURES[pos]
    pct1 = compute_percentiles(df_pos, r1, pos)
    pct2 = compute_percentiles(df_pos, r2, pos)

    st.plotly_chart(
        radar_chart_compare(feats, [pct1[f] for f in feats], [pct2[f] for f in feats], p1, p2),
        use_container_width=True,
    )

    rows = []
    for f in feats:
        v1, v2 = float(r1[f]), float(r2[f])
        diff = v1 - v2
        leader = p1 if diff > 0 else (p2 if diff < 0 else "Tie")
        rows.append({
            "Metric": METRIC_LABELS.get(f, f),
            p1: round(v1, 2),
            p2: round(v2, 2),
            "Difference": round(diff, 2),
            "Higher Value": leader,
        })

    st.subheader("Detailed Metric Comparison")
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
