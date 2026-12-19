"""Shared film poll. Run with python server.py (Python 3.10+)."""
import json
import os
import re
import sqlite3
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FILMS = ("kopa", "namuose")


def make_server(address, database):
    with closing(sqlite3.connect(database)) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS votes (
            id TEXT PRIMARY KEY, film TEXT NOT NULL
        )""")
    server = ThreadingHTTPServer(address, Handler)
    server.database = database
    return server


class Handler(BaseHTTPRequestHandler):
    def reply(self, body, mime="application/json"):
        self.send_response(200)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.partition("?")[0]
        if path in ("/", "/index.html"):
            self.reply((ROOT / "index.html").read_bytes(), "text/html")
        elif path == "/votes":
            self.results()
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/votes":
            return self.send_error(404)
        if self.headers.get_content_type() != "application/json":
            return self.send_error(415)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 512:
                return self.send_error(400)
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict) or data.get("film") not in FILMS:
                return self.send_error(400)
            if not re.fullmatch("[0-9a-f]{32}", data.get("id", "")):
                return self.send_error(400)
        except (ValueError, TypeError, RecursionError):
            return self.send_error(400)
        self.results(data)

    def results(self, vote=None):
        try:
            with closing(sqlite3.connect(self.server.database)) as db, db:
                if vote:
                    args = (vote["id"], vote["film"])
                    db.execute("INSERT INTO votes VALUES (?, ?) ON CONFLICT(id) DO NOTHING", args)
                    if not db.execute("SELECT 1 FROM votes WHERE id=? AND film=?", args).fetchone():
                        return self.send_error(409)
                counts = dict.fromkeys(FILMS, 0)
                counts.update(db.execute("SELECT film, count(*) FROM votes GROUP BY film"))
        except sqlite3.Error:
            return self.send_error(503)
        self.reply(json.dumps(counts).encode())


if __name__ == "__main__":
    address = (os.getenv("HOST", "127.0.0.1"), int(os.getenv("PORT", "8000")))
    with make_server(address, os.getenv("VOTES_DB", ROOT / "votes.sqlite3")) as server:
        print("http://%s:%d" % server.server_address)
        server.serve_forever()
