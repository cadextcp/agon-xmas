"""Start the demo on the real Agon, film it with the GoPro, quit, print the statistics line.
agon.py SECONDS "ARGS" [PORT]  -> build/cam/NN.jpg (every 3 s) and build/cam.png (sheet)"""
import glob, os, re, subprocess, sys, time
import serial
from PIL import Image
secs = int(sys.argv[1]); args = sys.argv[2]; port = sys.argv[3] if len(sys.argv) > 3 else "COM8"
s = serial.Serial(); s.port = port; s.baudrate = 115200; s.dtr = False; s.rts = False; s.timeout = .1; s.open()
def typ(t):
    for c in t: s.write(c.encode()); time.sleep(.012)
def wait(rx, t):
    d = b""; e = time.time() + t
    while time.time() < e:
        d += s.read(4096)
        if re.search(rx, d): return d
    return d
s.reset_input_buffer(); typ("\r"); print("prompt:", wait(rb"\*", 4)[-20:])
if secs:
    typ("cd /xmas\r"); wait(rb"\*", 4); typ("load xmas.bin\r"); wait(rb"\*", 15); typ(f"run . -u {args}\r")
    t0 = time.time(); os.makedirs("build/cam", exist_ok=True)
    for f in glob.glob("build/cam/*.jpg"): os.remove(f)
    subprocess.run(["ffmpeg", "-loglevel", "quiet", "-y", "-fflags", "nobuffer", "-i", "udp://0.0.0.0:8554?overrun_nonfatal=1&fifo_size=5000000", "-t", str(secs), "-vf", "fps=1/3", "-q:v", "3", "build/cam/%02d.jpg", *(["-t", str(secs), "-c", "copy", "build/x/film.ts"] if os.environ.get("FILM") else [])], stdin=subprocess.DEVNULL, timeout=secs + 25)
end = time.time() + 25; d = b""
while time.time() < end and b"Frohe Weihnachten" not in d: s.write(b"\x1b"); d += wait(rb"Frohe[^\n]*\n", .7)
d += wait(rb"\*", 3); [print(x.decode('latin1').strip()) for x in re.findall(rb"(?:Last|\n[A-Za-z/-]+ \d|je Bild)[^\r\n]*", d)]; m = re.search(rb"Frohe[^\r\n]*", d); print(m.group().decode() if m else ("NO EXIT", d[-200:])); s.close()
fs = sorted(glob.glob("build/cam/*.jpg")); n = 3; fs = fs[::max(1, len(fs) // 24)]
if secs and fs:
    o = Image.new("RGB", (640 * n, 360 * ((len(fs) + n - 1) // n)))
    for i, f in enumerate(fs): o.paste(Image.open(f).resize((640, 360)), (i % n * 640, i // n * 360))
    o.save("build/cam.png"); print(len(fs), "frames")
