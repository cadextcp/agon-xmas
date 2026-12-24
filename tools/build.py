"""Build with the agondev toolchain of the sibling repo and stage the SD tree."""
import shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT.parent / "lords-of-chaos-agon" / "tools"))
import agon_env as env
env.run_linux(["make", "clean"], cwd=ROOT, check=False, capture_output=True, stdin=subprocess.DEVNULL)
r = env.run_linux(["make"], cwd=ROOT, check=False, stdin=subprocess.DEVNULL)
if r.returncode: sys.exit(1)
b = ROOT / "bin" / "xmas.bin"; shutil.copy2(b, ROOT / "build" / "sd" / "xmas.bin"); print("xmas.bin", b.stat().st_size)
