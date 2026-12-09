"""Thumbnail for 2026-12-09 Jason & Lucia video (1280x720, original graphics)."""
import sys
sys.argv = ["x", "none"]
import long_jason_lucia_story as L
from PIL import Image, ImageDraw
img = L.frame_base(0.3); d = ImageDraw.Draw(img); L.brand(d)
L.pill(d, 80, 210, "SPOILER WARNING", L.ORANGE, size=48)
L.text_at(d, 80, 420, "JASON", L.ANTON, 250, L.WHITE, stroke=10)
L.text_at(d, 80, 650, "+ LUCIA", L.ANTON, 230, L.YELLOW, stroke=10)
L.text_at(d, 84, 820, "THE FULL LOVE STORY", L.INTER, 64, L.PINK, stroke=7)
e = L.emoji_img("💘", 520)
img.paste(e, (int(L.SUN_X - e.width/2), int(L.HORIZON - 300 - e.height/2)), e)
img.resize((1280, 720), Image.LANCZOS).save("/home/claude/gta6-fan/videos/2026-12-09_jason-lucia-full-story_thumb.jpg", quality=90)
