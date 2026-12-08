
"""Unit tests for the Task Management API."""

import os
import tempfile
import unittest

from app import app, init_db


class TestFlaskApplication(unittest.TestCase):
    """Test the Flask application endpoints."""

    def setUp(self):
        """Create an isolated temporary database for each test."""
        with tempfile.NamedTemporaryFile(delete=False) as db_file:
            self.db_file = db_file.name
        app.config["DATABASE"] = self.db_file
        init_db()

        self.client = app.test_client()

    def tearDown(self):
        """Remove the temporary database."""
        os.unlink(self.db_file)

    def test_home_page(self):
        """Verify the dashboard page loads successfully."""
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"TaskFlow", response.data)
        self.assertIn(b"search-task", response.data)
        self.assertIn(b"filter-status", response.data)

    def test_health_endpoint(self):
        """Verify the health endpoint response."""
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, {"status": "healthy"})

    def test_invalid_endpoint(self):
        """Verify an invalid endpoint returns HTTP 404."""
        response = self.client.get("/invalid")
        self.assertEqual(response.status_code, 404)

    def test_create_and_get_task(self):
        """Verify a task can be created and retrieved."""
        response = self.client.post(
            "/api/tasks",
            json={"title": "Learn Kubernetes"}
        )

        self.assertEqual(response.status_code, 201)

        task_id = response.json["id"]

        response = self.client.get("/api/tasks")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json), 1)
        self.assertEqual(response.json[0]["id"], task_id)

    def test_update_task(self):
        """Verify an existing task can be updated."""
        response = self.client.post(
            "/api/tasks",
            json={"title": "Learn Docker"}
        )

        task_id = response.json["id"]

        response = self.client.put(
            f"/api/tasks/{task_id}",
            json={"status": "completed"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["status"], "completed")

    def test_delete_task(self):
        """Verify an existing task can be deleted."""
        response = self.client.post(
            "/api/tasks",
            json={"title": "Learn Python"}
        )

        task_id = response.json["id"]

        response = self.client.delete(f"/api/tasks/{task_id}")

        self.assertEqual(response.status_code, 200)

        response = self.client.get("/api/tasks")
        self.assertEqual(response.json, [])

    def test_invalid_task(self):
        """Verify a task without a title is rejected."""
        response = self.client.post("/api/tasks", json={})
        self.assertEqual(response.status_code, 400)

    def test_persistence(self):
        """Verify tasks remain available across separate requests."""
        self.client.post(
            "/api/tasks",
            json={"title": "Persistent task"}
        )

        another_client = app.test_client()
        response = another_client.get("/api/tasks")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json), 1)
        self.assertEqual(
            response.json[0]["title"],
            "Persistent task"
        )


if __name__ == "__main__":
    unittest.main()
