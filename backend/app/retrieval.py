"""
retrieval.py — Lightweight RAG-style retrieval for the Airline Network Copilot.

Loads three JSON sources (airport profiles, fleet specs, competition snapshot)
and surfaces relevant chunks based on the user query.

Improvements vs. the original implementation:
  1. Resilient loading — missing or malformed files log a warning and return
     an empty dict, so the app keeps running.
  2. Alias resolution — city / country names in the query are mapped to IATA
     codes, so "Dallas to Rome" matches the DFW-FCO competition entry.
  3. Cleaner code extraction — regex-based IATA matching with word boundaries
     avoids accidental matches inside longer words.
"""

import json
import logging
import re
from pathlib import Path
from typing import Dict, List, Set

logger = logging.getLogger(__name__)

DATA_PATH = Path(__file__).resolve().parents[1] / "data"
_cache: Dict[str, dict] = {}


# =====================================================
# Alias maps — extend these as your data coverage grows.
# Kept in code (not a separate JSON) for simplicity; move to a file
# if the lists get long enough to be worth editing independently.
# =====================================================

CITY_TO_IATA: Dict[str, List[str]] = {
    # Europe
    "ROME": ["FCO", "CIA"],
    "MILAN": ["MXP", "LIN", "BGY"],
    "VENICE": ["VCE"],
    "FLORENCE": ["FLR"],
    "NAPLES": ["NAP"],
    "BARCELONA": ["BCN"],
    "MADRID": ["MAD"],
    "ZURICH": ["ZRH"],
    "GENEVA": ["GVA"],
    "PARIS": ["CDG", "ORY"],
    "LONDON": ["LHR", "LGW", "STN", "LTN", "LCY"],
    "FRANKFURT": ["FRA"],
    "MUNICH": ["MUC"],
    "BERLIN": ["BER"],
    "AMSTERDAM": ["AMS"],
    "DUBLIN": ["DUB"],
    "LISBON": ["LIS"],
    "ATHENS": ["ATH"],
    "VIENNA": ["VIE"],
    "BRUSSELS": ["BRU"],
    "COPENHAGEN": ["CPH"],
    "STOCKHOLM": ["ARN"],
    "OSLO": ["OSL"],
    "HELSINKI": ["HEL"],

    # North America
    "NEW YORK": ["JFK", "LGA", "EWR"],
    "NYC": ["JFK", "LGA", "EWR"],
    "DALLAS": ["DFW", "DAL"],
    "FORT WORTH": ["DFW"],
    "LOS ANGELES": ["LAX"],
    "CHICAGO": ["ORD", "MDW"],
    "ATLANTA": ["ATL"],
    "MIAMI": ["MIA"],
    "BOSTON": ["BOS"],
    "WASHINGTON": ["IAD", "DCA", "BWI"],
    "SAN FRANCISCO": ["SFO"],
    "SEATTLE": ["SEA"],
    "DENVER": ["DEN"],
    "HOUSTON": ["IAH", "HOU"],
    "PHOENIX": ["PHX"],
    "PHILADELPHIA": ["PHL"],
    "DETROIT": ["DTW"],
    "MINNEAPOLIS": ["MSP"],
    "TORONTO": ["YYZ"],
    "MONTREAL": ["YUL"],
    "VANCOUVER": ["YVR"],

    # Asia / Middle East
    "TOKYO": ["NRT", "HND"],
    "OSAKA": ["KIX", "ITM"],
    "SEOUL": ["ICN", "GMP"],
    "BEIJING": ["PEK", "PKX"],
    "SHANGHAI": ["PVG", "SHA"],
    "HONG KONG": ["HKG"],
    "SINGAPORE": ["SIN"],
    "BANGKOK": ["BKK", "DMK"],
    "KUALA LUMPUR": ["KUL"],
    "JAKARTA": ["CGK"],
    "MANILA": ["MNL"],
    "MUMBAI": ["BOM"],
    "DELHI": ["DEL"],
    "BANGALORE": ["BLR"],
    "CHENNAI": ["MAA"],
    "DUBAI": ["DXB"],
    "DOHA": ["DOH"],
    "ABU DHABI": ["AUH"],

    # Rest of world
    "SYDNEY": ["SYD"],
    "MELBOURNE": ["MEL"],
    "AUCKLAND": ["AKL"],
    "JOHANNESBURG": ["JNB"],
    "CAPE TOWN": ["CPT"],
    "CAIRO": ["CAI"],
    "ISTANBUL": ["IST", "SAW"],
    "TEL AVIV": ["TLV"],
    "SAO PAULO": ["GRU"],
    "BUENOS AIRES": ["EZE"],
    "MEXICO CITY": ["MEX"],
}

COUNTRY_TO_IATA: Dict[str, List[str]] = {
    "ITALY": ["FCO", "MXP", "LIN", "VCE", "BLQ", "NAP", "FLR"],
    "SPAIN": ["MAD", "BCN", "PMI", "AGP", "VLC"],
    "FRANCE": ["CDG", "ORY", "NCE", "LYS", "MRS"],
    "GERMANY": ["FRA", "MUC", "BER", "HAM", "DUS"],
    "UK": ["LHR", "LGW", "STN", "MAN", "EDI"],
    "UNITED KINGDOM": ["LHR", "LGW", "STN", "MAN", "EDI"],
    "SWITZERLAND": ["ZRH", "GVA", "BSL"],
    "NETHERLANDS": ["AMS"],
    "PORTUGAL": ["LIS", "OPO"],
    "GREECE": ["ATH", "SKG", "HER"],
    "USA": ["JFK", "LAX", "ORD", "DFW", "ATL", "MIA", "SFO", "SEA", "BOS", "IAD"],
    "UNITED STATES": ["JFK", "LAX", "ORD", "DFW", "ATL", "MIA", "SFO", "SEA", "BOS", "IAD"],
    "CANADA": ["YYZ", "YUL", "YVR", "YYC"],
    "MEXICO": ["MEX", "CUN", "GDL"],
    "JAPAN": ["NRT", "HND", "KIX", "ITM"],
    "CHINA": ["PEK", "PVG", "CAN", "SZX", "PKX"],
    "INDIA": ["DEL", "BOM", "BLR", "MAA", "HYD"],
    "BRAZIL": ["GRU", "GIG", "BSB"],
    "AUSTRALIA": ["SYD", "MEL", "BNE", "PER"],
}


# =====================================================
# Loading helpers — resilient to missing or malformed files
# =====================================================

def load_json(filename: str) -> dict:
    """Read a JSON file from the data directory. Raises on I/O or parse error."""
    path = DATA_PATH / filename
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_data(filename: str) -> dict:
    """
    Return cached JSON data for the given filename.

    If the file is missing, malformed, or doesn't decode to a JSON object,
    log a warning and return an empty dict so the rest of the app keeps working.
    """
    if filename not in _cache:
        try:
            data = load_json(filename)
            if not isinstance(data, dict):
                logger.warning(
                    "[retrieval] %s did not contain a JSON object (got %s). Using empty dict.",
                    filename, type(data).__name__,
                )
                data = {}
            _cache[filename] = data
        except FileNotFoundError:
            logger.warning("[retrieval] File not found: %s. Using empty dict.", filename)
            _cache[filename] = {}
        except json.JSONDecodeError as e:
            logger.warning("[retrieval] Failed to parse %s: %s. Using empty dict.", filename, e)
            _cache[filename] = {}
        except Exception as e:
            logger.exception("[retrieval] Unexpected error loading %s: %s", filename, e)
            _cache[filename] = {}
    return _cache[filename]


def _truncate(obj, max_chars: int = 2000) -> str:
    s = json.dumps(obj, ensure_ascii=False)
    return s if len(s) <= max_chars else s[:max_chars] + "...(truncated)"


# =====================================================
# IATA code extraction with alias resolution
# =====================================================

_IATA_REGEX = re.compile(r"\b[A-Z]{3}\b")


def extract_relevant_iata_codes(query: str) -> Set[str]:
    """
    Collect every IATA code the query plausibly refers to, by combining:
      - Explicit 3-letter codes (DFW, FCO, ...)
      - Codes mapped from city names ("Rome" -> FCO, CIA)
      - Codes mapped from country names ("Italy" -> FCO, MXP, ...)

    Word-boundary matching prevents accidental hits (e.g. "DC" inside "DCA").
    """
    if not query:
        return set()

    q_upper = query.upper()
    codes: Set[str] = set()

    # Direct IATA codes
    codes.update(_IATA_REGEX.findall(q_upper))

    # City + country aliases — combined and matched with word boundaries.
    # Sorting by length (descending) means multi-word aliases like "NEW YORK"
    # are checked before shorter ones, though regex doesn't care here.
    aliases = {**CITY_TO_IATA, **COUNTRY_TO_IATA}
    for alias, alias_codes in aliases.items():
        pattern = r"\b" + re.escape(alias) + r"\b"
        if re.search(pattern, q_upper):
            codes.update(alias_codes)

    return codes


# =====================================================
# Retrieval entry point
# =====================================================

# Triggers for surfacing fleet specs in context.
_FLEET_TRIGGERS = (
    "787", "777", "A350", "A380", "A330", "A340",
    "WIDEBODY", "WIDE-BODY", "WIDE BODY",
    "LONG-HAUL", "LONG HAUL", "TRANSATLANTIC", "TRANSPACIFIC",
)


def retrieve_context(user_query: str) -> str:
    """
    Lightweight keyword-based retrieval (mock RAG).

    Returns a newline-joined string of relevant context snippets:
      - Fleet specs when the query suggests long-haul / widebody discussion
      - Airport profiles for any airport mentioned directly or via alias
      - Competition snapshot entries where BOTH endpoints are referenced
    """
    if not user_query:
        return ""

    q_upper = user_query.upper()

    fleet_data = get_data("fleet_specs.json")
    airport_data = get_data("airport_profiles.json")
    competition_data = get_data("competition_snapshot.json")

    relevant_codes = extract_relevant_iata_codes(user_query)

    context_parts: List[str] = []

    # 1. Fleet hints — only if the query suggests long-haul / widebody context
    if fleet_data and any(t in q_upper for t in _FLEET_TRIGGERS):
        context_parts.append("Fleet specs (truncated): " + _truncate(fleet_data, max_chars=1200))

    # 2. Airport profiles — match any code in the relevant set
    for code in sorted(relevant_codes):
        if code in airport_data:
            context_parts.append(
                f"Airport profile for {code}: " + _truncate(airport_data[code], max_chars=800)
            )

    # 3. Competition snapshot — match when both endpoints of an "ORIG-DEST"
    #    route key appear in the relevant code set.
    for route_key, route_info in competition_data.items():
        if "-" not in route_key:
            continue
        try:
            orig, dest = (p.strip().upper() for p in route_key.split("-", 1))
        except ValueError:
            continue
        if orig in relevant_codes and dest in relevant_codes:
            context_parts.append(
                f"Competition snapshot for {route_key}: " + _truncate(route_info, max_chars=800)
            )

    return "\n".join(context_parts)