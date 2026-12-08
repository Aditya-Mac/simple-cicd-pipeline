
"""Simple Flask application for the CI/CD pipeline."""

from flask import Flask, jsonify

app = Flask(__name__)


@app.route("/")
def home():
    """Return the application welcome message."""
    return "Hello! Version 2 deployed through Jenkins."


@app.route("/health")
def health():
    """Return the application health status."""
    return jsonify(status="healthy")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
