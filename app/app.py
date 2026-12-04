import html
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import psycopg2


def query(sql):
    conn = psycopg2.connect(
        host=os.environ["DB_HOST"], port=os.environ["DB_PORT"],
        dbname=os.environ["DB_NAME"], user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"], connect_timeout=3,
    )
    try:
        with conn.cursor() as cur:
            cur.execute(sql)
            return cur.fetchall()
    finally:
        conn.close()


class Handler(BaseHTTPRequestHandler):
    def send(self, code, body, ctype="application/json"):
        data = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        try:
            if self.path == "/health":
                query("SELECT 1")
                self.send(200, json.dumps({"status": "ok", "db": "connected"}))
            elif self.path == "/api/items/count":
                self.send(200, str(query("SELECT COUNT(*) FROM items")[0][0]))
            elif self.path == "/":
                rows = "".join(
                    f"<tr><td>{i}</td><td>{html.escape(n)}</td></tr>\n"
                    for i, n in query("SELECT id, name FROM items ORDER BY id")
                )
                self.send(200, "<!doctype html>\n<h1>Items</h1>\n<table>\n"
                          + rows + "</table>\n", "text/html")
            else:
                self.send(404, json.dumps({"error": "not found"}))
        except Exception as e:
            print("ERROR:", e, flush=True)
            self.send(500, json.dumps({"error": "database unavailable"}))


ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
