"""GTA 6 Insider - long video: 10 GTA 6 easter eggs players found (16:9, voiceover, original graphics only).
Usage: python3 long_easter_eggs_2026-12-10.py tts | stills | render <scene_key> | list
"""
import subprocess, os, math, sys, json, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 30
OUT = "/home/claude/gta/long_ee"
os.makedirs(OUT, exist_ok=True)
VOICE = "/home/claude/voices/en-us-ryan-high.onnx"
ANTON_DIR = "/usr/share/fonts/truetype/google-fonts/ofl/anton/"
ANTON = ANTON_DIR + [f for f in os.listdir(ANTON_DIR) if f.endswith(".ttf")][0]
INTER = "/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf"
INTER_M = "/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

# secrets palette: magenta + lime + electric cyan on deep violet
PINK, ORANGE, TEAL, WHITE, YELLOW = (240, 50, 200), (140, 255, 90), (70, 230, 255), (255, 255, 255), (255, 225, 60)
BG_TOP, BG_BOT = (16, 8, 46), (60, 14, 90)
DARK = (14, 4, 30)
SRC = "Sources: TheGamer, The Loadout, vice-city.app"

# ---------------- script ----------------
SCENES = [
    dict(key="00", kind="hook", emoji="🔍",
         vo="Leonida is hiding way more than you think. Killer clowns, ninja turtles, and a dog on a jet ski. Here are ten GTA 6 easter eggs players have found so far. Number five is my favorite."),
    dict(key="01", n=1, title="THE CLOWN ELEVATOR", emoji="🎈", foot="Sources: The Loadout, vice-city.app",
         lines=["Haymarket Building, Ocean Beach", "Late at night: red balloon + clown music", "Ride the lift... if you dare"],
         vo="Number one. The clown elevator. Head to the Haymarket Building late at night. Look for an out of order sign, a red balloon, and creepy clown music. Step into the lift, and a Pennywise style clown is waiting for you."),
    dict(key="02", n=2, title="SEWER TURTLES", emoji="🐢", foot="Sources: TheGamer, The Loadout",
         lines=["Near Lake Tallaloko, after dark", "A green glow in the sewers", "Four turtles, a rat... and pizza"],
         vo="Number two. Sewer turtles. Near Lake Tallaloko after dark, follow a green glow into the sewers. You'll find four little turtles, a rat, and a stack of pizza boxes. Get too close and they bolt."),
    dict(key="03", n=3, title="THE INVISIBLE BLOCK", emoji="🍄", foot=SRC,
         lines=["On top of some old ruins", "Hit the floating block", "Unlocks plumber-style caps"],
         vo="Number three. The invisible block. On top of some old ruins out in the country, there's a floating block with no question mark. Hit it, and you unlock red and green plumber caps for Jason and Lucia. Very Mario."),
    dict(key="04", n=4, title="A REAL EASTER EGG", emoji="🥚", foot=SRC,
         lines=["Bird's nest on a tall tower", "Near a graveyard outside Hamlet", "Throw it... SPLAT on a car"],
         vo="Number four. An actual easter egg. Climb a tall tower near a graveyard outside Hamlet. In a bird's nest at the top sits a giant painted egg. Pick it up, throw it off, and watch it splat on a passing car."),
    dict(key="05", n=5, title="THE JET SKI DOG", emoji="🐕", foot=SRC,
         lines=["Stranded out at sea?", "A dog on a jet ski comes to save you", "Ride along to a secret spot"],
         vo="Number five, my favorite. The jet ski dog. Get stranded out in the ocean long enough, and a dog on a jet ski shows up to rescue you. Ride along, and it takes you somewhere special."),
    dict(key="06", n=6, title="GHOST LIGHTHOUSE", emoji="👻", foot=SRC,
         lines=["Climb the lighthouse at night", "Two ghost keepers fight", "Quest leads to a cursed knife"],
         vo="Number six. The ghost lighthouse. Climb the lighthouse at night and you'll see the ghosts of two keepers fighting. Keep investigating, and the trail leads to a legendary cursed knife."),
    dict(key="07", n=7, title="DEXTER'S APARTMENT", emoji="🩸", foot=SRC,
         lines=["Washington Beach apartment", "Check the roof", "Gloves, tools... a full kit"],
         vo="Number seven. Dexter's apartment. Over on Washington Beach there's an apartment that looks a lot like a certain TV blood expert's place. Go up to the roof and you'll find his whole kit. Gloves, tools, everything."),
    dict(key="08", n=8, title="FAST & FURIOUS CAR", emoji="🏎️", foot="Sources: TheGamer, vice-city.app",
         lines=["Green Maibatsu Penumbra FF", "In a mansion garage on Vespucci", "Players say: Fast & Furious nod"],
         vo="Number eight. The Fast and Furious car. In a mansion garage on Vespucci, there's a green Maibatsu Penumbra F F. Players say it's a nod to the famous green street racer from the first movie."),
    dict(key="09", n=9, title="LOS SANTOS ON GPS", emoji="🛥️", foot="Sources: The Loadout, vice-city.app",
         lines=["Look at the GPS on Jason's boat", "It shows part of the Los Santos map", "THEORY: Michael's old yacht?"],
         vo="Number nine. Los Santos on the GPS. Check the screen on Jason's boat. It shows part of the Los Santos map from GTA 5. Fan theory: this could be the yacht Michael lost. That's a theory, not confirmed."),
    dict(key="10", n=10, title="THE WADE PODCAST", emoji="🎙️", foot="Sources: The Loadout, vice-city.app",
         lines=["A true crime podcast in Leonida", "Talks about Michael and Franklin", "And yes, Wade is in it"],
         vo="And number ten. The Wade podcast. A true crime podcast in Leonida talks about Michael, Franklin, and the banks they hit. And yes, Wade from GTA 5 shows up too."),
    dict(key="11", kind="cta", emoji="👇",
         vo="Which easter egg did you find first? Comment below, and subscribe to GTA 6 Insider for new GTA 6 videos every day."),
]
N_TOTAL = max(s.get("n", 0) for s in SCENES)

LEAD = 0.35   # voice starts this long after scene start
TAIL = 0.9    # breathing room after voice

# ---------------- helpers ----------------
_fc = {}
def font(path, size):
    size = max(8, int(size)); k = (path, size)
    if k not in _fc: _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]

def ease_out_back(t):
    t = min(max(t, 0), 1); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2

def ease_out(t):
    t = min(max(t, 0), 1); return 1 - (1 - t) ** 3

_ec = {}
def emoji_img(ch, size):
    if ch not in _ec:
        f = ImageFont.truetype(EMOJI, 109)
        im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((4, 4), ch, font=f, embedded_color=True)
        _ec[ch] = im.crop(im.getbbox())
    base = _ec[ch]
    s = size / max(base.size)
    return base.resize((max(1, int(base.width * s)), max(1, int(base.height * s))), Image.LANCZOS)

# ---------------- background ----------------
HORIZON = 820
SUN_X, SUN_R = 1440, 300

def make_bg():
    g = np.linspace(0, 1, H)[:, None]
    arr = (np.array(BG_TOP)[None, None, :] * (1 - g[..., None]) + np.array(BG_BOT)[None, None, :] * g[..., None])
    arr = np.repeat(arr, W, axis=1).astype(np.uint8)
    img = Image.fromarray(arr, "RGB"); d = ImageDraw.Draw(img)
    cx, cy, r = SUN_X, HORIZON, SUN_R
    for y in range(cy - r, cy + 1):
        t = (y - (cy - r)) / r
        col = tuple(int(YELLOW[i] * (1 - t) + PINK[i] * t) for i in range(3))
        dx = int(math.sqrt(max(r * r - (y - cy) ** 2, 0)))
        band = (y - (cy - r))
        if t > 0.45 and (band // 14) % 2 == 1 and (band % 14) < 2 + int(10 * (t - 0.45)):
            continue
        d.line([(cx - dx, y), (cx + dx, y)], fill=col)
    # faint stars
    rng = np.random.default_rng(4)
    for _ in range(90):
        x, y = rng.integers(0, W), rng.integers(0, HORIZON - 340)
        d.point((int(x), int(y)), fill=(200, 170, 230))
    return img
BG = make_bg()

def draw_grid(img, t):
    d = ImageDraw.Draw(img)
    d.rectangle([0, HORIZON, W, H], fill=(18, 6, 34))
    col = (150, 50, 210)
    for i in range(-24, 25):
        d.line([(W / 2 + i * 60, HORIZON), (W / 2 + i * 420, H)], fill=col, width=2)
    off = (t * 1.0) % 1.0
    for k in range(9):
        z = (k + off) / 9
        y = HORIZON + (H - HORIZON) * (z ** 2.2)
        d.line([(0, y), (W, y)], fill=col, width=2)
    d.line([(0, HORIZON), (W, HORIZON)], fill=TEAL, width=4)

def frame_base(t):
    img = BG.copy(); draw_grid(img, t); return img

def flash(img, t):
    if t < 0.12:
        img = Image.blend(img, Image.new("RGB", img.size, WHITE), (1 - t / 0.12) * 0.8)
    return img

def text_at(d, x, y, s, path, size, fill, stroke=7, sc=DARK, anchor="l", shadow=True):
    f = font(path, size)
    bb = d.textbbox((0, 0), s, font=f, stroke_width=stroke)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    xx = x - bb[0] if anchor == "l" else (x - w / 2 - bb[0])
    yy = y - h / 2 - bb[1]
    if shadow:
        d.text((xx + 8, yy + 10), s, font=f, fill=(10, 2, 20), stroke_width=stroke, stroke_fill=(10, 2, 20))
    d.text((xx, yy), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sc)
    return w

def fit_size(d, s, path, size, maxw, stroke=7):
    while size > 30:
        bb = d.textbbox((0, 0), s, font=font(path, size), stroke_width=stroke)
        if bb[2] - bb[0] <= maxw: return size
        size -= 4
    return size

def pill(d, x, y, s, bg, fg=WHITE, size=40, anchor="l"):
    f = font(INTER, size); bb = d.textbbox((0, 0), s, font=f)
    w, h = bb[2] - bb[0], bb[3] - bb[1]; pad = 26
    x0 = x if anchor == "l" else x - w / 2 - pad
    d.rounded_rectangle([x0, y - h / 2 - 18, x0 + w + 2 * pad, y + h / 2 + 18], radius=34, fill=bg)
    d.text((x0 + pad - bb[0], y - h / 2 - bb[1]), s, font=f, fill=fg)

def brand(d):
    d.text((80, 50), "GTA 6 INSIDER", font=font(INTER, 34), fill=TEAL)
    s = "UNOFFICIAL FAN CHANNEL"
    f = font(INTER_M, 22); bb = d.textbbox((0, 0), s, font=f)
    d.text((W - 80 - (bb[2] - bb[0]), 58), s, font=f, fill=(170, 140, 200))

def foot(d, s):
    f = font(INTER_M, 26)
    d.text((80, HORIZON - 52), s, font=f, fill=(210, 185, 225))

def put_emoji(img, ch, t, t0=0.15, size=330, cx=SUN_X, cy=HORIZON - 250):
    if t < t0: return
    k = ease_out_back((t - t0) / 0.45)
    if k <= 0.05: return
    bob = 10 * math.sin((t - t0) * 2.2)
    e = emoji_img(ch, size * k)
    img.paste(e, (int(cx - e.width / 2), int(cy - e.height / 2 + bob)), e)

def progress(d, n):
    # 10 dots, current one highlighted
    x0, y = 80, 148
    for i in range(1, N_TOTAL + 1):
        c = PINK if i == n else ((120, 80, 150) if i > n else TEAL)
        r = 11 if i == n else 8
        d.ellipse([x0 + (i - 1) * 34 - r, y - r, x0 + (i - 1) * 34 + r, y + r], fill=c)

# ---------------- scenes ----------------
def s_hook(sc, t, dur):
    img = frame_base(t); d = ImageDraw.Draw(img); brand(d)
    if t > 0.05: pill(d, 80, 240, "PLAYER-FOUND SECRETS", PINK, size=40)
    k1 = ease_out_back((t - 0.2) / 0.35)
    if k1 > 0.02:
        text_at(d, 80, 400, "10 EASTER EGGS", ANTON, 170 * k1, WHITE)
    k2 = ease_out_back((t - 0.8) / 0.35)
    if k2 > 0.02:
        text_at(d, 80, 580, "YOU MISSED", ANTON, 170 * k2, YELLOW)
    k3 = ease_out_back((t - 1.5) / 0.35)
    if k3 > 0.02:
        text_at(d, 84, 735, "CLOWNS  •  TURTLES  •  GHOSTS", INTER, 54 * k3, PINK, stroke=6)
    put_emoji(img, sc["emoji"], t, 0.4, 360)
    return flash(img, t)

def s_trick(sc, t, dur):
    img = frame_base(t); d = ImageDraw.Draw(img); brand(d)
    n = sc["n"]
    if n: progress(d, n)
    tag = f"SECRET #{n}"
    if t > 0.05: pill(d, 80, 240, tag, PINK, size=40)
    k = ease_out_back((t - 0.2) / 0.35)
    if k > 0.02:
        sz = fit_size(d, sc["title"], ANTON, 132, 1020)
        text_at(d, 80, 375, sc["title"], ANTON, sz * k, YELLOW if n else ORANGE)
    # bullet lines appear across the voice duration
    vo_len = max(dur - LEAD - TAIL, 3)
    starts = [0.8, 0.8 + vo_len * 0.33, 0.8 + vo_len * 0.62]
    for i, (line, st) in enumerate(zip(sc["lines"], starts)):
        if t < st: continue
        a = ease_out((t - st) / 0.35)
        x = 80 - 60 * (1 - a)
        y = 505 + i * 86
        col = WHITE if i < 2 else TEAL
        d.rectangle([x, y - 26, x + 10, y + 26], fill=PINK)
        text_at(d, x + 34, y, line, INTER, 50, col, stroke=5)
    put_emoji(img, sc["emoji"], t, 0.35, 330)
    foot(d, sc["foot"])
    return flash(img, t)

def s_cta(sc, t, dur):
    img = frame_base(t); d = ImageDraw.Draw(img); brand(d)
    k = ease_out_back((t - 0.1) / 0.35)
    if k > 0.02: text_at(d, 80, 300, "WHICH ONE DID", ANTON, 150 * k, WHITE)
    k = ease_out_back((t - 0.5) / 0.35)
    if k > 0.02: text_at(d, 80, 470, "YOU FIND FIRST?", ANTON, 130 * k, YELLOW)
    if t > 1.3:
        pill(d, 80, 620, "COMMENT BELOW", TEAL, fg=DARK, size=46)
    if t > 2.6:
        s = 1 + 0.06 * math.sin((t - 2.6) * 8)
        pill(d, 80, 730, "SUBSCRIBE  +  LIKE", (230, 30, 40), size=int(50 * s))
    put_emoji(img, sc["emoji"], t, 0.3, 320)
    return flash(img, t)

def draw(sc, t, dur):
    kind = sc.get("kind", "trick")
    return {"hook": s_hook, "cta": s_cta}.get(kind, s_trick)(sc, t, dur)

# ---------------- tts / timing ----------------
def tts():
    timing = {}
    for sc in SCENES:
        wav = f"{OUT}/vo_{sc['key']}.wav"
        subprocess.run(["python3", "-m", "piper", "-m", VOICE, "-f", wav, "--length-scale", "0.93",
                        "--sentence-silence", "0.25"], input=sc["vo"].encode(), check=True,
                       stderr=subprocess.DEVNULL)
        with wave.open(wav) as w:
            dur = w.getnframes() / w.getframerate()
        timing[sc["key"]] = round(LEAD + dur + TAIL, 2)
    json.dump(timing, open(f"{OUT}/timing.json", "w"), indent=1)
    print(timing, "total", round(sum(timing.values()), 1))

def timing():
    return json.load(open(f"{OUT}/timing.json"))

def render(key):
    sc = next(s for s in SCENES if s["key"] == key)
    dur = timing()[key]
    tmp = f"{OUT}/{key}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                          "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
    for i in range(int(round(dur * FPS))):
        p.stdin.write(draw(sc, i / FPS, dur).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, f"{OUT}/{key}.mp4")

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "tts": tts()
    elif cmd == "stills":
        tm = timing()
        for sc in SCENES:
            dur = tm[sc["key"]]
            draw(sc, dur * 0.9, dur).save(f"{OUT}/still_{sc['key']}.jpg", quality=85)
    elif cmd == "render": render(sys.argv[2])
    elif cmd == "list": print(" ".join(s["key"] for s in SCENES))
