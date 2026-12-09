"""GTA 6 Insider - long video: Jason & Lucia, backstories + love story (16:9, voiceover, original graphics only).
Usage: python3 long_jason_lucia_story.py tts | stills | render <scene_key> | list
"""
import subprocess, os, math, sys, json, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 30
OUT = "/home/claude/gta/long_jl"
os.makedirs(OUT, exist_ok=True)
VOICE = "/home/claude/voices/en-us-ryan-high.onnx"
ANTON_DIR = "/usr/share/fonts/truetype/google-fonts/ofl/anton/"
ANTON = ANTON_DIR + [f for f in os.listdir(ANTON_DIR) if f.endswith(".ttf")][0]
INTER = "/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf"
INTER_M = "/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

# love-story palette: hot rose + warm gold + ice cyan
PINK, ORANGE, TEAL, WHITE, YELLOW = (255, 52, 112), (255, 120, 40), (110, 220, 255), (255, 255, 255), (255, 200, 70)
BG_TOP, BG_BOT = (30, 8, 42), (84, 12, 66)
DARK = (20, 6, 30)

# ---------------- script ----------------
SCENES = [
    dict(key="00", kind="hook", emoji="💘",
         vo="Spoiler warning. This video covers Jason and Lucia's backstories and the early story setup of GTA 6. Here's everything we know about the most dangerous couple in Leonida."),
    dict(key="01", n=1, title="WHO IS JASON DUVAL?", emoji="🪖", foot="Source: Rockstar Games",
         lines=["Grew up around grifters and crooks", "Army, then back to the Keys", "Now working for drug runners"],
         vo="Chapter one. Jason Duval. He grew up around grifters and crooks, did a stint in the Army, then came back to the Keys to work for local drug runners. Rockstar says Jason wants an easy life, but things just keep getting harder."),
    dict(key="02", n=2, title="JASON'S LANDLORD", emoji="🛥️", foot="Source: Rockstar Games",
         lines=["Brian Heder: old-school drug runner", "Jason lives rent-free in his place", "Price: shakedowns + Lori's sangria"],
         vo="Chapter two. Jason's landlord is Brian Heder, an old school drug runner who still moves product through his boat yard with his third wife, Lori. Jason lives rent free in one of Brian's properties. The price? Helping with local shakedowns, and stopping by for Lori's sangria."),
    dict(key="03", n=3, title="WHO IS LUCIA CAMINOS?", emoji="🥊", foot="Source: Rockstar Games",
         lines=["Her dad taught her to fight early", "Fought for her family. Went to prison", "Got out of Leonida Pen by luck"],
         vo="Chapter three. Lucia Caminos. Her father taught her to fight as soon as she could walk. She fought for her family, ended up in Leonida Penitentiary, and got out through sheer luck."),
    dict(key="04", n=4, title="HER MOM'S DREAM", emoji="🏡", foot="Source: Rockstar Games",
         lines=["She wants the good life", "The one her mom always wanted", "A life with Jason = her way out?"],
         vo="Chapter four. Since her release, Lucia is focused on smart moves and the good life her mom has long wanted for her. Rockstar's own words: a life with Jason could be her way out."),
    dict(key="05", n=5, title="THE EASY SCORE", emoji="💰", foot="Source: Rockstar Games (via GamingBolt)",
         lines=["One 'easy' score goes wrong", "They land in a criminal conspiracy", "Stretching across all of Leonida"],
         vo="Chapter five. The story kicks off when an easy score goes wrong, and Jason and Lucia end up in the middle of a criminal conspiracy that stretches across the whole state of Leonida."),
    dict(key="06", n=6, title="COMING HOME", emoji="💐", foot="Sources: G2A News, Power Up Gaming guides",
         lines=["Before Lucia's release, Jason preps", "Groceries, flowers, a necklace", "A haircut + pick up her clothes"],
         vo="Chapter six. Before Lucia comes home, Jason gets optional jobs. Stock the house with groceries, buy flowers and a necklace, get a haircut, and pick up her clothes. Guides report that doing all five can start the relationship at level three."),
    dict(key="07", n=7, title="THE LOVE METER", emoji="❤️", foot="Sources: G2A News, Power Up Gaming, The Leonida Scene",
         lines=["1. Running on Empty   2. Partners in Crime", "3. Crazy in Love", "4. Hot Together"],
         vo="Chapter seven. Their relationship has four levels. Running on Empty, Partners in Crime, Crazy in Love, and Hot Together. Hold right on the d pad to check where you stand."),
    dict(key="08", n=8, title="KEEP THE SPARK", emoji="🤿", foot="Sources: Vice, G2A News, Power Up Gaming",
         lines=["Hold hands. Answer the goodnight text", "Gym, pool, scuba, dancing", "Even robbing a bank counts"],
         vo="Chapter eight. Keeping the spark is simple. Hold hands, reply to the goodnight text, and go out. The gym, pool, scuba diving, dancing. And yes, robbing a bank together counts as quality time."),
    dict(key="09", n=9, title="WHAT KILLS IT", emoji="💔", foot="Sources: G2A News, Power Up Gaming",
         lines=["Ignoring calls and texts", "Only playing one of them", "Hitting your partner with a car. Obviously."],
         vo="Chapter nine. What kills it? Ignoring calls and texts, only ever playing as one of them, failing missions together, and, obviously, hitting your partner with a car."),
    dict(key="10", n=10, title="IS ROMANCE OPTIONAL?", emoji="🤝", foot="Source: Rockstar's Rob Nelson (via Vice, The Leonida Scene)",
         lines=["Yes. Couple activities aren't required", "They stay partners in crime", "But the bond changes parts of the story"],
         vo="Chapter ten. Is the romance optional? Yes. Rockstar's Rob Nelson says you don't have to do couple activities to finish the story, and they stay partners in crime either way. But Rockstar also says the relationship changes how parts of the story play out."),
    dict(key="11", n=11, title="THE SIDE CAST", emoji="🎤", foot="Source: Rockstar Games",
         lines=["Cal: beer, paranoia, Coast Guard spying", "Boobie Ike + Dre'Quan + Real Dimez", "Raul Bautista: reckless bank robber"],
         vo="And chapter eleven, the side cast. Cal Hampton, Jason's paranoid buddy who spies on the Coast Guard with a beer in hand. Boobie Ike, the Vice City legend, with Dre'Quan and the rap duo Real Dimez. And Raul Bautista, a charming bank robber whose reckless heists could force the crew to cash out, or double down."),
    dict(key="12", kind="cta", emoji="👇",
         vo="So, are you team Jason or team Lucia? Tell me in the comments, and subscribe to GTA 6 Insider for new GTA 6 videos every day."),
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
    col = (190, 40, 150)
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
    if t > 0.05: pill(d, 80, 240, "SPOILER WARNING", ORANGE, size=40)
    k1 = ease_out_back((t - 0.2) / 0.35)
    if k1 > 0.02:
        text_at(d, 80, 400, "JASON & LUCIA", ANTON, 170 * k1, WHITE)
    k2 = ease_out_back((t - 0.8) / 0.35)
    if k2 > 0.02:
        text_at(d, 80, 580, "THE FULL STORY", ANTON, 170 * k2, YELLOW)
    k3 = ease_out_back((t - 1.5) / 0.35)
    if k3 > 0.02:
        text_at(d, 84, 735, "BACKSTORIES  •  LOVE  •  CRIME", INTER, 54 * k3, PINK, stroke=6)
    put_emoji(img, sc["emoji"], t, 0.4, 360)
    return flash(img, t)

def s_trick(sc, t, dur):
    img = frame_base(t); d = ImageDraw.Draw(img); brand(d)
    n = sc["n"]
    if n: progress(d, n)
    tag = f"CHAPTER {n}"
    if t > 0.05: pill(d, 80, 240, tag, PINK if n else ORANGE, size=40)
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
    if k > 0.02: text_at(d, 80, 300, "TEAM JASON", ANTON, 150 * k, WHITE)
    k = ease_out_back((t - 0.5) / 0.35)
    if k > 0.02: text_at(d, 80, 470, "OR TEAM LUCIA?", ANTON, 130 * k, YELLOW)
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
