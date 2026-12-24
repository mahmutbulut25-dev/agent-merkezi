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
card("li-ambalajshop.png","ambalajshop",G,O,(246,243,236),"GHID PRACTIC · CASEROLE",
 ["Caserole de unică folosință:","ce material alegi?"],"După preparat și felul în care ajunge la client",
 [("PP negru cu capac transparent","500 sau 650 cc · 173 × 115 mm · 50 buc/set"),
  ("Meniu Termo PP negru","227 × 178 mm · 1, 2 sau 3 compartimente"),
  ("Termosudabile","Se sigilează cu folie · negre sau transparente"),
  ("Aluminiu","Coacere și mâncare la pachet · 320–1520 cc"),
  ("Kraft și trestie de zahăr","Kraft 750/1000 ml · trestie pentru burger și meniuri")],
 "Greșeala frecventă:","uiți capacul – la multe modele se vinde separat",("AmbalajShop.ro","Ambalaje pentru HoReCa în România"))
B=(16,74,140); EO=(240,128,24)
card("li-emmar.png","emmar",B,EO,(240,245,251),"SFAT DE ȘANTIER · INSTALAȚII",
 ["Robinet FF, MF sau FE:","ce înseamnă codul?"],"Verifică dimensiunea racordului și tipul de filet",
 [("FF","Filet interior la ambele capete"),
  ("MF","Filet exterior la un capăt, interior la celălalt"),
  ("FI-FE","Interior-exterior (ex. robinet mini 1/2\")"),
  ("FE / exterior-exterior","Ex. robinete colțar 1/2\", 1/2\" × 3/8\", 1/2\" × 3/4\"")],
 "La colțar 1/2\" × 3/8\":","prima dimensiune e intrarea, a doua ieșirea",("Emmar.ro","Instalații, feronerie, scule"))
N=(28,40,92); FO=(244,120,32)
card("li-ferroshop.png","ferroshop",N,FO,(253,244,236),"PETRECERI · ANIVERSĂRI",
 ["Ghirlande pentru aniversare:","ce tip alegi?"],"Pentru peretele din spatele mesei",
 [("Fanioane triunghiulare","3 m · fanioane 19 × 28 cm · pastel sau multicolore"),
  ("„LA MULTI ANI” pe sfoară","3–5 m · hexagoane, pahare, ceasuri, litere"),
  ("Hârtie tip fagure","3 m · flori, fundițe, unicorni, brioșe și stele"),
  ("Majorat 18","Ghirlanda „HAPPY” sau bannerul cu cifra 18")],
 "Sfat:","aceleași culori ca baloanele și coifurile",("FerroShop.ro","Cumpărături în culori"))
card("x-ambalajshop.png","ambalajshop",G,O,(246,243,236),"GRĂTAR ȘI APERITIVE",
 ["Bețe pentru frigărui:","ce lungime alegi?"],"Bambus sau lemn plat",
 [("Bambus","150 · 200 · 250 mm · 500 buc/pachet"),
  ("Plate, din lemn","24 cm · vârf ascuțit · 200 buc/set"),
  ("Scobitori","Ambalate individual în hârtie · 1000 buc/set")],
 "Sfat:","alege lungimea după frigăruie și tava de servire",("AmbalajShop.ro","Ambalaje pentru HoReCa în România"),H=1080)
