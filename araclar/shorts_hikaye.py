#!/usr/bin/env python3
"""Hikâyeli Short (çizgi film): ChatGPT (patronun hesabı, Codex) ürünün GERÇEK fotoğrafını referans alarak
kendi karakterlerimizle 4 sahnelik kısa bir hikâye çizer; Claude her sahneyi denetler; video motoru sahneleri
Romence seslendirme + müzikle birleştirir.

Kurallar (firmayı korur — patron her videoyu kontrol edemez):
  - Görsellerde HİÇ yazı yok; tüm yazılar videoya kodla eklenir (harf hatası olmaz).
  - Ürün, sitedeki gerçek fotoğrafla tanınır şekilde aynı olmalı; denetimden geçmeyen sahne 1 kez yeniden üretilir,
    yine geçmezse o sahnede ürünün gerçek fotoğrafı kullanılır.
  - Fiyat, sayı, "cel mai bun", garanti, sağlık iddiası, rakip adı/karşılaştırma, alay YOK. "Producător" yazılmaz.
  - Karakterler özgündür (bilinen film/marka maskotu ya da gerçek kişi değil); "müşteri yorumu" gibi sunulmaz.
"""
from __future__ import annotations

import io
import json
import subprocess
from pathlib import Path

from PIL import Image

import ortak as o

# Patron kararı (10 Aralık 2026): çizgi film tarzı, kendi karakterlerimizle kısa hikâye → ürüne bağlanır.
STIL = ("Style: colorful, friendly 3D cartoon illustration like a modern animated short film, soft cinematic lighting, "
        "rich warm colors, expressive but simple shapes, vertical 2:3 composition, the important action in the middle "
        "of the frame. Characters must be ORIGINAL and must not resemble any existing film, brand mascot or real person. "
        "Keep the TOP QUARTER of the image as simple background (wall, sky, shelves) with NO faces there, because "
        "captions are placed there. Do not imitate any real chain's look (e.g. no green coffee-shop aprons). "
        "ABSOLUTELY NO text, letters, numbers, logos, brand names, watermarks, signs or labels anywhere in the image "
        "(except the print that is already on the real product itself, copied exactly, never invented).")

URUN_SADAKAT = ("The attached image is the REAL product photo. Draw THIS exact product in the cartoon scene, clearly "
                "recognizable: same shape, proportions, colors, material look and the same print on it (simplified but "
                "not changed). Do not invent or alter any print, do not add parts that are not in the photo, and do not "
                "show a different product type. The product must be clearly visible and well lit.")

KARAKTERLER = {
    # Not: bıyıklı/kırmızı kıyafetli şef bilinen bir oyun karakterine benzetildi (kontrol ajanı, 10 Aralık) → değiştirildi.
    "luca": ("Luca, a friendly original cartoon pizza chef: slim young man, clean-shaven, short brown hair, round "
             "glasses, green apron over a white T-shirt, small white baker's cap"),
    "ana": ("Ana, a friendly original cartoon barista: short brown bob hair, mustard-yellow apron (NOT green), "
            "warm smile"),
    "radu": "Radu, a friendly original cartoon cook: small beard, black bandana, grey apron",
    "ioana": "Ioana, a friendly original cartoon pastry chef: blond ponytail, pink apron",
    "mihai": "Mihai, a friendly original cartoon shopkeeper: glasses, navy sweater",
    "curier": "a cartoon delivery courier in a plain blue jacket and plain helmet with NO logo, on a small scooter",
    "elena": "Elena, a cheerful original cartoon woman in her thirties: wavy chestnut hair, cozy red sweater",
    "vasile": ("Vasile, a friendly original cartoon handyman / plumber: short grey beard, blue work overalls, "
               "plain cap with NO logo, toolbox"),
}

# Her sahne: (görsel istemi, ekran yazısı, alt yazı, Romence seslendirme).
# Ekran yazısı/seslendirme iddiasızdır. {soru} {urun} {urun_kisa} sonradan doldurulur; {luca} vb. karakterdir.
# Kapanış sahnesi ÇİZDİRİLMEZ: ürünün sitedeki gerçek fotoğrafı tam hâliyle + AmbalajShop logosu (patron kararı).
_KAPANIS = (None,
            "Detalii în descriere", "{site}", "Găsești toate detaliile pe {site_okunus}.")

HIKAYELER = {
    "cutie_pizza": [
        ("Cozy cartoon apartment in the evening: a happy cartoon customer at a table lifts the lid of the product box "
         "(with a delicious pizza inside) and looks at the camera with a curious, delighted face.", "{soru}", "",
         "{soru}"),
        ("{luca} proudly presents the closed product box with both hands toward the camera, big smile, a neat tall "
         "stack of the same product boxes behind him.", "Uite produsul", "{urun}",
         "Uite o variantă pentru pizzeria ta: {urun_kisa}."),
        ("Evening cartoon city street: {curier} hands the closed product box to a happy family at their apartment "
         "door, warm light from inside the home, city lights behind.", "Pentru livrare și take-away", "",
         "Pentru livrare și take-away."),
        _KAPANIS,
    ],
    "inaltator": [
        ("Cozy cartoon pizzeria kitchen. {luca} looks surprised, with a funny exaggerated expression, at an open pizza "
         "box whose lid has pressed down onto the cheese of the pizza.", "{soru}", "", "{soru}"),
        ("{luca} smiles and places the product (the small white three-legged pizza saver / tripod) in the center of a "
         "fresh pizza inside an open pizza box, a little sparkle around the product.", "Uite produsul", "{urun}",
         "Un detaliu mic: {urun_kisa}."),
        ("{luca} gently closes the pizza box; a playful cut-away view shows the lid resting on the product tripod, above "
         "the toppings. Warm oven behind.", "Capacul rămâne deasupra", "", "Capacul rămâne deasupra pizzei."),
        _KAPANIS,
    ],
    "hartie_pizza": [
        ("Cozy cartoon pizzeria kitchen. {luca} holds a hot pizza above an open empty pizza box and looks at the camera, "
         "thinking, one finger on his chin.", "{soru}", "", "{soru}"),
        ("{luca} lays one sheet of the product (square white pizza paper) flat inside an open pizza box, a neat stack of "
         "the same sheets beside him.", "Uite produsul", "{urun}", "Uite o variantă: {urun_kisa}."),
        ("A hot pizza resting on the product paper inside an open pizza box, steam rising, {luca} giving a happy thumbs "
         "up.", "Între pizza și cutie", "", "Se pune între pizza și cutie."),
        _KAPANIS,
    ],
    "pahar": [
        ("Cozy cartoon café in the morning. {ana} pours a latte into the product cup and looks at the camera with a "
         "playful curious smile, espresso machine behind.", "{soru}", "", "{soru}"),
        ("{ana} proudly holds out the product cup toward the camera, a short stack of the same cups on the counter.",
         "Uite produsul", "{urun}", "Uite o variantă pentru cafeneaua ta: {urun_kisa}."),
        ("A happy cartoon customer walks out of the café onto a sunny street holding the product cup, {ana} waving from "
         "the door.", "Pentru cafeaua la pachet", "", "Pentru cafeaua la pachet."),
        _KAPANIS,
    ],
    "caserola": [
        ("Busy cartoon restaurant kitchen at lunchtime. {radu} looks at a row of takeaway orders with a funny puzzled "
         "face, holding a colorful cooked meal.", "{soru}", "", "{soru}"),
        ("{radu} fills the product container with the meal and closes it, smiling, a neat stack of the same containers "
         "behind.", "Uite produsul", "{urun}", "Uite o variantă: {urun_kisa}."),
        ("{curier} hands a paper bag with the product container visible on top to a happy office worker.",
         "Pentru livrare și take-away", "", "Pentru livrare și take-away."),
        _KAPANIS,
    ],
    "cofetarie": [
        ("Elegant cartoon pastry shop. {ioana} holds a beautiful cake and looks at the camera with a curious smile, "
         "dessert display behind.", "{soru}", "", "{soru}"),
        ("{ioana} places the cake into the product on a marble counter, soft pastel light.", "Uite produsul",
         "{urun}", "Uite o variantă pentru cofetăria ta: {urun_kisa}."),
        ("A happy cartoon customer leaves the pastry shop carrying the product carefully, {ioana} waving.",
         "Pentru clienții tăi", "", "Pentru prăjiturile la pachet."),
        _KAPANIS,
    ],
    "punga": [
        ("Cozy cartoon shop. {mihai} looks at the camera holding a neatly wrapped order, curious smile.", "{soru}", "",
         "{soru}"),
        ("{mihai} puts the order into the product bag on the counter, a few folded bags beside it.", "Uite produsul",
         "{urun}", "Uite o variantă: {urun_kisa}."),
        ("A happy cartoon customer walks down a sunny street carrying the product bag.", "Pentru comenzile tale", "",
         "Pentru comenzile clienților tăi."),
        _KAPANIS,
    ],
    "oua": [
        ("Cozy cartoon farm market stand in the morning. {mihai} holds a few fresh eggs in his hands and looks at the "
         "camera with a curious smile, baskets of eggs and vegetables behind him.", "{soru}", "", "{soru}"),
        ("{mihai} places fresh eggs one by one into the product (the egg container) on the market counter, a neat stack "
         "of the same containers beside him.", "Uite produsul", "{urun}", "Uite o variantă: {urun_kisa}."),
        ("A happy cartoon customer walks home from the market carrying the closed product with eggs inside.",
         "Ouăle ajung acasă", "", "Pentru ouăle vândute la pachet."),
        _KAPANIS,
    ],
    # ── NOEL/HEDİYE (11.12.2026'dan beri FerroShop; önce Emmar) — B2C: Crăciun, cadouri, petrecere, casă ──
    "e_craciun": [
        ("Cozy cartoon living room on a snowy evening, warm fairy lights. {elena} holds the product and looks at the "
         "camera with an excited, curious smile next to a half-decorated Christmas tree.", "{soru}", "", "{soru}"),
        ("{elena} happily places / uses the product to decorate the room, the product clearly visible and well lit, "
         "soft warm glow.", "Uite produsul", "{urun}", "Uite o idee pentru casa ta: {urun_kisa}."),
        ("The cozy decorated living room at night, the product shining as part of the festive decor, a family smiling "
         "in the background.", "Atmosferă de sărbători", "", "Pentru o atmosferă de sărbători acasă."),
        _KAPANIS,
    ],
    "e_cadou": [
        ("Cozy cartoon home. {elena} looks at the camera thinking, holding a small wrapped present, with a question "
         "in her eyes.", "{soru}", "", "{soru}"),
        ("{elena} proudly shows the product toward the camera, a bow and wrapping paper beside it.", "Uite produsul",
         "{urun}", "Uite o idee de cadou: {urun_kisa}."),
        ("A happy cartoon friend opens the gift and finds the product, both smiling, warm light.", "Un cadou cu zâmbet",
         "", "Un cadou care aduce zâmbete."),
        _KAPANIS,
    ],
    "e_petrecere": [
        ("Bright cartoon party room with balloons. {elena} looks at the camera with a playful curious face, holding "
         "the product.", "{soru}", "", "{soru}"),
        ("{elena} sets up the product on the party table, colorful decorations around.", "Uite produsul", "{urun}",
         "Uite o idee pentru petrecere: {urun_kisa}."),
        ("Cartoon friends celebrating happily around the table, the product visible as part of the party decor.",
         "Petrecerea e gata", "", "Și petrecerea e gata."),
        _KAPANIS,
    ],
    "e_casa": [
        ("Cozy cartoon home. {elena} looks at the camera with a curious smile, holding the product.", "{soru}", "",
         "{soru}"),
        ("{elena} uses the product at home, the product clearly visible and well lit.", "Uite produsul", "{urun}",
         "Uite o idee pentru casa ta: {urun_kisa}."),
        ("The tidy, cozy home with the product in place, {elena} relaxing happily.", "Pentru casa ta", "",
         "Pentru casa ta, simplu."),
        _KAPANIS,
    ],
    # ── TESİSAT (11.12.2026'dan beri Emmar; önce FerroShop) — instalații sanitare, hardware, unelte ──
    "f_baterie": [
        ("Cartoon bathroom/kitchen. {vasile} looks at an old dripping faucet with a funny worried face, then at the "
         "camera.", "{soru}", "", "{soru}"),
        ("{vasile} installs the product (the new faucet) on the sink with a wrench, the product clearly visible and "
         "shiny.", "Uite produsul", "{urun}", "Uite o variantă: {urun_kisa}."),
        ("Water flowing nicely from the newly installed product, {vasile} giving a happy thumbs up.", "Montat și gata",
         "", "Montat, și gata de folosit."),
        _KAPANIS,
    ],
    "f_teava": [
        ("Cartoon renovation site. {vasile} looks at a pipe installation plan and at the camera, thinking, holding the "
         "product.", "{soru}", "", "{soru}"),
        ("{vasile} fits the product into a pipe installation on the wall, the product clearly visible.",
         "Uite produsul", "{urun}", "Uite o variantă pentru instalația ta: {urun_kisa}."),
        ("The finished neat pipe installation with the product in place, {vasile} satisfied, toolbox beside him.",
         "Pentru instalația ta", "", "Pentru instalația ta."),
        _KAPANIS,
    ],
    "f_fixare": [
        ("Cartoon home wall. {vasile} holds a shelf against the wall and looks at the camera, wondering how to fix it.",
         "{soru}", "", "{soru}"),
        ("{vasile} inserts the product into the wall with a drill nearby, the product clearly visible.",
         "Uite produsul", "{urun}", "Uite o variantă: {urun_kisa}."),
        ("The shelf firmly mounted on the wall, {vasile} smiling.", "Prins de perete", "", "Și raftul e prins."),
        _KAPANIS,
    ],
    "f_implicit": [
        ("Cartoon workshop. {vasile} looks at the camera with a curious face, holding the product.", "{soru}", "",
         "{soru}"),
        ("{vasile} uses the product on a small repair job, the product clearly visible and well lit.",
         "Uite produsul", "{urun}", "Uite o variantă: {urun_kisa}."),
        ("The finished job, {vasile} wiping his hands and smiling, toolbox beside him.", "Lucrare gata", "",
         "Și lucrarea e gata."),
        _KAPANIS,
    ],
    "implicit": [
        ("Cozy cartoon restaurant kitchen. {radu} looks at the camera with a curious face, holding a takeaway order.",
         "{soru}", "", "{soru}"),
        ("{radu} proudly shows the product toward the camera, a neat stack of the same product behind.",
         "Uite produsul", "{urun}", "Uite o variantă: {urun_kisa}."),
        ("{curier} hands a takeaway order with the product to a happy customer at a door.",
         "Pentru livrare și take-away", "", "Pentru livrare și take-away."),
        _KAPANIS,
    ],
}


# Kanca soruları hikâye türüne bağlıdır (ürün ile soru asla çelişmez).
SORU = {
    "cutie_pizza": "Ce vede clientul când deschide cutia?",
    "inaltator": "Ți s-a lipit pizza de capacul cutiei?",
    "hartie_pizza": "Ce pui sub pizza în cutie?",
    "pahar": "În ce servești cafeaua la pachet?",
    "caserola": "În ce trimiți mâncarea la pachet?",
    "cofetarie": "Cum ambalezi prăjiturile pentru client?",
    "punga": "Cum pleacă clientul cu comanda?",
    "oua": "În ce vinzi ouăle clienților?",
    "implicit": "Ce ambalaj folosești în localul tău?",
    "e_craciun": "Cum faci casa magică de sărbători?",
    "e_cadou": "Nu știi ce cadou să alegi?",
    "e_petrecere": "Pregătești o petrecere?",
    "e_casa": "Ce lipsește din casa ta?",
    "f_baterie": "Te enervează robinetul care picură?",
    "f_teava": "Faci o instalație nouă?",
    "f_fixare": "Cum prinzi raftul de perete?",
    "f_implicit": "Ai o reparație de făcut?",
}


def tur_bul(sade_baslik: str, marka: str = "ambalajshop") -> str:
    s = sade_baslik
    # 11.12.2026: ürünler yer değiştirdi → Noel/hediye hikâyeleri (e_*) artık ferroshop, tesisat hikâyeleri (f_*) emmar.
    if marka == "ferroshop":
        if any(k in s for k in ("craciun", "brad", "glob", "ornament", "mos", "instalati", "lumini", "ghirland")):
            return "e_craciun"
        if any(k in s for k in ("petrecere", "balon", "baloan", "party", "aniversar", "tort", "brios", "cifra",
                                "majorat", "botez", "ghirland", "confetti", "pahare de unica")):
            return "e_petrecere"
        if any(k in s for k in ("cadou", "set ", "agenda", "cana ", "cani ", "suvenir", "carnet", "lumanare parfum")):
            return "e_cadou"
        return "e_casa"
    if marka == "emmar":
        if any(k in s for k in ("baterie", "robinet")):
            return "f_baterie"
        if any(k in s for k in ("teava", "ppr", "fiting", "cot ", "racord", "clema", "freza", "mufa")):
            return "f_teava"
        if any(k in s for k in ("diblu", "surub", "dibluri", "holsurub", "ancora")):
            return "f_fixare"
        return "f_implicit"
    if "oua" in s.replace(",", " ").split():
        return "oua"
    if "inaltator" in s or "tripod" in s:
        return "inaltator"
    if "hartie" in s and "pizza" in s:
        return "hartie_pizza"
    if "pizza" in s:
        return "cutie_pizza"
    if any(k in s for k in ("caserol", "meniu", "burger", "salata", "supa")):
        return "caserola"
    if "pahar" in s:
        return "pahar"
    if any(k in s for k in ("tort", "prajitur", "cofetar", "patiser", "platou")):
        return "cofetarie"
    if any(k in s for k in ("punga", "pungi", "sacos")):
        return "punga"
    return "implicit"


DENETIM = """Sen bir görsel denetçisisin. İki dosyayı Read ile aç:
- SAHNE: {sahne}
- ÜRÜNÜN GERÇEK FOTOĞRAFI: {urun}
Kontrol et:
1. Sahne çizgi film tarzındadır. Gerçek fotoğraftaki ürün sahnede açıkça görünüyor mu ve tanınır şekilde AYNI ürün mü
   (şekil, renk, malzeme görünümü, üstündeki baskı)? Başka bir ürün tipi mi çizilmiş? Çizgi film sadeleştirmesi sorun değil.
   (Son sahne yalnız ürünü gösterir; ilk sahnede ürün arka planda olabilir.)
2. Görselde HERHANGİ bir yazı, harf, rakam, logo veya tabela var mı (ürünün kendi gerçek baskısı hariç)? Varsa sorun.
3. Bozuk eller, garip yüzler, mantıksız nesneler gibi belirgin hatalar var mı?
4. Karakterler bilinen bir film/marka maskotuna ya da gerçek bir kişiye benziyor mu? Uygunsuz, korkutucu, alaycı bir şey var mı?
SADECE şu JSON: {{"gecti": true/false, "sorunlar": ["Türkçe kısa"], "duzeltme": "İngilizce kısa düzeltme talimatı"}}"""


def denetle(sahne: Path, urun: Path) -> dict:
    komut = ["claude", "-p", "--allowedTools", "Read", "--output-format", "json", "--permission-mode", "dontAsk",
             "--no-session-persistence", "--model", "sonnet"]
    try:
        r = subprocess.run(komut, input=DENETIM.format(sahne=sahne, urun=urun), cwd=o.KOK, capture_output=True,
                           text=True, timeout=300, env=o.claude_ortami())
        sonuc = ""
        for satir in reversed((r.stdout or "").strip().splitlines()):
            try:
                sonuc = json.loads(satir).get("result", "")
                break
            except json.JSONDecodeError:
                continue
        d = json.loads(sonuc[sonuc.find("{"):sonuc.rfind("}") + 1])
        return {"gecti": bool(d.get("gecti")), "sorunlar": d.get("sorunlar") or [], "duzeltme": d.get("duzeltme") or ""}
    except Exception as e:  # noqa: BLE001
        return {"gecti": False, "sorunlar": [f"denetim yapılamadı: {e}"], "duzeltme": ""}


def sahneleri_uret(tur, urun_foto: Image.Image, klasor: Path, uret=None, denetci=denetle) -> list[tuple]:
    """tur: HIKAYELER anahtarı ya da hazır sahne listesi [(istem, ust, alt, ses), ...].
    Döner: [(Image|None, ust, alt, seslendirme, kaynak)] — kaynak 'chatgpt' veya 'gercek-foto'."""
    if uret is None:
        import codex_hesap
        kapi = o.Kapi()
        uret = lambda istem, g: codex_hesap.gorsel_uret(istem, g, kapi)  # noqa: E731
    b = io.BytesIO()
    urun_foto.save(b, "PNG")
    urun_png = b.getvalue()
    urun_yol = klasor / "urun.png"
    urun_yol.write_bytes(urun_png)
    sonuc = []
    plan = HIKAYELER[tur] if isinstance(tur, str) else tur
    for i, (istem, ust, alt, ses) in enumerate(plan, 1):
        if istem is None:
            sonuc.append((None, ust, alt, ses, "final"))
            continue
        ek, gorsel = "", None
        for deneme in (1, 2):
            try:
                veri = uret(f"{istem.format(**KARAKTERLER)}\n{STIL}\n{URUN_SADAKAT}{ek}", [urun_png])
            except Exception as e:  # noqa: BLE001
                print(f"sahne {i}: üretilemedi ({e})")
                break
            yol = klasor / f"sahne-{i}-{deneme}.png"
            yol.write_bytes(veri)
            d = denetci(yol, urun_yol)
            print(f"sahne {i} deneme {deneme}: {'geçti' if d['gecti'] else 'kaldı: ' + '; '.join(d['sorunlar'])}")
            if d["gecti"]:
                gorsel = Image.open(io.BytesIO(veri)).convert("RGB")
                break
            ek = " IMPORTANT CORRECTIONS: " + (d["duzeltme"] or "; ".join(d["sorunlar"]))
        sonuc.append((gorsel, ust, alt, ses, "chatgpt" if gorsel is not None else "gercek-foto"))
    return sonuc


SENARYO_ISTEMI = """Sen {marka_ad} için çizgi film tarzı 12-16 saniyelik bir YouTube Short senaryosu yazıyorsun.
Hedef kitle: {kitle}. Ürün (sitedeki gerçek bilgi):
- Ad: {baslik}
- Kategori: {kategori}
- Açıklama: {aciklama}

Örnek yapı (başka bir ürün için): {ornek}

KURALLAR (firmayı korur, video kontrol ajanı bunları denetler):
- Ürünü GERÇEK kullanımıyla göster: türü, boyutu ve amacı açıklamaya uysun (ör. şarap kadehine kahve dökme, soğuk içecek
  kapağını sıcak kahvede gösterme, bardak kılıfını bardak gibi sunma). Ürünün ne olduğundan emin değilsen en genel,
  kesin doğru kullanımı seç.
- 3 sahne: (1) kanca: hedef kitlenin yaşadığı gerçek bir durumu soran kısa Romence SORU (en fazla 8 kelime),
  (2) ürün kullanımda, (3) mutlu sonuç. Sahneler mantıklı sırayla ürüne bağlansın.
- Karakter yalnız şu listeden: {karakterler}. Karakter adını {{luca}} gibi süslü parantezle yaz (ör. "{{elena}} holds ...").
- Görsel istemleri İNGİLİZCE, sahnede ürün açıkça ve doğru ölçekte görünsün; yazı/logo/marka istemeyin.
- Romence ekran yazıları kısa (en fazla 6 kelime). Seslendirme her sahnede 1 kısa cümle.
- Fiyat, ürün adında olmayan sayı, "cel mai bun", garanti, sağlık/gıda güvenliği iddiası, rakip, "producător" YOK.
- Sonuç vaadi YOK: "fără arsuri", "nu se varsă", "rămâne caldă/crocantă", "rezistă" gibi kesin etki iddiaları yazma;
  ürünün NE İÇİN kullanıldığını söyle (ör. "Pentru paharele de cafea la pachet."), ne sağladığını garanti etme.
- Ürün adını ekranda {{urun}}, seslendirmede {{urun_kisa}} ile göster (2. sahnede).
SADECE geçerli JSON yaz (metinlerin içinde çift tırnak " kullanma; gerekirse tek tırnak kullan):
{{"soru": "...", "sahneler": [
  {{"istem": "...", "ust": "{{soru}}", "alt": "", "ses": "{{soru}}"}},
  {{"istem": "...", "ust": "Uite produsul", "alt": "{{urun}}", "ses": "... {{urun_kisa}}."}},
  {{"istem": "...", "ust": "...", "alt": "", "ses": "..."}}
]}}"""


def senaryo_yaz(urun: dict, marka_ad: str, kitle: str, tur: str) -> tuple[str, list] | None:
    """Ürüne özel 3 sahne yazdırır (Claude). Döner: (soru, [(istem, ust, alt, ses)] + kapanış) ya da None."""
    ornek = json.dumps([x[1:] for x in HIKAYELER.get(tur, HIKAYELER["implicit"])[:3]], ensure_ascii=False)
    istem = SENARYO_ISTEMI.format(marka_ad=marka_ad, kitle=kitle, baslik=urun.get("baslik", ""),
                                  kategori=urun.get("kategori", ""),
                                  aciklama=(urun.get("aciklama_tam") or urun.get("aciklama") or "")[:900],
                                  ornek=ornek, karakterler=", ".join(KARAKTERLER))
    komut = ["claude", "-p", "--output-format", "json", "--permission-mode", "dontAsk", "--no-session-persistence",
             "--model", "sonnet"]
    try:
        d = None
        for deneme in (1, 2):  # geçersiz JSON gelirse bir kez daha iste
            r = subprocess.run(komut, input=istem, cwd=o.KOK, capture_output=True, text=True, timeout=300,
                               env=o.claude_ortami())
            sonuc = ""
            for satir in reversed((r.stdout or "").strip().splitlines()):
                try:
                    sonuc = json.loads(satir).get("result", "")
                    break
                except json.JSONDecodeError:
                    continue
            ham = sonuc[sonuc.find("{"):sonuc.rfind("}") + 1].replace("“", "'").replace("”", "'")
            try:
                d = json.loads(ham)
                break
            except json.JSONDecodeError as e:
                print(f"senaryo JSON geçersiz (deneme {deneme}): {e}")
        if d is None:
            return None
        soru = str(d["soru"]).strip()
        sahneler = []
        for sh in d["sahneler"][:3]:
            ist = str(sh["istem"])
            ist.format(**KARAKTERLER)  # geçersiz karakter adı varsa hata → şablona dön
            sahneler.append((ist, str(sh.get("ust", "")), str(sh.get("alt", "")), str(sh.get("ses", ""))))
        if len(sahneler) != 3 or not soru or len(soru.split()) > 12:
            return None
        return soru, sahneler + [_KAPANIS]
    except Exception as e:  # noqa: BLE001
        print(f"senaryo yazılamadı, şablon kullanılacak: {e}")
        return None
