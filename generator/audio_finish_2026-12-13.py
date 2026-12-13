import numpy as np, wave
np.random.seed(13)
SR = 44100; DUR = 32.0; BPM = 122
n = int(SR * DUR); t = np.arange(n) / SR
out = np.zeros(n)
beat = 60 / BPM
def add(sig, start):
    i = int(start * SR); j = min(n, i + len(sig))
    if i < n: out[i:j] += sig[: j - i]
def env(d, a=0.005, r=None):
    m = int(d * SR); e = np.ones(m)
    ai = int(a * SR); e[:ai] = np.linspace(0, 1, ai)
    e *= np.exp(-np.linspace(0, 1, m) * (r or 6)); return e
# kick
kt = np.arange(int(0.35 * SR)) / SR
kick = np.sin(2 * np.pi * (50 + 120 * np.exp(-kt * 30)) * kt) * np.exp(-kt * 9) * 0.9
# hat
hat = np.random.randn(int(0.05 * SR)) * np.exp(-np.linspace(0, 8, int(0.05 * SR))) * 0.18
# snare/clap
cl = np.random.randn(int(0.18 * SR)) * np.exp(-np.linspace(0, 10, int(0.18 * SR))) * 0.35
bassnotes = [45, 41, 36, 43]  # A F C G: upbeat "victory lap" synthwave
def mtof(m): return 440 * 2 ** ((m - 69) / 12)
k = 0; tt = 0.0
while tt < DUR:
    add(kick, tt)
    add(hat, tt + beat / 2)
    if k % 2 == 1: add(cl, tt)
    bar = int(k / 4) % 4
    f = mtof(bassnotes[bar])
    for s in (0, beat / 2):
        d = beat / 2; m = int(d * SR); x = np.arange(m) / SR
        saw = 2 * ((x * f) % 1) - 1
        add(saw * env(d, r=3) * 0.22, tt + s)
    # arp
    if tt > 3.4:
        for q in range(4):
            fa = mtof(bassnotes[bar] + 24 + [0, 7, 12, 15][q]); d = beat / 4; m = int(d * SR); x = np.arange(m) / SR
            add(np.sign(np.sin(2 * np.pi * fa * x)) * env(d, r=5) * 0.05, tt + q * d)
    tt += beat; k += 1
# dings at counter ends and whooshes at scene cuts
cuts = [0, 3.5, 9.0, 14.5, 19.0, 23.5, 28.0]
for c in cuts:
    m = int(0.4 * SR); w = np.random.randn(m) * np.sin(np.linspace(0, np.pi, m)) * 0.25
    add(w, max(0, c - 0.2))
def ding(at, f=1318):
    m = int(0.6 * SR); x = np.arange(m) / SR
    add((np.sin(2 * np.pi * f * x) + 0.5 * np.sin(2 * np.pi * f * 2 * x)) * np.exp(-x * 6) * 0.3, at)
for at in [0.8, 1.4] + [3.8 + 0.27 * i for i in range(6)] + [14.8 + 0.45 * i for i in range(5)] + [19.3 + 0.25 * i for i in range(6)] + [24.5 + 0.2 * i for i in range(7)]: ding(at, 1760)
# sparkle chimes on offbeats
def chime(f):
    m = int(0.25 * SR); x = np.arange(m) / SR
    return (np.sin(2 * np.pi * f * x) + 0.3 * np.sin(2 * np.pi * 3 * f * x)) * np.exp(-x * 14) * 0.07
tb = 3.5; q = 0
while tb < DUR - 1:
    if q % 2 == 0: add(chime(mtof([81, 84, 88, 86][(q // 2) % 4])), tb + 3 * beat / 4)
    tb += beat; q += 1
# brassy fanfare chord on the hook reveal
for f0 in (mtof(69), mtof(73), mtof(76), mtof(81)):
    m = int(1.6 * SR); x = np.arange(m) / SR
    saw = 2 * ((x * f0) % 1) - 1
    add(saw * np.minimum(x / 0.05, 1) * np.exp(-x * 1.5) * 0.06, 1.4)
# end fade
fade = int(1.0 * SR); out[-fade:] *= np.linspace(1, 0, fade)
out = out / np.max(np.abs(out)) * 0.89
st = (np.stack([out, out], 1) * 32767).astype(np.int16)
with wave.open("/home/claude/gta/finish_out/music.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
