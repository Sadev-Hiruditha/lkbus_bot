import csv
import sqlite3
from db import DB_PATH, init_db

def load_csv(csv_file: str = "schedules.csv"):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    trips_rows = []
    stop_rows = []

    with open(csv_file, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            trips_rows.append((
                row["trip_code"].strip(),
                row["route_no"].strip(),
                (row.get("operator") or "Private").strip(),
                (row.get("bus_no") or "").strip(),
                (row.get("service_type") or "").strip(),
                (row.get("notes") or "").strip(),
            ))
            stop_rows.append((
                row["trip_code"].strip(),
                int(row["stop_order"].strip()),
                row["stop_name"].strip(),
                row["departure_time"].strip(),
            ))

    cur.executemany(
        """
        INSERT OR IGNORE INTO trips
        (trip_code, route_no, operator, bus_no, service_type, notes)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        trips_rows,
    )
    cur.executemany(
        """
        INSERT OR IGNORE INTO stop_times
        (trip_code, stop_order, stop_name, departure_time)
        VALUES (?, ?, ?, ?)
        """,
        stop_rows,
    )
    conn.commit()
    print(f"Loaded {len(stop_rows)} stop entries across {len(set(r[0] for r in trips_rows))} trips.")
    conn.close()

if __name__ == "__main__":
    load_csv()