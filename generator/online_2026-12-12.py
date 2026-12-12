"""GTA 6 Insider Short, 2026-12-12: "GTA 6 Online Isn't Coming Until Summer 2027?!"
Cool 'server loading' variant of the neon synthwave look (make.py): deep navy-to-violet sky,
pink-violet striped sun, electric-blue grid, drifting data particles and an original loading-bar graphic.
Usage: python3 online_2026-12-12.py [stills]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import make as M
from make import *

CYAN = (40, 230, 255)
LIME = (170, 255, 80)
NAVY = (6, 10, 36)
VIO = (150, 60, 255)
HOT = (255, 60, 150)
TOP, BOT = (4, 8, 34), (52, 16, 96)
SUN1, SUN2 = (255, 110, 200), (110, 40, 210)
M.BG_TOP = TOP

def make_bg5():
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
        if t > 0.40 and (band // 14) % 2 == 1 and (band % 14) < 2 + int(10 * (t - 0.40)):
            continue
        d.line([(cx - dx, y), (cx + dx, y)], fill=col)
    rng = random.Random(5)
    for _ in range(80):
        x, y = rng.uniform(0, W), rng.uniform(0, 1000)
        s = rng.choice([1, 2, 2, 3])
        d.ellipse([x - s, y - s, x + s, y + s], fill=(180, 220, 255))
    return img
BG5 = make_bg5()

def draw_grid5(img, t):
    d = ImageDraw.Draw(img)
    d.rectangle([0, M.HORIZON, W, H], fill=(6, 8, 34))
    col = (40, 110, 255)
    for i in range(-14, 15):
        d.line([(W / 2 + i * 40, M.HORIZON), (W / 2 + i * 260, H)], fill=col, width=3)
    off = (t * 1.2) % 1.0
    for k in range(12):
        z = (k + off) / 12
        y = M.HORIZON + (H - M.HORIZON) * (z ** 2.2)
        d.line([(0, y), (W, y)], fill=col, width=3)
    d.line([(0, M.HORIZON), (W, M.HORIZON)], fill=HOT, width=4)

rng = random.Random(21)
DOTS = [(rng.uniform(0, W), rng.uniform(0, 1380), rng.uniform(3, 7), rng.uniform(30, 90), rng.choice([CYAN, LIME, VIO]))
        for _ in range(45)]
def particles(d, gt):
    for x, y, s, v, c in DOTS:
        yy = (y - v * gt) % 1380
        d.rectangle([x - s, yy - s, x + s, yy + s], fill=c)

_T0 = {"v": 0.0}
def base(t, shake=0):
    img = BG5.copy(); draw_grid5(img, t)
    d = ImageDraw.Draw(img); particles(d, _T0["v"] + t)
    if shake:
        dx, dy = int(shake * math.sin(t * 90)), int(shake * math.cos(t * 77))
        img = img.transform(img.size, Image.AFFINE, (1, 0, dx, 0, 1, dy), fillcolor=TOP)
    d = ImageDraw.Draw(img)
    f = font(INTER, 34); s = "GTA 6 INSIDER"
    bb = d.textbbox((0, 0), s, font=f)
    d.text(((W - (bb[2] - bb[0])) / 2, 170), s, font=f, fill=CYAN)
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

def loadbar(d, y, p, label=None):
    d.rounded_rectangle([140, y - 46, 940, y + 46], radius=46, fill=(12, 14, 50), outline=CYAN, width=4)
    if p > 0.01:
        d.rounded_rectangle([152, y - 34, 152 + 776 * p, y + 34], radius=34, fill=LIME)
    if label:
        f = font(INTER, 44)
        bb = d.textbbox((0, 0), label, font=f)
        d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], y - (bb[3] - bb[1]) / 2 - bb[1]), label, font=f, fill=WHITE,
               stroke_width=4, stroke_fill=NAVY)

def spinner(d, cx, cy, r, t):
    for i in range(12):
        a = i / 12 * 2 * math.pi
        k = ((i - t * 12) % 12) / 12
        c = tuple(int(CYAN[j] * k + 30 * (1 - k)) for j in range(3))
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=c)

def s_hook(t):
    img, d = base(t, 14 if 1.5 < t < 1.9 else 0)
    if t > 0.05: pill(d, 470, "NEW REPORT", HOT)
    popfit(d, t, 0.25, 660, "GTA 6 ONLINE?", ANTON, 170, WHITE)
    popfit(d, t, 0.8, 870, "NOT UNTIL", ANTON, 200, CYAN)
    popfit(d, t, 1.4, 1100, "SUMMER 2027", ANTON, 230, LIME, sc=VIO)
    return flash(img, t)

def s_report(t):
    img, d = base(t)
    pill(d, 470, "WHAT KOTAKU HEARD", CYAN, fg=NAVY)
    popfit(d, t, 0.2, 640, "NO SURPRISE", ANTON, 170, WHITE)
    popfit(d, t, 0.6, 820, "DECEMBER DROP", ANTON, 170, HOT, sc=WHITE)
    popfit(d, t, 1.6, 1000, "and no stealth launch", INTER, 60, WHITE, stroke=6)
    popfit(d, t, 2.0, 1090, "at The Game Awards", INTER, 60, CYAN, stroke=6)
    foot(d, "Source: Kotaku (multiple sources), via Forbes · Dec 10")
    return flash(img, t)

def s_plan(t):
    img, d = base(t)
    pill(d, 470, "THE REPORTED PLAN", VIO)
    if t > 0.3:
        n = min(6, int(ease_out(min((t - 0.3) / 1.6, 1)) * 6 + 0.0001))
        fit(d, 700, f"~{n} MONTHS", ANTON, 220, LIME, sc=VIO)
    popfit(d, t, 1.4, 880, "after the game's launch", INTER, 62, WHITE, stroke=6)
    if t > 1.8:
        p = ease_out(min((t - 1.8) / 2.2, 1)) * 0.5
        loadbar(d, 1050, p, f"LOADING ONLINE... {int(p * 100)}%")
    popfit(d, t, 2.6, 1210, "possibly as a BETA first", ANTON, 84, CYAN)
    foot(d, "Report, not confirmed · Kotaku via Tom's Guide")
    return flash(img, t)

def s_dates(t):
    img, d = base(t)
    pill(d, 420, "ON THE CALENDAR", CYAN, fg=NAVY)
    # timeline
    x0, x1, y = 170, 910, 860
    if t > 0.2:
        p = ease_out(min((t - 0.2) / 1.6, 1))
        d.line([(x0, y), (x0 + (x1 - x0) * p, y)], fill=WHITE, width=10)
    if t > 0.2:
        d.ellipse([x0 - 30, y - 30, x0 + 30, y + 30], fill=LIME)
    if t > 1.8:
        k = ease_out_back((t - 1.8) / 0.35)
        rr = 34 * k
        d.ellipse([x1 - rr, y - rr, x1 + rr, y + rr], fill=HOT)
    # labels
    def lab(t0, x, ytxt, s, size, col, path=ANTON):
        if t < t0: return
        k = ease_out_back((t - t0) / 0.35)
        if k < 0.05: return
        f = font(path, size * k)
        bb = d.textbbox((0, 0), s, font=f, stroke_width=6)
        d.text((x - (bb[2] - bb[0]) / 2 - bb[0], ytxt - (bb[3] - bb[1]) / 2 - bb[1]), s, font=f, fill=col,
               stroke_width=6, stroke_fill=NAVY)
    lab(0.4, x0 + 60, 720, "GTA 6", 80, WHITE)
    lab(0.6, x0 + 60, 1000, "NOV 19, 2026", 64, LIME)
    lab(1.9, x1 - 90, 720, "ONLINE?", 80, WHITE)
    lab(2.1, x1 - 90, 1000, "MAY-JUNE 2027", 60, HOT)
    popfit(d, t, 2.9, 1200, "...or even later, some sources say", INTER, 50, CYAN, stroke=6)
    foot(d, "Reported window, not official · Kotaku via Forbes")
    return flash(img, t)

def s_rdr(t):
    img, d = base(t)
    pill(d, 470, "ROCKSTAR DID THIS BEFORE", HOT)
    popfit(d, t, 0.2, 640, "RED DEAD ONLINE", ANTON, 150, WHITE)
    if t > 0.8:
        k = ease_out_back((t - 0.8) / 0.35)
        fit(d, 830, "BETA: 1 MONTH LATER", ANTON, 110 * max(k, 0.05), CYAN)
    if t > 1.8:
        k = ease_out_back((t - 1.8) / 0.35)
        fit(d, 990, "FULL LAUNCH: ~7 MONTHS", ANTON, 110 * max(k, 0.05), LIME, sc=VIO)
    popfit(d, t, 2.8, 1170, "after Red Dead Redemption 2", INTER, 56, WHITE, stroke=6)
    foot(d, "Source: Tom's Guide")
    return flash(img, t)

def s_wait(t):
    img, d = base(t, 10 if 2.2 < t < 2.5 else 0)
    pill(d, 470, "THAT'S A LOT OF PLAYERS WAITING", VIO, size=46)
    if t > 0.2:
        n = int(ease_out(min((t - 0.2) / 1.6, 1)) * 60 + 0.0001)
        fit(d, 680, f"~{n} MILLION", ANTON, 190, LIME, sc=VIO)
    popfit(d, t, 1.6, 850, "copies in 3 weeks (estimate)", INTER, 56, WHITE, stroke=6)
    if t > 2.2:
        spinner(d, W / 2, 1060, 70, t)
    popfit(d, t, 2.6, 1230, "Rockstar hasn't said a word yet", ANTON, 80, CYAN)
    foot(d, "Estimate: Alinea Analytics via Yahoo Finance")
    return flash(img, t)

def s_cta(t):
    img, d = base(t)
    popfit(d, t, 0.1, 600, "FOLLOW", ANTON, 150, WHITE)
    popfit(d, t, 0.4, 790, "GTA 6", ANTON, 230, CYAN)
    popfit(d, t, 0.6, 990, "INSIDER", ANTON, 200, LIME, sc=VIO)
    if t > 1.1:
        s = 1 + 0.06 * math.sin((t - 1.1) * 8)
        pill(d, 1180, "SUBSCRIBE  +  LIKE", (230, 30, 40), size=int(58 * s))
    return flash(img, t)

SC = [("01", s_hook, 3.5), ("02", s_report, 4.5), ("03", s_plan, 5.0), ("04", s_dates, 5.0),
      ("05", s_rdr, 4.5), ("06", s_wait, 5.0), ("07", s_cta, 4.0)]
CUTS = [sum(s[2] for s in SC[:i]) for i in range(len(SC))]

M.OUT = OUT2 = "/home/claude/gta/online_out"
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
