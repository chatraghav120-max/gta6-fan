"""GTA 6 Insider - long video: 10 GTA 6 hidden mechanics the game never explains (16:9, voiceover, original graphics only).
Usage: python3 long_hidden_mechanics_2026-12-13.py tts | stills | render <scene_key> | list
"""
import subprocess, os, math, sys, json, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 30
OUT = "/home/claude/gta/long_mech"
os.makedirs(OUT, exist_ok=True)
VOICE = "/home/claude/voices/en-us-ryan-high.onnx"
ANTON_DIR = "/usr/share/fonts/truetype/google-fonts/ofl/anton/"
ANTON = ANTON_DIR + [f for f in os.listdir(ANTON_DIR) if f.endswith(".ttf")][0]
INTER = "/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf"
INTER_M = "/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

# hidden-mechanics palette: magenta + electric lime + cyan on deep indigo-purple
PINK, ORANGE, TEAL, WHITE, YELLOW = (255, 50, 170), (255, 120, 70), (70, 220, 255), (255, 255, 255), (200, 255, 70)
BG_TOP, BG_BOT = (14, 8, 48), (96, 16, 110)
DARK = (12, 4, 30)
SRC = "Sources: games.gg, EZG, Insider Gaming"

# ---------------- script ----------------
SCENES = [
    dict(key="00", kind="hook", emoji="🕹",
         vo="GTA 6 has a ton of mechanics the game never actually explains. Here are ten hidden features, plus a bonus, that will make Leonida so much easier. Button prompts are for PlayStation, with Xbox in brackets where it matters."),
    dict(key="01", n=1, title="LEAVE THE ENGINE ON", emoji="🔑", foot="Sources: games.gg, EZG, Player.One",
         lines=["Double-tap Triangle (Y) to exit", "The engine keeps running", "Perfect for quick getaways"],
         vo="Number one. Leave the engine running. Double-tap Triangle, or Y on Xbox, when you get out, and the engine stays on. That means a faster getaway after a robbery. Guides say it even works on boats, and some bigger vehicles like helicopters."),
    dict(key="02", n=2, title="AUTO-DRIVE", emoji="🚗", foot=SRC,
         lines=["Set a waypoint, hold D-pad Down", "Options = cinematic camera", "Hold Circle (B) to auto-drive"],
         vo="Number two. Auto-drive. Set a waypoint, start driving, and hold down on the D-pad. Press Options for the cinematic camera, then hold Circle, or B, to switch on auto-drive. It works for cars and boats, but not aircraft. It isn't fast travel though, so traffic still slows you down."),
    dict(key="03", n=3, title="FLIP YOUR OWN CAR", emoji="🔄", foot="Sources: games.gg, EZG, Insider Gaming",
         lines=["Car on its roof? Stand next to it", "Press L3, then hold Square (X)", "Too heavy? It won't budge"],
         vo="Number three. Flip your own car. If you land on your roof, stand next to the car, press L3, then hold Square, or X, and your character rolls it back onto its wheels. Insider Gaming points out this saves you a tow fee. Just don't try it on a steep slope, or with something really heavy."),
    dict(key="04", n=4, title="THE DOOR SLAM", emoji="🚪", foot="Sources: games.gg, Player.One",
         lines=["Press Square (X) while driving", "Swings the driver door open", "Knocks over anyone beside you"],
         vo="Number four. The door slam. Press Square, or X, while you're driving, and your character swings the driver side door open, hard. Anyone standing next to the car gets knocked flying. Rude, but very effective."),
    dict(key="05", n=5, title="ROAD RAGE", emoji="🤬", foot="Sources: Player.One, Insider Gaming",
         lines=["Click R3 inside a vehicle", "Yell at other drivers", "Great after a fender bender"],
         vo="Number five. Road rage. Someone bumps you at a red light? Click the right stick while you're in a vehicle, and your character yells at the other driver. Totally useless, and totally worth it."),
    dict(key="06", n=6, title="FOCUS MODE", emoji="🎯", foot="Sources: games.gg, EZG",
         lines=["Press L3 + R3 together", "Slows time in a fight", "Highlights clues + nearby cops"],
         vo="Number six. Focus mode. Once it's unlocked, press both sticks together. In a firefight it slows the action so you can pick your targets. While exploring, it highlights clues and points of interest. According to games.gg, it can even show nearby police."),
    dict(key="07", n=7, title="DARK BLUE = ENTER", emoji="🏢", foot="Sources: games.gg, Insider Gaming, TwistedVoxel",
         lines=["Check the colours on the pause map", "Dark blue buildings: enterable", "Pale blue: usually closed"],
         vo="Number seven. Read the map colours. On the pause map, dark blue buildings can be entered in some way, and pale blue ones are usually closed. Insider Gaming says there are almost a thousand enterable buildings. That's a lot of places to explore, or rob."),
    dict(key="08", n=8, title="SPARE OUTFIT IN THE TRUNK", emoji="👕", foot="Sources: games.gg, EZG",
         lines=["Pick an outfit at a wardrobe", "Choose 'Add to Trunk'", "Change at your car after a job"],
         vo="Number eight. Keep a spare outfit in your trunk. Pick an outfit at a wardrobe or clothing store, and choose add to trunk. After a job, change at your car, and the cops lose track of your look, without a trip back to the safehouse."),
    dict(key="09", n=9, title="WATCH FOR DYE PACKS", emoji="💵", foot="Sources: games.gg, Insider Gaming",
         lines=["Marked bills can hide a dye pack", "Carry them too far... it bursts", "Story unlocks a dye pack blocker"],
         vo="Number nine. Watch out for dye packs. Marked bills can hide a dye pack that bursts if you carry the cash too far from where you took it. Keep playing the story, and you'll unlock a tool that blocks them."),
    dict(key="10", n=10, title="SCAN EVERYTHING", emoji="📱", foot="Sources: games.gg, EZG, TwistedVoxel",
         lines=["Open WAiNK on your phone", "Hold R1 (RB) to scan a car", "Billboards + magazines too"],
         vo="And number ten. Scan everything with WAiNK. Open the app on your phone, aim at a parked car, and hold R1, or R B. You'll see its locks, alarm, tracker, and sell value. Scan magazines and billboards too, because that can unlock cosmetics and even side missions."),
    dict(key="11", n=0, title="BONUS: GET EARBUDS", emoji="🎧", foot="Sources: Player.One, EZG",
         lines=["Buy them at Zeke's Gadgets", "Reportedly about $150", "Radio while you walk + work out"],
         vo="Bonus tip. Buy earbuds. Zeke's Gadgets sells them, reportedly for about a hundred and fifty dollars. Equip them from the item wheel, and you can listen to the radio on foot, and at the gym."),
    dict(key="12", kind="cta", emoji="👇",
         vo="Which of these did you not know about? Comment below, and subscribe to GTA 6 Insider for new GTA 6 videos every day."),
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
    rng = np.random.default_rng(9)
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
    # dots, current one highlighted
    x0, y = 80, 148
    for i in range(1, N_TOTAL + 1):
        c = PINK if i == n else ((120, 80, 150) if i > n else TEAL)
        r = 11 if i == n else 8
        d.ellipse([x0 + (i - 1) * 40 - r, y - r, x0 + (i - 1) * 40 + r, y + r], fill=c)

# ---------------- scenes ----------------
def s_hook(sc, t, dur):
    img = frame_base(t); d = ImageDraw.Draw(img); brand(d)
    if t > 0.05: pill(d, 80, 240, "THE GAME NEVER EXPLAINS THESE", TEAL, fg=DARK, size=40)
    k1 = ease_out_back((t - 0.2) / 0.35)
    if k1 > 0.02:
        text_at(d, 80, 400, "10 HIDDEN", ANTON, 190 * k1, WHITE)
    k2 = ease_out_back((t - 0.8) / 0.35)
    if k2 > 0.02:
        text_at(d, 80, 580, "MECHANICS", ANTON, 190 * k2, YELLOW)
    k3 = ease_out_back((t - 1.5) / 0.35)
    if k3 > 0.02:
        text_at(d, 84, 735, "+ A BONUS TIP AT THE END", INTER, 54 * k3, PINK, stroke=6)
    put_emoji(img, sc["emoji"], t, 0.4, 360)
    return flash(img, t)

def s_trick(sc, t, dur):
    img = frame_base(t); d = ImageDraw.Draw(img); brand(d)
    n = sc["n"]
    if n: progress(d, n)
    tag = f"MECHANIC #{n}" if n else "BONUS"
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
    if k > 0.02: text_at(d, 80, 300, "WHICH ONE", ANTON, 150 * k, WHITE)
    k = ease_out_back((t - 0.5) / 0.35)
    if k > 0.02: text_at(d, 80, 470, "WAS NEW?", ANTON, 150 * k, YELLOW)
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
