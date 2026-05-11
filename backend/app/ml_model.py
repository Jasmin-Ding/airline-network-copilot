import joblib
import pandas as pd

model = joblib.load("model.pkl")

FEATURES = [
    "total_passengers",
    "avg_seats_per_flight",
    "total_departures",
    "carrier_count",
    "avg_distance"
]

def predict_route_score(input_dict):
    df = pd.DataFrame([input_dict])
    score = model.predict_proba(df[FEATURES].values)[0][1]
    return round(score, 3)