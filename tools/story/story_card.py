"""Story that looks like Instagram's 'share post to story' card (Suyog, 22 Dec 2026).
usage: python3 story_card.py <post.png> <out_story.png> "<caption first line>"
Blurred colour background from the post itself, white rounded card: header (logo + waghagro), the post, caption line."""
import sys, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
T = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def F(w, sz): return ImageFont.truetype(f"{T}/Mukta-{w}.ttf", sz, layout_engine=ImageFont.Layout.RAQM)
post, out, cap = sys.argv[1], sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else "")
import re; cap = re.sub(r"[\U0001F000-\U0001FFFF\u2600-\u27BF\uFE0F]", "", cap).strip()  # Mukta has no emoji
W, H = 1080, 1920
p = Image.open(post).convert("RGB")
bg = p.resize((W, H)).filter(ImageFilter.GaussianBlur(80))
bg = ImageEnhance.Color(bg).enhance(1.4); bg = ImageEnhance.Brightness(bg).enhance(0.75)
img = bg.convert("RGBA")
cw = 864; ph = int(cw * p.height / p.width); hh, fh = 120, 150
ch = hh + ph + fh; cx = (W - cw) // 2; cy = (H - ch) // 2 - 40
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([cx, cy + 14, cx + cw, cy + ch + 14], 36, fill=(0, 0, 0, 110))
img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24)))
card = Image.new("RGBA", (cw, ch), (255, 255, 255, 255))
card.paste(p.resize((cw, ph), Image.LANCZOS), (0, hh))
d = ImageDraw.Draw(card)
logo = Image.open(f"{T}/logo.png").convert("RGBA"); logo.thumbnail((76, 76))
m = Image.new("L", (76, 76), 0); ImageDraw.Draw(m).ellipse([0, 0, 75, 75], fill=255)
lg = Image.new("RGBA", (76, 76), (255, 255, 255, 255)); lg.paste(logo, ((76 - logo.width) // 2, (76 - logo.height) // 2), logo)
card.paste(lg, (32, 22), m); d.ellipse([31, 21, 108, 98], outline=(220, 220, 220), width=2)
d.text((128, hh // 2), "waghagro", font=F(700, 40), fill=(20, 20, 20), anchor="lm")
y = hh + ph + 34
d.text((32, y), "waghagro", font=F(800, 34), fill=(20, 20, 20))
x = 32 + d.textlength("waghagro ", font=F(800, 34)); f = F(400, 34); t = cap
while d.textlength(t + '…', font=f) > cw - x - 40 and len(t) > 1: t = t[:-1]
if t != cap: t = t.rstrip() + "…"
d.text((x, y), t, font=f, fill=(20, 20, 20))
d.text((32, y + 52), "पूर्ण पोस्ट पाहण्यासाठी @waghagro प्रोफाइलवर जा", font=F(400, 26), fill=(120, 120, 120))
mask = Image.new("L", (cw, ch), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, cw - 1, ch - 1], 36, fill=255)
img.paste(card, (cx, cy), mask)
img.convert("RGB").save(out, quality=95); print("saved", out)
