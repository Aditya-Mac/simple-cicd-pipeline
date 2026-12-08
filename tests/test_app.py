import unittest
from app import app


class TestFlaskApplication(unittest.TestCase):

    def setUp(self):
        self.client = app.test_client()

    def test_home_page(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Hello!", response.data)

    def test_health_endpoint(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, {"status": "healthy"})

    def test_invalid_endpoint(self):
        response = self.client.get("/invalid")
        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()
