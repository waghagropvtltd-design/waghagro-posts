"""'विश्वास' farmer testimonial post for @waghagro (Suyog's existing approved style).

Style: photo in black & white with only the bananas kept in colour, logo top right,
white quote card bottom right with green text, then name, village and harvest line,
footer text "वाघ ॲग्रो प्रा. लि." left and contact numbers right.

Usage: python3 render_vishwas.py <info.txt> <out.png>
info.txt (key: value, UTF-8):
  photo: sachin.jpg              (relative to info.txt; best: vertical, farmer holding a banana hand)
  quote: शेतकऱ्यांचा विश्वास जपून काम करणारी टीम म्हणजे वाघ ॲग्रो प्रा. लि. ...
  name: सचिन मगर
  village: निमगाव
  boxes: 614                      (optional, harvested boxes)
  date: 11.05.2026                (optional, harvest date)
  color: selective                (selective = B&W + coloured bananas, full = keep photo as is)
  focus: 0.5                      (optional, 0 = keep left side of photo, 1 = right side)
  quote_marks: no                 (use when the card text is Wagh Agro's own line, not the farmer's words)
  crop_bottom: 140                (optional, pixels to cut from the bottom, e.g. a camera watermark)
Needs logo.png and Mukta-700.ttf / Mukta-800.ttf next to this script.
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1350
S = 2  # supersample for crisp text
GREEN_T = (62, 110, 30); INK = (34, 40, 30); BORDER = (196, 214, 170)
DEV = str.maketrans("0123456789", "०१२३४५६७८९")


def F(w, size): return ImageFont.truetype(os.path.join(HERE, f"Mukta-{w}.ttf"), int(size * S), layout_engine=ImageFont.Layout.RAQM)


def read_info(path):
    info = {}
    for line in open(path, encoding="utf-8"):
        if ":" in line and not line.strip().startswith("#"):
            k, v = line.split(":", 1); info[k.strip().lower()] = v.strip()
    return info


def selective(img):
    """Grey everything except light yellow-green banana skin."""
    hsv = np.asarray(img.convert("HSV")).astype(np.int16)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    # PIL hue 0-255: yellow ~ 43, green ~ 85. Bananas: bright, saturated yellow-green.
    m = ((h >= 34) & (h <= 80) & (s >= 95) & (v >= 115)).astype(np.uint8) * 255
    mask = Image.fromarray(m, "L").filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(3))
    grey = ImageOps.grayscale(img)
    grey = ImageOps.autocontrast(grey, cutoff=1).convert("RGB")
    out = grey.copy(); out.paste(img, (0, 0), mask)
    return out


def wrap(d, text, font, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def main(info_path, out):
    info = read_info(info_path)
    base = os.path.dirname(os.path.abspath(info_path))
    ph = ImageOps.exif_transpose(Image.open(os.path.join(base, info["photo"]))).convert("RGB")
    cb = int(info.get("crop_bottom", 0))
    if cb: ph = ph.crop((0, 0, ph.width, ph.height - cb))
    focus = float(info.get("focus", 0.5))
    ph = ImageOps.fit(ph, (W * S, H * S), Image.LANCZOS, centering=(focus, 0.4))
    if info.get("color", "selective") == "selective":
        ph = selective(ph)
    img = ph
    # soft dark band at the bottom for the footer text
    band = Image.new("L", (1, 160 * S))
    for y in range(160 * S): band.putpixel((0, y), int(150 * (y / (160 * S)) ** 1.6))
    img.paste(Image.new("RGB", (W * S, 160 * S), (10, 20, 12)), (0, (H - 160) * S), band.resize((W * S, 160 * S)))
    d = ImageDraw.Draw(img)

    # logo top right
    logo = Image.open(os.path.join(HERE, "logo.png")).convert("RGBA")
    lh = 150 * S; lw = int(logo.width * lh / logo.height)
    img.paste(logo.resize((lw, lh), Image.LANCZOS), (W * S - lw - 24 * S, 22 * S), logo.resize((lw, lh), Image.LANCZOS))

    # quote card bottom right
    cx0, cx1 = 380 * S, (W - 40) * S
    pad = 30 * S
    qf = F(700, 31); nf = F(800, 27); hf = F(800, 25)
    quote = info["quote"].strip("\"“”")
    if info.get("quote_marks", "yes") != "no":
        quote = "“" + quote + "”"
    lines = wrap(d, quote, qf, cx1 - cx0 - 2 * pad)
    if len(lines) > 6:
        qf = F(700, 27); lines = wrap(d, quote, qf, cx1 - cx0 - 2 * pad)
    lh_q = int(qf.size * 1.42)
    name_line = info["name"] + (", " + info["village"] if info.get("village") else "")
    harvest = ""
    if info.get("boxes"):
        harvest = f"हार्वेस्टिंग: {info['boxes']} बॉक्स" + (f" | {info['date']}" if info.get("date") else "")
    harvest = harvest.translate(DEV)
    card_h = pad + len(lines) * lh_q + 26 * S + int(nf.size * 1.3) + (int(hf.size * 1.35) if harvest else 0) + pad
    cy1 = (H - 92) * S; cy0 = cy1 - card_h
    d.rectangle([cx0, cy0, cx1, cy1], fill=(255, 255, 255), outline=BORDER, width=2 * S)
    y = cy0 + pad
    for ln in lines:
        d.text((cx0 + pad, y), ln, font=qf, fill=GREEN_T); y += lh_q
    y += 26 * S
    if info.get("quote_marks", "yes") != "no":
        d.rectangle([cx0 + pad, y + nf.size // 2 - 2 * S, cx0 + pad + 26 * S, y + nf.size // 2 + 2 * S], fill=INK)
        d.text((cx0 + pad + 40 * S, y), name_line, font=nf, fill=INK)
    else:  # card text is Wagh Agro's line, so do not attribute it to the farmer
        d.text((cx0 + pad, y), "शेतकरी: " + name_line, font=nf, fill=INK)
    y += int(nf.size * 1.3)
    if harvest:
        d.text((cx0 + pad, y), harvest, font=hf, fill=INK)

    # footer text
    ff = F(700, 26)
    d.text((26 * S, (H - 36) * S), "वाघ ॲग्रो प्रा. लि.", font=ff, fill=(235, 235, 230), anchor="lm")
    d.text(((W - 26) * S, (H - 36) * S), "संपर्क करा - 8390002226 / 7448041444", font=ff, fill=(235, 235, 230), anchor="rm")

    img.resize((W, H), Image.LANCZOS).save(out)
    print("saved", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
