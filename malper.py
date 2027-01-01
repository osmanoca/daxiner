"""Daxîner — malper: peldankeke malperê, rûpelek, an hemû malper bi her tiştî tê qeydkirin (wek HTTrack).

- Peldankên malperê wek xwe dimînin; tiştên ji malperên din (wêne, CSS…) dikevin "_derve/<malper>/".
- Di dawiyê de lînkên di HTML û CSSê de dibin lînkên herêmî, da ku kopî bê înternet jî vebe.
- Rewş di peldankê de ".daxiner-malper.json" e: rawestandin û domandin. Gava qediya, ew pel jê diçe.
- Cookie nayên şandin: gerîna hemû lînkan bi hesabekî vekirî dikare tiştan biguherîne (mînak lînka "jê bibe").
"""
import collections
import hashlib
import html
import json
import mimetypes
import os
import re
import shutil
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

import motor

FOLDER, PAGE, SITE = "peldank", "rupel", "malper"
MAX_FILES = 20000
WORKERS = 6
STATE = ".daxiner-malper.json"
PARSE_MAX = 20 * 1024 * 1024

_TAG = re.compile(r"<!--.*?-->|<(script|style)\b([^>]*)>(.*?)</\1\s*>|<([a-zA-Z][\w:-]*)((?:\"[^\"]*\"|'[^']*'|[^'\">])*)>", re.S | re.I)
_ATTR = re.compile(r"""(?<![\w-])(href|src|srcset|poster|data-src|data-srcset|data-original|data|background|style)(\s*=\s*)("[^"]*"|'[^']*'|[^\s"'>]+)""", re.I)
_CSS = re.compile(r"""(url\(\s*)("[^"]*"|'[^']*'|[^"')\s]+)(\s*\))|(@import\s+)("[^"]*"|'[^']*')""", re.I)
_LISTING = re.compile(r"<title>\s*(index of|directory listing)|\[to parent directory\]|>\s*parent directory\s*<", re.I)
_BAD_NAMES = re.compile(r"^(con|prn|aux|nul|com\d|lpt\d)(\.|$)", re.I)


# ---------------------------------------------------------------------- lînk
def canon(url):
    """Lînk bê #…, bi tîpên qebûlkirî; vala: nayê daxistin."""
    try:
        u = urllib.parse.urlsplit(url.strip())
        if u.scheme.lower() not in ("http", "https") or not u.hostname or len(url) > 1500:
            return ""
        host = u.hostname.lower().encode("idna").decode("ascii") if not u.hostname.isascii() else u.hostname.lower()
        port = f":{u.port}" if u.port and u.port != {"http": 80, "https": 443}[u.scheme.lower()] else ""
        path = urllib.parse.quote(u.path or "/", safe="/%:@!$&'()*+,;=~-._")
        parts = []                                         # "." û ".." ên mayî
        for p in path.split("/"):
            if p == "..":
                del parts[1:][-1:]
                if len(parts) > 1:
                    parts.pop()
            elif p != ".":
                parts.append(p)
        path = "/".join(parts)
        return urllib.parse.urlunsplit((u.scheme.lower(), host + port, path if path.startswith("/") else "/" + path,
                                        urllib.parse.quote(u.query, safe="=&%:@!$'()*+,;/?~-._[]"), ""))
    except ValueError:
        return ""


def site_of(url):
    h = urllib.parse.urlsplit(url).netloc
    return h[4:] if h.startswith("www.") else h


def key_of(url):
    """http/https û www. heman tişt in."""
    u = urllib.parse.urlsplit(url)
    return site_of(url) + urllib.parse.unquote(u.path) + ("?" + u.query if u.query else "")


def prefix_of(url):
    """Peldanka lînkê: /a/b/c.html -> /a/b/"""
    return urllib.parse.urlsplit(url).path.rpartition("/")[0] + "/"


def trap(url):
    """Lînkên bêdawî: heman peldank gelek caran li pey hev."""
    parts = [p for p in urllib.parse.urlsplit(url).path.split("/") if p]
    return len(parts) > 25 or any(n > 3 for n in collections.Counter(parts).values())


def _css(text, base, fn, dec):
    def rep(m):
        raw = (m[2] or m[5])
        q = raw[0] if raw[0] in "\"'" else ""
        v = dec(raw.strip("\"'"))
        if not v or v.startswith(("data:", "#")):
            return m[0]
        new = fn(urllib.parse.urljoin(base, v), "asset")
        if new is None:
            return m[0]
        return f"{m[1]}{q}{new}{q}{m[3]}" if m[2] else f"{m[4]}{q}{new}{q}"
    return _CSS.sub(rep, text)


def walk(data, base, css, charset, fn):
    """Her lînka di HTML an CSSê de dide fn(lînk, "page"|"asset"); ya ku fn vedigerîne dikeve şûna wê (None: wek xwe bimîne).

    Nivîs wek latin-1 tê xwendin: bayt nayên guhertin, tenê lînk bi charseta rast tên vekirin.
    """
    def dec(s):
        try:
            return s.encode("latin-1").decode(charset or "utf-8")
        except (UnicodeError, LookupError):
            return s
    text = data.decode("latin-1")
    if css:
        return _css(text, base, fn, dec).encode("latin-1", "xmlcharrefreplace")
    here = [base]

    def one(v, kind):
        v = html.unescape(dec(v)).strip()
        if not v or v.startswith("#") or re.match(r"^(data|javascript|mailto|tel|blob|about):", v, re.I):
            return None
        try:
            full = urllib.parse.urljoin(here[0], v)
        except ValueError:
            return None
        frag = urllib.parse.urlsplit(full).fragment
        new = fn(full, kind)
        return None if new is None else html.escape(new + ("#" + frag if frag else ""), quote=True)

    def attrs(tag, body):
        t = tag.lower()
        rel = re.search(r"""\brel\s*=\s*["']?([^"'>]*)""", body, re.I) if t == "link" else None
        if rel and not re.search(r"stylesheet|icon|manifest|preload", rel[1], re.I):
            return body                                    # canonical, alternate, dns-prefetch…
        if t == "base":
            m = re.search(r"""\bhref\s*=\s*("[^"]*"|'[^']*'|[^\s>]+)""", body, re.I)
            if m:
                here[0] = urllib.parse.urljoin(here[0], html.unescape(dec(m[1].strip("\"'"))))
                return body[:m.start()] + body[m.end():]
            return body

        def rep(m):
            name, raw = m[1].lower(), m[3]
            q = raw[0] if raw[0] in "\"'" else ""
            v = raw.strip("\"'")
            if name == "style":
                n = _css(html.unescape(v), here[0], fn, dec) if "url(" in v.lower() else None
                return m[0] if n is None else f'{m[1]}{m[2]}"{html.escape(n, quote=True)}"'
            if name == "data" and t != "object":
                return m[0]
            if name.endswith("srcset"):
                out = []
                for c in re.findall(r"[^\s,]\S*(?:\s+[\d.]+[wxh])?", v):
                    u, _, d = c.rstrip(",").partition(" ")
                    out.append(((one(u, "asset") or u) + " " + d).strip())
                return f'{m[1]}{m[2]}"{", ".join(out)}"'
            new = one(v, "page" if t in ("a", "area", "iframe", "frame") else "asset")
            return m[0] if new is None else f'{m[1]}{m[2]}{q or chr(34)}{new}{q or chr(34)}'
        return _ATTR.sub(rep, body)

    def tag(m):
        if m[1]:                                           # script, style
            inner = _css(m[3], here[0], fn, dec) if m[1].lower() == "style" else m[3]
            return f"<{m[1]}{attrs(m[1], m[2])}>{inner}</{m[1]}>"
        if not m[4]:
            return m[0]
        return f"<{m[4]}{attrs(m[4], m[5])}>"
    return _TAG.sub(tag, text).encode("latin-1", "xmlcharrefreplace")


# ---------------------------------------------------------------------- nav
def _part(s):
    s = motor.safe_name(urllib.parse.unquote(s, errors="replace"))
    s = re.sub(r"[\x00-\x1f]", "_", s)
    b, e = os.path.splitext(s)
    s = b[:80].rstrip(" .") + e[:12] if len(s) > 80 else s
    return "_" + s if _BAD_NAMES.match(s) else s


def local_path(url, root_site, prefix, ctype):
    """Riya pelê di peldankê de: wek ya malperê."""
    u = urllib.parse.urlsplit(url)
    path = u.path
    same = site_of(url) == root_site
    if same and prefix != "/" and path.startswith(prefix):
        path = "/" + path[len(prefix):]
    dirs, _, name = path.rpartition("/")
    parts = [_part(p) for p in dirs.split("/") if p]
    is_html = ctype in ("text/html", "application/xhtml+xml")
    name = _part(name) if name else "index.html"
    b, e = os.path.splitext(name)
    if u.query:
        b += "_" + hashlib.sha1(u.query.encode()).hexdigest()[:8]
    if is_html and e.lower() not in (".html", ".htm", ".xhtml"):
        e += ".html"
    elif ctype == "text/css" and e.lower() != ".css":
        e += ".css"
    elif not e and not is_html:
        e = mimetypes.guess_extension(ctype or "") or ""
    if not same:
        parts = ["_derve", _part(u.netloc)] + parts
    rel = "/".join(parts + [b + e])
    if len(rel) > 150:                                     # riya dirêj li Windowsê nayê vekirin
        rel = "/".join(parts[:2])[:60].rstrip("/ .") + "/" + hashlib.sha1(url.encode()).hexdigest()[:16] + e[:12]
        rel = rel.lstrip("/")
    return rel


def folder_name(url, mode):
    u = urllib.parse.urlsplit(canon(url) or url)
    host = site_of(u.geturl()).replace(":", "_") or "malper"
    bits = [p for p in (prefix_of(u.geturl()) if mode == FOLDER else u.path).split("/") if p]
    return motor.safe_name(host + ("" if mode == SITE or not bits else " - " + _part(bits[-1])[:60]))


class SiteDownload(motor.Download):
    """Malperek di lîsteyê de yek rêz e; path peldanka wê ye."""

    def __init__(self, url, path, mode=SITE, max_files=MAX_FILES, id=None, **kw):
        kw.setdefault("ranges", True)
        super().__init__(url, path, id=id or f"m{int(time.time() * 1000)}", **kw)
        self.mode, self.max_files = mode, max(1, int(max_files))
        self.n_ok, self.n_bad, self.n_left = 0, 0, 0
        self.map, self.queue, self.seen, self.rels, self.bad = {}, collections.deque(), set(), set(), set()
        self.cv, self.busy, self.site, self.prefix, self.map_alias = threading.Condition(), 0, "", "/", {}

    def to_dict(self):
        d = super().to_dict()
        d.update(cure="malper", mode=self.mode, max_files=self.max_files, n_ok=self.n_ok, n_bad=self.n_bad)
        return d

    @classmethod
    def from_dict(cls, d):
        st = d.get("status", motor.LI_BENDE)
        x = cls(d["url"], d["path"], d.get("mode", SITE), d.get("max_files", MAX_FILES), d.get("id"), size=d.get("size", -1), parts=d.get("parts") or [],
                status=motor.RAWESTIYAYI if st == motor.TE_DAXISTIN else st, added=d.get("added"), done_at=d.get("done_at"), error=d.get("error", ""))
        x.n_ok, x.n_bad = d.get("n_ok", 0), d.get("n_bad", 0)
        return x

    def start_page(self):
        """Rûpela destpêkê ya li ser dîskê, an peldank."""
        p = os.path.join(self.path, "index.html")
        return p if self.mode != FOLDER and os.path.isfile(p) else self.path

    def remove_files(self):
        shutil.rmtree(self.path, ignore_errors=True)       # ev peldank ji aliyê me ve, tenê ji bo vê malperê hatiye çêkirin

    def clean(self):
        """Kopiya nîvco: tenê pelên ku me daxistine, paşê peldankên vala."""
        st = self._load()
        if st is None:
            return
        for e in st["map"].values():
            for p in (e["rel"], e["rel"] + ".part"):
                try:
                    os.remove(os.path.join(self.path, *p.split("/")))
                except OSError:
                    pass
        try:
            os.remove(os.path.join(self.path, STATE))
        except OSError:
            pass
        for r, _, _ in os.walk(self.path, topdown=False):
            try:
                os.rmdir(r)
            except OSError:
                pass
        self.n_ok = self.n_bad = 0

    # ---------------------------------------------------------------- rewş
    def _load(self):
        try:
            with open(os.path.join(self.path, STATE), encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            return None

    def _save(self):
        with self.cv:
            data = json.dumps({"map": self.map, "site": self.site, "prefix": self.prefix, "alias": self.map_alias, "bytes": self.parts[0]["d"]}, ensure_ascii=False)
        p = os.path.join(self.path, STATE)
        with open(p + ".tmp", "w", encoding="utf-8") as f:
            f.write(data)
        os.replace(p + ".tmp", p)

    # ---------------------------------------------------------------- gerîn
    def _want(self, url, kind, parent):
        """Gelo ev lînk bi moda hilbijartî ya me ye?"""
        if trap(url):
            return False
        same = site_of(url) == self.site
        if self.mode == PAGE:
            return kind == "asset"
        if self.mode == FOLDER:
            u = urllib.parse.urlsplit(url)
            return same and u.path.startswith(self.prefix) and not (parent and u.query and u.path.endswith("/"))      # ?C=N;O=D: tenê rêzkirin e
        return same or kind == "asset"

    def _push(self, url, kind, ref="", parent=False):
        url = canon(url)
        if not url or not self._want(url, kind, parent):
            return
        k = key_of(url)
        with self.cv:
            if k in self.seen or len(self.seen) >= self.max_files:
                return
            self.seen.add(k)
            self.queue.append((url, kind, ref))
            self.cv.notify()

    def _scan(self, data, url, e, listing=False):
        """Lînkên pelekî dixe rêzê."""
        def fn(u, kind):
            self._push(u, kind, url, listing)
            return None
        walk(data, url, e["t"] == "text/css", e.get("cs"), fn)

    def _reserve(self, url, ctype):
        rel = local_path(url, self.site, self.prefix if self.mode == FOLDER else "/", ctype)
        with self.cv:                                      # li Windowsê A.html û a.html heman pel in; "x" nikare hem pel hem peldank be
            k = key_of(url)
            if k in self.held:                             # ceribandina duyem a heman pelî
                return self.held[k]
            bits = rel.split("/")
            for i in range(1, len(bits)):
                if "/".join(bits[:i]).lower() in self.rels:
                    bits[i - 1] += "_"
            rel = "/".join(bits)
            if rel.lower() in self.rels or rel.lower() in self.dirs:
                b, x = os.path.splitext(rel)
                rel = f"{b}_{hashlib.sha1(url.encode()).hexdigest()[:8]}{x}"
            self._hold(rel)
            self.held[k] = rel
        return rel

    def _hold(self, rel):
        self.rels.add(rel.lower())
        bits = rel.lower().split("/")
        self.dirs.update("/".join(bits[:i]) for i in range(1, len(bits)))

    def _fetch(self, url, kind, ref):
        k, first = key_of(url), not ref
        tries = 0
        while not self.stop_ev.is_set():
            try:
                with urllib.request.urlopen(motor._req(url, {"User-Agent": motor.UA_OWN}, extra={"Referer": ref} if ref else None), timeout=30) as r:
                    final = canon(r.geturl()) or url
                    if first:                              # malper dibe ku biçe navnîşaneke din (mînak www.)
                        self.site, self.prefix = site_of(final), prefix_of(final)
                    fk = key_of(final)
                    if fk != k:
                        if not first and (not self._want(final, kind, False)):
                            return
                        with self.cv:
                            self.map_alias[k] = fk
                            if fk in self.seen and not first and self.owner.get(fk) != k:
                                return                     # wê yeka din jixwe tê girtin
                            self.seen.add(fk)
                            self.owner[fk] = k
                    ct = (r.headers.get_content_type() or "").lower()
                    page = ct in ("text/html", "application/xhtml+xml")
                    e = {"u": final, "t": ct, "cs": r.headers.get_content_charset() or ""}
                    data = None
                    if (page or ct == "text/css") and int(r.headers.get("Content-Length") or 0) < PARSE_MAX:
                        data = b""
                        while len(data) < PARSE_MAX:
                            b = r.read(motor.CHUNK)
                            if not b:
                                break
                            data += b
                            self._count(len(b))
                            if self.stop_ev.is_set():
                                return
                        if page and not e["cs"]:
                            m = re.search(rb"<meta[^>]+charset\s*=\s*[\"']?([\w-]+)", data[:4096], re.I)
                            e["cs"] = m[1].decode() if m else ""
                        listing = page and self.mode == FOLDER and bool(_LISTING.search(data[:200000].decode("latin-1")))
                        if listing:                        # lîsteya serverê ne pelek e
                            self._scan(data, final, e, True)
                            return
                    e["rel"] = rel = self._reserve(final, ct)
                    dst = os.path.join(self.path, *rel.split("/"))
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    with open(dst + ".part", "wb") as f:
                        if data is not None:
                            f.write(data)
                        while True:
                            b = r.read(8192 if motor.LIMIT.rate else motor.CHUNK)
                            if not b:
                                break
                            f.write(b)
                            self._count(len(b))
                            if self.stop_ev.is_set():
                                break
                    if self.stop_ev.is_set():
                        os.remove(dst + ".part")
                        return
                    os.replace(dst + ".part", dst)
                with self.cv:
                    self.map[fk] = e
                    self.n_ok = len(self.map)
                if data is not None:
                    self._scan(data, final, e)
                return
            except urllib.error.HTTPError as x:
                if x.code not in (408, 429, 500, 502, 503, 504) or tries >= 3:
                    return self._failed(k, x, first)
            except Exception as x:
                if tries >= 3:
                    return self._failed(k, x, first)
            tries += 1
            self.stop_ev.wait(2 * tries)

    def _failed(self, k, x, first):
        with self.cv:
            self.bad.add(k)
            self.n_bad = len(self.bad)
        if first:
            raise x

    def _count(self, n):
        with self.lock:
            self.parts[0]["d"] += n
        motor.LIMIT.take(n, self.stop_ev)

    def _work(self):
        while True:
            with self.cv:
                while not self.queue and self.busy and not self.stop_ev.is_set():
                    self.cv.wait(0.5)
                if self.stop_ev.is_set() or not self.queue:
                    self.cv.notify_all()
                    return
                job = self.queue.popleft()
                self.busy += 1
            try:
                self._fetch(*job)
            except Exception:
                self._failed(key_of(job[0]), None, False)
            finally:
                with self.cv:
                    self.busy -= 1
                    self.cv.notify_all()

    def _relink(self):
        """Lînk dibin herêmî; yên ku nehatine daxistin dibin lînkên tevahî yên înternetê."""
        for e in list(self.map.values()):
            if e["t"] not in ("text/html", "application/xhtml+xml", "text/css") or e.get("ok"):
                continue
            p = os.path.join(self.path, *e["rel"].split("/"))
            try:
                if os.path.getsize(p) >= PARSE_MAX:
                    continue
                with open(p, "rb") as f:
                    data = f.read()
            except OSError:
                continue
            here = os.path.dirname(e["rel"]) or "."

            def fn(u, kind):
                c = canon(u)
                if not c:
                    return None
                k = key_of(c)
                t = self.map.get(k) or self.map.get(self.map_alias.get(k, ""))
                return urllib.parse.quote(os.path.relpath(t["rel"], here).replace("\\", "/")) if t else c
            new = walk(data, e["u"], e["t"] == "text/css", e.get("cs"), fn)
            with open(p + ".part", "wb") as f:
                f.write(new)
            os.replace(p + ".part", p)
            e["ok"] = 1

    def _run(self):
        try:
            url = canon(self.url)
            if not url:
                raise IOError("Lînkeke rast binivîse (bi http:// an https:// dest pê dike).")
            os.makedirs(self.path, exist_ok=True)
            st = self._load()
            self.queue.clear()
            self.map, self.map_alias, self.bad, self.busy = {}, {}, set(), 0
            self.size = -1
            self.parts = [{"s": 0, "e": -1, "d": 0, "on": True}]
            if st and st.get("map"):                       # ji cihê lê mabû: pelên heyî dîsa nayên daxistin
                self.map, self.site, self.prefix = st["map"], st["site"], st["prefix"]
                self.parts[0]["d"] = st.get("bytes", 0)
                self.map_alias = st.get("alias", {})
            self.rels, self.dirs, self.held, self.owner = set(), set(), {}, {}
            for e in self.map.values():
                self._hold(e["rel"])
            self.seen = set(self.map)
            self.n_ok, self.n_bad = len(self.map), 0
            self._hist = [(time.time(), self.done)]
            if key_of(url) in self.seen or self.map_alias.get(key_of(url)) in self.seen:
                for e in list(self.map.values()):
                    if e["t"] in ("text/html", "application/xhtml+xml", "text/css"):
                        try:
                            with open(os.path.join(self.path, *e["rel"].split("/")), "rb") as f:
                                self._scan(f.read(PARSE_MAX), e["u"], e)
                        except OSError:
                            pass
            else:
                self.seen.add(key_of(url))
                self._fetch(url, "page", "")
            self.threads = [threading.Thread(target=self._work, daemon=True) for _ in range(WORKERS)]
            for t in self.threads:
                t.start()
            last = time.time()
            while any(t.is_alive() for t in self.threads):
                self.n_left = len(self.queue)
                self._tick()
                if time.time() - last > 5:
                    self._save()
                    last = time.time()
                time.sleep(0.25)
            self.speed = 0
            if self.stop_ev.is_set():
                self._save()
                self.status = motor.RAWESTIYAYI
            elif not self.map:
                shutil.rmtree(self.path, ignore_errors=True) if not os.listdir(self.path) else None
                self.status, self.error = motor.XELETI, "Di vê peldankê de pel nehatin dîtin. Dibe ku malper lîsteya wê nîşan nade."
            else:
                self._save()
                self._relink()
                k = key_of(url)
                e = self.map.get(k) or self.map.get(self.map_alias.get(k, ""))
                if e and self.mode != FOLDER and "index.html" not in self.rels:      # wek HTTrack: index.html her tim destpêk e
                    with open(os.path.join(self.path, "index.html"), "w", encoding="utf-8") as f:
                        f.write(f'<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url={urllib.parse.quote(e["rel"])}">')
                os.remove(os.path.join(self.path, STATE))
                self.size = self.done
                self.status, self.done_at = motor.QEDIYA, time.time()
        except Exception as e:
            self.status, self.error, self.speed = motor.XELETI, motor._err(e), 0
            try:
                os.rmdir(self.path)
            except OSError:
                pass
        with self.lock:
            for p in self.parts:
                p["on"] = False
        self._notify()
