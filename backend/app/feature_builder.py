import pandas as pd

df = pd.read_csv("data/route_features.csv")

def get_route_features(origin, destination):

    route_code = f"{origin}-{destination}"

    route = df[
        df["route"] == route_code
    ]

    if route.empty:

        proxy = df[df["avg_distance"] > 6000]

        row = proxy.mean(numeric_only=True)
        row = row.fillna(0)

        return {
        "total_passengers": float(row["total_passengers"]),
        "avg_seats_per_flight": float(row["avg_seats_per_flight"]),
        "total_departures": float(row["total_departures"]),
        "carrier_count": int(row["carrier_count"]),
        "avg_distance": float(row["avg_distance"])
    }

    row = route.iloc[0]

    return {
        "total_passengers": float(row["total_passengers"]),
        "avg_seats_per_flight": float(row["avg_seats_per_flight"]),
        "total_departures": float(row["total_departures"]),
        "carrier_count": int(row["carrier_count"]),
        "avg_distance": float(row["avg_distance"])
    }