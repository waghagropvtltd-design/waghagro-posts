# 4 design options for the comparison slide (slide 2), same data as onion carousel
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import *
OUT = sys.argv[1]
ROWS = [  # label, india value, nl value, india text, nl text, india yr, nl yr
  ("कांदा उत्पादन (लाख टन)", 308, 17, "३०८", "१७", "२०२४-२५", "२०२०-२४ सरासरी"),
  ("निर्यात (लाख टन)", 17, 13.9, "१७", "१३.९", "२०२३-२४", "२०२५-२६ विक्रमी"),
  ("उत्पादनापैकी निर्यात", 6, 90, "६%", "९०%+", "२०२३-२४", "दरवर्षी"),
  ("हेक्टरी उत्पादन (टन)", 15.6, 46.6, "१५.६", "४६.६", "२०२४-२५", "२०२०-२४ सरासरी"),
]
SRC = "कृषी मंत्रालय (Agri Stats at a Glance २०२४-२५), PIB, Holland Onion Association, Eurostat"
LIGHT_G = (214, 232, 218); LIGHT_B = (214, 224, 240); LINE = (225, 220, 205)

def base(tag):
    sl = Slide("world", 2, 6)
    sl.kicker(tag).title([("आकडे स्वतःच बोलतात", "t")], size=56)
    return sl

def legend(sl):
    d = sl.d; y = sl.y
    for x, col, name in ((M, GREEN, "भारत"), (M + s(200), BLUE, "नेदरलँड्स")):
        d.rounded_rectangle([x, y + s(6), x + s(30), y + s(36)], radius=s(8), fill=col)
        d.text((x + s(44), y + s(21)), name, font=F(800, 30), fill=col, anchor="lm")
    sl.y += s(70)

# A: grouped horizontal bars
def opt_a():
    sl = base("पर्याय A: बार चार्ट"); legend(sl); d = sl.d
    lw = s(250)
    for lab, a, b, at, bt, ay, by_ in ROWS:
        d.text((M, sl.y), lab, font=F(800, 30), fill=sl.t["text"]); sl.y += s(50)
        mx = max(a, b); x0 = M; full = R - M - s(250)
        for v, t, yr, col in ((a, at, ay, GREEN), (b, bt, by_, BLUE)):
            w = max(s(14), int(full * v / mx))
            d.rounded_rectangle([x0, sl.y, x0 + w, sl.y + s(40)], radius=s(10), fill=col)
            d.text((x0 + w + s(16), sl.y + s(20)), t, font=F(800, 36), fill=col, anchor="lm")
            tw = d.textlength(t, font=F(800, 36))
            d.text((x0 + w + s(26) + tw, sl.y + s(22)), yr, font=F(400, 20), fill=sl.t["muted"], anchor="lm")
            sl.y += s(52)
        sl.y += s(26)
    sl.footer(SRC).save(f"{OUT}/opt-A-bar.png")

# B: butterfly / face-off bars from the centre
def opt_b():
    sl = base("पर्याय B: आमने-सामने चार्ट"); d = sl.d; mid = W // 2
    y = sl.y
    d.text((M, y), "भारत", font=F(800, 40), fill=GREEN)
    d.text((R, y), "नेदरलँड्स", font=F(800, 40), fill=BLUE, anchor="ra")
    sl.y += s(78)
    half = mid - M - s(10)
    for lab, a, b, at, bt, ay, by_ in ROWS:
        d.text((mid, sl.y), lab, font=F(700, 26), fill=sl.t["muted"], anchor="ma"); sl.y += s(42)
        mx = max(a, b); bh = s(66)
        wa = max(s(10), int(half * a / mx)); wb = max(s(10), int(half * b / mx))
        d.rounded_rectangle([M, sl.y, mid - s(6), sl.y + bh], radius=s(14), fill=LIGHT_G)
        d.rounded_rectangle([mid + s(6), sl.y, R, sl.y + bh], radius=s(14), fill=LIGHT_B)
        d.rounded_rectangle([mid - s(6) - wa, sl.y, mid - s(6), sl.y + bh], radius=s(14), fill=GREEN)
        d.rounded_rectangle([mid + s(6), sl.y, mid + s(6) + wb, sl.y + bh], radius=s(14), fill=BLUE)
        f = F(800, 36)
        # India label: inside bar if wide, else outside (left of bar)
        if wa > d.textlength(at, font=f) + s(40): d.text((mid - s(26), sl.y + bh / 2), at, font=f, fill=WHITE, anchor="rm")
        else: d.text((mid - s(6) - wa - s(14), sl.y + bh / 2), at, font=f, fill=GREEN, anchor="rm")
        if wb > d.textlength(bt, font=f) + s(40): d.text((mid + s(26), sl.y + bh / 2), bt, font=f, fill=WHITE, anchor="lm")
        else: d.text((mid + s(6) + wb + s(14), sl.y + bh / 2), bt, font=f, fill=BLUE, anchor="lm")
        sl.y += bh + s(8)
        d.text((M, sl.y), ay, font=F(400, 20), fill=sl.t["muted"]); d.text((R, sl.y), by_, font=F(400, 20), fill=sl.t["muted"], anchor="ra")
        sl.y += s(46)
    sl.footer(SRC).save(f"{OUT}/opt-B-faceoff.png")

# C: clean scoreboard table, no boxes, winner highlighted
def opt_c():
    sl = base("पर्याय C: स्कोअरबोर्ड"); d = sl.d
    c1 = M + s(470); c2 = R - s(150)
    d.text((c1, sl.y), "भारत", font=F(800, 34), fill=GREEN, anchor="ma")
    d.text((c2, sl.y), "नेदरलँड्स", font=F(800, 34), fill=BLUE, anchor="ma")
    sl.y += s(60); d.rectangle([M, sl.y, R, sl.y + s(4)], fill=DG); sl.y += s(4)
    for i, (lab, a, b, at, bt, ay, by_) in enumerate(ROWS):
        rh = s(158)
        if i % 2 == 0: d.rectangle([M, sl.y, R, sl.y + rh], fill=(245, 239, 222))
        cy = sl.y + rh / 2
        ls = wrap(d, lab, F(700, 28), s(300))
        ty = cy - len(ls) * s(19)
        for l in ls: d.text((M + s(20), ty), l, font=F(700, 28), fill=sl.t["text"]); ty += s(38)
        for x, v, t, yr, col, win in ((c1, a, at, ay, GREEN, a > b), (c2, b, bt, by_, BLUE, b > a)):
            if win: d.ellipse([x - s(84), cy - s(66), x + s(84), cy + s(52)], fill=(255, 236, 186))
            d.text((x, cy - s(10)), t, font=F(800, 50 if win else 42), fill=col, anchor="mm")
            d.text((x, cy + s(38)), yr, font=F(400, 19), fill=sl.t["muted"], anchor="mm")
        sl.y += rh; d.rectangle([M, sl.y, R, sl.y + s(2)], fill=LINE)
    sl.y += s(26)
    d.ellipse([M, sl.y + s(4), M + s(30), sl.y + s(30)], fill=(255, 236, 186))
    d.text((M + s(44), sl.y + s(17)), "पिवळं वर्तुळ = या आकड्यात आघाडी", font=F(400, 22), fill=sl.t["muted"], anchor="lm")
    sl.y += s(50)
    sl.footer(SRC).save(f"{OUT}/opt-C-scoreboard.png")

# D: "how many times" ratio infographic with mini bars
def opt_d():
    sl = base("पर्याय D: किती पट फरक"); d = sl.d
    items = [
      ("१८ पट", GREEN, "भारत जास्त कांदा पिकवतो", 308, 17, "३०८ लाख टन", "१७ लाख टन"),
      ("जवळपास तेवढीच", BLUE, "तरी निर्यात दोघांची", 17, 13.9, "१७ लाख टन", "१३.९ लाख टन"),
      ("१५ पट", BLUE, "नेदरलँड्स उत्पादनातला जास्त वाटा परदेशात विकतो", 6, 90, "६%", "९०%+"),
      ("३ पट", BLUE, "नेदरलँड्सचं हेक्टरी उत्पादन जास्त", 15.6, 46.6, "१५.६ टन", "४६.६ टन"),
    ]
    for big, col, txt, a, b, at, bt in items:
        bf = F(800, 52 if len(big) < 8 else 40)
        d.text((M, sl.y), big, font=bf, fill=col)
        tx = M + s(300)
        ls = wrap(d, txt, F(700, 27), R - tx)
        yy = sl.y + s(6)
        for l in ls: d.text((tx, yy), l, font=F(700, 27), fill=sl.t["text"]); yy += s(36)
        by = max(sl.y + s(74), yy + s(8)); mx = max(a, b); full = R - tx - s(170)
        for v, t, c in ((a, "भारत " + at, GREEN), (b, "नेदरलँड्स " + bt, BLUE)):
            w = max(s(8), int(full * v / mx))
            d.rounded_rectangle([tx, by, tx + w, by + s(22)], radius=s(11), fill=c)
            d.text((tx + w + s(12), by + s(11)), t, font=F(700, 20), fill=c, anchor="lm")
            by += s(32)
        sl.y = by + s(18); d.rectangle([M, sl.y, R, sl.y + s(2)], fill=LINE); sl.y += s(26)
    sl.footer(SRC).save(f"{OUT}/opt-D-ratio.png")

for f in (opt_a, opt_b, opt_c, opt_d): f()
