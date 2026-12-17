PALETTE = {
    "bg_main": "#0B0F0E",
    "bg_sidebar": "#101614",
    "bg_card": "#151C19",
    "bg_card_alt": "#1B2420",
    "accent": "#36D399",
    "accent_light": "#7EE7B5",
    "text_primary": "#F4F7F5",
    "text_secondary": "#9AA8A0",
    "border": "#29352F",
    "warning": "#E9B44C",
    "error": "#E56B6F",
}

POSITION_NAMES = {
    "F": "Forward",
    "M": "Midfielder",
    "D": "Defender",
    "G": "Goalkeeper",
}

POSITION_PLURALS = {
    "F": "Forwards",
    "M": "Midfielders",
    "D": "Defenders",
    "G": "Goalkeepers",
}

FEATURES = {
    "F": [
        "goals_per_90",
        "assists_per_90",
        "totalShots_per_90",
        "keyPasses_per_90",
        "successfulDribbles_per_90",
    ],
    "M": [
        "goals_per_90",
        "assists_per_90",
        "keyPasses_per_90",
        "accuratePasses_per_90",
        "tackles_per_90",
        "interceptions_per_90",
        "ballRecovery_per_90",
    ],
    "D": [
        "tackles_per_90",
        "interceptions_per_90",
        "clearances_per_90",
        "outfielderBlocks_per_90",
        "aerialDuelsWon_per_90",
        "ballRecovery_per_90",
        "accuratePasses_per_90",
    ],
    "G": [
        "saves",
        "savedShotsFromInsideTheBox",
        "savedShotsFromOutsideTheBox",
        "cleanSheet",
        "highClaims",
        "punches",
        "penaltySave",
    ],
}

FEATURE_WEIGHTS = {
    "F": [1.5, 1.2, 1.3, 1.0, 1.0],
    "M": [1.0, 1.1, 1.2, 1.2, 1.2, 1.1, 1.0],
    "D": [1.3, 1.3, 1.2, 1.0, 1.1, 1.0, 1.2],
    "G": [1.4, 1.2, 1.0, 1.3, 1.0, 1.0, 0.8],
}

METRIC_LABELS = {
    "goals_per_90": "Goals / 90",
    "assists_per_90": "Assists / 90",
    "totalShots_per_90": "Shots / 90",
    "keyPasses_per_90": "Key Passes / 90",
    "successfulDribbles_per_90": "Dribbles / 90",
    "accuratePasses_per_90": "Accurate Passes / 90",
    "tackles_per_90": "Tackles / 90",
    "interceptions_per_90": "Interceptions / 90",
    "ballRecovery_per_90": "Ball Recoveries / 90",
    "clearances_per_90": "Clearances / 90",
    "outfielderBlocks_per_90": "Blocks / 90",
    "aerialDuelsWon_per_90": "Aerial Duels Won / 90",
    "saves": "Saves",
    "savedShotsFromInsideTheBox": "Saves (Inside Box)",
    "savedShotsFromOutsideTheBox": "Saves (Outside Box)",
    "cleanSheet": "Clean Sheets",
    "highClaims": "High Claims",
    "punches": "Punches",
    "penaltySave": "Penalty Saves",
}

SILHOUETTE_SCORES = {
    "F": 0.266,
    "M": 0.196,
    "D": 0.184,
    "G": 0.436,
}

MIN_ELIGIBLE_MINUTES = 450
