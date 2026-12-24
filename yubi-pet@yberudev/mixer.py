#!/usr/bin/env python3
# The sounds of the fights. Cinnamon only sends names through standard input, and here everything is mixed into a single
# audio stream: one stream per sound used more CPU than the whole fight.
#   punch2 -0.4 0.8 1.05 0    plays sounds/punch2.wav: side (-1 to 1), volume, tone and delay in ms
#   +beam 0 0.6               repeats beam.wav until "-beam" arrives
#   !                         silences everything
# It ends when the input closes and the sounds are over.
import ctypes as C, os, signal, wave
R, N = 24000, 480                       # samples per second and per block (20 ms)
VOLUME, VOICES = 1.0, 14
try:
    import warnings; warnings.simplefilter('ignore')
    from audioop import add, tostereo, ratecv
except ImportError:                     # Python 3.13 no longer ships it: the same, but slower
    from array import array
    def add(a, b, _): return array('h', [max(-32768, min(32767, x + y)) for x, y in zip(array('h', a), array('h', b))]).tobytes()
    def tostereo(s, _, l, r):
        h, o = array('h', s), array('h', bytes(2 * len(s)))
        o[::2] = array('h', [int(v * l) for v in h]); o[1::2] = array('h', [int(v * r) for v in h]); return o.tobytes()
    def ratecv(s, _w, _c, a, b, _s):
        h = array('h', s); return array('h', [h[int(i * a / b)] for i in range(int(len(h) * b / a))]).tobytes(), None


class Mixer:
    def __init__(self, folder, volume=1.0):
        self.volume, self.voices, self.sounds = volume, [], {}
        for f in os.listdir(folder):
            if f.endswith('.wav'):
                with wave.open(f'{folder}/{f}') as w:
                    if (w.getnchannels(), w.getsampwidth(), w.getframerate()) == (1, 2, R): self.sounds[f[:-4]] = w.readframes(w.getnframes())

    def order(self, line):
        name, *p = line.split()
        side, vol, tone, delay = [float(v) for v in p] + [0, 1, 1, 0][len(p):]
        loops, base = name[0] == '+', name.lstrip('+-')
        if name[0] in '-!':              # "-" alone: everything that loops
            for v in self.voices: v['mute'] |= name == '!' or bool(v['loop']) and base in ('', v['loop'])
            return
        if base not in self.sounds: return
        sound = self.sounds[base] if abs(tone - 1) < .01 else ratecv(self.sounds[base], 2, 1, int(R * tone), R, None)[0]
        vol *= self.volume
        if len(self.voices) >= VOICES: next((v for v in self.voices if not v['loop'] and not v['mute']), {})['mute'] = True
        self.voices.append({'sound': sound, 'i': -int(delay * R / 1000) * 2, 'l': vol * min(1, 1 - side), 'r': vol * min(1, 1 + side), 'loop': base if loops else None, 'mute': False})

    def block(self):
        mix, keep, f = bytes(N * 4), [], N * 2
        for v in self.voices:
            i, sound = v['i'], v['sound']; v['i'] += f
            if i + f <= 0:               # still waiting for its turn
                if not v['mute']: keep.append(v)
                continue
            if v['loop']:
                i %= len(sound); p = sound[i:i + f]
                while len(p) < f: p += sound[:f - len(p)]
            else: p = (bytes(-i) + sound[:i + f] if i < 0 else sound[i:i + f]).ljust(f, b'\0')
            if v['mute']:                # fades out in 20 ms, without a click
                q = f // 8; p = b''.join(tostereo(p[k * q:k * q + q], 2, v['l'] * (1 - (k + 1) / 8), v['r'] * (1 - (k + 1) / 8)) for k in range(8))
            else:
                p = tostereo(p, 2, v['l'], v['r'])
                if v['loop'] or v['i'] < len(sound): keep.append(v)
            mix = add(mix, p, 2)
        self.voices = keep
        return mix


class Output:                           # the audio stream, through libpulse (PipeWire serves it too)
    def __init__(self):
        class Format(C.Structure): _fields_ = [('f', C.c_int), ('r', C.c_uint32), ('c', C.c_uint8)]
        class Buffer(C.Structure): _fields_ = [(n, C.c_uint32) for n in ('maximum', 'target', 'prebuffer', 'minimum', 'fragment')]
        p = self.p = C.CDLL('libpulse-simple.so.0'); error = C.c_int(); block, auto = N * 4, 2 ** 32 - 1
        p.pa_simple_new.restype = C.c_void_p
        p.pa_simple_write.argtypes = [C.c_void_p, C.c_char_p, C.c_size_t, C.c_void_p]
        p.pa_simple_drain.argtypes = [C.c_void_p, C.c_void_p]
        self.s = p.pa_simple_new(None, b'Yubi & Kaji', 1, None, b'Fight', C.byref(Format(3, R, 2)), None, C.byref(Buffer(auto, 2 * block, block, block, auto)), C.byref(error))
        if not self.s: raise OSError(error.value)
    def play(self, b):
        if self.p.pa_simple_write(self.s, b, len(b), None) < 0: raise OSError
    def end(self): self.p.pa_simple_drain(self.s, None)


def main():
    signal.alarm(5)                     # if the sound server hangs, this ends by itself after 5 s
    mixer, output = Mixer(os.path.dirname(os.path.abspath(__file__)) + '/sounds', VOLUME), Output()
    os.set_blocking(0, False); rest, is_open, idle = b'', True, 0
    while (is_open or mixer.voices) and idle < 1500:         # 30 s without orders: somebody forgot about it
        try: d = os.read(0, 4096) if is_open else None
        except BlockingIOError: d = None
        idle = 0 if d else idle + 1
        if d == b'': is_open = False; mixer.order('-')       # with nobody left to stop them, nothing loops
        elif d:
            *lines, rest = (rest + d).split(b'\n')
            for l in lines:
                try: mixer.order(l.decode())
                except Exception: pass                      # a broken order does not end the sounds
        output.play(mixer.block()); signal.alarm(5)
    output.end()


if __name__ == '__main__':
    try: main()
    except (OSError, KeyboardInterrupt): pass            # no audio: the fight goes on in silence
