import pandas as pd

df=pd.read_csv('data/raw/premier_league_complete_stats_until35thGameDayOnSeason2025-26.csv')

print(df.shape)
print(df.info())
print(df.head())
print(df.columns.tolist()) #inspect all columns

#to check missing values
missing=df.isnull().sum()

# Show only columns that have missing values
print(missing[missing > 0].sort_values(ascending=False))


#below are the result
#goalsPrevented     489
#expectedGoals       88
#expectedAssists      5

print(df.groupby("position")["goalsPrevented"].apply(
    lambda x: x.isnull().sum()
))

print("Missing positions:")
print(df["position"].isnull().sum())

print("\nMissing goalsPrevented by position:")
print(
    df.groupby("position", dropna=False)["goalsPrevented"]
    .apply(lambda x: x.isnull().sum())
)

print(df["position"].value_counts(dropna=False))

print("\nUnique positions:")
print(df["position"].unique())

print("\nTotal rows:", len(df))

print("Total rows:", len(df))
print("Position counts:")
print(df["position"].value_counts(dropna=False))

print("\nSum of position counts:")
print(df["position"].value_counts(dropna=False).sum())

#step 6 understanding missing values

print(
    df.groupby("position")["goalsPrevented"]
    .agg(["count", lambda x: x.isnull().sum()])
)

#check duplicate playersprint("Duplicate player names:")
print(df["player_name"].duplicated().sum())

print("\nDuplicate player records:")
print(df.duplicated(subset=["player_name", "team_name"]).sum())

#Our initial data inspection is almost complete
#Step 8 — Feature engineering (important)
# Step 8 & 9 - Feature engineering

stats = [
    "goals",
    "assists",
    "totalShots",
    "keyPasses",
    "accuratePasses",
    "tackles",
    "interceptions",
    "successfulDribbles",
    "ballRecovery",
    "clearances",
    "outfielderBlocks",
    "aerialDuelsWon"
]

# Calculate per-90 statistics
per_90 = df[stats].div(
    df["minutesPlayed"].replace(0, pd.NA),
    axis=0
) * 90

# Rename columns
per_90.columns = [col + "_per_90" for col in stats]

# Add new columns to original DataFrame
df = pd.concat([df, per_90], axis=1)

# Display results
print(df[[
    "player_name",
    "goals",
    "minutesPlayed",
    "goals_per_90",
    "assists_per_90",
    "totalShots_per_90"
]].head(10))

print("Players with zero minutes:")
print((df["minutesPlayed"] == 0).sum())

print("\nMissing per-90 values:")
print(df[[col + "_per_90" for col in stats]].isnull().sum())

# Filter forwards
forwards = df[df["position"] == "F"].copy()

print("Total forwards:", len(forwards))

print(forwards[[
    "player_name",
    "team_name",
    "goals_per_90",
    "assists_per_90",
    "totalShots_per_90",
    "keyPasses_per_90",
    "successfulDribbles_per_90"
]].head(10))

forward_features = [
    "goals_per_90",
    "assists_per_90",
    "totalShots_per_90",
    "keyPasses_per_90",
    "successfulDribbles_per_90"
]

X_forwards = forwards[forward_features]

print("Feature matrix shape:", X_forwards.shape)
print(X_forwards.head())


#feature scaling
from sklearn.preprocessing import StandardScaler

scaler = StandardScaler()

X_scaled = scaler.fit_transform(X_forwards)

print("Scaled features:")
print(X_scaled[:5])



#KNN MODEL
from sklearn.neighbors import NearestNeighbors
knn = NearestNeighbors(
    n_neighbors=6, #Find six closest players.
    metric="euclidean" #metric="euclidean": Measure straight-line distance between player statistics.
)

knn.fit(X_scaled) #Store the player feature data so KNN can search through it.

def recommend_players(player_name, n=5):

    if player_name not in forwards["player_name"].values:
        print("Player not found!")
        return

    player_index = forwards[
        forwards["player_name"] == player_name
    ].index[0]

    query_index = list(forwards.index).index(player_index)

    query = X_scaled[query_index].reshape(1, -1)

    distances, indices = knn.kneighbors(
        query,
        n_neighbors=n + 1
    )

    print(f"\nPlayers similar to {player_name}:\n")

    for i in range(1, len(indices[0])):

        player = forwards.iloc[indices[0][i]]

        print(
            player["player_name"],
            "| Team:", player["team_name"],
            "| Distance:", round(distances[0][i], 3),
            "| Goals/90:", round(player["goals_per_90"], 2),
            "| Assists/90:", round(player["assists_per_90"], 2),
            "| Shots/90:", round(player["totalShots_per_90"], 2)
        )


recommend_players("Bukayo Saka", 5)
recommend_players("Erling Haaland", 5)

# MIDFIELDER RECOMMENDATION MODEL

midfielders = df[df["position"] == "M"].copy()

midfielder_features = [
    "goals_per_90",
    "assists_per_90",
    "keyPasses_per_90",
    "accuratePasses_per_90",
    "tackles_per_90",
    "interceptions_per_90",
    "ballRecovery_per_90"
]

X_midfielders = midfielders[midfielder_features]

mid_scaler = StandardScaler()
X_mid_scaled = mid_scaler.fit_transform(X_midfielders)

mid_knn = NearestNeighbors(
    n_neighbors=6,
    metric="euclidean"
)

mid_knn.fit(X_mid_scaled)

print("\nMidfielder model ready!")
print("Total midfielders:", len(midfielders))

def recommend_midfielders(player_name, n=5):

    if player_name not in midfielders["player_name"].values:
        print("Midfielder not found!")
        return

    player_index = midfielders[
        midfielders["player_name"] == player_name
    ].index[0]

    query_index = list(midfielders.index).index(player_index)

    query = X_mid_scaled[query_index].reshape(1, -1)

    distances, indices = mid_knn.kneighbors(
        query,
        n_neighbors=n + 1
    )

    print(f"\nMidfielders similar to {player_name}:\n")

    for i in range(1, len(indices[0])):

        player = midfielders.iloc[indices[0][i]]

        print(
            player["player_name"],
            "| Team:", player["team_name"],
            "| Distance:", round(distances[0][i], 3),
            "| Goals/90:", round(player["goals_per_90"], 2),
            "| Assists/90:", round(player["assists_per_90"], 2),
            "| Key Passes/90:", round(player["keyPasses_per_90"], 2)
        )


recommend_midfielders("Declan Rice", 5)

# DEFENDER RECOMMENDATION MODEL

defenders = df[df["position"] == "D"].copy()

defender_features = [
    "tackles_per_90",
    "interceptions_per_90",
    "clearances_per_90",
    "outfielderBlocks_per_90",
    "aerialDuelsWon_per_90",
    "ballRecovery_per_90",
    "accuratePasses_per_90"
]

X_defenders = defenders[defender_features]

def_scaler = StandardScaler()
X_def_scaled = def_scaler.fit_transform(X_defenders)

def_knn = NearestNeighbors(
    n_neighbors=6,
    metric="euclidean"
)

def_knn.fit(X_def_scaled)

print("\nDefender model ready!")
print("Total defenders:", len(defenders))

# Goalkeeper model

goalkeepers = df[df["position"] == "G"].copy()

gk_features = [
    "saves",
    "savedShotsFromInsideTheBox",
    "savedShotsFromOutsideTheBox",
    "cleanSheet",
    "highClaims",
    "punches",
    "penaltySave"
]

# Replace missing values
goalkeepers[gk_features] = goalkeepers[gk_features].fillna(0)

# Remove goalkeepers with no playing time
goalkeepers = goalkeepers[goalkeepers["minutesPlayed"] > 0]

# Scale features
X_gk = goalkeepers[gk_features]

scaler_gk = StandardScaler()
X_gk_scaled = scaler_gk.fit_transform(X_gk)

# Train KNN
gk_knn = NearestNeighbors(
    n_neighbors=6,
    metric="euclidean"
)

gk_knn.fit(X_gk_scaled)

print("\nGoalkeeper model ready!")
print("Total goalkeepers:", len(goalkeepers))

from sklearn.cluster import KMeans
import matplotlib.pyplot as plt

# Test different numbers of clusters
inertia = []

for k in range(1, 11):
    model = KMeans(
        n_clusters=k,
        random_state=42,
        n_init=10
    )

    model.fit(X_scaled)
    inertia.append(model.inertia_)

# Plot the Elbow Method
plt.plot(range(1, 11), inertia, marker="o")
plt.xlabel("Number of Clusters (K)")
plt.ylabel("Inertia")
plt.title("Elbow Method - Forward Players")
plt.show()

# Train K-Means with 4 clusters

kmeans = KMeans(
    n_clusters=4,
    random_state=42,
    n_init=10
)

forwards["cluster"] = kmeans.fit_predict(X_scaled)

print("\nForward player clusters:")
print(
    forwards[
        ["player_name", "team_name", "position", "cluster"]
    ].sort_values("cluster").to_string(index=False)
)

print("\nPlayers in each forward cluster:")
print(forwards["cluster"].value_counts().sort_index())

print("\nForward cluster average statistics:")
print(forwards.groupby("cluster")[forward_features].mean().round(2))


def run_elbow_method(X_data, title):
    inertia = []
    for k in range(1, 11):
        model = KMeans(
            n_clusters=k,
            random_state=42,
            n_init=10
        )
        model.fit(X_data)
        inertia.append(model.inertia_)

    plt.figure()
    plt.plot(range(1, 11), inertia, marker="o")
    plt.xlabel("Number of Clusters (K)")
    plt.ylabel("Inertia")
    plt.title(title)
    plt.show()


# Midfielder K-Means Clustering (Elbow Method -> K=5)
run_elbow_method(X_mid_scaled, "Elbow Method - Midfielders")

mid_kmeans = KMeans(
    n_clusters=5,
    random_state=42,
    n_init=10
)
midfielders["cluster"] = mid_kmeans.fit_predict(X_mid_scaled)

print("\nMidfielder player clusters:")
print(
    midfielders[
        ["player_name", "team_name", "position", "cluster"]
    ].sort_values("cluster").to_string(index=False)
)

print("\nPlayers in each midfielder cluster:")
print(midfielders["cluster"].value_counts().sort_index())

print("\nMidfielder cluster average statistics:")
print(midfielders.groupby("cluster")[midfielder_features].mean().round(2))


# Defender K-Means Clustering (Elbow Method -> K=4)
run_elbow_method(X_def_scaled, "Elbow Method - Defenders")

def_kmeans = KMeans(
    n_clusters=4,
    random_state=42,
    n_init=10
)
defenders["cluster"] = def_kmeans.fit_predict(X_def_scaled)

print("\nDefender player clusters:")
print(
    defenders[
        ["player_name", "team_name", "position", "cluster"]
    ].sort_values("cluster").to_string(index=False)
)

print("\nPlayers in each defender cluster:")
print(defenders["cluster"].value_counts().sort_index())

print("\nDefender cluster average statistics:")
print(defenders.groupby("cluster")[defender_features].mean().round(2))


# Goalkeeper K-Means Clustering (Elbow Method -> K=3)
run_elbow_method(X_gk_scaled, "Elbow Method - Goalkeepers")

gk_kmeans = KMeans(
    n_clusters=3,
    random_state=42,
    n_init=10
)
goalkeepers["cluster"] = gk_kmeans.fit_predict(X_gk_scaled)

print("\nGoalkeeper player clusters:")
print(
    goalkeepers[
        ["player_name", "team_name", "position", "cluster"]
    ].sort_values("cluster").to_string(index=False)
)

print("\nPlayers in each goalkeeper cluster:")
print(goalkeepers["cluster"].value_counts().sort_index())

print("\nGoalkeeper cluster average statistics:")
print(goalkeepers.groupby("cluster")[gk_features].mean().round(2))


# ==========================================
# PHASE A — MODEL EVALUATION
# ==========================================
from sklearn.metrics import silhouette_score

def recommend_defenders(player_name, n=5):
    if player_name not in defenders["player_name"].values:
        print("Defender not found!")
        return
    player_index = defenders[defenders["player_name"] == player_name].index[0]
    query_index = list(defenders.index).index(player_index)
    query = X_def_scaled[query_index].reshape(1, -1)
    distances, indices = def_knn.kneighbors(query, n_neighbors=n + 1)
    print(f"\nDefenders similar to {player_name}:\n")
    for i in range(1, len(indices[0])):
        player = defenders.iloc[indices[0][i]]
        print(
            player["player_name"],
            "| Team:", player["team_name"],
            "| Distance:", round(distances[0][i], 3),
            "| Tackles/90:", round(player["tackles_per_90"], 2),
            "| Interceptions/90:", round(player["interceptions_per_90"], 2),
            "| Passes/90:", round(player["accuratePasses_per_90"], 2)
        )


def recommend_goalkeepers(player_name, n=5):
    if player_name not in goalkeepers["player_name"].values:
        print("Goalkeeper not found!")
        return
    player_index = goalkeepers[goalkeepers["player_name"] == player_name].index[0]
    query_index = list(goalkeepers.index).index(player_index)
    query = X_gk_scaled[query_index].reshape(1, -1)
    distances, indices = gk_knn.kneighbors(query, n_neighbors=n + 1)
    print(f"\nGoalkeepers similar to {player_name}:\n")
    for i in range(1, len(indices[0])):
        player = goalkeepers.iloc[indices[0][i]]
        print(
            player["player_name"],
            "| Team:", player["team_name"],
            "| Distance:", round(distances[0][i], 3),
            "| Saves:", int(player["saves"]),
            "| Clean Sheets:", int(player["cleanSheet"])
        )


recommend_defenders("William Saliba", 5)
recommend_goalkeepers("David Raya", 5)

print("\n--- Clustering Validation (Silhouette Score) ---")
print(f"Forwards (K=4):    {silhouette_score(X_scaled, forwards['cluster']):.3f}")
print(f"Midfielders (K=5): {silhouette_score(X_mid_scaled, midfielders['cluster']):.3f}")
print(f"Defenders (K=4):   {silhouette_score(X_def_scaled, defenders['cluster']):.3f}")
print(f"Goalkeepers (K=3): {silhouette_score(X_gk_scaled, goalkeepers['cluster']):.3f}")

print("\n--- Low-Minute Players (< 450 mins) ---")
for pos_name, pos_df in [("Forwards", forwards), ("Midfielders", midfielders), ("Defenders", defenders), ("Goalkeepers", goalkeepers)]:
    print(f"{pos_name}: {(pos_df['minutesPlayed'] < 450).sum()} / {len(pos_df)} players have < 450 minutes")


# ==========================================
# PHASE B — SAVE TRAINED COMPONENTS
# ==========================================
import os
import joblib

os.makedirs("models", exist_ok=True)
os.makedirs("data/processed", exist_ok=True)

artifacts = {
    "F": (forwards, scaler, knn, kmeans),
    "M": (midfielders, mid_scaler, mid_knn, mid_kmeans),
    "D": (defenders, def_scaler, def_knn, def_kmeans),
    "G": (goalkeepers, scaler_gk, gk_knn, gk_kmeans),
}

for pos, (pos_df, pos_scaler, pos_knn, pos_kmeans) in artifacts.items():
    pos_df.to_csv(f"data/processed/players_{pos}.csv", index=False)
    joblib.dump(pos_scaler, f"models/scaler_{pos}.joblib")
    joblib.dump(pos_knn, f"models/knn_{pos}.joblib")
    joblib.dump(pos_kmeans, f"models/kmeans_{pos}.joblib")

print("\nSaved all scalers, KNN models, K-Means models to models/ and processed CSVs to data/processed/.")