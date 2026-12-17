import os
import joblib
import pandas as pd
import streamlit as st
from utils.config import FEATURES, POSITION_NAMES


@st.cache_data
def load_position_data(pos: str) -> pd.DataFrame:
    path = f"data/processed/players_{pos}.csv"
    if not os.path.exists(path):
        raise FileNotFoundError(f"Processed dataset not found: {path}. Run inspect_data.py first.")
    df = pd.read_csv(path)
    df["position_name"] = POSITION_NAMES.get(pos, pos)
    return df


@st.cache_data
def load_all_players() -> pd.DataFrame:
    frames = [load_position_data(pos) for pos in ["F", "M", "D", "G"]]
    return pd.concat(frames, ignore_index=True)


@st.cache_resource
def load_position_models(pos: str):
    scaler_path = f"models/scaler_{pos}.joblib"
    knn_path = f"models/knn_{pos}.joblib"
    kmeans_path = f"models/kmeans_{pos}.joblib"
    for p in (scaler_path, knn_path, kmeans_path):
        if not os.path.exists(p):
            raise FileNotFoundError(f"Model file not found: {p}. Run inspect_data.py first.")
    return joblib.load(scaler_path), joblib.load(knn_path), joblib.load(kmeans_path)


def compute_percentiles(df_pos: pd.DataFrame, player_row: pd.Series, pos: str) -> dict:
    feats = FEATURES[pos]
    percentiles = {}
    for f in feats:
        val = player_row[f]
        pct = (df_pos[f] <= val).mean() * 100.0
        percentiles[f] = round(float(pct), 1)
    return percentiles
