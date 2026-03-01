# backend/app/route_volume.py
import json
import os
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from typing import Dict, Any, List, Optional

from app.opensky_client import get_departures


@dataclass
class RouteVolumeSummary:
    origin: str
    dest: str
    start_date: str
    end_date: str
    daily_counts: Dict[str, int]
    total: int
    avg_per_day: float


def _date_range(start: date, end: date) -> List[date]:
    # inclusive range: start..end
    days = []
    cur = start
    while cur <= end:
        days.append(cur)
        cur += timedelta(days=1)
    return days


def _day_window_utc(d: date) -> tuple[int, int]:
    # OpenSky expects unix timestamps (seconds). Use UTC midnight-to-midnight.
    start_dt = datetime(d.year, d.month, d.day, 0, 0, 0, tzinfo=timezone.utc)
    end_dt = start_dt + timedelta(days=1)
    return int(start_dt.timestamp()), int(end_dt.timestamp())


def compute_route_volume_by_day(
    origin_icao: str,
    dest_icao: str,
    start_date: str,
    end_date: str,
) -> RouteVolumeSummary:
    """
    origin_icao: e.g., 'KJFK'
    dest_icao: e.g., 'EDDF'
    start_date/end_date: 'YYYY-MM-DD' (inclusive)
    """
    s = datetime.strptime(start_date, "%Y-%m-%d").date()
    e = datetime.strptime(end_date, "%Y-%m-%d").date()
    if e < s:
        raise ValueError("end_date must be >= start_date")

    daily_counts: Dict[str, int] = {}

    for d in _date_range(s, e):
        begin_ts, end_ts = _day_window_utc(d)
        flights = get_departures(origin_icao, begin_ts, end_ts)

        cnt = 0
        for f in flights:
            # OpenSky field: "estArrivalAirport" is ICAO, can be None
            if f.get("estArrivalAirport") == dest_icao:
                cnt += 1

        daily_counts[d.isoformat()] = cnt

    total = sum(daily_counts.values())
    days = (e - s).days + 1
    avg = total / days if days > 0 else 0.0

    return RouteVolumeSummary(
        origin=origin_icao,
        dest=dest_icao,
        start_date=start_date,
        end_date=end_date,
        daily_counts=daily_counts,
        total=total,
        avg_per_day=avg,
    )


def summarize_route_volume(summary: RouteVolumeSummary) -> str:
    """
    A compact string you can inject into prompts.
    """
    return (
        f"{summary.origin}→{summary.dest} observed departures in {summary.start_date}..{summary.end_date}: "
        f"total={summary.total}, avg/day={summary.avg_per_day:.2f}, daily={summary.daily_counts}"
    )

def _cache_path(origin: str, dest: str, start_date: str, end_date: str) -> str:
    cache_dir = os.path.join("data", "cache")
    os.makedirs(cache_dir, exist_ok=True)
    filename = f"route_volume_{origin}_{dest}_{start_date}_{end_date}.json"
    return os.path.join(cache_dir, filename)


def get_route_volume_with_cache(
    origin_icao: str,
    dest_icao: str,
    start_date: str,
    end_date: str,
) -> RouteVolumeSummary:
    path = _cache_path(origin_icao, dest_icao, start_date, end_date)

    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            obj = json.load(f)
        return RouteVolumeSummary(
            origin=obj["origin"],
            dest=obj["dest"],
            start_date=obj["start_date"],
            end_date=obj["end_date"],
            daily_counts=obj["daily_counts"],
            total=obj["total"],
            avg_per_day=obj["avg_per_day"],
        )

    summary = compute_route_volume_by_day(origin_icao, dest_icao, start_date, end_date)

    with open(path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "origin": summary.origin,
                "dest": summary.dest,
                "start_date": summary.start_date,
                "end_date": summary.end_date,
                "daily_counts": summary.daily_counts,
                "total": summary.total,
                "avg_per_day": summary.avg_per_day,
            },
            f,
            ensure_ascii=False,
            indent=2,
        )

    return summary