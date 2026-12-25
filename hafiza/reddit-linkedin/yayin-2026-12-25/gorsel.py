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
card("li-ambalajshop.png","ambalajshop",G,O,(246,243,236),"GHID PRACTIC · COFETĂRIE",
 ["Tăvițe din carton pentru","prăjituri și torturi"],"Alege mărimea și finisajul potrivit",
 [("Dreptunghiulare T2–T12","De la 11 × 14,6 cm la 25 × 35 cm · 100 buc/set"),
  ("Alb, auriu sau cu dungi","Albe până la T11 · aurii și cu dungi până la T12"),
  ("Tăvi mari, aurii","11 dimensiuni · de la 13,7 × 19,5 la 38 × 54 cm"),
  ("Rotunde pentru tort","Ø 20–32 cm · albe, aurii sau cu dungi"),
  ("Ecler și triunghi","13 × 4,5 cm · 15 × 12 × 1,5 cm · 200 buc/set")],
 "Greșeala frecventă:","uiți de cutie – tăvița trebuie să intre fără să se îndoaie",("AmbalajShop.ro","Ambalaje pentru HoReCa în România"))
B=(16,74,140); EO=(240,128,24)
card("li-emmar.png","emmar",B,EO,(240,245,251),"SFAT DE ȘANTIER · INSTALAȚII",
 ["Bandă teflon, șnur","sau cânepă?"],"Cu ce etanșezi filetele",
 [("Bandă teflon pentru apă","12 · 16 · 18 mm lățime · 10–20 m"),
  ("Bandă teflon pentru gaz","12 mm × 10/12 m · 19 mm × 15 m"),
  ("Șnur apă/gaz","50 m sau 160 m · direct pe filet"),
  ("Câlți + pastă","Câlți 250 g · pastă pentru cânepă 460 g")],
 "Sfat:","înfășoară banda în sensul în care se înșurubează piesa",("Emmar.ro","Instalații, feronerie, scule"))
N=(28,40,92); FO=(244,120,32)
card("li-ferroshop.png","ferroshop",N,FO,(253,244,236),"PETRECERI · ANIVERSĂRI",
 ["Topper pentru tort:","cum îl alegi?"],"După vârstă, temă și mărimea tortului",
 [("Pentru copii","Planete și rachetă · curcubeu și castel · dinozaur"),
  ("Auriu, clasic","„Happy Birthday” cu fundiță sau cu sclipici"),
  ("Majorat","„18 ani”, auriu cu sclipici · 21 cm"),
  ("Mic și elegant","Coroană din acril cu strasuri · 10 cm")],
 "Sfat:","tort mic: 10–15 cm · tort mare: 20–23 cm",("FerroShop.ro","Cumpărături în culori"))
card("x-ambalajshop.png","ambalajshop",G,O,(246,243,236),"EVENIMENTE ȘI CATERING",
 ["Pahare din plastic:","ce mărime alegi?"],"Transparente, albe sau din PP",
 [("200 cc","Transparente sau albe · 100 buc/set"),
  ("250 · 300 · 400 ml","Transparente · 50 buc/set"),
  ("Bere, 300 / 450 cc","PP mat, cu gradații · 20 buc/set"),
  ("Șampanie, 120 ml","Cu picior · 50 buc/set")],
 "Sfat:","comandă în funcție de băutura servită",("AmbalajShop.ro","Ambalaje pentru HoReCa în România"),H=1200)
