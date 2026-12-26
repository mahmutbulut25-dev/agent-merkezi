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
card("li-ambalajshop.png","ambalajshop",G,O,(246,243,236),"GHID PRACTIC · CATERING",
 ["Platouri de unică folosință:","plastic negru sau aluminiu?"],"Mărimi și seturi din gama noastră",
 [("Oval negru, plastic","550 × 378 × 21,5 mm · 10 buc/set"),
  ("Capac pentru platoul negru","550 × 378 × 50,3 mm · se comandă separat"),
  ("Oval aluminiu 350","350 × 240 × 20 mm · 100 buc/set"),
  ("Oval aluminiu 450 / 550","450 × 280 × 20 · 550 × 360 × 25 mm · 50 buc/set")],
 "Greșeala frecventă:","comanzi platoul negru și uiți de capac",("AmbalajShop.ro","Ambalaje pentru HoReCa în România"))
B=(16,74,140); EO=(240,128,24)
card("li-emmar.png","emmar",B,EO,(240,245,251),"SFAT DE ȘANTIER · INSTALAȚII",
 ["Racord flexibil pentru apă:","ce filet și ce lungime?"],"Ce verifici înainte de comandă",
 [("Filet interior–interior","1/2 × 1/2 · 1/2 × 3/8 · 3/8 × 3/8"),
  ("Filet interior–exterior","1/2 × 1/2 · 30–80 cm"),
  ("Lungime","1/2 × 1/2 FI–FI: 30–200 cm · celelalte: 30–80 cm"),
  ("Material","Înveliș: EPDM + împletitură metalică · sau inox"),
  ("Baterie monocomandă","Racorduri dedicate · seturi 2 buc din inox")],
 "Sfat:","măsoară distanța – furtunul să nu fie întins sau îndoit strâns",("Emmar.ro","Instalații, feronerie, scule"))
N=(28,40,92); FO=(244,120,32)
card("li-ferroshop.png","ferroshop",N,FO,(253,244,236),"PETRECERI · ANIVERSĂRI",
 ["Coifuri de petrecere:","ce înălțime alegi?"],"Modele de la 15 la 34 cm",
 [("Teme pentru copii, 15–22 cm","Dinozauri · mașini · fluturi „La multi ani”"),
  ("Clasice, 18–28 cm","Buline și pompoane · „Happy Birthday” cu franjuri"),
  ("Cu efect, 33,5–34 cm","Metalizate · holografice · cu sclipici"),
  ("Majorat, 16 cm","Set negru „18 Happy Birthday”, cu auriu")],
 "Citește pachetul:","12 coifuri la bucată sau 12 seturi × 6 = 72 de coifuri",("FerroShop.ro","Cumpărături în culori"))
card("x-ambalajshop.png","ambalajshop",G,O,(246,243,236),"COFETĂRIE · PATISERIE",
 ["Dantele din hârtie","pentru tort și prăjituri"],"Rotunde sau dreptunghiulare",
 [("Rotunde, Ø 9–32 cm","9 mărimi · margine perforată"),
  ("Dreptunghiulare","15 × 21 până la 45 × 55 cm · 100 buc/set"),
  ("Pentru tăvi și platouri","Sau direct în cutie")],
 "Sfat:","alege dantela puțin mai mare decât baza prăjiturii",("AmbalajShop.ro","Ambalaje pentru HoReCa în România"),H=1100)
