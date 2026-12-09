"""GTA 6 Insider Short, 2026-12-09: "Snow in Vice City?!"
Icy night variant of the neon synthwave look (make.py), with falling snow.
Usage: python3 snow_2026-12-09.py [stills]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import make as M
from make import *

ICE = (150, 230, 255)
SNOWW = (235, 248, 255)
NAVY_TOP, NAVY_BOT = (8, 14, 44), (36, 16, 78)
M.BG_TOP = NAVY_TOP

def make_bg2():
    g = np.linspace(0, 1, H)[:, None]
    arr = (np.array(NAVY_TOP)[None, None, :] * (1 - g[..., None]) + np.array(NAVY_BOT)[None, None, :] * g[..., None])
    arr = np.repeat(arr, W, axis=1).astype(np.uint8)
    img = Image.fromarray(arr, "RGB"); d = ImageDraw.Draw(img)
    cx, cy, r = W // 2, 1380, 330
    for y in range(cy - r, cy + 1):
        t = (y - (cy - r)) / r
        col = tuple(int(SNOWW[i] * (1 - t) + PINK[i] * t) for i in range(3))
        dx = int(math.sqrt(max(r * r - (y - cy) ** 2, 0)))
        band = (y - (cy - r))
        if t > 0.45 and (band // 14) % 2 == 1 and (band % 14) < 2 + int(10 * (t - 0.45)):
            continue
        d.line([(cx - dx, y), (cx + dx, y)], fill=col)
    return img
BG2 = make_bg2()

def draw_grid2(img, t):
    d = ImageDraw.Draw(img)
    d.rectangle([0, M.HORIZON, W, H], fill=(10, 8, 34))
    col = (60, 150, 230)
    for i in range(-14, 15):
        d.line([(W / 2 + i * 40, M.HORIZON), (W / 2 + i * 260, H)], fill=col, width=3)
    off = (t * 1.2) % 1.0
    for k in range(12):
        z = (k + off) / 12
        y = M.HORIZON + (H - M.HORIZON) * (z ** 2.2)
        d.line([(0, y), (W, y)], fill=col, width=3)
    d.line([(0, M.HORIZON), (W, M.HORIZON)], fill=PINK, width=4)

rng = random.Random(7)
FLAKES = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(2, 7), rng.uniform(60, 170), rng.uniform(0, 6.28)) for _ in range(140)]
def snow(d, t, gt):
    for x, y, r, v, ph in FLAKES:
        yy = (y + v * gt) % (H + 40) - 20
        xx = x + 18 * math.sin(gt * 1.3 + ph)
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=SNOWW)

_T0 = {"v": 0.0}
def base(t, shake=0):
    img = BG2.copy(); draw_grid2(img, t)
    d = ImageDraw.Draw(img); snow(d, t, _T0["v"] + t)
    if shake:
        dx, dy = int(shake * math.sin(t * 90)), int(shake * math.cos(t * 77))
        img = img.transform(img.size, Image.AFFINE, (1, 0, dx, 0, 1, dy), fillcolor=NAVY_TOP)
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

DARK = (10, 8, 34)

def s_hook(t):
    img, d = base(t, 14 if 1.5 < t < 1.9 else 0)
    if t > 0.05: pill(d, 470, "WAIT... WHAT?", PINK)
    popfit(d, t, 0.25, 690, "IT'S SNOWING", ANTON, 170, WHITE)
    popfit(d, t, 0.8, 880, "IN VICE", ANTON, 230, ICE)
    popfit(d, t, 1.4, 1090, "CITY?!", ANTON, 260, YELLOW, sc=PINK)
    return flash(img, t)

def s_files(t):
    img, d = base(t)
    pill(d, 470, "HIDDEN IN THE GAME FILES", TEAL, fg=DARK, size=48)
    popfit(d, t, 0.3, 640, "Modders found unused", INTER, 66, WHITE, stroke=6)
    popfit(d, t, 0.5, 730, "snow assets in GTA 6", INTER, 66, WHITE, stroke=6)
    if t > 1.1:
        n = min(len("DEFORM_SNOW"), int((t - 1.1) * 14))
        txt = "DEFORM_SNOW"[:n] + ("_" if int(t * 4) % 2 == 0 and n < 11 else "")
        d.rounded_rectangle([140, 830, 940, 990], radius=24, fill=DARK, outline=ICE, width=5)
        fit(d, 910, txt or " ", ANTON, 120, ICE, maxw=740, shadow=False)
    popfit(d, t, 2.6, 1100, "A snow material made", INTER, 60, YELLOW, stroke=6)
    popfit(d, t, 2.8, 1180, "for TIRE TRACKS", INTER, 60, YELLOW, stroke=6)
    foot(d, "Source: GTABoom, Nov 29 find")
    return flash(img, t)

def s_clips(t):
    img, d = base(t)
    pill(d, 470, "WHAT THE FAN CLIPS SHOW", ORANGE, size=48)
    items = [("ROADS", WHITE), ("PALM TREES", ICE), ("ROOFTOPS", YELLOW)]
    popfit(d, t, 0.3, 610, "White snow on...", INTER, 66, WHITE, stroke=6)
    for i, (s, c) in enumerate(items):
        popfit(d, t, 0.8 + i * 0.45, 740 + i * 140, s, ANTON, 130, c)
    popfit(d, t, 2.6, 1190, "...with tire tracks cutting through", INTER, 50, ICE, stroke=7)
    foot(d, "Source: GTABoom · modded clips, not official")
    return flash(img, t)

def s_but(t):
    img, d = base(t, 10 if 0.3 < t < 0.6 else 0)
    pill(d, 470, "BUT HOLD ON", PINK)
    popfit(d, t, 0.2, 680, "NOT FINISHED", ANTON, 170, YELLOW)
    popfit(d, t, 0.8, 860, "Files are missing + it glitches", INTER, 54, WHITE, stroke=6)
    popfit(d, t, 1.6, 1000, "ROCKSTAR SAYS:", ANTON, 120, WHITE)
    if t > 2.2:
        dots = "." * (1 + int((t - 2.2) * 3) % 3)
        fit(d, 1150, "nothing" + dots, ANTON, 140, ICE)
    foot(d, "Sources: GTABoom, TheGTA6News")
    return flash(img, t)

def s_theory(t):
    img, d = base(t)
    pill(d, 470, "FAN THEORY (UNCONFIRMED)", (120, 60, 230), size=48)
    popfit(d, t, 0.3, 650, "A WHITE", ANTON, 170, WHITE)
    popfit(d, t, 0.7, 830, "CHRISTMAS", ANTON, 190, PINK, sc=WHITE)
    popfit(d, t, 1.2, 1000, "in GTA 6 Online?", INTER, 70, ICE, stroke=6)
    popfit(d, t, 2.3, 1140, "Online has no release date yet", INTER, 50, YELLOW, stroke=6)
    foot(d, "Theory by dataminer Nima · via TheGTA6News")
    return flash(img, t)

def s_patch(t):
    img, d = base(t)
    pill(d, 470, "MEANWHILE: DEC 8 PATCH", ORANGE)
    popfit(d, t, 0.3, 640, "Stash-bag money glitch", INTER, 64, WHITE, stroke=6)
    if t > 0.9:
        k = ease_out_back((t - 0.9) / 0.35)
        fit(d, 800, "PATCHED", ANTON, 210 * k, YELLOW, sc=PINK)
    popfit(d, t, 1.7, 990, "+ 3 stuck missions fixed", INTER, 62, ICE, stroke=6)
    popfit(d, t, 2.4, 1100, "RIP free money", ANTON, 110, PINK, sc=WHITE)
    foot(d, "Sources: GamesRadar, GTABoom")
    return flash(img, t)

def s_cta(t):
    img, d = base(t)
    popfit(d, t, 0.1, 600, "FOLLOW", ANTON, 150, WHITE)
    popfit(d, t, 0.4, 790, "GTA 6", ANTON, 230, YELLOW)
    popfit(d, t, 0.6, 990, "INSIDER", ANTON, 200, ICE, sc=PINK)
    if t > 1.1:
        s = 1 + 0.06 * math.sin((t - 1.1) * 8)
        pill(d, 1180, "SUBSCRIBE  +  LIKE", (230, 30, 40), size=int(58 * s))
    return flash(img, t)

SC = [("01", s_hook, 3.5), ("02", s_files, 5.5), ("03", s_clips, 5.0), ("04", s_but, 5.0),
      ("05", s_theory, 5.0), ("06", s_patch, 5.0), ("07", s_cta, 4.0)]
CUTS = [sum(s[2] for s in SC[:i]) for i in range(len(SC))]

M.OUT = OUT2 = "/home/claude/gta/snow_out"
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
