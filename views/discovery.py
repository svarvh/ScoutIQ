import streamlit as st
from components.styles import render_header
from utils.data_loader import load_position_data
from utils.config import FEATURES, METRIC_LABELS, POSITION_PLURALS
from database.shortlist_db import add_to_shortlist


def render():
    render_header(
        "SCOUTING / PLAYER DISCOVERY",
        "Player Discovery",
        "Explore the player database and identify potential recruitment targets.",
    )

    c1, c2, c3, c4 = st.columns([2, 1.2, 1.2, 0.8])
    search_query = c1.text_input("Search player by name", placeholder="e.g. Saka, Haaland, Rice...")
    pos = c2.selectbox("Position", ["F", "M", "D", "G"], format_func=lambda x: POSITION_PLURALS[x])
    df_pos = load_position_data(pos)
    teams = ["All Teams"] + sorted(df_pos["team_name"].unique().tolist())
    selected_team = c3.selectbox("Team", teams)
    if c4.button("Reset Filters", use_container_width=True):
        st.rerun()

    feats = FEATURES[pos]
    with st.expander("Advanced Filters", expanded=False):
        f1, f2 = st.columns(2)
        min_mins = f1.slider("Minimum Minutes Played", 0, int(df_pos["minutesPlayed"].max()), 450)
        max_mins = f2.slider("Maximum Minutes Played", 0, int(df_pos["minutesPlayed"].max()), int(df_pos["minutesPlayed"].max()))

        metric_filters = {}
        cols = st.columns(3)
        for idx, feat in enumerate(feats):
            max_val = float(df_pos[feat].max())
            metric_filters[feat] = cols[idx % 3].slider(
                f"Min {METRIC_LABELS.get(feat, feat)}",
                0.0,
                round(max_val, 2),
                0.0,
            )

    filtered = df_pos.copy()
    if search_query:
        filtered = filtered[filtered["player_name"].str.contains(search_query, case=False, na=False)]
    if selected_team != "All Teams":
        filtered = filtered[filtered["team_name"] == selected_team]
    filtered = filtered[(filtered["minutesPlayed"] >= min_mins) & (filtered["minutesPlayed"] <= max_mins)]
    for feat, min_v in metric_filters.items():
        if min_v > 0:
            filtered = filtered[filtered[feat] >= min_v]

    s1, s2 = st.columns([2, 1])
    sort_col = s1.selectbox("Sort by", ["minutesPlayed"] + feats, format_func=lambda x: "Minutes Played" if x == "minutesPlayed" else METRIC_LABELS.get(x, x))
    sort_asc = s2.radio("Order", ["Descending", "Ascending"], horizontal=True) == "Ascending"
    filtered = filtered.sort_values(sort_col, ascending=sort_asc)

    st.markdown(f"**{len(filtered)}** matching {POSITION_PLURALS[pos].lower()} found")

    display_cols = ["player_name", "team_name", "position", "minutesPlayed", "cluster"] + feats
    st.dataframe(filtered[display_cols].round(2), use_container_width=True, hide_index=True)

    if not filtered.empty:
        st.subheader("Quick Actions")
        a1, a2, a3 = st.columns([2, 1, 1])
        target_player = a1.selectbox("Select player for action", filtered["player_name"].tolist())
        if a2.button("Open Profile", type="primary", use_container_width=True):
            st.session_state["selected_player"] = target_player
            st.session_state["selected_pos"] = pos
            st.session_state["nav_page"] = "Player Profiles"
            st.rerun()
        if a3.button("Add to Shortlist", use_container_width=True):
            row = filtered[filtered["player_name"] == target_player].iloc[0]
            if add_to_shortlist(row["player_name"], row["team_name"], pos):
                st.toast(f"Added {target_player} to shortlist!", icon="✅")
            else:
                st.toast(f"{target_player} is already in your shortlist.", icon="ℹ️")
