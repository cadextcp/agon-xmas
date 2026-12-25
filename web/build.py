"""Browser version, dressed up for Retro Computer Dresden e.V.
uv run --with pillow --with numpy --with ziglang python -B web/build.py [--no-assets]  ->  web/dist/"""
import shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; WEB = ROOT / "web"; NY = "--silvester" in sys.argv      # New Year's Eve edition: run silvester/build.py first
SRC = ROOT / "build" / "silvester" if NY else ROOT; B = ROOT / "build" / ("web-silvester" if NY else "web"); DIST = WEB / ("dist-silvester" if NY else "dist")
def once(s, a, b): assert s.count(a) == 1, (s.count(a), a); return s.replace(a, b)

# --- the village with the club's sign and a home computer ------------------
if "--no-assets" not in sys.argv:
    (B / "src").mkdir(parents=True, exist_ok=True); shutil.copytree(SRC / "tools", B / "tools", dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
    p = B / "tools" / "scene.py"; s = p.read_text(encoding="utf8")
    i = s.index("    for i, ch in enumerate('%s'):" % ("SILVESTER 2026" if NY else "WEIHNACHTSDORF")); j = s.index("    for k in range(int(s * 4.5)): c.rect(x0", i)
    s = s[:i] + '''    X = 139                                                 # RCD e.V.
    for wd, gap, rows in ((5, 1, (30, 17, 30, 18, 17)), (5, 1, (15, 16, 16, 16, 15)), (5, 3, (30, 17, 17, 17, 30)), (4, 1, (6, 9, 15, 8, 7)), (1, 2, (0, 0, 0, 0, 1)), (5, 1, (17, 17, 10, 10, 4)), (1, 0, (0, 0, 0, 0, 1))):
        for ry, bits in enumerate(rows):
            for rx in range(wd):
                if bits >> (wd - 1 - rx) & 1: c.put(X + rx, 201 + ry, (3, 3, 2))
        X += wd + gap
''' + s[j:]
    s = once(s, "    bury(c, 127, 185, 217, 13, s, 10)\n    return c.bytes2222()", '''    bury(c, 127, 185, 217, 13, s, 10)
    computer(c, s)
    return c.bytes2222()''')
    s = once(s, "def background(s, clear=False):", '''def computer(c, s):
    """A home computer with a monitor on a crate, next to the sign."""
    x, y = 103, 196
    c.rect(x - 1, y + 13, x + 17, y + 20, (1.5, .8, .2)); c.rect(x - 1, y + 13, x + 17, y + 13, (2.4, 1.4, .5)); c.rect(x - 1, y + 17, x + 17, y + 17, (1, .4, 0))
    c.rect(x + 1, y - 1, x + 15, y + 9, (2, 2, 1.7)); c.rect(x + 1, y + 9, x + 15, y + 9, (1.2, 1.2, 1))      # monitor
    c.rect(x + 3, y + 1, x + 12, y + 7, (.4, .4, 2)); c.put(x + 14, y + 7, (0, 3, 0))
    for i, n in enumerate((5, 7, 3)): c.rect(x + 4, y + 2 + i * 2, x + 3 + n, y + 2 + i * 2, (1.6, 2, 3))        # text
    c.rect(x, y + 10, x + 16, y + 12, (2, 1.6, 1.1)); [c.put(x + 2 + i, y + 11, (.6, .3, .1)) for i in range(0, 13, 2)]
    for k in range(int(s * 4.5)): c.rect(x + 1 + (k > 1), y - 2 - k, x + 15 - (k > 1), y - 2 - k, (3, 3, 3))
    bury(c, x - 1, x + 17, y + 21, 9, s, 8)
def background(s, clear=False):''')
    p.write_text(s, encoding="utf8", newline="\n"); subprocess.run([sys.executable, "-B", "tools/pack.py"], cwd=B, check=True)

# --- the program: main()'s endless loop becomes one call per picture --------
(B / "src").mkdir(parents=True, exist_ok=True); shutil.copy2(SRC / "src" / "scenes2.h", B / "src")
s = (SRC / "src" / "main.c").read_text(encoding="utf8").replace("\r\n", "\n")
i = s.index("int main(int argc, char **argv)\n{\n"); j = s.index("\n", i + 34); decl = s[i + len("int main(int argc, char **argv)\n{\n"):j]
s = s[:i] + "\n".join("static " + d.strip() + ";" for d in decl.split(";") if d.strip()) + "\nstatic int web_init(int argc, char **argv)\n{" + s[j:]
s = once(s, "    else for (;;) {\n", "    return 0;\n}\n__attribute__((export_name(\"step\"))) void web_step(void)\n{\n    do {\n")
s = once(s, "        send_picture();\n    }\n    now = getsysvar_time() - t0;", "        send_picture();\n    } while (0);\n}\n__attribute__((unused)) static int web_end(void)\n{\n    now = getsysvar_time() - t0;")
s = once(s, "    flush(); snow_reset();\n", "    flush(); snow_reset(); prog = 0;\n")          # or the new village still counts as buried
# a button never fizzles out: the village remembers the wish and holds back other scenes until there is room
s = once(s, "if (i == GN - 1) eve_due = 1; else start(i); }", "if (i == GN - 1) eve_due = 1; else wish_ = i; }")
s = once(s, "static void director(int dt)\n{", "static uint8_t wish_ = 255;\nstatic void director(int dt)\n{")
s = once(s, "    pause -= dt;\n", "    pause -= dt; forced_ = 0;\n    if (wish_ < GN) { if (pause < 60) pause = 60; if (gt[wish_] < 0) { forced_ = 1; start(wish_); } if (gt[wish_] >= 0) wish_ = 255; }\n")
s = s.replace("!dry()", "!(dry() || forced_)")
s = once(s, "static uint8_t gifts,", "static uint8_t forced_, gifts,")
s = once(s, "    probe_vdp();\n", "    (void)probe_vdp; fast = true;\n")
s = once(s, "seed ^= v * 31 + (uint16_t)getsysvar_time();", "seed ^= v * 31 + (uint16_t)js_random();")
s += '''
__attribute__((export_name("start"))) int web_start(int quick, int percent)
{
    static char p[8], *av[4] = {"xmas"}; int n = 1;
    if (quick) av[n++] = "-f"; else av[n++] = "-w";
    if (percent) { sprintf(p, "-p%d", percent); av[n++] = p; }
    return web_init(n, av);
}
__attribute__((export_name("key"))) void web_key(int k) { if (shim_nkeys < 16) shim_keys[shim_nkeys++] = (uint8_t)k; }
__attribute__((export_name("snow_percent"))) int web_snow(void) { return prog; }
__attribute__((export_name("playing"))) int web_playing(int k) { for (int i = 0; i < (int)GN; i++) if (GM[i].key == k) return gt[i]; return -2; }
__attribute__((export_name("song"))) int web_song(void) { return song; }
'''
(B / "src" / "main.c").write_text(s, encoding="utf8", newline="\n"); DIST.mkdir(exist_ok=True)
subprocess.run([sys.executable, "-m", "ziglang", "cc", "-target", "wasm32-wasi", "-mexec-model=reactor", "-O2", "-I", str(WEB / "shim"), "-Wno-everything", str(B / "src" / "main.c"), "-o", str(DIST / "xmas.wasm"), "-Wl,--strip-all"], check=True)
for n in ("art", "music", "scene", "snow", "sound"): shutil.copy2(B / "build" / "sd" / f"{n}.dat", DIST)
for n in ("index.html", "vdp.js", "rcd-logo.svg"): shutil.copy2(WEB / n, DIST)
if NY:
    p = DIST / "index.html"; h = p.read_text(encoding="utf8")
    for a, b in (("<title>Frohe Weihnachten vom RCD e.V.</title>", "<title>Prost Neujahr vom RCD e.V.</title>"), ("Frohe Weihnachten!", "Prost Neujahr!"), ('["1", "Bescherung"]', '["1", "Mitternacht"]'), ("Das Weihnachtsdorf ist eine Demo", "Das Silvesterdorf ist eine Demo"),
                 (h[h.index("const SONGS = "):h.index("\n", h.index("const SONGS = "))], 'const SONGS = ["Jingle Bells", "Freude, schöner Götterfunken", "Deck the Halls", "We Wish You a Merry Christmas", "Auld Lang Syne"];')): h = once(h, a, b)
    p.write_text(h, encoding="utf8", newline="\n")
print({f.name: f.stat().st_size for f in DIST.iterdir()})
