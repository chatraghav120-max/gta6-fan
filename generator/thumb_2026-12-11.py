"""Thumbnail for 2026-12-11 side characters video (1280x720, original graphics)."""
import sys
sys.argv = ["x", "none"]
import importlib
L = importlib.import_module("long_side_characters_2026-12-11")
from PIL import Image, ImageDraw
img = L.frame_base(0.3); d = ImageDraw.Draw(img); L.brand(d)
L.pill(d, 80, 210, "10 SIDE CHARACTERS", L.PINK, size=48)
L.text_at(d, 80, 430, "WHO'S", L.ANTON, 260, L.WHITE, stroke=10)
L.text_at(d, 80, 680, "WHO?!", L.ANTON, 260, L.YELLOW, stroke=10)
e = L.emoji_img("🎭", 540)
img.paste(e, (int(L.SUN_X - e.width/2), int(L.HORIZON - 300 - e.height/2)), e)
img.resize((1280, 720), Image.LANCZOS).save("/home/claude/gta6-fan/videos/2026-12-11_gta6-side-characters_thumb.jpg", quality=90)
