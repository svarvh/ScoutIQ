import streamlit as st
import pandas as pd
from components.styles import render_header
from utils.config import SILHOUETTE_SCORES


def render():
    render_header(
        "ANALYTICS / MODEL INSIGHTS",
        "Machine Learning Pipeline & Evaluation",
        "Technical overview of ScoutIQ's feature engineering, KNN similarity, K-Means clustering, and limitations.",
    )

    st.markdown(
        """
        <div class="scout-card" style="text-align:center;font-weight:600;">
            Raw Dataset (526×106) &nbsp;→&nbsp; Cleaning &nbsp;→&nbsp; Per-90 Features &nbsp;→&nbsp; Position Filtering &nbsp;→&nbsp; StandardScaler &nbsp;→&nbsp; KNN / K-Means &nbsp;→&nbsp; Dashboard
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("1. Per-90 Normalization & StandardScaler")
        st.write(
            "Outfield statistics are divided by `minutesPlayed` and multiplied by `90` so starters and substitutes "
            "can be compared on an equal time basis. Each position uses its own `StandardScaler` (zero mean, unit variance) "
            "so high-volume stats like passes don't dominate low-volume stats like goals."
        )
        st.subheader("2. KNN Similarity (NearestNeighbors)")
        st.write(
            "Separate Euclidean KNN models are trained for Forwards, Midfielders, Defenders, and Goalkeepers. "
            "Lower Euclidean distance indicates a closer statistical profile—it is not a probability or percentage match."
        )

    with c2:
        st.subheader("3. K-Means Clustering & Silhouette Scores")
        st.write(
            "K-Means (`random_state=42`, `n_init=10`) groups players by statistical style, with `K` chosen via the Elbow Method. "
            "Silhouette Score ranges from `-1` to `+1`; moderate scores (`0.18–0.27` for outfielders) reflect that football roles overlap continuously."
        )
        sil_df = pd.DataFrame({
            "Position": ["Forwards (K=4)", "Midfielders (K=5)", "Defenders (K=4)", "Goalkeepers (K=3)"],
            "Silhouette Score": [SILHOUETTE_SCORES["F"], SILHOUETTE_SCORES["M"], SILHOUETTE_SCORES["D"], SILHOUETTE_SCORES["G"]],
        })
        st.dataframe(sil_df, use_container_width=True, hide_index=True)

    st.subheader("4. Key Limitations")
    st.markdown(
        """
        - **Low-minute variance**: Players with `< 450` minutes can have inflated per-90 rates.
        - **Euclidean distance**: Treats all scaled features equally unless domain weights are applied.
        - **Tactical context**: Statistical similarity does not guarantee tactical or role compatibility.
        """
    )
