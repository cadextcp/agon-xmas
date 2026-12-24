"""All sprites, as character art or small drawing routines."""
import numpy as np
from pix import to_image
PAL = {'k':(0,0,0),'K':(1,1,1),'g':(2,2,2),'w':(3,3,3),'r':(3,0,0),'R':(2,0,0),'d':(1,0,0),'b':(2,1,0),'B':(1,1,0),
 't':(3,2,1),'T':(2,1,1),'s':(3,2,2),'y':(3,3,0),'Y':(3,3,2),'o':(3,1,0),'O':(3,2,0),'e':(0,3,0),'E':(0,2,0),'D':(0,1,0),
 'c':(0,3,3),'n':(1,1,3),'N':(0,0,1),'u':(0,0,2),'i':(2,2,3),'I':(1,2,3),'m':(2,0,2),'p':(3,1,3),'v':(1,0,2),'l':(2,3,3),'G':(1,3,1)}
def code(c): r, g, b = PAL[c]; return r | g << 2 | b << 4 | 0xC0
def A(txt, w=None):
    rows = [l.rstrip() for l in txt.strip('\n').split('\n')]; w = w or max(map(len, rows))
    o = np.zeros((len(rows), w), np.uint8)
    for y, l in enumerate(rows):
        for x, ch in enumerate(l):
            if ch in PAL: o[y, x] = code(ch)
    return o
def flip(a): return a[:, ::-1].copy()
def recolor(a, m):
    o = a.copy()
    for k, v in m.items(): o[a == code(k)] = code(v)
    return o
def over(base, top, x, y):
    h, w = top.shape; H = max(base.shape[0], y + h); W = max(base.shape[1], x + w)
    o = np.zeros((H, W), np.uint8); o[:base.shape[0], :base.shape[1]] = base
    v = o[y:y+h, x:x+w]; v[top > 0] = top[top > 0]; return o
def line(o, x0, y0, x1, y1, ch, t=1):
    n = int(max(abs(x1 - x0), abs(y1 - y0), 1)) * 2
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n; y = y0 + (y1 - y0) * i / n
        for q in range(t):
            if 0 <= int(y + .5) < o.shape[0] and 0 <= int(x + .5) + q < o.shape[1]: o[int(y + .5), int(x + .5) + q] = code(ch)
def disc(o, cx, cy, rx, ry, ch, half=0):
    for y in range(o.shape[0]):
        for x in range(o.shape[1]):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1 and (half == 0 or (y <= cy if half < 0 else y >= cy)): o[y, x] = code(ch)
S = {}          # name -> list of frames

# --- the sleigh team ------------------------------------------------------
DEER = A("""
.................t.t..t...
................t.t..t....
.................tt.tt....
..................ttt.....
................bbTbbb....
.................bbbkbb...
.................bbbbbbbk.
................bbbb.bbb..
w..............bbbb.......
wbbbbbbbbbbbbbbbbbb.......
.bbbbbrrbbbbbbrbbb........
.bbbbbrrbbbbbbrbbb........
.bbbbbyybbbbbbybb.........
.TbbbTTTTTTTbbbbT.........
..bbb.......bbb...........""")
def deer(phase, nose='k', body=DEER):
    o = np.zeros((22, 26), np.uint8); o = over(o, body, 0, 0)
    f = [(6, 2, 4, 5), (3, 5, 1, 6), (-1, 6, -3, 5), (2, 3, 4, 6)][phase]; h = [(-4, 5, -2, 6), (-2, 6, 0, 6), (3, 5, 5, 4), (0, 6, -3, 4)][phase]
    for (x, (dx1, dy1, dx2, dy2)) in ((14, f), (3, h)):
        line(o, x, 14, x + dx1, 14 + dy1, 'b', 2); line(o, x + 1, 14, x + 1 + dx2, 14 + dy2, 'T', 1)
        for dx, dy in ((dx1, dy1), (dx2 + 1, dy2)):
            if 14 + dy + 1 < 22 and 0 <= x + dx < 26: o[14 + dy + 1, x + dx] = code('k')
    o[6, 24] = code(nose); 
    if nose == 'r': o[6, 23] = o[5, 24] = o[7, 24] = code('r'); o[5, 25] = o[6, 25] = code('p')
    return o
S['deer'] = [deer(i) for i in range(4)]; S['rudi'] = [deer(i, 'r') for i in range(4)]
def sleigh(arm):
    o = np.zeros((32, 46), np.uint8)
    disc(o, 11, 11, 10, 9, 'b'); disc(o, 9, 9, 6, 5, 't'); disc(o, 14, 4, 3, 2, 'T')
    for x, y, ch in ((5, 1, 'e'), (16, 2, 'c'), (1, 5, 'p')): o[y:y+6, x:x+6] = code(ch); o[y:y+6, x+2] = code('y'); o[y+2, x:x+6] = code('y')
    disc(o, 28, 15, 6, 7, 'r'); disc(o, 27, 17, 4, 5, 'R')                       # coat
    disc(o, 29, 6, 4, 4, 's'); disc(o, 31, 11, 5, 4, 'w'); o[5, 31] = code('k'); o[7, 33] = code('r')
    line(o, 24, 4, 33, 4, 'w'); line(o, 24, 3, 33, 3, 'w')
    for k in range(4): line(o, 24 - k // 2, 2 - k + 0, 32 - k * 2, 2 - k, 'r')
    line(o, 22, 1, 20, 3, 'r', 2); o[4:6, 19:21] = code('w')
    if arm == 0: line(o, 30, 15, 38, 15, 'r', 1); line(o, 30, 16, 38, 16, 'R', 1); o[14:17, 38:40] = code('w')
    else: line(o, 27, 12, 21, 3, 'r', 2); line(o, 28, 13, 22, 4, 'R', 2); o[0:3, 20:23] = code('w')
    for y in range(17, 26):                                                    # body
        a = 1 + max(0, y - 22); b = 38 - max(0, y - 21) * 1
        for x in range(a, b): o[y, x] = code('r' if y < 21 else 'R')
    for x in range(0, 40): o[16 + (x > 6) + (x > 14) - (x > 34), x] = code('y')
    line(o, 38, 24, 41, 18, 'r', 2); line(o, 41, 18, 40, 13, 'y', 2)
    for x in range(8, 34, 6): o[21, x] = code('y'); o[20:23, x+1] = code('y'); o[21, x+2] = code('y')
    line(o, 2, 30, 40, 30, 'O'); line(o, 2, 31, 40, 31, 'b'); line(o, 40, 30, 45, 25, 'O'); line(o, 8, 26, 7, 30, 'O'); line(o, 32, 26, 33, 30, 'O')
    return o
S['sleigh'] = [sleigh(0), sleigh(1)]
def mini(ph):
    big = np.zeros((40, 190), np.uint8)
    for i in range(4): big = over(big, deer((ph + i) % 4), 62 + i * 32, 6 - i)
    big = over(big, sleigh(0), 0, 6); line(big, 40, 20, 180, 14, 'K')
    q = big[:40, :190]; H, W = 12, 58; o = np.zeros((H, W), np.uint8)
    for y in range(H):
        for x in range(W):
            b = q[int(y * 3.3):int(y * 3.3 + 3.3), int(x * 3.27):int(x * 3.27 + 3.27)]
            if (b > 0).mean() > .36: o[y, x] = code('N')
    o[2, W - 1] = code('r'); return o
S['mini'] = [mini(0), mini(2)]
S['spark'] = [A("..w\n.wyw\n..w".replace('\n.w','\n.w')), A("...w\n...y\n.wyYyw\n...y\n...w"), A(".y\ny.y\n.y"), A("O")]

# --- presents -------------------------------------------------------------
def gift(a, b): return A("..q.q...\n...q....\npppqpppp\npppqpppp\nqqqqqqqq\npppqpppp\npppqpppp".replace('p', a).replace('q', b))
S['gift'] = [gift('r', 'y'), gift('c', 'w'), gift('m', 'O'), gift('E', 'r')]
CH = A("""
....rrrrr....
..rrwwrwwrr..
.rrwwwrwwwrr.
rrrwwwrwwwrrr
r.r..r.r..r.r
.g....g....g.
..g...g...g..
...g..g..g...
....g.g.g....""")
S['drop'] = [over(over(np.zeros((16, 13), np.uint8), CH, 0, 0), g, 3, 9) for g in S['gift']]

# --- forest folk ----------------------------------------------------------
FOX = """
...............o..o.
...............oo.oo
...............ooooo
oo.............ookoo
wooo..........oooooo
.wooooooooooooooowwk
...ooooooooooooowww.
....oooooooooooww...
....ooooooooooo....."""
S['fox'] = [A(FOX + "\n....dd..dd..dd......\n...dd...d....dd.....\n...d...d......d.....", 20), A(FOX + "\n.....dd.....dd......\n.....dd.....dd......\n.....dd.....dd......", 20),
            A(FOX + "\n....d.dd...dd.d.....\n....d...d.d...d.....\n...d.....d.....d....", 20)]
S['foxsit'] = [A("""
......o..o..
......oo.oo.
......ooooo.
......okook.
......owwwwk
.....ooowww.
.....ooowo..
....oooowo..
....oooowo..
oo..ooooo...
wooooooooo..
.wwoooddddd."""), None]; S['foxsit'][1] = recolor(S['foxsit'][0], {'k': 'o'}); S['foxsit'][1][4, 11] = code('k')
S['hare'] = [A("""
.......gg.g.
.......gg.g.
.......sg.s.
.......gggg.
.......ggkg.
......gggggs
..gggggggww.
.gggggggggg.
wggggggggg..
wwgggggggg..
..ggg..gg...
.gggg..ggg.."""), A("""
......gg....
.......gg...
........gggg
........ggkg
.gggggggggggs
gggggggggww.
wgggggggggg.
wgggggggg.gg
.ggg......g.
ggg.........""", 13), A("""
.gg..gg.
.gs..sg.
.gs..sg.
.gg..gg.
.gggggg.
gkggggkg
gggssggg
wggwwggw
.wwwwww.""")]
S['owl'] = [A(o) for o in ("""
b.........b.
bb.......bb.
bbbbbbbbbbb.
btttbbbtttb.
btyytbtyytb.
btkytbtkytb.
bttttOttttb.
bbttbObbtbb.
bbttttttbbb.
bbtbttbttbb.
bbttbttbtbb.
.bbtttttbb..
..bbbbbbb...
...O..O.....""",)]
S['owl'] += [recolor(S['owl'][0], {'y': 't', 'k': 'b'}), flip(S['owl'][0])]
_w = np.zeros((14, 22), np.uint8); _w = over(_w, S['owl'][0], 5, 0)
for k in range(5): line(_w, 5 - k, 3 + k // 2, 5, 9, 'b' if k % 2 else 'T'); line(_w, 16 + k, 3 + k // 2, 16, 9, 'b' if k % 2 else 'T')
S['owl'].append(_w)
SQ = """
.oo..........
ooooo........
oooooo...o.o.
.ooooo...ooo.
..oooo...oko.
..oooo..oooos
...ooo.oooo..
...oooooowo..
....oooowwoo.
....oooowwo..
....ooooowo..
.....oooooo..
.....dd.dd..."""
S['squirrel'] = [A(SQ), A(SQ.replace("wwoo.", "wwobb").replace("oowwo..", "oowwobb"), 13)]
PENG = """
...kkkk...
..kkkkkk..
..kwkkwk..
..kkkOOO..
..kwwwwk..
.rrrrrrrr.
.kkwwwwrk.
kkwwwwwrkk
kkwwwwwwkk
k.wwwwww.k
..wwwwww..
..kwwwwk.."""
S['penguin'] = [A(PENG + "\n..OO..OO..\n.gggggggg."), A("""
.....kkkk...
....kkkkkk..
....kkkkwk..
.....kkkkOOO
.r..kkwwwk..
rrrrrrrrr...
..kkkwwww...
.kkkkwwwwkk.
kk.kkwwww.kk
...kkwwww...
...kkwwwk...
OOkkk..OO...
gg....ggggg."""), A(PENG.replace('w', 'k').replace('O', 'k') + "\n..OO..OO..\n.gggggggg.")]
S['penguin'].append(flip(S['penguin'][1])); S['penguin'].append(A("""
..............
.....kk.......
...kkwkk......
OOOkkkkkkkk...
...kwwwwkkkkk.
.rrrwwwwwwwkkO
..kkkwwwwwwkOO"""))
def gnome(hat, step, arm='w', coat='u'):
    H = """
....h.....
...hh.....
...hhh....
..hhhhh...
..hhhhhh..
.wwwwwww..
..sskskk..
..sssssss.
..wwwwww..
.cwwwwwwc.
.ccwwwwcc.
.cccwwccs.
.kkkykkk..
.ccccccc.."""
    L = ["\n..kk..kk..\n..kk..kkk.", "\n...kkkk...\n...kkkkk..", "\n.kk...kk..\n.kkk...kk."][step]
    return recolor(A((H + L).replace('c', 'n').replace('h', 'r'), 10), {'r': hat, 'n': coat})
S['gnome'] = [gnome('r', i, coat='E') for i in range(3)]; S['gnome2'] = [gnome('c', i, coat='m') for i in range(3)]
def throw(g):
    o = np.zeros((16, 13), np.uint8); o = over(o, g, 0, 0); line(o, 8, 10, 11, 6, 'E', 1); o[4:6, 11:13] = code('w'); return o
S['gthrow'] = [throw(S['gnome'][1])]; S['gthrow2'] = [flip(throw(recolor(S['gnome2'][1], {})))]
_l = A(".g.\ngyg\nyYy\nyYy\nggg"); S['lantern'] = [_l, recolor(_l, {'Y': 'O'})]
S['sled'] = [A("""
...................e..
...........e..e..ee...
.EE.e..EE.eEeeEeeeee..
eEeEEeEEeEEeEeEeEeeeeb
.EeeE.eEEe.eEEeeeee...
bbbbbbbbbbbbbbbb.ee...
.b...b....b...b.......
bbbbbbbbbbbbbbbbb.....""")]
S['ball'] = [A(".w.\nwwi\n.i."), A("w..w..w\n.w...w.\n...w...\nw.w.w.w\n..w.w..")]
YETI = """
.......wwwwww........
.....wwwwwwwwww......
....wwwIIIIIIwww.....
....wwIkIIIIkIww.....
....wwIIIIIIIIww.....
....wwIIkkkkIIww.....
...wwwIIwkkwIIwww....
..wwwwwIIIIIIwwwww...
.wwwwwwwwwwwwwwwwww..
wwwwwwwwwwwwwwwwwwww.
wwwwwlwwwwwwwwlwwwww.
www.wwwwlwwlwwww.www.
www.wwwwwwwwwwww.www.
www.wwwwlwwlwwww.www.
III.wwwwwwwwwwww.III.
III..wwwwwwwwww..III.
.....wwwwwwwwww......
.....wwww..wwww......
.....wwww..wwww......
.....www....www......
....IIII....IIII....."""
S['yeti'] = [A(YETI)]
_y = A("\n".join(YETI.strip('\n').split('\n'))); _y[9:16, 17:21] = 0; line(_y, 17, 10, 20, 1, 'w', 1); line(_y, 16, 10, 19, 1, 'w', 1); line(_y, 15, 10, 18, 2, 'w', 1); _y[0:2, 18:21] = code('I'); S['yeti'].append(_y)
WIZ = """
......v.......
.....vv.......
.....vvv......
....vvyv......
....vvvvv.....
...vyvvvv.....
..vvvvvvvv....
.vvvvvvvvvvv..
...ssksks.....
...ssssss.....
...wwwwwww....
...wwwwww.....
..vvwwwwvv....
.vvvvwwvvvv...
.vvyvwwvvvss..
.vvvvwvvyv....
.vvvvvvvvv....
.vvyvvvvvv....
.vvvvvvyvvv...
vvvvvvvvvvv...
.kk.....kk...."""
_z = A(WIZ, 20); line(_z, 11, 5, 11, 20, 'b'); _z[2:5, 10:13] = code('c'); _z[3, 11] = code('w')
_z2 = A(WIZ, 20); line(_z2, 11, 14, 17, 4, 'b'); _z2[1:4, 16:19] = code('y'); _z2[2, 17] = code('w'); S['wizard'] = [_z, _z2]
def puff(r, seed):
    o = np.zeros((22, 22), np.uint8); q = np.random.default_rng(seed)
    for _ in range(9): a = q.random() * 6.28; disc(o, 11 + np.cos(a) * r, 11 + np.sin(a) * r, 5 - r * .35, 5 - r * .35, 'pmi w'.replace(' ', 'v')[q.integers(5)])
    return o
S['puff'] = [puff(2, 1), puff(5, 2), puff(8, 3)]
UFO = """
...........GGGGGG...........
.........GGcccccGGG.........
........GcceeeccccGG........
........GcekekccccGG........
.....gggggggggggggggggg.....
..ggggwwwwwwwwwwwwwwggggg...
.ggggggggggggggggggggggggg..
KgyKKgrKKgyKKgrKKgyKKgrKKgK.
...KKKKKKKKKKKKKKKKKKKK.....
........KKKKKKKKKK.........."""
S['ufo'] = [A(UFO), recolor(A(UFO), {'y': 'r', 'r': 'y'})]
_b = np.zeros((60, 30), np.uint8)
for y in range(60):
    for x in range(30):
        if abs(x - 14.5) < 4 + y * .18 and (x + y) % 2 == 0 and (y // 2) % 3: _b[y, x] = code('G' if y % 3 else 'l')
S['beam'] = [_b, np.roll(_b, 2, 0)]
COW = """
.........w..w
kwwwwkkwwwkwk
k.wkkwwwkwwss
.wwkkwwwww.ss
.wwwwwkkww...
.ww.w..w.w...
.k..k..k.k..."""
S['cow'] = [A(COW), np.rot90(A(COW), 2).copy()]
S['loco'] = [A("""
...kk........kkk..
...kk..OO....kkkkk
..kkkkkOOkkk.kYYk.
.krrrrrrrrrrkkYYk.
.krrrrrrrrrrkkkkk.
okRRRRRRRRRRRRRRk.
.kkkkkkkkkkkkkkkk.
.gkg.gkg.gkg.gkg..""")]; S['loco'][0] = flip(S['loco'][0])
S['wagon'] = [A("""
.EEEEEEEEEEEEEE.
EEEEEEEEEEEEEEEE
EYYEYYEYYEYYEYYE
EYYEYYEYYEYYEYYE
DDDDDDDDDDDDDDDD
kkkkkkkkkkkkkkkk
.gkg.gkg.gkg.gkg""")]; S['wagon'].append(recolor(S['wagon'][0], {'E': 'n', 'D': 'u'})); S['wagon'].append(recolor(S['wagon'][0], {'E': 'o', 'D': 'R'}))
def smoke(r, ch, ch2):
    o = np.zeros((r * 2 + 1, r * 2 + 1), np.uint8); disc(o, r, r, r, r, ch2); disc(o, r + .5, r - .7, r * .7, r * .7, ch)
    if r > 3:
        for y in range(2 * r + 1):
            for x in range(2 * r + 1):
                if (x + y) % 2: o[y, x] = 0
    return o
S['smoke'] = [smoke(1, 'g', 'g'), smoke(2, 'g', 'K'), smoke(3, 'i', 'g'), smoke(4, 'i', 'n'), smoke(5, 'i', 'n')]
S['star'] = [A("""
w...................
yww.................
..yyww..............
.....OOyyww.........
.........OOyyww.....
.............OyyYw..
................yYww
................YwwY
.................yY.""")]
S['eyes'] = [A("yk.yk\nyk.yk"), A("KK.KK")]; S['eyesr'] = [A("rk..rk\nrk..rk"), A("KK..KK")]
S['clump'] = [A(".www..\nwwwwww\niwwwwi\n.iwwi."), A("w..w...w\n..w..w..\nw..ww..w\n.ww..ww.\nwwwwwwww")]
S['acorn'] = [A("bb\ntt\n.t")]
S['robin'] = [A("""
..BBB..
.BkBBO.
.BooB..
BBoooB.
BBBooB.
BBBwww.
..k.k.."""), A("""
.......
..BBB..
.BkBBO.
BBooB..
BBBoo..
BBBwww.
..k.k.."""), A("""
B...B..
BB.BBB.
.BBBkBO
.BBooB.
BBBoo..
B..w...""")]
S['cat'] = [A("k..k..\nkkkk..\nykyk..\nkkkkk.\n.kkkkk"), A("k..k..\nkkkk..\nkkkk..\nkkkkk.\n.kkkkk")]
def snowman(n, hat=0, wink=0, arm=0):
    o = np.zeros((36, 28), np.uint8)
    if n > 0: disc(o, 13, 28, 9, 7, 'i'); disc(o, 14, 27, 8, 6.3, 'w')
    if n > 1: disc(o, 13, 18, 7, 6, 'i'); disc(o, 14, 17, 6, 5.2, 'w'); o[16, 14] = o[19, 14] = o[25, 14] = code('k')
    if n > 2:
        disc(o, 13, 10, 5, 5, 'i'); disc(o, 14, 9.6, 4, 4.3, 'w'); o[8:10, 12] = code('k'); o[9 if wink else 8:10, 16] = code('k')
        line(o, 14, 10, 19, 11, 'o'); o[12, 12:16] = code('k')
        line(o, 9, 14, 18, 14, 'r'); line(o, 9, 15, 18, 15, 'R'); line(o, 9, 15, 8, 20, 'r', 2)
        line(o, 7, 17, 1, 13, 'b'); line(o, 2, 14, 1, 11, 'b')
        line(o, 20, 17, 26, 12 - arm * 6, 'b'); o[11 - arm * 6, 26:28] = code('b')
        o = np.vstack([np.zeros((5, 28), np.uint8), o]); y = 9 - hat * 5; line(o, 8, y + 1, 19, y + 1, 'k'); o[y - 4:y + 1, 10:18] = code('k'); o[y, 10:18] = code('r')
    return o
S['snowman'] = [np.vstack([np.zeros((5, 28), np.uint8), snowman(n)]) for n in (1, 2)] + [ snowman(3), snowman(3, 0, 1), snowman(3, 1, 0, 1)]
S['doe'] = [over(np.zeros((22, 26), np.uint8), DEER, 0, 0)]; d = S['doe'][0]
for x in (3, 5, 13, 15): line(d, x, 14, x, 20, 'b' if x % 4 == 1 else 'T'); d[21, x] = code('k')
d[9:13][d[9:13] == code('r')] = code('b'); d[12][d[12] == code('y')] = code('b')
S['kid'] = [A("""
......rr......
.....rrrw.....
.....sks......
....wsss......
...ooooo......
..ooooooss....
..oooouuu.....
.ooo.uuuuuk...
bbbbbbbbbbbbb.
.b...b...b..b.
bbbbbbbbbbbbbb""")]

# more gnome business
_g = S['gnome'][1]
S['gfall'] = [np.rot90(_g, 1).copy(), np.rot90(_g, 2).copy(), np.rot90(_g, 3).copy()]
S['ghat'] = [A("....r.....\n...rr.....\n...rrr....\n..rrrrr...\n.wwwwwww..\nwwkwwkwww.\nwwwwwwwwww"), A(".....r....\n....rr....\n...rrr....\n..rrrrr...\n.wwwwwww..\nwwwwwwwwww\nwwwwwwwwww")]
S['gangry'] = [A("r.r\n.r.\nr.r"), A(".y.\nyyy\n.y.")]
S['mloco'] = [A(".k..kk\nrrrrky\nkkkkkk\n.g.g.g"), flip(A(".k..kk\nrrrrky\nkkkkkk\n.g.g.g"))]
S['mwagon'] = [A("EEEEEE\nYEYEYE\nkkkkkk\n.g..g."), A("nnnnnn\nYnYnYn\nkkkkkk\n.g..g."), A("oooooo\nYoYoYo\nkkkkkk\n.g..g.")]
def shovel(up):
    o = np.zeros((17, 18), np.uint8); o = over(o, S['gnome'][1], 0, 1)
    if up: line(o, 6, 13, 14, 5, 'b'); line(o, 13, 3, 16, 6, 'g', 2); o[1:4, 14:18] = code('w')
    else: line(o, 6, 10, 14, 15, 'b'); line(o, 13, 16, 17, 14, 'g', 1); line(o, 14, 16, 17, 15, 'K')
    return o
S['shovel'] = [shovel(0), shovel(1)]
import scene as _sc
_px, _py, _pw, _ph = _sc.PATCH; _cl = _sc.background(1, True); _fu = _sc.background(1); _d = _cl != _fu
STRIPS = []                                  # path pieces: door first, then down the slope
for _y0, _y1 in [(170, 190)] + [(y, y + 5) for y in range(190, 240, 5)]:
    _m = _d[_y0:_y1]; _xs = np.nonzero(_m.any(0))[0]; _a, _b = _xs.min(), _xs.max() + 1
    STRIPS.append((int(_a), _y0)); S.setdefault('strip', []).append(np.where(_m, _cl[_y0:_y1], 0)[:, _a:_b].astype(np.uint8))
S['cup'] = [A(".g.g\nwww.\nrrrr\nrrrr\nrrr."), A("g.g.\nwww.\nrrrr\nrrrr\nrrr.")]
S['vendor'] = [A("""
.....e....
....eee...
...eeeee..
..wwwwwww.
..sskskss.
..sssrsss.
..wwwwwww.
.EwwwwwwwE
.EEwwwwwEE"""), A("""
.....e....
....eee...
...eeeee..
..wwwwwww.
..sssssss.
..sssrsss.
..wwwwwww.
.EwwwwwwwE
.EEwwwwwEE""")]
from pix import Canvas
def cloud(w, h, seed, top, bot, n):
    q = np.random.default_rng(seed); c = Canvas(w, h); yy, xx = np.mgrid[0:h, 0:w]
    H = np.full((h, w), 9.0)
    for i in range(n):
        u = (i + .5) / n; r = h * (.24 + .2 * np.sin(u * 3.14) + .1 * q.random()); cx = r + u * (w - 2 * r); r *= .82 + .3 * (i % 2); cy = max(r + 1, h - r - 1 - (.15 + .5 * q.random()) * h * .4 * np.sin(u * 3.14))
        d = np.hypot((xx - cx) / 1.35, yy - cy) / r; H = np.minimum(H, np.where(d < 1, (yy - cy + r) / (2 * r) * .8 + .35 * (cy - h / 2) / h - (xx - cx) / r * .1, 9))
    base = (yy > h * .62) & (np.abs(xx - w / 2) < w / 2 - (yy - h * .62) * 1.2 - 5) & (H > 5); H[base] = .95
    on = H < 5; c.a = on; t = np.clip(H, 0, 1)[..., None]; c.rgb = np.array(top) * (1 - t) + np.array(bot) * t
    return c.bytes2222()
S['cloudf'] = [cloud(76 + 6 * k, 21, 50 + k, (1.7, 1.7, 2.5), (.75, .7, 1.45), 7) for k in range(3)]
S['cloudn'] = [cloud(94 + 6 * k, 34, 60 + k, (2.7, 2.7, 3), (1.05, 1.05, 1.95), 8) for k in range(3)]
S['toy'] = [A("""
bb...bb
bttbttb
.btttb.
.tktkt.
.ttktt.
.btttb.
bbtttbb
bbtttbb
.bb.bb."""), A("""
.gggggg...
.gNNNNg...
.gNeNNg...
.gNeeNg...
.gNNNNg...
.gggggg...
..gggg....
wwwwwwwwww
wKwKwKwKww
gggggggggg""")]
_dr = np.zeros((19, 8), np.uint8)
for y in range(19):
    for x in range(8): _dr[y, x] = code('Y' if 2 < x < 7 and y > 3 else 'y' if (x + y) % 2 or y > 9 else 'O')
_dr[:, 0] = code('d'); S['door'] = [_dr, np.where((_dr == code('Y')) & (np.arange(19)[:, None] % 3 == 0), code('O'), _dr).astype(np.uint8)]
S['rocket'] = [A("w\ny\no")]
def burst(r, a, b):
    o = np.zeros((r * 2 + 3, r * 2 + 3), np.uint8)
    for k in range(14):
        t = k / 14 * 6.2832; x, y = r + 1 + np.cos(t) * r, r + 1 + np.sin(t) * r; o[int(y + .5), int(x + .5)] = code(a)
        x, y = r + 1 + np.cos(t + .2) * r * .6, r + 1 + np.sin(t + .2) * r * .6; o[int(y + .5), int(x + .5)] = code(b)
    return o
S['burst'] = [burst(r, *c) for c in (('y', 'r'), ('c', 'w'), ('p', 'y')) for r in (3, 8, 13, 17)]

# --- the flakes, far to near ----------------------------------------------
def cluster(w, h, n, size, chs, seed):
    o = np.zeros((h, w), np.uint8); q = np.random.default_rng(seed)
    for i in range(n):
        x = int((i + q.random()) * (w - size) / n); y = int(q.random() * (h - size)); o[y:y+size, x:x+size] = code(chs[i % len(chs)])
    return o
S['f0'] = [cluster(40, 40, 6, 1, 'inIi', k) for k in range(4)]
S['f1'] = [cluster(28, 28, 3, 2, 'iw', 10 + k) for k in range(3)]
S['f2'] = [A(".w.\nwww\n.w."), A(".ww.\nwwww\nwwwi\n.wi.")]
S['f3'] = [A("""
...w...
.w.w.w.
..www..
wwwwwww
..www..
.w.w.w.
...w..."""), A("""
.w...w.
ww.w.ww
...w...
.wwwww.
...w...
ww.w.ww
.w...w.""")]
S['f4'] = [A("""
.....w.....
...w.w.w...
....www....
.w...w...w.
..w..w..w..
wwwwwwwwwww
..w..w..w..
.w...w...w.
....www....
...w.w.w...
.....w....."""), A("""
..w.....w..
.w.w...w.w.
w.w.w.w.w.w
.w.www.w...
..w.w.w.w..
...wwwww...
..w.w.w.w..
.w.w.w.w.w.
w.w.w.w.w.w
.w.w...w.w.
..w.....w..""")]

# --- banner letters, 5x7 font scaled x2 with outline ------------------------
FONT = {'F':"1f101e10101010",'R':"1e11111e141211",'O':"0e11111111110e",'H':"1111111f111111",'E':"1f10101e10101f",'W':"1111111515150a",'I':"0e04040404040e",
 'N':"11191513111111",'A':"0e11111f111111",'C':"0e11101010110e",'T':"1f040404040404"}
def letter(ch, col):
    o = np.zeros((18, 14), np.uint8); f = bytes.fromhex(FONT[ch])
    for pas in (0, 1):
        for ry in range(7):
            for rx in range(5):
                if f[ry] >> (4 - rx) & 1:
                    x, y = 2 + rx * 2, 2 + ry * 2
                    if pas == 0: o[y-1:y+4, x-1:x+4] = code('d')
                    else: o[y:y+2, x:x+2] = code(col if ry < 4 else {'y': 'O', 'w': 'l'}[col])
    return o
TEXT = "FROHE WEIHNACHTEN"
S['letters'] = [letter(c, 'y' if i < 5 else 'w') for i, c in enumerate(TEXT) if c != ' ']

if __name__ == "__main__":
    from PIL import Image
    im = Image.new("RGB", (460, 420), (60, 80, 120)); x = y = 2; rh = 0
    for n, fr in S.items():
        for f in fr:
            h, w = f.shape
            if x + w > 456: x = 2; y += rh + 3; rh = 0
            im.paste(to_image(f, (60, 80, 120)), (x, y)); x += w + 3; rh = max(rh, h)
    im = im.crop((0, 0, 460, y + rh + 4)); im.resize((im.width * 3, im.height * 3), 0).save("build/art.png"); print(im.size, sum(f.size for v in S.values() for f in v))
