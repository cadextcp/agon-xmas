"""Public domain carols, arranged by rule from melody + chords, plus the
sampled instruments and sound effects. Also renders a WAV preview."""
import re, sys, wave
import numpy as np
SR = 16384
# "D4:1.5" = pitch and beats, "r:1" = rest; "|" is ignored. Chords: "G:4".
SONGS = [
 ("Jingle Bells", 184, 4, "G", """
  D4 B4 A4 G4 | D4:3 D4:.5 D4:.5 | D4 B4 A4 G4 | E4:4 | E4 C5 B4 A4 | F#4:4 | D5 D5 C5 A4 | B4:4 |
  D4 B4 A4 G4 | D4:4 | D4 B4 A4 G4 | E4:3 E4 | E4 C5 B4 A4 | D5 D5 D5 D5 | E5 D5 C5 A4 | G4:2 D5:2 |
  B4 B4 B4:2 | B4 B4 B4:2 | B4 D5 G4:1.5 A4:.5 | B4:4 | C5 C5 C5:1.5 C5:.5 | C5 B4 B4 B4:.5 B4:.5 | B4 A4 A4 B4 | A4:2 D5:2 |
  B4 B4 B4:2 | B4 B4 B4:2 | B4 D5 G4:1.5 A4:.5 | B4:4 | C5 C5 C5:1.5 C5:.5 | C5 B4 B4 B4:.5 B4:.5 | D5 D5 C5 A4 | G4:4""",
  "G:4 G:4 G:4 C:4 C:4 D:4 D7:4 G:4 G:4 G:4 G:4 C:4 C:4 D:4 D7:4 G:4 G:4 G:4 G:4 G:4 C:4 G:4 A7:4 D:4 G:4 G:4 G:4 G:4 C:4 G:4 D7:4 G:4", 1),
 ("Stille Nacht", 132, 6, "C", """
  G4:1.5 A4:.5 G4 E4:3 | G4:1.5 A4:.5 G4 E4:3 | D5:2 D5 B4:3 | C5:2 C5 G4:3 | A4:2 A4 C5:1.5 B4:.5 A4 | G4:1.5 A4:.5 G4 E4:3 |
  A4:2 A4 C5:1.5 B4:.5 A4 | G4:1.5 A4:.5 G4 E4:3 | D5:2 D5 F5:1.5 D5:.5 B4 | C5:3 E5:3 | C5:1.5 G4:.5 E4 G4:1.5 F4:.5 D4 | C4:6""",
  "C:6 C:6 G7:6 C:6 F:6 C:6 F:6 C:6 G7:6 C:6 C:3 G7:3 C:6", 2),
 ("O Tannenbaum", 112, 3, "F", """
  r:2 C4 | F4:.75 F4:.25 F4:1.5 G4:.5 | A4:.75 A4:.25 A4:1.5 A4:.5 | G4:.5 A4:.5 Bb4 E4 | G4 F4 C4 |
  F4:.75 F4:.25 F4:1.5 G4:.5 | A4:.75 A4:.25 A4:1.5 A4:.5 | G4:.5 A4:.5 Bb4 E4 | G4 F4 r:.5 C5:.5 |
  C5:.5 A4:.5 D5:1.5 C5:.5 | C5:.5 Bb4:.5 Bb4:1.5 Bb4:.5 | Bb4:.5 G4:.5 C5:1.5 Bb4:.5 | Bb4:.5 A4:.5 A4 C4 |
  F4:.75 F4:.25 F4:1.5 G4:.5 | A4:.75 A4:.25 A4:1.5 A4:.5 | G4:.5 A4:.5 Bb4 E4 | G4 F4:2""",
  "F:3 F:3 F:3 C7:3 F:3 F:3 F:3 C7:3 F:3 F:3 Gm:3 C7:3 F:3 F:3 F:3 C7:3 F:3", 2),
 ("Morgen kommt der Weihnachtsmann", 152, 4, "C", """
  C5 C5 G5 G5 | A5 A5 G5:2 | F5 F5 E5 E5 | D5 D5 C5:2 | G5 G5 F5 F5 | E5 E5 D5:2 | G5 G5 F5 F5 | E5 E5 D5:2 |
  C5 C5 G5 G5 | A5 A5 G5:2 | F5 F5 E5 E5 | D5 D5 C5:2""",
  "C:4 F:2 C:2 F:2 C:2 G7:2 C:2 C:2 F:2 C:2 G:2 C:2 F:2 C:2 G:2 C:4 F:2 C:2 F:2 C:2 G7:2 C:2", 1),
 ("We Wish You a Merry Christmas", 168, 3, "G", """
  r:2 D4 | G4 G4:.5 A4:.5 G4:.5 F#4:.5 | E4 E4 E4 | A4 A4:.5 B4:.5 A4:.5 G4:.5 | F#4 D4 D4 | B4 B4:.5 C5:.5 B4:.5 A4:.5 | G4 E4 D4:.5 D4:.5 |
  E4 A4 F#4 | G4:2 D4 | G4 G4 G4 | F#4:2 F#4 | G4 F#4 E4 | D4:2 A4 | B4 A4 G4 | D5 D4 D4:.5 D4:.5 | E4 A4 F#4 | G4:3""",
  "G:3 G:3 C:3 A7:3 D:3 B7:3 Em:3 C:1 D7:2 G:3 G:3 D:3 A7:3 D:3 G:3 D:3 C:1 D7:2 G:3", 1),
 ("Ihr Kinderlein kommet", 108, 2, "C", """
  r:1.5 G4:.5 | G4 E4:.5 G4:.5 | G4 E4:.5 G4:.5 | F4 D4:.5 F4:.5 | E4:1.5 G4:.5 | G4 E4:.5 G4:.5 | G4 E4:.5 G4:.5 | F4 D4:.5 F4:.5 | E4:1.5 E4:.5 |
  D4 D4:.5 D4:.5 | F4 F4:.5 F4:.5 | E4 E4:.5 E4:.5 | A4:1.5 A4:.5 | G4 G4:.5 G4:.5 | C5 G4:.5 E4:.5 | G4 F4:.5 D4:.5 | C4:2""",
  "C:2 C:2 C:2 G7:2 C:2 C:2 C:2 G7:2 C:2 G7:2 G7:2 C:2 F:2 C:2 C:2 G7:2 C:2", 2),
 ("Deck the Halls", 176, 4, "F", """
  C5:1.5 Bb4:.5 A4 G4 | F4 G4 A4 F4 | G4:.5 A4:.5 Bb4:.5 G4:.5 A4:1.5 G4:.5 | F4 E4 F4:2 | C5:1.5 Bb4:.5 A4 G4 | F4 G4 A4 F4 | G4:.5 A4:.5 Bb4:.5 G4:.5 A4:1.5 G4:.5 | F4 E4 F4:2 |
  G4:1.5 A4:.5 Bb4 G4 | A4:1.5 Bb4:.5 C5 G4 | A4:.5 B4:.5 C5 D5:.5 E5:.5 F5 | E5 D5 C5:2 | C5:1.5 Bb4:.5 A4 G4 | F4 G4 A4 F4 | D5:.5 D5:.5 D5:.5 D5:.5 C5:1.5 Bb4:.5 | A4 G4 F4:2""",
  "F:4 F:4 C7:2 F:2 C7:2 F:2 F:4 F:4 C7:2 F:2 C7:2 F:2 C7:4 F:4 F:2 Dm:2 G7:2 C:2 F:4 F:4 Bb:2 F:2 C7:2 F:2", 1),
 ("Joy to the World", 100, 2, "D", """
  D5 C#5:.75 B4:.25 | A4:1.5 G4:.5 | F#4 E4 | D4:1.5 A4:.5 | B4:1.5 B4:.5 | C#5:1.5 C#5:.5 | D5:1.5 D5:.5 | D5:.5 C#5:.5 B4:.5 A4:.5 | A4:.75 G4:.25 F#4:.5 D5:.5 |
  D5:.5 C#5:.5 B4:.5 A4:.5 | A4:.75 G4:.25 F#4:.5 F#4:.5 | F#4:.5 F#4:.5 F#4:.5 F#4:.25 G4:.25 | A4:1.5 G4:.25 F#4:.25 | E4:.5 E4:.5 E4:.5 E4:.25 F#4:.25 | G4:1.5 F#4:.25 E4:.25 |
  D4:.5 D5 B4:.5 | A4:.75 G4:.25 F#4:.5 G4:.5 | F#4 E4 | D4:2""",
  "D:2 D:1.5 G:.5 D:1 A7:1 D:2 G:2 A7:2 D:2 D:2 D:2 D:2 D:2 D:2 D:2 A7:2 A7:2 D:.5 G:1.5 D:2 A7:2 D:2", 1)]
SEMI = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def midi(n):
    m = re.fullmatch(r"([A-G])([#b]?)(\d)", n); return 12 * (int(m[3]) + 1) + SEMI[m[1]] + {'#': 1, 'b': -1, '': 0}[m[2]]
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def chord(c):
    m = re.fullmatch(r"([A-G])([#b]?)(m?)(7?)", c); r = (SEMI[m[1]] + {'#': 1, 'b': -1, '': 0}[m[2]]) % 12
    return r, [r, r + (3 if m[3] else 4), r + 7] + ([r + 10] if m[4] else [])
# VDP channels. Bells and harp are samples, the bass is a plain triangle wave.
CH = dict(mel=(3, 4, 5), sec=(6, 7), harp=(8, 9, 10), bass=(1, 2), jing=(11,))
def arrange(song):
    name, bpm, bar, key, mel, ch, step = song; ev = []; tk = 3600 / bpm      # ticks (1/60 s) per beat
    notes, t = [], 0.0
    for tok in mel.replace("|", " ").split():
        n, _, d = tok.partition(":"); d = float(d or 1)
        if n != "r": notes.append((t, midi(n), d))
        t += d
    total = t; chords, t = [], 0.0
    for tok in ch.split():
        n, d = tok.split(":"); chords.append((t, float(d), *chord(n))); t += float(d)
    assert abs(total - t) < 1e-6, (name, total, t)
    def at(b): return next(c for c in reversed(chords) if c[0] <= b + 1e-6)
    for rep in range(2):
        o = rep * total
        for b, m, d in notes:
            ev.append((o + b, "mel", m + (12 if m < 72 else 0), min(d * 1.6, 3) * tk, 105 if (b % bar) < .01 else 92))
            if rep and d >= .5:                         # second voice below
                tones = [q for q in range(m - 9, m - 2) if q % 12 in [x % 12 for x in at(b)[3]]]
                if tones: ev.append((o + b, "sec", max(tones) + 12, d * 1.3 * tk, 58))
        b = 0.0
        while b < total - .01:
            c = at(b); k = int(round(b / .5)); root = 36 + c[2] + (0 if c[2] >= 4 else 12)
            on = b - c[0]
            strong = on < .01 or (b % bar) < .01 or (bar == 4 and b % 2 < .01)
            if strong: ev.append((o + b, "bass", root + (7 if (bar == 4 and b % 4 >= 2 and on > .01) else 0), .9 * tk * (2 if step == 2 else 1), 88))
            if step == 2 or b % 1 > .4 or bar == 3 and b % 3 >= 1 and b % 1 < .01:
                tones = sorted(60 + (x - 60) % 12 for x in c[3]); seq = tones + [tones[0] + 12]
                pat = seq[k % len(seq)]
                ev.append((o + b, "harp", pat, 1.6 * tk, 50 if step == 2 else 56))
            if step == 1 and b % 1 < .01: ev.append((o + b, "jing", 60, 14, 46 if b % 2 < .01 else 30))
            b += .5
    out, last = [], {}
    for b, part, m, d, v in sorted(ev, key=lambda e: e[0]):
        tick = round(b * tk); ch = min(CH[part], key=lambda c: last.get(c, -1)); f = hz(m)
        # the VDP drops notes on a busy channel: cut the older one short
        for q in reversed(out):
            if q[1] == ch: q[4] = min(q[4], max(40, int((tick - q[0]) * 1000 / 60) - 175)); break
        out.append([tick, ch, v, round(f), int(d * 1000 / 60)]); last[ch] = tick
    return name, out, round(total * 2 * tk) + 70

def env(n, a=.004): e = np.ones(n); k = int(a * SR); e[:k] = np.linspace(0, 1, k); k = int(.02 * SR); e[-k:] *= np.linspace(1, 0, k); return e
def norm(x, p=1.0): return np.clip(np.round(x / np.abs(x).max() * 126 * p), -127, 127).astype(np.int8)
def instruments():
    rng = np.random.default_rng(2); t = lambda s: np.arange(int(s * SR)) / SR; tau = 2 * np.pi; out = {}
    x = t(1.5); f = 1046.5                                      # celesta / music box
    out["bell"] = (norm(sum(a * np.sin(tau * f * r * x) * np.exp(-x * d) for r, a, d in ((1, 1, 3.0), (2, .35, 5), (3.01, .28, 8), (5.4, .16, 16), (.5, .12, 3))) * env(len(x), .002)), 1047)
    x = t(1.1); n = SR // 262; b = rng.random(n) * 2 - 1; b = (b + np.roll(b, 1) + np.roll(b, 2)) / 3; y = np.zeros(len(x)) # plucked harp
    for i in range(len(x)): y[i] = b[i % n]; b[i % n] = .4985 * (b[i % n] + b[(i + 1) % n])
    out["harp"] = (norm(y * env(len(x))), round(SR / (n + .5)))
    x = t(.2); w = rng.random(len(x)) * 2 - 1; y = sum(np.sin(tau * f * x + k) for k, f in enumerate((4100, 5230, 6170, 7040))) * .5 + w * .5
    out["jing"] = (norm(y * np.exp(-x * 22) * env(len(x), .001)), 0)
    def lp(s, a):
        o = np.zeros(len(s)); v = 0
        for i, q in enumerate(s): v += a * (q - v); o[i] = v
        return o
    x = t(.55); y = np.sin(tau * np.cumsum(390 + 25 * np.sin(tau * 5 * x) - 60 * x) / SR) * (np.where(x < .16, 1, 0) + np.where(x > .22, 1.1, 0)); out["hoot"] = (norm(lp(y, .35) * env(len(x), .03)), 0)
    x = t(1.0); y = sum(np.sin(tau * f * x) + .3 * np.sin(tau * 2 * f * x) for f in (466, 554, 698)) + .5 * (rng.random(len(x)) - .5); out["whistle"] = (norm(y * env(len(x), .06) * np.where((x > .28) & (x < .36), .05, 1)), 0)
    x = t(.28); out["pop"] = (norm(np.sin(tau * np.cumsum(260 + 1500 * x * x * 12) / SR) * np.exp(-x * 9) * env(len(x))), 0)
    x = t(.32); out["crunch"] = (norm(lp(rng.random(len(x)) - .5, .25) * np.exp(-x * 14) * (1 + (rng.random(len(x)) > .97) * 5)), 0)
    x = t(.45); out["boing"] = (norm(np.sin(tau * np.cumsum(240 + 180 * np.abs(np.sin(tau * 4.5 * x)) * np.exp(-3 * x)) / SR) * np.exp(-x * 5) * env(len(x))), 0)
    x = t(.9); y = np.zeros(len(x))
    for k, f in enumerate((1568, 1976, 2349, 2637, 3136, 3951)):
        s = int(k * .07 * SR); u = x[:len(x) - s]; y[s:] += np.sin(tau * f * u) * np.exp(-u * 8)
    out["magic"] = (norm(y * env(len(x))), 0)
    x = t(.9); out["ufo"] = (norm(np.sin(tau * np.cumsum(500 + 160 * np.sin(tau * 7 * x)) / SR) * env(len(x), .1)), 0)
    x = t(.6); out["whoosh"] = (norm(lp(rng.random(len(x)) - .5, .12) * np.sin(np.pi * x / .6) ** 2), 0)
    x = t(.7); out["firework"] = (norm(lp(rng.random(len(x)) - .5, .3) * np.exp(-x * 6)), 0)
    y = []                                                       # ho ho ho
    for k, f0 in enumerate((118, 112, 100)):
        x = t(.3 if k < 2 else .42); ph = np.cumsum(f0 * (1.12 - .35 * x)) / SR % 1; src = (1 - 2 * ph) + .25 * (rng.random(len(x)) - .5) * np.where(x < .07, 6, .4)
        o = np.zeros(len(x))
        for fr, bw, g in ((470, 80, 1), (820, 100, .7), (2400, 180, .12)):
            r = np.exp(-np.pi * bw / SR); a1 = 2 * r * np.cos(tau * fr / SR); p = q = 0
            for i, s in enumerate(src): v = s * (1 - r) + a1 * p - r * r * q; q = p; p = v; o[i] += g * v
        y.append(o * np.minimum(1, x / .06) * np.minimum(1, (x[-1] - x) / .1))
    out["hoho"] = (norm(np.concatenate(y)), 0)
    return out

def preview(path, songs, ins):
    n = sum(s[2] for s in songs) * SR // 60 + SR * 2; mix = np.zeros(n); base = 0; tau = 2 * np.pi
    for _, ev, ln in songs:
        for tick, ch, v, f, ms in ev:
            s = base + tick * SR // 60; m = int((ms + 60) * SR / 1000)
            if ch in CH["bass"]: x = np.arange(m) / SR; y = (2 * np.abs(2 * (f * x % 1) - 1) - 1) * np.exp(-x * 2.5)
            else:
                d, bf = ins["harp" if ch in CH["harp"] else "jing" if ch in CH["jing"] else "bell"]
                p = np.arange(m) * (f / bf if bf else 1); p = p[p < len(d) - 1]; y = np.interp(p, np.arange(len(d)), d) / 127
            y = y[:n - s]; mix[s:s + len(y)] += y * v / 127
        base += ln * SR // 60
    print("peak", np.abs(mix).max()); mix = mix / np.abs(mix).max()
    with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32000).astype("<i2").tobytes())

if __name__ == "__main__":
    songs = [arrange(s) for s in SONGS]; ins = instruments()
    for n, e, l in songs: print(f"{n:34} {len(e):4} notes {l/60:5.1f} s")
    print(sum(len(d) for d, _ in ins.values()), "sample bytes"); preview("build/preview.wav", songs, ins)
