"""Minimal window metadata and polite actions. Nothing here can terminate a process."""
import ctypes, os, sys
from ctypes import wintypes as W

OK = sys.platform == "win32"
PROTECTED = {"explorer", "cmd", "powershell", "pwsh", "windowsterminal", "conhost", "taskmgr",
             "mmc", "regedit", "msiexec", "setup", "securityhealthui", "code", "devenv",
             "idea64", "pycharm64", "winword", "excel", "powerpnt", "onenote", "photoshop"}
if OK:
    u, k = ctypes.windll.user32, ctypes.windll.kernel32
    k.OpenProcess.restype = W.HANDLE

def process(hwnd):
    pid, size = W.DWORD(), W.DWORD(520)
    u.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    h = k.OpenProcess(0x1000, False, pid.value)
    if not h:
        return "", pid.value
    buf = ctypes.create_unicode_buffer(520)
    k.QueryFullProcessImageNameW(W.HANDLE(h), 0, buf, ctypes.byref(size))
    k.CloseHandle(W.HANDLE(h))
    return os.path.splitext(os.path.basename(buf.value))[0].lower(), pid.value

def windows():
    found = []
    if not OK:
        return found
    @ctypes.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)
    def each(hwnd, _):
        n = u.GetWindowTextLengthW(hwnd)
        if n and u.IsWindowVisible(hwnd) and not u.GetWindowLongW(hwnd, -20) & 0x80:
            title = ctypes.create_unicode_buffer(n + 1)
            u.GetWindowTextW(hwnd, title, n + 1)
            app, pid = process(hwnd)
            if app and pid != os.getpid():
                found.append((hwnd, app, title.value, bool(u.IsIconic(hwnd))))
        return True
    u.EnumWindows(each, 0)
    return found

def minimise(h): u.ShowWindow(h, 6)
def bring_forward(h):
    if u.IsIconic(h): u.ShowWindow(h, 9)
    u.SetForegroundWindow(h)
def ask_close(h): u.PostMessageW(h, 0x0010, 0, 0)  # WM_CLOSE: app may prompt to save
def exists(h): return bool(u.IsWindow(h))

def idle_seconds():
    """Time since last input only; no keys or content are read."""
    if not OK:
        return 0
    class Last(ctypes.Structure):
        _fields_ = [("size", W.UINT), ("time", W.DWORD)]
    info = Last(ctypes.sizeof(Last))
    u.GetLastInputInfo(ctypes.byref(info))
    return ((k.GetTickCount() - info.time) & 0xFFFFFFFF) / 1000
