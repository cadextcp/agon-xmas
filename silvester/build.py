"""New Year's Eve edition: patches a copy of the demo in build/silvester, the original stays as it is.
uv run --with pillow --with numpy python -B silvester/build.py [--no-snow] [--log]  ->  build/silvester/sd/"""
import shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; B = ROOT / "build" / "silvester"
def once(s, a, b): assert s.count(a) == 1, (s.count(a), a); return s.replace(a, b)
def edit(name, *pairs):
    p = B / name; s = p.read_text(encoding="utf8").replace("\r\n", "\n")
    for a, b in pairs: s = once(s, a, b)
    p.write_text(s, encoding="utf8", newline="\n")
for d in ("tools", "src"): shutil.copytree(ROOT / d, B / d, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
(B / "build").mkdir(exist_ok=True)

edit("tools/scene.py", ("enumerate('WEIHNACHTSDORF')", "enumerate('SILVESTER 2026')"),
     ("'W': (5, 5, 7, 7, 5)}", "'W': (5, 5, 7, 7, 5), 'L': (4, 4, 4, 4, 7), 'V': (5, 5, 5, 5, 2), ' ': (0,) * 5, '2': (6, 1, 2, 4, 7), '0': (7, 5, 5, 5, 7), '6': (3, 4, 7, 5, 7)}"))
edit("tools/art.py", ("'T':\"1f040404040404\"}", "'T':\"1f040404040404\",'P':\"1e11111e101010\",'S':\"0f10100e01011e\",'U':\"1111111111110e\",'J':\"0702020202120c\",\n"
     " '0':\"0e11131519110e\",'1':\"040c040404040e\",'2':\"0e11010204081f\",'3':\"1f02040201110e\",'4':\"02060a121f0202\",'5':\"1f101e0101110e\",'6':\"0608101e11110e\",'7':\"1f010204080808\",'8':\"0e11110e11110e\",'9':\"0e11110f01020c\"}"),
     ('TEXT = "FROHE WEIHNACHTEN"', 'TEXT = "PROST NEUJAHR 2027"'),
     ("enumerate(TEXT) if c != ' ']\n", '''enumerate(TEXT.replace(' ', ''))]
def digit(ch, z=5):
    """Countdown figures."""
    o = np.zeros((7 * z + 4, 5 * z + 4), np.uint8); f = bytes.fromhex(FONT[ch])
    for pas in (0, 1):
        for ry in range(7):
            for rx in range(5):
                if f[ry] >> (4 - rx) & 1:
                    x, y = 2 + rx * z, 2 + ry * z
                    if pas == 0: o[y-2:y+z+2, x-2:x+z+2] = code('d')
                    else: o[y:y+z, x:x+z] = code('y' if ry < 4 else 'O')
    return o
S['digits'] = [digit(c) for c in "0123456789"]
def rocket(r, a, b, tip, k):
    """A big firework: rays of dots with a bright tip that thin out as it grows."""
    n = 2 * r + 3; o = np.zeros((n, n), np.uint8); c = r + 1
    for i in range(20):
        w = 2 * np.pi * i / 20; L = r * (1 if i % 2 else .72)
        for q in np.arange(max(0, L - 11 + k), L + .1, 1.5 if k < 3 else 3):
            x, y = int(round(c + np.cos(w) * q)), int(round(c + np.sin(w) * q)); o[y, x] = code(tip if q > L - 2 else a if q > L - 6 else b)
            if k < 3 and q > L - 3 and x + 1 < n: o[y, x + 1] = code(a)
    return o
for n, q in enumerate((('y', 'O', 'w'), ('r', 'O', 'y'), ('c', 'l', 'w'), ('p', 'r', 'w'), ('g', 'y', 'w'))): S['big%d' % n] = [rocket(r, *q, k) for k, r in enumerate((7, 14, 20, 24, 26))]
'''))
s = (B / "tools" / "music.py").read_text(encoding="utf8"); i = s.index("SONGS = [\n"); j = s.index("SEMI = dict"); ns = {}; exec(s[i:j], ns)
keep = {q[0]: q for q in ns["SONGS"]}
SONGS = [keep["Jingle Bells"], ("Freude, schöner Götterfunken", 138, 4, "D", """
  F#4 F#4 G4 A4 | A4 G4 F#4 E4 | D4 D4 E4 F#4 | F#4:1.5 E4:.5 E4:2 | F#4 F#4 G4 A4 | A4 G4 F#4 E4 | D4 D4 E4 F#4 | E4:1.5 D4:.5 D4:2 |
  E4 E4 F#4 D4 | E4 F#4:.5 G4:.5 F#4 D4 | E4 F#4:.5 G4:.5 F#4 E4 | D4 E4 A3:2 | F#4 F#4 G4 A4 | A4 G4 F#4 E4 | D4 D4 E4 F#4 | E4:1.5 D4:.5 D4:2""",
  "D:4 A7:4 D:4 D:2 A7:2 D:4 A7:4 D:4 A7:2 D:2 A7:2 D:2 A7:2 D:2 A7:2 D:2 D:1 E7:1 A7:2 D:4 A7:4 D:4 A7:2 D:2", 1),
 keep["Deck the Halls"], keep["We Wish You a Merry Christmas"], ("Auld Lang Syne", 112, 4, "F", """
  r:3 C4 | F4:1.5 F4:.5 F4 A4 | G4:1.5 F4:.5 G4 A4 | F4:1.5 F4:.5 A4 C5 | D5:3 D5 | C5:1.5 A4:.5 A4 F4 | G4:1.5 F4:.5 G4 A4 | F4:1.5 D4:.5 D4 C4 | F4:3 D5 |
  C5:1.5 A4:.5 A4 F4 | G4:1.5 F4:.5 G4 D5 | C5:1.5 A4:.5 A4 C5 | D5:3 D5 | C5:1.5 A4:.5 A4 F4 | G4:1.5 F4:.5 G4 A4 | F4:1.5 D4:.5 D4 C4 | F4:4""",
  "F:4 F:4 C7:4 F:4 Bb:4 F:4 C7:4 Bb:2 C7:2 F:4 F:4 C7:4 F:4 Bb:4 F:4 C7:4 Bb:2 C7:2 F:4", 2)]
(B / "tools" / "music.py").write_text(s[:i] + "SONGS = " + repr(SONGS) + "\n" + s[j:], encoding="utf8", newline="\n")

SKY = r'''/* Rockets without end: five big ones in turn, each in its own colour. */
static void sky_show(int t)
{
    static int16_t rx[5], ry[5]; static const uint8_t R[5] = {8, 15, 21, 25, 27}; uint8_t i;
    for (i = 0; i < 5; i++) {
        int u = t - i * 21; if (u < 0) continue; u %= 105;
        if (u == 0) { rx[i] = 34 + ((t / 21 * 97) % 252 + rn(24)) % 252; ry[i] = 30 + rn(24); }
        if (u < 40) put(SP_BIG + i, 0, rx[i] - 2, 134 - (134 - ry[i]) * u / 40);
        else if (u < 88) {
            uint8_t f = u < 44 ? 0 : u < 49 ? 1 : u < 56 ? 2 : u < 68 ? 3 : 4;
            if (u == 40) sfx(I_FIREWORK, 85);
            if (u == 70) { spark(rx[i] - 14, ry[i] + 8); spark(rx[i] + 10, ry[i] + 12); }
            put(SP_BIG + i, f + 1, rx[i] - R[f], ry[i] - R[f] + (u - 40) / 6);
        } else hide(SP_BIG + i);
    }
}
G(g_firework) { if (t < 640) { sky_show(t); return true; } hideN(SP_BIG, 5); return false; }
'''
MID = r'''/* New Year's Eve: everybody comes out, counts down, and at midnight the sky is full of rockets. */
#define MIDNIGHT 720                                         /* pictures from the first step out of the door to the stroke */
#define SHOW 3000
G(g_midnight)
{
    int i, l = lift(), y = 192 - l / 2, m = t - MIDNIGHT, v;
    if (t < 160) put(SP_DOOR, (t >> 4) & 1, 70, 169 - l / 4); else if (t == 160) hide(SP_DOOR);
    if (t < 60) put(SP_G1, walk(t), 68 - t / 2, 178 - l / 2 + t / 4);
    if (t >= 40 && t < 100) put(SP_G2, walk(t), 70 + (t - 40) / 3, 178 - l / 2 + (t - 40) / 4);
    if (t >= 80 && t < 150) xp(V0, vw(t), 69 - (t - 80) / 12, 184 - l / 2 + (t - 80) * 22 / 70);
    if (weather == CLEAR) wtime = 1800; else if (weather != PARTING) { weather = PARTING; wtime = 900; }      /* clear skies for the rockets */
    if (m < 0) {
        if (t >= 100) { int h = m % 60 + 60; put(SP_G1, 1, 38, y + 1 - (h < 20 ? hop(h, 20, 6) : 0)); put(SP_G2, 1, 90, y + 1 - (h < 20 ? hop(h, 20, 6) : 0)); if (t >= 150) xp(V0, XF_VAL, 63, 206 - l / 2 - (h < 20 ? hop(h, 20, 5) : 0)); }
        if (m >= -600) {                                     /* ten, nine, eight ... */
            int u = (m + 600) % 60, d = 10 - (m + 600) / 60, dy = 40 - (u < 10 ? (10 - u) * 4 : 0);
            if (m == -600) { uint8_t c; music_on = 0; for (c = 1; c < 12; c++) V(23, 0, 0x85, c, 2, 0); }
            if (u == 0) { note(3, 120, d > 3 ? 392 : 523, 900); note(4, 70, d > 3 ? 784 : 1047, 700); }
            if (u < 52) { if (d == 10) { put(SP_DIG, 1, 130, dy); put(SP_DIG2, 0, 162, dy); } else put(SP_DIG, (uint8_t)d, 146, dy); } else { hide(SP_DIG); hide(SP_DIG2); }
        }
        return true;
    }
    if (m == 0) { hide(SP_DIG); hide(SP_DIG2); music_on = 1; song = 4; mpos = 0; mt = -20; sfx(I_MAGIC, 120); owl_mood = 120; }
    if (m < SHOW) {
        sky_show(m); if (m % 100 == 0) party = 200; if (m % 24 == 0) windows((uint8_t)(1 + rn(6)));
        if (m % 400 == 200) hat_up = 100;
        put(SP_G1, 1, 38, y + 1 - hop(m % 24, 24, 9)); put(SP_G2, 1, 90, y + 1 - hop((m + 12) % 24, 24, 9));
        xp(V0, (uint8_t)(XF_VAL + (m / 40 & 1 ? 3 : 4)), 63, 206 - l / 2 - hop(m % 30, 30, 7));
    } else if (m == SHOW) hideN(SP_BIG, 5);
    if (m >= 40) for (i = 0; i < 16; i++) {                  /* the greeting tumbles in letter by letter */
        int tx = i < 5 ? 120 + i * 16 : 67 + (i - 5) * 16 + (i > 11 ? 10 : 0), ty = (i < 5 ? 70 : 96) + sn(m / 3 + i * 5, 4);
        if (m > 180 && m < SHOW - 140 && ((m >> 1) + i) & 1) continue;
        v = m - 40 - i * 6;
        if (v < 0) hide(SP_LET + i); else if (v < 30) put(SP_LET + i, 0, tx, ty - (30 - v) * 3); else { v = m - (SHOW - 130) - i * 5; put(SP_LET + i, 0, tx, v > 0 ? ty - v * 3 : ty); }
    }
    v = m - SHOW;
    if (v >= 0 && v < 100) { put(SP_DOOR, (v >> 4) & 1, 70, 169 - l / 4); y = y + 1 - v * (y - 177 + l / 2) / 100; put(SP_G1, walk(v), 38 + v * 32 / 100, y); put(SP_G2, walk(v), 90 - v * 20 / 100, y); xp(V0, vw(v), 63 + v * 6 / 100, 206 - l / 2 - v * 22 / 100); }
    if (v < 100) return true;
    hide(SP_DOOR); hide(SP_G1); hide(SP_G2); hideN(V0, 5); hideN(SP_LET, 16); windows(0);
    return false;
}
/* what a gimmick occupies;'''
edit("src/main.c", ("/* what a gimmick occupies;", MID), ("SP_FL = SP_LET + 16,", "SP_DIG = SP_LET + 16, SP_DIG2, SP_FL,"),
     ("    for (i = 0; i < 3; i++) sprite(SP_DEER + i, ART(DEER, 4));", "    sprite(SP_DIG, ART(DIGITS, 10)); sprite(SP_DIG2, ART(DIGITS, 10));\n    for (i = 0; i < 3; i++) sprite(SP_DEER + i, ART(DEER, 4));"),
     ("- (i < 5 ? 10 : 0); if (lx", "- (i < 5 ? 20 : i < 12 ? 10 : 0); if (lx"),
     ("{g_firework, 'o', 0, 6000}", "{g_firework, 'o', 32768U, 700}"), ("{g_eve, '1', 4 | 1 | 2 | 32 | 64 | 16 | 512 | 8192, 30000}", "{g_midnight, '1', 32768U | 1024 | 4 | 1 | 2 | 32 | 64 | 16 | 512 | 8192, 30000}"),
     ("    if (eve < 3 && prog >= EVE_AT[eve]) { eve_due = 1; eve++; }\n", "    { static uint32_t left = 0; if (!left) left = quick ? 60UL * 130 : 60UL * 1200; if (left > (uint32_t)dt) left -= dt; else { left = 0; eve_due = 1; } }   /* key 1 calls midnight, too */\n"),
     ("static uint8_t goto_prog;", "static uint8_t goto_prog = 90;"),
     ("        if (runs_ >= SNOW_RUNS - 2 || step_ >= 72) hold += (uint16_t)dt;", "        /* the village stays snowed in */"),
     ("Es weihnachtet sehr ...", "Gleich ist Mitternacht"),
     ("Frohe Weihnachten! Bilder", "Prost Neujahr! Bilder"))
edit("src/main.c", ("SP_TRAIN = SP_BURST + 3,", "SP_BIG = SP_BURST + 3, SP_TRAIN = SP_BIG + 5,"),
     ("    sprite(SP_DIG, ART(DIGITS, 10));", "    for (i = 0; i < 5; i++) { uint8_t k; sprite(SP_BIG + i, ART(ROCKET, 1)); for (k = 0; k < 5; k++) { V(23, 27, 0x26); w2(B_ART + A_BIG0 + i * 5 + k); } }\n    sprite(SP_DIG, ART(DIGITS, 10));"))
p = B / "src" / "main.c"; s = p.read_text(encoding="utf8"); i = s.index("G(g_firework)\n{"); j = s.index("G(g_hoot)"); p.write_text(s[:i] + SKY + s[j:], encoding="utf8", newline="\n")
if __name__ == "__main__":
    a = ["--no-snow"] if "--no-snow" in sys.argv else []; subprocess.run([sys.executable, "-B", "tools/pack.py", *a], cwd=B, check=True)
    if "--log" in sys.argv:                                  # the recording wants to know what is going on
        subprocess.run([sys.executable, "-B", str(ROOT / "tools" / "log_patch.py"), str(B / "src" / "main.c")], check=True)
    (B / "sd").mkdir(exist_ok=True); [shutil.copy2(f, B / "sd") for f in (B / "build" / "sd").iterdir()]
    shutil.copy2(ROOT / "Makefile", B); sys.path.insert(0, str(ROOT.parent / "lords-of-chaos-agon" / "tools")); import agon_env
    r = agon_env.run_linux(["make"], cwd=B, check=False, stdin=subprocess.DEVNULL)
    if r.returncode: sys.exit(1)
    shutil.copy2(B / "bin" / "xmas.bin", B / "sd"); print({f.name: f.stat().st_size for f in (B / "sd").iterdir()})
