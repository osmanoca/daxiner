"""Nîşana Daxînerê li kêleka saetê (notification area ya Windowsê), bi ctypes, bê pirtûkxaneyên din.

Di threada xwe de dixebite. Tiştên ku bikarhêner dike dikevin "events": "show" an nasnavê rêzeke menuyê.
"""
import ctypes
import queue
import threading
import time
from ctypes import wintypes as w

WM_TRAY, WM_STOP = 0x8001, 0x8002
LRESULT = ctypes.c_ssize_t
WNDPROC = ctypes.WINFUNCTYPE(LRESULT, w.HWND, w.UINT, w.WPARAM, w.LPARAM)


class WNDCLASS(ctypes.Structure):
    _fields_ = [("style", w.UINT), ("proc", WNDPROC), ("clsx", ctypes.c_int), ("wndx", ctypes.c_int), ("inst", w.HINSTANCE), ("icon", w.HICON),
                ("cursor", w.HANDLE), ("brush", w.HBRUSH), ("menu", w.LPCWSTR), ("name", w.LPCWSTR)]


class NID(ctypes.Structure):
    _fields_ = [("size", w.DWORD), ("hwnd", w.HWND), ("id", w.UINT), ("flags", w.UINT), ("msg", w.UINT), ("icon", w.HICON), ("tip", w.WCHAR * 128),
                ("state", w.DWORD), ("mask", w.DWORD), ("info", w.WCHAR * 256), ("ver", w.UINT), ("title", w.WCHAR * 64), ("iflags", w.DWORD),
                ("guid", ctypes.c_byte * 16), ("balloon", w.HICON)]


class Tray:
    def __init__(self, ico, tip, menu):
        """menu(): lîsteya (nasnav, nivîs); None = xêz. Rêza ewil ya bingehîn e."""
        self.ico, self.tip, self.menu = ico, tip, menu
        self.events = queue.Queue()
        self.ok = False                      # gelo nîşan bi rastî li wir e
        self.hwnd = None
        self._ready = threading.Event()
        self.thread = threading.Thread(target=self._run, daemon=True, name="tray")
        self.thread.start()
        self._ready.wait(3)

    def _api(self):
        u, s, k = ctypes.WinDLL("user32"), ctypes.WinDLL("shell32"), ctypes.WinDLL("kernel32")
        for f, res, args in ((u.DefWindowProcW, LRESULT, (w.HWND, w.UINT, w.WPARAM, w.LPARAM)),
                             (u.CreateWindowExW, w.HWND, (w.DWORD, w.LPCWSTR, w.LPCWSTR, w.DWORD, *[ctypes.c_int] * 4, w.HWND, w.HMENU, w.HINSTANCE, w.LPVOID)),
                             (u.LoadImageW, w.HANDLE, (w.HINSTANCE, w.LPCWSTR, w.UINT, ctypes.c_int, ctypes.c_int, w.UINT)),
                             (u.LoadIconW, w.HICON, (w.HINSTANCE, w.LPVOID)),
                             (u.RegisterClassW, w.ATOM, (ctypes.POINTER(WNDCLASS),)),
                             (u.RegisterWindowMessageW, w.UINT, (w.LPCWSTR,)),
                             (u.GetMessageW, ctypes.c_int, (ctypes.POINTER(w.MSG), w.HWND, w.UINT, w.UINT)),
                             (u.DispatchMessageW, LRESULT, (ctypes.POINTER(w.MSG),)),
                             (u.PostMessageW, w.BOOL, (w.HWND, w.UINT, w.WPARAM, w.LPARAM)),
                             (u.DestroyWindow, w.BOOL, (w.HWND,)), (u.SetForegroundWindow, w.BOOL, (w.HWND,)),
                             (u.CreatePopupMenu, w.HMENU, ()), (u.DestroyMenu, w.BOOL, (w.HMENU,)),
                             (u.AppendMenuW, w.BOOL, (w.HMENU, w.UINT, ctypes.c_size_t, w.LPCWSTR)),
                             (u.SetMenuDefaultItem, w.BOOL, (w.HMENU, w.UINT, w.UINT)),
                             (u.TrackPopupMenu, ctypes.c_int, (w.HMENU, w.UINT, ctypes.c_int, ctypes.c_int, ctypes.c_int, w.HWND, w.LPVOID)),
                             (s.Shell_NotifyIconW, w.BOOL, (w.DWORD, ctypes.POINTER(NID))),
                             (k.GetModuleHandleW, w.HMODULE, (w.LPCWSTR,))):
            f.restype, f.argtypes = res, args
        self.u, self.s, self.k = u, s, k

    def _nid(self, flags):
        n = NID(size=ctypes.sizeof(NID), hwnd=self.hwnd, id=1, flags=flags, msg=WM_TRAY, icon=self.icon)
        n.tip = self.tip[:127]
        return n

    def _add(self):
        self.ok = bool(self.s.Shell_NotifyIconW(0, self._nid(7)))         # NIM_ADD: MESSAGE | ICON | TIP

    def _run(self):
        try:
            self._api()
            u, inst = self.u, self.k.GetModuleHandleW(None)
            self.icon = u.LoadImageW(None, self.ico, 1, u.GetSystemMetrics(49), u.GetSystemMetrics(50), 0x10) or u.LoadIconW(None, 32512)
            self.created = u.RegisterWindowMessageW("TaskbarCreated")        # Explorer ji nû ve vebû: nîşanê dîsa deyne
            self._proc = WNDPROC(self._on)
            u.RegisterClassW(ctypes.byref(WNDCLASS(proc=self._proc, inst=inst, name="DaxinerTray")))
            self.hwnd = u.CreateWindowExW(0, "DaxinerTray", "Daxiner", 0, 0, 0, 0, 0, None, None, inst, None)
            for _ in range(8):                   # di destpêka Windowsê de taskbar carinan hîn ne amade ye
                self._add()
                if self.ok:
                    break
                self.s.Shell_NotifyIconW(2, self._nid(0))      # nîşana mayî ya bernameyeke ku bi zorê hatiye girtin
                time.sleep(0.3)
        finally:
            self._ready.set()
        m = w.MSG()
        while self.u.GetMessageW(ctypes.byref(m), None, 0, 0) > 0:
            self.u.DispatchMessageW(ctypes.byref(m))

    def _on(self, hwnd, msg, wp, lp):
        try:
            if msg == WM_TRAY:
                if lp & 0xFFFF in (0x202, 0x203, 0x405):                     # tikandin, ducar-tikandin, tikandina agahiyê
                    self.events.put("show")
                elif lp & 0xFFFF in (0x205, 0x7B):
                    self._popup()
                return 0
            if msg == WM_STOP:
                self.s.Shell_NotifyIconW(2, self._nid(0))                    # NIM_DELETE
                self.ok = False
                self.u.DestroyWindow(hwnd)
                self.u.PostQuitMessage(0)
                return 0
            if msg == self.created:
                self._add()
        except Exception:
            pass
        return self.u.DefWindowProcW(hwnd, msg, wp, lp)

    def _popup(self):
        u, items = self.u, self.menu()
        h = u.CreatePopupMenu()
        for i, it in enumerate(items, 1):
            u.AppendMenuW(h, 0x800 if it is None else 0, i, None if it is None else it[1])
        u.SetMenuDefaultItem(h, 1, 0)
        p = w.POINT()
        u.GetCursorPos(ctypes.byref(p))
        u.SetForegroundWindow(self.hwnd)                                     # wekî din menu li derve tikandinê nayê girtin
        i = u.TrackPopupMenu(h, 0x182, p.x, p.y, 0, self.hwnd, None)         # RETURNCMD | NONOTIFY | RIGHTBUTTON
        u.PostMessageW(self.hwnd, 0, 0, 0)
        u.DestroyMenu(h)
        if i:
            self.events.put(items[i - 1][0])

    def set_tip(self, tip):
        if tip != self.tip:
            self.tip = tip
            if self.ok:
                self.s.Shell_NotifyIconW(1, self._nid(4))

    def notify(self, title, text):
        n = self._nid(0x10)
        n.title, n.info, n.iflags = title[:63], text[:255], 1
        self.s.Shell_NotifyIconW(1, n)

    def stop(self):
        if self.hwnd:
            self.u.PostMessageW(self.hwnd, WM_STOP, 0, 0)
            self.thread.join(2)
