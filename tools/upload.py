"""Send changed files of build/sd to /xmas on the Agon (must sit at the MOS prompt).

  uv run --with pyserial python tools/upload.py [--port COM8] [names...]
Uses agonload.py of the sibling project Lumagon; hashes of what the card holds
are kept in build/uploaded.json."""
import hashlib, json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; LUM = ROOT.parent / "Lumagon" / "scripts"
a = sys.argv[1:]; port = "COM8"
if "--port" in a: i = a.index("--port"); port = a[i + 1]; del a[i:i + 2]
memo = ROOT / "build" / "uploaded.json"; done = json.loads(memo.read_text()) if memo.exists() else {}
for f in sorted((ROOT / "build" / "sd").iterdir(), key=lambda p: p.stat().st_size):
    h = hashlib.md5(f.read_bytes()).hexdigest()
    if (a and f.name not in a) or done.get(f.name) == h: continue
    for _ in range(3):
        r = subprocess.run([sys.executable, "-B", str(LUM / "agonload.py"), str(f), "xmas/" + f.name, "--port", port, "--am-mos-prompt", "--kein-neustart"], stdin=subprocess.DEVNULL)
        if r.returncode == 0: break
    else: sys.exit(f"{f.name}: Uebertragung gescheitert")
    done[f.name] = h; memo.write_text(json.dumps(done)); print("OK", f.name, flush=True)
