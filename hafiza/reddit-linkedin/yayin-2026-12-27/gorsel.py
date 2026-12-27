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
card("li-ambalajshop.png","ambalajshop",G,O,(246,243,236),"GHID PRACTIC · FAST-FOOD",
 ["Cutii pentru burger:","ce mărime alegi?"],"4 mărimi + cutie meniu · 100 buc/variantă",
 [("Mică","95 × 95 × 75 mm · Natur, Urban, Negru"),
  ("Medie","117 × 106 × 89 mm · Natur, Urban, Negru"),
  ("Mare","130 × 130 × 95 mm · Natur, Urban, Negru"),
  ("Mare h11","130 × 130 × 110 mm · Natur, Urban"),
  ("Cutie Meniu Burger","180 × 117 × 90 mm · Natur, Urban, Negru")],
 "Greșeala frecventă:","alegi cutia după chiflă și uiți de înălțime",("AmbalajShop.ro","Ambalaje pentru HoReCa în România"))
B=(16,74,140); EO=(240,128,24)
card("li-emmar.png","emmar",B,EO,(240,245,251),"SFAT DE ȘANTIER · INSTALAȚII",
 ["Vas de expansiune:","centrală sau hidrofor?"],"Alege după sistemul în care îl montezi",
 [("Încălzire, sistem închis","8 · 12 · 18 · 24 L · 6 bar · max. 110°C"),
  ("Dimensiuni (încălzire)","8 L: 30 cm × Ø 20 cm · 24 L: 45 cm × Ø 27 cm"),
  ("Hidrofor","24 · 36 · 50 L · membrană EPDM"),
  ("Hidrofor, orizontal","50 · 100 · 150 L"),
  ("Multifuncțional, cu suport","50 · 80 L · încălzire sau hidrofor")],
 "Sfat:","la înlocuire, notează volumul și presiunea vasului vechi",("Emmar.ro","Instalații, feronerie, scule"))
N=(28,40,92); FO=(244,120,32)
card("li-ferroshop.png","ferroshop",N,FO,(253,244,236),"PETRECERI · ANIVERSĂRI",
 ["Masa de petrecere:","față de masă și șervețele"],"Ce verifici înainte de comandă",
 [("Plastic, roșie sau albastră","137 × 183 cm · pachet 12 bucăți"),
  ("Albă cu dungi curcubeu","108 × 180 cm · pachet 12 bucăți"),
  ("Șervețele, set de 10","33 × 33 cm · 12 seturi = 120 de șervețele"),
  ("Șervețele, set de 20","2 straturi · 12 seturi = 240 de șervețele")],
 "Sfat:","măsoară masa și alege fața de masă puțin mai mare",("FerroShop.ro","Cumpărături în culori"))
card("x-ambalajshop.png","ambalajshop",G,O,(246,243,236),"FAST-FOOD · LIVRARE",
 ["Cutii pentru","cartofi prăjiți"],"Natur (kraft) sau Urban · 100 buc/variantă",
 [("Mică","59 × 49 × 95 mm"),
  ("Medie","64 × 66 × 116 mm"),
  ("Mare","64 × 92 × 140 mm"),
  ("Cu capac integrat","aprox. 550 cc · Natur sau Urban")],
 "Mai mare:","există și varianta X-Large",("AmbalajShop.ro","Ambalaje pentru HoReCa în România"),H=1240)
