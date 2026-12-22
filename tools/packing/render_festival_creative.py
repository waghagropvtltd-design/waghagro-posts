"""Festival post, creative variant (Suyog, 22 Dec 2026): full-bleed 4:5 picture, the greeting sits on a
dark-green glass panel with a gold frame, so it never blends into a golden sky.
usage: render_festival_creative.py <photo> <out.png> "<pill>" "<line1>|<line2>" "<white line 1>/<white line 2>" """
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
photo, out, pill, greet, sub = sys.argv[1:6]; g1, g2 = greet.split('|'); subl = sub.split('/')
W2, H2 = W*S, H*S
ph = ImageOps.exif_transpose(Image.open(photo)).convert('RGB')
ph = ImageOps.fit(ph, (W2, H2), Image.LANCZOS, centering=(0.5, 0.5))
img = ph.convert('RGBA')
# soft darkening only at the very top for the logo / pill, and bottom for the footer
g = Image.new('L', (1, s(260)))
for y in range(s(260)): g.putpixel((0, y), int(120*(1-y/s(260))**1.6))
img.alpha_composite(Image.merge('RGBA', (*Image.new('RGB', (W2, s(260)), (6, 20, 12)).split(), g.resize((W2, s(260))))), (0, 0))
fade_bottom(img, s(230))
d = ImageDraw.Draw(img)
# --- glass panel ---
x0, y0, x1 = s(48), s(118), s(596)
fg1 = F(800, 64); fg2 = F(800, 64); fs = F(700, 30)
h = s(36) + s(78) + s(108) + s(30) + len(subl)*s(42) + s(26)
y1 = y0 + h
crop = img.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(s(14)))
glass = Image.blend(crop.convert('RGB'), Image.new('RGB', crop.size, (10, 52, 30)), 0.62).convert('RGBA')
m = Image.new('L', crop.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, crop.width-1, crop.height-1], s(30), fill=255)
sh = Image.new('RGBA', (W2, H2), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([x0, y0+s(10), x1, y1+s(10)], s(30), fill=(0, 0, 0, 120))
img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(s(16))))
img.paste(glass, (x0, y0), m)
d = ImageDraw.Draw(img)
d.rounded_rectangle([x0, y0, x1, y1], s(30), outline=GOLD, width=s(3))
d.rounded_rectangle([x0+s(10), y0+s(10), x1-s(10), y1-s(10)], s(24), outline=(244, 183, 49, 90), width=s(1))
# pill on the panel's top edge
pf = F(700, 25); pw = d.textlength(pill, font=pf)
px = x0 + s(36); d.rounded_rectangle([px, y0-s(24), px+pw+s(44), y0+s(24)], s(24), fill=GOLD)
d.text((px+s(22), y0), pill, font=pf, fill=DG, anchor='lm')
# greeting: white line + gold gradient line
ty = y0 + s(36)
d.text((x0+s(36), ty), g1, font=fg1, fill=(255, 255, 255))
ty += s(78)
bb = d.textbbox((x0+s(36), ty), g2, font=fg2)
grad = Image.new('RGBA', (bb[2]-bb[0], bb[3]-bb[1]))
for yy in range(grad.height):
    t = yy/max(1, grad.height-1); c = tuple(int(a+(b-a)*t) for a, b in zip((255, 214, 92), (232, 150, 20)))
    ImageDraw.Draw(grad).line([(0, yy), (grad.width, yy)], fill=c+(255,))
tm = Image.new('L', grad.size, 0); ImageDraw.Draw(tm).text((-(bb[0]-(x0+s(36))), -(bb[1]-ty)), g2, font=fg2, fill=255)
img.paste(grad, (bb[0], bb[1]), tm); d = ImageDraw.Draw(img)
ty += s(108)
# ornament divider: line, leaf diamond, line
cx = x0 + s(36); d.line([(cx, ty+s(10)), (cx+s(120), ty+s(10))], fill=GOLD, width=s(3))
d.polygon([(cx+s(134), ty+s(10)), (cx+s(146), ty), (cx+s(158), ty+s(10)), (cx+s(146), ty+s(20))], fill=GOLD)
d.line([(cx+s(172), ty+s(10)), (cx+s(292), ty+s(10))], fill=GOLD, width=s(3))
ty += s(30)
for ln in subl:
    d.text((x0+s(36), ty), ln, font=fs, fill=(250, 246, 232)); ty += s(42)
logo(img); ImageDraw.Draw(img).text((W2//2, H2-s(86)), "@waghagro", font=F(700, 32), fill=(255, 255, 255, 170), anchor='mm')
footer(img); img.convert('RGB').resize((W, H), Image.LANCZOS).save(out, quality=96); print("saved", out)
