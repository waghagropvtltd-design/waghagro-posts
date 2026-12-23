"""Wagh Agro carousel engine: 4 themes, one flow layout.
Themes: news (बातमीमागची बातमी), world (जग विरुद्ध आपण), history (इतिहासाच्या पानातून), guide (शेतकरी मार्गदर्शक)."""
import os, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
S = 2; W, H = 1080 * S, 1350 * S
def s(v): return int(v * S)
_fc = {}
def F(w, z):
    k = (w, z)
    if k not in _fc: _fc[k] = ImageFont.truetype(f"{HERE}/Mukta-{w}.ttf", s(z), layout_engine=ImageFont.Layout.RAQM)
    return _fc[k]
DIG = str.maketrans('0123456789', '०१२३४५६७८९')
def mr(x): return str(x).translate(DIG)
LOGO = Image.open(f"{HERE}/logo.png").convert("RGBA")

GOLD = (244, 183, 49); DG = (14, 59, 46); DG2 = (11, 46, 34); GREEN = (18, 85, 43); LIME = (124, 184, 62)
CREAM = (251, 246, 232); INK = (30, 50, 38); WHITE = (255, 255, 255); BLUE = (28, 78, 140)
THEMES = {
  "news":    dict(bg=DG, text=WHITE, sub=(198, 216, 205), accent=GOLD, card=(24, 82, 58), cardtext=WHITE, pill=(13, 148, 136), muted=(150, 182, 165), name="बातमीमागची बातमी"),
  "world":   dict(bg=CREAM, text=INK, sub=(70, 88, 78), accent=(201, 140, 20), card=WHITE, cardtext=INK, pill=BLUE, muted=(120, 130, 122), name="जग विरुद्ध आपण"),
  "history": dict(bg=(244, 234, 210), text=(52, 40, 22), sub=(96, 78, 52), accent=(176, 118, 24), card=(251, 244, 226), cardtext=(52, 40, 22), pill=(122, 72, 30), muted=(130, 110, 80), name="इतिहासाच्या पानातून"),
  "guide":   dict(bg=WHITE, text=INK, sub=(70, 88, 78), accent=GREEN, card=(238, 246, 230), cardtext=INK, pill=GREEN, muted=(120, 130, 122), name="शेतकरी मार्गदर्शक"),
}
M = s(72); R = W - M; FOOT = s(1238)
K = 1.16  # body text scale for phone readability
def k(v): return int(round(v * K))

def wrap(d, text, font, maxw):
    out = []
    for para in text.split("\n"):
        line = ""
        for w in para.split(" "):
            t = (line + " " + w).strip()
            if d.textlength(t, font=font) <= maxw or not line: line = t
            else: out.append(line); line = w
        out.append(line)
    return out

def logo_badge(img, x, y, h=150):
    bw = int(h * 0.86)
    b = Image.new("RGBA", (bw, h), (0, 0, 0, 0))
    ImageDraw.Draw(b).rounded_rectangle([0, 0, bw - 1, h - 1], radius=s(16), fill=CREAM + (255,), outline=GOLD + (255,), width=s(2))
    lh = h - s(20); lw = int(LOGO.width * lh / LOGO.height)
    b.alpha_composite(LOGO.resize((lw, lh), Image.LANCZOS), ((bw - lw) // 2, s(10)))
    img.paste(b, (x - bw, y), b)

class Slide:
    def __init__(self, theme, idx, n):
        self.t = T = THEMES[theme]; self.theme = theme; self.idx = idx; self.n = n
        self.img = Image.new("RGB", (W, H), T["bg"]); self.d = ImageDraw.Draw(self.img)
        self.decor(); self.header(); self.y = s(250)

    # ---------- per-theme decoration ----------
    def decor(self):
        d, T = self.d, self.t
        if self.theme == "news":
            d.rectangle([0, 0, W, s(12)], fill=GOLD)
            g = Image.new("L", (W, H), 0); gd = ImageDraw.Draw(g)
            for i in range(9): gd.ellipse([W - s(420) + i * s(8), s(860) + i * s(8), W + s(260) - i * s(8), s(1540) - i * s(8)], outline=40, width=s(2))
            self.img.paste((30, 84, 62), (0, 0), g)
        elif self.theme == "world":
            d.rectangle([0, 0, W // 2, s(14)], fill=GREEN); d.rectangle([W // 2, 0, W, s(14)], fill=BLUE)
            for gx in range(0, W, s(54)):
                for gy in range(s(40), FOOT, s(54)): d.ellipse([gx, gy, gx + s(3), gy + s(3)], fill=(236, 228, 206))
        elif self.theme == "history":
            rnd = random.Random(7); px = self.img.load()
            noise = Image.effect_noise((W // 4, H // 4), 18).resize((W, H)).filter(ImageFilter.GaussianBlur(s(2)))
            self.img = Image.blend(self.img, Image.merge("RGB", [noise.point(lambda v: v * 0.12 + 222)] * 3).point(lambda v: v), 0.0)
            ov = Image.new("RGB", (W, H), (226, 206, 168)); mask = Image.new("L", (W, H), 0); md = ImageDraw.Draw(mask)
            for i in range(60): md.rectangle([i * s(2), i * s(2), W - i * s(2), H - i * s(2)], outline=150 - i * 2)
            self.img.paste(ov, (0, 0), mask.filter(ImageFilter.GaussianBlur(s(30))))
            self.d = d = ImageDraw.Draw(self.img)
            d.rectangle([s(28), s(28), W - s(28), H - s(28)], outline=(196, 160, 100), width=s(2))
            d.rectangle([s(38), s(38), W - s(38), H - s(38)], outline=(214, 186, 132), width=s(1))
        elif self.theme == "guide":
            d.rectangle([0, 0, W, s(214)], fill=(232, 244, 222)); d.rectangle([0, s(214), W, s(220)], fill=LIME)
            # save ribbon
            d.polygon([(W - s(300), 0), (W - s(232), 0), (W - s(232), s(84)), (W - s(266), s(66)), (W - s(300), s(84))], fill=GOLD)
            d.text((W - s(266), s(32)), "SAVE", font=F(800, 18), fill=DG, anchor="mm")

    def header(self):
        d, T = self.d, self.t
        top = s(60)
        nm = T["name"]; pf = F(700, 24); pw = d.textlength(nm, font=pf)
        d.rounded_rectangle([M, top, M + pw + s(56), top + s(54)], radius=s(27), fill=T["pill"])
        d.text((M + s(28), top + s(27)), nm, font=pf, fill=WHITE, anchor="lm")
        cnt = f"{mr(self.idx)} / {mr(self.n)}"; cf = F(700, 22); cw = d.textlength(cnt, font=cf) + s(36)
        cx = M + pw + s(56) + s(14)
        d.rounded_rectangle([cx, top, cx + cw, top + s(54)], radius=s(27), outline=T["accent"], width=s(2))
        d.text((cx + cw / 2, top + s(27)), cnt, font=cf, fill=T["accent"], anchor="mm")
        d.text((M, top + s(80)), "शेतकरी न्यूज • @waghagro", font=F(400, 20), fill=T["muted"])
        logo_badge(self.img, R if self.theme != "guide" else R - s(250), s(44), s(150))
        self.d = ImageDraw.Draw(self.img)

    def footer(self, sources=None):
        d, T = self.d, self.t
        if sources:
            sf = F(400, 18); lines = wrap(d, "स्रोत: " + sources, sf, R - M)
            y = FOOT - s(22) - len(lines) * s(26)
            for ln in lines: d.text((M, y), ln, font=sf, fill=T["muted"]); y += s(26)
            if self.y > FOOT - s(30) - len(lines) * s(26): print(f"OVERLAP sources {self.theme} slide {self.idx} y={self.y/S:.0f}", file=sys.stderr)
        if self.y > FOOT - s(10): print(f"OVERFLOW slide {self.theme} {self.idx}: {self.y/S:.0f}", file=sys.stderr)
        d.rectangle([0, FOOT, W, H], fill=DG2); d.rectangle([0, FOOT, W, FOOT + s(5)], fill=GOLD)
        d.text((M, FOOT + s(56)), "वाघ ॲग्रो प्रा. लि.", font=F(700, 28), fill=GOLD, anchor="lm")
        d.text((R, FOOT + s(56)), "संपर्क करा: 8390002226 / 7448041444", font=F(700, 24), fill=WHITE, anchor="rm")
        # progress dots
        gap = s(24); x0 = W / 2 - gap * (self.n - 1) / 2; dy = FOOT - s(0) - s(0)
        return self

    # ---------- flow elements ----------
    def gap(self, v): self.y += s(v); return self
    def kicker(self, text):
        self.d.text((M, self.y), text, font=F(700, 28), fill=self.t["accent"]); self.y += s(50); return self
    def title(self, lines, size=64, lh=1.18):
        f = F(800, size)
        for t, c in lines:
            col = {"a": self.t["accent"], "t": self.t["text"]}.get(c, c)
            if self.d.textlength(t, font=f) > R - M: print(f"WIDE title {self.theme} {self.idx}: {t}", file=sys.stderr)
            self.d.text((M, self.y), t, font=f, fill=col); self.y += int(s(size) * lh)
        self.y += s(14); return self
    def para(self, text, size=30, color=None, bold=False, maxw=None, x=None):
        size = k(size); f = F(700 if bold else 400, size); x = x or M
        for ln in wrap(self.d, text, f, maxw or (R - x)):
            self.d.text((x, self.y), ln, font=f, fill=color or self.t["sub"]); self.y += int(s(size) * 1.45)
        self.y += s(10); return self
    def rule(self):
        self.d.rectangle([M, self.y, M + s(130), self.y + s(6)], fill=self.t["accent"]); self.y += s(34); return self
    def stat(self, big, label, sub=None, color=None):
        d, T = self.d, self.t; h = s(170) if not sub else s(196)
        bf = F(800, 76); bx = M + s(40) + d.textlength(big, font=bf) + s(34)
        lf = F(700, k(28)); ls = wrap(d, label, lf, R - bx - s(30))
        sub_l = wrap(d, sub, F(400, k(22)), R - bx - s(30)) if sub else []
        tot = len(ls) * s(k(40)) + len(sub_l) * s(k(32)); h = max(h, tot + s(44)); yy = self.y + (h - tot) / 2
        d.rounded_rectangle([M, self.y, R, self.y + h], radius=s(22), fill=T["card"])
        d.rounded_rectangle([M, self.y, M + s(10), self.y + h], radius=s(5), fill=color or T["accent"])
        d.text((M + s(40), self.y + h / 2), big, font=bf, fill=color or T["accent"], anchor="lm")
        for l in ls: d.text((bx, yy), l, font=lf, fill=T["cardtext"]); yy += s(k(40))
        for l in sub_l: d.text((bx, yy), l, font=F(400, k(22)), fill=T["muted"]); yy += s(k(32))
        self.y += h + s(22); return self
    def bars(self, rows, unit="", maxv=None, colors=None):
        d, T = self.d, self.t; maxv = maxv or max(v for _, v, _ in rows)
        for i, (lab, v, txt) in enumerate(rows):
            col = (colors or [T["accent"]])[i % len(colors or [1])]
            d.text((M, self.y), lab, font=F(700, 28), fill=T["text"])
            d.text((R, self.y), txt, font=F(800, 28), fill=col, anchor="ra")
            by = self.y + s(48); d.rounded_rectangle([M, by, R, by + s(30)], radius=s(15), fill=T["card"] if self.theme != "guide" else (226, 236, 220))
            d.rounded_rectangle([M, by, M + max(s(30), int((R - M) * v / maxv)), by + s(30)], radius=s(15), fill=col)
            self.y = by + s(62)
        self.y += s(8); return self
    def vsbars(self, left, right, rows):
        """Approved slide-2 comparison (23 Dec 2026): per metric two horizontal bars, country name before each bar.
        rows: (label, left_num, right_num, left_text, right_text, left_year, right_year). left = India (green), right = other (blue)"""
        d, T = self.d, self.t; nf = F(800, 28); lw = int(max(d.textlength(left, font=nf), d.textlength(right, font=nf))) + s(22)
        TRACK = {GREEN: (226, 236, 226), BLUE: (224, 231, 242)}
        for i, (lab, a, b, at, bt, ay, by_) in enumerate(rows):
            d.rounded_rectangle([M, self.y + s(8), M + s(8), self.y + s(36)], radius=s(4), fill=GOLD)
            d.text((M + s(22), self.y), lab, font=F(800, 30), fill=T["text"]); self.y += s(50)
            mx = max(a, b); x0 = M + lw; full = R - x0 - s(255); bh = s(42)
            for name, v, t, yr, col in ((left, a, at, ay, GREEN), (right, b, bt, by_, BLUE)):
                d.text((M, self.y + bh / 2), name, font=nf, fill=col, anchor="lm")
                d.rounded_rectangle([x0, self.y, x0 + full, self.y + bh], radius=bh // 2, fill=TRACK[col])
                w = max(bh, int(full * v / mx))
                d.rounded_rectangle([x0, self.y, x0 + w, self.y + bh], radius=bh // 2, fill=col)
                vf = F(800, 34); tx = x0 + full + s(16)
                d.text((tx, self.y + bh / 2 - s(1)), t, font=vf, fill=col, anchor="lm")
                d.text((tx + d.textlength(t, font=vf) + s(8), self.y + bh / 2 + s(1)), yr, font=F(400, 17), fill=T["muted"], anchor="lm")
                self.y += bh + s(14)
            self.y += s(14)
            if i < len(rows) - 1:
                d.rectangle([M, self.y, R, self.y + s(2)], fill=(230, 224, 206)); self.y += s(22)
        return self
    def vs(self, left, right, rows):
        """rows: (label, left_value, right_value). left = India (green), right = other (blue)"""
        d, T = self.d, self.t; mid = W // 2; cw = (R - M - s(20)) // 2
        hy = self.y
        d.rounded_rectangle([M, hy, M + cw, hy + s(64)], radius=s(16), fill=GREEN)
        d.rounded_rectangle([R - cw, hy, R, hy + s(64)], radius=s(16), fill=BLUE)
        d.text((M + cw / 2, hy + s(32)), left, font=F(800, 30), fill=WHITE, anchor="mm")
        d.text((R - cw / 2, hy + s(32)), right, font=F(800, 30), fill=WHITE, anchor="mm")
        self.y = hy + s(84)
        for lab, a, b in rows:
            d.text((mid, self.y), lab, font=F(700, 27), fill=T["muted"], anchor="ma"); self.y += s(40)
            h = s(108)
            d.rounded_rectangle([M, self.y, M + cw, self.y + h], radius=s(18), fill=WHITE, outline=(214, 226, 214), width=s(2))
            d.rounded_rectangle([R - cw, self.y, R, self.y + h], radius=s(18), fill=WHITE, outline=(206, 216, 232), width=s(2))
            for (x0, val, col) in ((M, a, GREEN), (R - cw, b, BLUE)):
                big, small = (val.split("|") + [""])[:2]
                d.text((x0 + cw / 2, self.y + (s(40) if small else h / 2)), big, font=F(800, 40), fill=col, anchor="mm")
                if small: d.text((x0 + cw / 2, self.y + s(80)), small, font=F(400, 24), fill=T["muted"], anchor="mm")
            self.y += h + s(18)
        return self
    def points(self, items, size=28, mark="•"):
        d, T = self.d, self.t; size = k(size); f = F(400, size); fb = F(700, size)
        for it in items:
            head, _, rest = it.partition("::")
            x = M + s(44)
            d.ellipse([M + s(6), self.y + s(14), M + s(24), self.y + s(32)], fill=T["accent"])
            if rest:
                d.text((x, self.y), head, font=fb, fill=T["text"]); self.y += int(s(size) * 1.4)
                for ln in wrap(d, rest.strip(), f, R - x):
                    d.text((x, self.y), ln, font=f, fill=T["sub"]); self.y += int(s(size) * 1.42)
            else:
                for ln in wrap(d, head, f, R - x):
                    d.text((x, self.y), ln, font=f, fill=T["sub"]); self.y += int(s(size) * 1.42)
            self.y += s(16)
        return self
    def note(self, text, size=28, label=None):
        d, T = self.d, self.t; size = k(size); f = F(700, size)
        lines = wrap(d, text, f, R - M - s(80)); h = len(lines) * int(s(size) * 1.45) + s(48) + (s(40) if label else 0)
        fill = GOLD if self.theme != "news" else (244, 183, 49)
        d.rounded_rectangle([M, self.y, R, self.y + h], radius=s(20), fill=fill)
        yy = self.y + s(24)
        if label: d.text((M + s(40), yy), label, font=F(800, 24), fill=DG); yy += s(40)
        for ln in lines: d.text((M + s(40), yy), ln, font=f, fill=DG); yy += int(s(size) * 1.45)
        self.y += h + s(22); return self
    def timeline(self, items):
        """items: (year, head, text). Gold vertical line with nodes."""
        d, T = self.d, self.t; lx = M + s(18); x = M + s(70)
        y0 = self.y
        for yr, head, text in items:
            d.ellipse([lx - s(16), self.y + s(4), lx + s(16), self.y + s(36)], fill=T["accent"], outline=T["bg"], width=s(4))
            d.text((x, self.y - s(6)), yr, font=F(800, 40), fill=T["accent"]); self.y += s(56)
            d.text((x, self.y), head, font=F(700, k(30)), fill=T["text"]); self.y += s(k(46))
            for ln in wrap(d, text, F(400, k(26)), R - x):
                d.text((x, self.y), ln, font=F(400, k(26)), fill=T["sub"]); self.y += s(k(37))
            self.y += s(26)
        d.rectangle([lx - s(2), y0 + s(36), lx + s(2), self.y - s(30)], fill=T["accent"])
        # redraw nodes over the line
        return self
    def steps(self, items, start=1):
        d, T = self.d, self.t
        for i, (head, text) in enumerate(items):
            f = F(400, k(26)); x = M + s(110)
            lines = wrap(d, text, f, R - x - s(30))
            h = s(k(64)) + len(lines) * s(k(37)) + s(20)
            d.rounded_rectangle([M, self.y, R, self.y + h], radius=s(20), fill=T["card"])
            d.ellipse([M + s(24), self.y + s(24), M + s(86), self.y + s(86)], fill=GREEN)
            d.text((M + s(55), self.y + s(55)), mr(start + i), font=F(800, 32), fill=WHITE, anchor="mm")
            d.text((x, self.y + s(18)), head, font=F(800, k(30)), fill=DG)
            yy = self.y + s(k(64))
            for ln in lines: d.text((x, yy), ln, font=f, fill=T["sub"]); yy += s(k(37))
            self.y += h + s(18)
        return self
    def swipe(self, text="पुढे सरका"):
        d, T = self.d, self.t; y = FOOT - s(70); f = F(800, 30)
        w = d.textlength(text, font=f); ax = R
        d.text((ax - s(70), y), text, font=f, fill=T["accent"], anchor="rm")
        d.rounded_rectangle([ax - s(56), y - s(3), ax - s(12), y + s(3)], radius=s(2), fill=T["accent"])
        d.polygon([(ax - s(14), y - s(15)), (ax + s(6), y), (ax - s(14), y + s(15))], fill=T["accent"])
        return self
    def save(self, path):
        self.img.resize((W // S, H // S), Image.LANCZOS).save(path, quality=95)

def end_slide(theme, idx, n, recap, sources, question):
    sl = Slide(theme, idx, n)
    sl.title([("थोडक्यात", "a")], size=60).points(recap, size=28)
    sl.gap(6).note(question, size=27, label="तुमचं मत?")
    T = sl.t; d = sl.d; y = sl.y + s(6)
    for i, (ic, t) in enumerate([("🔖", "Save करा"), ("↗", "ग्रुपमध्ये शेअर करा"), ("+", "@waghagro फॉलो करा")]):
        pass
    col = GOLD if theme == "news" else (GREEN if theme != "history" else T["accent"])
    bw = (R - M - s(40)) // 3
    for i, (a, b) in enumerate([("Save करा", "नंतर वाचायला"), ("शेअर करा", "शेतकरी ग्रुपमध्ये"), ("फॉलो करा", "@waghagro")]):
        x0 = M + i * (bw + s(20))
        d.rounded_rectangle([x0, y, x0 + bw, y + s(130)], radius=s(22), outline=col, width=s(3))
        d.text((x0 + bw / 2, y + s(48)), a, font=F(800, 32), fill=col, anchor="mm")
        d.text((x0 + bw / 2, y + s(92)), b, font=F(400, 22), fill=T["muted"], anchor="mm")
    sl.y = y + s(150)
    return sl.footer(sources)
