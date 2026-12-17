# ScoutIQ — Football Intelligence & Player Scouting Platform

ScoutIQ is a machine learning football scouting platform built with Python, Scikit-learn, Pandas, and Streamlit. It analyzes Premier League player statistics to recommend statistically similar players, compare profiles, and cluster players by playing style.

## Features
- **Home**: Dataset overview and position breakdown (`101` Forwards, `210` Midfielders, `177` Defenders, `38` Goalkeepers).
- **Player Analytics**: Individual per-90 (or goalkeeper) metrics, minutes played, and playing-style cluster.
- **Player Comparison**: Side-by-side statistical comparison for any two players in the same position.
- **Similar Player Recommendations**: Euclidean KNN similarity search with optional **position-specific feature weighting** and a **450-minute eligibility filter** (with explicit low-minute warnings).
- **Player Clustering**: K-Means playing-style clusters with cluster counts and cluster-wise average statistics.

## Methodology
1. **Dataset & Feature Engineering**:
   - Uses Premier League player statistics (`526` players, `106` columns).
   - Outfield stats are normalized to **per-90 minutes** (`stat / minutesPlayed * 90`) to fairly compare players with different playing time.
   - Players with `< 450` minutes are flagged rather than silently discarded, preventing inflated per-90 rates from distorting recommendations.
2. **Scaling & KNN Similarity**:
   - Position-specific `StandardScaler` normalizes features to zero mean and unit variance.
   - `NearestNeighbors(metric="euclidean")` finds closest statistical matches, with optional position-specific feature weights.
3. **K-Means Clustering & Validation**:
   - `KMeans(random_state=42, n_init=10)` with `K` selected via the **Elbow Method** (`F=4`, `M=5`, `D=4`, `G=3`).
   - Evaluated using **Silhouette Score** (`F: 0.266`, `M: 0.196`, `D: 0.184`, `G: 0.436`).

## Limitations
- **Low-minute variance**: Players with `< 450` minutes can have extreme per-90 values.
- **Unweighted Euclidean distance**: Without feature weighting, all stats contribute equally; even with weights, tactical context (team possession, role) is not captured.
- **Continuous styles**: Football roles blend together, which is reflected in moderate Silhouette Scores (`0.18–0.27` for outfielders).

## Setup & Run Locally
```bash
pip install -r requirements.txt
python3 inspect_data.py   # Trains models & saves artifacts to models/ and data/processed/
streamlit run app.py      # Launches the dashboard
```

## Deployment (Streamlit Community Cloud)
1. Push this repository to GitHub (including `app.py`, `requirements.txt`, `models/`, and `data/processed/`).
2. Go to [share.streamlit.io](https://share.streamlit.io), connect your GitHub repo, and set `app.py` as the main file.
3. Click **Deploy**.
