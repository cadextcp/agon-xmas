"""Second cast: Valentina and the guests of the one-hour show.
XF lists every frame a pool sprite can show, in order."""
import numpy as np
import art
from art import A, S, code, disc, flip, line, over, recolor
from pix import Canvas
art.PAL['h'] = (3, 3, 1)
Z = lambda h, w: np.zeros((h, w), np.uint8)
HEAD = """
....hhhhh....
...hhhhhhh...
..hhhthhhhh..
..hhsssshhh..
..hsKssKshh..
..hsssssshh..
..hssrrsshh..
..hhssssthh.."""
BODY = """
...YYYYYYY...
..YYYYYYYYY..
.YYrYrYYYYYY.
.YYrrrYYrYrY.
.sYYrYYYYrYs.
..YYYYYYYYY..
..RRRRRRRRR..
..RrRRRrRRR..
.RRRrRRRRrRR.
.RRRRRRRRRRR."""
LEG = ["....ww.ww....\n....ww.ww....\n....ww.ww....\n....bb.bb....", "....ww.ww....\n...ww..ww....\n...ww..bb....\n...bb........", "....ww.ww....\n....ww..ww...\n....bb..ww...\n........bb..."]
def val(leg=0, body=BODY, head=HEAD): return A(head.strip('\n') + "\n" + body.strip('\n') + "\n" + LEG[leg])
_wave = over(Z(22, 15), val(), 0, 0)
for y, x, c in [(12, 11, 'Y'), (11, 11, '.'), (10, 11, 'Y'), (9, 12, 'Y'), (8, 12, 'Y'), (7, 13, 'Y'), (6, 13, 's'), (8, 11, 'Y'), (7, 12, 'Y')]: _wave[y, x] = 0 if c == '.' else code(c)
_wave[12, 11] = 0
_cheer = over(Z(22, 17), val(), 2, 0)
for sx, m in ((13, 1), (3, -1)):
    _cheer[10:13, sx if m > 0 else sx - 1:(sx + 2) if m > 0 else sx + 1] = 0
    for y, d, c in [(9, 0, 'Y'), (8, 1, 'Y'), (7, 1, 'Y'), (6, 2, 'Y'), (5, 2, 's')]: _cheer[y, sx + m * d] = code(c)
_back = val(head="""
....hhhhh....
...hhhhhhh...
..hhhhhhthh..
..hhthhhhhh..
..hhhhhhhhh..
..hhhthhhhh..
..hhhhhhthh..
..hhhhhhhhh..""")
def lying(up):                                   # making a snow angel
    o = Z(18, 24); v = val(); o = over(o, v[:18], 6, 0); a = 3 if up else 11
    line(o, 7, 9, 1, a, 'Y', 2); line(o, 16, 9, 21, a, 'Y', 2); return o
S['val'] = [val(0), val(1), val(2), _wave, _cheer, _back, lying(0), lying(1), _wave[:14]]
o = Z(18, 24)
for i in range(8): line(o, 11, 9, 1 + i // 2, 3 + i, 'i', 2); line(o, 12, 9, 21 - i // 2, 3 + i, 'i', 2)
disc(o, 12, 4, 4, 4, 'i')
for y in range(8, 18): o[y, 12 - (y - 4) // 2:13 + (y - 4) // 2] = code('i')
S['angel'] = [o, o * (np.indices(o.shape).sum(0) % 2 == 0).astype(np.uint8), o * ((np.indices(o.shape)[0] % 2 == 0) & (np.indices(o.shape)[1] % 2 == 0)).astype(np.uint8)]
S['heart'] = [A(".r.r.\nrprrr\nrrrrr\n.rrr.\n..r.."), A("r.r\nrrr\n.r.")]
_sl = S['kid'][0]; g = S['gnome'][1]
o = Z(26, 30); o = over(o, g, 17, 4); o = over(o, val()[:19], 5, 2)
for x in range(2, 29): o[21, x] = code('b')
o[22, 6] = o[23, 6] = o[22, 24] = o[23, 24] = code('B'); line(o, 0, 20, 3, 24, 'O'); 
for x in range(3, 30): o[24, x] = code('O')
S['vsled'] = [o]
S['doel'] = [flip(S['doe'][0])]
S['duck'] = [A("....ee...\n...eeKe..\n...eeeOO.\n....ww...\nb.bbbbbb.\nbbbbttbbb\n.bbbbbbb."), A("......ee.\n.....eeKe\n.....eeOO\n.....ww..\nb.bbbbbb.\nbbbbttbbb\n.bbbbbbb.")]
S['duck'] += [flip(d) for d in S['duck']]
S['chick'] = [A(".yy.\nyyKO\nyyy."), A(".yy.\nOKyy\n.yyy")]
S['frog'] = [A("...eKe..\n..eeeeee\n.eeeeGG.\neeEeeGe.\neE.ee.e."), A("......eKe\n....eeeee\n..eeeeGG.\neeEee....\nE........")]
S['hedge'] = [A("....r......\n...rrE.....\n..KBKBK....\n.KBKBKBK...\nKBKBKBKBt..\nBKBKBKBttK.\n.KBKBKBtttk\n..t...t...."), A("....r......\n...rrE.....\n..KBKBK....\n.KBKBKBK...\nKBKBKBKBt..\nBKBKBKBttK.\n.KBKBKBtttk\n...t.t.....")]
S['mouse'] = [A("....gg..\n..ggggg.\npggggKgp\np.g.g..."), ]; S['mouse'] += [flip(S['mouse'][0])]
S['catrun'] = [A("k...........k.k\n.k..........kkk\n..kkkkkkkkkkkyk\n...kkkkkkkkkkkk\n...kkkkkkkkkk..\n..k.k.....k.k..\n.k...k...k...k."), A("............k.k\nkk..........kkk\n..kkkkkkkkkkkyk\n...kkkkkkkkkkkk\n...kkkkkkkkkk..\n....kk...kk....\n....k.....k....")]
S['catrun'] += [flip(d) for d in S['catrun']]
GB = "..bbbb..\n.bwbbwb.\n.bbbbbb.\n.bwwwwb.\n..bbbb..\nbbbbbbbb\nbwbrbbwb\n..bbbb..\n..brbb.."
S['ginger'] = [A(GB + "\n..bbbb..\n.bb..bb.\n.ww...ww"), A(GB + "\n..bbbb..\n..bbbb..\n..ww.ww.")]
NU = "..KKKK..\n..KKKK..\n..yyyy..\n..ssss..\n.sKssKs.\n..swws..\n..wwww..\n.rryyrr.\nrrryyrrr\nr.ryyr.r\ns.rrrr.s\n..uuuu.."
S['nut'] = [A(NU + "\n..uuuu..\n..uu.uu.\n..kk.kk."), A(NU + "\n..uuuu..\n..uu.kk.\n..kk....")]
S['nut'] += [over(over(Z(15, 14), S['nut'][0], 0, 0), A(".wwwww.\nrwrwrwr\nrrrrrrr\nryryryr\n.wwwww."), 6, 9)]
S['sheep'] = [A("...wwwww....\nKKwwwwwwww..\nKwKwwwwwwww.\nKKKwwwwwwwww\n.KKwwwwwwww.\n..wwwwwwwww.\n...K.K..K.K.\n...K.K..K.K."), A("...wwwww....\nKKwwwwwwww..\nKwKwwwwwwww.\nKKKwwwwwwwww\n.KKwwwwwwww.\n..wwwwwwwww.\n.KK.K..K.KK.\n............")]; S['sheep'] += [S['sheep'][0][::-1].copy()]
S['note'] = [A("..yy\n..y.y\n..y..\nyyy..\nyyy.."), A("cccc\nc..c\nc..c\ncc.cc\ncc.cc")]
_o = Z(17, 26); _o = over(_o, S['gnome'][1], 0, 1); line(_o, 9, 11, 22, 2, 'b'); line(_o, 22, 2, 23, 16, 'l'); S['fisher'] = [_o]
_o = Z(17, 26); _o = over(_o, S['gnome'][1], 0, 1); line(_o, 9, 11, 18, 0, 'b'); S['fisher'] += [_o]
S['catch'] = [A(".bbb...\n.bBb...\n.bbb...\n.bbbbbb\n.bbbbbb\n.KKKKKK"), A("n....nnnn...\nnn.nnnnnnnn.\n.nnnlnnnnkn.\n.nnllllnnnnn\nnn.nllllnnn.\nn....nnnn...")]
S['rball'] = []
for r in (4, 7, 11):
    o = Z(2 * r + 1, 2 * r + 1); disc(o, r, r, r + .3, r + .3, 'i'); disc(o, r + .15 * r, r - .15 * r, r * .82, r * .82, 'w')
    for q in range(3): o[int(r + r * .4 * np.sin(q * 2 + r)), int(r + r * .5 * np.cos(q * 2))] = code('I')
    S['rball'].append(o)
def bal():
    o = Z(44, 27); disc(o, 13, 13, 13, 13, 'r')
    for y in range(27):
        for x in range(27):
            if o[y, x] and int((x - 13) / (1.02 - ((y - 13) / 13.5) ** 2) ** .5 / 5 + 20) % 2: o[y, x] = code('Y')
    for y in range(20, 30): w = max(3, 11 - (y - 20)); o[y, :13 - w] = 0; o[y, 14 + w:] = 0; o[y, 13 - w:14 + w][o[y, 13 - w:14 + w] == 0] = code('r')
    o[30:, :] = 0; line(o, 9, 29, 9, 36, 'b'); line(o, 17, 29, 17, 36, 'b'); o = over(o, S['gnome'][1][:9], 9, 28)
    for y in range(36, 44):
        for x in range(8, 19): o[y, x] = code('b' if (x + y) % 2 else 't')
    return o
S['balloon'] = [bal()]
def aurora(k):
    c = Canvas(56, 58); y, x = np.mgrid[0:58, 0:56]; q = np.random.default_rng(80 + k); f = 26 + 7 * np.sin(x / 9.0 + k * 1.7) + 3 * np.sin(x / 3.7 + k)
    d = (f + 14 - y) / 34.0; ray = .75 + .25 * np.sin(x * (1.1 + k * .2) + 3 * np.sin(x / 5.0)); v = np.where((d > 0) & (d < 1), (1 - d) * ray * np.minimum(1, d * 9), 0); v *= np.minimum(1, np.minimum(x + 1, 56 - x) / 12)
    b = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])[y % 4, x % 4] / 16.0
    c.a = v > b * 1.15 + .04; m = np.clip(d * 1.3, 0, 1)[..., None]; c.rgb = np.array((.2, 3, 1.4)) * (1 - m) + np.array((1.6, .6, 3)) * m; return c.bytes2222()
S['aurora'] = [aurora(k) for k in range(4)]
DB = A("""
.....................EE.E.
....................EeeeE.
...................eeeKeee
...................eeeeeer
..................eee.eee.
.................eee......
..E.....eeeeeeeeeee.......
.Ee....eeeeeeeeeee........
Ee....eeeeGGGGGee.........
.ee..eeeeGGGGGee..........
..eeeeee..e..e............
....ee...OO.OO............""")
def drag(up):
    o = Z(30, 26); o = over(o, DB, 0, 10 if up else 4)
    for i in range(12):                              # leathery wing: ribs and skin
        y0 = 16 if up else 11
        for q in range(14):
            yy = (y0 - q) if up else (y0 + q); x0 = 5 + i - q * (i - 4) // 16 - q // 3
            if (q < 13 - (i % 4) - abs(i - 5) // 3) and 0 <= yy < 30 and 0 <= x0 < 26: o[yy, x0] = code('e' if i % 4 == 0 else 'E')
    return over(o, DB, 0, 10 if up else 4)
S['dragon'] = [drag(1), drag(0)]
S['flame'] = [A("......OO..\n..yOOOrrO.\nyyyyOOOrrr\n..yOOOrrO.\n......rO.."), A(".......O.O\n..yyOOrO.r\nyyyyyOOOrr\n..yyOOOrr.\n.....O.rO.")]
CAM = A("""
.y.......
.yv......
.sv...N..
.vvv.NNN.
NNvvNNNNN
.NNNNNNNN
..NNNNNN.
..N.N.N.N
..N.N.N.N""")
S['kings'] = [recolor(CAM, {'v': r, 'N': 'B'}) for r in ('v', 'r', 'E')]
S['handcar'] = [A(".r........r.\n.r........r.\n.s.bbbbbb.s.\n.EbE.bb.EbE.\n.E.E.bb.E.E.\ngggggggggggg\n..kk....kk.."), A("..........r.\n.r..bbbbbbr.\n.r.bbbb...s.\n.sbE.bb.E.E.\n.E.E.bb.E.E.\ngggggggggggg\n..kk....kk..")]
S['goose'] = [A("i...i\n.i.i.\n..i.."), A(".....\n.iii.\ni...i")]
S['witch'] = [A(".......N....\n......NNN...\n.....NNNNN..\n......Ns....\n....NNNN....\n...NNNNNN...\nBBNNNNNNbbbb\nBB..NN......")]
S['plane'] = [A("g..\nggggr\n.g."), A("g..\ngggge\n.g.")]
_g = S['gift'][0]
S['jack'] = [over(over(Z(28, 22), _g, 0, 28 - _g.shape[0]), A("..rrrr..\n.rrrrrr.\nrrwrrrrr\nrrrrrrrr\n.rrrrrr.\n..yyyy..\n..g.....\n...g....\n..g.....\n...g....\n..g.....\n...g....\n..g.....\n...g...."), 1, 28 - _g.shape[0] - 14)]
_r = Z(24, 14); _r = over(_r, S['gnome'][1], 0, 0); line(_r, 11, 2, 11, 20, 'r', 2); line(_r, 11, 1, 12, 0, 'y'); line(_r, 12, 20, 12, 23, 'b'); S['grocket'] = [_r]
_d = S['drop'][0]; _c = _d.copy(); _c[-_g.shape[0]:] = 0; S['gchute'] = [over(_c, S['gnome'][1], 1, _d.shape[0] - 9)]
S['mound'] = [A("....ww....\n..wwwwww..\n.wwwwiiww.\nwwwiiiiiww"), A("...KKKK...\n..KgKKgK..\n..KKppKK..\n.pKKKKKKp.\n.wwwwwwww.\nwwwiiiiiww")]
_n = A("""
...eeee...
..eeKeeee.
..eeeeeeee
..eeeeEEE.
...eee....
...Eee....
...Eee....
...Eee....
...Eee....
...Eeee...
..EEeee...
..EEeeee..
..EEeeee..""")
S['nessie'] = [_n[:4], _n[:8], _n]
S['hump'] = [A("..eeee..\n.eeGeee.\neeeeeeee")]
S['fx'] = [A(".l.l.l.\nl.l.l.l")]
S['mice3'] = [A("....r......r....\n...rr.....rr....\n....gg.....gg...\n..ggggg..ggggg..\npggggKgppgggKgp.\np.g.g..p.g.g....")]
S['fdot'] = [A("i"), A("wi\niw")]
XF = "val angel heart vsled doel duck chick frog hedge mouse catrun ginger nut sheep note fisher catch rball balloon aurora dragon flame kings handcar goose witch plane jack grocket gchute mound nessie hump fx gnome gnome2 gfall gfalb ghat gift spark robin cup yeti clump fox foxl puff toy burst mice3 smoke".split()
S['gfalb'] = [S['gfall'][1]]
S['foxl'] = [flip(f) for f in S['fox']]
if __name__ == '__main__':
    from PIL import Image
    fr = [f for n in list(S)[list(S).index('val'):] for f in S[n]]; x = y = h = 0; o = Z(330, 330); o[:] = code('E')
    for f in fr:
        if x + f.shape[1] > 328: x = 0; y += h + 2; h = 0
        v = o[y:y+f.shape[0], x:x+f.shape[1]]; v[f > 0] = f[f > 0]; x += f.shape[1] + 2; h = max(h, f.shape[0])
    im = art.to_image(o[:y + h + 2]) if False else None
    b = o[:y + h + 2]; rgb = np.stack([(b >> s & 3) * 85 for s in (0, 2, 4)], -1).astype(np.uint8); Image.fromarray(rgb).resize((rgb.shape[1] * 4, rgb.shape[0] * 4), 0).save('build/art2.png'); print(len(fr), y + h)
