"""Record the demo in the emulator: picture through ffmpeg's gfxcapture (this window only), sound through SDL's disk driver.
video.py SECONDS "ARGS"  ->  build/x/roh.mkv, build/x/ton.raw"""
import ctypes, ctypes.wintypes, os, shutil, subprocess, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; emu = ROOT.parent / "lords-of-chaos-agon" / "emulator" / "1.2.5"; x = ROOT / "build" / "x"
secs, args = int(sys.argv[1]), sys.argv[2]; u = ctypes.windll.user32; u.SetProcessDPIAware()
card = ROOT / "build" / "card0"; (card / "xmas").mkdir(parents=True, exist_ok=True); x.mkdir(parents=True, exist_ok=True)
for f in (ROOT / "build" / "sd").iterdir(): shutil.copy2(f, card / "xmas" / f.name)
(card / "autoexec.txt").write_bytes(f"cd /xmas\nload xmas.bin\nrun . {args}\n".encode())
p = subprocess.Popen([str(emu / "fab-agon-emulator.exe"), "--scale", "integer", "--sdcard", str(card)], cwd=emu, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     env={**os.environ, "SDL_AUDIO_DRIVER": "disk", "SDL_AUDIO_DISK_OUTPUT_FILE": str(x / "ton.raw")}); t0 = time.time()
def window():
    hit = []
    def cb(h, _):
        q = ctypes.wintypes.DWORD(); u.GetWindowThreadProcessId(ctypes.c_void_p(h), ctypes.byref(q))
        if q.value == p.pid and u.IsWindowVisible(ctypes.c_void_p(h)) and u.GetWindowTextLengthW(ctypes.c_void_p(h)): hit.append(h)
        return True
    u.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)(cb), 0); return hit[0] if hit else None
try:
    while not (h := window()): time.sleep(.05)
    time.sleep(1); W = ctypes.c_void_p(h); r, c = ctypes.wintypes.RECT(), ctypes.wintypes.RECT(); u.GetWindowRect(W, ctypes.byref(r)); u.GetClientRect(W, ctypes.byref(c))
    u.SetWindowPos(W, None, 40, 20, 1280 + (r.right - r.left - c.right), 960 + (r.bottom - r.top - c.bottom), 0x14)
    time.sleep(.5); u.GetClientRect(W, ctypes.byref(c)); print("client", c.right, c.bottom, "Aufnahme ab %.2f s" % (time.time() - t0), flush=True)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "warning", "-y", "-f", "lavfi", "-i", f"gfxcapture=hwnd={h}:max_framerate=60:capture_cursor=0:display_border=0,hwdownload,format=bgra", "-t", str(secs),
                        "-c:v", "libx264", "-preset", "ultrafast", "-qp", "8", "-pix_fmt", "yuv444p", str(x / "roh.mkv")], stdin=subprocess.DEVNULL, timeout=secs + 40)
    print("Aufnahme Ende %.2f s" % (time.time() - t0))
finally: p.terminate(); print("Emulator Ende %.2f s" % (time.time() - t0))
print("Ton", (x / "ton.raw").stat().st_size if (x / "ton.raw").exists() else "fehlt")
