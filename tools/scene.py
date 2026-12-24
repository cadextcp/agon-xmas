"""The winter landscape, rendered at any snow amount s in 0..1.

Geometry never depends on s, so the difference between two amounts is just
the pixels that have to turn white in between.
"""
import numpy as np
from pix import Canvas, smooth_noise, noise2
W, H = 320, 240
MOON = (232, 36, 17)
TREE = (196, 192)             # foot of the Christmas tree
R = np.random.default_rng
_c = R(5)
N1 = noise2(W, H, 18, _c) * .42 + noise2(W, H, 5, _c) * .2 + _c.random((H, W)) * .38
N1 = (N1 - N1.min()) / (N1.max() - N1.min())
RIDGE = 92 - 34 * smooth_noise(W, 46, R(11)) - 14 * smooth_noise(W, 15, R(12)) - 4 * smooth_noise(W, 5, R(13)) + 26
FACET = noise2(W, H, 9, R(14))
HILL = 122 - 9 * np.sin(np.arange(W) / 47 + 1.2) - 4 * np.sin(np.arange(W) / 19)
HILL2 = 140 - 6 * np.sin(np.arange(W) / 60 + 3.6)
GROUND = 166 + 3 * np.sin(np.arange(W) / 40.0 + .6)
RAIL_Y = 131
MRAIL_Y, MT0, MT1 = 109, 214, 256   # mountain railway and its tunnel

def mix(a, b, t): return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t

def fir(c, cx, base, h, w, seed, s, lit=1.0, green=(0.25, 1.15, 0.95), dark=(0, 0.45, 0.6)):
    r = R(seed); n = max(3, int(h / 9)); th = (h - 4) / (n * .62 + .38)
    for y in range(base - 5, base + 1):
        for x in range(cx - max(1, w // 16), cx + max(1, w // 16) + 1): c.put(x, y, (1, .4, 0) if x > cx else (.6, 0, 0))
    for i in range(n):                                   # bottom tier first
        top = base - 4 - th - i * th * .62
        hw = w / 2 * (1 - i / n) * (0.92 + .16 * r.random()) + 1.5
        jag = r.random(200) * 2.6; drop = r.random(200); sj = r.random(200)
        for k in range(int(th) + 2):
            v = k / th; y = int(top + k); half = hw * min(1, v) ** .85 + .4
            for x in range(int(cx - half - 1), int(cx + half + 2)):
                e = abs(x + .5 - cx)
                if e > half - jag[(x * 3 + k) % 200] * .5 * v: continue
                if v > .86 and drop[x % 200] < (v - .8) * 3.2: continue   # ragged hem
                side = (x - cx) / (half + .01)
                col = mix(dark, green, np.clip(.45 + .55 * side, 0, 1) * lit)
                if v > .78: col = np.array(dark) * .6
                if drop[(x * 7 + k * 13) % 200] < .12: col = col * .55
                # snow lies on the exposed upper part of every tier, thicker outside
                line = .36 + s * 1.05 * (.45 + .4 * sj[(x // 2) % 200] + .25 * abs(side))
                if s > 0 and v < line * min(1, s * 3) and v < .84 and sj[(x * 5 + k * 3) % 200] < s * 1.9:
                    col = mix((1.1, 1.6, 2.6), (3, 3, 3), np.clip(.55 + .5 * side, 0, 1) * (.6 + .4 * lit))
                c.put(x, y, col)
    for k in range(int(s * 4)): c.put(cx, base - h - k + 2, (3, 3, 3))

def cabin(c, s):
    x0, x1, yb, yt = 48, 98, 187, 163
    for y in range(yt, yb + 1):
        for x in range(x0, x1 + 1):
            k = (y - yt) % 4
            col = {0: (2, 1, .3), 1: (2, 1, 0), 2: (1.4, .7, 0), 3: (.7, .2, 0)}[k]
            if x in (x0, x0 + 1, x1, x1 - 1) and k in (0, 1): col = (2.7, 1.8, .8)
            c.put(x, y, col)
    for wx in (56, 82):                                    # windows
        c.rect(wx - 1, 168, wx + 9, 178, (1, 0, 0)); c.rect(wx, 169, wx + 8, 177, (3, 2.6, .8))
        c.rect(wx + 4, 169, wx + 4, 177, (1, 0, 0)); c.rect(wx, 173, wx + 8, 173, (1, 0, 0))
        for k in range(int(s * 2.9)): c.rect(wx - 1, 178 - k, wx + 9, 178 - k, (3, 3, 3))
    c.rect(69, 168, 78, yb, (1, 0, 0)); c.rect(70, 169, 77, yb, (2, .3, 0)); c.put(76, 179, (3, 3, 0))
    for a in range(24):                                    # wreath on the door
        t = a / 24 * 6.283; c.put(73.7 + 2.6 * np.cos(t), 173.5 + 2.6 * np.sin(t), (0, 2, 0) if a % 5 else (3, 0, 0))
    c.rect(84, 134, 91, 152, (1.2, .6, .6)); c.rect(83, 133, 92, 135, (2, 1, 1))
    for y in range(136, 152, 3): c.rect(84, y, 91, y, (.7, .2, .3))
    for k in range(int(s * 4.5)): c.rect(83 + (k > 2), 132 - k, 92 - (k > 2), 132 - k, (3, 3, 3))
    rj = R(3).random(80)
    for y in range(143, 166):                              # roof
        f = (y - 143) / 22; a, b = int(62 - 20 * f), int(84 + 20 * f)
        for x in range(a, b + 1):
            col = (1, .3, .3) if (x + (y // 3) * 4) % 8 and y % 3 else (.5, 0, .2)
            if (y - 143) < s * 30 * (.75 + .4 * rj[x % 80]): col = mix((2, 2.4, 3), (3, 3, 3), min(1, .4 + (x - a) / (b - a)))
            c.put(x, y, col)
    cap = s * 5.5
    for x in range(61, 86):                                # soft snow cushion on the ridge
        for k in range(int(cap * min(1, .35 + min(x - 60, 86 - x) / 5))): c.put(x, 142 - k, (3, 3, 3))
    for x in range(43, 104):                               # eaves and icicles
        for k in range(int(s * 2.5)): c.put(x, 166 + k, (2.4, 2.8, 3))
        if x % 5 == 1:
            for k in range(int(s * 9 * rj[x % 80])): c.put(x, 167 + k, (1.8, 2.7, 3))

def deep(s): return max(0.0, (s - .2) / .8)          # how far the snow blanket has risen

def snow_tone(x, y):
    f = max(0, (y - 166) / 74)
    drift = .5 + .5 * np.sin(x / 26.0 + y / 9.0 + 2 * np.sin(y / 17.0))
    return mix((1.75, 2.2, 3), (2.95, 3, 3), drift * .75 + .25 * f)

BUMP = smooth_noise(W + 160, 7, R(41)) * .5 + smooth_noise(W + 160, 3, R(42)) * .2 + .45
SPECK = R(43).random((H + 20, W))
def bury(c, x0, x1, base, h, s, foot=6):
    """Snow blanket climbing up an object that stands on `base`."""
    for x in range(x0 - foot, x1 + foot + 1):
        side = min(1, (min(x - (x0 - foot), (x1 + foot) - x) + .5) / foot)
        top = h * deep(s) * BUMP[x + 40] * side ** .6
        n = int(top + BUMP[(x * 37) % 390] * .8) if top > .15 else 0
        for k in range(n):
            if SPECK[base - k, x % W] > top / 2.6 - k * .12: continue      # starts as loose specks, not as a line
            c.put(x, base - k, (3, 3, 3) if k >= n - 2 and top > 2 else mix(snow_tone(x, base), (1.5, 2, 3), .35 * (1 - k / max(top, 1))))

def pond_mask():
    y, x = np.mgrid[0:H, 0:W]
    return ((x - 243) / 47.0) ** 2 + ((y - 214) / 12.5) ** 2 + .1 * np.sin(x / 7.0)

def portal(c, x, y0, h, s):
    """Tunnel mouth whose track runs at y0; the dark hole is about h high."""
    w = h // 2
    for y in range(y0 - h - 1, y0 + 1):
        for i in range(-w - 1, w + 2):
            top = y0 - h + abs(i) ** 2 * .16
            if y > top: c.put(x + i, y, (0, 0, .3) if abs(i) <= w and y > top + 1 else (1.7, 1.3, 1.6))
            elif y > top - 1.5 and s > .3: c.put(x + i, y, (3, 3, 3))

def path_x(y): return 74 + (y - 187) * .9 + 10 * (np.sin(y / 11.0) - np.sin(17.0))
def path_w(y): return 4 + (y - 185) * .16
PATCH = (56, 170, 104, 70)                     # the path a gnome keeps shovelling free

STALL_LIGHTS = [(110 + i * 5, 168 + (1 if i % 3 == 1 else 0)) for i in range(8)]
def stall(c, s):
    """The mulled wine stall."""
    x0, x1 = 107, 147
    for y in range(166, 180):                               # warm inside
        for x in range(x0 + 2, x1 - 1): c.put(x, y, mix((3, 2.2, .5), (2, .8, .1), abs(x - 127) / 26 + (y - 166) / 40))
    for x in range(x0 + 4, x1 - 3, 1):                      # shelf with mugs
        c.put(x, 171, (1.2, .5, 0))
        if x % 5 < 2 and not 120 < x < 134: c.put(x, 170, (3, .3, .2)); c.put(x, 169, (3, .3, .2))
    c.rect(x0, 160, x0 + 1, 190, (1.5, .8, .1)); c.rect(x1 - 1, 160, x1, 190, (1.2, .5, 0))
    for y in range(180, 191):                               # counter
        for x in range(x0 + 2, x1 - 1): c.put(x, y, (2, 1, .1) if (x - x0) % 5 else (1.1, .4, 0))
    c.rect(x0 - 2, 179, x1 + 2, 180, (3, 2, .8))
    c.rect(112, 174, 119, 178, (1, 1, 1.2)); c.rect(111, 173, 120, 173, (2, 2, 2)); c.rect(113, 175, 114, 176, (2, 2, 2.4))   # kettle
    for x in (137, 141): c.rect(x, 176, x + 2, 178, (3, .2, .2)); c.put(x + 3, 177, (3, .2, .2)); c.rect(x, 176, x + 2, 176, (3, 2, 2))
    for y in range(157, 167):                               # striped awning
        k = (y - 157) // 2
        for x in range(x0 - k + 1, x1 + k):
            st = ((x - 127) // 5) % 2
            if y == 166 and (x - 127) % 5 in (0, 4): continue
            c.put(x, y, ((3, .2, .2) if st else (3, 2.8, 2.6)) if y < 165 else ((2, 0, 0) if st else (2.2, 2, 2.1)))
    rr = R(8).random(80)
    for x in range(x0 - 3, x1 + 4):
        for q in range(int(s * 6.5 * (.6 + .5 * rr[x - 100]))): c.put(x, 157 + q - (3 if abs(x - 127) < 19 else 0), (3, 3, 3)) if q < 8 else None
    c.rect(109, 148, 145, 156, (1.6, .7, 0)); c.rect(110, 149, 144, 155, (2.2, 1.2, .3))            # name board
    F = {'G': (3, 4, 5, 5, 3), 'L': (4, 4, 4, 4, 7), 'U': (0, 5, 5, 5, 7), 'H': (5, 5, 7, 5, 5), 'W': (5, 5, 7, 7, 5), 'E': (7, 4, 6, 4, 7), 'I': (7, 2, 2, 2, 7), 'N': (5, 7, 7, 7, 5)}
    for i, ch in enumerate("GLUHWEIN"):
        for ry, bits in enumerate(F[ch] if ch != 'U' else (5, 0, 5, 5, 7)):
            for rx in range(3):
                if bits >> (2 - rx) & 1: c.put(112 + i * 4 + rx, 150 + ry, (3, 3, 1.6))
    for k in range(int(s * 4)): c.rect(109 + (k > 1), 147 - k, 145 - (k > 1), 147 - k, (3, 3, 3))
def background(s, clear=False):
    """Landscape with the four big firs in it; their sprites only appear when somebody walks behind them."""
    b = _ground(s, clear)
    for i in range(len(OCCLUDERS)):
        x, y, w, h = OCC_BOX[i]; o = occluder(i, s); v = b[y:y+h, x:x+w]; v[o > 0] = o[o > 0]
    return b
def _ground(s, clear=False):
    c = Canvas(W, H); c.a[:] = True
    stops = [(0, (0, 0, .55)), (45, (0, .1, 1.15)), (85, (.55, .45, 1.75)), (118, (1.5, .95, 2.05)), (240, (1.5, 1, 2))]
    for (y0, a), (y1, b) in zip(stops, stops[1:]):
        for y in range(y0, min(y1, H)): c.rgb[y] = mix(a, b, (y - y0) / (y1 - y0))
    r = R(1)
    for _ in range(95):
        x, y = int(r.integers(W)), int(r.integers(88)); v = r.random()
        c.put(x, y, (3, 3, 3) if v > .8 else (2, 2, 3) if v > .45 else (1, 1, 2))
    mx, my, mr = MOON
    yy, xx = np.mgrid[0:H, 0:W]; d = np.hypot(xx - mx, yy - my)
    c.rgb += (np.clip(1 - (d - mr) / 34, 0, 1) ** 2)[..., None] * np.array([.9, .9, .8]) * (d > mr)[..., None]
    disc = d <= mr; c.rgb[disc] = (3, 3, 2)
    for ax, ay, ar in ((-6, -5, 4), (5, 3, 5), (-4, 8, 3), (8, -8, 2), (-11, 2, 2)):
        c.rgb[np.hypot(xx - mx - ax, yy - my - ay) <= ar] = (2.6, 2.5, 1.5)
    # mountains
    for x in range(W):
        for y in range(int(RIDGE[x]), 140):
            dep = y - RIDGE[x]; sl = RIDGE[min(x + 3, W - 1)] - RIDGE[max(x - 3, 0)] + (FACET[y, x] - .5) * 9
            lit = sl > 0
            snow = dep < 7 + s * 42 + (FACET[y, x] - .5) * 22
            col = ((2.6, 2.7, 3) if lit else (1.1, 1.3, 2.4)) if snow else ((.9, .8, 1.7) if lit else (.2, .2, 1.1))
            c.rgb[y, x] = mix(col, (1.4, 1.1, 2.1), min(.55, dep / 80))
    for x in range(100, W):                                 # mountain railway on trestles
        if MT0 <= x <= MT1: continue
        c.put(x, MRAIL_Y, (2, 1.4, 1)); c.put(x, MRAIL_Y + 1, (.8, .3, .6))
        if x % 6 == 0:
            for y in range(MRAIL_Y + 2, MRAIL_Y + 9): c.put(x, y, (.8, .4, .8))
    for px in (100, MT0, MT1): portal(c, px, MRAIL_Y, 5, s)
    # far hill with the village
    def hill(line, bot, bare, snowa, snowb, thr):
        for x in range(W):
            for y in range(int(line[x]), bot):
                dep = y - line[x]; on = N1[y, x] * .8 + min(dep, 20) / 100 < s * thr
                c.rgb[y, x] = mix(snowa, snowb, min(1, dep / 16)) if on else mix(bare, np.array(bare) * .5, min(1, dep / 20))
    hill(HILL, 150, (.3, .75, 1.25), (2.3, 2.5, 3), (1.3, 1.6, 2.6), 1.5)
    for hx, hw, hh in ((26, 7, 4), (37, 6, 5), (58, 7, 4), (69, 8, 5), (80, 6, 4)):
        b = int(HILL[hx] + 6); c.rect(hx, b - hh, hx + hw, b, (.9, .5, .9))
        for k in range(4):
            c.rect(hx - 1 + k, b - hh - k, hx + hw + 1 - k, b - hh - k, (3, 3, 3) if s * 1.3 > .2 + k * .1 else (.6, 0, .4))
        c.put(hx + 2, b - 2, (3, 2.6, 0)); c.put(hx + hw - 2, b - 2, (3, 2.6, 0))
    b = int(HILL[49] + 5); c.rect(46, b - 9, 53, b, (1.2, .8, 1.2)); c.rect(47, b - 17, 50, b, (1.5, 1, 1.4))   # church
    for k in range(9): c.rect(47 + k // 4, b - 18 - k, 50 - k // 4, b - 18 - k, (2.6, 2.8, 3) if s > .15 + k * .05 else (.6, 0, .6))
    c.rect(48, b - 28, 49, b - 28, (3, 3, 0)); c.rect(48, b - 14, 49, b - 12, (3, 3, 1)); c.put(52, b - 4, (3, 2, 0))
    hill(HILL2, 175, (.1, .6, .85), (2, 2.3, 3), (.9, 1.3, 2.3), 1.35)
    for x in range(112, W):                                 # railway on a viaduct
        c.rect(x, RAIL_Y, x, RAIL_Y + 1, (1.3, .9, 1.2)); 
        c.put(x, RAIL_Y - 1, (3, 3, 3) if (N1[100, x] < s * 1.2) else (.7, .4, .6))
        u = (x - 112) % 16; arch = 5 - (u - 8) ** 2 / 9.0
        for y in range(RAIL_Y + 2, RAIL_Y + 13):
            if u < 3 or y < RAIL_Y + 7 - arch: c.put(x, y, (1.1, .7, 1.1) if u else (.5, .2, .6))
    for y in range(RAIL_Y - 14, RAIL_Y + 3):                 # rock the viaduct starts from
        for x in range(88, 113):
            if y > RAIL_Y - 14 + ((x - 101) / 5.0) ** 2: c.put(x, y, mix((.9, .6, 1), (.4, .2, .7), N1[y, x]) if y > RAIL_Y - 13 + s * 5 * (.6 + N1[y, x]) + ((x - 101) / 5.0) ** 2 else (2.8, 2.9, 3))
    portal(c, 111, RAIL_Y, 10, s)
    # forest behind the clearing
    r = R(21)
    for i in range(30):
        x = int(i * 11.3 + r.integers(-4, 5)); fir(c, x, 158 + int(r.integers(0, 6)), int(r.integers(21, 32)), int(r.integers(13, 19)), 100 + i, s * .9, .45, (.1, .7, .8), (0, .2, .55))
    r = R(22)
    for i in range(17):
        x = int(i * 20 + r.integers(-6, 7))
        fir(c, x, 170 + int(r.integers(0, 5)), int(r.integers(30, 43)), int(r.integers(19, 26)), 200 + i, s, .75)
    # clearing
    pond = pond_mask()
    for x in range(W):
        for y in range(int(GROUND[x] - 7 * deep(s) * BUMP[x + 40]), H):
            f = (y - 166) / 74
            path = abs(x - path_x(y)) < path_w(y) and y > 187
            g = (1.5, .95, .35) if path else mix((.1, .8, .55), (.35, 1.25, .45), N1[y, x])
            thr = N1[y, x] * .95 + (.12 if path else 0)
            sh = snow_tone(x, y)
            if path: sh = sh * .94
            on = thr < s * 1.55 - .03; col = sh if on else g
            c.rgb[y, x] = col
            p = pond[y, x]
            if p < 1.12:
                if p > 1: col = (3, 3, 3) if s > .35 else (1.1, .9, .5)
                else:
                    ice = N1[y, x] * .5 + (1 - p) * .35 < s * 2.2 - .12
                    refl = abs(x - 232) < 9 - abs(y - 212) * .4 and (y + x // 5) % 3 == 0
                    col = mix((1, 2, 3), (2, 2.8, 3), .5 + .5 * np.sin((x + y * 2.2) / 6)) if ice else ((2.4, 2.4, 1.6) if refl else (0, .5, 1.6))
                    if ice and s > .55 and N1[y, x] < (s - .5) * .55: col = (3, 3, 3)
                c.rgb[y, x] = col
    for y in range(186, 212):                               # light from the windows
        for x in range(36, 160):
            for wx in (61, 87, 127):
                e = ((x - wx) / (10 + (y - 186) * .6)) ** 2 + ((y - 190) / 13) ** 2
                if e < 1: c.add(x, y, np.array([1.1, .55, -.5]) * (1 - e))
    cabin(c, s)
    bury(c, 46, 100, 188, 15, s, 9)
    if clear:                                               # the whole path, shovelled down to the ground
        cc = Canvas(W, H); cabin(cc, s)
        for y in range(170, H):
            mid = path_x(y); half = path_w(y) + 1
            for x in range(40, 160):
                d = abs(x - mid) - half + 1.2 * BUMP[y] - .5
                if y < 188:
                    if 69 <= x <= 78: c.rgb[y, x] = cc.rgb[y, x]
                    elif x in (67, 68, 79, 80) and y > 178: c.rgb[y, x] = (3, 3, 3)
                elif d < 0: c.rgb[y, x] = mix((1.5, .95, .45), (2.1, 1.7, 1.2), N1[y, x])
                elif d < 2: c.rgb[y, x] = (1.1, 1.5, 2.6) if x > mid else (3, 3, 3)
                elif d < 4: c.rgb[y, x] = (3, 3, 3)
    stall(c, s); bury(c, 107, 147, 190, 9, s, 6)
    fir(c, TREE[0], TREE[1], 72, 46, 77, s * .36, 1.0, (.3, 1.9, .7), (0, .8, .45)); bury(c, TREE[0] - 20, TREE[0] + 20, TREE[1] + 1, 16, s, 9)
    x0, x1 = 126, 186                                       # signpost
    c.rect(132, 198, 134, 216, (1.4, .7, .1)); c.rect(178, 198, 180, 216, (1.4, .7, .1))
    c.rect(x0, 199, x1, 207, (2, 1, .2)); c.rect(x0, 207, x1, 207, (1, .3, 0)); c.rect(x0, 199, x1, 199, (2.6, 1.6, .6))
    F = {'A': (2, 5, 7, 5, 5), 'C': (3, 4, 4, 4, 3), 'D': (6, 5, 5, 5, 6), 'E': (7, 4, 6, 4, 7), 'F': (7, 4, 6, 4, 4),
         'H': (5, 5, 7, 5, 5), 'I': (7, 2, 2, 2, 7), 'N': (5, 7, 7, 7, 5), 'O': (2, 5, 5, 5, 2), 'R': (6, 5, 6, 5, 5),
         'S': (3, 4, 2, 1, 6), 'T': (7, 2, 2, 2, 2), 'W': (5, 5, 7, 7, 5)}
    for i, ch in enumerate('WEIHNACHTSDORF'):
        for ry, bits in enumerate(F[ch]):
            for rx in range(3):
                if bits >> (2 - rx) & 1: c.put(129 + i * 4 + rx, 201 + ry, (3, 3, 2))
    for k in range(int(s * 4.5)): c.rect(x0 + (k > 2), 198 - k, x1 - (k > 2), 198 - k, (3, 3, 3))
    bury(c, 127, 185, 217, 13, s, 10)
    return c.bytes2222()

# Trees that are sprites, so animals can hide behind them. name, box, args
OCCLUDERS = [("mid1", (144, 122, 32, 54), dict(cx=160, base=174, h=46, w=25, seed=301)),
             ("mid2", (244, 124, 38, 58), dict(cx=263, base=180, h=50, w=32, seed=302)),
             ("left", (0, 118, 46, 122), dict(cx=8, base=238, h=112, w=70, seed=303)),
             ("right", (280, 104, 40, 136), dict(cx=318, base=238, h=126, w=74, seed=304))]

CUTS = [("cut_v", (86, 118, 31, 14)), ("cut_a", (MT0 - 2, 102, 14, 8)), ("cut_b", (MT1 - 11, 102, 14, 8)), ("cut_m", (86, 102, 17, 8)), ("sign", (125, 193, 63, 24))]
OCC_BOX = [o[1] for o in OCCLUDERS] + [o[1] for o in CUTS]

def occluder(i, s, bg=None):
    if i >= len(OCCLUDERS):
        x, y, w, h = OCC_BOX[i]; o = (background(s) if bg is None else bg)[y:y+h, x:x+w].copy()
        if i == len(OCC_BOX) - 1:                           # the signpost: board, two posts and the snow on top, nothing else
            k = int(s * 4.5); m = np.zeros((h, w), bool); m[199 - y - min(k, 3):208 - y, 126 - x:187 - x] = True; m[198 - y - k + 1:199 - y, 127 - x:186 - x] = True
            m[208 - y:, 132 - x:135 - x] = True; m[208 - y:, 178 - x:181 - x] = True; o[~m] = 0
        return o
    n, (x, y, w, h), k = OCCLUDERS[i]; c = Canvas(w, h, x, y)
    fir(c, s=s * (.95 if i < 2 else .6), lit=.9 if i < 2 else .55, green=(.2, 1.2, .8), dark=(0, .35, .45), **k)
    if i < 2: bury(c, k['cx'] - 9, k['cx'] + 9, k['base'] + 1, 13, s, 7)
    else: bury(c, k['cx'] - 30, k['cx'] + 30, 239, 22, s, 12)
    if n == "right":                                        # the owl's branch
        for bx in range(286, 320):
            yb = 158 + (bx < 291); c.rect(bx, yb, bx, yb + 2, (1.3, .6, .1))
            for q in range(int(s * 2.9)): c.put(bx, yb - 1 - q, (3, 3, 3))
    return c.bytes2222()

def bulbs():
    r = R(9); out = []
    for i in range(6):
        y = TREE[1] - 12 - i * 9.3; hw = 19 - i * 3.05
        n = max(2, 7 - i)
        for k in range(n):
            u = -1 + 2 * (k + .5) / n; out.append((int(TREE[0] + u * hw), int(y + 3 * (1 - u * u))))
    return out

if __name__ == "__main__":
    from pix import to_image
    from PIL import Image
    sh = Image.new("RGB", (W * 2 * 2, H * 2 * 2))
    for i, s in enumerate((0, .3, .6, 1)):
        im = to_image(background(s))
        for o in range(4):
            b = occluder(o, s); m = Image.fromarray(((b & 0xC0) > 0).astype(np.uint8) * 255); im.paste(to_image(b), OCCLUDERS[o][1][:2], m)
        for x, y in bulbs(): im.putpixel((x, y), (255, 0, 0))
        sh.paste(im.resize((W * 2, H * 2), 0), ((i % 2) * W * 2, (i // 2) * H * 2))
    sh.save("build/scene.png")
