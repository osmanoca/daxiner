"""Pira (bridge): servera herêmî ya biçûk li 127.0.0.1:47321 ku pêveka Chrome daxistinan dişîne Daxînerê.

Tenê ji vê komputerê (127.0.0.1) û tenê ji pêvekan (Origin: chrome-extension:// …) qebûl dike,
da ku malperên din nikaribin bi dizî daxistinan bişînin.
Herwiha dihêle ku tenê yek Daxîner vebe: ya duyem ji ya ewil re dibêje "xwe nîşan bide" û digire.
"""
import json
import queue
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from guherto import VER

PORT = 47321
inbox = queue.Queue()        # {"type": "add", ...} an {"type": "show"}


def _ok_origin(o):
    return (not o) or o.startswith(("chrome-extension://", "moz-extension://", "extension://"))


class _H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def _send(self, code, obj):
        b = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        o = self.headers.get("Origin", "")
        if o and _ok_origin(o):
            self.send_header("Access-Control-Allow-Origin", o)
        self.end_headers()
        self.wfile.write(b)

    def do_OPTIONS(self):
        o = self.headers.get("Origin", "")
        if not _ok_origin(o):
            self.send_response(403); self.send_header("Content-Length", "0"); self.end_headers(); return
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", o)
        self.send_header("Access-Control-Allow-Methods", "GET, POST")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self):
        if not _ok_origin(self.headers.get("Origin", "")):
            return self._send(403, {"ok": False})
        if self.path.startswith("/ping"):
            return self._send(200, {"ok": True, "app": "Daxiner", "ver": VER})
        if self.path.startswith("/peveka"):
            inbox.put({"type": "peveka"})
            return self._send(200, {"ok": True})
        if self.path.startswith("/show"):
            inbox.put({"type": "show"})
            return self._send(200, {"ok": True})
        self._send(404, {"ok": False})

    def do_POST(self):
        if not _ok_origin(self.headers.get("Origin", "")) or self.path not in ("/add", "/list"):
            return self._send(403, {"ok": False})
        try:
            n = min(int(self.headers.get("Content-Length", "0")), 200000 if self.path == "/add" else 8000000)
            d = json.loads(self.rfile.read(n).decode("utf-8"))
            if self.path == "/list":              # pelên rûpelekê: hemû an yek beş (wêne, belge…)
                items = [{"url": str(x["url"]), "name": str(x.get("name") or ""), "w": int(x.get("w") or 0), "h": int(x.get("h") or 0),
                          "g": str(x.get("g") or ""), "file": str(x.get("file") or "")}
                         for x in d.get("items", [])[:5000] if str(x.get("url", "")).startswith(("http://", "https://"))]
                if not items:
                    return self._send(400, {"ok": False, "error": "items"})
                inbox.put({"type": "list", "kind": str(d.get("kind") or "all"), "page": str(d.get("page") or ""),
                           "title": str(d.get("title") or ""), "cookie": str(d.get("cookie") or ""), "items": items})
                return self._send(200, {"ok": True})
            url = str(d.get("url", ""))
            if not url.startswith(("http://", "https://")):
                return self._send(400, {"ok": False, "error": "url"})
            if d.get("site"):                     # "Malperê daxe…" di menuya gerokê de
                inbox.put({"type": "site", "url": url})
                return self._send(200, {"ok": True})
            inbox.put({"type": "add", "url": url, "name": str(d.get("filename") or ""), "size": int(d.get("size") or -1),
                       "referer": str(d.get("referrer") or ""), "cookie": str(d.get("cookie") or ""), "ask": bool(d.get("ask", True))})
            self._send(200, {"ok": True})
        except Exception as e:
            self._send(400, {"ok": False, "error": str(e)})


def start(cmd="show", url=""):
    """Serverê dest pê dike. Eger Daxînerek din jixwe vekirî be, False vedigerîne (û fermanê jê re dişîne)."""
    try:
        srv = ThreadingHTTPServer(("127.0.0.1", PORT), _H)
    except OSError:
        try:
            if url:
                urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{PORT}/add", json.dumps({"url": url}).encode()), timeout=3).read()
            else:
                urllib.request.urlopen(f"http://127.0.0.1:{PORT}/{cmd}", timeout=2).read()
        except Exception:
            pass
        return False
    if url:
        inbox.put({"type": "add", "url": url})
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True, name="pira").start()
    return True
