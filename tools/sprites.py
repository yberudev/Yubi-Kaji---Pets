# The drawings of Yubi and Kaji (original pixel-art rabbits). Every frame is put together from parts
# (ears + body + paws) and written to a .json file that the extension reads.
# Usage: python3 tools/sprites.py yubi|kaji yubi-pet@yberudev/yubi.json [preview.png]
import json, math, sys
WHO = sys.argv.pop(1)
assert WHO in ('yubi', 'kaji')
W, H = 20, 22
PAL = {'k': '#4A3228', 'w': '#FFF1DC', 's': '#E9CFAF', 'p': '#F4A6A0', 'e': '#2B1A16',
       'o': '#E8822A', 'd': '#B95F17', 'g': '#5FA83C', 'c': '#F28C28', 'r': '#E8505B',
       'n': '#3F4752', 'm': '#8C97A6', 't': '#4FA9E6'}

EARS = {
 'up':     ["......kk...kk", ".....kwwk.kwwk", ".....kwpk.kwpk", ".....kwpk.kwpk", ".....kwpk.kwpk", ".....kwwkkkwwkk"],
 'twitch': ["......kk", ".....kwwk..kkkk", ".....kwpk.kwwwwk", ".....kwpk.kwpkk", ".....kwpk.kwpk", ".....kwwkkkwwkk"],
 'back':   ["", "..kkkk.kkkk", ".kwwwwkwwwwk", "..kkpppkkpppk", "....kkwwkkwwk", ".....kwwkkkwwkk"],
 'down':   ["", "", "", "", "", "......kkkkkkkk"],
}
# the ears use the "hair" color (h): cream in the normal form, a different one in each transformation
EARS = {n: [r.replace('w', 'h') for r in e] for n, e in EARS.items()}
PAL.update(h=PAL['w'], j=PAL['s'], q=PAL['k'])
# hair of the transformations; row 0 sits HAIR_Y rows above the top of the head
HAIR_Y = 5
SHORT = [".........q", "........qhq", "..qq....qhq.....qq", "..qhqq.qhhhq..qqhq", "...qhhqqhhhqqqhhq",
         "...qhhhhhhhhhhhhq", "....qhhjhhhjhhhjq", "....qjq...qjq"]
LONG = SHORT[:3] + ["..qhqq.qhhhq..qqhq", ".qhhhhqqhhhqqqhhq", "qhhhhhhhhhhhhhhhq", "qhhjqhhjhhhjhhhjq",
        "qhhjqjq...qjq", "qhjhq", "qhhjq", "qhjhq", "qhhjq", "qhjhq", "qhhjq", "qhjhq", ".qhjq", ".qhq", "..q"]
FORMS = [   # name, hair, h (hair), j (shadow), q (outline), e (eyes), outer aura, inner aura, sparks
 ('Super Yubi!',            'short', '#FFD93B', '#F2A91E', '#8A5A10', '#15806C', '#FFC928', '#FFF3A0', 0),
 ('Super Yubi 2!',          'short', '#FFE04A', '#F2A91E', '#8A5A10', '#15806C', '#FFC928', '#FFF3A0', 1),
 ('Super Yubi 3!',          'long',  '#FFD93B', '#EFA31A', '#8A5A10', '#15806C', '#FFB81C', '#FFF3A0', 1),
 ('Goddess Yubi!',            'short', '#E03A62', '#AE2048', '#5E1230', '#B0203E', '#FF5A2E', '#FFC27A', 0),
 ('Blue Yubi!',             'short', '#45CCF7', '#1C93D6', '#0F4F86', '#1470C4', '#2E9BFF', '#B5ECFF', 0),
 ('Instinct awakening...','short', '#34344A', '#55557A', '#14141E', '#8794A8', '#7F9BE8', '#E6ECFF', 0),
 ('Supreme Instinct!',     'short', '#EDF1FA', '#AEB9D2', '#69728E', '#8794A8', '#B9A6FF', '#FFFFFF', 1),
]
HAIR = None
AURAS = ['flame'] * 7
PAL['y'] = PAL['w']           # around the eyes (only Kaji's hermit mode paints it)

HEAD = ["....kwwwwwwwwwwk", "....kwwwwwwwwwwk", "....kwwwewwwwewk", "....kwwwewwwwewk",
        "....kwwpwwkkwwpk", "....kwwwwwwwwwwk"]
if WHO == 'kaji':
    # ninja headband with a plate and a knot at the back
    HEAD[0:2] = ["....kuuuvvvvuuuk", ".uuukuuuvkkvuuuk"]
    HEAD[2:4] = ["....kwwyeywwyeyk", "....kwwyeywwyeyk"]
    PAL.update(k='#2B3046', w='#D3D8E2', s='#A3ACBE', h='#8D98AE', j='#6E7992', q='#2B3046', p='#EBA0A6',
               e='#12182E', o='#2F5DA8', d='#1F3F78', u='#2F5DA8', v='#E3E8F0', y='#D3D8E2', b='#15151F')
    # name, hair, h, j, q, e, outer aura, inner aura, sparks, aura, body colors
    FORMS = [
     ('Hermit Mode!',         'base',  '#8D98AE', '#6E7992', '#2B3046', '#C98A00', '#8FE07A', '#E9FFC9', 0, 'flame',  {'y': '#F0692E'}),
     ('Fox Cloak!',      'short', '#F0592A', '#B93414', '#5E1608', '#C21F1F', '#FF5A26', '#FFB070', 0, 'tails3', {'w': '#FF9A5C', 's': '#E8662E', 'y': '#FF9A5C', 'k': '#6B1A0A'}),
     ('Golden Fox!',       'short', '#FFC42E', '#F09A12', '#6B3A05', '#D8431A', '#FFB01F', '#FFEFA0', 0, 'tails5', {'w': '#FFDF6B', 's': '#F5B52E', 'y': '#FFDF6B', 'k': '#3A2408', 'o': '#2A2030'}),
     ('Six Orbs Mode!',   'short', '#FFE27A', '#F0B93A', '#6B4A10', '#D8431A', '#FFD24A', '#FFFFFF', 1, 'orbs',   {'w': '#FFF6D8', 's': '#F3D991', 'y': '#FFF6D8', 'k': '#3A2A18', 'o': '#2A2030'}),
    ]
    AURAS = [f[9] for f in FORMS]
BODY = ["....kooooooooook", "..kkkwdowwwwwwwk", ".kwwkwoowwwwwwwk", ".kwwkwwwwwwwwwwk", "..kkkwwwwwwwwwsk", "....ksswwwwwwssk"]
FEET = {
 'stand': ["....kwwwkkkkwwwk", "....kkkkk..kkkkk"],
 'leap':  ["..kkwwkkkkkkwwwk", ".kwwkk.....kkkk"],
 'held':  [".....kwwk..kwwk", ".....kwwk..kwwk", "......kk....kk"],
}

def face(kind):
    h = list(HEAD)
    if kind == 'blink': h[2] = "....kwwwwwwwwwwk"; h[3] = "....kwwkkwwwkkwk"
    if kind == 'happy': h[2] = "....kwwwkwwwwkwk"; h[3] = "....kwwkwkwwkwkk"
    if kind == 'wow':   h[4] = "....kwwpwwrrwwpk"; h[5] = "....kwwwwwrrwwwk"
    if kind == 'scream': h[2] = "....kwwkkwwwkkwk"; h[3] = "....kwwwkkwkkwwk"; h[4] = "....kwwpwkrrkwpk"; h[5] = "....kwwwwkrrkwwk"
    if kind == 'angry': h[2] = "....kwwkkwwwkkwk"; h[3] = "....kwwwewwwewwk"
    if kind == 'shout': h[2] = "....kwwkkwwwkkwk"; h[3] = "....kwwwewwwewwk"; h[4] = "....kwwpwkrrkwpk"; h[5] = "....kwwwwkrrkwwk"
    if kind == 'hurt':  h[2] = "....kwkwkwwwkwkk"; h[3] = "....kwwkwwwwwkwk"; h[4] = "....kwkwkwrrkwkk"; h[5] = "....kwwwwwrrwwwk"
    if kind == 'back':  h[2] = "....kwewwwwewwwk"; h[3] = h[2]; h[4] = "....kpwwkkwwpwwk"
    return h

def make(ears='up', eyes='open', feet='stand', body=6, shift=0):
    b = BODY if body == 6 else BODY[:6 - (6 - body) - 1] + [BODY[-1]]
    rows = EARS[ears] + face(eyes) + b + FEET[feet]
    while rows and not rows[0]: rows = rows[1:]
    rows = [''] * (H - len(rows) - shift) + rows + [''] * shift
    rows = [r.ljust(W, '.')[:W] for r in rows]
    if HAIR: rows = put(rows, 0, H - shift - len(FEET[feet]) - len(b) - 6 - HAIR_Y, HAIR)
    return rows

def put(rows, x, y, art):
    out = [list(r) for r in rows]
    for j, line in enumerate(art):
        for i, c in enumerate(line):
            if c != '.' and 0 <= y + j < H and 0 <= x + i < W: out[y + j][x + i] = c
    return [''.join(r) for r in out]

LOAF = ["......kkkkkkkkk", "....kkwwwwwwwwwkk", "...kwwwwwwwwwwwwwk", "..kwkkkkkwwwwwwwwk", ".kwkwpppwkwkkwwkkk",
        "kwwkwwwwwkwwwwkwwk", "kwwwkkkkkpwwwwwwpk", ".kooooooooooooook", ".kwwwwwwwwwwwwwwk", "..kkkkkkkkkkkkkk"]
def loaf(n):
    rows = LOAF if n == 0 else LOAF[:2] + LOAF[3:]
    return [r.ljust(W, '.')[:W] for r in [''] * (H - len(rows)) + rows]

CARROT = [["....gg", ".cccg.", "cccc..", ".cc..."], ["....gg", "..ccg.", ".ccc..", "..c..."], ["....gg", "...cg.", "...c.."]]
def build(hair):
    global HAIR
    HAIR = hair
    F = {
     'stand': make(), 'blink': make(eyes='blink'), 'twitch': make('twitch'), 'look': make(eyes='back'),
     'happy': make(eyes='happy'), 'crouch': make(eyes='open', body=4), 'land': make('twitch', 'blink', body=4),
     'leap': make('back', feet='leap'), 'fall': make('up', 'wow', 'leap'), 'held': make('up', 'wow', 'held', body=5),
     'power': make(eyes='scream', body=5), 'sleep1': loaf(0), 'sleep2': loaf(1),
    }
    for i, c in enumerate(CARROT): F[f'eat{i+1}'] = put(make(eyes='happy' if i % 2 else 'open'), 13, 12, c)

    # typing: a laptop seen from behind, one paw in the air at a time
    LAPTOP = ["nnnnnnnnnnn", "nmmmmmmmmmn", "nmmmmommmmn", "nmmmmmmmmmn", "nnnnnnnnnnn"]
    for i, px in enumerate((6, 13)):
        f = put(make(eyes='open' if i else 'blink'), 5, 17, LAPTOP)
        F[f'type{i+1}'] = put(f, px, 15, [".kk.", "kwwk"])
    # dancing: crouches and stretches, paws in the air
    F['dance1'] = put(make('twitch', 'happy'), 15, 13, ["..kk", "kkwk", "wwk.", "kk.."])
    F['dance2'] = put(make('up', 'happy', body=4), 2, 13, ["kk..", "kwkk", ".kww", "..kk"])
    # fight: guard, punch, uppercut, kick, block, hurt, dizzy, shoot, arms up, victory
    FIST = [".kkk", "kwwk", "kwwk", ".kk."]
    ARM = ["....kkk", "kkkkwwk", "wwwwwwk", "kkkkwwk", "....kkk"]
    g = put(make('back', 'angry', body=5), 13, 14, FIST)
    F['guard'] = put(g, 8, 15, [".kk.", "kwwk", "kwwk", ".kk."])
    F['punch'] = put(make('back', 'angry', 'leap', body=5), 13, 13, ARM)
    F['upper'] = put(make('up', 'shout', 'leap', body=5), 14, 6, ["..kkk", ".kwwk", ".kwwk", ".kwk.", ".kwk.", "kwwk.", "wwk..", "wk..."])
    leg = make('back', 'angry', 'stand', body=6)
    leg[H - 1] = "....kkkkk"; leg[H - 2] = "....kwwwkkkkkkk"
    F['kick'] = put(leg, 12, 15, ["....kkk.", "kkkkkwwk", "wwwwwwwk", "wwwwwwwk", "kkkkkkk."])
    F['block'] = put(make('back', 'blink', body=5), 9, 12, ["..kkk.kkk", ".kwwwkwwk", ".kkwwwwk.", ".kwwwwkk.", "kwwkkwwwk", ".kk...kk."])
    F['hurt'] = make('up', 'hurt', 'leap')
    F['dizzy'] = make('twitch', 'hurt', body=4)
    F['shoot'] = put(put(make('back', 'shout', body=5), 13, 12, ["kkkkkk.", "wwwwwwk", "kkkkkk."]), 13, 15, ["kkkkkk.", "wwwwwwk", "kkkkkk."])
    UP = [".kk.", "kwwk", "kwwk", ".kwk", ".kwk", ".kwk", "..kk"]
    for n, eyes in (('raise', 'shout'), ('win', 'happy')):
        F[n] = put(put(make('up', eyes), 0, 7, UP), 16, 7, [r[::-1] for r in UP])
    # ball: curled up and spinning (4 quarter turns)
    R = 7.4; ball = []
    for y in range(16):
        row = ''
        for x in range(16):
            dx, dy = x - 7.5, y - 7.5; d = math.hypot(dx, dy); a = math.atan2(dy, dx)
            spiral = (a / (2 * math.pi) + d / 5.2) % 1            # ears and scarf rolled up
            row += '.' if d > R else 'k' if d > R - 1 else 'o' if 4.2 < d < 5.4 and -2.6 < a < 0.4 else 'h' if spiral < .28 else 's' if spiral > .86 else 'w'
        ball.append(row)
    for i in range(4):
        F[f'ball{i+1}'] = put([' ' * 0 + '.' * W] * H, 2, H - 17, ball)
        ball = [''.join(ball[15 - x][y] for x in range(16)) for y in range(16)]
    # sad: ears drooping at the sides and a tear
    DROOP = [".kk", "khk", "kpk", "kpk", "kpk", "kpk", "kpk", "khk", "khk", ".k."]
    sad = put(make('down'), 2, 7, DROOP)
    sad = put(sad, 15, 7, [r[::-1] for r in DROOP])
    F['sad1'] = put(sad, 8, 12, ["t"]); F['sad2'] = put(sad, 8, 13, ["t"])
    return F

# ---------- life in the normal form: walking, hopping and idle gestures ----------
# Every frame is drawn on a grid: body, legs, head and ears, with the squash and stretch of a
# cartoon (crouches before a hop, stretches in the air, squashes on landing). The ears and Kaji's
# headband always lag a little behind the movement.
KAJI = WHO == 'kaji'
LIFE = {}
EAR = [".kk.", "khhk", "khpk", "khpk", "khpk"]
SWAY = {'up': (0, 0, 0, 0, 0), 't1': (-1, -1, -1, 0, 0), 't2': (-2, -2, -1, -1, 0), 't3': (-3, -3, -2, -1, 0), 'f1': (1, 1, 1, 0, 0), 'f2': (2, 2, 2, 1, 0)}   # offset of each row
TAIL = ["..kkk", ".kwwk", ".kwwk", "..kkk"]
PAW = [".kk.", "kwwk", "kwwk", ".kk."]
ARM_L, ARM_R = [".kk", "kwwk", "kwwk", ".kwwk", "..kww", "...kk"], ["..kk", ".kwwk", ".kwwk", "kwwk", "wwk", "kk"]     # arms in the air
SQUASH = ["...kkoooooooookk", ".kkwwdowwwwwwwwwk", "kwwkwoowwwwwwwwssk", ".kkkwwwwkkkkkwwwwk", "...kkkkkk...kkkkkk"]

def pose(*names):              # @pose('name') stores the drawing; with several names, the function gets the frame number
    def keep(draw):
        for i, n in enumerate(names):
            g = [['.'] * W for _ in range(H)]
            draw(g, i) if len(names) > 1 else draw(g)
            LIFE[n] = [''.join(r) for r in g]
    return keep

def blit(g, x, y, art):
    for j, line in enumerate(art):
        for i, c in enumerate(line):
            if c != '.' and 0 <= y + j < H and 0 <= x + i < W: g[y + j][x + i] = c

def ribbon(g, x, y, kind):     # loose ends of Kaji's headband, fluttering
    if KAJI:
        for i, j, art in {'calm': [(1, 1, 'uuu')], 'up': [(2, 1, 'uu'), (0, 0, 'uu')], 'down': [(2, 1, 'uu'), (1, 2, 'uu'), (0, 3, 'd')],
                          'long': [(-1, 1, 'uuuuu'), (0, 2, 'dd')], 'wave': [(2, 1, 'uu'), (0, 2, 'uu'), (-1, 1, 'd')]}[kind]: blit(g, x + i, y + j, [art])

def top(g, x, y, look='open', ears='up', rib='calm', rows=6):      # head and ears; (0, 8) is the usual place
    h = look if isinstance(look, list) else face(look)
    blit(g, x, y, [r.replace('.uuuk', '....k') for r in h[:rows]]); ribbon(g, x, y, rib)
    if ears == 'back': blit(g, x, y - 5, EARS['back'][1:])
    elif ears:
        for ex, way in zip((5, 10), ears if isinstance(ears, tuple) else (ears, ears)):
            for j, line in enumerate(EAR): blit(g, x + ex + SWAY[way][j], y - 6 + j, [line])
        blit(g, x, y - 1, [".....khhkkkhhkk"])

def trunk(g, x, y, n=6, tail=1):
    if tail is not None: blit(g, x - 4, y + tail, TAIL)
    blit(g, x, y, ["kooooooooook", "kwdowwwwwwwk", "kwoowwwwwwwk"] + ["kwwwwwwwwwwk"] * (n - 5) + ["kwwwwwwwwwsk"] * (n > 4) + ["ksswwwwwwssk"])

def legs(g, y, near, far, first='far'):      # (x, row of the sole) of each leg; y = last row of the body
    for x in range(max(5, min(near[0], far[0])), min(15, max(near[0], far[0]) + 4)): g[y + 1][x] = 'k'
    for (x, sole), c in ((far, 's'), (near, 'w')) if first == 'far' else ((near, 'w'), (far, 's')):
        for j in range(y + 1, sole): blit(g, x, j, ['k' + c * 3 + 'k'])
        blit(g, x, sole, ['kkkkk'])

def body(g, y=8, look='open', ears='up', tail=1, x=0, rib='calm'):      # standing; y = top of the head (lower = shrunk)
    trunk(g, 4, y + 6, 14 - y, tail); legs(g, 19, (4, 21), (11, 21)); blit(g, 11, 20, ['kwwwk']); top(g, x, y, look, ears, rib)

# walking: each leg swings around its place and the body rises when one is in the air
@pose('walk1', 'walk2', 'walk3', 'walk4')
def _(g, i):
    up = i % 2; near, far = [((3, 21), (12, 21)), ((5, 20), (11, 21)), ((6, 21), (10, 21)), ((4, 21), (11, 20))][i]
    trunk(g, 4, 14 - up, 6, 1 - up); legs(g, 19 - up, near, far); top(g, 0, 8 - up, ears='t1' if up else 'up', rib=('calm', 'down', 'calm', 'up')[i])

# hopping: crouch, push, rise stretched, tuck the legs, reach for the floor, squash, straighten up
@pose('hop1')
def _(g): blit(g, 0, 17, SQUASH); top(g, 0, 11, ears='t3', rib='up')
@pose('hop2')
def _(g):
    blit(g, 0, 12, ["......kooooooooook", "...kkkwdowwwwwwwk", "..kwwkwoowwwwwwkkk", "..kwwkwwwwwwwwkwwwk", "...kkwwwwwwwwwwkkk",
                    "....kwwwwwwwwwsk", "...kwwwwwwwwwssk", "..kwwwwwkwwwwkk", ".kwwwwkkwwwwk", ".kkkkk..kkkkk"]); top(g, 2, 6, ears='back', rib='down')
@pose('hop3')
def _(g):
    blit(g, 0, 12, ["......kooooooooook", "....kkkwdowwwwwwkkk", "...kwwkwoowwwwwkwwwk", "...kwwkwwwwwwwwwkkk", "....kkwwwwwwwwwwsk",
                    "...kwwwwwwwwwwssk", "..kwwwwwkwwwwkkk", ".kwwwwkkwwwwk", ".kwwkk.kwwkk", "..kk....kk"]); top(g, 2, 6, ears='back', rib='long')
@pose('hop4')
def _(g):
    blit(g, 0, 13, [".....kooooooooook", "...kkkwdowwwwwwwk", "..kwwkwoowwwwwwwkk", "..kwwkwwwwwwwwwkwwk", "...kkkwwwkkkwwwkkk", ".....kkwwwwwkkwwk", "......kkkkkk..kk"])
    top(g, 1, 7, ears='t2', rib='wave')
@pose('hop5')
def _(g):
    blit(g, 0, 12, [".....kooooooooook", "...kkkwdowwwwwwwkkk", "..kwwkwoowwwwwwwkwwk", "..kwwkwwwwwwwwwwkkk", "...kkkwwwwwwwwwsk", ".....kwwwwwwwwssk",
                    ".....kwwwkkkkwwwk", ".....kwwwk..kwwwk", "......kwwwk..kwwwk", "......kkkkk..kkkkk"]); top(g, 1, 6, ears=('t1', 'f1'), rib='up')
@pose('hop6')
def _(g): blit(g, 0, 17, SQUASH); top(g, 0, 12, 'blink', 'f2', 'down', rows=5)
@pose('hop7')
def _(g): body(g, 7)

# from behind, from the side and from the front: to twirl, turn around and look at whoever is at the computer
@pose('rear')
def _(g):
    body(g, 8, tail=None); blit(g, 4, 15, ["kwwwwwwwwwwk"] * 2); blit(g, 7, 15, [".kkkk", "kwwwwk", "kwwwwk", ".kkkk"])
    blit(g, 0, 8, ["....kuuuuuuuuuuk", "....kuuudduuuuuk", "....kwwwuwuwwwwk", "....kwwuwwwuwwwk"] + ["....kwwwwwwwwwwk"] * 2 if KAJI else ["....kwwwwwwwwwwk"] * 6)
    for y in range(2, 8): g[y] = ['h' if c == 'p' else c for c in g[y]]
@pose('side')
def _(g):
    blit(g, 0, 14, [".....kooooooook", "...kkkoowwwwwwk", "..kwwkwwwwwwwwk", "..kwwkwwwwwwwwk", "...kkkwwwwwwwsk", ".....kswwwwwssk", ".....kkwwwwwkk", ".......kkkkkkk"])
    blit(g, 0, 8, ([".....kuuuuuuvvk", "..uuuuuuuuuuvvk"] if KAJI else [".....kwwwwwwwwk"] * 2) + [".....kwwwwwwewk"] * 2 + [".....kwwwwpwwkk", ".....kwwwwwwwwk"])
    blit(g, 0, 2, ["......kkkk", ".....khhkhk"] + [".....khpkhk"] * 3 + [".....khhkhkkkk"])
FRONT = HEAD[:2] + (["....kwyeywwyeywk"] if KAJI else ["....kwwewwwwewwk"]) * 2 + ["....kwpwwkkwwpwk", "....kwwwwwwwwwwk"]
SMILE = FRONT[:2] + ["....kwwkwwwwkwwk", "....kwkwkwwkwkwk"] + FRONT[4:]
def front(g, look=FRONT, y=8, ears='up'): body(g, y, look, ears, None); blit(g, 4, y + 7, ["kwwwwdowwwwk", "kwwwwoowwwwk"])
@pose('front')
def _(g): front(g)
@pose('fblink')
def _(g): front(g, FRONT[:2] + ["....kwwwwwwwwwwk", "....kwkkwwwwkkwk"] + FRONT[4:])
@pose('hi1', 'hi2')               # waving at you
def _(g, i): front(g, SMILE, ears=('up', 't1')[i]); blit(g, 15, 9 + i, ([".kkk", "kwwwk", "wwwk", "kkk"] if i else ARM_R))
@pose('wave1', 'wave2')           # waving at each other
def _(g, i): body(g, 8, 'happy', ('t1', 'up')[i]); blit(g, 15, 9 + i, ([".kkk", "kwwwk", "wwwk", "kkk"] if i else ARM_R))
@pose('cheer')
def _(g): front(g, SMILE, 7, ('t1', 'f1')); blit(g, 0, 7, [".kk.", "kwwk", ".kwwk", "..kwwk", "...kww"]); blit(g, 15, 7, [".kk.", "kwwk", "wwk.", "wk..", "k..."])

# standing still: breathing, looking around, twitching the ears
@pose('breathe')
def _(g): body(g, 9)
@pose('breathe2')
def _(g): body(g, 9, 'blink')
@pose('twitch2')
def _(g): body(g, 8, ears=None); blit(g, 0, 2, ["...........kk", ".....kkkk.khhk", "....khhhhkkhpk", ".....kkphkkhpk", "......kphkkhpk", ".....khhkkkhhkk"])
@pose('up')
def _(g):
    h = face('open'); body(g, 8, h if KAJI else [h[0], h[2], h[2], h[0], h[4], h[5]], 't2')
@pose('tall1', 'tall2')           # on tiptoe, listening
def _(g, i): body(g, 6, 'back' if i else 'open', ('up', 'f1') if i else 'up')
@pose('happy2')
def _(g): body(g, 9, 'happy', ('t1', 'f1'))
@pose('shake1', 'shake2')         # shaking itself
def _(g, i): body(g, 9, 'blink', 'f2' if i else 't2', x=1 if i else -1, rib='up' if i else 'long')

# grooming: washing the face, washing an ear, scratching with a hind paw
@pose('wash1', 'wash2', 'wash3')
def _(g, i):
    y = (13, 12, 10)[i]; body(g, 9, 'blink', 't1')
    for x in (6, 11): blit(g, x, y, [".kk.", "kwwk"] + ["swws"] * (16 - y))
@pose('earwash1', 'earwash2')
def _(g, i):
    body(g, 9, 'happy', None); blit(g, 0, 3, ["....kk", "...khhk", "...khpk", "....khpk", "....khpk", ".....khhkkkk"])
    blit(g, 12, 7, ["kkkk", "khhk"] + ["khpk"] * (4 - i) + ["khhk", ".kk."]); blit(g, 9, 13 - i, [".kkk", "kwwk", "kwwk", ".ss."]); blit(g, 14, 13 - i, ["kk", "wwk", "wwk", "ss"])
    if i: blit(g, 12, 14, ['rr'])
@pose('scratch1', 'scratch2')
def _(g, i):
    trunk(g, 4, 15, 5, 2); legs(g, 19, (11, 21), (11, 21)); blit(g, 4, 20, ["kkkkkkk"]); top(g, 0, 9, 'happy', (('t3', 't1'), ('t2', 'up'))[i])
    blit(g, 0, 9 + i, [".kkk", "kwwwk", "kwwwk", ".kwwk", ".kwwk", "..kwwk", "..kwwwk", "...kwwwk"])

# sleep: yawning, stretching, lying down awake
@pose('yawn1', 'yawn2')
def _(g, i):
    h = face('blink')
    if i: h[4] = h[4][:9] + 'krrk' + h[4][13:]; h[5] = h[5][:9] + 'krrk' + h[5][13:]
    else: h[4] = h[4][:10] + 'rr' + h[4][12:]
    body(g, 7 if i else 9, h, 't3' if i else 't1')
    if i: blit(g, 1, 9, [".kk", "kwwk", ".kwwk", "..kkk"]); blit(g, 15, 9, [".kk.", "kwwk", "wwk", "kk"])
@pose('stretch')
def _(g):
    blit(g, 0, 8, ["..kk", ".kwwkkkkk", ".kwwkwwwwkk", "..kkwwwwwwwk", "..kwwwwwwwwwk"] + ["..kwwwwwwwwwwk"] * 3 + ["..kwwwwwwwwoow", "..ksswwwwwwoow",
                   "..kwwwkkwwwwww", "..kwwwk.kkkkkkkkkkkk", "..kwwwwk.kwwwwwwwwwk", "..kkkkkk..kkkkkkkkk"]); top(g, 4, 13, 'blink', 'back', 'down')
@pose('loaf')
def _(g):
    L = list(LOAF); L[4:7] = [".kwkwpppwkwewwwewk", "kwwkwwwwwkwewwwewk", "kwwwkkkkkpwwkkwwpk"]
    if KAJI: L[2:4] = ["...kwwwwwwuuvvuuk", "..kwkkkkkuuuvvuuuk"]
    blit(g, 0, H - len(L), L)
@pose('loaf3')                    # lying down, blinking (Kaji only takes the headband off to sleep)
def _(g):
    L = list(LOAF)
    if KAJI: L[2:4] = ["...kwwwwwwuuvvuuk", "..kwkkkkkuuuvvuuuk"]
    blit(g, 0, H - len(L), L)
@pose('loaf2')
def _(g):
    L = LOAF[:3] + ["..kwwwwwwwwwwwwwwk", "..kwwwwwwwwewwwewk", ".kkwwwwwwwwewwwewk", "kwkwwwwwwpwwkkwwpk", "kkooooooooooooook"] + LOAF[8:]
    if KAJI: L[2:4] = ["...kwwwwwwuuvvuuk", "..kwwwwwwuuuvvuuuk"]
    blit(g, 0, H - len(L), L); blit(g, 4, 7, ["..kk", ".khhk", ".khpk", ".khpk", "..khpk", "..khhkk"])

# sitting on the edge of a window, swinging the legs (the bottom 4 rows hang over it)
@pose('sit1', 'sit2', 'sit3', 'sit4')
def _(g, i):
    trunk(g, 4, 12, 5, i != 1); top(g, 0, 6, 'blink' if i == 3 else 'open', 't1' if i == 1 else 'up', 'wave' if i == 1 else 'calm'); i %= 3
    blit(g, 0, 17, [["....kwwwkkkkwwwk", "....kwwwk..kwwwk", "....kwwwk..kwwwk", "....kkkkk..kkkkk"], ["....kwwwkkkkwwwk", "...kwwwk...kwwwk", "..kwwwk.....kwwwk", "..kkkkk.....kkkkk"],
                    ["....kwwwkkkkwwwk", ".....kwwwkkwwwk", "......kwwwkwwk", "......kkkkkkkk"]][i])
# digging: tail up, front paws taking turns
@pose('dig1', 'dig2')
def _(g, i):
    blit(g, 0, 9, ["..kk", ".kwwkkkkkk", ".kwwkwwwwwkk", "..kkwwwwwwwwk"] + ["..kwwwwwwwwww"] * 2 + ["..kwwwwwwwoow"] * 2 + ["..ksswwwwwwww", "..kwwwkkkwwwk", "..kwwwk", "..kwwwwk", "..kkkkkk"])
    blit(g, 10, 18 - i, ["kwwk"] * (2 + i) + [".kk."]); blit(g, 14, 17 + i, ["kwwk"] * (3 - i) + [".kk."]); top(g, 4, 12 + i, 'open' if i else 'blink', 'back' if i else 't3', 'down' if i else 'wave')

# falling and flailing, and being held with the legs swinging
@pose('fall1', 'fall2')
def _(g, i):
    trunk(g, 4, 13, 5, 2 * i); top(g, 0, 7, 'wow', 'up' if i else ('t1', 'f1'), 'wave' if i else 'up')
    blit(g, 0, 18, ["....kkwwkkkkwwkk", ".....kwwk..kwwk", "......kk....kk"] if i else ["....kwwkkkkkkwwk", "...kwwk.....kwwk", "...kkk.......kkk"])
    blit(g, 0, 11 if i else 7, [".kkk", "kwwwk", ".kkww"] if i else ARM_L[:5]); blit(g, 15, 11 if i else 7, ["kkk", "wwwk", "wkk"] if i else [".kk", "kwwk", "kwwk", "wwk", "wk"])
@pose('held1', 'held2')
def _(g, i):
    trunk(g, 4, 14, 5, 1 - i); top(g, 0, 8, 'happy' if i else 'open', rib='calm' if i else 'down')
    blit(g, 0, 19, ["....kkkwwkkkkwwk", "......kwwk..kwwk", ".......kkk...kkk"] if i else ["....kwwkkkkwwkkk", "...kwwk...kwwk", "...kkk....kkk"])

# chewing (with the three sizes of the carrot) and dancing with the arms up
@pose('chew1', 'chew2', 'chew3')
def _(g, i): body(g, 8, face('happy' if i == 1 else 'open')[:4] + ["....kwppwwwwwppk", "....kwwwwwkkwwwk"], 't1'); blit(g, 13, 12, CARROT[i])
@pose('dance3', 'dance4')
def _(g, i):
    body(g, 7, 'happy', 't1' if i else 'f1'); blit(g, 15, 12 if i else 6, ["kk", "wwk", "wk"] if i else ARM_R); blit(g, 0, 6 if i else 12, ARM_L if i else ["..kk", ".kwwk", "..kww"])

if KAJI:
    # ninja run: body forward, arms stretched back. And hand seals
    @pose('run1', 'run2', 'run3', 'run4')
    def _(g, i):
        up = i % 2
        blit(g, 0, 14 - up, [".kkkkkkkooooooooook", "kwwwwwwwdowwwwwwwk", ".kkkkkkkoowwwwwwwk", "..kwwkwwwwwwwwwwk", "..kwwkwwwwwwwwwsk", "...kkkswwwwwwwssk"])
        blit(g, 0, 20 - up, [["...kwwwwkkkkkssssk", "...kkkkk....kkkkkk"], ["......kkwwwkssk", "......kwwwksssk", ".......kkkkkkk"],
                             ["...kssssk.kkkwwwwk", "...kkkkk....kkkkkk"], ["......kksskwwwk", "......ksskkwwwk", ".......kkkkkkk"]][i])
        top(g, 4, 8 - up, ears='back', rib='long' if up else 'wave')
    @pose('seal1', 'seal2')
    def _(g, i): body(g, 9, 'blink', 't1' if i else 'up'); blit(g, 6 if i else 7, 13 + i, [".kkkkkk.", "kwwkkwwk", "kwwkkwwk", ".kkkkkk."] if i else ["..k...", ".kwk..", ".kwk..", "kwwwk.", "kwwwk.", ".kkk.."])

@pose('flower1', 'flower2')       # she picks a flower and smells it; he gives it to her
def _(g, i):
    body(g, 8 + i, 'happy' if i else 'open', 't1' if i else 'up', x=i); blit(g, 15 + i, 9 + i, [".pp.", "pccp", "pccp", ".pp.", "..g.", ".gg.", "..g."]); blit(g, 13, 14 + i, [".kkk", "kwwk", "kwwk", ".kk."])

SETS = {'base': {**build(None), **LIFE}, 'short': build(SHORT), 'long': build(LONG)}

# aura: pixel flames around the rabbit (A = outside, B = inside), 4 frames
AW, AH, AF = 28, 34, 4
def aura(f, kind='flame'):
    out = []
    tops, inner = [], []
    for x in range(AW):
        dx = abs(x - (AW - 1) / 2) / (AW / 2)
        env = max(0, 1 - dx ** 2.2) ** 0.6
        a = (x * 3 + f * 5) % 11; b = (x * 5 + f * 7) % 7
        spike = max(0, 5 - abs(a - 5)) * 1.5 + max(0, 3 - abs(b - 3)) * 0.7
        tops.append(AH - env * (AH - 11) - spike * env); inner.append(AH - env * (AH - 17) - spike * env * 0.7)
    for y in range(AH):
        out.append(''.join('.' if y < tops[x] else 'A' if y < tops[x] + 3 or y < inner[x] else 'B' for x in range(AW)))
    if kind != 'flame':
        g = [list(r) for r in out]
        def dot(x, y, c, r):
            for j in range(-r, r + 1):
                for i in range(-r, r + 1):
                    if i * i + j * j <= r * r + 1 and 0 <= int(x) + i < AW and 0 <= int(y) + j < AH: g[int(y) + j][int(x) + i] = c
        if kind.startswith('tails'):      # energy tails swaying behind
            n = int(kind[5:])
            for i in range(n):
                sp = -1 + 2 * i / (n - 1); pts = []
                for q in range(20):
                    u = q / 19; pts.append((AW / 2 - .5 + sp * 13 * u ** .8 + 1.6 * math.sin(u * 5 + f * math.pi / 2 + i), AH - 5 - (22 - 7 * abs(sp)) * u))
                for x, y in pts: dot(x, y, 'S', 2)
                for x, y in pts: dot(x, y, 'T', 1)
        else:                             # black orbs spinning around
            for i in range(6):
                a = 2 * math.pi * (i / 6 + f / AF / 6); dot(AW / 2 + 11.5 * math.cos(a), AH - 13 + 9 * math.sin(a), 'O', 1)
        out = [''.join(r) for r in g]
    return out

for n, rows in [i for F in SETS.values() for i in F.items()]:
    assert len(rows) == H, (n, len(rows))
    assert all(c == '.' or c in PAL for r in rows for c in r), n
KEYS = ('name', 'set', 'h', 'j', 'q', 'e', 'auraOut', 'auraIn', 'sparks')
SETS = {n: f for n, f in SETS.items() if n == 'base' or any(x[1] == n for x in FORMS)}
json.dump({'w': W, 'h': H, 'palette': PAL, 'sets': SETS,
           'forms': [{**dict(zip(KEYS, f)), 'aura': AURAS[i], 'body': f[10] if len(f) > 10 else {}} for i, f in enumerate(FORMS)],
           'aura': {'w': AW, 'h': AH, 'sets': {k: [aura(f, k) for f in range(AF)] for k in sorted(set(AURAS))}}}, open(sys.argv[1], 'w'), separators=(',', ':'))
if len(sys.argv) > 2:
    from PIL import Image
    def sheet(cells, cols, z, cw, ch, path):
        im = Image.new('RGB', (cols * cw * z, -(-len(cells) // cols) * ch * z), '#59636E')
        for k, layers in enumerate(cells):
            for rows, pal, ox, oy, alpha in layers:
                for y, r in enumerate(rows):
                    for x, c in enumerate(r):
                        if c not in pal: continue
                        X, Y = ((k % cols) * cw + ox + x) * z, ((k // cols) * ch + oy + y) * z
                        col = tuple(int(pal[c][i:i+2], 16) for i in (1, 3, 5)); bg = im.getpixel((X, Y))
                        im.paste(tuple(int(b + (a - b) * alpha) for a, b in zip(col, bg)), (X, Y, X + z, Y + z))
        im.save(path)
    sheet([[(r, PAL, 1, 1, 1)] for r in SETS['base'].values()], 12, 5, W + 2, H + 2, sys.argv[2])
    cells = []
    for i, f in enumerate(FORMS):
        d = dict(zip(KEYS, f)); pal = {**PAL, **{k: d[k] for k in 'hjqe'}, **(f[10] if len(f) > 10 else {})}
        for n in ('stand', 'power', 'leap'):
            cells.append([(aura(i % AF, AURAS[i]), {'A': d['auraOut'], 'B': d['auraIn']}, 0, 0, 0.55),
                          (aura(i % AF, AURAS[i]), {'T': d['h'], 'S': d['j'], 'O': '#15151F'}, 0, 0, 1), (SETS[d['set']][n], pal, (AW - W) // 2, AH - H, 1)])
    order = [cells[i * 3 + j] for j in range(3) for i in range(len(FORMS))]
    sheet(order, len(FORMS), 5, AW + 1, AH + 1, sys.argv[2].replace('.png', '-forms.png'))
