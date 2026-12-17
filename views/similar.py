import numpy as np
import pandas as pd
import streamlit as st
from sklearn.neighbors import NearestNeighbors
from components.styles import render_header
from utils.data_loader import load_position_data, load_position_models
from utils.config import FEATURES, FEATURE_WEIGHTS, METRIC_LABELS, POSITION_NAMES, MIN_ELIGIBLE_MINUTES
from database.shortlist_db import add_to_shortlist


def render():
    render_header(
        "SCOUTING / SIMILAR PLAYERS",
        "Similar Player Recommendations (KNN)",
        "Find statistically similar players using scaled Euclidean distance. Lower distance means a closer statistical profile (not a probability).",
    )

    c1, c2 = st.columns([1, 2])
    pos = c1.selectbox("Position", ["F", "M", "D", "G"], format_func=lambda x: POSITION_NAMES[x])
    df_pos = load_position_data(pos)
    scaler, knn, _ = load_position_models(pos)
    feats = FEATURES[pos]

    player_name = c2.selectbox("Target Player", sorted(df_pos["player_name"].unique().tolist()))
    target_row = df_pos[df_pos["player_name"] == player_name].iloc[0]

    if target_row["minutesPlayed"] < MIN_ELIGIBLE_MINUTES:
        st.warning(f"{player_name} has only {int(target_row['minutesPlayed'])} minutes (< 450 mins). Per-90 stats may be inflated.")

    s1, s2, s3 = st.columns(3)
    n_recs = s1.slider("Number of Recommendations", 3, 10, 5)
    min_mins = s2.checkbox("Filter out < 450 mins", value=True)
    use_weights = s3.checkbox("Use position-specific feature weights", value=True)

    query_idx = df_pos[df_pos["player_name"] == player_name].index[0]
    X_scaled = scaler.transform(df_pos[feats])

    if use_weights:
        X_active = X_scaled * np.array(FEATURE_WEIGHTS[pos])
        active_knn = NearestNeighbors(n_neighbors=len(df_pos), metric="euclidean").fit(X_active)
        distances, indices = active_knn.kneighbors(X_active[query_idx].reshape(1, -1))
    else:
        X_active = X_scaled
        distances, indices = knn.kneighbors(X_scaled[query_idx].reshape(1, -1), n_neighbors=len(df_pos))

    recs = []
    rec_indices = []
    for dist, idx in zip(distances[0][1:], indices[0][1:]):
        cand = df_pos.iloc[idx]
        if min_mins and cand["minutesPlayed"] < MIN_ELIGIBLE_MINUTES:
            continue
        rec_indices.append((idx, float(dist)))
        recs.append({
            "Player": cand["player_name"],
            "Team": cand["team_name"],
            "Minutes": int(cand["minutesPlayed"]),
            "Eligible (450+)": "Yes" if cand["minutesPlayed"] >= MIN_ELIGIBLE_MINUTES else "Low Mins",
            "Euclidean Distance": round(float(dist), 3),
            **{METRIC_LABELS.get(f, f): round(float(cand[f]), 2) for f in feats},
        })
        if len(recs) >= n_recs:
            break

    st.dataframe(pd.DataFrame(recs), use_container_width=True, hide_index=True)

    if recs:
        st.subheader("Why is this player recommended?")
        selected_rec = st.selectbox("Inspect match explanation", [r["Player"] for r in recs])
        rec_row = df_pos[df_pos["player_name"] == selected_rec].iloc[0]
        rec_idx = df_pos[df_pos["player_name"] == selected_rec].index[0]

        diffs = np.abs(X_active[query_idx] - X_active[rec_idx])
        closest_order = np.argsort(diffs)[:3]
        closest_names = [METRIC_LABELS.get(feats[i], feats[i]) for i in closest_order]
        st.info(
            f"**{selected_rec}** closely matches **{player_name}** in: "
            f"**{closest_names[0]}**, **{closest_names[1]}**, and **{closest_names[2]}**."
        )

        comp = pd.DataFrame({
            "Metric": [METRIC_LABELS.get(f, f) for f in feats],
            player_name: [round(float(target_row[f]), 2) for f in feats],
            selected_rec: [round(float(rec_row[f]), 2) for f in feats],
        })
        st.dataframe(comp, use_container_width=True, hide_index=True)

        a1, a2 = st.columns(2)
        if a1.button(f"Open {selected_rec} Profile", use_container_width=True):
            st.session_state["selected_player"] = selected_rec
            st.session_state["selected_pos"] = pos
            st.session_state["nav_page"] = "Player Profiles"
            st.rerun()
        if a2.button(f"Add {selected_rec} to Shortlist", type="primary", use_container_width=True):
            if add_to_shortlist(rec_row["player_name"], rec_row["team_name"], pos):
                st.toast(f"Added {selected_rec} to shortlist!", icon="✅")
            else:
                st.toast(f"{selected_rec} is already shortlisted.", icon="ℹ️")
