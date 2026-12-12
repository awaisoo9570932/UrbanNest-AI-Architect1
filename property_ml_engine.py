"""Lahore plot valuation model. Synthetic data is explicitly DEMO ONLY."""
from dataclasses import dataclass
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingRegressor, RandomForestRegressor, VotingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
import joblib
from pathlib import Path

SOCIETY_BASE = {
    "DHA Lahore": 8_000_000, "Bahria Town": 4_600_000, "Lake City": 5_500_000,
    "Wapda Town": 6_200_000, "Johar Town": 7_200_000, "Raiwind Road / Ali Town": 3_700_000,
    "Valencia Town": 6_000_000, "Bahria Orchard": 3_500_000, "Model Town": 9_000_000,
    "Askari": 7_500_000, "Gulberg": 12_000_000, "LDA Avenue": 3_800_000
}
FEATURES = ["society", "marla", "corner", "main_boulevard", "park_facing", "road_width_ft"]

def generate_demo_dataset(n=5000, seed=42):
    """Generate reproducible synthetic data for demo/testing, never market evidence."""
    rng = np.random.default_rng(seed)
    societies = list(SOCIETY_BASE)
    society = rng.choice(societies, n)
    marla = rng.choice([3, 5, 7, 10, 1, 2], n, p=[.15,.36,.12,.22,.08,.07])
    corner = rng.integers(0, 2, n)
    boulevard = rng.binomial(1, .12, n)
    park = rng.binomial(1, .18, n)
    road = rng.choice([20, 25, 30, 40, 60], n)
    base = np.array([SOCIETY_BASE[s] for s in society], dtype=float)
    price = base * marla * (1 + corner*.07 + boulevard*.12 + park*.08)
    price *= (road / 30) ** .10
    price *= rng.normal(1.0, .10, n)
    return pd.DataFrame({"society":society, "marla":marla, "corner":corner,
                         "main_boulevard":boulevard, "park_facing":park,
                         "road_width_ft":road, "price_pkr":np.maximum(price, 100_000)})

@dataclass
class PropertyModel:
    pipeline: object
    metrics: dict
    dataset_type: str
    sample_count: int

def _build_pipeline():
    prep = ColumnTransformer([
        ("society", OneHotEncoder(handle_unknown="ignore", sparse_output=False), ["society"]),
        ("numeric", "passthrough", ["marla","corner","main_boulevard","park_facing","road_width_ft"])
    ])
    model = VotingRegressor([
        ("extra", ExtraTreesRegressor(n_estimators=220, min_samples_leaf=2, random_state=42, n_jobs=-1)),
        ("forest", RandomForestRegressor(n_estimators=180, min_samples_leaf=2, random_state=7, n_jobs=-1)),
        ("hist", HistGradientBoostingRegressor(max_iter=140, learning_rate=.08, l2_regularization=1.0, random_state=9))
    ])
    return Pipeline([("prep", prep), ("model", model)])

def train_property_model(df=None):
    demo = df is None or len(df) == 0
    data = generate_demo_dataset() if demo else df.copy()
    required = set(FEATURES + ["price_pkr"])
    if not required.issubset(data.columns):
        raise ValueError(f"Dataset must include: {', '.join(sorted(required))}")
    data = data.dropna(subset=list(required)).copy()
    if len(data) < 40:
        raise ValueError("At least 40 clean transaction rows are required.")
    X, y = data[FEATURES], pd.to_numeric(data["price_pkr"], errors="coerce")
    valid = y.notna() & (y > 0)
    X, y = X.loc[valid], y.loc[valid]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=.2, random_state=42)
    pipe = _build_pipeline()
    pipe.fit(X_train, y_train)
    pred = pipe.predict(X_test)
    rmse = float(np.sqrt(mean_squared_error(y_test, pred)))
    metrics = {"r2": float(r2_score(y_test, pred)), "mae_pkr": float(mean_absolute_error(y_test, pred)),
               "rmse_pkr": rmse, "test_rows": int(len(y_test))}
    return PropertyModel(pipe, metrics, "SYNTHETIC DEMO DATA" if demo else "USER-IMPORTED DATA", int(len(data)))

def predict_property(model, society, marla, corner=False, main_boulevard=False,
                     park_facing=False, road_width_ft=30):
    row = pd.DataFrame([{"society":society, "marla":float(marla), "corner":int(corner),
                         "main_boulevard":int(main_boulevard), "park_facing":int(park_facing),
                         "road_width_ft":float(road_width_ft)}])
    value = float(model.pipeline.predict(row)[0])
    # This is a heuristic range, not a calibrated statistical prediction interval.
    mae = model.metrics["mae_pkr"]
    spread = max(mae, value * .08)
    return {"value_pkr": max(value, 0), "low_pkr": max(value-spread, 0),
            "high_pkr": value+spread, "price_per_marla": max(value,0)/float(marla),
            "confidence_label": "Demo / indicative" if model.dataset_type == "SYNTHETIC DEMO DATA" else "Indicative; validate locally"}

def save_model(model, path="property_model.joblib"):
    joblib.dump(model, path)

def load_model(path="property_model.joblib"):
    return joblib.load(path)
