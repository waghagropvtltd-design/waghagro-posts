"""Packing / quality post for @waghagro in Suyog's existing style: full-colour photo,
yellow brush strip at the top with one Marathi line (black) and one English line (red),
logo top right, date chip, faint @waghagro watermark, footer text left and right.

Usage: python3 render_packing.py <info.txt> <out.png>
info.txt (key: value):
  photo: packing.jpg
  line1: आजची निर्यात दर्जाची पॅकिंग         (Marathi, black)
  line2: Packed with Care. Quality Always.     (English, red)
  date: सोमवार, २१ डिसेंबर २०२६              (optional chip under the strip)
  points: फोम शीटमध्ये सुरक्षित पॅकिंग | ताजी, हिरवी केळी   (optional, up to 3, separated by |)
  focus: 0.5
Needs logo.png and Mukta-800.ttf / Mukta-700.ttf next to this script.
"""
import os, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, S = 1080, 1350, 2
YEL = (245, 210, 26); RED = (200, 30, 30); BLACK = (20, 20, 20); GREEN_D = (11, 46, 30); GOLD = (244, 183, 49)


def F(w, size): return ImageFont.truetype(os.path.join(HERE, f"Mukta-{w}.ttf"), int(size * S), layout_engine=ImageFont.Layout.RAQM)


def read_info(path):
    info = {}
    for line in open(path, encoding="utf-8"):
        if ":" in line and not line.strip().startswith("#"):
            k, v = line.split(":", 1); info[k.strip().lower()] = v.strip()
    return info


def brush(w, h, seed=7):
    """Yellow brush-stroke shape with rough edges, as an RGBA layer."""
    rnd = random.Random(seed)
    lay = Image.new("L", (w, h), 0); d = ImageDraw.Draw(lay)
    m = int(h * 0.14)
    top = [(x, m + rnd.randint(-m // 2, m // 2)) for x in range(int(w * .04), int(w * .96), max(6, w // 90))]
    bot = [(x, h - m + rnd.randint(-m // 2, m // 2)) for x in range(int(w * .96), int(w * .04), -max(6, w // 90))]
    left = [(int(w * .04) - rnd.randint(0, int(w * .04)), y) for y in range(h - m, m, -max(6, h // 14))]
    right = [(int(w * .96) + rnd.randint(0, int(w * .04)), y) for y in range(m, h - m, max(6, h // 14))]
    d.polygon(top + right + bot + left, fill=255)
    for _ in range(14):  # dry-brush streaks sticking out
        y = rnd.randint(m, h - m); x0 = rnd.choice([rnd.randint(0, int(w * .12)), rnd.randint(int(w * .82), w)])
        d.line([(x0, y), (x0 + rnd.randint(40, 160) * (1 if x0 < w / 2 else -1), y + rnd.randint(-6, 6))], fill=255, width=rnd.randint(3, 9))
    for _ in range(10):  # thin gaps inside the stroke
        y = rnd.randint(m, h - m); x0 = rnd.randint(0, w)
        d.line([(x0, y), (x0 + rnd.randint(60, 220), y + rnd.randint(-3, 3))], fill=0, width=rnd.randint(1, 3))
    lay = lay.filter(ImageFilter.GaussianBlur(1.2))
    out = Image.new("RGBA", (w, h), YEL + (0,)); out.putalpha(lay)
    return out


def main(info_path, out):
    info = read_info(info_path)
    base = os.path.dirname(os.path.abspath(info_path))
    ph = ImageOps.exif_transpose(Image.open(os.path.join(base, info["photo"]))).convert("RGB")
    ph = ImageOps.fit(ph, (W * S, H * S), Image.LANCZOS, centering=(float(info.get("focus", .5)), .5))
    ph = ph.filter(ImageFilter.UnsharpMask(radius=3, percent=60, threshold=2))
    img = ph.convert("RGBA")

    # dark fade at the bottom for footer text
    band = Image.new("L", (1, 220 * S))
    for y in range(220 * S): band.putpixel((0, y), int(185 * (y / (220 * S)) ** 1.5))
    img.alpha_composite(Image.merge("RGBA", (*Image.new("RGB", (W * S, 220 * S), (8, 18, 10)).split(), band.resize((W * S, 220 * S)))), (0, (H - 220) * S))

    # brush strip + text
    l1f, l2f = F(800, 66), F(800, 46)
    bw, bh = 960 * S, 250 * S
    strip = brush(bw, bh)
    bx, by = (W * S - bw) // 2, 150 * S
    img.alpha_composite(strip, (bx, by))
    d = ImageDraw.Draw(img)
    cxm = W * S // 2
    d.text((cxm, by + bh * 0.40), info["line1"], font=l1f, fill=BLACK, anchor="mm")
    d.text((cxm, by + bh * 0.72), info["line2"], font=l2f, fill=RED, anchor="mm")

    # date chip
    if info.get("date"):
        df = F(700, 26); tw = d.textlength(info["date"], font=df)
        cy = by + bh + 24 * S
        d.rounded_rectangle([cxm - tw / 2 - 26 * S, cy, cxm + tw / 2 + 26 * S, cy + 52 * S], radius=26 * S, fill=GREEN_D + (235,))
        d.text((cxm, cy + 26 * S), info["date"], font=df, fill=GOLD, anchor="mm")

    # logo top right
    logo = Image.open(os.path.join(HERE, "logo.png")).convert("RGBA")
    lh = 140 * S; lw = int(logo.width * lh / logo.height)
    lg = logo.resize((lw, lh), Image.LANCZOS)
    glow = Image.new("RGBA", (lw + 40 * S, lh + 40 * S), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([0, 0, glow.width - 1, glow.height - 1], fill=(255, 255, 255, 150))
    glow = glow.filter(ImageFilter.GaussianBlur(14 * S))
    img.alpha_composite(glow, (W * S - lw - 44 * S, 2 * S))
    img.alpha_composite(lg, (W * S - lw - 24 * S, 20 * S))
    d = ImageDraw.Draw(img)

    # quality points
    pts = [p.strip() for p in info.get("points", "").split("|") if p.strip()][:3]
    y = (H - 150 - 66 * len(pts)) * S
    pf = F(700, 30)
    for p in pts:
        tw = d.textlength(p, font=pf)
        d.rounded_rectangle([40 * S, y, 40 * S + tw + 84 * S, y + 54 * S], radius=12 * S, fill=(255, 255, 255, 228))
        d.ellipse([58 * S, y + 17 * S, 78 * S, y + 37 * S], fill=(18, 85, 43))
        d.line([(62 * S, y + 27 * S), (67 * S, y + 32 * S), (74 * S, y + 22 * S)], fill=(255, 255, 255), width=3 * S)
        d.text((92 * S, y + 27 * S), p, font=pf, fill=GREEN_D, anchor="lm")
        y += 66 * S

    # watermark + footer
    d.text((cxm, (H - 82) * S), "@waghagro", font=F(700, 34), fill=(255, 255, 255, 150), anchor="mm")
    ff = F(700, 26)
    d.text((26 * S, (H - 34) * S), "वाघ ॲग्रो प्रा. लि.", font=ff, fill=(240, 240, 235), anchor="lm")
    d.text(((W - 26) * S, (H - 34) * S), "संपर्क करा - 8390002226 / 7448041444", font=ff, fill=(240, 240, 235), anchor="rm")

    img.convert("RGB").resize((W, H), Image.LANCZOS).save(out)
    print("saved", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
