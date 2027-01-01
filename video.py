"""Daxîner — vîdeo: playlist û vîdeoyên YouTubeyê, kanal û vîdeoyên TikTokê, vîdeoyên Facebook û Instagramê.

Lînkên van malperan rasterast nayên daxistin; yt-dlp wan vedike. Amûr (yt-dlp, û ji bo YouTubeyê deno + ffmpeg)
cara ewil ji GitHubê tên daxistin, bi SHA-256 tên kontrolkirin û di %APPDATA%\\Daxiner\\amur de dimînin.
yt-dlp rojê carekê li guhertoya nû dinihêre, ji ber ku YouTube û TikTok pir caran tên guhertin.
"""
import glob
import hashlib
import itertools
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request
import zipfile

import motor

WIN = sys.platform.startswith("win")
GH = "https://github.com/"
# nav: (zip, pelê SHA-256, exe, her çend rojan carekê li ya nû binihêre)
TOOLS = {
    "yt-dlp": (GH + "yt-dlp/yt-dlp/releases/latest/download/yt-dlp_win.zip",
               GH + "yt-dlp/yt-dlp/releases/latest/download/SHA2-256SUMS", "yt-dlp.exe", 1),
    "deno": (GH + "denoland/deno/releases/latest/download/deno-x86_64-pc-windows-msvc.zip",
             GH + "denoland/deno/releases/latest/download/deno-x86_64-pc-windows-msvc.zip.sha256sum", "deno.exe", 60),
    "ffmpeg": (GH + "yt-dlp/FFmpeg-Builds/releases/latest/download/ffmpeg-master-latest-win64-gpl-shared.zip",
               GH + "yt-dlp/FFmpeg-Builds/releases/latest/download/checksums.sha256", "ffmpeg.exe", 0),
}
# kalîte: (nivîs, bilindahî)
QUALITY = [("Herî baş", 0), ("1080p", 1080), ("720p", 720), ("480p", 480), ("Tenê deng (MP3)", -1)]

_tool_lock = threading.Lock()
_ids = itertools.count()


class VideoError(Exception):
    pass


# ---------------------------------------------------------------------- lînk
def _host(url):
    try:
        return (urllib.parse.urlparse(url.strip()).hostname or "").lower()
    except ValueError:
        return ""


def is_youtube(url):
    h = _host(url)
    return h == "youtu.be" or h == "youtube.com" or h.endswith(".youtube.com")


def is_tiktok(url):
    h = _host(url)
    return h == "tiktok.com" or h.endswith(".tiktok.com")


def is_facebook(url):
    h = _host(url)
    return h in ("fb.watch", "facebook.com") or h.endswith(".facebook.com")


def is_instagram(url):
    h = _host(url)
    return h == "instagram.com" or h.endswith(".instagram.com")


def is_video(url):
    """Gelo ev lînka vîdeo, playlist an kanaleke YouTube/TikTokê, an vîdeoyeke Facebook/Instagramê ye?"""
    if not re.match(r"^https?://\S+$", url.strip()):
        return False
    u = urllib.parse.urlparse(url.strip())
    if is_youtube(url):
        q = urllib.parse.parse_qs(u.query)
        return (_host(url) == "youtu.be" and len(u.path) > 1) or "v" in q or "list" in q or \
            bool(re.match(r"^/(@[^/]+|(channel|c|user|shorts|live|embed)/[^/]+)", u.path))
    if is_tiktok(url):
        return bool(re.match(r"^/(@[^/]+|t/[^/]+)", u.path)) or (_host(url) in ("vm.tiktok.com", "vt.tiktok.com") and len(u.path) > 1)
    if is_facebook(url):                      # heman rêzik di peveka-chrome/background.js de: isVideo
        if _host(url) == "fb.watch":
            return len(u.path) > 1
        return (bool(re.match(r"^/(watch|video\.php|story\.php|permalink\.php)/?", u.path)) and bool(re.search(r"(^|&)(v|story_fbid)=\w", u.query))) or \
            bool(re.match(r"^/(reel/\d|share/[vr]/\w|[^/]+/videos/(.+/)?\d|[^/]+/posts/\w|groups/[^/]+/(posts|permalink)/\d)", u.path))
    if is_instagram(url):
        return bool(re.match(r"^/([^/]+/)?(p|reels?|tv)/(?!audio/)[\w-]{5,}", u.path)) or bool(re.match(r"^/share/((p|reel)/)?[\w-]{5,}", u.path))
    return False


def is_page(url):
    """Rûpeleke asayî ya van malperan (profîl, rûpela sereke…): ne pel e û ne jî vîdeo."""
    return re.match(r"^((www|m|web|mbasic|vm|vt)\.)?(facebook|instagram|tiktok|youtube)\.com$", _host(url)) is not None and not is_video(url)


def normal_url(url):
    """Lînkê amade dike. Vegere: (lînk, gelo playlist jî were vekirin)."""
    url = url.strip()
    if not is_youtube(url):
        return url, True
    u = urllib.parse.urlparse(url)
    if re.match(r"^/(@[^/]+|(channel|c|user)/[^/]+)/?$", u.path):      # kanal: tenê beşa vîdeoyan
        return urllib.parse.urlunparse(u._replace(path=u.path.rstrip("/") + "/videos", query="", fragment="")), True
    lst = urllib.parse.parse_qs(u.query).get("list", [""])[0]
    return url, not lst.startswith("RD")                                  # "Mix" bêdawî ye: tenê vîdeo


# ---------------------------------------------------------------------- amûr
def tools_dir():
    base = os.environ.get("APPDATA") or os.path.join(os.path.expanduser("~"), ".config")
    return os.path.join(base, "Daxiner", "amur")


def needed(url, quality=0):
    n = ["yt-dlp"]
    if is_youtube(url):
        n.append("deno")
    if not is_tiktok(url) or quality < 0:           # deng û wêne ji hev cuda tên
        n.append("ffmpeg")
    return n


def _get(url, timeout=30):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Daxiner"}), timeout=timeout)


def _sha_for(text, fname):
    for ln in text.splitlines():
        p = ln.split()
        if len(p) == 2 and p[1].lstrip("*") == fname:
            return p[0].lower()
    m = re.findall(r"\b[0-9a-fA-F]{64}\b", text)          # pelê deno tenê yek hash tê de ye
    if len(m) == 1:
        return m[0].lower()
    raise VideoError("Hasha SHA-256 nehat dîtin.")


def _installed(name):
    """(rêya exe, hash) a guhertoya sazkirî, an None."""
    try:
        with open(os.path.join(tools_dir(), name + ".json"), encoding="utf-8") as f:
            d = json.load(f)
        exe = os.path.join(tools_dir(), d["exe"])
        return (exe, d["sha"], d["t"]) if os.path.isfile(exe) else None
    except Exception:
        return None


def _note(name, exe, sha):
    tmp = os.path.join(tools_dir(), name + ".json.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"exe": os.path.relpath(exe, tools_dir()), "sha": sha, "t": time.time()}, f)
    os.replace(tmp, os.path.join(tools_dir(), name + ".json"))


def _install(name, on_progress, stop):
    url, sums, exe_name, days = TOOLS[name]
    cur = _installed(name)
    if cur and (not days or time.time() - cur[2] < days * 86400):
        return cur[0]
    fname = url.rsplit("/", 1)[1]
    try:
        with _get(sums) as r:
            sha = _sha_for(r.read().decode("utf-8", "replace"), fname)
        if cur and cur[1] == sha:
            _note(name, cur[0], sha)
            return cur[0]
        os.makedirs(tools_dir(), exist_ok=True)
        tmp = os.path.join(tools_dir(), fname + ".part")
        h, got = hashlib.sha256(), 0
        with _get(url) as r, open(tmp, "wb") as f:
            total = int(r.headers.get("Content-Length") or 0)
            while True:
                if stop is not None and stop.is_set():
                    raise VideoError("Hate rawestandin.")
                b = r.read(256 * 1024)
                if not b:
                    break
                f.write(b)
                h.update(b)
                got += len(b)
                if on_progress:
                    on_progress(name, got, total)
        if h.hexdigest() != sha:
            os.remove(tmp)
            raise VideoError("Pelê amûrê xera ye (SHA-256 ne rast e).")
        dst = os.path.join(tools_dir(), f"{name}-{sha[:12]}")
        shutil.rmtree(dst, ignore_errors=True)
        with zipfile.ZipFile(tmp) as z:
            z.extractall(dst)
        os.remove(tmp)
        exe = next(iter(glob.glob(os.path.join(glob.escape(dst), "**", exe_name), recursive=True)), None)
        if not exe:
            raise VideoError(f"{exe_name}: di zipê de tune ye.")
        _note(name, exe, sha)
        for old in glob.glob(os.path.join(glob.escape(tools_dir()), name + "-*")):       # guhertoyên kevn
            if os.path.normcase(old) != os.path.normcase(dst):
                shutil.rmtree(old, ignore_errors=True)
        return exe
    except Exception:
        if cur and not (stop is not None and stop.is_set()):
            return cur[0]                 # înternet an GitHub tune: bi ya kevn bidomîne
        raise


def ensure(names, on_progress=None, stop=None):
    """Amûran amade dike. Vegere {nav: rêya exe}."""
    if not WIN:                            # Linux/macOS: yên sîstemê
        out = {n: shutil.which(n) for n in names}
        if not out.get("yt-dlp"):
            raise VideoError("yt-dlp nehat dîtin.")
        return out
    with _tool_lock:
        return {n: _install(n, on_progress, stop) for n in names}


# ---------------------------------------------------------------------- pêvajo
def _popen(cmd):
    kw = {"stdin": subprocess.DEVNULL, "stdout": subprocess.PIPE, "stderr": subprocess.STDOUT}
    env = dict(os.environ, PYINSTALLER_RESET_ENVIRONMENT="1", PYTHONIOENCODING="utf-8")
    if not WIN:
        return subprocess.Popen(cmd, env=env, start_new_session=True, **kw)
    k32 = None
    if getattr(sys, "frozen", False):      # DLLên Daxînerê nekevin nav yt-dlp
        import ctypes
        k32 = ctypes.windll.kernel32
        k32.SetDllDirectoryW(None)
    try:
        return subprocess.Popen(cmd, env=env, creationflags=subprocess.CREATE_NO_WINDOW, **kw)
    finally:
        if k32:
            k32.SetDllDirectoryW(ctypes.c_wchar_p(getattr(sys, "_MEIPASS", None)))


def _kill(p):
    """Pêvajo û zarokên wê (ffmpeg, deno) digire."""
    if p.poll() is not None:
        return
    try:
        if WIN:
            subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], creationflags=subprocess.CREATE_NO_WINDOW,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)
        else:
            os.killpg(p.pid, signal.SIGKILL)
    except Exception:
        p.kill()


def _run(cmd, on_line, stop):
    """Fermanê dimeşîne; ji bo her rêzê on_line. Vegere (kod, xeletiya dawî)."""
    p = _popen(cmd)
    done = threading.Event()

    def watch():
        while not done.wait(0.2):
            if stop.is_set():
                _kill(p)
                return
    threading.Thread(target=watch, daemon=True).start()
    err = ""
    try:
        for raw in p.stdout:
            ln = raw.decode("utf-8", "replace").rstrip("\r\n")
            if ln.startswith("ERROR:"):
                err = ln[6:].strip()
            else:
                on_line(ln)
        return p.wait(), err
    finally:
        done.set()
        _kill(p)
        p.stdout.close()


def _base(tools):
    c = [tools["yt-dlp"], "--ignore-config", "--encoding", "utf-8", "--color", "never", "--no-warnings", "--socket-timeout", "30"]
    if tools.get("deno"):
        c += ["--js-runtimes", "deno:" + tools["deno"]]
    if tools.get("ffmpeg"):
        c += ["--ffmpeg-location", os.path.dirname(tools["ffmpeg"])]
    if motor.PROXY:
        c += ["--proxy", motor.PROXY]
    return c


def friendly(e):
    """Xeletiyên yt-dlp yên ku pir tên dîtin bi zimanekî fêmbar."""
    s = e.lower()
    for keys, msg in ((("not a bot", "captcha"), "Malper dixwaze piştrast bike ku tu ne robot î. Hinekî bisekine û dîsa biceribîne."),
                      (("private",), "Ev vîdeo an kanal veşartî ye."),
                      (("secondary user id",), "TikTok lîsteya vê kanalê nade. Piştî demekê dîsa biceribîne."),
                      (("does not have any videos",), "Di vê kanalê de vîdeo tune ne."),
                      (("log in", "sign in", "login", "logged"), "Ji bo vê vîdeoyê têketina hesabê lazim e."),
                      (("no video formats", "there is no video"), "Di vê lînkê de vîdeo tune ye."),
                      (("unable to obtain file audio codec",), "Dengê vê vîdeoyê tune ye."),
                      (("cannot parse data", "unsupported url", "empty media"), "Malper vê vîdeoyê nade. Dibe ku ew ne ji her kesî re vekirî be."),
                      (("video unavailable", "has been removed", "not available", "no longer available"), "Ev vîdeo êdî tune ye an li vir nayê dayîn.")):
        if any(k in s for k in keys):
            return msg
    return re.sub(r"^\[[^\]]+\]\s*(\S+:\s)?", "", e).split("; please report")[0][:200] or "Nehat daxistin."


# ---------------------------------------------------------------------- lîste
def list_videos(url, on_item, on_progress=None, stop=None):
    """Vîdeoyên lînkê yek bi yek dide on_item({id, url, title, duration, list}). Vegere hejmarê."""
    stop = stop or threading.Event()
    tools = ensure(needed(url), on_progress, stop)
    url, whole = normal_url(url)
    n = [0]

    def line(ln):
        if not ln.startswith("{"):
            return
        try:
            d = json.loads(ln)
        except ValueError:
            return
        u = d.get("webpage_url") or d.get("url") or ""
        if d.get("_type") == "playlist" or not u.startswith(("http://", "https://")):
            return
        if (d.get("title") or "") in ("[Private video]", "[Deleted video]"):
            return
        title = (d.get("title") or "").strip()
        if is_facebook(u):                       # "6.7K views · 101 reactions | Nav" -> "Nav"
            title = re.sub(r"^\d[^|]{0,60}\b(views?|reactions?|comments?|shares?|plays?|görüntüleme|ifade|yorum|paylaşım|beğeni)\s*\|\s*", "", title) or title
        if is_instagram(u) and d.get("playlist_index"):      # posteke bi çend vîdeoyan: lînka hemûyan yek e, hejmar wan ji hev cuda dike
            u += f"#dax{d['playlist_index']}"
        n[0] += 1
        on_item({"id": str(d.get("id") or n[0]), "url": u, "title": title or str(d.get("id") or "vîdeo"),
                 "duration": d.get("duration"), "list": (d.get("playlist_title") or d.get("playlist") or "").strip()})
    cmd = _base(tools) + ["--flat-playlist", "--lazy-playlist", "-j", "--yes-playlist" if whole else "--no-playlist", "--", url]
    code, err = _run(cmd, line, stop)
    if not n[0] and not stop.is_set():
        raise VideoError(friendly(err) if err else "Tu vîdeo nehat dîtin.")
    return n[0]


def stem_for(v, i=0, total=1, quality=0):
    """Navê pelê bê paşgir. id tê de ye, da ku du vîdeoyên bi heman navî nekevin ser hev."""
    num = f"{i:0{max(2, len(str(total)))}d} - " if total > 1 and v.get("list") else ""
    title = motor.safe_name(re.sub(r"[\x00-\x1f]+", " ", v["title"]))[:90].rstrip(" .")
    # navê cuda ji bo deng: ffmpeg piştî derxistina MP3 pelê çavkaniyê jê dibe, divê ew ne vîdeoya berê be
    return f"{num}{title} [{motor.safe_name(v['id'])}]" + (" (MP3)" if quality < 0 else "")


# ---------------------------------------------------------------------- daxistin
class VideoDownload(motor.Download):
    """Vîdeoyek. Ji derve wek motor.Download e; ji hundir yt-dlp dixebitîne."""

    def __init__(self, url, stem, quality=0, id=None, **kw):
        kw.setdefault("ranges", True)
        kw.setdefault("path", stem + (".mp3" if quality < 0 else ".mp4"))
        super().__init__(url, id=id or f"v{int(time.time() * 1000)}-{next(_ids)}", **kw)
        self.stem, self.quality = stem, quality
        self.over = False

    def to_dict(self):
        d = super().to_dict()
        d.update(cure="video", stem=self.stem, quality=self.quality)
        return d

    @classmethod
    def from_dict(cls, d):
        st = d.get("status", motor.LI_BENDE)
        return cls(d["url"], d["stem"], d.get("quality", 0), d.get("id"), path=d["path"], size=d.get("size", -1), parts_n=d.get("parts_n", 4),
                   parts=d.get("parts") or [], status=motor.RAWESTIYAYI if st == motor.TE_DAXISTIN else st,
                   added=d.get("added"), done_at=d.get("done_at"), error=d.get("error", ""))

    def clean(self):
        """Pelên nîvco yên vê vîdeoyê jê dibe (pelê qediyayî na)."""
        for f in glob.glob(glob.escape(self.stem) + ".*"):
            tail = f[len(self.stem):]
            if re.search(r"\.(part|ytdl)$|\.part-Frag\d+", tail) or re.match(r"^\.(f[\w-]+|temp)\.\w+$", tail):
                try:
                    os.remove(f)
                except OSError:
                    pass
        self.over = True

    def command(self, tools):
        c = _base(tools) + ["--no-playlist", "--newline", "--progress", "--no-simulate", "--no-mtime", "-N", "1" if motor.LIMIT.rate else str(max(1, min(8, self.parts_n))),
                            "--progress-template",
                            "download:DAX|%(progress.status)s|%(progress.downloaded_bytes)s|%(progress.total_bytes)s|%(progress.total_bytes_estimate)s|%(progress.speed)s",
                            "--print", "before_dl:DAXS|%(filesize,filesize_approx)s", "--print", "after_move:DAXF|%(filepath)j",
                            "-o", self.stem.replace("%", "%%") + ".%(ext)s"]
        if self.quality < 0:
            c += ["-f", "ba/b", "-x", "--audio-format", "mp3", "--audio-quality", "0"]
        else:
            # h264 + m4a: li her Windowsê vedibe. res: aliyê teng, lewma ji bo vîdeoyên tîk jî rast e.
            res = f"res:{self.quality}" if self.quality else "res"
            sort = f"vcodec:h264,{res},acodec:aac" if not is_youtube(self.url) else f"{res},fps,vcodec:h264,acodec:aac"
            c += ["-f", "bv*+ba/b", "-S", sort, "--merge-output-format", "mp4/mkv"]
        if motor.LIMIT.rate:                           # ji destpêka vê vîdeoyê ve; guhertina paşê li ya din tê sepandin
            c += ["--limit-rate", str(motor.LIMIT.rate)]
        if self.over:
            c.append("--force-overwrites")
        url, _, k = self.url.partition("#dax")
        if k.isdigit():
            c += ["--playlist-items", k]
        return c + ["--", url]

    def _run(self):
        st = {"base": 0, "cur": 0, "total": 0, "path": ""}

        def num(x):
            try:
                return int(float(x))
            except ValueError:
                return 0

        def line(ln):
            if ln.startswith("DAXS|"):
                st["total"] = num(ln[5:])
            elif ln.startswith("DAXF|"):
                st["path"] = json.loads(ln[5:])
            elif ln.startswith("DAX|"):
                _, status, got, total, est, speed = ln.split("|")
                got, total = num(got), num(total) or num(est)
                if status == "finished":                       # deng û wêne ji hev cuda tên: berhev bike
                    st["base"] += max(got, total)
                    st["cur"] = 0
                else:
                    st["cur"] = got
                    self.speed = num(speed)
                size = max(st["total"], st["base"] + (total if status != "finished" else 0))
                done = st["base"] + st["cur"]
                with self.lock:
                    self.size = size or -1
                    self.parts = [{"s": 0, "e": max(size, done) - 1, "d": done, "on": True}]
                self._notify()
        try:
            os.makedirs(os.path.dirname(self.stem) or ".", exist_ok=True)
            tools = ensure(needed(self.url, self.quality), None, self.stop_ev)
            code, err = _run(self.command(tools), line, self.stop_ev)
            if st["path"] and os.path.isfile(st["path"]):       # qediya, her çend di dawiyê de hatibe rawestandin jî
                self.path, self.size = st["path"], os.path.getsize(st["path"])
                self.parts = [{"s": 0, "e": self.size - 1, "d": self.size}]
                self.over = False
                self.status, self.done_at = motor.QEDIYA, time.time()
            elif self.stop_ev.is_set():
                self.status = motor.RAWESTIYAYI
            else:
                self.status, self.error = motor.XELETI, friendly(err) if err else f"yt-dlp: {code}"
        except Exception as e:
            if self.stop_ev.is_set():
                self.status = motor.RAWESTIYAYI
            else:
                self.status, self.error = motor.XELETI, motor._err(e)
        self.speed = 0
        with self.lock:
            for p in self.parts:
                p["on"] = False
        self._notify()
