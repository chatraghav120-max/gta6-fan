import sys, os
sys.path.insert(0, "/home/claude/gta")
import make as M
from make import *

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

TIPS = [
 ("MONEY TIP #1", ORANGE, "BANK IT", "Use an ATM, fast", ["Cash you carry can be lost", "if you die or get arrested.", "Deposit after every job."], "All chapters"),
 ("MONEY TIP #2", ORANGE, "~$2,600", "Kenton's treasure dives", ["3 wreck dives in the Keys.", "Sell straight to Kenton.", "Zero cops, zero gunfights."], "Chapter 1 · after Island Dreams"),
 ("MONEY TIP #3", ORANGE, "$1,000+", "Steal cars for Moses", ["His garage: Port Gellhorn.", "Check payouts on the map.", "Every dent cuts the price!"], "Chapter 2"),
 ("MONEY TIP #4", ORANGE, "$30,000+", "Randy's Wish List", ["Deliver the supercars", "he asks for.", "Big pay, low risk."], "Mid Chapter 3 · reported payouts"),
 ("MONEY TIP #5", ORANGE, "$205,000", "Big bank vaults", ["The biggest payday", "in the game, per vault.", "Bring a getaway bike."], "Unlocks end of Chapter 4"),
 ("CAR TIP #1", TEAL, "SPEED 9.2", "Truffade Thrax", ["Fastest car in the game.", "Andrew Node's mansion,", "Starfish Island. No tracker."], "Finish the 'No Flusher' side quest"),
 ("CAR TIP #2", TEAL, "SELLS $33K", "Royal Ruby Emerus", ["Vespucci Island mansion.", "Keys inside, no tracker.", "Hop the side hedge!"], "Best-value supercar"),
 ("CAR TIP #3", TEAL, "EARLY BEAST", "Firebug Dominator", ["Red muscle car at the", "La Cascara Motel,", "western Port Gellhorn."], "Gang hideout · expect guards"),
]

def make_tip(tag, col, stat, title, lines, note):
    def fn(t):
        img = frame_base(t); d = ImageDraw.Draw(img); brand(d)
        pill(d, 470, tag, col, fg=(20, 6, 30) if col == TEAL else WHITE)
        popfit(d, t, 0.15, 680, stat, ANTON, 190, YELLOW)
        popfit(d, t, 0.55, 870, title, ANTON, 110, WHITE if col == ORANGE else TEAL, sc=(20, 6, 30))
        for i, ln in enumerate(lines):
            popfit(d, t, 1.0 + i * 0.25, 1010 + i * 82, ln, INTER, 58, WHITE, stroke=7)
        foot(d, note)
        return flash(img, t)
    return fn

def hook(t):
    sh = 12 if 1.0 < t < 1.3 else 0
    img = frame_base(t, sh); d = ImageDraw.Draw(img); brand(d)
    if t > 0.05: pill(d, 470, "GTA 6 TIPS", PINK)
    popfit(d, t, 0.2, 690, "GET RICH", ANTON, 230, YELLOW)
    popfit(d, t, 0.8, 900, "+ THE BEST", ANTON, 170, WHITE)
    popfit(d, t, 1.3, 1090, "CARS", ANTON, 230, PINK, sc=WHITE)
    return flash(img, t)

def cta(t):
    img = frame_base(t); d = ImageDraw.Draw(img); brand(d)
    popfit(d, t, 0.1, 600, "SAVE THIS!", ANTON, 150, WHITE)
    popfit(d, t, 0.4, 790, "GTA 6", ANTON, 230, YELLOW)
    popfit(d, t, 0.6, 990, "INSIDER", ANTON, 200, PINK, sc=WHITE)
    if t > 1.1:
        s = 1 + 0.06 * math.sin((t - 1.1) * 8)
        pill(d, 1180, "SUBSCRIBE FOR MORE TIPS", (230, 30, 40), size=int(52 * s))
    return flash(img, t)

M.OUT = OUT2 = "/home/claude/gta/tips_out"
os.makedirs(OUT2, exist_ok=True)
SC = [("00", hook, 3.2)] + [(f"{i+1:02d}", make_tip(*tp), 5.6) for i, tp in enumerate(TIPS)] + [("99", cta, 4.0)]

if __name__ == "__main__":
    if sys.argv[1:] == ["stills"]:
        for n, fn, dur in SC:
            fn(dur * 0.9).save(f"{OUT2}/still_{n}.jpg", quality=85)
    else:
        for n, fn, dur in SC:
            M.render(n, fn, dur)
        print(sum(s[2] for s in SC))
