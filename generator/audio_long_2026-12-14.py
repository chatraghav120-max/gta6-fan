"""Music bed + voiceover mix for a long GTA 6 Insider video.
Reads timing.json and vo_<key>.wav from OUT, writes mix.wav (stereo 44.1k).
Original synthesized music only."""
import numpy as np, wave, json, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/gta/long_recap"
SR = 44100
timing = json.load(open(f"{OUT}/timing.json"))
keys = list(timing.keys())
LEAD = 0.35
total = sum(timing.values())
n = int(SR * total); out = np.zeros(n); vo = np.zeros(n)
rng = np.random.default_rng(61)

def add(buf, sig, start):
    i = int(start * SR); j = min(len(buf), i + len(sig))
    if 0 <= i < len(buf): buf[i:j] += sig[: j - i]

def env(d, a=0.005, r=6):
    m = int(d * SR); e = np.ones(m); ai = max(1, int(a * SR))
    e[:ai] = np.linspace(0, 1, ai); e *= np.exp(-np.linspace(0, 1, m) * r); return e

def mtof(m): return 440 * 2 ** ((m - 69) / 12)

# ---- music: mellow synthwave loop ----
BPM = 116; beat = 60 / BPM
kt = np.arange(int(0.35 * SR)) / SR
kick = np.sin(2 * np.pi * (48 + 110 * np.exp(-kt * 30)) * kt) * np.exp(-kt * 9) * 0.8
hat = rng.standard_normal(int(0.04 * SR)) * np.exp(-np.linspace(0, 8, int(0.04 * SR))) * 0.12
clap = rng.standard_normal(int(0.16 * SR)) * np.exp(-np.linspace(0, 10, int(0.16 * SR))) * 0.25
prog = [45, 41, 48, 43]  # Am, F, C, G (news desk drive)
k = 0; tt = 0.0
while tt < total:
    bar = int(k / 4) % 4; root = prog[bar]
    add(out, kick, tt); add(out, hat, tt + beat / 2)
    if k % 2 == 1: add(out, clap, tt)
    for s in (0, beat / 2):
        d = beat / 2; m = int(d * SR); x = np.arange(m) / SR
        add(out, (2 * ((x * mtof(root)) % 1) - 1) * env(d, r=3) * 0.18, tt + s)
    if k % 4 == 0:  # pad chord each bar
        d = beat * 4; m = int(d * SR); x = np.arange(m) / SR
        pad = sum(np.sin(2 * np.pi * mtof(root + 24 + iv) * x) for iv in ((0, 3, 7) if bar == 0 else (0, 4, 7)))
        a = np.minimum(1, x / 0.3) * np.minimum(1, (d - x) / 0.4)
        add(out, pad * a * 0.05, tt)
    for q in range(4):
        fa = mtof(root + 36 + [0, 3, 7, 10][q]); d = beat / 4; m = int(d * SR); x = np.arange(m) / SR
        add(out, np.sin(2 * np.pi * fa * x) * env(d, r=6) * 0.035, tt + q * d)
    tt += beat; k += 1

# whoosh at each scene cut
starts = np.cumsum([0] + [timing[k] for k in keys[:-1]])
for c in starts[1:]:
    m = int(0.45 * SR)
    w = rng.standard_normal(m) * np.sin(np.linspace(0, np.pi, m)) * 0.22
    add(out, w, c - 0.25)

# ---- voice ----
for key, st in zip(keys, starts):
    with wave.open(f"{OUT}/vo_{key}.wav") as w:
        sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    if w.getnchannels() == 2: x = x[::2]
    # resample to 44.1k (linear)
    tnew = np.arange(int(len(x) * SR / sr)) / SR
    x = np.interp(tnew, np.arange(len(x)) / sr, x)
    add(vo, x, st + LEAD)

vo = vo / (np.max(np.abs(vo)) + 1e-9) * 0.9
# ducking: music lower while the voice is active
act = np.convolve(np.abs(vo), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
duck = np.where(act > 0.01, 0.22, 0.55)
duck = np.convolve(duck, np.ones(int(0.15 * SR)) / int(0.15 * SR), mode="same")
music = out / (np.max(np.abs(out)) + 1e-9)
mix = vo + music * duck
fade = int(1.5 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
mix = mix / np.max(np.abs(mix)) * 0.89
st = (np.stack([mix, mix], 1) * 32767).astype(np.int16)
with wave.open(f"{OUT}/mix.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
print("mix", round(total, 2), "s")
