# ⚽ ScoutIQ — Football Intelligence & Player Scouting Platform

![Python](https://img.shields.io/badge/Python-3.10%2B-36D399?style=flat-square&logo=python&logoColor=white)
![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-KNN%20%7C%20K--Means-36D399?style=flat-square&logo=scikit-learn&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-36D399?style=flat-square&logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-Interactive%20Charts-36D399?style=flat-square&logo=plotly&logoColor=white)

**ScoutIQ** is a Premier League football scouting and recruitment analytics platform built with Python, Scikit-learn, Pandas, Plotly, and Streamlit. Inspired by **Hudl StatsBomb**, **Wyscout**, and **FBref**, it combines per-90 statistical normalization, **K-Nearest Neighbors (KNN)** similarity search, and **K-Means** playing-style clustering in a dark-mode recruitment interface.

---

## ✨ Key Features

- **📊 Overview Dashboard**: Squad & position breakdown (`526` players across `4` positions), top attacking/defensive performers, and recently saved shortlist targets.
- **🔎 Player Discovery**: Dynamic multi-filter player database (name, position, club, minutes played, and position-specific per-90 sliders) with sorting and one-click shortlisting.
- **🪪 Player Profiles**: Scouting dossier with positional radar chart, horizontal percentile bars, and a user-configured **Recruitment Fit Score**.
- **⚖️ Head-to-Head Comparison**: Side-by-side radar and metric comparison with sample-size warnings for uneven playing time.
- **🧬 Similar Players (KNN)**: Position-specific Euclidean KNN recommendations with a **450-minute eligibility filter**, **feature weighting toggle**, and *"Why is this player recommended?"* breakdown.
- **🏟️ Squad Analysis**: Club-level squad composition donut chart and roster performance table.
- **🧩 Playing Styles (K-Means)**: Cluster distributions, heatmaps, 2D PCA projections, and Silhouette Score validation.
- **⭐ Scouting Shortlists**: Persistent **SQLite** watchlist with priorities, statuses, scouting notes, and CSV export.
- **📄 Scouting Reports**: Exportable player reports (CSV & Markdown) with statistical strengths and data limitations.
- **🧠 Model Insights**: Transparent documentation of the ML pipeline, evaluation metrics, and limitations.

---

## 🧠 Machine Learning Pipeline

```text
Raw Dataset (526 × 106)
  └──► Cleaning & Per-90 Normalization
        └──► Position Filtering (F: 101, M: 210, D: 177, G: 38)
              └──► Position-Specific StandardScaler
                    ├──► NearestNeighbors (metric="euclidean") ──► Similar Players
                    └──► KMeans (random_state=42, n_init=10)   ──► Playing Styles
```

| Position | Players | K-Means Clusters (K) | Silhouette Score |
| :--- | :---: | :---: | :---: |
| **Forwards (F)** | 101 | 4 | `0.266` |
| **Midfielders (M)** | 210 | 5 | `0.196` |
| **Defenders (D)** | 177 | 4 | `0.184` |
| **Goalkeepers (G)** | 38 | 3 | `0.436` |

### Known Limitations
- **Low-minute variance**: Players with `< 450` minutes can have inflated per-90 rates; ScoutIQ flags rather than silently discarding them.
- **Euclidean distance**: Measures statistical proximity, not tactical role or team possession context.
- **Overlapping styles**: Moderate outfield Silhouette Scores (`0.18–0.27`) reflect that football roles blend continuously.

---

## 📁 Project Structure

```text
scoutiq/
├── app.py                  # Streamlit application shell & navigation
├── inspect_data.py         # Data prep, feature engineering, KNN & K-Means training
├── requirements.txt        # Python dependencies
├── components/             # Custom dark-mode CSS & Plotly charts
├── views/                  # 10 modular dashboard pages
├── utils/                  # Config, cached data & model loaders
├── database/               # SQLite shortlist persistence
├── models/                 # Saved StandardScaler, KNN, and KMeans (.joblib)
└── data/processed/         # Position-specific per-90 datasets (.csv)
```

---

## 🚀 Run Locally

```bash
git clone https://github.com/svarvh/ScoutIQ.git
cd ScoutIQ
pip install -r requirements.txt
streamlit run app.py
```
