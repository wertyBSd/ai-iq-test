import json, os, re
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

TASKS, NEXT_ID = {}, 1
ALLOWED = {"todo", "in_progress", "done"}

def reset():
    global TASKS, NEXT_ID
    TASKS, NEXT_ID = {}, 1

def validate(data, partial=False):
    if not isinstance(data, dict):
        return "body must be json object"
    if not partial and "title" not in data:
        return "title is required"
    if "title" in data:
        t = data["title"]
        if not isinstance(t, str) or not t.strip():
            return "title is required"
        if len(t) > 100:
            return "title too long"
    if "description" in data:
        d = data["description"]
        if not isinstance(d, str) or len(d) > 500:
            return "description too long"
    if "status" in data and data["status"] not in ALLOWED:
        return "invalid status"
    return None

class H(BaseHTTPRequestHandler):
    def _json(self, code, payload=None):
        body = b"" if payload is None else json.dumps(payload, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if body: self.wfile.write(body)
    def _read(self):
        n = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(n).decode()) if n else {}
    def _tid(self, p):
        m = re.fullmatch(r"/tasks/(\d+)", p)
        return int(m.group(1)) if m else None
    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/health": return self._json(200, {"status": "ok"})
        if u.path == "/tasks":
            q = parse_qs(u.query); items = list(TASKS.values())
            st = q.get("status", [None])[0]
            s = q.get("search", [None])[0]
            if st: items = [t for t in items if t["status"] == st]
            if s:
                sl = s.lower()
                items = [t for t in items if sl in t["title"].lower() or sl in t["description"].lower()]
            return self._json(200, items)
        tid = self._tid(u.path)
        if tid is not None:
            t = TASKS.get(tid)
            return self._json(200, t) if t else self._json(404, {"error": "task not found"})
        return self._json(404, {"error": "not found"})
    def do_POST(self):
        p = urlparse(self.path).path
        if p == "/reset": reset(); return self._json(204)
        if p != "/tasks": return self._json(404, {"error": "not found"})
        try: data = self._read()
        except Exception: return self._json(400, {"error": "invalid json"})
        err = validate(data)
        if err: return self._json(400, {"error": err})
        global NEXT_ID
        t = {"id": NEXT_ID, "title": data["title"].strip(),
             "description": data.get("description", ""),
             "status": data.get("status", "todo")}
        TASKS[NEXT_ID] = t; NEXT_ID += 1
        return self._json(201, t)
    def do_PATCH(self):
        tid = self._tid(urlparse(self.path).path)
        if tid is None or tid not in TASKS: return self._json(404, {"error": "task not found"})
        try: data = self._read()
        except Exception: return self._json(400, {"error": "invalid json"})
        err = validate(data, partial=True)
        if err: return self._json(400, {"error": err})
        t = TASKS[tid]
        for f in ("title", "description", "status"):
            if f in data: t[f] = data[f].strip() if f == "title" else data[f]
        return self._json(200, t)
    def do_DELETE(self):
        tid = self._tid(urlparse(self.path).path)
        if tid is None or tid not in TASKS: return self._json(404, {"error": "task not found"})
        del TASKS[tid]; return self._json(204)
    def log_message(self, *a): pass

if __name__ == "__main__":
    HTTPServer(("127.0.0.1", int(os.environ.get("PORT", "8000"))), H).serve_forever()