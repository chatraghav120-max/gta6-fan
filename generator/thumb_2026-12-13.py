"""Thumbnail for 2026-12-13 hidden mechanics video (1280x720, original graphics)."""
import sys
sys.argv = ["x", "none"]
import importlib
L = importlib.import_module("long_hidden_mechanics_2026-12-13")
from PIL import Image, ImageDraw
img = L.frame_base(0.3); d = ImageDraw.Draw(img); L.brand(d)
L.pill(d, 80, 210, "10 THINGS GTA 6 NEVER EXPLAINS", L.TEAL, fg=L.DARK, size=48)
L.text_at(d, 80, 430, "HIDDEN", L.ANTON, 270, L.WHITE, stroke=10)
L.text_at(d, 80, 680, "TRICKS!", L.ANTON, 270, L.YELLOW, stroke=10)
e = L.emoji_img("🤫", 520)
img.paste(e, (int(L.SUN_X + 40 - e.width/2), int(L.HORIZON - 300 - e.height/2)), e)
img.resize((1280, 720), Image.LANCZOS).save("/home/claude/gta6-fan/videos/2026-12-13_10-gta6-hidden-mechanics_thumb.jpg", quality=90)
