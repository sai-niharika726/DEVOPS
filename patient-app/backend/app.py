import os

import psycopg
from flask import Flask, jsonify, request
from psycopg.rows import dict_row

app = Flask(__name__)

SCHEMA = """
CREATE TABLE IF NOT EXISTS patients (
    id      SERIAL PRIMARY KEY,
    name    TEXT NOT NULL,
    age     INTEGER NOT NULL,
    ailment TEXT NOT NULL
)
"""
schema_ready = False


def connect():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "patients"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", ""),
        connect_timeout=3,
        client_encoding="utf8",
        row_factory=dict_row,
    )


def ensure_schema(conn):
    global schema_ready
    if not schema_ready:
        with conn.transaction():
            # Lock so that parallel workers or pods don't create the table together
            conn.execute("SELECT pg_advisory_xact_lock(1)")
            conn.execute(SCHEMA)
        schema_ready = True


@app.get("/api/healthz")
def healthz():
    """Liveness: the process is running. Does not touch the database."""
    return jsonify(status="ok")


@app.get("/api/readyz")
def readyz():
    """Readiness: the API can reach the database."""
    try:
        with connect() as conn:
            ensure_schema(conn)
            conn.execute("SELECT 1")
        return jsonify(status="ready")
    except psycopg.Error:
        app.logger.exception("Database not reachable")
        return jsonify(status="not ready"), 503


@app.get("/api/patients")
def list_patients():
    with connect() as conn:
        ensure_schema(conn)
        rows = conn.execute("SELECT * FROM patients ORDER BY id").fetchall()
    return jsonify(rows)


@app.post("/api/patients")
def add_patient():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="JSON object required"), 400
    name = str(data.get("name", "")).strip()
    ailment = str(data.get("ailment", "")).strip()
    try:
        age = int(data.get("age"))
    except (TypeError, ValueError):
        return jsonify(error="age must be a number"), 400
    if not name or not ailment or not 0 <= age <= 130:
        return jsonify(error="name, ailment and a valid age are required"), 400
    with connect() as conn:
        ensure_schema(conn)
        row = conn.execute(
            "INSERT INTO patients (name, age, ailment) VALUES (%s, %s, %s) RETURNING *",
            (name, age, ailment),
        ).fetchone()
    return jsonify(row), 201


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
