"""GTA 6 Insider Short, 2026-12-11: "GTA 6 Just Won Game of the Year (8 Awards!)"
Gold 'awards night' variant of the neon synthwave look (make.py): midnight-to-magenta sky,
gold striped sun, gold grid, falling confetti and an original generic trophy graphic.
Usage: python3 goty_2026-12-11.py [stills]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import make as M
from make import *

GOLD = (255, 196, 40)
GOLD2 = (255, 232, 140)
NAVY = (10, 8, 40)
MAG = (230, 40, 160)
TOP, BOT = (8, 6, 36), (70, 10, 70)
M.BG_TOP = TOP

def make_bg4():
    g = np.linspace(0, 1, H)[:, None]
    arr = (np.array(TOP)[None, None, :] * (1 - g[..., None]) + np.array(BOT)[None, None, :] * g[..., None])
    arr = np.repeat(arr, W, axis=1).astype(np.uint8)
    img = Image.fromarray(arr, "RGB"); d = ImageDraw.Draw(img)
    cx, cy, r = W // 2, 1380, 340
    for y in range(cy - r, cy + 1):
        t = (y - (cy - r)) / r
        col = tuple(int(GOLD2[i] * (1 - t) + MAG[i] * t) for i in range(3))
        dx = int(math.sqrt(max(r * r - (y - cy) ** 2, 0)))
        band = (y - (cy - r))
        if t > 0.45 and (band // 14) % 2 == 1 and (band % 14) < 2 + int(10 * (t - 0.45)):
            continue
        d.line([(cx - dx, y), (cx + dx, y)], fill=col)
    # faint stars
    rng = random.Random(4)
    for _ in range(90):
        x, y = rng.uniform(0, W), rng.uniform(0, 1000)
        s = rng.choice([1, 2, 2, 3])
        d.ellipse([x - s, y - s, x + s, y + s], fill=(200, 190, 255))
    return img
BG4 = make_bg4()

def draw_grid4(img, t):
    d = ImageDraw.Draw(img)
    d.rectangle([0, M.HORIZON, W, H], fill=(18, 6, 30))
    col = (200, 130, 30)
    for i in range(-14, 15):
        d.line([(W / 2 + i * 40, M.HORIZON), (W / 2 + i * 260, H)], fill=col, width=3)
    off = (t * 1.2) % 1.0
    for k in range(12):
        z = (k + off) / 12
        y = M.HORIZON + (H - M.HORIZON) * (z ** 2.2)
        d.line([(0, y), (W, y)], fill=col, width=3)
    d.line([(0, M.HORIZON), (W, M.HORIZON)], fill=MAG, width=4)

rng = random.Random(12)
CONF = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(8, 16), rng.uniform(90, 220), rng.uniform(0, 6.28),
         rng.choice([GOLD, MAG, TEAL, WHITE, GOLD2])) for _ in range(70)]
def confetti(d, gt):
    for x, y, s, v, ph, c in CONF:
        yy = (y + v * gt) % (H + 40) - 20
        xx = x + 22 * math.sin(gt * 1.3 + ph)
        a = gt * 3 + ph
        w = s * abs(math.cos(a)) + 2
        d.rectangle([xx - w, yy - s * 0.45, xx + w, yy + s * 0.45], fill=c)

_T0 = {"v": 0.0}
def base(t, shake=0):
    img = BG4.copy(); draw_grid4(img, t)
    d = ImageDraw.Draw(img); confetti(d, _T0["v"] + t)
    if shake:
        dx, dy = int(shake * math.sin(t * 90)), int(shake * math.cos(t * 77))
        img = img.transform(img.size, Image.AFFINE, (1, 0, dx, 0, 1, dy), fillcolor=TOP)
    d = ImageDraw.Draw(img); brand(d)
    return img, d

def fit(d, y, s, path, size, fill, maxw=960, **kw):
    while size > 20:
        f = font(path, size)
        bb = d.textbbox((0, 0), s, font=f, stroke_width=kw.get("stroke", 8))
        if bb[2] - bb[0] <= maxw: break
        size -= 4
    text_c(d, y, s, path, size, fill, **kw)

def popfit(d, t, t0, y, s, path, size, fill, **kw):
    if t < t0: return
    k = ease_out_back((t - t0) / 0.35)
    if k > 0.02: fit(d, y, s, path, size * k, fill, **kw)

def trophy(d, cx, cy, s, glow_t=0.0):
    """Original, generic cup trophy (not any real award's design)."""
    g = 0.5 + 0.5 * math.sin(glow_t * 4)
    for rr in (230, 190, 150):
        a = int(40 + 30 * g)
        d.ellipse([cx - rr * s, cy - 40 * s - rr * s, cx + rr * s, cy - 40 * s + rr * s], outline=(255, 200, 80, a), width=3)
    # handles
    d.arc([cx - 150 * s, cy - 150 * s, cx - 30 * s, cy - 20 * s], 90, 270, fill=GOLD, width=int(16 * s))
    d.arc([cx + 30 * s, cy - 150 * s, cx + 150 * s, cy - 20 * s], 270, 90, fill=GOLD, width=int(16 * s))
    # cup
    d.pieslice([cx - 110 * s, cy - 230 * s, cx + 110 * s, cy + 30 * s], 0, 180, fill=GOLD)
    d.rectangle([cx - 110 * s, cy - 150 * s, cx + 110 * s, cy - 100 * s], fill=GOLD)
    d.rectangle([cx - 70 * s, cy - 140 * s, cx - 45 * s, cy - 30 * s], fill=GOLD2)
    # stem + base
    d.rectangle([cx - 20 * s, cy + 25 * s, cx + 20 * s, cy + 80 * s], fill=GOLD)
    d.rounded_rectangle([cx - 90 * s, cy + 80 * s, cx + 90 * s, cy + 120 * s], radius=int(8 * s), fill=GOLD)
    d.rounded_rectangle([cx - 120 * s, cy + 120 * s, cx + 120 * s, cy + 165 * s], radius=int(8 * s), fill=(200, 140, 20))
    f = font(ANTON, max(8, 70 * s))
    bb = d.textbbox((0, 0), "#1", font=f)
    d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], cy - 125 * s - bb[1]), "#1", font=f, fill=NAVY)

def s_hook(t):
    img, d = base(t, 14 if 1.5 < t < 1.9 else 0)
    if t > 0.05: pill(d, 470, "IT'S OFFICIAL", MAG)
    popfit(d, t, 0.25, 670, "GTA 6 JUST WON", ANTON, 150, WHITE)
    popfit(d, t, 0.8, 880, "GAME OF", ANTON, 230, GOLD)
    popfit(d, t, 1.4, 1110, "THE YEAR", ANTON, 250, GOLD2, sc=MAG)
    return flash(img, t)

def s_count(t):
    img, d = base(t)
    pill(d, 470, "THE GAME AWARDS 2026", TEAL, fg=NAVY)
    if t > 0.2:
        k = ease_out_back((t - 0.2) / 0.4)
        trophy(d, W / 2, 780, 1.0 * k, t)
    n = min(8, int(ease_out(min(max((t - 0.6) / 1.8, 0), 1)) * 8 + 0.0001))
    if t > 0.6:
        fit(d, 1110, f"{n} AWARDS", ANTON, 190, GOLD, sc=MAG)
    popfit(d, t, 2.6, 1270, "in ONE night", INTER, 64, WHITE, stroke=6)
    foot(d, "Dec 10, Peacock Theater, Los Angeles · PC Gamer")
    return flash(img, t)

WINS = ["GAME OF THE YEAR", "BEST GAME DIRECTION", "BEST NARRATIVE", "BEST ACTION/ADVENTURE",
        "BEST SCORE AND MUSIC", "BEST AUDIO DESIGN", "BEST PERFORMANCE", "PLAYERS' VOICE"]
def s_list(t):
    img, d = base(t)
    pill(d, 400, "THE FULL HAUL", MAG)
    for i, w in enumerate(WINS):
        t0 = 0.25 + i * 0.4
        if t < t0: continue
        k = ease_out_back((t - t0) / 0.3)
        y = 530 + i * 112
        x0 = 120 + (1 - k) * 400
        d.rounded_rectangle([x0, y - 44, x0 + 840, y + 44], radius=22, fill=(30, 12, 60), outline=GOLD, width=3)
        d.ellipse([x0 + 20, y - 26, x0 + 72, y + 26], fill=GOLD)
        fnum = font(ANTON, 38)
        bb = d.textbbox((0, 0), str(i + 1), font=fnum)
        d.text((x0 + 46 - (bb[2] - bb[0]) / 2 - bb[0], y - (bb[3] - bb[1]) / 2 - bb[1]), str(i + 1), font=fnum, fill=NAVY)
        f = font(ANTON, 58)
        bb = d.textbbox((0, 0), w, font=f)
        d.text((x0 + 100, y - (bb[3] - bb[1]) / 2 - bb[1]), w, font=f, fill=WHITE if i else GOLD2)
    foot(d, "Sources: PC Gamer, Push Square")
    return flash(img, t)

def s_lucia(t):
    img, d = base(t)
    pill(d, 470, "BEST PERFORMANCE", GOLD, fg=NAVY)
    popfit(d, t, 0.2, 660, "MANNI L. PEREZ", ANTON, 160, WHITE)
    popfit(d, t, 0.7, 820, "the actress who plays", INTER, 60, GOLD2, stroke=6)
    popfit(d, t, 1.2, 1000, "LUCIA", ANTON, 260, MAG, sc=WHITE)
    popfit(d, t, 2.2, 1200, "took home her own trophy", INTER, 58, WHITE, stroke=6)
    foot(d, "Sources: PC Gamer, Push Square")
    return flash(img, t)

def s_fans(t):
    img, d = base(t)
    pill(d, 470, "AND THE FANS AGREED", TEAL, fg=NAVY)
    popfit(d, t, 0.2, 660, "PLAYERS' VOICE", ANTON, 160, GOLD)
    popfit(d, t, 0.7, 810, "the award picked by fan votes", INTER, 54, WHITE, stroke=6)
    if t > 1.4:
        p = ease_out(min((t - 1.4) / 1.6, 1))
        y = 990
        d.rounded_rectangle([140, y - 50, 940, y + 50], radius=50, fill=(30, 12, 60), outline=GOLD, width=4)
        d.rounded_rectangle([150, y - 40, 150 + 780 * p, y + 40], radius=40, fill=MAG)
        fit(d, y, "WON", ANTON, 70, WHITE, maxw=600, shadow=False) if p > 0.95 else None
    popfit(d, t, 2.8, 1170, "Critics AND players.", ANTON, 100, WHITE)
    foot(d, "Sources: PC Gamer, Push Square")
    return flash(img, t)

def s_fast(t):
    img, d = base(t, 10 if 2.0 < t < 2.3 else 0)
    pill(d, 470, "HOW FAST WAS THAT?", ORANGE)
    popfit(d, t, 0.2, 620, "OUT: NOV 19", ANTON, 130, WHITE)
    popfit(d, t, 0.7, 770, "GOTY: DEC 10", ANTON, 130, GOLD)
    if t > 1.3:
        n = min(21, int(ease_out(min((t - 1.3) / 1.2, 1)) * 21 + 0.0001))
        fit(d, 1000, f"{n} DAYS", ANTON, 240, GOLD2, sc=MAG)
    popfit(d, t, 2.7, 1200, "from launch to the top prize", INTER, 56, WHITE, stroke=6)
    foot(d, "Release date: Seoul Economic Daily · TGA date: PC Gamer")
    return flash(img, t)

def s_cta(t):
    img, d = base(t)
    popfit(d, t, 0.1, 600, "FOLLOW", ANTON, 150, WHITE)
    popfit(d, t, 0.4, 790, "GTA 6", ANTON, 230, GOLD)
    popfit(d, t, 0.6, 990, "INSIDER", ANTON, 200, MAG, sc=WHITE)
    if t > 1.1:
        s = 1 + 0.06 * math.sin((t - 1.1) * 8)
        pill(d, 1180, "SUBSCRIBE  +  LIKE", (230, 30, 40), size=int(58 * s))
    return flash(img, t)

SC = [("01", s_hook, 3.5), ("02", s_count, 5.0), ("03", s_list, 5.5), ("04", s_lucia, 4.5),
      ("05", s_fans, 4.5), ("06", s_fast, 4.5), ("07", s_cta, 4.0)]
CUTS = [sum(s[2] for s in SC[:i]) for i in range(len(SC))]

M.OUT = OUT2 = "/home/claude/gta/goty_out"
os.makedirs(OUT2, exist_ok=True)

def wrap(fn, t0):
    def g(t):
        _T0["v"] = t0; return fn(t)
    return g

if __name__ == "__main__":
    if sys.argv[1:] == ["stills"]:
        for (n, fn, dur), c in zip(SC, CUTS):
            wrap(fn, c)(dur * 0.85).save(f"{OUT2}/still_{n}.jpg", quality=85)
    else:
        for (n, fn, dur), c in zip(SC, CUTS):
            M.render(n, wrap(fn, c), dur)
        print("total", sum(s[2] for s in SC), "cuts", CUTS)
