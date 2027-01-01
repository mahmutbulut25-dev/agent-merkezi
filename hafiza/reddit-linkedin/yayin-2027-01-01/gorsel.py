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
def cover(out,W=1600,H=900):
    im=Image.new("RGB",(W*S,H*S),(255,255,255)); d=ImageDraw.Draw(im)
    def T(xy,t,ft,fill=(24,28,33),a="la"): d.text((xy[0]*S,xy[1]*S),t,font=ft,fill=fill,anchor=a)
    def R(b,fill=None,outline=None,w=1,r=0): d.rounded_rectangle([v*S for v in b],radius=r*S,fill=fill,outline=outline,width=w*S)
    logo=Image.open(REF+"logo-ambalajshop-yedek.png").convert("RGBA"); lh=56*S
    logo=logo.resize((int(logo.width*lh/logo.height),lh),Image.LANCZOS)
    if logo.width>360*S: logo=logo.resize((360*S,int(logo.height*360*S/logo.width)),Image.LANCZOS)
    im.paste(logo,(64*S,48*S),logo)
    T((W-64,78),"GHID PRACTIC · CATERING ȘI LA PACHET",f("SemiBold",20),O,"ra")
    T((64,150),"Caserole din aluminiu:",f("ExtraBold",54)); T((64,216),"ce capac se potrivește?",f("ExtraBold",54))
    T((64,296),"Alege capacul după modelul caserolei · seturi de 100 buc",f("Medium",25),(96,104,114))
    rows=[("202G rotundă · Ø 138","capac Ø 134"),("227G / 127L · 148 × 123","capac 140 × 115"),("100L · 205 × 115","capac 205 × 115"),
          ("187L · 219 × 127","capac 219 × 127"),("711 · 210 × 143","capac 202 × 133"),("784 / 107L · 218 × 155","capac 210 × 150"),
          ("729 / 129L · 225 × 173","capac 218 × 170"),("680 / 325L (2 comp.) · 227 × 177","capac 218 × 170"),
          ("813 / 108L · 197 × 106","capac 195 × 105"),("815 / 111L · 218 × 114","capac 218 × 114"),("816 / 112L · 250 × 134","capac 250 × 134")]
    y0=350; colw=(W-128-24)//2; rh=64
    for i,(a,b) in enumerate(rows):
        c=0 if i<6 else 1; r=i if i<6 else i-6
        x=64+c*(colw+24); y=y0+r*(rh+8)
        R((x,y,x+colw,y+rh),fill=(246,243,236) if r%2==0 else (255,255,255),outline=(228,224,214),r=12)
        T((x+20,y+rh/2),a,f("Bold",22),G,"lm"); T((x+colw-20,y+rh/2),b,f("SemiBold",22),O,"rm")
    x=64+colw+24; y=y0+5*(rh+8)
    R((x,y,x+colw,y+rh),fill=G,r=12); T((x+20,y+rh/2),"Dimensiuni în mm · capacul după model, nu după cm",f("Medium",19),(255,255,255),"lm")
    R((0,H-72,W,H),fill=G)
    T((64,H-36),"AmbalajShop.ro",f("ExtraBold",28),(255,255,255),"lm"); T((W-64,H-36),"Ambalaje pentru HoReCa în România",f("Medium",20),(225,232,238),"rm")
    im.resize((W,H),Image.LANCZOS).save(out)
cover("li-ambalajshop.png")
B=(16,74,140); EO=(240,128,24)
card("li-emmar.png","emmar",B,EO,(240,245,251),"SFAT DE SEZON · ÎNCĂLZIRE",
 ["Termostat de ambient:","ce model alegi?"],"Reglaj 5–35 °C · comandă centrala",
 [("Cu fir","se leagă prin cablu la centrală"),
  ("Fără fir","radio 868 MHz, până la 120 m în spațiu deschis"),
  ("Programabil","temperaturi pe ore, 7 zile · detectare fereastră deschisă"),
  ("WiFi 2,4 GHz","programabil, reglaj și din aplicația de pe telefon")],
 "Atenție:","capul termostatic reglează doar un calorifer",("Emmar.ro","Instalații, feronerie, scule"))
N=(28,40,92); FO=(244,120,32)
card("li-ferroshop.png","ferroshop",N,FO,(253,244,236),"PETRECERI · ANIVERSĂRI",
 ["Perdea cu franjuri:","fundal foto pentru tort"],"Folie · 100 × 200 cm · 12 perdele identice/pachet",
 [("Auriu · argintiu","sau fucsia lucios"),
  ("Mat","argintiu · roz · bleu · șampanie"),
  ("Efect holografic","roșu · roz"),
  ("Un pachet = 12 perdele","ajunge pentru mai mulți pereți")],
 "Sfat:","prinde-le una lângă alta, fără spațiu",("FerroShop.ro","Cumpărături în culori"))
card("x-ambalajshop.png","ambalajshop",G,O,(246,243,236),"CAFEA LA PACHET",
 ["Suport pentru pahare:","2 sau 4 locuri?"],"Carton kraft sau cofraj",
 [("Carton kraft · 2 locuri","100 buc/set"),
  ("Carton kraft · 4 locuri","100 buc/set"),
  ("Cofraj · 2 / 4 locuri","240 buc / 260 buc")],
 "Regula:","alege după câte pahare are o comandă",("AmbalajShop.ro","Ambalaje pentru HoReCa în România"),H=1110)
