import os
import time
from typing import Any, Dict, List, Optional

import requests
from datetime import datetime, date, timezone

OPENSKY_API_BASE = "https://opensky-network.org/api"
OPENSKY_TOKEN_URL = (
    "https://auth.opensky-network.org/auth/realms/opensky-network/"
    "protocol/openid-connect/token"
)


class OpenSkyError(Exception):
    pass


# simple in-memory token cache
_token: Optional[str] = None
_token_expiry_ts: float = 0.0  # unix seconds


def to_epoch_seconds(x) -> int:
    if isinstance(x, (int, float)):
        v = int(x)
        if v > 10_000_000_000:  # likely ms
            v = v // 1000
        return v

    if isinstance(x, date) and not isinstance(x, datetime):
        dt = datetime(x.year, x.month, x.day, tzinfo=timezone.utc)
        return int(dt.timestamp())

    if isinstance(x, datetime):
        dt = x if x.tzinfo else x.replace(tzinfo=timezone.utc)
        return int(dt.timestamp())

    if isinstance(x, str):
        dt = datetime.fromisoformat(x)
        dt = dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
        return int(dt.timestamp())

    raise TypeError(f"Unsupported time type: {type(x)}")


def _get_access_token() -> str:
    global _token, _token_expiry_ts

    now = time.time()
    if _token and now < (_token_expiry_ts - 30):
        return _token

    client_id = os.getenv("OPENSKY_CLIENT_ID")
    client_secret = os.getenv("OPENSKY_CLIENT_SECRET")
    if not client_id or not client_secret:
        raise OpenSkyError("Missing OPENSKY_CLIENT_ID/OPENSKY_CLIENT_SECRET in environment (.env).")

    try:
        resp = requests.post(
            OPENSKY_TOKEN_URL,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            data={
                "grant_type": "client_credentials",
                "client_id": client_id,
                "client_secret": client_secret,
            },
            timeout=30,
        )
    except requests.RequestException as e:
        raise OpenSkyError(f"Token request failed: {e}") from e

    if resp.status_code != 200:
        raise OpenSkyError(f"Token endpoint error {resp.status_code}: {resp.text[:300]}")

    obj = resp.json()
    token = obj.get("access_token")
    expires_in = float(obj.get("expires_in", 300))
    if not token:
        raise OpenSkyError(f"No access_token in token response: {obj}")

    _token = token
    _token_expiry_ts = time.time() + expires_in
    return _token


def get_departures(airport_icao: str, begin_ts: int, end_ts: int) -> List[Dict[str, Any]]:
    token = _get_access_token()

    url = f"{OPENSKY_API_BASE}/flights/departure"
    params = {
        "airport": airport_icao,
        "begin": to_epoch_seconds(begin_ts),
        "end": to_epoch_seconds(end_ts),
    }
    headers = {"Authorization": f"Bearer {token}"}

    try:
        resp = requests.get(url, params=params, headers=headers, timeout=30)
    except requests.RequestException as e:
        raise OpenSkyError(f"OpenSky request failed: {e}") from e

    if resp.status_code != 200:
        raise OpenSkyError(f"OpenSky API error {resp.status_code}: {resp.text[:300]}")

    data = resp.json()
    if not isinstance(data, list):
        raise OpenSkyError("Unexpected OpenSky response format (expected list).")

    return data

def get_arrivals(airport_icao: str, begin_ts, end_ts) -> List[Dict[str, Any]]:
    token = _get_access_token()

    url = f"{OPENSKY_API_BASE}/flights/arrival"
    params = {
        "airport": airport_icao,
        "begin": to_epoch_seconds(begin_ts),
        "end": to_epoch_seconds(end_ts),
    }
    headers = {"Authorization": f"Bearer {token}"}

    try:
        resp = requests.get(url, params=params, headers=headers, timeout=30)
    except requests.RequestException as e:
        raise OpenSkyError(f"OpenSky request failed: {e}") from e

    if resp.status_code != 200:
        raise OpenSkyError(f"OpenSky API error {resp.status_code}: {resp.text[:300]}")

    data = resp.json()
    if not isinstance(data, list):
        raise OpenSkyError("Unexpected OpenSky response format (expected list).")

    return data