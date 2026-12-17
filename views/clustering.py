import streamlit as st
import plotly.express as px
from sklearn.decomposition import PCA
from components.styles import render_header, render_kpi_card
from components.charts import bar_chart_horizontal, cluster_heatmap
from utils.data_loader import load_position_data, load_position_models
from utils.config import FEATURES, POSITION_PLURALS, SILHOUETTE_SCORES, PALETTE


def render():
    render_header(
        "ANALYTICS / PLAYING STYLES",
        "Player Clustering (K-Means)",
        "Statistical playing-style groupings. Clusters are data-driven groupings, not definitive tactical roles.",
    )

    pos = st.selectbox("Position", ["F", "M", "D", "G"], format_func=lambda x: POSITION_PLURALS[x])
    df_pos = load_position_data(pos)
    scaler, _, kmeans = load_position_models(pos)
    feats = FEATURES[pos]

    c1, c2, c3 = st.columns(3)
    with c1:
        render_kpi_card("Clusters (K)", kmeans.n_clusters, "Selected via Elbow Method")
    with c2:
        render_kpi_card("Silhouette Score", SILHOUETTE_SCORES[pos], "Low scores = overlapping styles")
    with c3:
        render_kpi_card("Players Analysed", len(df_pos), POSITION_PLURALS[pos])

    col1, col2 = st.columns(2)
    with col1:
        counts = df_pos["cluster"].value_counts().sort_index()
        st.plotly_chart(
            bar_chart_horizontal([f"Cluster {i}" for i in counts.index], counts.values.tolist(), "Players per Cluster"),
            use_container_width=True,
        )
    with col2:
        means = df_pos.groupby("cluster")[feats].mean()
        st.plotly_chart(cluster_heatmap(means, "Cluster Average Statistics"), use_container_width=True)

    # 2D PCA Scatter
    X_scaled = scaler.transform(df_pos[feats])
    coords = PCA(n_components=2, random_state=42).fit_transform(X_scaled)
    pca_df = df_pos[["player_name", "team_name", "minutesPlayed", "cluster"]].copy()
    pca_df["PCA 1"] = coords[:, 0]
    pca_df["PCA 2"] = coords[:, 1]
    pca_df["Cluster"] = pca_df["cluster"].astype(str)

    fig = px.scatter(
        pca_df,
        x="PCA 1",
        y="PCA 2",
        color="Cluster",
        hover_data=["player_name", "team_name", "minutesPlayed"],
        title="2D PCA Projection of Player Clusters",
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=PALETTE["text_secondary"]),
        xaxis=dict(gridcolor=PALETTE["border"]),
        yaxis=dict(gridcolor=PALETTE["border"]),
    )
    st.plotly_chart(fig, use_container_width=True)

    selected_cluster = st.selectbox("Inspect Players in Cluster", sorted(df_pos["cluster"].unique().tolist()))
    st.dataframe(
        df_pos[df_pos["cluster"] == selected_cluster][["player_name", "team_name", "minutesPlayed"] + feats].round(2),
        use_container_width=True,
        hide_index=True,
    )
