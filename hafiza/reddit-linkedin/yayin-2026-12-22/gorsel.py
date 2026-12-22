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
card("li-ambalajshop.png","ambalajshop",G,O,(246,243,236),"GHID PRACTIC · CAFENELE",
 ["Pahare de carton","pentru cafea la pachet"],"4 lucruri de verificat înainte de comandă",
 [("Mărimea, după meniu","Pahare pentru băuturi calde de la 4 până la 16 oz"),
  ("Capacul, după pahar","Capace pe mărime, de exemplu 8 oz sau 14–16 oz"),
  ("Căldura în mână","Perete dublu (8/12/16 oz) sau manșon kraft"),
  ("Comenzile de 2–4 băuturi","Suport din carton pentru 2 sau 4 pahare")],
 "Greșeala frecventă:","capace comandate „la ochi”, care nu se potrivesc cu paharele",("AmbalajShop.ro","Ambalaje pentru HoReCa în România"))
B=(16,74,140); EO=(240,128,24)
card("li-emmar.png","emmar",B,EO,(240,245,251),"SFAT DE ȘANTIER · INSTALAȚII",
 ["Distribuitor modular:","câte căi îți trebuie?"],"Regula: câte circuite, atâtea căi",
 [("Alamă cromată 3/4\" x 1/2\"","Filet lateral 3/4\" cu o-ring; variante cu 2, 3 sau 6 căi"),
  ("Interax 36 mm","Fiecare cale are filet exterior de 1/2\""),
  ("Tur și retur","Pastile roșii și albastre incluse pentru marcare"),
  ("Robineți cu reglaj","Închidere/deschidere pe fiecare cale")],
 "Înainte de comandă:","numără circuitele și notează pe schiță fiecare cale",("Emmar.ro","Instalații, feronerie, scule"))
N=(28,40,92); FO=(244,120,32)
card("li-ferroshop.png","ferroshop",N,FO,(253,244,236),"PETRECERI · ANIVERSĂRI",
 ["Baloane cu cifre:","ce mărime alegi?"],"Baloane din folie, după loc și vizibilitate",
 [("35 cm","Pentru masa de petrecere sau colțul cu dulciuri"),
  ("70 cm","Aurii, cu toate cifrele de la 0 la 9"),
  ("100 cm","Pentru peretele de fotografii, în mai multe culori"),
  ("Pachet de 12","12 baloane cu aceeași cifră, fiecare ambalat")],
 "Exemplu – 25 de ani:","un pachet cu „2” și un pachet cu „5”",("FerroShop.ro","Cumpărături în culori"))
card("x-ambalajshop.png","ambalajshop",G,O,(246,243,236),"SOSURI LA PORȚIE",
 ["Caserole rotunde CUPS","pentru sos la porție"],"Translucide · 50 buc/set · capac separat",
 [("125 ml","O singură înmuiere: ketchup, maioneză"),
  ("200 ml","O porție mai generoasă de sos"),
  ("Capacul","Se vinde separat de caserole")],
 "Sfat:","alege mărimea după porția pe care o servești",("AmbalajShop.ro","Ambalaje pentru HoReCa în România"),H=1080)
