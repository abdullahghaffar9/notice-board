"""Notice Board: a small web application that stores notices in PostgreSQL."""
import json
import mmap
import os
import socket
import time

import psycopg
from flask import Flask, abort, redirect, render_template, request, url_for

app = Flask(__name__)
CHUNK = b"x" * (1024 * 1024)
LOAD_TEST = os.environ.get("ENABLE_LOAD_TEST") == "true"


def query(sql, params=()):
    """Run one statement; connection settings come from the PG* variables."""
    with psycopg.connect(connect_timeout=5) as conn:
        cur = conn.execute(sql, params)
        return cur.fetchall() if cur.description else []


def init_db():
    with psycopg.connect(connect_timeout=5) as conn:
        # Pods can start together; the lock lets only one create the table.
        conn.execute("SELECT pg_advisory_xact_lock(1)")
        conn.execute(
            "CREATE TABLE IF NOT EXISTS notices ("
            "id SERIAL PRIMARY KEY, title TEXT NOT NULL, body TEXT NOT NULL, "
            "created TIMESTAMPTZ NOT NULL DEFAULT now())"
        )


@app.get("/")
def index():
    return page()


def page(error=None, status=200):
    notices = query("SELECT id, title, body, created FROM notices ORDER BY id DESC")
    html = render_template(
        "index.html", notices=notices, error=error, host=socket.gethostname()
    )
    return html, status


@app.post("/notices")
def add_notice():
    title = request.form.get("title", "").strip()
    body = request.form.get("body", "").strip()
    if not title or not body:
        return page("Title and message are both required.", 400)
    if len(title) > 100 or len(body) > 1000:
        return page("The title or message is too long.", 400)
    query("INSERT INTO notices (title, body) VALUES (%s, %s)", (title, body))
    return redirect(url_for("index"), 303)


@app.post("/notices/<int:notice_id>/delete")
def delete_notice(notice_id):
    query("DELETE FROM notices WHERE id = %s", (notice_id,))
    return redirect(url_for("index"), 303)


@app.get("/healthz")
def healthz():
    """Healthy only when the database answers."""
    query("SELECT 1")
    return {"status": "ok", "database": "connected"}


@app.get("/load")
def load():
    """Hold 10 MB for 10 seconds, to demonstrate memory-based autoscaling."""
    if not LOAD_TEST:
        abort(404)
    size = 10 * 1024 * 1024
    # mmap returns the memory to the system at once; Python's own heap keeps it.
    with mmap.mmap(-1, size) as block:
        for _ in range(size // len(CHUNK)):
            block.write(CHUNK)
        time.sleep(10)
    return {"held_bytes": size}
