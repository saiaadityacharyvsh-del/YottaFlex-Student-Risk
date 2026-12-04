import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import app


class DashboardRouteTests(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_health(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "ok")

    def test_overview(self):
        response = self.client.get("/api/overview")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["total_students"], 5000)
        self.assertIn("High", data["risk_distribution"])

    def test_student_search(self):
        response = self.client.get("/api/students?q=STU-2026-000001")
        self.assertEqual(response.status_code, 200)
        self.assertGreaterEqual(response.get_json()["total"], 1)

    def test_student_profile(self):
        response = self.client.get("/api/students/STU-2026-000001")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["student"]["student_id"], "STU-2026-000001")


if __name__ == "__main__":
    unittest.main()
