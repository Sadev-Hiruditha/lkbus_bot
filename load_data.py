import csv
import sqlite3
from db import DB_PATH, init_db

def load_csv(csv_file: str = "shedule.csv"):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    with open(csv_file, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = [
            (
                row["route_no"].strip(),
                row["origin"].strip(),
                row["destination"].strip(),
                row["departure_time"].strip(),
                row["bus_no"].strip(),
                row["service_type"].strip(),
            )
            for row in reader
        ]

    cur.executemany(
        """
        INSERT OR IGNORE INTO schedules
        (route_no, origin, destination, departure_time, bus_no, service_type)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        rows,
    )
    conn.commit()
    print(f"Processed {len(rows)} rows. Added {cur.rowcount} new schedules.")
    conn.close()

if __name__ == "__main__":
    load_csv()
