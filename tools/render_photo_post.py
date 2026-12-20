"""Photo post renderer for @waghagro: शेतकऱ्याचं मनोगत and टीम वाघ ॲग्रो.

Usage:  python3 render_photo_post.py <info.txt> <out.png>
info.txt is simple "key: value" lines (UTF-8):
  type: manogat            (or: team)
  photo: ramesh.jpg        (path relative to info.txt)
  name: रमेश पाटील
  line2: टेंभुर्णी, ता. माढा          (मनोगत: गाव | टीम: पद)
  line3: केळी • ५ एकर • G9            (मनोगत: पीक व क्षेत्र | टीम: काम, अनुभव)
  quote: ...2-4 lines of the person's own words...
  highlight_label: निकाल              (short, 1 word)
  highlight: पहिल्याच प्लॉटमधून निर्यात दर्जाचे २२ टन
  date: सोमवार, २१ डिसेंबर २०२६       (optional)
Needs logo.png next to this script, FreeSans fonts and Pillow with RAQM.
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps

S = 2
W, H = 1080 * S, 1350 * S
FB = "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf"
FR = "/usr/share/fonts/truetype/freefont/FreeSans.ttf"
GREEN_D = (11, 46, 30); GREEN = (14, 90, 42)
GOLD = (244, 183, 49); CREAM = (251, 246, 232); INK = (30, 50, 38); MUTED = (95, 115, 100)
FMUTED = (190, 214, 196); WHITE = (255, 255, 255)
AMBER = (217, 119, 6); TEAL = (13, 148, 136)
HERE = os.path.dirname(os.path.abspath(__file__))


def F(p, z): return ImageFont.truetype(p, int(z * S), layout_engine=ImageFont.Layout.RAQM)
def s(v): return int(v * S)


def read_info(path):
    info = {}
    for line in open(path, encoding="utf-8"):
        if ":" in line and not line.strip().startswith("#"):
            k, v = line.split(":", 1)
            info[k.strip().lower()] = v.strip()
    return info


def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def main(info_path, out):
    info = read_info(info_path)
    kind = info.get("type", "manogat")
    pill = "शेतकऱ्याचं मनोगत" if kind == "manogat" else "टीम वाघ ॲग्रो"
    pill_col = AMBER if kind == "manogat" else TEAL
    M = s(80); R = W - M
    PH = s(800)  # photo height

    img = Image.new("RGB", (W, H), CREAM)
    photo_path = os.path.join(os.path.dirname(os.path.abspath(info_path)), info["photo"])
    ph = ImageOps.exif_transpose(Image.open(photo_path)).convert("RGB")
    ph = ImageOps.fit(ph, (W, PH), Image.LANCZOS, centering=(0.5, 0.35))
    img.paste(ph, (0, 0))
    # dark gradient over the lower part of the photo and a light one at the top
    grad = Image.new("L", (1, PH))
    for y in range(PH):
        t = y / PH
        a = 0 if t < 0.45 else int(225 * ((t - 0.45) / 0.55) ** 1.3)
        a = max(a, int(110 * (1 - t / 0.22))) if t < 0.22 else a
        grad.putpixel((0, y), a)
    img.paste(Image.new("RGB", (W, PH), (6, 28, 18)), (0, 0), grad.resize((W, PH)))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, s(12)], fill=GOLD)

    # brand + pill (top left), logo badge (top right)
    d.text((M, s(50)), "शेतकरी न्यूज", font=F(FB, 34), fill=WHITE)
    pf = F(FB, 24); pw = d.textlength(pill, font=pf); py0, phh = s(104), s(54)
    d.rounded_rectangle([M, py0, M + s(56) + pw + s(28), py0 + phh], radius=phh // 2, fill=pill_col)
    d.ellipse([M + s(26), py0 + phh // 2 - s(8), M + s(42), py0 + phh // 2 + s(8)], fill=WHITE)
    d.text((M + s(56), py0 + phh // 2), pill, font=pf, fill=WHITE, anchor="lm")
    logo = Image.open(os.path.join(HERE, "logo.png")).convert("RGBA")
    bw, bh = s(140), s(166); bx, by = R - bw, s(40)
    badge = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    ImageDraw.Draw(badge).rounded_rectangle([0, 0, bw - 1, bh - 1], radius=s(20), fill=CREAM + (255,), outline=GOLD + (255,), width=s(3))
    lh = bh - s(24); lw = int(logo.width * lh / logo.height)
    badge.alpha_composite(logo.resize((lw, lh), Image.LANCZOS), ((bw - lw) // 2, s(12)))
    img.paste(badge, (bx, by), badge)

    # name block on the photo
    d.text((M, PH - s(150)), info["name"], font=F(FB, 60), fill=WHITE)
    sub = "  •  ".join(x for x in [info.get("line2", ""), info.get("line3", "")] if x)
    d.text((M, PH - s(66)), sub, font=F(FR, 28), fill=GOLD)
    d.rectangle([0, PH - s(6), W, PH], fill=GOLD)

    # quote
    y = PH + s(40)
    d.text((M - s(6), y - s(20)), "“", font=F(FB, 150), fill=GOLD)
    qf = F(FB, 34); lines = wrap(d, info["quote"], qf, R - M - s(70))
    if len(lines) > 4:
        qf = F(FB, 30); lines = wrap(d, info["quote"], qf, R - M - s(70))
    if len(lines) > 5:
        print("WARNING: quote too long, shorten it", file=sys.stderr)
    qy = y + s(10)
    step = s(52) if qf.size == s(34) else s(46)
    for ln in lines[:5]:
        d.text((M + s(70), qy), ln, font=qf, fill=INK); qy += step

    # highlight strip
    hy = max(qy + s(24), s(1050))
    if info.get("highlight"):
        d.rounded_rectangle([M, hy, R, hy + s(92)], radius=s(18), fill=GREEN_D)
        lab = info.get("highlight_label", "निकाल")
        lf = F(FB, 34); lwid = d.textlength(lab, font=lf)
        d.text((M + s(28), hy + s(46)), lab, font=lf, fill=GOLD, anchor="lm")
        hf = F(FR, 26); hl = info["highlight"]
        maxw = R - M - s(28) - lwid - s(56)
        while d.textlength(hl, font=hf) > maxw and hf.size > s(20):
            hf = F(FR, hf.size / S - 1)
        d.text((M + s(28) + lwid + s(28), hy + s(46)), hl, font=hf, fill=CREAM, anchor="lm")

    if info.get("date"):
        d.text((R, s(1162)), info["date"], font=F(FR, 21), fill=(190, 135, 10), anchor="rm")

    # footer (same as the fact post)
    fy = s(1190)
    d.rectangle([0, fy, W, H], fill=GREEN_D); d.rectangle([0, fy, W, fy + s(6)], fill=GOLD)
    d.text((M, fy + s(54)), "वाघ ॲग्रो प्रा. लि.", font=F(FB, 34), fill=GOLD, anchor="lm")
    d.text((M, fy + s(110)), "लवंग, सोलापूर • शेतापासून जागतिक बाजारपेठेपर्यंत", font=F(FR, 20), fill=FMUTED, anchor="lm")
    d.text((R, fy + s(48)), "संपर्क करा", font=F(FR, 20), fill=FMUTED, anchor="rm")
    d.text((R, fy + s(98)), "8390002226 / 7448041444", font=F(FB, 32), fill=CREAM, anchor="rm")

    img.resize((1080, 1350), Image.LANCZOS).save(out)
    print("saved", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
