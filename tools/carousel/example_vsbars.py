import sys; sys.path.insert(0,'/home/claude/waghagro-posts/tools/carousel')
from engine import *
sl = Slide("world", 2, 6)
sl.kicker("आमने-सामने").title([("आकडे स्वतःच बोलतात", "t")], size=56).gap(30)
sl.vsbars("भारत", "नेदरलँड्स", [
  ("कांदा उत्पादन (लाख टन)", 308, 17, "३०८", "१७", "२०२४-२५", "२०२०-२४ सरासरी"),
  ("निर्यात (लाख टन)", 17, 13.9, "१७", "१३.९", "२०२३-२४", "२०२५-२६ विक्रमी"),
  ("उत्पादनापैकी निर्यात", 6, 90, "६%", "९०%+", "२०२३-२४", "दरवर्षी"),
  ("हेक्टरी उत्पादन (टन)", 15.6, 46.6, "१५.६", "४६.६", "२०२४-२५", "२०२०-२४ सरासरी")])
sl.footer("कृषी मंत्रालय (Agri Stats at a Glance २०२४-२५), PIB, Holland Onion Association, Eurostat").save("/tmp/vsopt/opt-A2-bar.png")
