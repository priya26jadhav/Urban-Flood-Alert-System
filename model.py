"""Data loading, training and risk levels."""
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

FEATURES = [
    "MonsoonIntensity", "TopographyDrainage", "RiverManagement", "Deforestation",
    "Urbanization", "ClimateChange", "DamsQuality", "Siltation",
    "AgriculturalPractices", "Encroachments", "IneffectiveDisasterPreparedness",
    "DrainageSystems", "CoastalVulnerability", "Landslides", "Watersheds",
    "DeterioratingInfrastructure", "PopulationScore", "WetlandLoss",
    "InadequatePlanning", "PoliticalFactors",
]
TARGET = "FloodProbability"

# Demo thresholds, not hydrologically validated. Highest first.
THRESHOLDS = [("Red", 0.60), ("Orange", 0.57), ("Yellow", 0.54)]


def load_data(path):
    df = pd.read_csv(path)
    missing = [c for c in FEATURES + [TARGET, "Location"] if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    return df


def train(df, seed=42):
    """Compare models on a held-out split and return the best one with all scores."""
    X_train, X_test, y_train, y_test = train_test_split(
        df[FEATURES], df[TARGET], test_size=0.2, random_state=seed
    )
    models = {
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(random_state=seed),
    }
    scores = {}
    for name, model in models.items():
        model.fit(X_train, y_train)
        pred = model.predict(X_test)
        scores[name] = {"R2": r2_score(y_test, pred), "MSE": mean_squared_error(y_test, pred)}
    best = max(scores, key=lambda n: scores[n]["R2"])
    return models[best], best, scores


def alert_level(probability):
    """Return 'Red', 'Orange', 'Yellow' or None."""
    value = round(float(probability), 6)  # avoid float error at the boundaries
    for level, minimum in THRESHOLDS:
        if value >= minimum:
            return level
    return None
