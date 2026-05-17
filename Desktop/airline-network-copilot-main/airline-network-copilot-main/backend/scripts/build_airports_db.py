import csv
import os
import sqlite3

CSV_PATH = os.path.join("backend", "data", "ourairports", "airports.csv")
DB_PATH = os.path.join("backend", "data", "network.db")


def main():
    if not os.path.exists(CSV_PATH):
        raise FileNotFoundError(f"Missing {CSV_PATH}. Download airports.csv first.")

    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Minimal table for IATA <-> ICAO mapping (plus a few useful fields)
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS airports (
            id INTEGER PRIMARY KEY,
            ident TEXT,
            type TEXT,
            name TEXT,
            iso_country TEXT,
            municipality TEXT,
            iata_code TEXT,
            icao_code TEXT,
            latitude_deg REAL,
            longitude_deg REAL
        )
        """
    )

    cur.execute("CREATE INDEX IF NOT EXISTS idx_airports_iata ON airports(iata_code)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_airports_icao ON airports(icao_code)")

    # Clear and re-load (simple & deterministic)
    cur.execute("DELETE FROM airports")

    with open(CSV_PATH, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = 0
        for r in reader:
            iata = (r.get("iata_code") or "").strip().upper() or None
            icao = (r.get("icao_code") or "").strip().upper() or None
            cur.execute(
                """
                INSERT INTO airports (
                    id, ident, type, name, iso_country, municipality,
                    iata_code, icao_code, latitude_deg, longitude_deg
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    int(r["id"]) if r.get("id") else None,
                    r.get("ident"),
                    r.get("type"),
                    r.get("name"),
                    r.get("iso_country"),
                    r.get("municipality"),
                    iata,
                    icao,
                    float(r["latitude_deg"]) if r.get("latitude_deg") else None,
                    float(r["longitude_deg"]) if r.get("longitude_deg") else None,
                ),
            )
            rows += 1

    conn.commit()
    conn.close()
    print(f"✅ Built {DB_PATH} with {rows} airports")


if __name__ == "__main__":
    main()