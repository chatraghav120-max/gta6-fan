"""GTA 6 Insider Short, 2026-12-13: "Almost NOBODY Has Beaten GTA 6 Yet"
Gold 'trophy room' variant of the neon synthwave look (make.py): deep teal-to-plum sky,
gold-to-magenta striped sun, teal grid, falling gold confetti, original trophy + bar-chart graphics.
Usage: python3 finish_2026-12-13.py [stills]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import make as M
from make import *

GOLD = (255, 205, 60)
TEAL = (40, 240, 200)
MAG = (255, 70, 170)
INK = (10, 8, 28)
TOP, BOT = (6, 26, 40), (70, 14, 70)
SUN1, SUN2 = (255, 215, 80), (235, 50, 150)
M.BG_TOP = TOP

def make_bg6():
    g = np.linspace(0, 1, H)[:, None]
    arr = (np.array(TOP)[None, None, :] * (1 - g[..., None]) + np.array(BOT)[None, None, :] * g[..., None])
    arr = np.repeat(arr, W, axis=1).astype(np.uint8)
    img = Image.fromarray(arr, "RGB"); d = ImageDraw.Draw(img)
    cx, cy, r = W // 2, 1380, 340
    for y in range(cy - r, cy + 1):
        t = (y - (cy - r)) / r
        col = tuple(int(SUN1[i] * (1 - t) + SUN2[i] * t) for i in range(3))
        dx = int(math.sqrt(max(r * r - (y - cy) ** 2, 0)))
        band = (y - (cy - r))
        if t > 0.38 and (band // 16) % 2 == 1 and (band % 16) < 2 + int(12 * (t - 0.38)):
            continue
        d.line([(cx - dx, y), (cx + dx, y)], fill=col)
    rng = random.Random(13)
    for _ in range(70):
        x, y = rng.uniform(0, W), rng.uniform(0, 1000)
        s = rng.choice([1, 2, 2, 3])
        d.ellipse([x - s, y - s, x + s, y + s], fill=(255, 240, 200))
    return img
BG6 = make_bg6()

def draw_grid6(img, t):
    d = ImageDraw.Draw(img)
    d.rectangle([0, M.HORIZON, W, H], fill=(14, 6, 30))
    col = (30, 200, 180)
    for i in range(-14, 15):
        d.line([(W / 2 + i * 40, M.HORIZON), (W / 2 + i * 260, H)], fill=col, width=3)
    off = (t * 1.1) % 1.0
    for k in range(12):
        z = (k + off) / 12
        y = M.HORIZON + (H - M.HORIZON) * (z ** 2.2)
        d.line([(0, y), (W, y)], fill=col, width=3)
    d.line([(0, M.HORIZON), (W, M.HORIZON)], fill=GOLD, width=4)

rng = random.Random(33)
CONF = [(rng.uniform(0, W), rng.uniform(0, 1380), rng.uniform(4, 8), rng.uniform(40, 100), rng.uniform(0, 6.28),
         rng.choice([GOLD, TEAL, MAG])) for _ in range(40)]
def confetti(d, gt):
    for x, y, s, v, ph, c in CONF:
        yy = (y + v * gt) % 1380
        xx = x + 18 * math.sin(gt * 2 + ph)
        w = s * abs(math.cos(gt * 3 + ph)) + 1
        d.rectangle([xx - w, yy - s, xx + w, yy + s], fill=c)

_T0 = {"v": 0.0}
def base(t, shake=0):
    img = BG6.copy(); draw_grid6(img, t)
    d = ImageDraw.Draw(img); confetti(d, _T0["v"] + t)
    if shake:
        dx, dy = int(shake * math.sin(t * 90)), int(shake * math.cos(t * 77))
        img = img.transform(img.size, Image.AFFINE, (1, 0, dx, 0, 1, dy), fillcolor=TOP)
    d = ImageDraw.Draw(img)
    f = font(INTER, 34); s = "GTA 6 INSIDER"
    bb = d.textbbox((0, 0), s, font=f)
    d.text(((W - (bb[2] - bb[0])) / 2, 170), s, font=f, fill=GOLD)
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

def trophy(d, cx, cy, k, col=GOLD):
    if k <= 0.02: return
    s = k
    # cup
    d.pieslice([cx - 120 * s, cy - 200 * s, cx + 120 * s, cy + 40 * s], 0, 180, fill=col)
    d.rectangle([cx - 120 * s, cy - 120 * s, cx + 120 * s, cy - 80 * s], fill=col)
    # handles
    for sgn in (-1, 1):
        d.arc([cx + sgn * 120 * s - 50 * s, cy - 120 * s, cx + sgn * 120 * s + 50 * s, cy - 20 * s],
              0, 360, fill=col, width=int(max(3, 16 * s)))
    # stem + base
    d.rectangle([cx - 22 * s, cy + 30 * s, cx + 22 * s, cy + 110 * s], fill=col)
    d.rounded_rectangle([cx - 100 * s, cy + 110 * s, cx + 100 * s, cy + 150 * s], radius=int(10 * s) + 1, fill=col)
    # star
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = (40 if i % 2 == 0 else 17) * s
        pts.append((cx + rr * math.cos(a), cy - 60 * s + rr * math.sin(a)))
    d.polygon(pts, fill=INK)

def hbar(d, y, label, pct, p, col):
    x0, x1 = 300, 940
    f = font(ANTON, 54)
    d.text((140, y - 34), label, font=f, fill=WHITE, stroke_width=4, stroke_fill=INK)
    d.rounded_rectangle([x0, y - 28, x1, y + 28], radius=28, fill=(20, 16, 50))
    v = pct * p
    if v > 0:
        d.rounded_rectangle([x0, y - 28, x0 + max(56, (x1 - x0) * v / 100), y + 28], radius=28, fill=col)
    fs = font(INTER, 40); s = f"{v:.1f}%"
    d.text((x0 + max(56, (x1 - x0) * v / 100) + 12 if v < 70 else x0 + 20, y - 24), s, font=fs, fill=WHITE,
           stroke_width=4, stroke_fill=INK)

def s_hook(t):
    img, d = base(t, 14 if 1.5 < t < 1.9 else 0)
    if t > 0.05: pill(d, 470, "TROPHY DATA IS IN", MAG)
    popfit(d, t, 0.25, 680, "ALMOST NOBODY", ANTON, 170, WHITE)
    popfit(d, t, 0.8, 890, "HAS BEATEN", ANTON, 190, TEAL)
    popfit(d, t, 1.4, 1120, "GTA 6", ANTON, 280, GOLD, sc=MAG)
    return flash(img, t)

def s_ch4(t):
    img, d = base(t)
    pill(d, 470, "FINISHED CHAPTER 4?", TEAL, fg=INK)
    if t > 0.3:
        n = ease_out(min((t - 0.3) / 1.6, 1)) * 10
        fit(d, 720, f"ONLY ~{n:.0f}%", ANTON, 230, GOLD, sc=MAG)
    popfit(d, t, 1.6, 910, "of 141,824 tracked PS5 players", INTER, 54, WHITE, stroke=6)
    popfit(d, t, 2.4, 1080, "2+ WEEKS AFTER LAUNCH", ANTON, 100, TEAL)
    foot(d, "PSNProfiles data, Dec 3 · via Kursiv Media")
    return flash(img, t)

def s_funnel(t):
    img, d = base(t)
    pill(d, 420, "ALL PLAYSTATION PLAYERS · NOV 28", MAG, size=44)
    rows = [("CH 1", 55.7, TEAL), ("CH 2", 39.7, TEAL), ("CH 3", 9.6, GOLD), ("CH 4", 2.3, GOLD), ("END", 1.7, MAG)]
    for i, (lab, pct, col) in enumerate(rows):
        t0 = 0.3 + i * 0.45
        if t > t0:
            hbar(d, 580 + i * 120, lab, pct, ease_out(min((t - t0) / 0.6, 1)), col)
    popfit(d, t, 3.0, 1270, "THAT'S ~1 IN 60", ANTON, 130, GOLD, sc=MAG)
    foot(d, "PlayStation trophy stats via GGRecon · Nov 28")
    return flash(img, t)

def s_plat(t):
    img, d = base(t)
    pill(d, 420, "THE PLATINUM TROPHY", GOLD, fg=INK)
    trophy(d, W / 2, 720, ease_out_back(min(t / 0.5, 1)) if t > 0 else 0)
    popfit(d, t, 0.9, 1000, "0.1% OR LESS", ANTON, 190, GOLD, sc=MAG)
    popfit(d, t, 1.6, 1160, "of all PlayStation players", INTER, 56, WHITE, stroke=6)
    popfit(d, t, 2.2, 1250, "needs 100% completion", INTER, 56, TEAL, stroke=6)
    foot(d, "Trophy stats as of Nov 28 · via GGRecon")
    return flash(img, t)

def s_map(t):
    img, d = base(t)
    pill(d, 470, "EXPLORED ALL OF LEONIDA?", TEAL, fg=INK)
    if t > 0.3:
        n = ease_out(min((t - 0.3) / 1.4, 1)) * 0.53
        fit(d, 700, f"{n:.2f}%", ANTON, 260, GOLD, sc=MAG)
    popfit(d, t, 1.5, 900, "of tracked PS5 players (Nov 25)", INTER, 52, WHITE, stroke=6)
    popfit(d, t, 2.2, 1070, "THE MAP IS WINNING", ANTON, 110, MAG, sc=WHITE)
    foot(d, "PSNProfiles data via GGRecon")
    return flash(img, t)

def s_why(t):
    img, d = base(t)
    pill(d, 470, "WHY SO SLOW?", MAG)
    popfit(d, t, 0.2, 640, "ROCKSTAR'S OWN", ANTON, 130, WHITE)
    popfit(d, t, 0.5, 790, "PLAYTHROUGH TOOK", ANTON, 130, WHITE)
    if t > 1.0:
        n = int(ease_out(min((t - 1.0) / 1.4, 1)) * 80 + 0.0001)
        fit(d, 990, f"~{n} HOURS", ANTON, 210, GOLD, sc=MAG)
    popfit(d, t, 2.4, 1180, "per Rockstar North's Rob Nelson", INTER, 50, TEAL, stroke=6)
    foot(d, "New York Times interview, via GGRecon")
    return flash(img, t)

def s_cta(t):
    img, d = base(t)
    popfit(d, t, 0.05, 460, "WHAT CHAPTER ARE YOU ON?", ANTON, 84, TEAL)
    popfit(d, t, 0.3, 650, "FOLLOW", ANTON, 150, WHITE)
    popfit(d, t, 0.5, 840, "GTA 6", ANTON, 230, GOLD)
    popfit(d, t, 0.7, 1040, "INSIDER", ANTON, 200, MAG, sc=WHITE)
    if t > 1.1:
        s = 1 + 0.06 * math.sin((t - 1.1) * 8)
        pill(d, 1230, "SUBSCRIBE  +  LIKE", (230, 30, 40), size=int(58 * s))
    return flash(img, t)

SC = [("01", s_hook, 3.5), ("02", s_ch4, 5.5), ("03", s_funnel, 5.5), ("04", s_plat, 4.5),
      ("05", s_map, 4.5), ("06", s_why, 4.5), ("07", s_cta, 4.0)]
CUTS = [sum(s[2] for s in SC[:i]) for i in range(len(SC))]

M.OUT = OUT2 = "/home/claude/gta/finish_out"
os.makedirs(OUT2, exist_ok=True)

def wrap(fn, t0):
    def g(t):
        _T0["v"] = t0; return fn(t)
    return g

if __name__ == "__main__":
    if sys.argv[1:] == ["stills"]:
        for (n, fn, dur), c in zip(SC, CUTS):
            wrap(fn, c)(dur * 0.9).save(f"{OUT2}/still_{n}.jpg", quality=85)
    else:
        for (n, fn, dur), c in zip(SC, CUTS):
            M.render(n, wrap(fn, c), dur)
        print("total", sum(s[2] for s in SC), "cuts", CUTS)
