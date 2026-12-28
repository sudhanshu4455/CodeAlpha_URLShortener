import os
import re
import secrets
import sqlite3
from urllib.parse import urlparse

from flask import Flask, abort, flash, redirect, render_template, request, url_for

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key")
DATABASE = os.path.join(os.path.dirname(__file__), "database.db")
CODE_LENGTH = 7


def get_db():
    """Open a SQLite connection and return rows as dictionary-like objects."""
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    """Create the URL table if it does not already exist."""
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS urls (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                short_code TEXT NOT NULL UNIQUE,
                original_url TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        db.commit()


def normalize_url(value):
    """Add https:// when the user omits a scheme and validate the URL."""
    value = (value or "").strip()
    if not value:
        return None

    if not re.match(r"^https?://", value, flags=re.IGNORECASE):
        value = "https://" + value

    parsed = urlparse(value)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return None
    if any(char.isspace() for char in value):
        return None
    return value


def create_short_code():
    """Generate a URL-safe random code and check that it is not already used."""
    alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    with get_db() as db:
        while True:
            code = "".join(secrets.choice(alphabet) for _ in range(CODE_LENGTH))
            exists = db.execute(
                "SELECT 1 FROM urls WHERE short_code = ?", (code,)
            ).fetchone()
            if not exists:
                return code


@app.route("/", methods=["GET", "POST"])
def index():
    short_url = None
    original_url = None

    if request.method == "POST":
        original_url = normalize_url(request.form.get("url"))
        if not original_url:
            flash("Please enter a valid website URL, such as https://example.com.", "error")
            return render_template("index.html")

        code = create_short_code()
        try:
            with get_db() as db:
                db.execute(
                    "INSERT INTO urls (short_code, original_url) VALUES (?, ?)",
                    (code, original_url),
                )
                db.commit()
        except sqlite3.IntegrityError:
            flash("Could not create a unique link. Please try again.", "error")
            return render_template("index.html")

        short_url = url_for("redirect_short_url", short_code=code, _external=True)
        flash("Your short link is ready!", "success")

    return render_template(
        "index.html",
        short_url=short_url,
        original_url=original_url,
    )


@app.route("/api/shorten", methods=["POST"])
def api_shorten():
    """JSON API: POST {"url": "https://example.com"}."""
    data = request.get_json(silent=True) or {}
    original_url = normalize_url(data.get("url"))

    if not original_url:
        return {"error": "Provide a valid URL in the 'url' field."}, 400

    code = create_short_code()
    with get_db() as db:
        db.execute(
            "INSERT INTO urls (short_code, original_url) VALUES (?, ?)",
            (code, original_url),
        )
        db.commit()

    return {
        "short_code": code,
        "original_url": original_url,
        "short_url": url_for("redirect_short_url", short_code=code, _external=True),
    }, 201


@app.route("/<short_code>")
def redirect_short_url(short_code):
    """Find a short code and redirect the visitor to its original URL."""
    with get_db() as db:
        record = db.execute(
            "SELECT original_url FROM urls WHERE short_code = ?", (short_code,)
        ).fetchone()

    if record is None:
        abort(404)

    return redirect(record["original_url"], code=302)


@app.errorhandler(404)
def not_found(_error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
