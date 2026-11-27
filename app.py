"""CodeAlpha Backend Task 1 - Simple URL Shortener (Flask + SQLite)."""
import os
import secrets
import sqlite3
import string
from urllib.parse import urlparse

from flask import Flask, g, jsonify, redirect, render_template, request

DB_PATH = os.environ.get("DB_PATH", "urls.db")
ALPHABET = string.ascii_letters + string.digits  # base62
CODE_LENGTH = 6

app = Flask(__name__)


# ---------- database helpers ----------
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    with sqlite3.connect(DB_PATH) as db:
        db.execute(
            """CREATE TABLE IF NOT EXISTS urls (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   short_code TEXT UNIQUE NOT NULL,
                   original_url TEXT NOT NULL,
                   clicks INTEGER NOT NULL DEFAULT 0,
                   created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
               )"""
        )


# ---------- logic ----------
def is_valid_url(url: str) -> bool:
    parsed = urlparse(url)
    host = parsed.hostname or ""
    return parsed.scheme in ("http", "https") and ("." in host or host == "localhost")


def generate_code(db) -> str:
    """Random base62 code; retry on the (rare) collision."""
    while True:
        code = "".join(secrets.choice(ALPHABET) for _ in range(CODE_LENGTH))
        exists = db.execute(
            "SELECT 1 FROM urls WHERE short_code = ?", (code,)
        ).fetchone()
        if not exists:
            return code


# ---------- routes ----------
@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/shorten")
def shorten():
    data = request.get_json(silent=True) or {}
    url = (data.get("url") or "").strip()

    if not url:
        return jsonify(error="Field 'url' is required."), 400
    if "://" not in url:
        url = "https://" + url
    if not is_valid_url(url):
        return jsonify(error="Enter a valid http or https URL."), 400

    db = get_db()
    row = db.execute(
        "SELECT short_code FROM urls WHERE original_url = ?", (url,)
    ).fetchone()
    code = row["short_code"] if row else generate_code(db)
    if not row:
        db.execute(
            "INSERT INTO urls (short_code, original_url) VALUES (?, ?)", (code, url)
        )
        db.commit()

    return (
        jsonify(
            short_code=code,
            short_url=request.host_url + code,
            original_url=url,
        ),
        201 if not row else 200,
    )


@app.get("/api/stats/<code>")
def stats(code):
    row = get_db().execute(
        "SELECT short_code, original_url, clicks, created_at FROM urls WHERE short_code = ?",
        (code,),
    ).fetchone()
    if row is None:
        return jsonify(error="Short code not found."), 404
    return jsonify(dict(row))


@app.get("/<code>")
def follow(code):
    db = get_db()
    row = db.execute(
        "SELECT original_url FROM urls WHERE short_code = ?", (code,)
    ).fetchone()
    if row is None:
        return jsonify(error="Short code not found."), 404
    db.execute("UPDATE urls SET clicks = clicks + 1 WHERE short_code = ?", (code,))
    db.commit()
    return redirect(row["original_url"], code=302)


init_db()

if __name__ == "__main__":
    app.run(debug=True)
