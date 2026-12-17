import streamlit as st
from utils.config import PALETTE


def inject_custom_css():
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            background-color: {PALETTE['bg_main']};
            color: {PALETTE['text_primary']};
        }}

        .stApp {{
            background-color: {PALETTE['bg_main']};
        }}

        section[data-testid="stSidebar"] {{
            background-color: {PALETTE['bg_sidebar']};
            border-right: 1px solid {PALETTE['border']};
        }}

        .block-container {{
            padding-top: 1.5rem;
            padding-bottom: 2rem;
            max-width: 1400px;
        }}

        .scout-card {{
            background-color: {PALETTE['bg_card']};
            border: 1px solid {PALETTE['border']};
            border-radius: 12px;
            padding: 16px 18px;
            margin-bottom: 12px;
            transition: border-color 0.15s ease;
        }}

        .scout-card:hover {{
            border-color: {PALETTE['accent']};
        }}

        .kpi-label {{
            font-size: 0.78rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: {PALETTE['text_secondary']};
            margin-bottom: 4px;
        }}

        .kpi-value {{
            font-size: 1.75rem;
            font-weight: 700;
            color: {PALETTE['text_primary']};
            line-height: 1.2;
        }}

        .kpi-caption {{
            font-size: 0.75rem;
            color: {PALETTE['text_secondary']};
            margin-top: 4px;
        }}

        .page-breadcrumb {{
            font-size: 0.75rem;
            font-weight: 600;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: {PALETTE['accent']};
            margin-bottom: 2px;
        }}

        .page-title {{
            font-size: 1.85rem;
            font-weight: 700;
            color: {PALETTE['text_primary']};
            margin: 0 0 4px 0;
        }}

        .page-subtitle {{
            font-size: 0.92rem;
            color: {PALETTE['text_secondary']};
            margin-bottom: 1.25rem;
        }}

        .nav-section-label {{
            font-size: 0.7rem;
            font-weight: 700;
            letter-spacing: 0.1em;
            text-transform: uppercase;
            color: {PALETTE['text_secondary']};
            margin: 14px 0 6px 4px;
        }}

        .badge-green {{
            display: inline-block;
            background-color: rgba(54, 211, 153, 0.14);
            color: {PALETTE['accent']};
            border: 1px solid rgba(54, 211, 153, 0.35);
            border-radius: 6px;
            padding: 2px 8px;
            font-size: 0.75rem;
            font-weight: 600;
        }}

        .badge-warn {{
            display: inline-block;
            background-color: rgba(233, 180, 76, 0.14);
            color: {PALETTE['warning']};
            border: 1px solid rgba(233, 180, 76, 0.35);
            border-radius: 6px;
            padding: 2px 8px;
            font-size: 0.75rem;
            font-weight: 600;
        }}

        .stButton > button {{
            background-color: {PALETTE['bg_card_alt']};
            color: {PALETTE['text_primary']};
            border: 1px solid {PALETTE['border']};
            border-radius: 8px;
            font-weight: 500;
        }}

        .stButton > button:hover {{
            border-color: {PALETTE['accent']};
            color: {PALETTE['accent']};
        }}

        .stButton > button[kind="primary"] {{
            background-color: {PALETTE['accent']};
            color: #0B0F0E;
            border: none;
            font-weight: 600;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header(breadcrumb: str, title: str, subtitle: str):
    st.markdown(
        f"""
        <div class="page-breadcrumb">{breadcrumb}</div>
        <div class="page-title">{title}</div>
        <div class="page-subtitle">{subtitle}</div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value, caption: str = "", icon: str = ""):
    prefix = f"{icon} " if icon else ""
    st.markdown(
        f"""
        <div class="scout-card">
            <div class="kpi-label">{prefix}{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-caption">{caption}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
