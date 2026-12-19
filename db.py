import sqlite3

DB_PATH = "busses.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS schedules (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    route_no TEXT,
    origin TEXT,
    destination TEXT,
    departure_time TEXT,
    bus_no TEXT,
    service_type TEXT,
    UNIQUE(route_no, origin, destination, departure_time, bus_no)
    )
    """)

    cur.execute("CREATE INDEX IF NOT EXISTS idx_route_time ON schedules(origin, destination, departure_time)")
    conn.commit()
    conn.close()


def query_busses(origin: str, destination: str, after_time: str = "00:00") -> list[dict]:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute(
        """
        SELECT route_no, origin, destination, departure_time, bus_no, service_type
        FROM schedules
        WHERE LOWER(origin) = LOWER(?)
          AND LOWER(destination) = LOWER(?)
          AND departure_time >= ?
        ORDER BY departure_time ASC
        LIMIT 5
        """,
        (origin.strip(), destination.strip(), after_time.strip()),
    )
    rows = [dict(row) for row in cur.fetchall()]
    conn.close()
    return rows
