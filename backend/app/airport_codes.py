import re
import sqlite3
from pathlib import Path
from typing import Optional, Tuple

BASE_DIR = Path(__file__).resolve().parents[1]  # backend/
DB_PATH = BASE_DIR / "data" / "network.db"

IATA_PATTERN = re.compile(r"\b[A-Z]{3}\b")


def extract_iata_pair(user_message: str) -> Optional[Tuple[str, str]]:
    text = (user_message or "").upper()
    codes = IATA_PATTERN.findall(text)

    uniq = []
    for c in codes:
        if c not in uniq:
            uniq.append(c)

    if len(uniq) >= 2:
        return uniq[0], uniq[1]
    return None


def iata_to_icao(iata: str) -> Optional[str]:
    if not iata:
        return None
    iata = iata.strip().upper()

    conn = sqlite3.connect(str(DB_PATH))
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT icao_code FROM airports WHERE iata_code = ? AND icao_code IS NOT NULL LIMIT 1",
            (iata,),
        )
        row = cur.fetchone()
        return row[0] if row else None
    finally:
        conn.close()


def icao_to_iata(icao: str) -> Optional[str]:
    if not icao:
        return None
    icao = icao.strip().upper()

    conn = sqlite3.connect(str(DB_PATH))
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT iata_code FROM airports WHERE icao_code = ? AND iata_code IS NOT NULL LIMIT 1",
            (icao,),
        )
        row = cur.fetchone()
        return row[0] if row else None
    finally:
        conn.close()