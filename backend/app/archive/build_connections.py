import os
import sys
import pandas as pd

MIN_CONNECT = 30
MAX_CONNECT = 180

BIN_RULES = [
    (30, 60, "30-60", 0.75),
    (60, 90, "60-90", 1.00),
    (90, 120, "90-120", 0.90),
    (120, 150, "120-150", 0.65),
    (150, 180, "150-180", 0.40),
]


def get_connection_bin_and_weight(minutes):
    for low, high, label, weight in BIN_RULES:
        if low <= minutes < high:
            return label, weight
    if minutes == 180:
        return "150-180", 0.40
    return None, None


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python3 build_connections.py <HUB> <DATE>")
        print("Example: python3 build_connections.py DFW 2026-02-23")
        sys.exit(1)

    HUB = sys.argv[1]
    DATE_STR = sys.argv[2]

    in_path = f"../data/opensky/flights_enriched_all_{HUB}_{DATE_STR}.csv"
    out_dir = "../data/opensky"
    os.makedirs(out_dir, exist_ok=True)

    df = pd.read_csv(in_path)

    df["scheduled_time"] = pd.to_datetime(df["scheduled_time"], utc=True)
    df["bucket_start_time"] = pd.to_datetime(df["bucket_start_time"], utc=True)

    arrivals = df[df["direction"] == "arrival"].copy()
    departures = df[df["direction"] == "departure"].copy()

    arrivals = arrivals[
        ["hub", "flight_id", "scheduled_time", "time_bucket", "airport"]
    ].rename(
        columns={
            "flight_id": "arrival_flight_id",
            "scheduled_time": "arrival_time",
            "time_bucket": "arrival_bucket",
            "airport": "origin_airport",
        }
    )

    departures = departures[
        ["hub", "flight_id", "scheduled_time", "time_bucket", "airport"]
    ].rename(
        columns={
            "flight_id": "departure_flight_id",
            "scheduled_time": "departure_time",
            "time_bucket": "departure_bucket",
            "airport": "destination_airport",
        }
    )

    connections = arrivals.merge(departures, on="hub", how="inner")

    connections["connection_time_min"] = (
        (connections["departure_time"] - connections["arrival_time"]).dt.total_seconds() / 60
    ).astype(int)

    connections["feasible_flag"] = connections["connection_time_min"].between(
        MIN_CONNECT, MAX_CONNECT
    ).astype(int)

    feasible = connections[connections["feasible_flag"] == 1].copy()

    feasible[["connection_bin", "quality_weight"]] = feasible["connection_time_min"].apply(
        lambda x: pd.Series(get_connection_bin_and_weight(x))
    )

    feasible = feasible[
        feasible["arrival_flight_id"] != feasible["departure_flight_id"]
    ].copy()

    out_path = os.path.join(out_dir, f"connections_{HUB}_{DATE_STR}.csv")
    feasible.to_csv(out_path, index=False)

    print(f"Connections saved: {out_path}")
    print(f"Total feasible connections: {len(feasible)}")
    print("\nSample:")
    print(feasible.head(10))

    print("\nBin summary:")
    print(feasible["connection_bin"].value_counts().sort_index())