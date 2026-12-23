from pathlib import Path
import tempfile
import unittest
from sl_bus_bot.db import query_buses
from sl_bus_bot.load_data import load_csv


SAMPLE_CSV = """trip_code,route_no,operator,bus_no,service_type,notes,stop_order,stop_name,departure_time
T1,602,Private,63-2567,Luxury,Express,1,Kandy,05:25
T1,602,Private,63-2567,Luxury,Express,2,Hedeniya,05:45
T1,602,Private,63-2567,Luxury,Express,3,Kurunegala,06:10
T2,602,SLTB,NA-1234,Normal,,1,Kandy,07:00
T2,602,SLTB,NA-1234,Normal,,2,Kurunegala,08:15
"""


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        root = Path(self.tmpdir.name)
        self.csv_path = root / "schedules.csv"
        self.db_path = root / "busses.db"
        self.csv_path.write_text(SAMPLE_CSV, encoding="utf-8")
        load_csv(csv_file=self.csv_path, db_path=self.db_path)

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_query_returns_ordered_upcoming_buses(self):
        rows = query_buses("kandy", "KURUNEGALA", after_time="05:00", db_path=self.db_path)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["departure_time"], "05:25")
        self.assertEqual(rows[0]["arrival_time"], "06:10")
        self.assertEqual(rows[1]["departure_time"], "07:00")

    def test_query_filters_after_time(self):
        rows = query_buses("Kandy", "Kurunegala", after_time="06:00", db_path=self.db_path)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["departure_time"], "07:00")

    def test_query_respects_stop_order(self):
        rows = query_buses("Kurunegala", "Kandy", after_time="00:00", db_path=self.db_path)
        self.assertEqual(rows, [])


if __name__ == "__main__":
    unittest.main()
