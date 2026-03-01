import json
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parents[1] / "data"
_cache = {}


def load_json(filename: str):
    with open(DATA_PATH / filename, "r", encoding="utf-8") as f:
        return json.load(f)


def get_data(filename: str):
    if filename not in _cache:
        _cache[filename] = load_json(filename)
    return _cache[filename]


def _truncate(obj, max_chars: int = 2000) -> str:
    s = json.dumps(obj, ensure_ascii=False)
    return s if len(s) <= max_chars else s[:max_chars] + "...(truncated)"


def retrieve_context(user_query: str) -> str:
    """
    Very simple keyword-based retrieval (MOCK RAG).
    Keep context SHORT and RELEVANT.
    """
    q = (user_query or "").upper()

    fleet_data = get_data("fleet_specs.json")
    airport_data = get_data("airport_profiles.json")
    competition_data = get_data("competition_snapshot.json")

    context_parts = []

    # Fleet hints (only include relevant subset / truncated)
    if "787" in q or "LONG-HAUL" in q or "LONG HAUL" in q:
        context_parts.append("Fleet specs (truncated): " + _truncate(fleet_data, max_chars=1200))

    # Airport profile
    for airport in airport_data.keys():
        if airport.upper() in q:
            context_parts.append(f"Airport profile for {airport}: " + _truncate(airport_data[airport], max_chars=800))

    # Competition snapshot
    for route in competition_data.keys():
        if route.upper() in q:
            context_parts.append(f"Competition snapshot for {route}: " + _truncate(competition_data[route], max_chars=800))

    return "\n".join(context_parts)