import unittest
from tracker import parse_asteroid_data

class TestAsteroidTracker(unittest.TestCase):
    def test_parse_asteroid_data(self):
        mock_payload = {
            "id": "3542519",
            "name": "(2010 PK9)",
            "is_potentially_hazardous_asteroid": True,
            "estimated_diameter": {
                "meters": {"estimated_diameter_min": 100.0, "estimated_diameter_max": 200.0}
            },
            "close_approach_data": [{
                "close_approach_date": "2026-12-12",
                "relative_velocity": {"kilometers_per_hour": "54000.1234"},
                "miss_distance": {"kilometers": "1500000.5678"}
            }]
        }
        result = parse_asteroid_data(mock_payload)
        self.assertEqual(result["nasa_id"], "3542519")
        self.assertTrue(result["is_hazardous"])
        self.assertEqual(result["avg_diameter_m"], "150.00")
        self.assertEqual(result["miss_distance_km"], "1500000.57")

if __name__ == "__main__":
    unittest.main()
