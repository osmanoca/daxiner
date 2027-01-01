"""Daxîner — motora daxistinê: pel bi çend parçeyan bi hev re tên daxistin (HTTP Range).

- Parçe bi awayekî dînamîk tên parvekirin: gava parçeyek qediya, ya herî mezin a mayî du car dibe (wek IDM).
- Rawestandin û domandin: rewş di pelê .daxiner.json de tê tomarkirin; piştî girtina bernameyê jî didome.
- Eger server Range qebûl neke, bi yek parçeyê tê daxistin.
Tenê pirtûkxaneya standard a Python tê bikaranîn.
"""
import base64
import json
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36 Daxiner/1.0"
UA_OWN = "Mozilla/5.0 (compatible; Daxiner/1.2)"       # hin server UA ya jorîn (Chrome ya kevn) red dikin
OWN_HOSTS = set()
CHUNK = 64 * 1024
MIN_SPLIT = 1024 * 1024          # parçeyek ji 1 MB biçûktir dîsa nayê parvekirin
RETRIES = 8

# Rewş
LI_BENDE, TE_DAXISTIN, RAWESTIYAYI, QEDIYA, XELETI = "Li bendê", "Tê daxistin", "Rawestiyayî", "Qediya", "Xeletî"


class Limit:
    """Sînorê lezê ji bo hemû daxistinan bi hev re (bayt/ç; 0 = bêsînor)."""

    def __init__(self):
        self.rate, self.t, self.lock = 0, 0.0, threading.Lock()

    def take(self, n, stop):
        if not self.rate:
            return
        with self.lock:
            self.t = max(self.t, time.time()) + n / self.rate
            until = self.t
        while self.rate and not stop.is_set():
            left = until - time.time()
            if left <= 0:
                break
            time.sleep(min(left, 0.2))

    def set(self, rate):
        with self.lock:
            self.rate, self.t = max(0, int(rate)), 0.0


LIMIT = Limit()
PROXY = ""                       # vala: proxyya Windowsê


class _Redirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        r = super().redirect_request(req, fp, code, msg, headers, newurl)
        if r and urllib.parse.urlparse(newurl).netloc != urllib.parse.urlparse(req.full_url).netloc:
            r.remove_header("Authorization")       # şîfre tenê ji malpera xwe re
        return r


def set_proxy(p):
    global PROXY
    p = (p or "").strip()
    PROXY = p if not p or "://" in p else "http://" + p
    h = [_Redirect()]
    if PROXY:
        h.append(urllib.request.ProxyHandler({"http": PROXY, "https": PROXY}))
    urllib.request.install_opener(urllib.request.build_opener(*h))


set_proxy("")


def login(url, user, pw):
    """Serenavê têketinê (Basic), bi malpera ku jê re hatiye dayîn ve girêdayî."""
    return {"Authorization": "Basic " + base64.b64encode(f"{user}:{pw}".encode("utf-8")).decode("ascii"), "_auth": urllib.parse.urlparse(url).netloc}


def _dpapi(data, enc):
    """Bi hesabê Windowsê yê bikarhêner şîfre dike / vedike."""
    import ctypes
    from ctypes import wintypes as w

    class Blob(ctypes.Structure):
        _fields_ = [("n", w.DWORD), ("p", ctypes.c_void_p)]
    buf, out = ctypes.create_string_buffer(data, len(data)), Blob()
    src = Blob(len(data), ctypes.cast(buf, ctypes.c_void_p))
    crypt, free = ctypes.WinDLL("crypt32"), ctypes.WinDLL("kernel32").LocalFree
    free.argtypes = (ctypes.c_void_p,)
    f = crypt.CryptProtectData if enc else crypt.CryptUnprotectData
    if not f(ctypes.byref(src), None, None, None, None, 1, ctypes.byref(out)):
        raise OSError("DPAPI")
    try:
        return ctypes.string_at(out.p, out.n)
    finally:
        free(out.p)


def hide(extra):
    """Cookie û şîfre li ser dîskê bi şîfrekirî tên tomarkirin."""
    if not extra or not sys.platform.startswith("win"):
        return extra
    try:
        return {"enc": base64.b64encode(_dpapi(json.dumps(extra).encode("utf-8"), True)).decode("ascii")}
    except Exception:
        return {k: v for k, v in extra.items() if k == "Referer"}


def unhide(extra):
    if extra and "enc" in extra:
        try:
            return json.loads(_dpapi(base64.b64decode(extra["enc"]), False).decode("utf-8"))
        except Exception:
            return {}
    return extra


def _req(url, headers=None, method="GET", extra=None):
    h = {"User-Agent": UA_OWN if urllib.parse.urlparse(url).netloc in OWN_HOSTS else UA, "Accept": "*/*", "Accept-Encoding": "identity"}
    if extra:
        own = extra.get("_auth") == urllib.parse.urlparse(url).netloc
        h.update({k: v for k, v in extra.items() if v and k != "_auth" and (k != "Authorization" or own)})
    if headers:
        h.update(headers)
    return urllib.request.Request(url, headers=h, method=method)


def _open(url, headers=None, extra=None, timeout=30):
    """urlopen; eger server bi 403 red bike, carekê bi navê rast ê Daxînerê dîsa dipirse."""
    try:
        return urllib.request.urlopen(_req(url, headers, extra=extra), timeout=timeout)
    except urllib.error.HTTPError as e:
        host = urllib.parse.urlparse(e.geturl() or url).netloc
        if e.code != 403 or host in OWN_HOSTS:
            raise
        mine = {host, urllib.parse.urlparse(url).netloc} - OWN_HOSTS
        OWN_HOSTS.update(mine)
        try:
            return urllib.request.urlopen(_req(url, headers, extra=extra), timeout=timeout)
        except Exception:
            OWN_HOSTS.difference_update(mine)
            raise e


def _name_from(url, resp):
    cd = resp.headers.get("Content-Disposition", "") or ""
    m = re.search(r"filename\*\s*=\s*[^']*''([^;]+)", cd, re.I)
    if m:
        return urllib.parse.unquote(m.group(1)).strip().strip('"')
    m = re.search(r'filename\s*=\s*"?([^";]+)"?', cd, re.I)
    if m:
        return m.group(1).strip()
    path = urllib.parse.urlparse(resp.geturl() or url).path
    n = urllib.parse.unquote(os.path.basename(path))
    return n or "pel"


def safe_name(n):
    n = re.sub(r'[\\/:*?"<>|\r\n\t]+', "_", n).strip(" .")
    return n[:180] or "pel"


def probe(url, timeout=20, extra=None):
    """Agahiyên pelê: navê, mezinahî, gelo Range qebûl dike, navnîşana dawî (piştî redirect)."""
    try:
        r = _open(url, {"Range": "bytes=0-0"}, extra, timeout)
    except urllib.error.HTTPError as e:
        if e.code in (416, 405, 403, 501):                 # hin server Range-0 qebûl nakin: bê Range biceribîne
            r = urllib.request.urlopen(_req(url, extra=extra), timeout=timeout)
        else:
            raise
    with r:
        size, ranges = -1, False
        cr = r.headers.get("Content-Range")
        if r.status == 206 and cr and "/" in cr:
            tail = cr.rsplit("/", 1)[1].strip()
            if tail.isdigit():
                size, ranges = int(tail), True
        if size < 0:
            cl = r.headers.get("Content-Length")
            size = int(cl) if cl and cl.isdigit() else -1
        return {"name": safe_name(_name_from(url, r)), "size": size, "ranges": ranges, "url": r.geturl() or url,
                "type": r.headers.get("Content-Type", "")}


def sniff_ext(path):
    """Paşgira pelê ji naveroka wî (ji bo lînkên bê paşgir). Nenas be: vala."""
    try:
        with open(path, "rb") as f:
            b = f.read(16)
    except OSError:
        return ""
    for sig, ext in ((b"\xff\xd8\xff", ".jpg"), (b"\x89PNG", ".png"), (b"GIF8", ".gif"), (b"BM", ".bmp"), (b"%PDF", ".pdf"), (b"PK\x03\x04", ".zip"), (b"<svg", ".svg")):
        if b.startswith(sig):
            return ext
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
        return ".webp"
    if b[4:8] == b"ftyp":
        return ".avif" if b[8:12] in (b"avif", b"avis") else ".mp4"
    return ""


def unique_path(path):
    if not os.path.exists(path) and not os.path.exists(path + ".part"):
        return path
    b, e = os.path.splitext(path)
    i = 1
    while os.path.exists(f"{b} ({i}){e}") or os.path.exists(f"{b} ({i}){e}.part"):
        i += 1
    return f"{b} ({i}){e}"


class Download:
    """Daxistineke yekane. Parçe: {"s": destpêk, "e": dawî (tê de), "d": çiqas hatiye daxistin}."""

    def __init__(self, url, path, size=-1, ranges=False, parts_n=24, id=None, parts=None, status=LI_BENDE, added=None, done_at=None, error="", extra=None):
        self.id = id or f"{int(time.time() * 1000)}"
        self.url, self.path, self.size, self.ranges = url, path, size, ranges
        self.parts_n = max(1, int(parts_n))
        self.parts = parts or []
        self.status, self.error = status, error
        self.added, self.done_at = added or time.time(), done_at
        self.extra = extra or {}          # Cookie / Referer ji gerokê
        self._enc = (None, {})
        self.lock = threading.Lock()
        self.stop_ev = threading.Event()
        self.threads = []
        self.speed = 0.0
        self._hist = []            # (dem, bayt) ji bo hesabê lezê
        self.on_change = None

    # ---------------------------------------------------------------- tomarkirin
    def to_dict(self):
        with self.lock:
            return {"id": self.id, "url": self.url, "path": self.path, "size": self.size, "ranges": self.ranges,
                    "parts_n": self.parts_n, "parts": [dict(p) for p in self.parts], "status": self.status,
                    "added": self.added, "done_at": self.done_at, "error": self.error, "extra": self._hidden()}

    def _hidden(self):
        if self._enc[0] != self.extra:               # lîste nîv saniyeyê carekê tê tomarkirin: her car şîfre neke
            self._enc = (dict(self.extra), hide(self.extra))
        return self._enc[1]

    @classmethod
    def from_dict(cls, d):
        if d.get("cure") == "video":
            import video
            return video.VideoDownload.from_dict(d)
        if d.get("cure") == "malper":
            import malper
            return malper.SiteDownload.from_dict(d)
        st = d.get("status", LI_BENDE)
        if st == TE_DAXISTIN:
            st = RAWESTIYAYI          # bername hatibû girtin
        return cls(d["url"], d["path"], d.get("size", -1), d.get("ranges", False), d.get("parts_n", 24), d.get("id"),
                   d.get("parts") or [], st, d.get("added"), d.get("done_at"), d.get("error", ""), unhide(d.get("extra")))

    # ---------------------------------------------------------------- agahî
    @property
    def name(self):
        return os.path.basename(self.path)

    @property
    def done(self):
        with self.lock:
            return sum(p["d"] for p in self.parts)

    def progress(self):
        if self.status == QEDIYA:
            return 1.0
        if self.size and self.size > 0:
            return min(1.0, self.done / self.size)
        return 0.0

    def eta(self):
        if self.size <= 0 or self.speed <= 1:
            return None
        return max(0, (self.size - self.done) / self.speed)

    def active_parts(self):
        with self.lock:
            return sum(1 for p in self.parts if p.get("on"))

    def _notify(self):
        if self.on_change:
            try:
                self.on_change(self)
            except Exception:
                pass

    # ---------------------------------------------------------------- kontrol
    def start(self):
        if self.status in (TE_DAXISTIN, QEDIYA):
            return
        self.stop_ev.clear()
        self.status, self.error = TE_DAXISTIN, ""
        self._notify()
        threading.Thread(target=self._run, daemon=True, name=f"dax-{self.id}").start()

    def pause(self):
        if self.status == TE_DAXISTIN:
            self.stop_ev.set()
        elif self.status == LI_BENDE:
            self.status = RAWESTIYAYI
            self._notify()

    def clean(self):
        """Pelê nîvco (.part) jê dibe."""
        try:
            if os.path.exists(self.path + ".part"):
                os.remove(self.path + ".part")
        except OSError:
            pass

    def _run(self):
        try:
            if not self.parts:
                info = probe(self.url, extra=self.extra)
                self.url = info["url"]
                self.size, self.ranges = info["size"], info["ranges"]
                if self.size > 0 and self.ranges:
                    n = max(1, min(self.parts_n, self.size // MIN_SPLIT or 1))
                    step = self.size // n
                    self.parts = [{"s": i * step, "e": (self.size - 1 if i == n - 1 else (i + 1) * step - 1), "d": 0} for i in range(n)]
                else:
                    self.parts = [{"s": 0, "e": (self.size - 1 if self.size > 0 else -1), "d": 0}]
            for p in self.parts:
                p["on"] = False
            part_file = self.path + ".part"
            os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
            if not self.ranges:                    # bê Range nikare bidomîne: ji serî
                for p in self.parts:
                    p["d"] = 0
                open(part_file, "wb").close()
            elif not os.path.exists(part_file):
                for p in self.parts:
                    p["d"] = 0
                with open(part_file, "wb") as f:
                    if self.size > 0:
                        f.truncate(self.size)
            self._hist = [(time.time(), self.done)]
            self.threads = []
            with self.lock:
                todo = [p for p in self.parts if p["e"] < 0 or p["d"] < p["e"] - p["s"] + 1]
            for p in todo:
                self._spawn(p)
            # heta ku hemû parçe biqedin
            while True:
                alive = [t for t in self.threads if t.is_alive()]
                self._tick()
                if not alive:
                    break
                time.sleep(0.25)
            self.speed = 0
            if self.stop_ev.is_set():
                self.status = RAWESTIYAYI
            elif self.error:
                self.status = XELETI
            else:
                with self.lock:
                    left = [p for p in self.parts if p["e"] >= 0 and p["d"] < p["e"] - p["s"] + 1]
                if left:
                    self.status, self.error = XELETI, "Hin parçe neqediyan."
                else:
                    if self.size < 0:
                        self.size = self.done
                    final = self.path
                    if not os.path.splitext(final)[1]:
                        final += sniff_ext(part_file)
                        self.path = final
                    if os.path.exists(final):
                        final = unique_path(final)
                        self.path = final
                    os.replace(part_file, final)
                    self.status, self.done_at = QEDIYA, time.time()
        except Exception as e:
            self.status, self.error, self.speed = XELETI, _err(e), 0
        self._notify()

    def _tick(self):
        now, d = time.time(), self.done
        self._hist.append((now, d))
        while len(self._hist) > 2 and now - self._hist[0][0] > 4:
            self._hist.pop(0)
        t0, d0 = self._hist[0]
        self.speed = (d - d0) / (now - t0) if now > t0 else 0
        self._notify()

    def _spawn(self, p):
        t = threading.Thread(target=self._worker, args=(p,), daemon=True)
        self.threads.append(t)
        t.start()

    def _steal(self):
        """Parçeya herî mezin a mayî bike du; nîvê duyem ji bo threadeke nû."""
        if not self.ranges or self.stop_ev.is_set():
            return None
        with self.lock:
            best, rem = None, 0
            for p in self.parts:
                if not p.get("on") or p["e"] < 0:
                    continue
                r = p["e"] - (p["s"] + p["d"]) + 1
                if r > rem:
                    best, rem = p, r
            if not best or rem < 2 * MIN_SPLIT:
                return None
            mid = best["s"] + best["d"] + rem // 2
            new = {"s": mid, "e": best["e"], "d": 0}
            best["e"] = mid - 1
            self.parts.append(new)
            self.parts.sort(key=lambda x: x["s"])
            return new

    def _worker(self, p):
        tries = 0
        with self.lock:
            p["on"] = True
        try:
            while not self.stop_ev.is_set():
                pos = p["s"] + p["d"]
                if p["e"] >= 0 and pos > p["e"]:
                    break
                hdr = {}
                if self.ranges:
                    hdr["Range"] = f"bytes={pos}-{p['e']}" if p["e"] >= 0 else f"bytes={pos}-"
                try:
                    with _open(self.url, hdr, self.extra) as r, open(self.path + ".part", "r+b") as f:
                        if self.ranges and r.status != 206:
                            raise IOError("Server parçe (Range) êdî qebûl nake.")
                        f.seek(pos)
                        while not self.stop_ev.is_set():
                            with self.lock:
                                size = 8192 if LIMIT.rate else CHUNK
                                want = size if p["e"] < 0 else min(size, p["e"] - (p["s"] + p["d"]) + 1)
                            if want <= 0:
                                break
                            b = r.read(want)
                            if not b:
                                if p["e"] < 0:
                                    with self.lock:
                                        p["e"] = p["s"] + p["d"] - 1     # dawiya pelê bê mezinahî
                                break
                            f.write(b)
                            with self.lock:
                                p["d"] += len(b)
                            tries = 0
                            LIMIT.take(len(b), self.stop_ev)
                    if p["e"] >= 0 and p["s"] + p["d"] <= p["e"] and not self.stop_ev.is_set():
                        raise IOError("Girêdan qut bû.")
                    break
                except Exception as e:
                    if self.stop_ev.is_set():
                        break
                    tries += 1
                    if tries > RETRIES or not self.ranges:
                        self.error = _err(e)
                        self.stop_ev.set()
                        break
                    time.sleep(min(10, 1.5 * tries))
        finally:
            with self.lock:
                p["on"] = False
        # parçe qediya: ji yên mayî parçeyek bigire (wek IDM)
        if not self.stop_ev.is_set():
            np_ = self._steal()
            if np_:
                self._worker(np_)


def _err(e):
    if isinstance(e, urllib.error.HTTPError):
        return f"Server: {e.code} {e.reason}"
    if isinstance(e, urllib.error.URLError):
        return f"Girêdan: {e.reason}"
    return str(e) or e.__class__.__name__


def fmt_size(n):
    if n is None or n < 0:
        return "?"
    for u in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or u == "TB":
            return f"{n:.0f} {u}" if u == "B" else f"{n:.1f} {u}".replace(".", ",")
        n /= 1024


def fmt_time(s):
    if s is None:
        return ""
    s = int(s)
    if s >= 3600:
        return f"{s // 3600} st {s % 3600 // 60} dq"
    if s >= 60:
        return f"{s // 60} dq {s % 60} ç"
    return f"{s} ç"


class Store:
    """Lîsteya daxistinan û mîheng di %APPDATA%\\Daxiner de."""

    def __init__(self, folder):
        self.folder = folder
        os.makedirs(folder, exist_ok=True)
        self.f_list = os.path.join(folder, "daxistin.json")
        self.f_cfg = os.path.join(folder, "miheng.json")
        self.lock = threading.Lock()

    def load(self):
        try:
            with open(self.f_list, encoding="utf-8") as f:
                return [Download.from_dict(d) for d in json.load(f)]
        except Exception:
            return []

    def save(self, items):
        data = [d.to_dict() for d in items]
        with self.lock:
            tmp = self.f_list + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False)
            os.replace(tmp, self.f_list)

    def cfg(self):
        d = {"folder": os.path.join(os.path.expanduser("~"), "Downloads"), "parts": 24, "max_active": 3, "clipboard": True, "by_kind": False, "notify": True}
        try:
            with open(self.f_cfg, encoding="utf-8") as f:
                d.update(json.load(f))
        except Exception:
            pass
        if d.get("cfg_ver", 1) < 2:          # guhertoya 1.1: parçeyên bingehîn 8 → 24
            if d.get("parts") == 8:
                d["parts"] = 24
            d["cfg_ver"] = 2
        if d["cfg_ver"] < 3:                 # daxistin rasterast diçin Downloads; dabeşkirin tenê bi daxwaza bikarhêner
            d["by_kind"], d["cfg_ver"] = False, 3
        return d

    def save_cfg(self, d):
        with open(self.f_cfg, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
