"""Daxîner — bernameya daxistinê ya bilez ji bo Windowsê (bi Kurmancî).
Pel bi çend parçeyan bi hev re tên daxistin; rawestandin, domandin û girtina lînkan ji clipboardê.
"""
import json
import math
import os
import queue
import re
import shutil
import subprocess
import sys
import threading
import time
import tkinter as tk
import webbrowser
from tkinter import filedialog, messagebox, ttk

import malper
import motor
import pira
import taybeti
import video
import ziman
from guherto import VER
from ziman import L

APP = f"Daxînera Mamoste {VER}"
# beşa "Derbar": yên vala nayên nîşandan
MAKER, EMAIL = "Osman ASLANOĞLU", "aslanogluosman@gmail.com"
SITE, WORKS = "https://www.osmanaslanoglu.com/", "https://www.osmanaslanoglu.com/xebaten-online/"
# kesk, zer, spî, sor
BG, CARD, INK, MUTED, ACC, GREEN, RED, LINE = "#fffdf4", "#ffffff", "#1c2b22", "#5f6d64", "#0b7a3b", "#0b7a3b", "#d21f2b", "#e3dfc8"
DARK, YELLOW, PALE = "#075c2b", "#ffc61a", "#ffeca0"
# lînkên ku ji clipboardê tên girtin (heman lîste di peveka-chrome/background.js de: TYPES). Yên ku pirî caran rûpel in (html, xml, json…) ne tê de ne.
EXTS = set("""zip rar 7z tar gz tgz bz2 xz zst iso cab exe msi msix apk xapk dmg pkg deb rpm appimage jar bin img torrent
    mp4 mkv avi mov webm wmv flv m4v 3gp mpg mpeg ogv mp3 wav flac m4a m4b aac ogg opus wma aiff mid srt
    pdf epub mobi azw3 djvu fb2 doc docx odt rtf xls xlsx ods csv ppt pptx odp jpg jpeg png gif webp bmp tif tiff heic psd ttf otf""".split())


IMG_EXTS = ("jpg", "jpeg", "png", "gif", "webp", "avif", "bmp", "svg", "tif", "tiff", "jpe", "jfif", "ico", "heic", "heif", "jxl", "psd")
KINDS = {"all": "Her tişt", "images": "Wêne", "docs": "Belge", "archives": "Zip û rar", "audio": "Deng", "video": "Vîdeo", "other": "Tiştên din"}
KIND_EXTS = {
    "images": set(IMG_EXTS),
    "docs": set("html htm pdf doc docx odt rtf txt md xls xlsx ods csv ppt pptx odp epub mobi azw3 djvu fb2 xml json".split()),
    "archives": set("zip rar 7z tar gz tgz bz2 xz zst iso cab".split()),
    "audio": set("mp3 wav flac m4a m4b aac ogg opus wma aiff mid amr".split()),
    "video": set("mp4 mkv avi mov webm wmv flv m4v 3gp mpg mpeg ogv ts".split()),
}


def kind_of(name):
    e = os.path.splitext(name)[1][1:].lower()
    return next((k for k, v in KIND_EXTS.items() if e in v), "other")


def appdata():
    base = os.environ.get("APPDATA") or os.path.join(os.path.expanduser("~"), ".config")
    return os.path.join(base, "Daxiner")


def open_path(p):
    try:
        if sys.platform.startswith("win"):
            os.startfile(p)  # noqa
        elif sys.platform == "darwin":
            subprocess.Popen(["open", p])
        else:
            subprocess.Popen(["xdg-open", p])
    except Exception as e:
        messagebox.showerror(APP, f"{L('Nehat vekirin:')}\n{e}")


def show_in_folder(p):
    if sys.platform.startswith("win") and os.path.exists(p):
        subprocess.Popen(["explorer", "/select,", os.path.normpath(p)])
    else:
        open_path(os.path.dirname(p))


PAGE_MSG = "Ev lînka rûpelekê ye, ne ya vîdeoyekê. Vîdeoyekê veke û lînka wê kopî bike."


def looks_like_download(t):
    t = t.strip()
    if not re.match(r"^https?://\S+$", t) or len(t) > 2000:
        return False
    path = t.split("?", 1)[0].split("#", 1)[0].lower()
    return path.rsplit("/", 1)[-1].rpartition(".")[2] in EXTS


def ext_dirs(kind="peveka-chrome"):
    """(çavkaniya pêvekê, peldanka ku gerok jê dixwîne)."""
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    src = os.path.join(base, kind)
    near = os.path.join(os.path.dirname(sys.executable), kind)   # bi sazkerê hatiye danîn
    if getattr(sys, "frozen", False) and os.path.isfile(os.path.join(near, "manifest.json")):
        src = near
    return src, os.path.join(appdata(), kind)


def ext_copy(kind):
    """Pêvekê datîne peldanka bikarhêner. Ya Firefoxê: heman pel in, tenê manifest.json cuda ye."""
    src, dst = ext_dirs(kind)
    shutil.copytree(ext_dirs()[0], dst, dirs_exist_ok=True, copy_function=shutil.copyfile)
    if kind != "peveka-chrome":
        for n in ("manifest.json", XPI):
            if os.path.isfile(os.path.join(src, n)):
                shutil.copyfile(os.path.join(src, n), os.path.join(dst, n))
    return dst


BROWSERS = {"Chrome": r"Google\Chrome\Application\chrome.exe", "Edge": r"Microsoft\Edge\Application\msedge.exe",
            "Firefox": r"Mozilla Firefox\firefox.exe"}
XPI = "daxiner.xpi"      # pelê ku Mozilla îmze kiriye: dema ku di peveka-firefox/ de be, Firefox wê bi yek erêkirinê û mayînde saz dike
FF_PAGE = "about:debugging#/runtime/this-firefox"


def browser_exe(b):
    for v, d in (("PROGRAMFILES", r"C:\Program Files"), ("PROGRAMFILES(X86)", r"C:\Program Files (x86)"), ("LOCALAPPDATA", "")):
        p = os.path.join(os.environ.get(v, d), BROWSERS[b])
        if os.path.exists(p):
            return p
    return None


def ext_refresh():
    """Eger pêvek berê hatibe sazkirin û guhertoya wê kevn be, pelan nû dike. Gerok gava dîsa vebe wan dixwîne."""
    def ver(p):
        with open(os.path.join(p, "manifest.json"), encoding="utf-8") as f:
            return json.load(f)["version"]
    for kind in ("peveka-chrome", "peveka-firefox"):
        try:
            src, dst = ext_dirs(kind)
            if os.path.isfile(os.path.join(dst, "manifest.json")) and ver(src) != ver(dst):
                ext_copy(kind)
        except Exception:
            pass


def draw_rays(c, w, h):
    """21 tîrêjên zer ji navenda paceyê ber bi qeraxan ve."""
    c.delete("all")
    x, y, r, n = w / 2, h / 2, w + h, 42
    for i in range(0, n, 2):
        a, b = 2 * math.pi * (i - 0.5) / n, 2 * math.pi * (i + 0.5) / n
        c.create_polygon(x, y, x + r * math.cos(a), y + r * math.sin(a), x + r * math.cos(b), y + r * math.sin(b), fill=YELLOW, width=0)


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP} — {L('daxistina bilez')}")
        l, t, r, b = work_area(self)             # ekranên biçûk: bila jêra paceyê nekeve bin taskbarê
        ww, wh = min(1140, r - l - 20), min(660, b - t - 50)
        self.geometry(f"{ww}x{wh}+{l + (r - l - ww) // 2}+{t + max(0, (b - t - wh - 40) // 2)}")
        self.minsize(1076, 480)
        self.configure(bg=BG)
        try:
            self.iconbitmap(default=os.path.join(getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__))), "Daxiner.ico"))
        except Exception:
            pass
        self.store = motor.Store(appdata())
        self.cfg = self.store.cfg()
        ziman.lang = self.cfg.get("lang", "ku") if self.cfg.get("lang") in dict(ziman.LANGS) else "ku"
        motor.LIMIT.set(self.cfg.get("limit", 0))
        motor.set_proxy(self.cfg.get("proxy", ""))
        self.items = self.store.load()
        self.told = {d.id for d in self.items if d.status == motor.QEDIYA}       # yên ku agahiya wan hatiye dayîn
        self.sort, self.after_done, self.worked, self.fired = None, "", False, {}
        self.dirty = False
        self.last_clip = ""
        self.guide = None
        self._style()
        self._build()
        for d in self.items:
            d.on_change = self._changed
        self._fill()
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.tray, self.zoomed = None, False
        if sys.platform.startswith("win"):
            try:
                import tray
                ico = os.path.join(getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__))), "Daxiner.ico")
                self.tray = tray.Tray(ico, APP, self._tray_menu)
                self.after(100, self._tray_loop)
            except Exception:
                self.tray = None
        self.after(500, self._loop)
        self.after(1500, self._clip_loop)
        try:
            self.last_clip = self.clipboard_get()
        except Exception:
            pass

    # ------------------------------------------------------------------ xuyang
    def _style(self):
        st = ttk.Style(self)
        try:
            st.theme_use("clam")
        except Exception:
            pass
        f = ("Segoe UI", 10)
        st.configure(".", font=f, background=BG, foreground=INK)
        st.configure("Treeview", rowheight=28, background=CARD, fieldbackground=CARD, bordercolor=LINE)
        st.configure("Treeview.Heading", font=("Segoe UI Semibold", 10), background="#e6f3ea", foreground=INK, relief="flat")
        st.map("Treeview", background=[("selected", "#fff0b8")], foreground=[("selected", INK)])
        st.configure("Tool.TButton", padding=(8, 6), font=("Segoe UI", 10), background=CARD, bordercolor=LINE)
        st.map("Tool.TButton", background=[("active", "#fff3c4")])
        st.configure("Acc.TButton", padding=(10, 6), font=("Segoe UI Semibold", 10), background=ACC, foreground="white", bordercolor=ACC)
        st.map("Acc.TButton", background=[("active", DARK)])
        st.configure("Horizontal.TProgressbar", troughcolor="#efeddf", background=ACC, bordercolor="#efeddf", lightcolor=ACC, darkcolor=ACC)

    def _build(self):
        # tîrêjên rojê li dora paceyê: canvas li paş e, naverok (win) li ser e û li her alî qeraxek vala dihêle
        sky = tk.Canvas(self, bg=PALE, highlightthickness=0)
        sky.place(x=0, y=0, relwidth=1, relheight=1)
        sky.bind("<Configure>", lambda e: draw_rays(sky, e.width, e.height))
        win = tk.Frame(self, bg=BG)
        win.pack(fill="both", expand=True, padx=18, pady=18)
        top = tk.Frame(win, bg=ACC, padx=12, pady=6)
        top.pack(fill="x")
        try:
            self.logo = tk.PhotoImage(file=os.path.join(getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__))), "Daxiner.png")).subsample(2)
            tk.Label(top, image=self.logo, bg=ACC).pack(side="left", padx=(0, 8))
        except Exception:
            pass
        tk.Label(top, text=APP, bg=ACC, fg="white", font=("Segoe UI Semibold", 12)).pack(side="left")
        tk.Frame(win, bg="white", height=2).pack(fill="x")
        tk.Frame(win, bg=RED, height=3).pack(fill="x")
        mb = tk.Menubutton(top, text=f"🌐  {dict(ziman.LANGS)[ziman.lang]}  ▾", relief="flat", bd=0, padx=12, pady=4, cursor="hand2", font=("Segoe UI Semibold", 9),
                           bg=YELLOW, fg=INK, activebackground=PALE, activeforeground=INK)
        self.lang_menu = tk.Menu(mb, tearoff=0, font=("Segoe UI", 10), bg="white", fg=INK, activebackground=ACC, activeforeground="white", selectcolor=ACC)
        self.v_lang = tk.StringVar(value=ziman.lang)
        for code, name in ziman.LANGS:             # set_lang pace ji nû ve ava dike: bila pêşî menu bê girtin
            self.lang_menu.add_radiobutton(label=name, value=code, variable=self.v_lang, command=lambda c=code: self.after(10, self.set_lang, c))
        mb.config(menu=self.lang_menu)
        mb.pack(side="right")
        self.b_lang = mb
        for txt, cmd in ((L("ℹ  Derbar"), lambda: AboutDialog(self)), (L("🧩  Pêveka gerokê"), self.install_ext), (L("⚙  Mîheng"), self.settings)):
            tk.Button(top, text=txt, relief="flat", bd=0, padx=10, pady=3, cursor="hand2", font=("Segoe UI", 9),
                      bg=DARK, fg="white", activebackground=YELLOW, activeforeground=INK,
                      command=cmd).pack(side="right", padx=(0, 8))
        bar = tk.Frame(win, bg=BG, padx=12, pady=10)
        bar.pack(fill="x")
        ttk.Button(bar, text=L("➕  Lînka nû"), style="Acc.TButton", command=self.add_dialog).pack(side="left")
        for txt, cmd in ((L("▶  Bidomîne"), self.resume_sel), (L("⏸  Rawestîne"), self.pause_sel), (L("🗑  Jê bibe"), self.delete_sel),
                         (L("📂  Peldank"), self.folder_sel), (L("⏯  Hemûyan bidomîne"), self.resume_all), (L("⏹  Hemûyan rawestîne"), self.pause_all)):
            ttk.Button(bar, text=txt, style="Tool.TButton", command=cmd).pack(side="left", padx=(8, 0))

        lst = tk.Frame(win, bg=BG, padx=12)        # karên li ser hemû lîsteyê
        lst.pack(fill="x", pady=(0, 6))
        flat = dict(relief="flat", bd=0, padx=8, pady=3, cursor="hand2", font=("Segoe UI", 9), bg=PALE, fg=INK, activebackground=YELLOW, activeforeground=INK)
        for txt, cmd in ((L("☑  Hemûyan hilbijêre"), self.select_all), (L("🧹  Lîsteyê paqij bike"), self.clear_list),
                         (L("🔗  Gelek lînk"), lambda: BatchDialog(self)), (L("🌐  Malper"), lambda: SiteDialog(self)), (L("⏰  Demjimêr"), lambda: TimerDialog(self))):
            tk.Button(lst, text=txt, command=cmd, **flat).pack(side="left", padx=(0, 6))
        self.b_lim = tk.Menubutton(lst, **flat)
        self.lim_menu = tk.Menu(self.b_lim, tearoff=0, font=("Segoe UI", 10), bg="white", fg=INK, activebackground=ACC, activeforeground="white", selectcolor=ACC)
        self.v_lim = tk.IntVar(value=motor.LIMIT.rate)
        for r in LIMITS:
            self.lim_menu.add_radiobutton(label=motor.fmt_size(r) + L("/ç") if r else L("Bêsînor"), value=r, variable=self.v_lim, command=lambda r=r: self.set_limit(r))
        self.b_lim.config(menu=self.lim_menu)
        self.b_lim.pack(side="left")
        self.set_limit(motor.LIMIT.rate, False)
        self.e_find = ttk.Entry(lst, width=12)
        self.e_find.pack(side="right")
        self.e_find.bind("<KeyRelease>", lambda e: self._fill())
        self.e_find.bind("<Escape>", lambda e: (self.e_find.delete(0, "end"), self._fill()))
        tk.Label(lst, text="🔍", bg=BG, fg=MUTED).pack(side="right", padx=(6, 2))
        self.kinds = list(KINDS)
        self.c_kind = ttk.Combobox(lst, values=[L(KINDS[k]) for k in self.kinds], state="readonly", width=9)
        self.c_kind.current(0)
        self.c_kind.pack(side="right")
        self.c_kind.bind("<<ComboboxSelected>>", lambda e: self._fill())

        mid = tk.Frame(win, bg=BG, padx=12)
        mid.pack(fill="both", expand=True)
        cols = ("nav", "mez", "pes", "lez", "mayi", "rews")
        self.tree = ttk.Treeview(mid, columns=cols, show="headings", selectmode="extended")
        for c, t, w, a in (("nav", L("Navê pelî"), 330, "w"), ("mez", L("Mezinahî"), 90, "e"), ("pes", L("Pêşveçûn"), 120, "center"),
                           ("lez", L("Lez"), 100, "e"), ("mayi", L("Dema mayî"), 100, "e"), ("rews", L("Rewş"), 150, "w")):
            self.tree.heading(c, text=t, command=lambda c=c: self._sort(c))
            self.tree.column(c, width=w, anchor=a, stretch=(c == "nav"))
        sb = ttk.Scrollbar(mid, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="left", fill="y")
        self.tree.tag_configure("done", foreground=GREEN)
        self.tree.tag_configure("err", foreground=RED)
        self.tree.tag_configure("pause", foreground=MUTED)
        self.tree.bind("<Double-1>", lambda e: self.open_sel())
        self.tree.bind("<<TreeviewSelect>>", lambda e: self._detail())
        self.tree.bind("<Delete>", lambda e: self.delete_sel())
        self.tree.bind("<Button-3>", self._menu)
        self.tree.bind("<ButtonPress-1>", self._drag_start)
        self.tree.bind("<B1-Motion>", self._drag)
        self.tree.bind("<ButtonRelease-1>", lambda e: setattr(self, "drag", None))
        for k in ("<Control-a>", "<Control-A>"):
            self.tree.bind(k, lambda e: self.select_all())

        # beşa hûrgiliyan: parçe wek IDM
        det = tk.Frame(win, bg=CARD, padx=14, pady=10, highlightthickness=1, highlightbackground=LINE)
        det.pack(fill="x", padx=12, pady=10)
        self.d_title = tk.Label(det, text=L("Daxistinekê hilbijêre"), bg=CARD, fg=INK, font=("Segoe UI Semibold", 11), anchor="w")
        self.d_title.pack(fill="x")
        self.d_info = tk.Label(det, text="", bg=CARD, fg=MUTED, font=("Segoe UI", 9), anchor="w", justify="left")
        self.d_info.pack(fill="x", pady=(2, 6))
        self.seg = tk.Canvas(det, height=22, bg="#efeddf", highlightthickness=0)
        self.seg.pack(fill="x")
        self.seg.bind("<Configure>", lambda e: self._detail())

        self.status = tk.Label(win, text="", bg=BG, fg=MUTED, anchor="w", padx=14, font=("Segoe UI", 9))
        self.status.pack(fill="x", pady=(0, 8))

        self.bind("<Control-n>", lambda e: self.add_dialog())
        self.bind("<Control-v>", lambda e: self.add_dialog(self._clip()) if self.focus_get() in (self, self.tree) else None)

    def install_ext(self, which=None):
        """Pêveka gerokê: dikeve %APPDATA%\\Daxiner, rêya wê dikeve clipboardê, gerok vedibe û rêber tê nîşandan."""
        found = {b: browser_exe(b) for b in BROWSERS}
        which = which or next((b for b in BROWSERS if found[b]), "Chrome")
        exe = found[which]
        try:
            dst = ext_copy("peveka-firefox" if which == "Firefox" else "peveka-chrome")
        except Exception as e:
            messagebox.showerror(APP, f"{L('Nehat tomarkirin:')} {e}")
            return
        if which == "Firefox":                   # Firefox pelê dixwaze, ne peldankê
            xpi = os.path.join(dst, XPI)
            dst = xpi if os.path.isfile(xpi) else os.path.join(dst, "manifest.json")
        self.clipboard_clear()
        self.clipboard_append(dst)
        self.last_clip = dst
        if exe:
            try:      # Chrome û Edge rûpela pêvekan ji derve qebûl nakin: rêber rê nîşan dide
                subprocess.Popen([exe, dst if dst.endswith(".xpi") else FF_PAGE] if which == "Firefox" else [exe])
            except Exception:
                exe = None
        if self.guide and self.guide.winfo_exists():
            self.guide.destroy()
        self.guide = ExtGuide(self, dst, which, bool(exe))

    def set_lang(self, code):
        if code == ziman.lang:
            return
        ziman.lang = code
        self.cfg["lang"] = code
        self.store.save_cfg(self.cfg)
        sel = self.tree.selection()
        for w in self.winfo_children():
            if not isinstance(w, tk.Toplevel):
                w.destroy()
        self.title(f"{APP} — {L('daxistina bilez')}")
        self._build()
        self._fill()
        if self.guide and self.guide.winfo_exists():
            dst, which, found = self.guide.path, self.guide.which, self.guide.found
            self.guide.destroy()
            self.guide = ExtGuide(self, dst, which, found)
        try:
            self.tree.selection_set([i for i in sel if self.tree.exists(i)])
        except Exception:
            pass

    def _menu(self, e):
        row = self.tree.identify_row(e.y)
        if row and row not in self.tree.selection():
            self.tree.selection_set(row)
        m = tk.Menu(self, tearoff=0)
        m.add_command(label=L("Veke"), command=self.open_sel)
        m.add_command(label=L("Di peldankê de nîşan bide"), command=self.folder_sel)
        m.add_separator()
        m.add_command(label=L("Bidomîne"), command=self.resume_sel)
        m.add_command(label=L("Rawestîne"), command=self.pause_sel)
        m.add_command(label=L("Ji serî dest pê bike"), command=self.restart_sel)
        m.add_command(label=L("Lînkê kopî bike"), command=self.copy_url)
        m.add_command(label=L("Lînkê nû bike…"), command=self.refresh_sel)
        if sys.platform.startswith("win"):
            m.add_command(label=L("Bi antivîrusê kontrol bike"), command=self.scan_sel)
        m.add_separator()
        m.add_command(label=L("☑  Hemûyan hilbijêre").split("  ", 1)[-1], command=self.select_all, accelerator="Ctrl+A")
        m.add_command(label=L("Jê bibe"), command=self.delete_sel)
        m.tk_popup(e.x_root, e.y_root)

    # ------------------------------------------------------------------ lîste
    def _row(self, d):
        p = d.progress()
        pes = f"{p * 100:.1f}%".replace(".", ",") if d.size > 0 or d.status == motor.QEDIYA else motor.fmt_size(d.done)
        lez = motor.fmt_size(d.speed) + L("/ç") if d.status == motor.TE_DAXISTIN else ""
        mayi = ziman.fmt_time(d.eta()) if d.status == motor.TE_DAXISTIN else ""
        rews = L(d.status)
        if d.status == motor.TE_DAXISTIN:
            rews = f"{L(d.status)} · {d.active_parts()} {L('parçe')}"
            if isinstance(d, malper.SiteDownload):
                rews = f"{d.n_ok} {L('pel')} · {d.n_left} {L('li bendê')}"
        elif d.status == motor.XELETI and d.error:
            rews = f"{L(d.status)}: {ziman.err(d.error)}"
        tag = {motor.QEDIYA: "done", motor.XELETI: "err", motor.RAWESTIYAYI: "pause"}.get(d.status, "")
        return (d.name, motor.fmt_size(d.size), pes, lez, mayi, rews), (tag,)

    def _fill(self):
        sel = self.tree.selection()
        self.tree.delete(*self.tree.get_children())
        kind, word = self.kinds[self.c_kind.current()], self.e_find.get().strip().lower()
        keys = {"nav": lambda d: d.name.lower(), "mez": lambda d: d.size, "pes": lambda d: d.progress(), "lez": lambda d: d.speed,
                "mayi": lambda d: d.eta() or 0, "rews": lambda d: d.status}
        items = sorted(self.items, key=lambda x: -x.added)
        if self.sort:
            items.sort(key=keys[self.sort[0]], reverse=self.sort[1])
        for d in items:
            if (kind != "all" and kind_of(d.name) != kind) or (word and word not in d.name.lower() and word not in d.url.lower()):
                continue
            v, t = self._row(d)
            self.tree.insert("", "end", iid=d.id, values=v, tags=t)
        self.tree.selection_set([i for i in sel if self.tree.exists(i)])

    def _sort(self, c):                        # tikandina sernavê: bi rêz, berevajî, paşê wek berê
        self.sort = (c, False) if not self.sort or self.sort[0] != c else (c, True) if not self.sort[1] else None
        self._fill()

    def set_limit(self, rate, save=True):
        motor.LIMIT.set(rate)
        self.b_lim.config(text=f"🚦  {L('Lez')}: {motor.fmt_size(rate) + L('/ç') if rate else L('Bêsînor')}  ▾")
        if save:
            self.cfg["limit"] = rate
            self.store.save_cfg(self.cfg)

    def auto_folder(self, folder, name):
        """Peldanka bingehîn -> peldanka cureyê (Deng, Vîdeo…). Peldanka ku bikarhêner bi xwe hilbijartiye nayê guhertin."""
        if not self.cfg.get("by_kind", False) or os.path.normcase(os.path.normpath(folder)) != os.path.normcase(os.path.normpath(self.cfg["folder"])):
            return folder
        return os.path.join(folder, L(KINDS[kind_of(name)]))

    def _changed(self, d):
        self.dirty = True

    def _by_id(self, i):
        return next((d for d in self.items if d.id == i), None)

    def _sel(self):
        return [d for d in (self._by_id(i) for i in self.tree.selection()) if d]

    def _bridge(self):
        # daxistinên ku ji pêveka Chrome tên
        try:
            while True:
                m = pira.inbox.get_nowait()
                if m["type"] == "show":
                    self.bring_front()
                elif m["type"] == "peveka":
                    self.bring_front()
                    self.install_ext()
                elif m["type"] == "list":
                    self.bring_front()
                    ListDialog(self, m)
                elif m["type"] == "site":
                    self.bring_front()
                    SiteDialog(self, m["url"])
                elif m["type"] == "add":
                    extra = {"Referer": m.get("referer", ""), "Cookie": m.get("cookie", "")}
                    self.last_clip = m["url"]
                    if video.is_video(m["url"]):
                        self.bring_front()
                        open_video(self, m["url"])
                    elif video.is_page(m["url"]) and not m.get("name"):       # lînka rûpelekê, ne daxistineke gerokê
                        self.bring_front()
                        messagebox.showinfo(APP, L(PAGE_MSG))
                    elif self.cfg.get("ask", True) and m.get("ask", True):
                        self.bring_front()
                        AddDialog(self, m["url"], name=m.get("name", ""), extra=extra)
                    else:
                        n = m.get("name") or urllib_name(m["url"])
                        self.add(m["url"], self.auto_folder(self.cfg["folder"], n), n, int(self.cfg.get("parts", 24)), None, True, extra)
                        self.bring_front()
        except Exception:
            pass

    # ------------------------------------------------------------------ nîşana li kêleka saetê
    def _tray_menu(self):                      # di threada nîşanê de: tenê nivîs
        def t(s):
            return L(s).split("  ", 1)[-1]     # bê emoji
        return [("show", L("Veke")), ("add", t("➕  Lînka nû")), None, ("resume", t("⏯  Hemûyan bidomîne")), ("pause", t("⏹  Hemûyan rawestîne")), None,
                ("quit", L("Derkeve"))]

    def _tray_loop(self):
        try:
            cmd = self.tray.events.get_nowait()
        except queue.Empty:
            self.after(100, self._tray_loop)
            return
        self.after(100, self._tray_loop)
        if cmd == "show":
            self.bring_front()
        elif cmd == "add":
            self.bring_front()
            if self.grab_current() is None:
                self.add_dialog()
        elif cmd == "resume":
            self.resume_all()
        elif cmd == "pause":
            self.pause_all()
        elif cmd == "quit":
            self._quit()

    def hide(self):
        """Paceyê vedişêre, bername dixebite. Bê nîşan (ne li Windowsê) tenê biçûk dibe, da ku winda nebe."""
        if not (self.tray and self.tray.ok):
            self.iconify()
            return
        self.zoomed = self.state() == "zoomed"
        self.withdraw()

    def close(self):
        """✕: wek IDM, bername li kêleka saetê dimîne. Derketina rastîn: bişkoka rastê li ser nîşanê → Derkeve."""
        if not (self.tray and self.tray.ok):
            self._quit()
            return
        self.hide()
        if not self.cfg.get("tray_told"):
            self.cfg["tray_told"] = True
            self.store.save_cfg(self.cfg)
            self.tray.notify(APP, L("Daxîner li vir dixebite. Ji bo derketinê: bişkoka rastê li ser nîşanê → Derkeve."))

    def bring_front(self):
        try:
            self.deiconify()
            if self.zoomed:
                self.state("zoomed")
                self.zoomed = False
            self.lift()
            self.attributes("-topmost", True)
            self.after(300, lambda: self.attributes("-topmost", False))
            self.focus_force()
        except Exception:
            pass

    def _loop(self):
        self._bridge()
        # rêza li bendê: heta "max_active" bi hev re
        active = [d for d in self.items if d.status == motor.TE_DAXISTIN]
        for d in sorted([d for d in self.items if d.status == motor.LI_BENDE], key=lambda x: x.added):
            if len(active) >= int(self.cfg.get("max_active", 3)):
                break
            d.start()
            active.append(d)
        for d in self.items:
            if self.tree.exists(d.id):
                v, t = self._row(d)
                if self.tree.item(d.id, "values") != tuple(str(x) for x in v):
                    self.tree.item(d.id, values=v, tags=t)
        sp = sum(d.speed for d in active)
        n_done = sum(1 for d in self.items if d.status == motor.QEDIYA)
        self.status.config(text=f"{len(active)} {L('tê daxistin')} · {L('lez bi tevahî')} {motor.fmt_size(sp)}{L('/ç')} · {n_done} {L('qediyan')} · {len(self.items)} {L('bi tevahî')}"
                                + (f" · {L('{n} hilbijartî', n=len(self.tree.selection()))}" if len(self.tree.selection()) > 1 else "") +
                                f"   |   {L('Ctrl+V: lînka di clipboardê de lê zêde bike')}")
        if self.tray:
            self.tray.set_tip(f"{APP} · {len(active)} {L('tê daxistin')}" if active else APP)
        self._told()
        self._timer(active)
        self._detail()
        if self.dirty or active:
            self.dirty = False
            try:
                self.store.save(self.items)
            except Exception:
                pass
        self.after(500, self._loop)

    def _told(self):
        """Agahiya li koşeyê: çi qediya, çi bi ser neket."""
        new = [d for d in self.items if d.status in (motor.QEDIYA, motor.XELETI) and d.id not in self.told]
        for d in self.items:
            if d.status not in (motor.QEDIYA, motor.XELETI):
                self.told.discard(d.id)
        self.told.update(d.id for d in new)
        if new and self.tray and self.tray.ok and self.cfg.get("notify", True):
            bad = [d for d in new if d.status == motor.XELETI]
            self.tray.notify(L("Daxistin bi ser neket") if len(bad) == len(new) else L("Daxistin qediya"), "\n".join(d.name[:60] for d in new[:4]) + ("\n…" if len(new) > 4 else ""))

    def _timer(self, active):
        """Demjimêr: destpêk û rawestan li saetekê; piştî qedandinê girtina komputerê."""
        s, now, day = self.cfg.get("timer") or {}, time.strftime("%H:%M"), time.strftime("%Y-%m-%d")
        for k, do in (("start", self.resume_all), ("stop", self.pause_all)):
            if s.get(k) == now and self.fired.get(k) != day + now:
                self.fired[k] = day + now
                do()
                if not s.get("daily"):
                    s[k] = ""
                    self.cfg["timer"] = s
                    self.store.save_cfg(self.cfg)
        busy = bool(active) or any(d.status == motor.LI_BENDE for d in self.items)
        self.worked = self.worked or busy
        if self.after_done and self.worked and not busy:
            what, self.after_done, self.worked = self.after_done, "", False
            if any(d.status == motor.QEDIYA and d.done_at and time.time() - d.done_at < 60 for d in self.items) or any(d.status == motor.XELETI for d in self.items):
                CountDialog(self, what)

    def finish(self, what):
        """Piştî qedandinê: komputerê bigire, razîne, an tenê ji bernameyê derkeve."""
        if sys.platform.startswith("win") and what == "off":
            subprocess.Popen(["shutdown", "/s", "/t", "5"], creationflags=0x08000000)
        elif sys.platform.startswith("win") and what == "sleep":
            subprocess.Popen(["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"])
            return
        self._quit()

    def _detail(self):
        s = self._sel()
        c = self.seg
        c.delete("all")
        if not s:
            self.d_title.config(text=L("Daxistinekê hilbijêre"))
            self.d_info.config(text=L("Ducar bitikîne ji bo vekirina pelê qediyayî. Bişkoka rastê ya mişkê ji bo vebijarkên din."))
            return
        d = s[0]
        self.d_title.config(text=d.name)
        info = f"{d.url}\n{d.path}   ·   {motor.fmt_size(d.done)} / {motor.fmt_size(d.size)}"
        if d.status == motor.TE_DAXISTIN:
            info += f"   ·   {motor.fmt_size(d.speed)}{L('/ç')}"
            if not isinstance(d, malper.SiteDownload):
                info += f"   ·   {d.active_parts()} {L('parçe bi hev re')}"
        if isinstance(d, malper.SiteDownload):
            info += f"   ·   {d.n_ok} {L('pel')}" + (f"   ·   {d.n_bad} {L('bi ser neketin')}" if d.n_bad else "")
        if not d.ranges and d.status != motor.QEDIYA and d.parts:
            info += "   ·   " + L("⚠ Server parçekirinê qebûl nake: bi yek parçeyê tê daxistin û piştî rawestandinê ji serî dest pê dike.")
        self.d_info.config(text=info)
        W = max(1, c.winfo_width())
        H = 22
        if d.status == motor.QEDIYA:
            c.create_rectangle(0, 0, W, H, fill=GREEN, width=0)
            return
        if d.size <= 0:
            return
        with d.lock:
            parts = [dict(p) for p in d.parts]
        for p in parts:
            x0 = p["s"] / d.size * W
            x1 = (p["s"] + p["d"]) / d.size * W
            c.create_rectangle(x0, 0, max(x0 + 1, x1), H, fill=(ACC if p.get("on") else "#f2b705"), width=0)
            c.create_line(x0, 0, x0, H, fill="white")

    # ------------------------------------------------------------------ kar
    def _clip(self):
        try:
            return self.clipboard_get().strip()
        except Exception:
            return ""

    def _clip_loop(self):
        if self.cfg.get("clipboard", True):
            t = self._clip()
            if t and t != self.last_clip:
                self.last_clip = t
                if (looks_like_download(t) or video.is_video(t)) and not any(d.url == t for d in self.items) and self.grab_current() is None:
                    self.add_dialog(t)
        self.after(1200, self._clip_loop)

    def add_dialog(self, url=""):
        url = url or (self._clip() if re.match(r"^https?://", self._clip() or "") else "")
        (open_video if video.is_video(url) else AddDialog)(self, url)

    def add_videos(self, videos, folder, quality):
        """videos: [(vîdeo, stem)]. Hemû dikevin rêza li bendê."""
        now = time.time()
        for i, (v, stem) in enumerate(videos):
            d = video.VideoDownload(v["url"], os.path.join(folder, stem), quality, parts_n=int(self.cfg.get("parts", 24)), added=now + i / 1000)
            d.on_change = self._changed
            self.items.append(d)
            self.tree.insert("", 0, iid=d.id, values=self._row(d)[0])
        self.dirty = True

    def add(self, url, folder, name, parts, info=None, start=True, extra=None):
        path = motor.unique_path(os.path.join(folder, motor.safe_name(name)))
        d = motor.Download(url, path, parts_n=parts, extra=extra)
        if info:
            d.size, d.ranges, d.url = info["size"], info["ranges"], info["url"]
        d.on_change = self._changed
        d.status = motor.LI_BENDE if start else motor.RAWESTIYAYI
        self.items.append(d)
        self.tree.insert("", 0, iid=d.id, values=self._row(d)[0])
        self.tree.selection_set(d.id)
        self.dirty = True

    def add_site(self, url, folder, mode, max_files):
        path = motor.unique_path(os.path.join(folder, malper.folder_name(url, mode)))
        taken, b, k = {os.path.normcase(d.path) for d in self.items}, path, 1
        while os.path.normcase(path) in taken:
            path, k = motor.unique_path(f"{b} ({k})"), k + 1
        d = malper.SiteDownload(url, path, mode, max_files)
        d.on_change = self._changed
        self.items.append(d)
        self.tree.insert("", 0, iid=d.id, values=self._row(d)[0])
        self.tree.selection_set(d.id)
        self.dirty = True

    def add_list(self, items, folder, page, cookie):
        """items: [(lînk, nav)]. Hemû dikevin rêza li bendê."""
        import urllib.parse
        now, host, base = time.time(), urllib.parse.urlparse(page).netloc, folder
        taken = {os.path.normcase(d.path) for d in self.items}
        for i, (url, name) in enumerate(items):
            folder = self.auto_folder(base, name)
            b, e = os.path.splitext(os.path.join(folder, motor.safe_name(name)))
            path, k = motor.unique_path(b + e), 1
            while os.path.normcase(path) in taken:             # du pel bi heman navî di yek lîsteyê de
                path, k = motor.unique_path(f"{b} ({k}){e}"), k + 1
            taken.add(os.path.normcase(path))
            extra = {"Referer": page}
            if cookie and urllib.parse.urlparse(url).netloc == host:       # cookie tenê ji heman malperê re
                extra["Cookie"] = cookie
            d = motor.Download(url, path, parts_n=int(self.cfg.get("parts", 24)), id=f"l{int(now * 1000)}-{i}", added=now + i / 1000, extra=extra)
            d.on_change = self._changed
            self.items.append(d)
            self.tree.insert("", 0, iid=d.id, values=self._row(d)[0])
        self.dirty = True

    def resume_sel(self):
        for d in self._sel():
            if d.status in (motor.RAWESTIYAYI, motor.XELETI):
                d.status = motor.LI_BENDE
        self.dirty = True

    def pause_sel(self):
        for d in self._sel():
            d.pause()

    def resume_all(self):
        for d in self.items:
            if d.status in (motor.RAWESTIYAYI, motor.XELETI):
                d.status = motor.LI_BENDE

    def pause_all(self):
        for d in self.items:
            d.pause()

    def restart_sel(self):
        for d in self._sel():
            if d.status == motor.TE_DAXISTIN:
                continue
            d.clean()
            d.parts, d.status, d.error, d.done_at = [], motor.LI_BENDE, "", None
        self.dirty = True

    def copy_url(self):
        s = self._sel()
        if s:
            t = "\n".join(d.url.partition("#dax")[0] for d in s)
            self.clipboard_clear()
            self.clipboard_append(t)
            self.last_clip = t

    def refresh_sel(self):
        s = self._sel()
        if s and s[0].status not in (motor.TE_DAXISTIN, motor.QEDIYA) and not isinstance(s[0], malper.SiteDownload):
            RefreshDialog(self, s[0])
        elif s:
            messagebox.showinfo(APP, L("Pêşî daxistinê rawestîne. Pelê qediyayî lînka nû naxwaze."))

    def scan_sel(self):
        """Windows Defender li pelên hilbijartî dinihêre."""
        files = [d.path for d in self._sel() if d.status == motor.QEDIYA and os.path.exists(d.path)]      # pel an peldank
        exe = os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "Windows Defender", "MpCmdRun.exe")
        if not files:
            return
        if not os.path.exists(exe):
            messagebox.showinfo(APP, L("Windows Defender nehat dîtin."))
            return
        q = queue.Queue()

        def run():
            bad, fail = [], False
            for p in files:
                try:
                    r = subprocess.run([exe, "-Scan", "-ScanType", "3", "-File", p, "-DisableRemediation"], creationflags=0x08000000,
                                       stdin=subprocess.DEVNULL, capture_output=True).returncode
                except OSError:
                    r = -1
                if r == 2:
                    bad.append(os.path.basename(p))
                elif r:
                    fail = True
            q.put((bad, fail))

        def poll():
            try:
                bad, fail = q.get_nowait()
            except queue.Empty:
                self.after(300, poll)
                return
            if bad:
                messagebox.showwarning(APP, L("⚠ Dibe ku vîrus hebe:") + "\n" + "\n".join(bad))
            elif fail:
                messagebox.showinfo(APP, L("Kontrol neqediya. Dibe ku antivîruseke din tê bikaranîn."))
            else:
                messagebox.showinfo(APP, L("✔ Tu vîrus nehat dîtin."))
        threading.Thread(target=run, daemon=True).start()
        poll()

    def open_sel(self):
        s = self._sel()
        if s and s[0].status == motor.QEDIYA and os.path.exists(s[0].path):
            open_path(s[0].start_page() if isinstance(s[0], malper.SiteDownload) else s[0].path)

    def folder_sel(self):
        s = self._sel()
        if s:
            p = s[0].path if os.path.exists(s[0].path) else s[0].path + ".part"
            show_in_folder(p if os.path.exists(p) else os.path.dirname(s[0].path))
        else:
            open_path(self.cfg["folder"])

    # hilbijartina bi kişandina mişkê, wek Windows Explorer
    def _row_at(self, y):
        """Hejmara rêza li bilindahiya y; li derveyî rêzan ya herî nêzîk."""
        rows = self.tree.get_children()
        row = self.tree.identify_row(y)
        if row:
            return rows.index(row)
        seen = [i for i, x in enumerate(rows) if self.tree.bbox(x)]
        return None if not seen else seen[0] if y < self.tree.bbox(rows[seen[0]])[1] else seen[-1]

    def _drag_start(self, e):
        self.drag = None
        if self.tree.identify_region(e.x, e.y) in ("heading", "separator") or not self.tree.get_children():
            return
        keep = set(self.tree.selection()) if e.state & 4 else set()          # Ctrl: yên berê jî dimînin
        if not self.tree.identify_row(e.y) and not e.state & 5:              # tikandina cihê vala: hilbijartin radibe
            self.tree.selection_set([])
        self.drag = (self._row_at(e.y), e.y, keep)

    def _drag(self, e):
        if not getattr(self, "drag", None) or self.drag[0] is None or abs(e.y - self.drag[1]) < 5:
            return
        rows = self.tree.get_children()
        if e.y < 24:
            self.tree.yview_scroll(-1, "units")
        elif e.y > self.tree.winfo_height() - 4:
            self.tree.yview_scroll(1, "units")
        a, b = self.drag[0], self._row_at(e.y)
        if b is None or a >= len(rows):
            return
        new = set(rows[min(a, b):max(a, b) + 1]) | {x for x in self.drag[2] if self.tree.exists(x)}
        if new != set(self.tree.selection()):
            self.tree.selection_set([x for x in rows if x in new])
        return "break"

    def select_all(self):
        self.tree.selection_set(self.tree.get_children())
        self.tree.focus_set()
        return "break"

    def clear_list(self):
        """Hemû rêz ji lîsteyê diçin; pelên qediyayî li ser komputerê dimînin, heta ku bikarhêner tiştekî din hilnebijêre."""
        self.select_all()
        self.delete_sel()

    def delete_sel(self):
        s = self._sel()
        if not s:
            return
        dlg = DeleteDialog(self, len(s))
        self.wait_window(dlg)
        if dlg.result is None:
            return
        for d in s:
            d.pause()
        t = time.time()
        while any(d.status == motor.TE_DAXISTIN for d in s) and time.time() - t < 3:   # heta ku thread rawestin
            self.update()
            time.sleep(0.05)
        for d in s:
            d.clean()
            try:
                if dlg.result and d.status == motor.QEDIYA and os.path.exists(d.path):
                    d.remove_files() if isinstance(d, malper.SiteDownload) else os.remove(d.path)
            except Exception:
                pass
            self.items.remove(d)
            if self.tree.exists(d.id):
                self.tree.delete(d.id)
        self.dirty = True

    def settings(self):
        SettingsDialog(self)

    def _quit(self):
        active = [d for d in self.items if d.status == motor.TE_DAXISTIN]
        if active:
            self.bring_front()
        if active and not messagebox.askyesno(APP, L("{n} pel hîn tên daxistin. Rawestîne û derkeve?\n(Paşê ji cihê lê mabûn didomin.)", n=len(active))):
            return
        for d in active:
            d.pause()
        t = time.time()
        while any(d.status == motor.TE_DAXISTIN for d in self.items) and time.time() - t < 3:
            self.update()
            time.sleep(0.05)
        try:
            self.store.save(self.items)
        except Exception:
            pass
        if self.tray:
            self.tray.stop()
        self.destroy()


class Dialog(tk.Toplevel):
    def __init__(self, app, title):
        if app.state() in ("withdrawn", "iconic"):      # paceya veşartî pirsan jî vedişêre
            app.bring_front()
        super().__init__(app)
        self.app = app
        self.title(title)
        self.configure(bg=CARD, padx=18, pady=14, highlightthickness=3, highlightbackground=YELLOW, highlightcolor=YELLOW)
        self.transient(app)
        self.resizable(False, False)
        self.bind("<Escape>", lambda e: self.destroy())

    def center(self):
        self.update_idletasks()
        x = self.app.winfo_rootx() + (self.app.winfo_width() - self.winfo_width()) // 2
        y = self.app.winfo_rooty() + (self.app.winfo_height() - self.winfo_height()) // 3
        l, t, r, b = work_area(self)             # bila bişkokên jêr li ekranên biçûk nekevin derveyî ekranê
        x, y = min(x, r - self.winfo_width() - 16), min(y, b - self.winfo_height() - 40)
        self.geometry(f"+{max(l, x)}+{max(t, y)}")
        self.grab_set()
        self.focus_force()

    def label(self, t, **kw):
        return tk.Label(self, text=t, bg=CARD, fg=kw.pop("fg", INK), anchor="w", justify="left", **kw)


def work_area(w):
    """Cihê ekranê bê taskbar: (çep, jor, rast, jêr)."""
    if sys.platform.startswith("win"):
        try:
            import ctypes
            from ctypes import wintypes
            r = wintypes.RECT()
            if ctypes.windll.user32.SystemParametersInfoW(0x30, 0, ctypes.byref(r), 0):      # SPI_GETWORKAREA
                return r.left, r.top, r.right, r.bottom
        except Exception:
            pass
    return 0, 0, w.winfo_screenwidth(), w.winfo_screenheight()


class ExtGuide(tk.Toplevel):
    """Rêberê sazkirina pêvekê di Chrome, Edge an Firefoxê de: li koşeya jêr a rastê, li ser hemû paceyan, heta ku bikarhêner bigire.

    Ne "transient" e û "grab" nake: divê bikarhêner bikaribe di gerokê de bixebite û rêber li ber çavan bimîne.
    """

    def __init__(self, app, path, which, found):
        super().__init__(app)
        self.app, self.path, self.which, self.found = app, path, which, found
        self.title(L("Pêveka gerokê saz bike"))
        self.configure(bg=CARD, padx=16, pady=12, highlightthickness=3, highlightbackground=YELLOW, highlightcolor=YELLOW)
        self.resizable(False, False)
        self.attributes("-topmost", True)

        def lbl(master, t, **kw):
            return tk.Label(master, text=t, bg=CARD, fg=kw.pop("fg", INK), anchor="w", justify="left", **kw)
        t = tk.Frame(self, bg=CARD)
        t.pack(fill="x", pady=(0, 6))
        for b in BROWSERS:
            ttk.Button(t, text=b, style="Acc.TButton" if b == which else "Tool.TButton", command=lambda b=b: b == self.which or app.install_ext(b)).pack(side="left", padx=(0, 8))
        if not found:
            lbl(self, L("{b} nehat dîtin: bi xwe veke.", b=which), fg=RED).pack(fill="x", pady=(0, 6))
        paste = L("Di paceya ku vedibe de Ctrl+V bike, Enter bike û «Klasör Seç» (Select Folder) bitikîne.")
        signed = path.endswith(".xpi")
        steps = {
            "Chrome": (L("Di Chrome de li jor rastê li ⋮ bitikîne, paşê «Uzantılar» → «Uzantıları yönet» (Extensions → Manage extensions)."),
                       L("Li jor rastê «Geliştirici modu» (Developer mode) vebike."),
                       L("Li jor çepê «Paketlenmemiş öğe yükle» (Load unpacked) bitikîne."), paste),
            "Edge": (L("Di Edge de li jor rastê li ⋯ bitikîne, paşê «Uzantılar» → «Uzantıları yönet» (Extensions → Manage extensions)."),
                     L("Li aliyê çepê «Geliştirici modu» (Developer mode) vebike."),
                     L("Bişkoka «Paketlenmemiş… yükle» (Load unpacked) bitikîne."), paste),
            "Firefox": (L("Firefox dipirse: li «Add» (Ekle) bitikîne."),
                        L("Eger pirs neyê: di Firefoxê de Ctrl+O bike, paşê Ctrl+V û Enter bike.")) if signed else
                       (L("Rûpela «This Firefox» vedibe. Eger venebe, di Firefoxê de li cihê navnîşanê binivîse: about:debugging"),
                        L("Bişkoka «Load Temporary Add-on…» (Geçici eklenti yükle…) bitikîne."),
                        L("Di paceya ku vedibe de Ctrl+V bike û Enter bike.")),
        }[which]
        for n, t in enumerate(steps, 1):
            f = tk.Frame(self, bg=CARD)
            f.pack(fill="x", pady=3)
            tk.Label(f, text=str(n), bg=ACC, fg="white", width=2, font=("Segoe UI Semibold", 10)).pack(side="left", anchor="n", padx=(0, 10))
            lbl(f, t, wraplength=330, font=("Segoe UI", 10)).pack(side="left", fill="x")
        if which == "Firefox" and not signed:
            lbl(self, L("Ev ji bo ceribandinê ye: gava Firefox bê girtin, pêvek diçe û divê tu wê dîsa bar bikî."), fg=RED, wraplength=370, font=("Segoe UI", 9)).pack(fill="x", pady=(6, 0))
        lbl(self, L("Rêya pelê hatiye kopîkirin:") if which == "Firefox" else L("Rêya peldankê hatiye kopîkirin:"), fg=MUTED, font=("Segoe UI", 9)).pack(fill="x", pady=(8, 2))
        e = ttk.Entry(self)
        e.insert(0, path)
        e.config(state="readonly")
        e.pack(fill="x")
        b = tk.Frame(self, bg=CARD)
        b.pack(fill="x", pady=(10, 0))
        ttk.Button(b, text=L("Qediya, bigire"), style="Acc.TButton", command=self.destroy).pack(side="right")
        self.b_copy = ttk.Button(b, text=L("Rêyê dîsa kopî bike"), style="Tool.TButton", command=self.copy)
        self.b_copy.pack(side="right", padx=8)
        self.update_idletasks()
        _, _, r, btm = work_area(self)
        self.geometry(f"+{max(0, r - self.winfo_reqwidth() - 24)}+{max(0, btm - self.winfo_reqheight() - 56)}")     # 56: sernavê paceyê
        self.lift()

    def copy(self):
        self.app.clipboard_clear()
        self.app.clipboard_append(self.path)
        self.app.last_clip = self.path
        self.b_copy.config(text=L("Hate kopîkirin") + " ✔")


class AddDialog(Dialog):
    def __init__(self, app, url, name="", extra=None):
        super().__init__(app, L("Lînka nû"))
        self.info = None
        self.extra = extra or {}
        self.named = bool(name)                  # gerokê nav daye: bi rastî pelek e
        self.label(L("Lînk (URL)")).grid(row=0, column=0, columnspan=3, sticky="w")
        self.e_url = ttk.Entry(self, width=74)
        self.e_url.grid(row=1, column=0, columnspan=3, sticky="we", pady=(2, 8))
        self.e_url.insert(0, url)
        self._url0 = url
        self.label(L("Peldank")).grid(row=2, column=0, columnspan=3, sticky="w")
        self.e_dir = ttk.Entry(self, width=62)
        self.e_dir.grid(row=3, column=0, columnspan=2, sticky="we", pady=(2, 8))
        self.e_dir.insert(0, app.cfg["folder"])
        ttk.Button(self, text="…", width=4, command=self.pick).grid(row=3, column=2, sticky="e", padx=(6, 0), pady=(2, 8))
        self.label(L("Navê pelî")).grid(row=4, column=0, columnspan=3, sticky="w")
        self.e_name = ttk.Entry(self, width=74)
        self.e_name.grid(row=5, column=0, columnspan=3, sticky="we", pady=(2, 8))
        if name:
            self.e_name.insert(0, motor.safe_name(name))
        f = tk.Frame(self, bg=CARD)
        f.grid(row=6, column=0, columnspan=3, sticky="we")
        tk.Label(f, text=L("Hejmara parçeyan"), bg=CARD, fg=INK).pack(side="left")
        self.sp = ttk.Spinbox(f, from_=1, to=32, width=5)
        self.sp.set(app.cfg.get("parts", 24))
        self.sp.pack(side="left", padx=8)
        self.i_lbl = tk.Label(f, text="", bg=CARD, fg=MUTED)
        self.i_lbl.pack(side="left", padx=10)
        a = tk.Frame(self, bg=CARD)
        a.grid(row=7, column=0, columnspan=3, sticky="w", pady=(8, 0))
        tk.Label(a, text=L("Têketina malperê (heke lazim be):"), bg=CARD, fg=MUTED).pack(side="left")
        self.e_user, self.e_pw = ttk.Entry(a, width=16), ttk.Entry(a, width=16, show="•")
        tk.Label(a, text=L("Nav"), bg=CARD, fg=INK).pack(side="left", padx=(8, 3))
        self.e_user.pack(side="left")
        tk.Label(a, text=L("Şîfre"), bg=CARD, fg=INK).pack(side="left", padx=(8, 3))
        self.e_pw.pack(side="left")
        self.e_pw.bind("<FocusOut>", lambda e: self.check(True))
        b = tk.Frame(self, bg=CARD)
        b.grid(row=8, column=0, columnspan=3, sticky="e", pady=(14, 0))
        ttk.Button(b, text=L("Paşê"), style="Tool.TButton", command=lambda: self.ok(False)).pack(side="right", padx=(8, 0))
        ttk.Button(b, text=L("⬇  Daxe"), style="Acc.TButton", command=lambda: self.ok(True)).pack(side="right")
        self.bind("<Return>", lambda e: self.ok(True))
        self.e_url.bind("<FocusOut>", lambda e: self.check())
        self.e_url.bind("<<Paste>>", lambda e: self.after(50, self.check))
        self.center()
        self.e_url.focus_set()
        if url:
            self.check()

    def pick(self):
        d = filedialog.askdirectory(parent=self, initialdir=self.e_dir.get())
        if d:
            self.e_dir.delete(0, "end")
            self.e_dir.insert(0, os.path.normpath(d))

    def _extra(self, url):
        x = dict(self.extra) if url == self._url0 else {}
        if self.e_user.get().strip():
            x.update(motor.login(url, self.e_user.get().strip(), self.e_pw.get()))
        return x

    def check(self, login=False):
        url = self.e_url.get().strip()
        if not re.match(r"^https?://", url) or (getattr(self, "_checking", "") == url and not (login and self.e_user.get().strip() and not self.info)):
            return
        if video.is_video(url):               # playlist, kanal an vîdeo: pencereya vîdeoyan
            self.destroy()
            open_video(self.app, url)
            return
        if self.page(url):
            return
        self._checking = url
        self.i_lbl.config(text=L("Agahî tên girtin…"), fg=MUTED)

        extra = self._extra(url)

        def run():
            try:
                info = motor.probe(url, extra=extra)
                self.after(0, lambda: self._got(url, info))
            except Exception as e:
                msg = ziman.err(motor._err(e))
                self.after(0, lambda: self.i_lbl.config(text="⚠ " + msg, fg=RED))
        threading.Thread(target=run, daemon=True).start()

    def page(self, url):
        """Rûpela Facebook, Instagram…: wekî pel nayê daxistin, lewma dibêje çi lazim e."""
        if self.named or not video.is_page(url):
            return False
        self.i_lbl.config(text="⚠ " + L(PAGE_MSG), fg=RED, wraplength=300, justify="left")
        return True

    def _kind_dir(self):
        cur, name = self.e_dir.get().strip(), self.e_name.get().strip()
        new = self.app.auto_folder(cur or self.app.cfg["folder"], name) if name else cur
        if new != cur:
            self.e_dir.delete(0, "end")
            self.e_dir.insert(0, new)

    def _got(self, url, info):
        if not self.winfo_exists() or self.e_url.get().strip() != url:
            return
        self.info = info
        if not self.e_name.get().strip():
            self.e_name.insert(0, info["name"])
        self._kind_dir()
        t = motor.fmt_size(info["size"])
        t += " · " + (L("parçekirin: erê ✔") if info["ranges"] else L("server parçekirinê qebûl nake (1 parçe)"))
        self.i_lbl.config(text=t, fg=GREEN if info["ranges"] else MUTED)

    def ok(self, start):
        url = self.e_url.get().strip()
        if not re.match(r"^https?://", url):
            messagebox.showwarning(APP, L("Lînkeke rast binivîse (bi http:// an https:// dest pê dike)."), parent=self)
            return
        if video.is_video(url):
            self.destroy()
            open_video(self.app, url)
            return
        if self.page(url):
            return
        folder = self.e_dir.get().strip() or self.app.cfg["folder"]
        name = self.e_name.get().strip()
        info = self.info if self.info and self._checking == url else None
        if not name:
            path = urllib_name(url)
            name = info["name"] if info else path
        try:
            parts = max(1, min(32, int(self.sp.get())))
        except ValueError:
            parts = 24
        self.app.add(url, self.app.auto_folder(folder, name), name, parts, info, start, self._extra(url))
        self.destroy()


def open_video(app, url):
    """Pêşî dipirse: deng an vîdeo? Paşê pencereya vîdeoyan vedibe."""
    AskDialog(app, url)


class AskDialog(Dialog):
    def __init__(self, app, url):
        super().__init__(app, L("Deng an vîdeo?"))
        self.url = url
        self.label(L("Tu dixwazî çi daxî?"), font=("Segoe UI Semibold", 11)).grid(row=0, column=0, columnspan=2, sticky="w")
        url = url.replace("\n", "  ")
        self.label(url if len(url) < 60 else url[:57] + "…", fg=MUTED).grid(row=1, column=0, columnspan=2, sticky="w", pady=(2, 12))
        for col, (text, mode) in enumerate(((L("🎵  Deng (MP3)"), "audio"), (L("🎬  Vîdeo"), "video"))):
            ttk.Button(self, text=text, style="Acc.TButton", width=18,
                       command=lambda m=mode: self.choose(m)).grid(row=2, column=col, padx=4, ipady=6)
        ttk.Button(self, text=L("Betal"), style="Tool.TButton", command=self.destroy).grid(row=3, column=1, sticky="e", padx=4, pady=(12, 0))
        self.center()

    def choose(self, mode):
        self.destroy()
        VideoDialog(self.app, self.url, mode)


class VideoDialog(Dialog):
    """Vîdeoyên playlistekê an kanalekê nîşan dide; yên hilbijartî dikevin rêzê."""

    def __init__(self, app, url, mode=None):
        super().__init__(app, L("Vîdeo daxe"))
        self.videos, self.on, self.q, self.stop = [], set(), queue.Queue(), threading.Event()
        # jixwe di lîsteyê de: vîdeo û MP3 ji hev cuda ne, yek rê li ya din nagire
        self.have = {d.url for d in app.items if not mode or (getattr(d, "quality", 0) < 0) == (mode == "audio")}
        self.multi = "\n" in url
        one = url.replace("\n", "  ")
        self.label(one if len(one) < 95 else one[:92] + "…", fg=MUTED).grid(row=0, column=0, columnspan=3, sticky="w")
        self.t_lbl = self.label(L("Lîste tê girtin…"), font=("Segoe UI Semibold", 11))
        self.t_lbl.grid(row=1, column=0, columnspan=3, sticky="w", pady=(2, 6))
        f = tk.Frame(self, bg=CARD)
        f.grid(row=2, column=0, columnspan=3, sticky="we")
        self.tree = ttk.Treeview(f, columns=("on", "nav", "dem"), show="headings", height=13, selectmode="browse")
        for c, t, w, a in (("on", "✔", 40, "center"), ("nav", L("Navê vîdeoyê"), 560, "w"), ("dem", L("Dirêjî"), 80, "e")):
            self.tree.heading(c, text=t)
            self.tree.column(c, width=w, anchor=a, stretch=(c == "nav"))
        sb = ttk.Scrollbar(f, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="left", fill="y")
        self.tree.tag_configure("have", foreground=MUTED)
        self.tree.bind("<Button-1>", self._click)
        self.tree.bind("<B1-Motion>", self._drag)
        self.tree.bind("<space>", lambda e: self._toggle(self.tree.focus()))
        r = tk.Frame(self, bg=CARD)
        r.grid(row=3, column=0, columnspan=3, sticky="we", pady=8)
        ttk.Button(r, text=L("Hemû"), style="Tool.TButton", command=lambda: self._all(True)).pack(side="left")
        ttk.Button(r, text=L("Tu yek"), style="Tool.TButton", command=lambda: self._all(False)).pack(side="left", padx=8)
        self.names = [L(n) for n, _ in video.QUALITY]
        self.cb = ttk.Combobox(r, values=self.names, state="readonly", width=18)
        qs = [v for _, v in video.QUALITY]
        mp3 = qs.index(-1)
        if mode == "audio":
            self.cb.current(mp3)
            self.cb.configure(state="disabled")
        else:
            if mode == "video":
                self.cb.configure(values=self.names[:mp3])      # MP3 ya dawî ye
            last = app.cfg.get("video_q_v", 0) if mode else app.cfg.get("video_q", 0)
            self.cb.current(qs.index(last) if last in (qs[:mp3] if mode else qs) else 0)
        self.cb.pack(side="right")
        tk.Label(r, text=L("Kalîte"), bg=CARD, fg=INK).pack(side="right", padx=8)
        self.label(L("Peldank")).grid(row=4, column=0, columnspan=3, sticky="w")
        self.e_dir = ttk.Entry(self, width=80)
        self.e_dir.grid(row=5, column=0, columnspan=2, sticky="we", pady=(2, 8))
        self.e_dir.insert(0, app.cfg["folder"])
        ttk.Button(self, text="…", width=4, command=self.pick).grid(row=5, column=2, sticky="e", padx=(6, 0), pady=(2, 8))
        self.i_lbl = self.label("", fg=MUTED, wraplength=440)
        self.i_lbl.grid(row=6, column=0, sticky="w")
        b = tk.Frame(self, bg=CARD)
        b.grid(row=6, column=1, columnspan=2, sticky="e")
        ttk.Button(b, text=L("Betal"), style="Tool.TButton", command=self.destroy).pack(side="right", padx=(8, 0))
        self.b_ok = ttk.Button(b, text=L("⬇  Daxe"), style="Acc.TButton", command=self.ok, state="disabled")
        self.b_ok.pack(side="right")
        self.grid_columnconfigure(0, weight=1)
        self.center()
        threading.Thread(target=self._work, args=(url,), daemon=True).start()
        self._poll()

    def destroy(self):
        self.stop.set()
        super().destroy()

    pick = AddDialog.pick

    def _work(self, url):                       # di threadê de: tenê bi rêya queue bi pencereyê re diaxive
        err = ""
        for u in url.split("\n"):
            if self.stop.is_set():
                return
            try:
                video.list_videos(u, lambda v: self.q.put(("v", v)), lambda *a: self.q.put(("p", a)), self.stop)
            except Exception as e:
                err = motor._err(e)
        self.q.put(("end", err))

    def _poll(self):
        if not self.winfo_exists():
            return
        try:
            for _ in range(200):
                k, x = self.q.get_nowait()
                if k == "v":
                    self._add(x)
                elif k == "p":
                    name, got, total = x
                    self.i_lbl.config(text=f"{L('Cara ewil amûr tên daxistin:')} {name} · {motor.fmt_size(got)} / {motor.fmt_size(total or -1)}")
                else:
                    self._end(x)
                    return
        except queue.Empty:
            pass
        self._count(L("Lîste tê girtin…") if self.videos else None)
        self.after(150, self._poll)

    def _add(self, v):
        i = len(self.videos)
        self.videos.append(v)
        have = v["url"] in self.have            # jixwe di lîsteyê de ye
        if not have:
            self.on.add(i)
        dur = v.get("duration")
        self.tree.insert("", "end", iid=str(i), values=("☐" if have else "☑", v["title"].replace("\n", " "), ziman.fmt_time(dur) if dur else ""),
                         tags=("have",) if have else ())
        if i == 0:
            self.t_lbl.config(text=(v["list"] or v["title"])[:90])

    def _end(self, err):
        if err and not self.videos:
            self.t_lbl.config(text=L("Lîste nehat girtin"))
            self.i_lbl.config(text="⚠ " + ziman.err(err), fg=RED)
            return
        self._count("⚠ " + ziman.err(err) if err else "")

    def _count(self, more):
        if more is None:
            return
        t = L("{n} ji {m} vîdeoyan hilbijartî", n=len(self.on), m=len(self.videos))
        self.i_lbl.config(text=t + (" · " + more if more else ""))
        self.b_ok.config(state="normal" if self.on else "disabled")

    def _click(self, e):
        self.mark = None
        if self.tree.identify_column(e.x) == "#1" and self.tree.identify_region(e.x, e.y) == "cell":
            row = self.tree.identify_row(e.y)
            self._toggle(row)
            self.mark, self.last = int(row) in self.on, row

    def _drag(self, e):
        """Mişk bi ser ☐ yan de: rêzên di navberê de jî heman nîşanê digirin."""
        row = self.tree.identify_row(e.y)
        if getattr(self, "mark", None) is None or not row or row == self.last:
            return
        rows = self.tree.get_children()
        a, b = rows.index(self.last), rows.index(row)
        for x in rows[min(a, b):max(a, b) + 1]:
            if (int(x) in self.on) != self.mark:
                self._toggle(x)
        self.last = row

    def _toggle(self, row):
        if row:
            self.on ^= {int(row)}
            self.tree.set(row, "on", "☑" if int(row) in self.on else "☐")
            self._count("")

    def _all(self, on):
        self.on = set(range(len(self.videos))) if on else set()
        for i in range(len(self.videos)):
            self.tree.set(str(i), "on", "☑" if on else "☐")
        self._count("")

    def ok(self):
        if not self.on:
            return
        folder, n = self.e_dir.get().strip() or self.app.cfg["folder"], len(self.videos)
        folder = self.app.auto_folder(folder, "x.mp3" if video.QUALITY[self.cb.current()][1] < 0 else "x.mp4")
        if self.videos[0]["list"] and not self.multi:               # her playlist/kanal di peldanka xwe de
            folder = os.path.join(folder, motor.safe_name(self.videos[0]["list"])[:80].strip(" ."))
        quality = video.QUALITY[self.cb.current()][1]
        self.app.cfg["video_q"] = quality
        if quality != -1:
            self.app.cfg["video_q_v"] = quality          # kalîteya vîdeoyê ya dawî, piştî MP3 jî dimîne
        self.app.store.save_cfg(self.app.cfg)
        self.app.add_videos([(self.videos[i], video.stem_for(self.videos[i], i + 1, n, quality)) for i in sorted(self.on)], folder, quality)
        self.destroy()


class ListDialog(Dialog):
    """Pelên rûpelekê, hemû an yek beş (ji pêveka gerokê): bikarhêner hildibijêre, yên hilbijartî dikevin rêzê."""

    def __init__(self, app, m):
        super().__init__(app, L(KINDS.get(m["kind"], "Her tişt")))
        self.m, self.items = m, m["items"]
        have = {d.url for d in app.items}
        # "Her tişt": rûpelên malperê (bê paşgir an html) di lîsteyê de ne, lê ji xwe ne hilbijartî ne
        self.on = {i for i, x in enumerate(self.items) if x["url"] not in have and x["g"] != "page"
                   and not (m["kind"] == "all" and x["g"] == "docs" and re.search(r"\.html?$", self.file_name(x), re.I))}
        self.label((m["title"] or m["page"])[:85], font=("Segoe UI Semibold", 11)).grid(row=0, column=0, columnspan=3, sticky="w")
        r = tk.Frame(self, bg=CARD)
        r.grid(row=1, column=0, columnspan=3, sticky="we", pady=6)
        ttk.Button(r, text=L("Hemû"), style="Tool.TButton", command=lambda: self._all(True)).pack(side="left")
        ttk.Button(r, text=L("Tu yek"), style="Tool.TButton", command=lambda: self._all(False)).pack(side="left", padx=8)
        self.e_f = ttk.Entry(r, width=26)
        self.e_f.pack(side="right")
        self.e_f.bind("<KeyRelease>", lambda e: self._show())
        tk.Label(r, text=L("Parzûn (mînak: jpg, pdf)"), bg=CARD, fg=MUTED).pack(side="right", padx=8)
        f = tk.Frame(self, bg=CARD)
        f.grid(row=2, column=0, columnspan=3, sticky="we")
        self.tree = ttk.Treeview(f, columns=("on", "nav", "cure", "mez", "url"), show="headings", height=13, selectmode="browse")
        for c, t, w, a in (("on", "✔", 40, "center"), ("nav", L("Navê pelî"), 250, "w"), ("cure", L("Cure"), 90, "center"), ("mez", L("Mezinahî"), 90, "center"),
                           ("url", L("Lînk (URL)"), 320, "w")):
            self.tree.heading(c, text=t)
            self.tree.column(c, width=w, anchor=a, stretch=(c == "url"))
        sb = ttk.Scrollbar(f, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="left", fill="y")
        self.tree.bind("<Button-1>", self._click)
        self.tree.bind("<B1-Motion>", self._drag)
        self.tree.bind("<space>", lambda e: self._toggle(self.tree.focus()))
        self.label(L("Peldank")).grid(row=3, column=0, columnspan=3, sticky="w", pady=(8, 0))
        self.e_dir = ttk.Entry(self, width=80)
        self.e_dir.grid(row=4, column=0, columnspan=2, sticky="we", pady=(2, 8))
        self.e_dir.insert(0, app.cfg["folder"])
        ttk.Button(self, text="…", width=4, command=self.pick).grid(row=4, column=2, sticky="e", padx=(6, 0), pady=(2, 8))
        self.i_lbl = self.label("", fg=MUTED)
        self.i_lbl.grid(row=5, column=0, sticky="w")
        b = tk.Frame(self, bg=CARD)
        b.grid(row=5, column=1, columnspan=2, sticky="e")
        ttk.Button(b, text=L("Betal"), style="Tool.TButton", command=self.destroy).pack(side="right", padx=(8, 0))
        self.b_ok = ttk.Button(b, text=L("⬇  Daxe"), style="Acc.TButton", command=self.ok)
        self.b_ok.pack(side="right")
        self.grid_columnconfigure(0, weight=1)
        self._show()
        self.center()

    pick = AddDialog.pick
    _click, _drag = VideoDialog._click, VideoDialog._drag

    def file_name(self, x):
        n = motor.safe_name(x["file"]) if x["file"] else urllib_name(x["url"])
        if x["g"] == "images":
            b, e = os.path.splitext(n)
            if e[1:].lower() not in IMG_EXTS:          # paşgira rast piştî daxistinê ji pelê tê zanîn
                n = motor.safe_name((x["name"] or b)[:80]).replace(".", "_")
        return n

    def _show(self):
        words = [w for w in re.split(r"[\s,;]+", self.e_f.get().lower()) if w]
        self.tree.delete(*self.tree.get_children())
        for i, x in enumerate(self.items):
            if words and not any(w in x["url"].lower() or w in x["name"].lower() for w in words):
                continue
            name = (x["name"] if x["g"] == "page" else "") or self.file_name(x)
            cure = L("Rûpel") if x["g"] == "page" else L(KINDS.get(x["g"], ""))
            self.tree.insert("", "end", iid=str(i), values=("☑" if i in self.on else "☐", name, cure, f"{x['w']}×{x['h']}" if x["w"] else "", x["url"]))
        self._count()

    def _count(self):
        self.i_lbl.config(text=L("{n} ji {m} hilbijartî", n=len(self.on), m=len(self.items)))
        self.b_ok.config(state="normal" if self.on else "disabled")

    def _toggle(self, row):
        if row:
            self.on ^= {int(row)}
            self.tree.set(row, "on", "☑" if int(row) in self.on else "☐")
            self._count()

    def _all(self, on):                        # tenê yên ku niha xuya dikin (parzûn)
        for row in self.tree.get_children():
            (self.on.add if on else self.on.discard)(int(row))
            self.tree.set(row, "on", "☑" if on else "☐")
        self._count()

    def ok(self):
        if not self.on:
            return
        folder = self.e_dir.get().strip() or self.app.cfg["folder"]
        if len(self.on) > 1 and self.m["page"]:                    # her rûpel di peldanka xwe de
            folder = os.path.join(folder, motor.safe_name(self.m["title"] or urllib_name(self.m["page"]))[:80].strip(" .") or "pel")
        self.app.add_list([(self.items[i]["url"], self.file_name(self.items[i])) for i in sorted(self.on)], folder, self.m["page"], self.m["cookie"])
        self.destroy()


RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"


def autostart_get():
    if not sys.platform.startswith("win"):
        return False
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as k:
            winreg.QueryValueEx(k, "Daxiner")
            return True
    except Exception:
        return False


def autostart_set(on):
    if not sys.platform.startswith("win"):
        return
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as k:
            if on:
                cmd = f'"{sys.executable}" --veşartî' if getattr(sys, "frozen", False) else f'"{sys.executable}" "{os.path.abspath(__file__)}" --veşartî'
                winreg.SetValueEx(k, "Daxiner", 0, winreg.REG_SZ, cmd)
            else:
                try:
                    winreg.DeleteValue(k, "Daxiner")
                except FileNotFoundError:
                    pass
    except Exception as e:
        messagebox.showwarning(APP, f"{L('Nehat tomarkirin:')} {e}")


def urllib_name(url):
    import urllib.parse
    return motor.safe_name(urllib.parse.unquote(os.path.basename(urllib.parse.urlparse(url).path)) or "pel")


class DeleteDialog(Dialog):
    def __init__(self, app, n):
        super().__init__(app, L("Jê bibe"))
        self.result = None
        self.label(L("{n} daxistin dê ji lîsteyê werin rakirin.", n=n)).pack(anchor="w")
        self.v = tk.BooleanVar(value=False)
        tk.Checkbutton(self, text=L("Pelên qediyayî ji komputerê jî jê bibe"), variable=self.v, bg=CARD, activebackground=CARD).pack(anchor="w", pady=8)
        b = tk.Frame(self, bg=CARD)
        b.pack(fill="x")
        ttk.Button(b, text=L("Betal"), style="Tool.TButton", command=self.destroy).pack(side="right", padx=(8, 0))
        ttk.Button(b, text=L("Jê bibe"), style="Acc.TButton", command=self.ok).pack(side="right")
        self.center()

    def ok(self):
        self.result = self.v.get()
        self.destroy()


LIMITS = (0, 128 << 10, 256 << 10, 512 << 10, 1 << 20, 2 << 20, 5 << 20, 10 << 20)


def expand(text):
    """Lînk ji nivîsê; [01-20] dibe rêze: wene[01-20].jpg -> wene01.jpg … wene20.jpg (herî zêde 2000)."""
    out = []
    for u in re.findall(r"https?://\S+", text):
        m = re.search(r"\[(\d+)-(\d+)\]", u)
        if m and int(m[1]) <= int(m[2]) and int(m[2]) - int(m[1]) < 2000:
            out += [u[:m.start()] + str(i).zfill(len(m[1])) + u[m.end():] for i in range(int(m[1]), int(m[2]) + 1)]
        else:
            out.append(u)
    return list(dict.fromkeys(out))[:5000]


class BatchDialog(Dialog):
    """Gelek lînk bi carekê, an rêzeyek bi [01-20]."""

    def __init__(self, app):
        super().__init__(app, L("🔗  Gelek lînk").split("  ")[-1])
        self.label(L("Lînkan binivîse an pêve bike, her yek di rêzekê de.\nJi bo rêzeyan: http://malper.com/wene[01-20].jpg")).pack(anchor="w")
        self.t = tk.Text(self, width=90, height=14, font=("Segoe UI", 9), relief="solid", bd=1, wrap="none")
        self.t.pack(pady=8)
        b = tk.Frame(self, bg=CARD)
        b.pack(fill="x")
        ttk.Button(b, text=L("Betal"), style="Tool.TButton", command=self.destroy).pack(side="right", padx=(8, 0))
        ttk.Button(b, text=L("Bidomîne"), style="Acc.TButton", command=self.ok).pack(side="right")
        clip = app._clip()
        if len(re.findall(r"https?://\S+", clip)) > 1:
            self.t.insert("1.0", clip)
        self.center()
        self.t.focus_set()

    def ok(self):
        urls = expand(self.t.get("1.0", "end"))
        if not urls:
            return
        vids, files = [u for u in urls if video.is_video(u)], [u for u in urls if not video.is_video(u) and not video.is_page(u)]
        app = self.app
        self.destroy()
        if files:
            dlg = ListDialog(app, {"kind": "all", "title": L("🔗  Gelek lînk").split("  ")[-1], "page": "", "cookie": "",
                                   "items": [{"url": u, "name": "", "w": 0, "h": 0, "g": kind_of(urllib_name(u)), "file": ""} for u in files]})
            app.wait_window(dlg)
        if vids:
            open_video(app, "\n".join(vids))
        elif not files:
            messagebox.showinfo(APP, L(PAGE_MSG))


class SiteDialog(Dialog):
    """Malperê daxe (wek HTTrack): peldankek, rûpelek an hemû malper; peldankên malperê wek xwe dimînin."""

    def __init__(self, app, url=""):
        super().__init__(app, L("Malperê daxe"))
        clip = app._clip()
        self.label(L("Lînka malperê")).grid(row=0, column=0, columnspan=3, sticky="w")
        self.e_url = ttk.Entry(self, width=74)
        self.e_url.grid(row=1, column=0, columnspan=3, sticky="we", pady=(2, 10))
        self.e_url.insert(0, url or (clip if re.match(r"^https?://\S+$", clip) else ""))
        self.v = tk.StringVar(value=app.cfg.get("site_mode", malper.PAGE))
        for r, (k, t, h) in enumerate(((malper.FOLDER, "Hemû pelên di vê peldankê de daxe", "Pelên di peldanka lînkê de û di binpeldankên wê de."),
                                       (malper.PAGE, "Vê rûpelê qeyd bike", "Tenê ev rûpel, bi wêne û xuyanga xwe."),
                                       (malper.SITE, "Hemû malperê bi her tiştî qeyd bike", "Hemû rûpel, wêne û pel. Ji bo malperên mezin dem û cih dixwaze."))):
            tk.Radiobutton(self, text=L(t), value=k, variable=self.v, bg=CARD, activebackground=CARD, font=("Segoe UI Semibold", 10)).grid(row=2 + 2 * r, column=0, columnspan=3, sticky="w")
            self.label(L(h), fg=MUTED).grid(row=3 + 2 * r, column=0, columnspan=3, sticky="w", padx=(24, 0), pady=(0, 6))
        self.label(L("Peldank")).grid(row=8, column=0, columnspan=3, sticky="w", pady=(6, 0))
        self.e_dir = ttk.Entry(self, width=62)
        self.e_dir.grid(row=9, column=0, columnspan=2, sticky="we", pady=(2, 8))
        self.e_dir.insert(0, app.cfg["folder"])
        ttk.Button(self, text="…", width=4, command=self.pick).grid(row=9, column=2, sticky="e", padx=(6, 0), pady=(2, 8))
        f = tk.Frame(self, bg=CARD)
        f.grid(row=10, column=0, columnspan=3, sticky="w")
        tk.Label(f, text=L("Herî zêde çend pel"), bg=CARD, fg=INK).pack(side="left")
        self.sp = ttk.Spinbox(f, from_=1, to=200000, increment=1000, width=8)
        self.sp.set(malper.MAX_FILES)
        self.sp.pack(side="left", padx=8)
        self.i_lbl = self.label(L("Peldankên malperê wek xwe dimînin û kopî bê înternet jî vedibe."), fg=MUTED)
        self.i_lbl.grid(row=11, column=0, columnspan=3, sticky="w", pady=(8, 0))
        b = tk.Frame(self, bg=CARD)
        b.grid(row=12, column=0, columnspan=3, sticky="e", pady=(12, 0))
        ttk.Button(b, text=L("Betal"), style="Tool.TButton", command=self.destroy).pack(side="right", padx=(8, 0))
        ttk.Button(b, text=L("⬇  Daxe"), style="Acc.TButton", command=self.ok).pack(side="right")
        self.bind("<Return>", lambda e: self.ok())
        self.center()

    pick = AddDialog.pick

    def ok(self):
        url = self.e_url.get().strip()
        if url and "://" not in url:
            url = "https://" + url
        if not malper.canon(url):
            self.i_lbl.config(text="⚠ " + L("Lînkeke rast binivîse (bi http:// an https:// dest pê dike)."), fg=RED)
            return
        try:
            n = max(1, int(self.sp.get()))
        except ValueError:
            n = malper.MAX_FILES
        self.app.cfg["site_mode"] = self.v.get()
        self.app.store.save_cfg(self.app.cfg)
        self.app.add_site(url, self.e_dir.get().strip() or self.app.cfg["folder"], self.v.get(), n)
        self.destroy()


class TimerDialog(Dialog):
    """Demjimêr: daxistin li saetekê dest pê bikin an rawestin; piştî qedandinê komputer bê girtin."""

    def __init__(self, app):
        super().__init__(app, L("⏰  Demjimêr").split("  ")[-1])
        s = app.cfg.get("timer") or {}
        self.f = {}
        for r, (k, t, dflt) in enumerate((("start", L("Li vê saetê dest pê bike"), "02:00"), ("stop", L("Li vê saetê rawestîne"), "07:00"))):
            v = tk.BooleanVar(value=bool(s.get(k)))
            tk.Checkbutton(self, text=t, variable=v, bg=CARD, activebackground=CARD).grid(row=r, column=0, sticky="w", pady=2)
            h, m = (s.get(k) or dflt).split(":")
            box = tk.Frame(self, bg=CARD)
            box.grid(row=r, column=1, sticky="e", padx=(20, 0))
            sh, sm = ttk.Spinbox(box, from_=0, to=23, width=3, format="%02.0f", wrap=True), ttk.Spinbox(box, from_=0, to=59, width=3, format="%02.0f", wrap=True)
            sh.set(h)
            sm.set(m)
            sh.pack(side="left")
            tk.Label(box, text=" : ", bg=CARD).pack(side="left")
            sm.pack(side="left")
            self.f[k] = (v, sh, sm)
        self.v_daily = tk.BooleanVar(value=bool(s.get("daily")))
        tk.Checkbutton(self, text=L("Her roj"), variable=self.v_daily, bg=CARD, activebackground=CARD).grid(row=2, column=0, sticky="w", pady=2)
        self.label(L("Gava hemû daxistin qediyan (tenê vê carê):")).grid(row=3, column=0, columnspan=2, sticky="w", pady=(12, 2))
        self.v_after = tk.StringVar(value=app.after_done or "no")
        for r, (k, t) in enumerate((("no", L("Tiştekî neke")), ("off", L("Komputerê bigire")), ("sleep", L("Komputerê razîne")), ("quit", L("Ji Daxînerê derkeve"))), 4):
            tk.Radiobutton(self, text=t, value=k, variable=self.v_after, bg=CARD, activebackground=CARD).grid(row=r, column=0, columnspan=2, sticky="w")
        self.label(L("Divê Daxîner vekirî be (li kêleka saetê bes e) û komputer ne razayî be."), fg=MUTED).grid(row=8, column=0, columnspan=2, sticky="w", pady=(10, 0))
        b = tk.Frame(self, bg=CARD)
        b.grid(row=9, column=0, columnspan=2, sticky="e", pady=(12, 0))
        ttk.Button(b, text=L("Betal"), style="Tool.TButton", command=self.destroy).pack(side="right", padx=(8, 0))
        ttk.Button(b, text=L("Tomar bike"), style="Acc.TButton", command=self.ok).pack(side="right")
        self.center()

    def ok(self):
        s = {"daily": self.v_daily.get()}
        for k, (v, h, m) in self.f.items():
            try:
                s[k] = f"{min(23, max(0, int(h.get()))):02d}:{min(59, max(0, int(m.get()))):02d}" if v.get() else ""
            except ValueError:
                s[k] = ""
        self.app.cfg["timer"] = s
        self.app.fired.clear()
        self.app.after_done, self.app.worked = self.v_after.get().replace("no", ""), False
        self.app.store.save_cfg(self.app.cfg)
        self.destroy()


class CountDialog(Dialog):
    """60 saniye ji bo betalkirinê, berî ku komputer bê girtin."""

    def __init__(self, app, what):
        super().__init__(app, APP)
        self.what, self.n = what, 60
        self.label(L({"off": "Komputerê bigire", "sleep": "Komputerê razîne", "quit": "Ji Daxînerê derkeve"}[what]), font=("Segoe UI Semibold", 12)).pack(anchor="w")
        self.l = self.label("")
        self.l.pack(anchor="w", pady=10)
        ttk.Button(self, text=L("Betal"), style="Acc.TButton", command=self.destroy).pack(anchor="e")
        self.center()
        self.attributes("-topmost", True)
        self._tick()

    def _tick(self):
        if not self.winfo_exists():
            return
        if self.n <= 0:
            self.destroy()
            self.app.finish(self.what)
            return
        self.l.config(text=L("Hemû daxistin qediyan. {n} saniye man.", n=self.n))
        self.n -= 1
        self.after(1000, self._tick)


class RefreshDialog(Dialog):
    """Lînka kevnbûyî nû dike; daxistin ji cihê xwe didome, eger pel heman pel be."""

    def __init__(self, app, d):
        super().__init__(app, L("Lînkê nû bike…").strip("…"))
        self.d, self.q = d, queue.Queue()
        self.label(d.name, font=("Segoe UI Semibold", 11)).pack(anchor="w")
        self.label(L("Lînka nû ya heman pelî li vir deyne:")).pack(anchor="w", pady=(8, 2))
        self.e = ttk.Entry(self, width=80)
        self.e.pack()
        clip = app._clip()
        self.e.insert(0, clip if re.match(r"^https?://\S+$", clip) and clip != d.url else d.url)
        self.i = self.label("", fg=MUTED, wraplength=480)
        self.i.pack(anchor="w", pady=8)
        b = tk.Frame(self, bg=CARD)
        b.pack(fill="x")
        ttk.Button(b, text=L("Betal"), style="Tool.TButton", command=self.destroy).pack(side="right", padx=(8, 0))
        self.b = ttk.Button(b, text=L("Bidomîne"), style="Acc.TButton", command=self.ok)
        self.b.pack(side="right")
        self.center()

    def ok(self):
        url, d = self.e.get().strip(), self.d
        if not re.match(r"^https?://\S+$", url):
            return
        if isinstance(d, video.VideoDownload):
            if video.is_video(url):
                d.url = url
                self.go()
            else:
                self.i.config(text="⚠ " + L(PAGE_MSG), fg=RED)
            return
        self.b.config(state="disabled")
        self.i.config(text=L("Agahî tên girtin…"), fg=MUTED)

        def run():
            try:
                self.q.put(motor.probe(url, extra=d.extra))
            except Exception as e:
                self.q.put(motor._err(e))
        threading.Thread(target=run, daemon=True).start()
        self._poll()

    def _poll(self):
        if not self.winfo_exists():
            return
        try:
            r = self.q.get_nowait()
        except queue.Empty:
            self.after(150, self._poll)
            return
        self.b.config(state="normal")
        d = self.d
        if isinstance(r, str):
            self.i.config(text="⚠ " + ziman.err(r), fg=RED)
        elif d.parts and d.done and (r["size"] != d.size or not r["ranges"]):
            self.i.config(text="⚠ " + L("Ev ne heman pel e: mezinahî ne yek e ({a} û {b}).", a=motor.fmt_size(d.size), b=motor.fmt_size(r["size"])), fg=RED)
        else:
            if not d.done:
                d.parts = []
            d.url, d.size, d.ranges = r["url"], r["size"], r["ranges"]
            self.go()

    def go(self):
        self.d.status, self.d.error = motor.LI_BENDE, ""
        self.app.dirty = True
        self.destroy()


class AboutDialog(Dialog):
    """Derbar: nav, guhertoya rast, amadekar û lînk."""

    def __init__(self, app):
        super().__init__(app, L("Derbar"))
        self.label(APP, font=("Segoe UI Semibold", 15)).pack(anchor="w")
        self.label(L('daxistina bilez'), fg=MUTED).pack(anchor="w", pady=(0, 10))
        f = tk.Frame(self, bg=CARD)
        f.pack(fill="x")
        def short(u):
            return re.sub(r"^https?://|/$", "", u)
        rows = [(L("Amade kir"), MAKER, None), (L("Malper"), short(SITE), SITE), (L("Xebatên online"), short(WORKS), WORKS),
                (L("E-peyam"), EMAIL, "mailto:" + EMAIL)]
        for i, (k, v, link) in enumerate([r for r in rows if r[1]]):
            tk.Label(f, text=k, bg=CARD, fg=MUTED, anchor="w").grid(row=i, column=0, sticky="w", pady=3, padx=(0, 18))
            w = tk.Label(f, text=v, bg=CARD, fg=ACC if link else INK, anchor="w", cursor="hand2" if link else "")
            w.grid(row=i, column=1, sticky="w", pady=3)
            if link:
                w.bind("<Button-1>", lambda e, u=link: webbrowser.open(u))
        self.label(L("Daxîner çi dike"), font=("Segoe UI Semibold", 11)).pack(anchor="w", pady=(14, 4))
        box = tk.Frame(self, bg=LINE, padx=1, pady=1)
        box.pack(fill="both", expand=True)
        t = tk.Text(box, width=78, height=13, wrap="word", font=("Segoe UI", 10), bg=BG, fg=INK, relief="flat", bd=0, padx=12, pady=8, cursor="arrow", takefocus=0)
        sb = ttk.Scrollbar(box, orient="vertical", command=t.yview)
        t.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        t.pack(side="left", fill="both", expand=True)
        rtl = ziman.lang == "ckb"
        t.tag_configure("r", lmargin2=0 if rtl else 26, spacing3=5, justify="right" if rtl else "left", tabs=(26,))
        t.tag_configure("n", foreground=ACC, font=("Segoe UI Semibold", 10))
        for i, x in enumerate(taybeti.rows(ziman.lang), 1):
            t.insert("end", *((x + "\n", ("r",)) if rtl else (f"{i}.", ("r", "n"), "\t" + x + "\n", ("r",))))
        t.delete("end-1c")
        t.configure(state="disabled")
        ttk.Button(self, text=L("Bigire"), style="Acc.TButton", command=self.destroy).pack(anchor="e", pady=(12, 0))
        self.center()


class SettingsDialog(Dialog):
    def __init__(self, app):
        super().__init__(app, L("Mîheng"))
        c = app.cfg
        self.label(L("Peldanka daxistinan")).grid(row=0, column=0, columnspan=2, sticky="w")
        self.e_dir = ttk.Entry(self, width=52)
        self.e_dir.insert(0, c["folder"])
        self.e_dir.grid(row=1, column=0, sticky="we", pady=(2, 10))
        ttk.Button(self, text="…", width=4, command=self.pick).grid(row=1, column=1, padx=(6, 0), pady=(2, 10))
        self.label(L("Hejmara parçeyan ji bo her pelî (1–32)")).grid(row=2, column=0, sticky="w")
        self.sp1 = ttk.Spinbox(self, from_=1, to=32, width=6)
        self.sp1.set(c["parts"])
        self.sp1.grid(row=2, column=1, sticky="e")
        self.label(L("Çend pel bi hev re werin daxistin")).grid(row=3, column=0, sticky="w", pady=6)
        self.sp2 = ttk.Spinbox(self, from_=1, to=10, width=6)
        self.sp2.set(c["max_active"])
        self.sp2.grid(row=3, column=1, sticky="e", pady=6)
        self.v_clip = tk.BooleanVar(value=c.get("clipboard", True))
        tk.Checkbutton(self, text=L("Gava lînka pelekî kopî bikim, bixwe bipirse"), variable=self.v_clip, bg=CARD,
                       activebackground=CARD).grid(row=4, column=0, columnspan=2, sticky="w")
        self.v_ask = tk.BooleanVar(value=c.get("ask", True))
        tk.Checkbutton(self, text=L("Daxistinên ji Chrome: berî daxistinê bipirse (navê pelî, peldank)"), variable=self.v_ask, bg=CARD,
                       activebackground=CARD).grid(row=5, column=0, columnspan=2, sticky="w")
        self.v_auto = tk.BooleanVar(value=autostart_get())
        tk.Checkbutton(self, text=L("Bi Windowsê re dest pê bike"), variable=self.v_auto, bg=CARD, activebackground=CARD,
                       state=("normal" if sys.platform.startswith("win") else "disabled")).grid(row=6, column=0, columnspan=2, sticky="w")
        self.v_kind, self.v_note = tk.BooleanVar(value=c.get("by_kind", False)), tk.BooleanVar(value=c.get("notify", True))
        tk.Checkbutton(self, text=L("Pelan li gorî cureyê bixe peldankan (Deng, Vîdeo, Belge…)"), variable=self.v_kind, bg=CARD,
                       activebackground=CARD).grid(row=7, column=0, columnspan=2, sticky="w")
        tk.Checkbutton(self, text=L("Gava daxistin qediya, li kêleka saetê agahdar bike"), variable=self.v_note, bg=CARD,
                       activebackground=CARD).grid(row=8, column=0, columnspan=2, sticky="w")
        self.label(L("Proxy (vala: ya Windowsê), mînak: 192.168.1.1:8080")).grid(row=9, column=0, columnspan=2, sticky="w", pady=(8, 0))
        self.e_proxy = ttk.Entry(self, width=52)
        self.e_proxy.insert(0, c.get("proxy", ""))
        self.e_proxy.grid(row=10, column=0, sticky="we", pady=(2, 0))
        self.label(APP, fg=MUTED).grid(row=11, column=0, columnspan=2, sticky="w", pady=(12, 0))
        b = tk.Frame(self, bg=CARD)
        b.grid(row=12, column=0, columnspan=2, sticky="e", pady=(12, 0))
        ttk.Button(b, text=L("Betal"), style="Tool.TButton", command=self.destroy).pack(side="right", padx=(8, 0))
        ttk.Button(b, text=L("Tomar bike"), style="Acc.TButton", command=self.ok).pack(side="right")
        self.center()

    def pick(self):
        d = filedialog.askdirectory(parent=self, initialdir=self.e_dir.get())
        if d:
            self.e_dir.delete(0, "end")
            self.e_dir.insert(0, os.path.normpath(d))

    def ok(self):
        c = self.app.cfg
        c["folder"] = self.e_dir.get().strip() or c["folder"]
        for k, sp, lo, hi in (("parts", self.sp1, 1, 32), ("max_active", self.sp2, 1, 10)):
            try:
                c[k] = max(lo, min(hi, int(sp.get())))
            except ValueError:
                pass
        c["clipboard"] = bool(self.v_clip.get())
        c["ask"] = bool(self.v_ask.get())
        c["by_kind"], c["notify"], c["proxy"] = bool(self.v_kind.get()), bool(self.v_note.get()), self.e_proxy.get().strip()
        motor.set_proxy(c["proxy"])
        autostart_set(bool(self.v_auto.get()))
        self.app.store.save_cfg(c)
        self.destroy()


if __name__ == "__main__":
    if sys.platform.startswith("win"):
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)     # nivîs li ser ekranên 4K zelal be
        except Exception:
            pass
    link = next((a for a in sys.argv[1:] if re.match(r"^https?://", a)), "")      # Daxiner.exe "lînk"
    if not pira.start("peveka" if "--peveka" in sys.argv else "show", link):   # Daxîner jixwe vekirî ye: ew pêş ket
        sys.exit(0)
    ext_refresh()
    app = App()
    if "--veşartî" in sys.argv:
        app.hide()                # bi Windowsê re: li kêleka saetê dest pê dike
    if "--peveka" in sys.argv:
        app.after(800, app.install_ext)   # ji sazkerê: pêveka Chrome saz bike
    app.mainloop()
