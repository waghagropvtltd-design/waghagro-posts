"""Render a @waghagro post PNG from a JSON spec.
Usage: python tools/render_spec.py posts/2026-12-21/news.json   -> writes posts/2026-12-21/news.png
Spec "template": "news" (1080x1080) or "fact" (1080x1350). See tools/spec_examples/.
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
LOGO = os.path.join(HERE, "logo.png")
FB = "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf"
FR = "/usr/share/fonts/truetype/freefont/FreeSans.ttf"
# Mukta (in tools/) renders Marathi conjuncts cleanly; used by the fact template (Suyog, 21 Dec 2026)
MB = os.path.join(HERE, "Mukta-800.ttf"); MR = os.path.join(HERE, "Mukta-400.ttf"); MM = os.path.join(HERE, "Mukta-700.ttf")
S = 2
def F(p, z): return ImageFont.truetype(p, int(z * S), layout_engine=ImageFont.Layout.RAQM)
def s(v): return int(v * S)
def rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def news(sp):
    W = H = 1080 * S
    BG = (14, 59, 46); BG2 = (11, 46, 34); CARD = (24, 82, 58)
    GOLD = (244, 183, 49); CREAM = (251, 246, 232); WHITE = (255, 255, 255); MUTED = (170, 196, 180)
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, s(12)], fill=GOLD)
    lay = Image.new("L", (W, H), 0); ld = ImageDraw.Draw(lay)
    cx, base = s(950), s(958)
    ld.rounded_rectangle([cx - s(14), s(800), cx + s(14), base], radius=s(14), fill=255)
    leafL = Image.new("L", (s(260), s(130)), 0); ImageDraw.Draw(leafL).ellipse([0, 0, s(259), s(129)], fill=255)
    leafR = leafL.copy()
    leafL = leafL.rotate(-28, expand=True, resample=Image.BICUBIC)
    leafR = leafR.rotate(28, expand=True, resample=Image.BICUBIC)
    lay.paste(255, (cx - leafL.width + s(20), s(700)), leafL)
    lay.paste(255, (cx - s(20), s(700)), leafR)
    img.paste(Image.new("RGB", (W, H), (22, 72, 54)), (0, 0), lay); d = ImageDraw.Draw(img)
    d.rounded_rectangle([s(80), s(70), s(146), s(136)], radius=s(16), fill=GOLD)
    d.ellipse([s(90), s(86), s(112), s(104)], fill=BG2); d.ellipse([s(114), s(86), s(136), s(104)], fill=BG2)
    d.rectangle([s(111), s(96), s(115), s(126)], fill=BG2)
    d.text((s(166), s(66)), "शेतकरी न्यूज", font=F(FB, 40), fill=WHITE)
    d.text((s(168), s(116)), "रोजची शेती • सरकारी योजना • जागतिक बातमी", font=F(FR, 19), fill=MUTED)
    logo = Image.open(LOGO).convert("RGBA")
    bw, bh = s(168), s(200); bx, by = W - s(80) - bw, s(44)
    badge = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    ImageDraw.Draw(badge).rounded_rectangle([0, 0, bw - 1, bh - 1], radius=s(22), fill=CREAM + (255,), outline=GOLD + (255,), width=s(3))
    lh = bh - s(28); lw = int(logo.width * lh / logo.height)
    badge.alpha_composite(logo.resize((lw, lh), Image.LANCZOS), ((bw - lw) // 2, s(14)))
    img.paste(badge, (bx, by), badge)
    pf = F(FR, 25); pill = sp["pill"]; pw = d.textlength(pill, font=pf)
    px0, py0, ph_ = s(80), s(210), s(58)
    d.rounded_rectangle([px0, py0, px0 + s(88) + pw, py0 + ph_], radius=ph_ // 2, fill=rgb(sp.get("pill_color", "#2563EB")))
    d.ellipse([px0 + s(28), py0 + ph_ // 2 - s(8), px0 + s(44), py0 + ph_ // 2 + s(8)], fill=WHITE)
    d.text((px0 + s(58), py0 + ph_ // 2), pill, font=pf, fill=WHITE, anchor="lm")
    hf = F(FB, sp.get("headline_size", 58))
    d.text((s(80), s(300)), sp["headline"][0], font=hf, fill=WHITE)
    d.text((s(80), s(380)), sp["headline"][1], font=hf, fill=GOLD)
    y = s(490)
    d.rounded_rectangle([s(80), y, W - s(80), y + s(150)], radius=s(20), fill=CARD)
    d.rounded_rectangle([s(80), y, s(92), y + s(150)], radius=s(6), fill=GOLD)
    d.text((s(124), y + s(26)), sp["stat"], font=F(FB, sp.get("stat_size", 92)), fill=GOLD)
    d.text((s(360), y + s(36)), sp["stat_text"][0], font=F(FR, 27), fill=WHITE)
    d.text((s(360), y + s(80)), sp["stat_text"][1], font=F(FR, 27), fill=WHITE)
    bf = F(FR, 30); y = s(690)
    for t in sp["bullets"]:
        d.polygon([(s(84), y + s(8)), (s(84), y + s(30)), (s(104), y + s(19))], fill=GOLD)
        d.text((s(124), y), t, font=bf, fill=WHITE); y += s(62)
    d.text((s(80), s(900)), sp["source"], font=F(FR, 21), fill=MUTED)
    dfn = F(FR, 21)
    d.text((W - s(80) - d.textlength(sp["date"], font=dfn), s(900)), sp["date"], font=dfn, fill=GOLD)
    fy = s(958)
    d.rectangle([0, fy, W, H], fill=BG2); d.rectangle([0, fy, W, fy + s(5)], fill=GOLD)
    d.text((s(80), fy + s(24)), "वाघ ॲग्रो प्रा. लि.", font=F(FB, 30), fill=GOLD)
    d.text((s(80), fy + s(70)), "केळी निर्यात • शेतापासून जागतिक बाजारपेठेपर्यंत", font=F(FR, 19), fill=MUTED)
    cf = F(FR, 19); lab = "संपर्क करा"
    d.text((W - s(80) - d.textlength(lab, font=cf), fy + s(22)), lab, font=cf, fill=MUTED)
    ph = "8390002226 / 7448041444"; pf2 = F(FB, 30)
    d.text((W - s(80) - d.textlength(ph, font=pf2), fy + s(56)), ph, font=pf2, fill=WHITE)
    return img.resize((1080, 1080), Image.LANCZOS)


def fact(sp):
    W, H = 1080 * S, 1350 * S
    GREEN_D = (11, 46, 30); GREEN = (14, 90, 42)
    GOLD = (244, 183, 49); CREAM = (251, 246, 232); INK = (30, 50, 38); MUTED = (95, 115, 100); FMUTED = (190, 214, 196)
    M = s(80); R = W - M
    img = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(img)
    d.text((s(640), s(230)), "?", font=F(FB, 900), fill=(240, 230, 200))
    d.rectangle([0, 0, s(18), H], fill=GREEN)
    d.text((M, s(60)), "शेतकरी न्यूज", font=F(MM, 34), fill=GREEN)
    d.text((M + s(2), s(104)), sp.get("subtitle", "शेती ज्ञान • पाणी • तंत्रज्ञान"), font=F(MR, 20), fill=MUTED)
    logo = Image.open(LOGO).convert("RGBA")
    lh = s(150); lw = int(logo.width * lh / logo.height); lg = logo.resize((lw, lh), Image.LANCZOS)
    img.paste(lg, (R - lw, s(44)), lg)
    tb0, tb1 = s(230), s(400)
    d.rounded_rectangle([M, tb0, R, tb1], radius=s(28), fill=GREEN)
    cy = (tb0 + tb1) // 2; cx = M + s(87)
    d.ellipse([cx - s(57), cy - s(57), cx + s(57), cy + s(57)], fill=GOLD)
    d.text((cx, cy + s(6)), "?", font=F(FB, 84), fill=GREEN_D, anchor="mm")
    tx = cx + s(87)
    d.text((tx, cy - s(4)), "तुम्हाला हे", font=F(MM, 46), fill=CREAM, anchor="ls")
    d.text((tx, cy + s(52)), "माहित आहे का?", font=F(MM, 46), fill=GOLD, anchor="ls")
    bf = F(MR, 36); y = s(450)
    for line in sp["question"]:
        d.text((M, y), line, font=bf, fill=INK); y += s(54)
    y += s(36); gap = s(60); cw = (R - M - 2 * gap) // 3
    cols = [M, M + cw + gap, M + 2 * (cw + gap)]
    tf = F(MM, 48)
    for i, (top, bottom) in enumerate(sp["values"]):
        fg = GREEN if i == 2 else GREEN_D
        d.text((cols[i] + cw / 2, y + s(50)), top, font=tf, fill=fg, anchor="mm")
        d.text((cols[i] + cw / 2, y + s(112)), bottom, font=F(MR, 22), fill=INK, anchor="mm")
    uw = d.textlength(sp["values"][2][0], font=tf); ux = cols[2] + cw / 2
    d.rounded_rectangle([ux - uw / 2, y + s(84), ux + uw / 2, y + s(90)], radius=s(3), fill=GOLD)
    opf = F(MM, 54)
    d.text((cols[0] + cw + gap / 2, y + s(50)), sp["ops"][0], font=opf, fill=GOLD, anchor="mm")
    d.text((cols[1] + cw + gap / 2, y + s(50)), sp["ops"][1], font=opf, fill=GOLD, anchor="mm")
    y += s(200)
    d.text((M, y), sp["takeaway"][0], font=F(MM, 44), fill=GREEN)
    d.text((M, y + s(60)), sp["takeaway"][1], font=F(MM, 44), fill=GREEN)
    y += s(150)
    d.rounded_rectangle([M, y, R, y + s(120)], radius=s(20), fill=GREEN_D)
    lf = F(MM, 40)
    d.text((M + s(32), y + s(60)), sp["strip_label"], font=lf, fill=GOLD, anchor="lm")
    tx2 = M + s(32) + d.textlength(sp["strip_label"], font=lf) + s(40)
    d.text((tx2, y + s(40)), sp["strip_text"][0], font=F(MR, 25), fill=CREAM, anchor="lm")
    d.text((tx2, y + s(82)), sp["strip_text"][1], font=F(MR, 25), fill=CREAM, anchor="lm")
    ry = s(1142); sf = F(MR, 21)
    d.text((M, ry), sp["source"], font=sf, fill=MUTED, anchor="lm")
    d.text((R, ry), sp["date"], font=sf, fill=(190, 135, 10), anchor="rm")
    fy = s(1190)
    d.rectangle([0, fy, W, H], fill=GREEN_D); d.rectangle([0, fy, W, fy + s(6)], fill=GOLD)
    d.text((M, fy + s(54)), "वाघ ॲग्रो प्रा. लि.", font=F(MM, 34), fill=GOLD, anchor="lm")
    d.text((M, fy + s(110)), "लवंग, सोलापूर • शेतापासून जागतिक बाजारपेठेपर्यंत", font=F(MR, 20), fill=FMUTED, anchor="lm")
    d.text((R, fy + s(48)), "संपर्क करा", font=F(MR, 20), fill=FMUTED, anchor="rm")
    d.text((R, fy + s(98)), "8390002226 / 7448041444", font=F(MM, 32), fill=CREAM, anchor="rm")
    return img.resize((1080, 1350), Image.LANCZOS)


if __name__ == "__main__":
    for path in sys.argv[1:]:
        sp = json.load(open(path, encoding="utf-8"))
        out = os.path.splitext(path)[0] + ".png"
        if sp["template"] == "script":
            # 26 Dec 2026: lets GitHub Actions run our approved repo renderers (carousel engine, story card)
            # when a session cannot push PNGs. "run": list of [script, args...]; "post": PNG copied to <spec>.png
            import subprocess, shutil
            for cmd in sp["run"]:
                subprocess.run([sys.executable] + cmd, check=True)
            shutil.copyfile(sp["post"], out)
            print("rendered", out)
            continue
        img = {"news": news, "fact": fact}[sp["template"]](sp)
        img.save(out, optimize=True)
        print("rendered", out)
