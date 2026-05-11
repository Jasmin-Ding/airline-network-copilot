import os
import sys
from datetime import datetime, timezone
import pandas as pd
from dotenv import load_dotenv

from opensky_client import get_departures, get_arrivals

load_dotenv()


def to_utc_datetime(ts):
    if pd.isna(ts):
        return pd.NaT
    return datetime.fromtimestamp(int(ts), tz=timezone.utc)


def floor_to_30min(dt):
    if pd.isna(dt):
        return pd.NaT
    minute = 0 if dt.minute < 30 else 30
    return dt.replace(minute=minute, second=0, microsecond=0)


def make_time_bucket(dt):
    if pd.isna(dt):
        return None
    start = floor_to_30min(dt)
    if pd.isna(start):
        return None
    end = start + pd.Timedelta(minutes=30)
    return f"{start.strftime('%H:%M')}-{end.strftime('%H:%M')}"


def enrich_departures(raw_data, hub_name):
    df = pd.DataFrame(raw_data)

    if df.empty:
        return df

    df["scheduled_time"] = df["firstSeen"].apply(to_utc_datetime)
    df["bucket_start_time"] = df["scheduled_time"].apply(floor_to_30min)
    df["time_bucket"] = df["scheduled_time"].apply(make_time_bucket)
    df["hour"] = df["scheduled_time"].dt.hour

    df["hub"] = hub_name
    df["flight_id"] = df["callsign"].astype(str).str.strip()
    df["carrier"] = df["flight_id"].str[:3]
    df["direction"] = "departure"
    df["airport"] = df["estArrivalAirport"]

    keep_cols = [
        "hub",
        "flight_id",
        "carrier",
        "direction",
        "airport",
        "scheduled_time",
        "time_bucket",
        "bucket_start_time",
        "hour",
        "icao24",
        "estDepartureAirport",
        "estArrivalAirport",
        "firstSeen",
        "lastSeen",
    ]

    return df[keep_cols].copy()


def enrich_arrivals(raw_data, hub_name):
    df = pd.DataFrame(raw_data)

    if df.empty:
        return df

    df["scheduled_time"] = df["lastSeen"].apply(to_utc_datetime)
    df["bucket_start_time"] = df["scheduled_time"].apply(floor_to_30min)
    df["time_bucket"] = df["scheduled_time"].apply(make_time_bucket)
    df["hour"] = df["scheduled_time"].dt.hour

    df["hub"] = hub_name
    df["flight_id"] = df["callsign"].astype(str).str.strip()
    df["carrier"] = df["flight_id"].str[:3]
    df["direction"] = "arrival"
    df["airport"] = df["estDepartureAirport"]

    keep_cols = [
        "hub",
        "flight_id",
        "carrier",
        "direction",
        "airport",
        "scheduled_time",
        "time_bucket",
        "bucket_start_time",
        "hour",
        "icao24",
        "estDepartureAirport",
        "estArrivalAirport",
        "firstSeen",
        "lastSeen",
    ]

    return df[keep_cols].copy()


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: python3 build_flights_enriched.py <HUB> <AIRPORT_ICAO> <DATE>")
        print("Example: python3 build_flights_enriched.py DFW KDFW 2026-02-23")
        sys.exit(1)

    HUB = sys.argv[1]
    AIRPORT_ICAO = sys.argv[2]
    DATE_STR = sys.argv[3]

    BEGIN = f"{DATE_STR}T00:00:00+00:00"

    date_obj = pd.to_datetime(DATE_STR) + pd.Timedelta(days=1)
    END = f"{date_obj.strftime('%Y-%m-%d')}T00:00:00+00:00"

    print(f"Downloading departures for {HUB} ({AIRPORT_ICAO}) on {DATE_STR}...")
    dep_raw = get_departures(AIRPORT_ICAO, BEGIN, END)
    dep_df = enrich_departures(dep_raw, HUB)

    print(f"Downloading arrivals for {HUB} ({AIRPORT_ICAO}) on {DATE_STR}...")
    arr_raw = get_arrivals(AIRPORT_ICAO, BEGIN, END)
    arr_df = enrich_arrivals(arr_raw, HUB)

    flights_enriched = pd.concat([dep_df, arr_df], ignore_index=True)

    out_dir = "../data/opensky"
    os.makedirs(out_dir, exist_ok=True)

    dep_path = os.path.join(out_dir, f"flights_enriched_departures_{HUB}_{DATE_STR}.csv")
    arr_path = os.path.join(out_dir, f"flights_enriched_arrivals_{HUB}_{DATE_STR}.csv")
    all_path = os.path.join(out_dir, f"flights_enriched_all_{HUB}_{DATE_STR}.csv")

    dep_df.to_csv(dep_path, index=False)
    arr_df.to_csv(arr_path, index=False)
    flights_enriched.to_csv(all_path, index=False)

    print(f"Departures saved: {dep_path} | rows={len(dep_df)}")
    print(f"Arrivals saved:   {arr_path} | rows={len(arr_df)}")
    print(f"Combined saved:   {all_path} | rows={len(flights_enriched)}")

    print("\nSample:")
    print(flights_enriched.head(10))