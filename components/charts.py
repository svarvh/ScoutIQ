import plotly.graph_objects as go
import plotly.express as px
from utils.config import PALETTE, METRIC_LABELS


def _base_layout(fig: go.Figure, title: str = "", height: int = 340) -> go.Figure:
    fig.update_layout(
        title=dict(text=title, font=dict(size=14, color=PALETTE["text_primary"])),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color=PALETTE["text_secondary"], size=12),
        height=height,
        margin=dict(l=20, r=20, t=40 if title else 20, b=20),
        xaxis=dict(gridcolor=PALETTE["border"], zerolinecolor=PALETTE["border"]),
        yaxis=dict(gridcolor=PALETTE["border"], zerolinecolor=PALETTE["border"]),
    )
    return fig


def bar_chart_horizontal(labels, values, title: str = "", height: int = 320) -> go.Figure:
    fig = go.Figure(
        go.Bar(
            x=values,
            y=labels,
            orientation="h",
            marker=dict(color=PALETTE["accent"], line=dict(width=0)),
        )
    )
    _base_layout(fig, title=title, height=height)
    fig.update_yaxes(autorange="reversed")
    return fig


def donut_chart(labels, values, title: str = "", height: int = 320) -> go.Figure:
    colors = [PALETTE["accent"], PALETTE["accent_light"], "#2A9D8F", "#52796F"]
    fig = go.Figure(
        go.Pie(
            labels=labels,
            values=values,
            hole=0.58,
            marker=dict(colors=colors[: len(labels)], line=dict(color=PALETTE["bg_card"], width=2)),
            textinfo="label+value",
            textfont=dict(color=PALETTE["text_primary"]),
        )
    )
    _base_layout(fig, title=title, height=height)
    fig.update_layout(showlegend=False)
    return fig


def radar_chart_single(categories, values, player_name: str, height: int = 360) -> go.Figure:
    cats = [METRIC_LABELS.get(c, c) for c in categories]
    fig = go.Figure(
        go.Scatterpolar(
            r=list(values) + [values[0]],
            theta=cats + [cats[0]],
            fill="toself",
            fillcolor="rgba(54, 211, 153, 0.20)",
            line=dict(color=PALETTE["accent"], width=2),
            name=player_name,
        )
    )
    fig.update_layout(
        polar=dict(
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(visible=True, range=[0, 100], gridcolor=PALETTE["border"], tickfont=dict(size=10)),
            angularaxis=dict(gridcolor=PALETTE["border"], tickfont=dict(size=11, color=PALETTE["text_primary"])),
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color=PALETTE["text_secondary"]),
        height=height,
        margin=dict(l=40, r=40, t=30, b=30),
        showlegend=False,
    )
    return fig


def radar_chart_compare(categories, vals_a, vals_b, name_a: str, name_b: str, height: int = 380) -> go.Figure:
    cats = [METRIC_LABELS.get(c, c) for c in categories]
    fig = go.Figure()
    fig.add_trace(
        go.Scatterpolar(
            r=list(vals_a) + [vals_a[0]],
            theta=cats + [cats[0]],
            fill="toself",
            fillcolor="rgba(54, 211, 153, 0.20)",
            line=dict(color=PALETTE["accent"], width=2),
            name=name_a,
        )
    )
    fig.add_trace(
        go.Scatterpolar(
            r=list(vals_b) + [vals_b[0]],
            theta=cats + [cats[0]],
            fill="toself",
            fillcolor="rgba(233, 180, 76, 0.18)",
            line=dict(color=PALETTE["warning"], width=2),
            name=name_b,
        )
    )
    fig.update_layout(
        polar=dict(
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(visible=True, range=[0, 100], gridcolor=PALETTE["border"], tickfont=dict(size=10)),
            angularaxis=dict(gridcolor=PALETTE["border"], tickfont=dict(size=11, color=PALETTE["text_primary"])),
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color=PALETTE["text_primary"]),
        height=height,
        margin=dict(l=40, r=40, t=30, b=30),
        legend=dict(orientation="h", yanchor="bottom", y=-0.15, xanchor="center", x=0.5),
    )
    return fig


def cluster_heatmap(cluster_means_df, title: str = "Cluster Average Statistics", height: int = 320) -> go.Figure:
    z = cluster_means_df.values
    x = [METRIC_LABELS.get(c, c) for c in cluster_means_df.columns]
    y = [f"Cluster {i}" for i in cluster_means_df.index]
    fig = go.Figure(
        go.Heatmap(
            z=z,
            x=x,
            y=y,
            colorscale=[[0, PALETTE["bg_card"]], [1, PALETTE["accent"]]],
            text=cluster_means_df.round(2).values,
            texttemplate="%{text}",
            showscale=False,
        )
    )
    _base_layout(fig, title=title, height=height)
    return fig
