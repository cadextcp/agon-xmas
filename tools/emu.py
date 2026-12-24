"""Run several emulators side by side and photograph them.
emu.py SECONDS STEP "ARGS" ["ARGS" ...]  ->  build/shots/<args>_<sec>.png, build/shots/<args>.png (sheet)"""
import os, ctypes, ctypes.wintypes, shutil, subprocess, sys, time
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent; LOC = ROOT.parent / "lords-of-chaos-agon"
sys.path.insert(0, str(LOC / "tools"))
import screenshot as sc
CROP = [int(v) for v in os.environ.get("CROP", "").split(",") if v]     # x0,y0,x1,y1: first run is a close-up, shot at every step
EACH = int(os.environ.get("EACH", "6")) if CROP else 1                   # the other runs only every EACH steps
emu = LOC / "emulator" / "1.2.5"; out = ROOT / "build" / "shots"; out.mkdir(exist_ok=True)
end, step = float(sys.argv[1]), float(sys.argv[2]); runs = sys.argv[3:]
def window(pid):
    hit = []
    def cb(h, _):
        p = ctypes.wintypes.DWORD(); sc.user32.GetWindowThreadProcessId(ctypes.c_void_p(h), ctypes.byref(p))
        if p.value == pid and sc.user32.IsWindowVisible(ctypes.c_void_p(h)) and sc.user32.GetWindowTextLengthW(ctypes.c_void_p(h)): hit.append(h)
        return True
    sc.user32.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)(cb), 0); return hit[0] if hit else None
ps = []; tick = 0; shots = {r: [] for r in runs}
try:
    for i, r in enumerate(runs):
        card = ROOT / "build" / f"card{i}"; (card / "xmas").mkdir(parents=True, exist_ok=True)
        for f in (ROOT / "build" / "sd").iterdir(): shutil.copy2(f, card / "xmas" / f.name)
        (card / "autoexec.txt").write_bytes(f"cd /xmas\nload xmas.bin\nrun . {r}\n".encode())
        ps.append(subprocess.Popen([str(emu / "fab-agon-emulator.exe"), "--sdcard", str(card), "--firmware", "platform"], cwd=emu, env={**os.environ, "SDL_AUDIODRIVER": "dummy"}, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
    t0 = time.time(); t = 14
    while t <= end:
        time.sleep(max(0, t0 + t - time.time()))
        for k, (p, r) in enumerate(zip(ps, runs)):
            if tick % EACH and k: continue
            h = window(p.pid); im = sc.grab_window(h) if h else None
            if im: shots[r].append(im.convert("RGB").crop((8, 30, im.width - 8, im.height - 8)).resize((480, 360) if k or not CROP else (320, 240), 0))
            if im and CROP and not k: x0, y0, x1, y1 = CROP; shots[r][-1] = shots[r][-1].crop((x0, y0, x1, y1)).resize(((x1 - x0) * 3, (y1 - y0) * 3), 0)
        t += step; tick += 1
finally:
    for p in ps: p.terminate()
for r, ims in shots.items():
    n = r.replace(" ", "")
    if not ims: continue
    w, h = ims[0].size; c = 1920 // w; o = Image.new("RGB", (c * w, h * ((len(ims) + c - 1) // c)))
    for i, m in enumerate(ims): o.paste(m, (i % c * w, i // c * h))
    o.save(out / f"{n}.png"); print(n, len(ims))
