"""Thumbnail for 2026-12-10 easter eggs video (1280x720, original graphics)."""
import sys
sys.argv = ["x", "none"]
import importlib
L = importlib.import_module("long_easter_eggs_2026-12-10")
from PIL import Image, ImageDraw
img = L.frame_base(0.3); d = ImageDraw.Draw(img); L.brand(d)
L.pill(d, 80, 210, "10 PLAYER-FOUND SECRETS", L.PINK, size=48)
L.text_at(d, 80, 430, "SECRETS", L.ANTON, 250, L.WHITE, stroke=10)
L.text_at(d, 80, 670, "YOU MISSED", L.ANTON, 200, L.YELLOW, stroke=10)
e = L.emoji_img("🥚", 520)
img.paste(e, (int(L.SUN_X - e.width/2), int(L.HORIZON - 300 - e.height/2)), e)
img.resize((1280, 720), Image.LANCZOS).save("/home/claude/gta6-fan/videos/2026-12-10_10-gta6-easter-eggs_thumb.jpg", quality=90)
