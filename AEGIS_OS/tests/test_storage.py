import tempfile, unittest
from pathlib import Path
from aegis import storage

class StorageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old_path = storage.DB_PATH
        storage.DB_PATH = Path(self.tmp.name) / "test.db"
        storage.initialize()

    def tearDown(self):
        storage.DB_PATH = self.old_path
        self.tmp.cleanup()

    def test_snapshot_round_trip(self):
        row = {"timestamp":"2026-12-16T00:00:00+00:00", "cpu_percent":12.5}
        storage.save_snapshot(row)
        self.assertEqual(storage.recent_metrics(1)[0], row)

    def test_incident_round_trip(self):
        item = {"id":"AG-test", "timestamp":"2026-12-16T00:00:00+00:00", "severity":"warning", "title":"test"}
        storage.save_incidents([item])
        self.assertEqual(storage.recent_incidents(1)[0], item)

if __name__ == "__main__": unittest.main()
