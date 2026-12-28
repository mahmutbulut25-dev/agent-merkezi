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
card("li-ambalajshop.png","ambalajshop",G,O,(246,243,236),"GHID PRACTIC · SUPĂ LA PACHET",
 ["Boluri pentru supă:","capac inclus sau separat?"],"Verifică înainte de comandă",
 [("Carton, cu capac inclus","14 oz color · 16 oz color, negru, kraft · 25 buc"),
  ("Carton kraft natur + capac kraft","16 oz · 26 oz · 25 buc/set"),
  ("PP negru · 450 buc/bax","360 · 460 · 560 · 680 ml · capac separat la 560/680"),
  ("PP negru sigilabil","560 ml · 50 buc/set · capac separat"),
  ("Trestie de zahăr","500 · 600 · 850 ml · capac separat la 500 ml")],
 "Sfat:","comandă capacele odată cu bolurile",("AmbalajShop.ro","Ambalaje pentru HoReCa în România"))
B=(16,74,140); EO=(240,128,24)
card("li-emmar.png","emmar",B,EO,(240,245,251),"SFAT DE ȘANTIER · ÎNCĂLZIRE",
 ["Aerisitor manual","sau automat?"],"Calorifer cald jos și rece sus? Scoate aerul.",
 [("Aerisitor manual 1/2\"","se deschide cu cheia pentru aerisitor"),
  ("Aerisitor automat 3/8\" sau 1/2\"","elimină aerul fără intervenție manuală"),
  ("Automat 1/2\", finisaj bronz","alamă · oring EPDM · 5–120°C · max. 10 bar"),
  ("Automat colțar 1/2\"","variantă în unghi, filet exterior"),
  ("Atenție la filet","3/8\" și 1/2\" nu se înlocuiesc unul cu altul")],
 "Sfat:","ține o lavetă sub aerisitor, apoi verifică presiunea",("Emmar.ro","Instalații, feronerie, scule"))
N=(28,40,92); FO=(244,120,32)
card("li-ferroshop.png","ferroshop",N,FO,(253,244,236),"PETRECERI · ANIVERSĂRI",
 ["Baloane din latex:","ce mărime alegi?"],"Un pachet conține 12 seturi",
 [("12 cm","mici, pentru aranjamente · seturi de 20 sau 50"),
  ("25–30 cm","clasice · seturi de 10, 20, 25, 30 sau 50"),
  ("Cu coadă pentru legare","28 cm, set de 20 · 15 cm, set de 50"),
  ("Jumbo 90 cm","pachet de 12 bucăți, ambalate individual")],
 "Exemplu:","set de 50 × 12 seturi = 600 de baloane",("FerroShop.ro","Cumpărături în culori"))
card("x-ambalajshop.png","ambalajshop",G,O,(246,243,236),"CAFENEA · LA PACHET",
 ["Capac pentru","paharul de cafea"],"Băuturi calde · alb sau negru · 100 buc",
 [("4 oz","Ø 40 mm"),
  ("7,5 oz","Ø 70 mm"),
  ("8 oz","Ø 80 mm"),
  ("14–16 oz","Ø 90 mm")],
 "Regula:","capacul se alege după diametrul paharului",("AmbalajShop.ro","Ambalaje pentru HoReCa în România"),H=1240)
