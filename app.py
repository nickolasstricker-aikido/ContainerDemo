"""
ContainerDemo - an INTENTIONALLY VULNERABLE Flask app for Aikido Security demos.
DO NOT deploy to the internet. Every issue below is deliberate.
"""
import os
import sqlite3
import subprocess

from flask import Flask, jsonify, request

app = Flask(__name__)

# DEMO: hardcoded secrets (AWS's documented example keys) -> Aikido secrets scanning
DEMO_AWS_ACCESS_KEY_ID = "AKIAIOSFODNN7EXAMPLE"
DEMO_AWS_SECRET_ACCESS_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
app.config["SECRET_KEY"] = "super-secret-dev-key"

DB_PATH = os.environ.get("DB_PATH", "/data/demo.db")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    with get_db() as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS invoices (id INTEGER PRIMARY KEY, customer TEXT, amount REAL)"
        )
        if conn.execute("SELECT COUNT(*) FROM invoices").fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO invoices (customer, amount) VALUES (?, ?)",
                [("acme", 1200.0), ("globex", 430.5), ("initech", 99.99)],
            )


@app.route("/")
def index():
    return jsonify(status="running", service="aikido-container-demo")


@app.route("/health")
def health():
    return jsonify(ok=True)


@app.route("/invoices")
def invoices():
    # DEMO: SQL injection -> SAST finding / Zen block. Try: /invoices?customer=' OR '1'='1
    customer = request.args.get("customer", "")
    query = f"SELECT * FROM invoices WHERE customer = '{customer}'"
    with get_db() as conn:
        rows = conn.execute(query).fetchall()
    return jsonify([dict(r) for r in rows])


@app.route("/ping")
def ping():
    # DEMO: command injection -> SAST finding. Try: /ping?host=127.0.0.1;id
    host = request.args.get("host", "127.0.0.1")
    out = subprocess.run(f"ping -c 1 {host}", shell=True, capture_output=True, text=True)
    return jsonify(stdout=out.stdout, stderr=out.stderr)


@app.route("/files")
def files():
    # DEMO: path traversal -> SAST finding. Try: /files?name=../../etc/passwd
    name = request.args.get("name", "readme.txt")
    with open(os.path.join("/data", name)) as f:
        return f.read()


if __name__ == "__main__":
    init_db()
    # DEMO: debug mode enabled
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8000)), debug=True)
