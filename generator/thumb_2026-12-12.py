"""Thumbnail for 2026-12-12 Leonida map tour video (1280x720, original graphics)."""
import sys
sys.argv = ["x", "none"]
import importlib
L = importlib.import_module("long_map_tour_2026-12-12")
from PIL import Image, ImageDraw
img = L.frame_base(0.3); d = ImageDraw.Draw(img); L.brand(d)
L.pill(d, 80, 210, "8 PLACES TO VISIT", L.TEAL, fg=L.DARK, size=48)
L.text_at(d, 80, 430, "MAP", L.ANTON, 270, L.WHITE, stroke=10)
L.text_at(d, 80, 680, "TOUR!", L.ANTON, 270, L.YELLOW, stroke=10)
e = L.emoji_img("🗺", 560)
img.paste(e, (int(L.SUN_X - e.width/2), int(L.HORIZON - 300 - e.height/2)), e)
img.resize((1280, 720), Image.LANCZOS).save("/home/claude/gta6-fan/videos/2026-12-12_gta6-map-tour-leonida_thumb.jpg", quality=90)
