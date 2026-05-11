from dotenv import load_dotenv
from opensky_client import get_departures

load_dotenv()

try:
    data = get_departures(
        airport_icao="KDFW",
        begin_ts="2026-02-23T00:00:00+00:00",
        end_ts="2026-02-24T00:00:00+00:00",
    )
    print(f"records: {len(data)}")
    print(data[:2])
except Exception as e:
    print("Departure request failed:")
    print(repr(e))