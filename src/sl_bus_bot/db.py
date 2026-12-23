from pathlib import Path
import sqlite3
from sl_bus_bot.config import DB_PATH


def init_db(db_path: Path | str = DB_PATH) -> None:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS trips (
            trip_code TEXT PRIMARY KEY,
            route_no TEXT,
            operator TEXT,
            bus_no TEXT,
            service_type TEXT,
            notes TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS stop_times (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            trip_code TEXT,
            stop_order INTEGER,
            stop_name TEXT COLLATE NOCASE,
            departure_time TEXT,
            UNIQUE(trip_code, stop_order),
            FOREIGN KEY (trip_code) REFERENCES trips(trip_code)
        )
    """)
    cur.execute("CREATE INDEX IF NOT EXISTS idx_stop_name_time ON stop_times(stop_name, departure_time)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_stop_trip_order ON stop_times(trip_code, stop_order)")
    conn.commit()
    conn.close()


def query_buses(
    origin: str,
    destination: str,
    after_time: str = "00:00",
    db_path: Path | str = DB_PATH,
) -> list[dict]:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute(
        """
        SELECT
            t.route_no,
            t.operator,
            t.bus_no,
            t.service_type,
            t.notes,
            s1.stop_name AS origin,
            s1.departure_time AS departure_time,
            s2.stop_name AS destination,
            s2.departure_time AS arrival_time
        FROM stop_times s1
        JOIN stop_times s2 ON s1.trip_code = s2.trip_code
        JOIN trips t ON t.trip_code = s1.trip_code
        WHERE s1.stop_name = ?
          AND s2.stop_name = ?
          AND s1.stop_order < s2.stop_order
          AND s1.departure_time >= ?
        ORDER BY s1.departure_time ASC
        LIMIT 5
        """,
        (origin.strip(), destination.strip(), after_time.strip()),
    )
    rows = [dict(row) for row in cur.fetchall()]
    conn.close()
    return rows
