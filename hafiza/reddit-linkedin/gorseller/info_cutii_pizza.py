from PIL import Image, ImageDraw, ImageFont
S=2; W,H=1080*S,1350*S
F="/usr/share/fonts/opentype/inter/"
def f(w,sz): return ImageFont.truetype(F+f"Inter-{w}.otf", sz*S)
GREEN=(22,83,45); ORANGE=(240,138,28); INK=(24,28,33); MUTED=(96,104,114); BG=(255,255,255); SOFT=(246,243,236); KRAFT=(214,183,138); LINE=(228,224,214)
im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
def T(xy,t,font,fill=INK,anchor="la"): d.text((xy[0]*S,xy[1]*S),t,font=font,fill=fill,anchor=anchor)
def R(b,fill=None,outline=None,w=1,r=0): d.rounded_rectangle([v*S for v in b],radius=r*S,fill=fill,outline=outline,width=w*S)
# header
logo=Image.open("/home/claude/agent-merkezi/agents/sosyal-medya/referans/logo-ambalajshop-yedek.png").convert("RGB")
lh=64*S; logo=logo.resize((int(logo.width*lh/logo.height),lh),Image.LANCZOS); im.paste(logo,(72*S,60*S))
T((1008,92),"GHID PRACTIC · PIZZERII",f("SemiBold",20),ORANGE,"ra")
T((72,170),"Ce mărime de cutie",f("ExtraBold",62)); T((72,242),"alegi pentru pizza?",f("ExtraBold",62))
R((72,330,1008,402),fill=SOFT,r=14)
T((96,366),"Regula simplă:",f("Medium",28),MUTED,"lm"); T((300,366),"diametrul pizzei + 2–3 cm în total",f("Bold",30),GREEN,"lm")
# hero: box with pizza
bx,by,bs=96,450,400
R((bx,by,bx+bs,by+bs),fill=KRAFT,r=10)
R((bx+14,by+14,bx+bs-14,by+bs-14),outline=(196,162,112),w=2,r=6)
cx,cy=bx+bs/2,by+bs/2; pr=150
d.ellipse([(cx-pr)*S,(cy-pr)*S,(cx+pr)*S,(cy+pr)*S],fill=(255,255,255),outline=GREEN,width=4*S)
for k in range(0,360,12):  # dashed inner hint
    pass
T((cx,cy-18),"pizza",f("Medium",26),MUTED,"mm"); T((cx,cy+20),"~30 cm",f("ExtraBold",46),GREEN,"mm")
# gap marker (vertical dimension between box edge and pizza edge)
top=by+14; bot=cy-pr
d.line([(cx*S,(top+4)*S),(cx*S,(bot-4)*S)],fill=ORANGE,width=4*S)
for yy in (top+4,bot-4): d.line([((cx-10)*S,yy*S),((cx+10)*S,yy*S)],fill=ORANGE,width=4*S)
R((cx+18,(top+bot)/2-17,cx+196,(top+bot)/2+17),fill=ORANGE,r=17)
T((cx+107,(top+bot)/2),"≈1–1,5 cm / latură",f("Bold",20),(255,255,255),"mm")
T((bx+bs/2,by+bs+40),"cutie 32 × 32 cm",f("Bold",30),INK,"mm")
# table
tx,ty,tw=560,450,448
T((tx,ty),"Pizza  →  cutie recomandată",f("SemiBold",22),MUTED)
rows=[("~30 cm","32 × 32 cm"),("~37–38 cm","40 × 40 cm"),("~42 cm","45 × 45 cm"),("~47 cm","50 × 50 cm")]
y=ty+44
for i,(a,b) in enumerate(rows):
    R((tx,y,tx+tw,y+80),fill=SOFT if i%2==0 else BG,outline=LINE,w=1,r=12)
    T((tx+24,y+40),a,f("SemiBold",30),INK,"lm"); T((tx+tw/2+10,y+40),"→",f("Bold",30),ORANGE,"mm"); T((tx+tw-24,y+40),b,f("ExtraBold",30),GREEN,"rm")
    y+=92
T((tx,y+6),"Regulă practică. Măsoară o cutie",f("Regular",19),MUTED); T((tx,y+32),"înainte de o comandă mare.",f("Regular",19),MUTED)
# mistakes
my=960
T((72,my),"4 greșeli frecvente la livrare",f("ExtraBold",34))
items=[("1","Cutia exact cât pizza"),("2","O singură mărime pentru tot meniul"),("3","Fără înălțător (tripod)"),("4","Fără hârtie cu PP la livrări lungi")]
cw,ch=456,92
for i,(n,t) in enumerate(items):
    x=72+(i%2)*(cw+24); y=my+56+(i//2)*(ch+18)
    R((x,y,x+cw,y+ch),fill=BG,outline=LINE,w=2,r=14)
    d.ellipse([(x+22)*S,(y+24)*S,(x+66)*S,(y+68)*S],fill=ORANGE)
    T((x+44,y+46),n,f("Bold",24),(255,255,255),"mm")
    words=t; ft=f("SemiBold",23)
    if d.textlength(words,font=ft)>(cw-110)*S:
        sp=words.rsplit(" ",2); l1=" ".join(sp[:-2]); l2=" ".join(sp[-2:])
        T((x+86,y+32),l1,ft,INK,"lm"); T((x+86,y+62),l2,ft,INK,"lm")
    else: T((x+86,y+46),words,ft,INK,"lm")
# footer
R((0,1254,1080,1350),fill=GREEN)
T((72,1302),"AmbalajShop.ro",f("ExtraBold",32),(255,255,255),"lm")
T((1008,1302),"Ambalaje pentru HoReCa în România",f("Medium",22),(214,232,220),"rm")
im.resize((1080,1350),Image.LANCZOS).save("linkedin-cutii-pizza-marime.png")
