# The effects of Yubi and Kaji's fights, as animation strips (pixel art generated from scratch). Each strip
# is a list of frames; the extension paints them with the colors of the form and shows them in a single
# drawing, so a whole explosion costs the same as one particle.
# Usage: python3 tools/fx.py yubi-pet@yberudev/fx.json [preview.png]
# Letters: A/B = outer/inner aura, Q = outline of the form, W white, S/s/d = light dust/dark dust/outline,
#          1-4 = blues of the orb, y/k = yellow/black, o/c/g = carrot
import json, math, random, sys
random.seed(11)
TAU = 2 * math.pi
FX = {}

def grid(w, h): return [['.'] * w for _ in range(h)]
def done(g): return [''.join(r) for r in g]
def px(g, x, y, c, s=1):
    for j in range(s):
        for i in range(s):
            X, Y = int(x) + i, int(y) + j
            if 0 <= Y < len(g) and 0 <= X < len(g[0]): g[Y][X] = c
def each(w, h, f):
    g = grid(w, h)
    for y in range(h):
        for x in range(w):
            c = f(x, y)
            if c: g[y][x] = c
    return g
def outline(g, c):          # 1 px outline around the drawing
    h, w = len(g), len(g[0]); out = [r[:] for r in g]
    for y in range(h):
        for x in range(w):
            if g[y][x] == '.' and any(0 <= y + b < h and 0 <= x + a < w and g[y + b][x + a] != '.' for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): out[y][x] = c
    return out
def blobs(w, h, list_, cols):       # clouds of balls: light on top, dark at the bottom
    g = grid(w, h)
    for x0, y0, r in list_:
        for y in range(h):
            for x in range(w):
                if math.hypot(x - x0, y - y0) <= r and g[y][x] == '.': g[y][x] = cols[0] if y - y0 < r * .15 else cols[1]
    return g

# impact: comic-book star
def hit(f):
    out, hole = [(4, 0), (9, 0), (10.8, 3), (11, 7.4), (11, 9.4)][f]
    def p(x, y):
        dx, dy = x - 11.5, y - 11.5; r = math.hypot(dx, dy); a = (math.atan2(dy, dx) / TAU * 8 + .3 + .07 * f) % 1
        n = int((math.atan2(dy, dx) / TAU * 8 + .3 + .07 * f) // 1) % 2
        R = out * (1 - abs(a - .5) * 2 * .62) * (1 if n else .8) if f else out
        if r > R or r < hole: return None
        return 'W' if r < R * .5 else 'B' if r < R * .76 else 'A'
    return done(outline(each(24, 24, p), 'Q') if f < 4 else each(24, 24, p))
FX['hit'] = [hit(f) for f in range(5)]

# explosion: a ball of fire that grows, opens in the middle and falls apart
N = [random.uniform(0, TAU) for _ in range(9)]
DEB = [(random.uniform(0, TAU), random.uniform(.75, 1.15), random.choice('ABW')) for _ in range(16)]
def boom(f):
    k = f / 8; R = 5 + 16.5 * (1 - (1 - k) ** 2.2); hole = max(0, (k - .3) / .7) ** .8 * 21
    def p(x, y):
        dx, dy = x - 23.5, y - 23.5; r = math.hypot(dx, dy); a = math.atan2(dy, dx)
        n = sum(math.sin(a * m + N[m]) for m in (3, 5, 7)) * .9 + math.sin(r * .9 + N[1] + a * 2) * .7
        e = R + n * (0.6 + k)
        if r > e or r < hole + n * 1.3: return None
        q = (r - hole) / max(1, e - hole) if hole > 2 else r / e
        if k < .2: return 'W' if q < .8 else 'B'
        if hole > 2: return 'A' if abs(q - .5) > .28 or k > .75 else 'B'
        return 'W' if q < .72 - k * 1.2 else 'B' if q < .92 - k * .6 else 'A'
    g = outline(each(48, 48, p), 'Q') if f < 7 else each(48, 48, p)
    if f == 8: g = [[c if (x + y) % 2 else '.' for x, c in enumerate(r)] for y, r in enumerate(g)]
    if f > 1:
        for a, v, c in DEB: px(g, 23 + math.cos(a) * v * (4 + 20 * k), 23 + math.sin(a) * v * (4 + 20 * k), c, 2 if k < .7 else 1)
    return done(g)
FX['boom'] = [boom(f) for f in range(9)]

# shock wave: round, from the side (supersonic start) and on the floor
def ring(f, w, h, n, rx, ry):
    k = (f + 1) / n; th = (3.4 * (1 - k) + .9) / max(rx, ry) / k
    def p(x, y):
        q = math.hypot((x - w / 2 + .5) / (rx * k), (y - h / 2 + .5) / (ry * k))
        if q > 1 or q < 1 - th or (k > .8 and (x + y) % 2): return None
        return 'A' if q > 1 - th * .55 else 'B' if k > .4 else 'W'
    return done(each(w, h, p))
FX['ring'] = [ring(f, 48, 48, 6, 23.5, 23.5) for f in range(6)]
FX['sonic'] = [ring(f, 14, 40, 5, 6.5, 19.5) for f in range(5)]

# blow against the floor: dust to the sides and stones in the air
ROCK = [(random.uniform(-1, 1), random.uniform(.6, 1)) for _ in range(9)]
PLUME = {s: [(random.uniform(-3, 3), random.uniform(.05, 1), random.uniform(3.4, 6.2)) for _ in range(5)] for s in (-1, 1)}
def floor(f):
    k = f / 6; b = []
    for s in (-1, 1):
        for i, (jx, jy, jr) in enumerate(PLUME[s]):
            b.append((31.5 + s * (2 + (5 + i * 5.5 + jx) * k ** .55), 22 - (1 + jy * 11 * math.sin(min(1, k * 1.2) * math.pi * .75)), max(0, jr * (1.1 - k * .95))))
    g = outline(blobs(64, 24, b, 'Ss'), 'd')
    for v, u in ROCK: px(g, 32 + v * 30 * k, 21 - u * 30 * k * (1.25 - k), 'd', 2 if k < .6 else 1)
    return done(g)
FX['floor'] = [floor(f) for f in range(7)]
def crack():
    g = grid(46, 9)
    for s in (-1, 1):
        for lane in (0, 1, 2):
            x, y = 22 + s * 2, 1 + lane * 2.4
            for i in range(20 - lane * 5):
                px(g, x, y, 'd'); 
                if i < 9: px(g, x, y + 1, 'k')
                x += s; y = min(8, max(0, y + random.choice((-.8, 0, .5, .9))))
    for x in range(15, 31): px(g, x, 0 if 19 < x < 26 else 1, 'k')
    return done(g)
FX['crack'] = [crack()]

# smoke of the clones
PUFF = [(-6, 2, 5), (6, 2, 5), (0, -2, 6.5), (-3, 5, 4), (4, 5, 4)]
FX['puff'] = [done(outline(blobs(26, 22, [(12.5 + x * (.5 + .55 * k), 11 + y * (.5 + .5 * k) - 2 * k, max(0, r * (1.02 - max(0, k - .25) * 1.25))) for x, y, r in PUFF], 'WS'), 's')) for k in (0, .2, .4, .6, .78, .92)]

# swoosh of a punch or kick
def slash(f):
    a0, a1 = [(-1.5, -.2), (-1.4, .9), (-.5, 1.45), (.5, 1.5)][f]
    def p(x, y):
        dx, dy = x - 12, y - 15.5; r = math.hypot(dx, dy); a = math.atan2(dy, dx)
        if not a0 < a < a1: return None
        th = 6.5 * math.sin((a - a0) / (a1 - a0) * math.pi) ** .7
        return None if r > 15.5 or r < 15.5 - th else 'W' if r < 15.5 - th * .5 else 'B' if r < 15.5 - th * .25 else 'A'
    return done(each(32, 32, p))
FX['slash'] = [slash(f) for f in range(4)]

# speed lines, comet tail and converging energy
FX['lines'] = [done(each(48, 11, lambda x, y, f=f: ('W' if y % 4 == 1 else 'A' if y % 4 == 3 else 'B') if y % 2 and (x * 7 + y * 31 + f * 17) % 48 < 30 - y and abs(y - 5) * 3 < x + 6 else None)) for f in range(3)]
def streak(f):
    def p(x, y):
        u = x / 33; w = 8.5 * u ** 1.5 + 1.2 * math.sin(x * .55 + f * 2.1) * u
        d = abs(y - 8.5 - 1.3 * math.sin(x * .4 + f * 2.1) * (1 - u))
        if d > w or (u < .45 and (x + y + f) % 2): return None
        return 'W' if d < w * .28 and u > .6 else 'B' if d < w * .6 else 'A'
    return done(each(34, 18, p))
FX['streak'] = [streak(f) for f in range(3)]
DOTS = [(random.uniform(0, TAU), random.random(), random.choice('AABW')) for _ in range(15)]
def suck(f):
    g = grid(44, 44)
    for a, o, c in DOTS:
        k = (o + f / 6) % 1; r = 21 * (1 - k); px(g, 21.5 + math.cos(a + k) * r, 21.5 + math.sin(a + k) * r, c, 2)
    return done(g)
FX['suck'] = [suck(f) for f in range(6)]
def bolt(i):
    g = grid(12, 18); x = random.randint(4, 7)
    for y in range(0, 18, 3):
        nx = max(1, min(10, x + random.choice((-4, -3, 3, 4))))
        for j in range(3): px(g, x + (nx - x) * j / 3, y + j, 'W')
        x = nx
    return done(outline(g, 'A'))
FX['bolt'] = [bolt(i) for i in range(4)]

# spiral orb
def orb(f):
    def p(x, y):
        dx, dy = x - 8.5, y - 8.5; r = math.hypot(dx, dy); a = math.atan2(dy, dx) / TAU
        if r > 8.6: return None
        if r > 7.6: return '4'
        s = (a * 3 + r / 5 - f / 4) % 1
        return '1' if r < 2 or s < .28 else '2' if s < .55 else '3'
    return done(each(18, 18, p))
FX['orb'] = [orb(f) for f in range(4)]
# giant carrot, tip down
def mega(f):
    g = grid(22, 36)
    for y in range(9, 35):
        w = 8.6 * (1 - ((y - 9) / 26) ** 1.7) + .3
        for x in range(22):
            d = (x - 10.5) / w
            if abs(d) <= 1: g[y][x] = 'o' if (y + (x > 10)) % 6 == 0 and abs(d) > .25 else 'C' if d < -.35 else 'c' if d < .5 else 'o'
    for i, (a, l) in enumerate(((-.7, 8), (-.3, 10), (.1, 10), (.45, 9), (.8, 7))):
        for s in range(l): px(g, 10 + math.sin(a) * s + .5 * math.sin(s + f * 2), 9 - math.cos(a) * s, 'g' if i % 2 else 'G', 2)
    return done(outline(g, 'k'))
FX['mega'] = [mega(f) for f in range(2)]

# beam: a piece that repeats horizontally, and its tip
def beam(f):
    def p(x, y):
        w = 5.4 + 1.1 * math.sin(TAU * (x / 16 - f / 3)) + .6 * math.sin(TAU * (x / 8 + f / 3)); d = abs(y - 7.5)
        return None if d > w + 1 else 'Q' if d > w else 'A' if d > w * .68 else 'B' if d > w * .38 else 'W'
    return done(each(16, 16, p))
FX['beam'] = [beam(f) for f in range(3)]
def head(f):
    def p(x, y):
        r = math.hypot(x - 9, y - 10.5) + .8 * math.sin(math.atan2(y - 10.5, x - 9) * 6 + f * 2.1)
        return None if r > 9.6 else 'Q' if r > 8.6 else 'A' if r > 6.8 else 'B' if r > 4.4 else 'W'
    return done(each(20, 22, p))
FX['head'] = [head(f) for f in range(3)]

# hurricane
def twist(f):
    def p(x, y):
        w = 4 + (39 - y) * .28 + math.sin(y * .7 + f * 1.6) * 1.3; cx = 15 + math.sin(y * .22 + f * 1.57) * 1.8; d = (x - cx) / w
        if abs(d) > 1: return None
        s = (y * .16 + d * .22 + f / 4) % 1
        return None if s < .22 else 'W' if s < .4 else 'B' if s < .7 else 'A'
    return done(each(31, 40, p))
FX['twist'] = [twist(f) for f in range(4)]

# small projectiles: shuriken and little carrot
FX['shuri'] = [["....k....", "...kSk...", "...kSk...", ".kkkSkkk.", "kSSS.SSSk", ".kkkSkkk.", "...kSk...", "...kSk...", "....k...."],
               ["kk.....kk", "kSkk.kkSk", ".kSSkSSk.", ".kSSSSSk.", "..kS.Sk..", ".kSSSSSk.", ".kSSkSSk.", "kSkk.kkSk", "kk.....kk"]]
FX['mini'] = [["...........kk", ".....kkk.kkGk", "..kkkcccckGgk", "kkoccoccCckk.", "kccccocccckGk", ".kkoccccck.kk", "...kkkkkk...."]]
# dizzy stars, comic-book balloon, speed banner, z for sleeping
FX['star'] = [["...k...", "..kyk..", "kkyyykk", "kyyyyyk", ".kyyyk.", ".kykyk.", ".kk.kk."], ["...k...", "..kWk..", "kkyWykk", "kyyWyyk", ".kyyyk.", ".kykyk.", ".kk.kk."]]
def pow_():
    def p(x, y):
        dx, dy = (x - 25.5) / 25, (y - 14.5) / 14; r = math.hypot(dx, dy); a = (math.atan2(dy, dx) / TAU * 13 + .2) % 1
        R = .98 - (.5 - abs(a - .5)) * .56
        return None if r > R else 'k' if r > R - .09 else 'y' if r > R - .24 else 'W'
    return done(each(52, 30, p))
FX['pow'] = [pow_()]
FX['cut'] = [done(each(48, 26, lambda x, y, f=f: 'k' if y in (0, 25) else 'W' if y in (1, 24) else 'A' if ((x + f * 16) * 5 + y * 37) % 48 < 13 and y % 3 == 0 else 'B' if ((x + f * 16) * 3 + y * 29) % 48 < 6 and y % 4 == 1 else 'Q')) for f in range(3)]
FX['log'] = [["..kkkkkkkk.....", ".kSSSSSSSSk....", "kSSssssssSSk...", "kSssSSSSssSk...", "kSSssssssSSk...", "kkSSSSSSSSkk.kk", "kskkkkkkkkdkkGk", "ksssdsssdddkGgk",
              "kssssdssddkGgk.", "ksdsssdsdddkk..", "kssdsssddddk...", "ksssdssdsddk...", "kdsssdssdddk...", "ksdsssdsdddk...", "kssdsssddddk...", "ksssdssdsddk...", ".kssssssddk....", "..kkkkkkkk....."]]
FX['zed'] = [["33333", "...3.", "..3..", ".3...", "33333"]]

json.dump(FX, open(sys.argv[1], 'w'), separators=(',', ':'))
print(sum(len(f) for f in FX.values()), 'frames,', sum(len(''.join(r)) for f in FX.values() for r in f), 'pixels')
if len(sys.argv) > 2:
    from PIL import Image
    PAL = dict(A='#FF5A2E', B='#FFC27A', Q='#5E1230', W='#FFFFFF', S='#EFE4D2', s='#B9A78C', d='#6E5C48', k='#2A2030', y='#FFD23E',
               o='#C8621B', c='#F28C28', C='#FFB25E', g='#5FA83C', G='#8ED05E', **{'1': '#F4FCFF', '2': '#8FD8FF', '3': '#3C9BF0', '4': '#1B4F9E'})
    Z = 3; rows = []; x = y = 0; hh = 0; W = 1200
    for n, fr in FX.items():
        w = sum(len(f[0]) + 2 for f in fr) * Z
        if x + w > W: x = 0; y += hh + 6; hh = 0
        rows.append((x, y, fr)); x += w + 12; hh = max(hh, len(fr[0]) * Z)
    im = Image.new('RGB', (W, y + hh), '#FAF9F5')
    for X, Y, fr in rows:
        for k, f in enumerate(fr):
            w = len(f[0]); 
            if k % 2: im.paste('#15151A', (X, Y, X + w * Z, Y + len(f) * Z))
            for j, r in enumerate(f):
                for i, c in enumerate(r):
                    if c != '.': im.paste(PAL[c], (X + i * Z, Y + j * Z, X + i * Z + Z, Y + j * Z + Z))
            X += (w + 2) * Z
    im.save(sys.argv[2])
