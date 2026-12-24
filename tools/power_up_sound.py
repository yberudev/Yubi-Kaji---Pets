# The sound of the transformation, synthesized from scratch: energy rising for 1.5 s, an explosion
# and a shiny tail. Usage: python3 tools/power_up_sound.py power-up.wav
# Then: ffmpeg -y -i power-up.wav -c:a libvorbis -q:a 4 yubi-pet@yberudev/power-up.ogg
import math, random, struct, sys, wave
random.seed(5); SR = 44100; T = 1.5; N = int(SR * 2.9); out = [0.0] * N; ph = ph2 = lp = lp2 = 0.0
for i in range(N):
    t = i / SR; n = random.uniform(-1, 1)
    if t < T:                                   # charging: a rising tone and breath, trembling faster and faster
        k = t / T; f = 90 + 620 * k * k; ph += f / SR; ph2 += f * 1.505 / SR
        trem = 0.7 + 0.3 * math.sin(2 * math.pi * (9 + 22 * k) * t)
        a = 0.06 + 0.12 * k + 0.25 * k * k; lp += a * (n - lp)
        tri = 2 * abs(2 * (ph % 1) - 1) - 1
        out[i] = (0.45 * tri + 0.18 * math.sin(2 * math.pi * ph2) + 0.8 * lp) * trem * (0.15 + 0.85 * k) * min(1, (T - t) / 0.01 + 0.2)
    else:                                       # explosion + tail
        u = t - T; lp2 += (0.35 * math.exp(-u / 0.25) + 0.03) * (n - lp2)
        boom = math.sin(2 * math.pi * (45 * u + 8 * (1 - math.exp(-u / 0.06)))) * math.exp(-u / 0.32)
        ring = sum(math.sin(2 * math.pi * f * u) for f in (784, 1175, 1568)) / 3
        out[i] = 1.2 * boom + 1.3 * lp2 * math.exp(-u / 0.35) + 0.22 * ring * math.exp(-u / 0.4) * (0.7 + 0.3 * math.sin(2 * math.pi * 11 * u))
        out[i] *= min(1, (N - i) / (0.2 * SR))
g = 0.5 / max(map(abs, out))
with wave.open(sys.argv[1], 'w') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(b''.join(struct.pack('<h', int(x * g * 32767)) for x in out))
