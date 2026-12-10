"""GTA 6 Insider Short, 2026-12-10: "You Can DRAIN A Whole Lake in GTA 6"
Deep-water teal variant of the neon synthwave look (make.py), with rising bubbles
and an animated shrinking-lake graphic. Usage: python3 lake_2026-12-10.py [stills]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import make as M
from make import *

AQUA = (60, 235, 255)
DEEP = (6, 26, 48)
LIME = (170, 255, 90)
TOP, BOT = (4, 30, 52), (44, 14, 80)
M.BG_TOP = TOP

def make_bg3():
    g = np.linspace(0, 1, H)[:, None]
    arr = (np.array(TOP)[None, None, :] * (1 - g[..., None]) + np.array(BOT)[None, None, :] * g[..., None])
    arr = np.repeat(arr, W, axis=1).astype(np.uint8)
    img = Image.fromarray(arr, "RGB"); d = ImageDraw.Draw(img)
    cx, cy, r = W // 2, 1380, 330
    for y in range(cy - r, cy + 1):
        t = (y - (cy - r)) / r
        col = tuple(int(AQUA[i] * (1 - t) + PINK[i] * t) for i in range(3))
        dx = int(math.sqrt(max(r * r - (y - cy) ** 2, 0)))
        band = (y - (cy - r))
        if t > 0.45 and (band // 14) % 2 == 1 and (band % 14) < 2 + int(10 * (t - 0.45)):
            continue
        d.line([(cx - dx, y), (cx + dx, y)], fill=col)
    return img
BG3 = make_bg3()

def draw_grid3(img, t):
    d = ImageDraw.Draw(img)
    d.rectangle([0, M.HORIZON, W, H], fill=(6, 16, 36))
    col = (30, 170, 200)
    for i in range(-14, 15):
        d.line([(W / 2 + i * 40, M.HORIZON), (W / 2 + i * 260, H)], fill=col, width=3)
    off = (t * 1.2) % 1.0
    for k in range(12):
        z = (k + off) / 12
        y = M.HORIZON + (H - M.HORIZON) * (z ** 2.2)
        d.line([(0, y), (W, y)], fill=col, width=3)
    d.line([(0, M.HORIZON), (W, M.HORIZON)], fill=PINK, width=4)

rng = random.Random(11)
BUBS = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(4, 13), rng.uniform(50, 140), rng.uniform(0, 6.28)) for _ in range(60)]
def bubbles(d, gt):
    for x, y, r, v, ph in BUBS:
        yy = (y - v * gt) % (H + 40) - 20
        xx = x + 14 * math.sin(gt * 1.6 + ph)
        d.ellipse([xx - r, yy - r, xx + r, yy + r], outline=(120, 220, 255), width=2)

_T0 = {"v": 0.0}
def base(t, shake=0):
    img = BG3.copy(); draw_grid3(img, t)
    d = ImageDraw.Draw(img); bubbles(d, _T0["v"] + t)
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

# an original, abstract lake blob (not the game's map)
LAKE = [(math.cos(a), math.sin(a) * (0.55 + 0.12 * math.sin(3 * a)) + 0.06 * math.sin(5 * a))
        for a in np.linspace(0, 2 * math.pi, 72, endpoint=False)]
def lake(d, cx, cy, rx, level, ghost=True):
    pts = [(cx + x * rx, cy + y * rx) for x, y in LAKE]
    if ghost:
        d.polygon(pts, outline=(120, 220, 255), width=3)
    s = 0.12 + 0.88 * level
    pts2 = [(cx + x * rx * s, cy + y * rx * s) for x, y in LAKE]
    d.polygon(pts2, fill=(30, 140, 220), outline=AQUA, width=5)

def s_hook(t):
    img, d = base(t, 14 if 1.5 < t < 1.9 else 0)
    if t > 0.05: pill(d, 470, "WAIT... WHAT?", PINK)
    popfit(d, t, 0.25, 680, "YOU CAN DRAIN", ANTON, 160, WHITE)
    popfit(d, t, 0.8, 880, "A WHOLE", ANTON, 210, AQUA)
    popfit(d, t, 1.4, 1100, "LAKE", ANTON, 280, YELLOW, sc=PINK)
    return flash(img, t)

def s_where(t):
    img, d = base(t)
    pill(d, 470, "WHERE TO GO", TEAL, fg=DEEP)
    popfit(d, t, 0.2, 640, "DAWSON DAM", ANTON, 170, WHITE)
    popfit(d, t, 0.6, 790, "Kalaga Reservoir, Mount Kalaga", INTER, 54, AQUA, stroke=6)
    popfit(d, t, 1.6, 940, "Front door? LOCKED.", INTER, 66, WHITE, stroke=6)
    popfit(d, t, 2.4, 1070, "Climb the roof +", ANTON, 100, YELLOW)
    popfit(d, t, 2.7, 1190, "DROP THROUGH THE HATCH", ANTON, 90, YELLOW)
    foot(d, "Sources: HoldToReset, MMOSO guides")
    return flash(img, t)

def s_valve(t):
    img, d = base(t)
    pill(d, 470, "DAM CONTROL VALVE", ORANGE)
    opts = ["HIGH", "MEDIUM", "LOW"]
    sel = 0 if t < 1.2 else (1 if t < 1.8 else 2)
    for i, o in enumerate(opts):
        if t < 0.2 + i * 0.2: continue
        y = 650 + i * 150
        on = (i == sel)
        d.rounded_rectangle([250, y - 60, 830, y + 60], radius=26,
                            fill=(PINK if on else DEEP), outline=AQUA, width=4)
        fit(d, y, ("> " if on else "") + o, ANTON, 96, WHITE if on else (150, 200, 230), maxw=520, shadow=False)
    if t > 2.3:
        k = ease_out_back((t - 2.3) / 0.35)
        fit(d, 1130, "PULL THE LEVER", ANTON, 120 * k, YELLOW, sc=PINK)
    foot(d, "3 settings: High / Medium / Low · Source: MMOSO")
    return flash(img, t)

def s_wait(t):
    img, d = base(t)
    pill(d, 470, "NOW... SLEEP ON IT", (120, 60, 230))
    p = ease_out(min(max((t - 0.4) / 3.0, 0), 1))
    lake(d, W / 2, 760, 330, 1 - p)
    days = int(round(1 + 6 * p))
    fit(d, 1040, f"DAY {days}", ANTON, 150, YELLOW)
    popfit(d, t, 1.2, 1190, "Lake drains over ~5-7 in-game days", INTER, 48, WHITE, stroke=6)
    popfit(d, t, 2.0, 1290, "...and the map shrinks too", INTER, 48, AQUA, stroke=6)
    foot(d, "Times vary by player test · HoldToReset, MMOSO")
    return flash(img, t)

def wagon(d, cx, cy, s):
    # simple original boxy station-wagon silhouette, rusty
    rust = (170, 80, 40)
    d.rounded_rectangle([cx - 230 * s, cy - 40 * s, cx + 230 * s, cy + 50 * s], radius=int(18 * s), fill=rust)
    d.polygon([(cx - 150 * s, cy - 40 * s), (cx - 110 * s, cy - 110 * s), (cx + 200 * s, cy - 110 * s), (cx + 220 * s, cy - 40 * s)], fill=rust)
    for wx in (-120, 30, 160):
        d.rectangle([cx + (wx - 50) * s, cy - 98 * s, cx + (wx + 50) * s, cy - 50 * s], fill=(40, 60, 70))
    for wx in (-140, 140):
        d.ellipse([cx + (wx - 45) * s, cy + 10 * s, cx + (wx + 45) * s, cy + 100 * s], fill=(25, 20, 30), outline=(90, 90, 100), width=4)

def s_loot(t):
    img, d = base(t, 10 if 0.3 < t < 0.6 else 0)
    pill(d, 470, "ON THE DRY LAKEBED", PINK)
    if t > 0.25:
        k = ease_out_back((t - 0.25) / 0.4)
        wagon(d, W / 2, 650, 0.95 * k)
    popfit(d, t, 0.7, 810, "A rusted old station wagon...", INTER, 56, WHITE, stroke=6)
    popfit(d, t, 1.6, 950, "PATRIARCH DRX", ANTON, 150, YELLOW, sc=PINK)
    popfit(d, t, 2.0, 1085, "a UNIQUE pistol", INTER, 62, AQUA, stroke=6)
    if t > 2.6:
        n = min(21, int((t - 2.6) / 1.0 * 21))
        fit(d, 1220, f"{n}-ROUND MAG", ANTON, 100, WHITE)
    foot(d, "Plus a hidden hat · Sources: HoldToReset, MMOSO")
    return flash(img, t)

def s_tip(t):
    img, d = base(t)
    pill(d, 470, "PRO TIP", LIME, fg=DEEP)
    popfit(d, t, 0.2, 650, "IN A HURRY?", ANTON, 150, WHITE)
    popfit(d, t, 0.8, 800, "Swim out over the sunken car", INTER, 56, AQUA, stroke=6)
    popfit(d, t, 1.1, 880, "and grab the pistol early", INTER, 56, AQUA, stroke=6)
    popfit(d, t, 2.0, 1030, "WATCH FOR", ANTON, 110, YELLOW)
    popfit(d, t, 2.3, 1170, "ALLIGATORS", ANTON, 160, PINK, sc=WHITE)
    foot(d, "Source: HoldToReset guide")
    return flash(img, t)

def s_cta(t):
    img, d = base(t)
    popfit(d, t, 0.1, 600, "FOLLOW", ANTON, 150, WHITE)
    popfit(d, t, 0.4, 790, "GTA 6", ANTON, 230, YELLOW)
    popfit(d, t, 0.6, 990, "INSIDER", ANTON, 200, AQUA, sc=PINK)
    if t > 1.1:
        s = 1 + 0.06 * math.sin((t - 1.1) * 8)
        pill(d, 1180, "SUBSCRIBE  +  LIKE", (230, 30, 40), size=int(58 * s))
    return flash(img, t)

SC = [("01", s_hook, 3.5), ("02", s_where, 5.0), ("03", s_valve, 5.0), ("04", s_wait, 5.0),
      ("05", s_loot, 5.5), ("06", s_tip, 4.5), ("07", s_cta, 4.0)]
CUTS = [sum(s[2] for s in SC[:i]) for i in range(len(SC))]

M.OUT = OUT2 = "/home/claude/gta/lake_out"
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
