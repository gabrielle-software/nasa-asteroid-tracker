# NASA Asteroid Tracker (NeoWs Pipeline)

Python data pipeline that consumes real-time orbital data from **NASA's Near Earth Object Web Service (NeoWs) API**, calculates trajectory and diameter metrics using high-precision `Decimal` arithmetic, and persists historical records into **SQLite**.

## Tech Stack
- **Python 3** (`requests`, `sqlite3`, `decimal`, `unittest`)
- **NASA Open APIs (NeoWs)**

## How to Run
1. Install requests: `pip install requests`
2. Run the pipeline: `python tracker.py`
3. Run unit tests: `python -m unittest test_tracker.py`

## Author
**Francisca Gabrielle de Sousa Lima** — Software Engineering Undergraduate | Python & Backend Developer
