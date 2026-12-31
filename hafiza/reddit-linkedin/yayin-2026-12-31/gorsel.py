from PIL import Image, ImageDraw, ImageFont
F="/usr/share/fonts/opentype/inter/"; S=2
def f(w,sz): return ImageFont.truetype(F+f"Inter-{w}.otf", sz*S)
REF="/home/claude/agent-merkezi/agents/sosyal-medya/referans/"
def card(out,brand,main,accent,soft,kicker,title,sub,rows,tipT,tip,footer_r,W=1080,H=1350):
    im=Image.new("RGB",(W*S,H*S),(255,255,255)); d=ImageDraw.Draw(im)
    def T(xy,t,ft,fill=(24,28,33),a="la"): d.text((xy[0]*S,xy[1]*S),t,font=ft,fill=fill,anchor=a)
    def R(b,fill=None,outline=None,w=1,r=0): d.rounded_rectangle([v*S for v in b],radius=r*S,fill=fill,outline=outline,width=w*S)
    logo=Image.open(REF+f"logo-{brand}-yedek.png").convert("RGBA"); lh=60*S
    logo=logo.resize((int(logo.width*lh/logo.height),lh),Image.LANCZOS)
    if logo.width>380*S: logo=logo.resize((380*S,int(logo.height*380*S/logo.width)),Image.LANCZOS)
    im.paste(logo,(64*S,56*S),logo)
    T((W-64,86),kicker,f("SemiBold",20),accent,"ra")
    y=170
    for line in title: T((64,y),line,f("ExtraBold",56)); y+=68
    T((64,y+10),sub,f("Medium",26),(96,104,114)); y+=70
    for i,(a,b) in enumerate(rows):
        h=118
        R((64,y,W-64,y+h),fill=soft if i%2==0 else (255,255,255),outline=(228,224,214),r=16)
        d.ellipse([(88)*S,(y+35)*S,(136)*S,(y+83)*S],fill=accent); T((112,y+59),str(i+1),f("Bold",24),(255,255,255),"mm")
        T((160,y+40),a,f("Bold",30),main,"lm")
        T((160,y+82),b,f("Regular",23),(60,66,74),"lm")
        y+=h+14
    R((64,y+8,W-64,y+8+110),fill=main,r=16)
    T((92,y+44),tipT,f("Bold",24),(255,255,255),"lm"); T((92,y+84),tip,f("Medium",23),(230,236,240),"lm")
    R((0,H-92,W,H),fill=main)
    T((64,H-46),footer_r[0],f("ExtraBold",30),(255,255,255),"lm"); T((W-64,H-46),footer_r[1],f("Medium",21),(225,232,238),"rm")
    im.resize((W,H),Image.LANCZOS).save(out)

G=(22,83,45); O=(240,138,28)

G=(22,83,45); O=(240,138,28)
card("li-ambalajshop.png","ambalajshop",G,O,(246,243,236),"GHID PRACTIC · FAST-FOOD",
 ["Cutii meniu cu 4 clapete:","ce capacitate alegi?"],"Carton kraft · dimensiuni în mm, bază → sus",
 [("750 cc · H 55","155 × 65 → 185 × 90 · 75 buc/set · lungă și îngustă"),
  ("780 cc · H 65","110 × 90 → 130 × 105 · 50 buc/set · cea mai mică bază"),
  ("1350 cc · H 65","150 × 120 → 170 × 140 · 50 buc/set"),
  ("1400 / 1950 cc · H 48 / H 65","aceeași bază 195 × 140 → 210 × 150 · 50 buc/set"),
  ("2600 cc · H 90","195 × 140 → 220 × 160 · 40 buc/set")],
 "Sfat:","alege întâi baza, apoi înălțimea",("AmbalajShop.ro","Ambalaje pentru HoReCa în România"))
B=(16,74,140); EO=(240,128,24)
card("li-emmar.png","emmar",B,EO,(240,245,251),"SFAT DE ȘANTIER · SANITARE",
 ["Robinet colțar:","ce ieșire îți trebuie?"],"Intrare 1/2\" · alegi ieșirea după racord",
 [("1/2\" × 3/8\"","lavoare, rezervoare WC, baterii sanitare"),
  ("1/2\"","ieșire tot de 1/2\""),
  ("1/2\" × 3/4\"","ieșire de 3/4\""),
  ("Combinat 1/2\" × 3/8\" × 3/4\"","două ieșiri, mânere separate: baterie + mașină")],
 "Atenție:","robinetul colțar tur/retur e pentru calorifer",("Emmar.ro","Instalații, feronerie, scule"))
N=(28,40,92); FO=(244,120,32)
card("li-ferroshop.png","ferroshop",N,FO,(253,244,236),"PETRECERI · ANIVERSĂRI",
 ["Baloane cu litere:","scrie numele sărbătoritului"],"Baloane din folie · litere de la A la Z",
 [("35 cm","argintii · aurii · roșii"),
  ("40 cm","argintii · aurii"),
  ("70 cm și 80 cm","70 cm aurii · 80 cm argintii sau aurii"),
  ("Set „LA MULTI ANI”, 40 cm","10 litere · roz sau bleu · 12 seturi = 120 buc")],
 "Exemplu:","pentru „ANA”: un pachet „A” + un pachet „N”",("FerroShop.ro","Cumpărături în culori"))
card("x-ambalajshop.png","ambalajshop",G,O,(246,243,236),"FAST-FOOD · LA PACHET",
 ["Cutii fish & chips","natur, cu capac"],"Exterior kraft · interior alb · 100 buc/set",
 [("Mic","110 × 95 × 60 mm"),
  ("Mediu","220 × 95 × 60 mm"),
  ("Mare","300 × 95 × 60 mm")],
 "Regula:","alege după lungimea porției",("AmbalajShop.ro","Ambalaje pentru HoReCa în România"),H=1110)
