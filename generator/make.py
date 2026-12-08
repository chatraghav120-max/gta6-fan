import subprocess, os, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
OUT = "/home/claude/gta/out"
os.makedirs(OUT, exist_ok=True)
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/" + [f for f in os.listdir("/usr/share/fonts/truetype/google-fonts/ofl/anton/") if f.endswith(".ttf")][0]
INTER = "/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf"
INTER_M = "/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf"

PINK, ORANGE, TEAL, WHITE, YELLOW = (255, 46, 136), (255, 138, 0), (0, 224, 198), (255, 255, 255), (255, 214, 10)
BG_TOP, BG_BOT = (26, 11, 46), (58, 12, 72)

_fc = {}
def font(path, size):
    size = max(8, int(size))
    k = (path, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]

def ease_out_back(t):
    t = min(max(t, 0), 1); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2

def ease_out(t):
    t = min(max(t, 0), 1); return 1 - (1 - t) ** 3

# ---------- background ----------
def make_bg():
    g = np.linspace(0, 1, H)[:, None]
    arr = (np.array(BG_TOP)[None, None, :] * (1 - g[..., None]) + np.array(BG_BOT)[None, None, :] * g[..., None])
    arr = np.repeat(arr, W, axis=1).astype(np.uint8)
    img = Image.fromarray(arr, "RGB")
    d = ImageDraw.Draw(img)
    # retro sun with stripes
    cx, cy, r = W // 2, 1380, 330
    for y in range(cy - r, cy + 1):
        t = (y - (cy - r)) / r
        col = tuple(int(YELLOW[i] * (1 - t) + PINK[i] * t) for i in range(3))
        dx = int(math.sqrt(max(r * r - (y - cy) ** 2, 0)))
        band = (y - (cy - r))
        if t > 0.45 and (band // 14) % 2 == 1 and (band % 14) < 2 + int(10 * (t - 0.45)):
            continue
        d.line([(cx - dx, y), (cx + dx, y)], fill=col)
    return img
BG = make_bg()
HORIZON = 1380

def draw_grid(img, t):
    d = ImageDraw.Draw(img)
    d.rectangle([0, HORIZON, W, H], fill=(18, 6, 34))
    col = (190, 40, 150)
    for i in range(-14, 15):
        x0 = W / 2 + i * 40
        x1 = W / 2 + i * 260
        d.line([(x0, HORIZON), (x1, H)], fill=col, width=3)
    off = (t * 1.2) % 1.0
    for k in range(12):
        z = (k + off) / 12
        y = HORIZON + (H - HORIZON) * (z ** 2.2)
        d.line([(0, y), (W, y)], fill=col, width=3)
    d.line([(0, HORIZON), (W, HORIZON)], fill=TEAL, width=4)

# ---------- text ----------
def text_c(d, y, s, path, size, fill, stroke=8, sc=(20, 6, 30), x=None, shadow=True):
    f = font(path, size)
    bb = d.textbbox((0, 0), s, font=f, stroke_width=stroke)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    xx = (W - w) / 2 - bb[0] if x is None else x
    yy = y - h / 2 - bb[1]
    if shadow:
        d.text((xx + 10, yy + 12), s, font=f, fill=(10, 2, 20), stroke_width=stroke, stroke_fill=(10, 2, 20))
    d.text((xx, yy), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sc)

def pop(d, t, t0, y, s, path, size, fill, **kw):
    if t < t0: return
    k = ease_out_back((t - t0) / 0.35)
    if k <= 0.02: return
    text_c(d, y, s, path, size * k, fill, **kw)

def pill(d, y, s, bg, fg=WHITE, size=54):
    f = font(INTER, size)
    bb = d.textbbox((0, 0), s, font=f)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    pad = 34
    d.rounded_rectangle([(W - w) / 2 - pad, y - h / 2 - 24, (W + w) / 2 + pad, y + h / 2 + 24], radius=40, fill=bg)
    d.text(((W - w) / 2 - bb[0], y - h / 2 - bb[1]), s, font=f, fill=fg)

def foot(d, s):
    f = font(INTER_M, 30)
    bb = d.textbbox((0, 0), s, font=f)
    w = bb[2] - bb[0]
    d.rounded_rectangle([(W - w) / 2 - 20, 1412, (W + w) / 2 + 20, 1468], radius=14, fill=(18, 6, 34))
    d.text(((W - w) / 2, 1420), s, font=f, fill=(225, 200, 235))

def brand(d):
    f = font(INTER, 34)
    s = "GTA 6 INSIDER"
    bb = d.textbbox((0, 0), s, font=f)
    d.text(((W - (bb[2] - bb[0])) / 2, 170), s, font=f, fill=TEAL)

# ---------- scenes ----------
def frame_base(t, shake=0):
    img = BG.copy()
    draw_grid(img, t)
    if shake:
        dx, dy = int(shake * math.sin(t * 90)), int(shake * math.cos(t * 77))
        img = img.transform(img.size, Image.AFFINE, (1, 0, dx, 0, 1, dy), fillcolor=BG_TOP)
    return img

def flash(img, t):
    if t < 0.12:
        a = 1 - t / 0.12
        img = Image.blend(img, Image.new("RGB", img.size, WHITE), a * 0.85)
    return img

def s_hook(t):
    sh = 14 if 0.9 < t < 1.3 else 0
    img = frame_base(t, sh); d = ImageDraw.Draw(img); brand(d)
    if t > 0.05: pill(d, 470, "BREAKING", PINK)
    pop(d, t, 0.25, 700, "GTA 6 JUST", ANTON, 170, WHITE)
    pop(d, t, 0.9, 900, "BROKE", ANTON, 260, YELLOW)
    pop(d, t, 1.6, 1120, "REAL LIFE", ANTON, 190, PINK, sc=WHITE)
    return flash(img, t)

def s_money(t):
    img = frame_base(t); d = ImageDraw.Draw(img); brand(d)
    pill(d, 470, "DAY ONE SALES", ORANGE)
    v = 3.79 * ease_out((t - 0.3) / 1.6)
    if t > 0.3:
        text_c(d, 700, f"${v:.2f}", ANTON, 260, YELLOW)
        pop(d, t, 1.9, 880, "BILLION", ANTON, 170, WHITE)
    pop(d, t, 2.7, 1060, "More than Avatar 2 + 3", INTER, 66, WHITE, stroke=6)
    pop(d, t, 2.9, 1150, "made COMBINED", INTER, 66, TEAL, stroke=6)
    foot(d, "Source: Take-Two via Variety")
    return flash(img, t)

def s_copies(t):
    img = frame_base(t); d = ImageDraw.Draw(img); brand(d)
    pill(d, 470, "COPIES SOLD", TEAL, fg=(20, 6, 30))
    v = int(57_000_000 * ease_out((t - 0.3) / 1.8))
    if t > 0.3:
        text_c(d, 720, f"{v:,}", ANTON, 190, WHITE)
    pop(d, t, 2.2, 920, "IN UNDER", ANTON, 130, YELLOW)
    pop(d, t, 2.5, 1070, "2 WEEKS", ANTON, 190, PINK, sc=WHITE)
    foot(d, "Estimate: Alinea Analytics, Dec 1")
    return flash(img, t)

def s_robbery(t):
    img = frame_base(t); d = ImageDraw.Draw(img); brand(d)
    pill(d, 470, "MEANWHILE IN REAL LIFE...", PINK, size=48)
    pop(d, t, 0.4, 640, "Robbery calls in", INTER, 74, WHITE, stroke=6)
    pop(d, t, 0.6, 735, "one US city", INTER, 74, WHITE, stroke=6)
    if t > 1.2:
        k = ease_out_back((t - 1.2) / 0.4)
        ax, ay = 230, 900
        s = 1.0 * k
        pts = [(ax - 60 * s, ay - 70 * s), (ax + 60 * s, ay - 70 * s), (ax + 60 * s, ay + 10 * s),
               (ax + 110 * s, ay + 10 * s), (ax, ay + 110 * s), (ax - 110 * s, ay + 10 * s), (ax - 60 * s, ay + 10 * s)]
        d.polygon(pts, fill=PINK, outline=WHITE)
        text_c(d, 870, "DROPPED", ANTON, 150 * k, YELLOW, x=380)
        text_c(d, 1010, "BY HALF", ANTON, 150 * k, YELLOW, x=380)
    pop(d, t, 3.2, 1150, "(everyone's busy robbing Vice City)", INTER, 50, TEAL, stroke=5)
    foot(d, "Greensboro, NC police, as reported")
    return flash(img, t)

def s_pc(t):
    img = frame_base(t); d = ImageDraw.Draw(img); brand(d)
    pill(d, 470, "PC PLAYERS RIGHT NOW", ORANGE)
    pop(d, t, 0.3, 660, "LOADING...", ANTON, 150, WHITE)
    p = min(0.99, ease_out((t - 0.6) / 1.4) * 0.99)
    x0, x1, y0, y1 = 140, 940, 800, 900
    d.rounded_rectangle([x0, y0, x1, y1], radius=50, outline=WHITE, width=8)
    if t > 0.6:
        d.rounded_rectangle([x0 + 14, y0 + 14, x0 + 14 + (x1 - x0 - 28) * p, y1 - 14], radius=38, fill=TEAL)
    blink = (t > 2.2 and int(t * 4) % 2 == 0)
    text_c(d, 1000, f"{int(p * 100)}%", ANTON, 120, PINK if blink else YELLOW)
    pop(d, t, 2.6, 1150, "...still waiting", INTER, 72, WHITE, stroke=6)
    return flash(img, t)

def s_cta(t):
    img = frame_base(t); d = ImageDraw.Draw(img); brand(d)
    pop(d, t, 0.1, 600, "FOLLOW", ANTON, 150, WHITE)
    pop(d, t, 0.4, 790, "GTA 6", ANTON, 230, YELLOW)
    pop(d, t, 0.6, 990, "INSIDER", ANTON, 200, PINK, sc=WHITE)
    if t > 1.1:
        s = 1 + 0.06 * math.sin((t - 1.1) * 8)
        pill(d, 1180, "SUBSCRIBE  +  LIKE", (230, 30, 40), size=int(58 * s))
    return flash(img, t)

SCENES = [("01", s_hook, 3.5), ("02", s_money, 5.5), ("03", s_copies, 5.0),
          ("04", s_robbery, 6.5), ("05", s_pc, 5.0), ("06", s_cta, 4.0)]

def render(name, fn, dur):
    tmp = f"{OUT}/{name}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                          "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(int(round(dur * FPS))):
        p.stdin.write(fn(i / FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, f"{OUT}/{name}.mp4")

if __name__ == "__main__":
    if sys.argv[1:] and sys.argv[1] == "stills":
        for name, fn, dur in SCENES:
            fn(dur * 0.85).save(f"{OUT}/still_{name}.jpg", quality=85)
    else:
        for name, fn, dur in SCENES:
            render(name, fn, dur)
