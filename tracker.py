import os
import sqlite3
from datetime import date, timedelta
from decimal import Decimal
import requests

BASE_URL = "https://nasa.gov"


def fetch_asteroids(start_date: str, end_date: str, api_key: str = "DEMO_KEY") -> list[dict]:
    params = {"start_date": start_date, "end_date": end_date, "api_key": api_key}
    response = requests.get(BASE_URL, params=params, timeout=15)
    response.raise_for_status()
    data = response.json()

    asteroids = []
    for daily_list in data.get("near_earth_objects", {}).values():
        asteroids.extend(daily_list)
    return asteroids

def parse_asteroid_data(raw: dict) -> dict:
    approach = raw["close_approach_data"][0]
    d_min = Decimal(str(raw["estimated_diameter"]["meters"]["estimated_diameter_min"]))
    d_max = Decimal(str(raw["estimated_diameter"]["meters"]["estimated_diameter_max"]))
    avg_d = ((d_min + d_max) / Decimal("2")).quantize(Decimal("0.01"))

    return {
        "nasa_id": raw["id"],
        "name": raw["name"],
        "is_hazardous": raw["is_potentially_hazardous_asteroid"],
        "avg_diameter_m": str(avg_d),
        "miss_distance_km": str(Decimal(approach["miss_distance"]["kilometers"]).quantize(Decimal("0.01"))),
        "velocity_kmh": str(Decimal(approach["relative_velocity"]["kilometers_per_hour"]).quantize(Decimal("0.01"))),
        "approach_date": approach["close_approach_date"],
    }

def init_db(db_path: str = "asteroids.db") -> None:
    with sqlite3.connect(db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS asteroids (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nasa_id TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                is_hazardous INTEGER NOT NULL,
                avg_diameter_m TEXT NOT NULL,
                miss_distance_km TEXT NOT NULL,
                velocity_kmh TEXT NOT NULL,
                approach_date TEXT NOT NULL
            )
        """)

def save_asteroids(records: list[dict], db_path: str = "asteroids.db") -> int:
    inserted = 0
    with sqlite3.connect(db_path) as conn:
        for r in records:
            cur = conn.execute("""
                INSERT OR IGNORE INTO asteroids
                (nasa_id, name, is_hazardous, avg_diameter_m, miss_distance_km, velocity_kmh, approach_date)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                r["nasa_id"], r["name"], int(r["is_hazardous"]),
                r["avg_diameter_m"], r["miss_distance_km"],
                r["velocity_kmh"], r["approach_date"]
            ))
            inserted += cur.rowcount
    return inserted

def run_pipeline():
    api_key = os.getenv("NASA_API_KEY", "DEMO_KEY")
    end_date = date.today()
    start_date = end_date - timedelta(days=2)

    print(f"Fetching NASA NeoWs data ({start_date} to {end_date})...")
    raw_data = fetch_asteroids(start_date.isoformat(), end_date.isoformat(), api_key)
    records = [parse_asteroid_data(item) for item in raw_data]
    hazardous = [r for r in records if r["is_hazardous"]]

    init_db()
    inserted = save_asteroids(records)

    print(f"Analyzed: {len(records)} | Hazardous: {len(hazardous)} | Saved to DB: {inserted}")
    for h in hazardous:
        print(f"ALERT: {h['name']} | Diameter: {h['avg_diameter_m']}m | Distance: {h['miss_distance_km']}km")

if __name__ == "__main__":
    run_pipeline()
