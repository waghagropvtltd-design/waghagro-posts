# New Year 2027, sunrise design (Suyog's final choice, 31 Dec 2026), rebuilt 1 Jan 2027
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = sys.argv[1] if len(sys.argv) > 1 else "posts/2027-01-01/navin-varsh-sunrise.png"
S = 2; W, H = 1080 * S, 1350 * S
def F(w, z): return ImageFont.truetype(f"{ROOT}/tools/Mukta-{w}.ttf", z * S, layout_engine=ImageFont.Layout.RAQM)
def s(v): return int(v * S)

src = Image.open(f"{ROOT}/inbox/canva/shetkari-din-haat.jpg").convert("RGB")
img = src.resize((W, int(src.height * W / src.width)), Image.LANCZOS)
shift = s(330)
canvas = Image.new("RGB", (W, H))
# sky extension: top row of the photo stretched upward, photo fades in over it
row = img.crop((0, 0, W, 1)).filter(ImageFilter.GaussianBlur(s(30)))
canvas.paste(row.resize((W, shift + s(260))), (0, 0))
fade = s(260)
mask = Image.new("L", (W, img.height), 255)
md = ImageDraw.Draw(mask)
for y in range(fade): md.line([(0, y), (W, y)], fill=int(255 * (y / fade) ** 1.5))
canvas.paste(img, (0, shift), mask)

# gentle light veil behind the text block
veil = Image.new("RGBA", (W, H), (0, 0, 0, 0))
vd = ImageDraw.Draw(veil)
for y in range(s(760)):
    a = int(110 * (1 - y / s(760)))
    vd.line([(0, y), (W, y)], fill=(255, 246, 225, a))
canvas = Image.alpha_composite(canvas.convert("RGBA"), veil)

d = ImageDraw.Draw(canvas)
BROWN = (150, 95, 20); GREEN = (14, 90, 42); INK = (60, 40, 15)
cx = W // 2
d.text((cx, s(235)), "नवं वर्ष, नवी सुरुवात!", font=F(700, 50), fill=INK, anchor="mm")
d.text((cx, s(330)), "नवीन वर्षाच्या", font=F(800, 66), fill=BROWN, anchor="mm")
# glow for शुभेच्छा!
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.text((cx, s(445)), "शुभेच्छा!", font=F(800, 120), fill=(255, 250, 220, 255), anchor="mm", stroke_width=s(10), stroke_fill=(255, 250, 220, 255))
glow = glow.filter(ImageFilter.GaussianBlur(s(14)))
canvas = Image.alpha_composite(canvas, glow)
d = ImageDraw.Draw(canvas)
d.text((cx, s(445)), "शुभेच्छा!", font=F(800, 120), fill=GREEN, anchor="mm")
d.text((cx, s(560)), "२०२७ मध्ये बागा हिरव्यागार, घड दर्जेदार", font=F(700, 34), fill=INK, anchor="mm")
d.text((cx, s(608)), "आणि तुमच्या कष्टाला योग्य भाव मिळो!", font=F(700, 34), fill=INK, anchor="mm")

# logo badge top right
logo = Image.open(f"{ROOT}/tools/logo.png").convert("RGBA")
lh = s(130); logo = logo.resize((int(logo.width * lh / logo.height), lh), Image.LANCZOS)
bx, by, pad = W - s(40) - logo.width - s(24), s(34), s(12)
d.rounded_rectangle([bx, by, bx + logo.width + 2 * pad, by + lh + 2 * pad], radius=s(20), fill=(251, 246, 232), outline=(231, 175, 16), width=s(2))
canvas.alpha_composite(logo, (bx + pad, by + pad))

# footer bar
fy = H - s(74)
bar = Image.new("RGBA", (W, s(74)), (14, 59, 46, 235))
canvas.alpha_composite(bar, (0, fy))
d = ImageDraw.Draw(canvas)
d.text((s(40), fy + s(37)), "वाघ ॲग्रो प्रा. लि.", font=F(700, 26), fill=(244, 183, 49), anchor="lm")
d.text((W - s(40), fy + s(37)), "संपर्क करा: 8390002226 / 7448041444", font=F(700, 24), fill="white", anchor="rm")
canvas.convert("RGB").resize((1080, 1350), Image.LANCZOS).save(OUT, optimize=True)
print(OUT)
