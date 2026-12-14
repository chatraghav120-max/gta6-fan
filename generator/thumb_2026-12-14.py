"""Thumbnail for 2026-12-14 weekly news recap video (1280x720, original graphics)."""
import sys
sys.argv = ["x", "none"]
import importlib
L = importlib.import_module("long_weekly_recap_2026-12-14")
from PIL import Image, ImageDraw
img = L.frame_base(0.3); d = ImageDraw.Draw(img); L.brand(d)
L.pill(d, 80, 210, "GTA 6 WEEKLY RECAP  ·  DEC 8 - 14", L.TEAL, fg=L.DARK, size=48)
L.text_at(d, 80, 430, "HUGE", L.ANTON, 270, L.WHITE, stroke=10)
L.text_at(d, 80, 680, "WEEK!", L.ANTON, 270, L.YELLOW, stroke=10)
e = L.emoji_img("🏆", 520)
img.paste(e, (int(L.SUN_X + 40 - e.width/2), int(L.HORIZON - 300 - e.height/2)), e)
img.resize((1280, 720), Image.LANCZOS).save("/home/claude/gta6-fan/videos/2026-12-14_gta6-weekly-recap-dec-8-14_thumb.jpg", quality=90)
