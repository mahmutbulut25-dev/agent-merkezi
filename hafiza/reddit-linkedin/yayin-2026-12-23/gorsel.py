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
card("li-ambalajshop.png","ambalajshop",G,O,(246,243,236),"GHID PRACTIC · PUNGI DIN HÂRTIE",
 ["Pungi din hârtie:","ce tip pentru ce produs?"],"Alege punga după ce vinzi",
 [("Comenzi la pachet","Kraft natur cu mâner plat · 250 buc/set"),
  ("Pâine, baghete, patiserie","Kraft cu fereastră pe față · 8 dimensiuni"),
  ("Vânzare la tejghea","Kraft natur (5 dimensiuni) sau hârtie albită (4)"),
  ("Covrigi și lipie","Pungi dedicate: covrigi mici/mari, lipie 25×8×36 cm"),
  ("Rotisor și grill","Pungi Grill din hârtie albă · 3 dimensiuni")],
 "Greșeala frecventă:","unele seturi sunt la bucată, altele la greutate (kg)",("AmbalajShop.ro","Ambalaje pentru HoReCa în România"))
B=(16,74,140); EO=(240,128,24)
card("li-emmar.png","emmar",B,EO,(240,245,251),"SFAT DE ȘANTIER · INSTALAȚII",
 ["Filtre de apă:","pe care îl alegi?"],"Pentru centrală, boiler și mașina de spălat",
 [("Filtru magnetic","Ajută la prevenirea crustelor calcaroase · max. 8 bar"),
  ("Anticalcar cu polifosfați","La mașina de spălat: paharul se reumple cu granule"),
  ("Cu autocurățare","Sită inox 100 microni: sedimente, rugină, impurități"),
  ("Filtru 10\" cu cartuș","Bumbac 25 microni sau sită 50 microni"),
  ("Antimagnetită 3/4\"","Pe returul centralei, reține impuritățile din conducte")],
 "Înainte de comandă:","alege după problemă și verifică dimensiunea racordului",("Emmar.ro","Instalații, feronerie, scule"))
N=(28,40,92); FO=(244,120,32)
card("li-ferroshop.png","ferroshop",N,FO,(253,244,236),"PETRECERI · ANIVERSĂRI",
 ["Lumânări pentru tort:","ce variantă alegi?"],"După vârstă și stilul petrecerii",
 [("Cifre","6 cm aurii/argintii, 7,2 cm albe, 9 cm în degrade"),
  ("Plăcuțe „LA MULTI ANI”","O lumânare cu mesaj: unicorn, rachetă, neagră cu auriu"),
  ("Litere „LA MULTI ANI”","Set de 10 lumânări pe bețișoare, în degrade"),
  ("Seturi cu suporturi","Spiralate 6 cm, colorate 14 cm, lungi pastel 19 cm")],
 "Exemplu – 30 de ani:","un pachet cu „3” și un pachet cu „0”",("FerroShop.ro","Cumpărături în culori"))
card("x-ambalajshop.png","ambalajshop",G,O,(246,243,236),"SUPĂ LA PACHET",
 ["Boluri pentru supă:","ce mărime alegi?"],"PP negru sau carton kraft cu capac",
 [("PP negru","360 · 460 · 560 · 680 ml"),
  ("Capacul","Pentru 560 și 680 ml se comandă separat"),
  ("Carton kraft","Cu capac din carton · 16 sau 26 oz")],
 "Sfat:","comandă bolul și capacul din aceeași gamă",("AmbalajShop.ro","Ambalaje pentru HoReCa în România"),H=1080)
