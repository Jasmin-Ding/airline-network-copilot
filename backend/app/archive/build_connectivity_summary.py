import os
import sys
import pandas as pd

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python3 build_connectivity_summary.py <HUB> <DATE>")
        print("Example: python3 build_connectivity_summary.py DFW 2026-02-23")
        sys.exit(1)

    HUB = sys.argv[1]
    DATE_STR = sys.argv[2]

    base_path = "../data/opensky"

    flights_path = os.path.join(base_path, f"flights_enriched_all_{HUB}_{DATE_STR}.csv")
    connections_path = os.path.join(base_path, f"connections_{HUB}_{DATE_STR}.csv")

    flights = pd.read_csv(flights_path)
    connections = pd.read_csv(connections_path)

    flights["scheduled_time"] = pd.to_datetime(flights["scheduled_time"], utc=True)
    connections["arrival_time"] = pd.to_datetime(connections["arrival_time"], utc=True)
    connections["departure_time"] = pd.to_datetime(connections["departure_time"], utc=True)

    arrivals = (
        flights[flights["direction"] == "arrival"]
        .groupby(["hub", "time_bucket"])
        .size()
        .reset_index(name="arrivals")
    )

    departures = (
        flights[flights["direction"] == "departure"]
        .groupby(["hub", "time_bucket"])
        .size()
        .reset_index(name="departures")
    )

    connections_summary = (
        connections.groupby(["hub", "arrival_bucket"])
        .agg(
            feasible_connections=("connection_time_min", "count"),
            weighted_connectivity=("quality_weight", "sum"),
            avg_connection_time=("connection_time_min", "mean"),
        )
        .reset_index()
        .rename(columns={"arrival_bucket": "time_bucket"})
    )

    summary = arrivals.merge(departures, on=["hub", "time_bucket"], how="outer")
    summary = summary.merge(connections_summary, on=["hub", "time_bucket"], how="left")

    summary = summary.fillna(0)

    out_path = os.path.join(base_path, f"connectivity_summary_{HUB}_{DATE_STR}.csv")
    summary.to_csv(out_path, index=False)

    print(f"Saved: {out_path}")
    print("\nSample:")
    print(summary.head(10))

    print("\nTop connectivity buckets:")
    print(
        summary.sort_values("weighted_connectivity", ascending=False)
        .head(10)[["time_bucket", "weighted_connectivity"]]
    )