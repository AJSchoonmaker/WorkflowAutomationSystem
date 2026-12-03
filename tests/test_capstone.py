import os
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "workflow_engine"))
import database
from event_repository import create_event_table, get_events
from engine.executor import process_event
from engine.rules import calculate_priority
from map_api import app

class CapstoneTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old = database.DATABASE_NAME
        database.DATABASE_NAME = str(Path(self.tmp.name) / "test.db")
        self.client = app.test_client()
    def tearDown(self):
        database.DATABASE_NAME = self.old
        self.tmp.cleanup()
    def test_priority(self):
        self.assertEqual(calculate_priority(dict(event_type="pothole", borough="Manhattan", grid_location="H11", size=4, quantity=2)), (450,"Critical"))
    def test_event_persistence(self):
        database.initialize_database()
        database.seed_workflow()
        create_event_table()
        process_event(dict(event_type="pothole", borough="Manhattan", grid_location="H11", size=4, quantity=2))
        self.assertEqual(len(get_events()),1)
    def test_grid(self):
        self.assertEqual(self.client.post("/get-grid",json={"latitude":40.75,"longitude":-73.98}).status_code,200)
    def test_invalid_grid(self):
        for payload in ({}, {"latitude":0,"longitude":0}, {"latitude":"bad","longitude":-73.98}):
            self.assertEqual(self.client.post("/get-grid",json=payload).status_code,400)
    def test_snapshot_roundtrip(self):
        records=[dict(id="test",cellId="Cell-1",category="Pothole",size="1",quantity="2",description="Synthetic",submittedAt="2026-01-01T00:00:00Z",isDemo=True)]
        self.assertEqual(self.client.put("/api/dashboard",json=records).status_code,200)
        self.assertEqual(self.client.get("/api/dashboard").get_json(),records)
        self.assertEqual(self.client.put("/api/dashboard",json=records*2).status_code,400)
        self.assertEqual(self.client.get("/api/dashboard").get_json(),records)
    def test_invalid_snapshot(self):
        self.assertEqual(self.client.put("/api/dashboard",json=[{}]).status_code,400)
    def test_frontend(self):
        with self.client.get("/") as response:
            self.assertEqual(response.status_code,200)

if __name__ == "__main__":
    unittest.main()
