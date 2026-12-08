"""Unit tests for the Flask application."""

import unittest
from app import app


class TestFlaskApplication(unittest.TestCase):
    """Test the Flask application endpoints."""

    def setUp(self):
        """Initialize the Flask test client."""
        self.client = app.test_client()

    def test_home_page(self):
        """Verify the home page response."""
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Hello!", response.data)

    def test_health_endpoint(self):
        """Verify the health endpoint response."""
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, {"status": "healthy"})

    def test_invalid_endpoint(self):
        """Verify an invalid endpoint returns HTTP 404."""
        response = self.client.get("/invalid")
        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()
