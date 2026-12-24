# The sounds of the fights, synthesized from scratch in the style of old game consoles: square and
# triangle waves, and "stepped" noise (a random value, repeated for a few samples).
# Usage: python3 tools/fight_sounds.py yubi-pet@yberudev/sounds
# Each sound becomes a 24 kHz mono .wav with its volume already set (the peak, in the SOUNDS table), ready for mixer.py.
# power.wav is the usual sound of the transformation (tools/power_up_sound.py), converted by ffmpeg.
import math, os, random, struct, subprocess, sys, wave
R = 24000
sin, exp, pi = math.sin, math.exp, math.pi

def tri(p): return 4 * abs((p % 1) - .5) - 1
def sq(p, d=.5): return 1. if p % 1 < d else -1.
def glide(a, b, k): return a * (b / a) ** k            # from a to b, in equal musical intervals
def dec(t, d): return exp(-t / d)

def sound(ms, f):                                           # f(t, k) → sample; t in seconds, k from 0 to 1
    n = int(R * ms / 1000); return [f(i / R, i / n) for i in range(n)]

class Osc:                                                  # oscillator that keeps its phase: the frequency can change freely
    def __init__(s, w=tri): s.p = 0; s.w = w
    def __call__(s, f, *a): s.p += f / R; return s.w(s.p, *a)

class Steps:                                                # console noise: the lower the rate, the deeper it sounds
    def __init__(s, seed): s.r = random.Random(seed); s.p = 1; s.v = 0
    def __call__(s, f):
        s.p += f / R
        if s.p >= 1: s.p %= 1; s.v = s.r.uniform(-1, 1)
        return s.v

class Filter:                                               # low-pass, band-pass and high-pass at the same time
    def __init__(s, q=.8): s.l = s.b = 0; s.q = q
    def __call__(s, x, f):
        g = 2 * sin(pi * min(f, 3800) / R / 2)
        for _ in range(2): s.l += g * s.b; h = x - s.l - s.q * s.b; s.b += g * h
        return s.l, s.b, h

def punch(ms, n0, n1, nd, t0, t1, td, seed, crack=0):       # a crack of noise, a deep thump and some body in the mids
    N, O, M, F = Steps(seed), Osc(), Osc(), Filter(1.1)       # (the mids are what laptop speakers can play)
    def f(t, k):
        x = .75 * N(glide(n0, n1, min(1, t / nd / 3))) * dec(t, nd)
        if crack and t > crack: x += .5 * N(n0) * dec(t - crack, nd * .5)
        w = glide(t0, t1, min(1, t / td / 2)); e = min(1, t / .001)
        return F(x, 3600)[0] + (.9 * O(w) * dec(t, td) + .8 * M(w * 2.7) * dec(t, td * .55)) * e
    return sound(ms, f)

def wind(ms, a, b, c, seed, q=.55):                         # a gust passing by: rises and falls
    r, F = random.Random(seed), Filter(q)
    return sound(ms, lambda t, k: F(r.uniform(-1, 1), glide(a, b, k * 2) if k < .5 else glide(b, c, k * 2 - 1))[1] * sin(pi * k) ** 1.5)

def block():                                                # guard: short metal
    A, B, N = Osc(), Osc(), Steps(3)
    return sound(120, lambda t, k: (.6 * A(1180) + .45 * B(1790)) * dec(t, .026) + .5 * N(9000) * dec(t, .006))

def zip_():                                                 # teleport: three steps up
    O, F = Osc(sq), Filter(1.2)
    return sound(135, lambda t, k: F(O([620, 930, 1395, 1860][min(3, int(k * 4))], .25), 3400)[0] * (1 - k) ** .8)

def launch():                                               # thrown through the air: falling whistle
    O = Osc()
    return sound(420, lambda t, k: O(glide(980, 300, k) * (1 + .03 * sin(2 * pi * 17 * t))) * min(1, t / .02) * (1 - k) ** .7)

def slam():                                                 # flattened on the floor: a boom and little stones falling
    N, O, F, r = Steps(8), Osc(), Filter(1.), random.Random(9)
    stones = [(r.uniform(.14, .6), r.uniform(.25, .8), r.uniform(700, 1900)) for _ in range(13)]; P = [Osc() for _ in stones]
    def f(t, k):
        x = F(N(glide(5200, 420, min(1, t / .35))) * dec(t, .15), 2600)[0] + 1.1 * O(glide(150, 46, min(1, t / .25))) * dec(t, .19)
        for (s, v, q), p in zip(stones, P):
            if s < t < s + .05: x += .28 * v * (1 - t) * p(q) * dec(t - s, .012)
        return x
    return sound(720, f)

def wall():                                                 # against the side of the screen: rattling sheet metal
    N, A, B, O, F = Steps(12), Osc(), Osc(), Osc(), Filter(1.)
    return sound(480, lambda t, k: F(N(glide(6500, 1200, min(1, t / .1))) * dec(t, .05), 3300)[0] + .9 * O(glide(170, 62, min(1, t / .15))) * dec(t, .1)
               + (.32 * A(311) + .26 * B(466)) * (.6 + .4 * sin(2 * pi * 27 * t)) * dec(t, .13))

def charge(ms, a, b):                                       # gathering energy: rises and trembles more and more
    O, Q, r, F, ph = Osc(), Osc(sq), random.Random(4), Filter(.7), [0]
    def f(t, k):
        ph[0] += (8 + 20 * k) / R; w = glide(a, b, k ** 1.3)
        return (.7 * O(w) + .13 * Q(w * 1.5, .25) + .55 * F(r.uniform(-1, 1), glide(400, 2800, k))[1]) * (.62 + .38 * sin(2 * pi * ph[0])) * (.12 + .88 * k ** 1.4) * min(1, (1 - k) * 40)
    return sound(ms, f)

def loop(xs, ms):                                           # makes the sound loop without a click: blends the end into the beginning
    n = int(R * ms / 1000); m = len(xs) - n
    return [xs[i] * (i / m) + xs[n + i] * (1 - i / m) if i < m else xs[i] for i in range(n)]

def beam():                                                 # continuous beam (loops)
    A, B, C, N, F = Osc(sq), Osc(sq), Osc(), Steps(21), Filter(.9)
    def f(t, k):
        x = .4 * A(100 + 2.5 * sin(2 * pi * 5 * t), .3) + .3 * B(151, .2) + .35 * C(300) + .5 * N(5200)
        return F(x * (.8 + .2 * sin(2 * pi * 25 * t)), 1900 + 700 * sin(2 * pi * 7.5 * t))[0]
    return loop(sound(480, f), 400)

def spark():                                                # short electric shock
    O, N, F = Osc(sq), Steps(31), Filter(1.)
    return sound(95, lambda t, k: F(.6 * O(glide(1500, 380, k) * (1 + .5 * sin(2 * pi * 90 * t)), .3) + .6 * N(8000), 3300)[0] * dec(t, .028))

def explode(ms, d, a, seed):                                # blast: noise that gets deeper and deeper
    N, M, O, F, G = Steps(seed), Steps(seed + 1), Osc(), Filter(1.), Filter(.9)
    return sound(ms, lambda t, k: (F(N(glide(9000, 260, min(1, t / d / 2.4))) * dec(t, d), 3000)[0] + .8 * G(M(2400) * dec(t, d * .7), 620)[0]
               + 1.1 * O(glide(a, 34, min(1, t / d / 1.3))) * dec(t, d * .9)) * min(1, (1 - k) * 8))

def poof():                                                 # smoke
    r, F = random.Random(41), Filter(.9)
    return sound(190, lambda t, k: F(r.uniform(-1, 1), glide(1700, 420, k))[0] * min(1, t / .007) * dec(t, .05))

def shot():                                                 # little carrot
    O, F = Osc(sq), Filter(1.2)
    return sound(140, lambda t, k: F(O(glide(1250, 300, k ** .7), .5), 2900)[0] * (1 - k) ** 1.2)

def shuriken():                                             # spinning metal star
    A, B, r, F = Osc(), Osc(), random.Random(51), Filter(.35)
    return sound(170, lambda t, k: ((.5 * A(2350) + .4 * B(3140)) * dec(t, .05) + 1.1 * F(r.uniform(-1, 1), 3300)[1] * dec(t, .045)) * (.55 + .45 * sin(2 * pi * 42 * t)))

def knock():                                                # log
    return sound(130, lambda t, k: (sin(2 * pi * 760 * t) * dec(t, .02) + .55 * sin(2 * pi * 1210 * t) * dec(t, .013) + .5 * sin(2 * pi * 330 * t) * dec(t, .03)) * min(1, t / .0006))

def whirl():                                                # ear hurricane
    r, F, O, ph = random.Random(61), Filter(.45), Osc(), [0]
    def f(t, k):
        ph[0] += (5 + 8 * k) / R; g = .5 + .5 * sin(2 * pi * ph[0])
        return (F(r.uniform(-1, 1), 500 + 1500 * g + 600 * k)[1] * (.5 + .5 * g) + .3 * O(glide(190, 520, k))) * min(1, t / .06, (1 - k) * 6)
    return sound(820, f)

def bounce():                                               # bounce: a spring
    O = Osc()
    return sound(260, lambda t, k: O((glide(170, 540, k * 2.2) if k < .45 else glide(540, 330, (k - .45) / .55)) * (1 + .06 * sin(2 * pi * 24 * t))) * min(1, t / .004) * (1 - k) ** 1.1)

def chord(notes, d, duty=.25):                              # soft chord of square waves
    O, F = [Osc(sq) for _ in notes], Filter(1.1)
    return lambda t: F(sum(o(n * (1 + .004 * sin(2 * pi * 5.5 * t)), duty) for o, n in zip(O, notes)) / len(notes), 700 + 2400 * dec(t, d))[0] * dec(t, d) * min(1, t / .003)

def banner():                                               # the anime banner slides in: a swoosh and a chord
    v, a = wind(260, 500, 2800, 900, 71), chord((220, 329.6, 440), .16)
    return sound(520, lambda t, k: (1.1 * v[int(t * R)] if t < .259 else 0) + (.9 * a(t - .11) if t > .11 else 0))

def fight():                                                # FIGHT!: two band hits and a cymbal
    a, b, N, F = chord((293.7, 440, 587.3), .07), chord((349.2, 523.3, 698.5), .3), Steps(81), Filter(.8)
    return sound(950, lambda t, k: ((a(t) if t < .15 else 1.1 * b(t - .15)) + (.35 * F(N(9500), 3500)[2] * dec(t - .15, .16) if t > .15 else 0)) * min(1, (1 - k) * 10))

def combo():                                                # hit counter
    O, F = Osc(sq), Filter(1.2)
    return sound(300, lambda t, k: F(O((784, 988, 1175, 1568)[min(3, int(t / .05))], .5), 2600)[0] * (.9 if t < .15 else dec(t - .15, .05)))

def victory():                                              # fanfare
    M = [(0, .1, 392), (.12, .1, 392), (.24, .2, 523.3), (.46, .1, 659.3), (.58, .1, 587.3), (.70, .1, 659.3), (.82, .75, 784)]
    H = [(0, .1, 261.6), (.12, .1, 261.6), (.24, .2, 329.6), (.46, .1, 392), (.58, .1, 392), (.70, .1, 392), (.82, .75, 523.3)]
    B = [(0, .2, 130.8), (.24, .2, 130.8), (.46, .1, 98), (.58, .2, 98), (.82, .75, 130.8)]
    voices = [(M, Osc(sq), .5, .25), (H, Osc(sq), .3, .5), (B, Osc(), .7, None)]; N, F = Steps(91), Filter(1.1)
    def f(t, k):
        x = 0
        for notes, o, v, d in voices:
            for s, l, n in notes:
                if s <= t < s + l + .05:
                    e = min(1, (t - s) / .004) * (1 if t < s + l else max(0, 1 - (t - s - l) / .05)) * (.65 + .35 * dec(t - s, .08))
                    n *= 1 + (.006 * sin(2 * pi * 6 * t) if l > .5 and t - s > .2 else 0); x += v * e * (o(n, d) if d else o(n)); break
        for s in (0, .24, .46, .70, .82):
            if s <= t < s + .08: x += .25 * N(7000) * dec(t - s, .02)
        return F(x, 3000)[0] * min(1, (1 - k) * 12)
    return sound(1720, f)

def chime():                                                # silence... and a sparkle
    return sound(620, lambda t, k: sum(v * sin(2 * pi * f * t) * dec(t, d) for f, v, d in ((1568, .6, .2), (3151, .3, .11), (4390, .16, .06))) * min(1, t / .002) * min(1, (1 - k) * 8))

def slash():                                                # they cross at the speed of light
    r, F, A = random.Random(101), Filter(.3), Osc()
    return sound(300, lambda t, k: (F(r.uniform(-1, 1), glide(1500, 3700, min(1, k * 1.8)))[1] + .22 * A(glide(1500, 2700, min(1, k * 2)))) * (sin(pi * min(1, k * 2.4) / 2) ** 2) * (1 - k) ** 1.4)

SOUNDS = {     # name: (sound, peak)
 'punch1': (lambda: punch(95, 9000, 3200, .018, 300, 120, .032, 1), .267), 'punch2': (lambda: punch(190, 7500, 1700, .036, 235, 78, .062, 2), .334),
 'punch3': (lambda: punch(440, 6500, 700, .085, 190, 50, .13, 5, .035), .34), 'block': (block, .176),
 'swish': (lambda: wind(170, 800, 3000, 1100, 6), .045), 'whoosh': (lambda: wind(330, 420, 2000, 600, 7), .058), 'zip': (zip_, .075), 'launch': (launch, .046),
 'slam': (slam, .304), 'wall': (wall, .31), 'charge': (lambda: charge(1100, 110, 700), .106), 'beam': (beam, .119), 'spark': (spark, .123),
 'explode': (lambda: explode(1250, .3, 125, 13), .283), 'poof': (poof, .154), 'shot': (shot, .064), 'shuriken': (shuriken, .106), 'knock': (knock, .365),
 'whirl': (whirl, .086), 'bounce': (bounce, .11), 'banner': (banner, .147), 'fight': (fight, .171), 'combo': (combo, .037),
 'victory': (victory, .159), 'chime': (chime, .062), 'slash': (slash, .101),
}
if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True)
    for name, (f, peak) in SOUNDS.items():
        if len(sys.argv) > 2 and name not in sys.argv[2:]: continue
        x = f(); m = sum(x) / len(x); x = [v - m for v in x] if name != 'beam' else x
        fade = min(len(x), 72)
        if name != 'beam': x = x[:-fade] + [v * (1 - i / fade) for i, v in enumerate(x[-fade:])]
        g = peak / max(map(abs, x)) * 32767
        with wave.open(f'{sys.argv[1]}/{name}.wav', 'w') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes(b''.join(struct.pack('<h', int(v * g)) for v in x))
    if len(sys.argv) < 3 or 'power' in sys.argv[2:]:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{sys.argv[1]}/../power-up.ogg', '-ar', str(R), '-ac', '1', '-c:a', 'pcm_s16le', '-fflags', '+bitexact', '-map_metadata', '-1', f'{sys.argv[1]}/power.wav'], check=True)
