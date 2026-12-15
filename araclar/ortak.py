"""Agent Merkezi — ortak yardımcılar.

Çalıştırıcının ve araçların kullandığı tek yer: yollar, ayarlar, kapı (Cloudflare)
istemcisi, Telegram, günlük ve git işlemleri, ayar doğrulama.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import requests

KOK = Path(__file__).resolve().parent.parent
TZ = ZoneInfo("Europe/Bucharest")
CALISMA = KOK / "calisma"
VERI = CALISMA / "veri"
CIKTI = CALISMA / "cikti"
HAFIZA = KOK / "hafiza"
GUNLUK = HAFIZA / "gunluk"

GECERLI_GUNLER = {"pzt", "sal", "car", "per", "cum", "cmt", "paz"}
GUN_ADLARI = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
SEVIYE_ACIKLAMA = {
    0: "sadece rapor — onay veya eylem dosyası yazamazsın",
    1: "taslak + onay — dış dünyaya dokunan her iş onaya sunulur",
    2: "otomatik — kendi alanında doğrudan uygulayabilirsin",
}
BILDIR_SECENEKLERI = {"her-zaman", "sorun-varsa", "asla"}

# Jeton/anahtar değişkenleri: kopyala-yapıştırda araya giren boşluk ve satır sonları temizlenir
# (ör. Terminal'den kopyalanan uzun jeton 80. karakterde ikiye bölünebiliyor).
TEMIZLENECEK_JETONLAR = ("CLAUDE_CODE_OAUTH_TOKEN", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID", "KAPI_SECRET", "KAPI_URL")


def jetonlari_temizle(ortam=os.environ) -> None:
    for ad in TEMIZLENECEK_JETONLAR:
        if ad in ortam:
            ortam[ad] = "".join(ortam[ad].split())


jetonlari_temizle()

# Claude'a ASLA geçirilmeyecek ortam değişkenleri
GIZLI_DEGISKENLER = {
    "TELEGRAM_BOT_TOKEN", "KAPI_SECRET", "GITHUB_TOKEN", "GH_TOKEN", "META_HESAPLAR", "META_TOKEN",
    "GSC_HESAP_JSON", "OPENAI_API_KEY", "KANAL_HESAPLAR", "ACTIONS_RUNTIME_TOKEN", "ACTIONS_ID_TOKEN_REQUEST_TOKEN",
    "ACTIONS_ID_TOKEN_REQUEST_URL",
}


# ---------------------------------------------------------------------------
# Zaman
# ---------------------------------------------------------------------------
def simdi() -> datetime:
    return datetime.now(TZ)


def zaman_bilgisi(an: datetime | None = None) -> dict:
    an = an or simdi()
    return {
        "tarih": an.strftime("%Y-%m-%d"),
        "saat": an.strftime("%H:%M"),
        "gun": GUN_ADLARI[an.weekday()],
        "damga": an.strftime("%H%M%S"),
    }


# ---------------------------------------------------------------------------
# Ayarlar
# ---------------------------------------------------------------------------
def json_oku(yol: Path, varsayilan=None):
    try:
        return json.loads(Path(yol).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return varsayilan


def json_yaz(yol: Path, veri) -> None:
    yol = Path(yol)
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text(json.dumps(veri, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def agents_yukle() -> dict:
    return json_oku(KOK / "config" / "agents.json", {"agents": {}})


def markalar_yukle() -> dict:
    return json_oku(KOK / "config" / "markalar.json", {"markalar": {}}).get("markalar", {})


def agents_dogrula(kayit: dict) -> list[str]:
    """agents.json yapısını doğrular. Hata listesi döner (boş = geçerli)."""
    hatalar: list[str] = []
    if not isinstance(kayit, dict) or not isinstance(kayit.get("agents"), dict):
        return ["'agents' nesnesi yok"]
    for ad, a in kayit["agents"].items():
        on = f"{ad}:"
        if not re.fullmatch(r"[a-z0-9-]+", ad):
            hatalar.append(f"{on} kod adı sadece küçük harf, rakam ve '-' içerebilir")
        if not isinstance(a, dict):
            hatalar.append(f"{on} nesne olmalı")
            continue
        for alan, tip in (("ad", str), ("aktif", bool), ("seviye", int), ("egitim", str), ("takvim", list)):
            if not isinstance(a.get(alan), tip):
                hatalar.append(f"{on} '{alan}' alanı eksik veya hatalı")
        if a.get("seviye") not in (0, 1, 2):
            hatalar.append(f"{on} seviye 0, 1 veya 2 olmalı")
        if a.get("bildir", "her-zaman") not in BILDIR_SECENEKLERI:
            hatalar.append(f"{on} bildir şunlardan biri olmalı: {', '.join(sorted(BILDIR_SECENEKLERI))}")
        if isinstance(a.get("egitim"), str) and not (KOK / a["egitim"]).is_file():
            hatalar.append(f"{on} eğitim dosyası bulunamadı: {a['egitim']}")
        zd = a.get("zaman_asimi_dk", 10)
        if not isinstance(zd, int) or not 1 <= zd <= 25:
            hatalar.append(f"{on} zaman_asimi_dk 1-25 arası olmalı")
        for i, t in enumerate(a.get("takvim") or []):
            saat = str(t.get("saat", ""))
            m = re.fullmatch(r"([01]\d|2[0-3]):(00|15|30|45)", saat)
            if not m:
                hatalar.append(f"{on} takvim[{i}] saati SS:DD ve 15 dakikanın katı olmalı (ör. 08:30)")
            gunler = str(t.get("gunler", ""))
            if gunler != "her-gun" and not set(g.strip() for g in gunler.split(",")) <= GECERLI_GUNLER:
                hatalar.append(f"{on} takvim[{i}] günleri geçersiz: {gunler}")
            if not t.get("gorev"):
                hatalar.append(f"{on} takvim[{i}] görev adı eksik")
        for k in a.get("hazirlik") or []:
            if not str(k).startswith("python3 araclar/"):
                hatalar.append(f"{on} hazırlık komutu sadece 'python3 araclar/...' olabilir")
    return hatalar


def agents_farki(eski: dict, yeni: dict) -> tuple[list[str], bool]:
    """İki agents.json arasındaki farkları insan diliyle verir.

    İkinci değer: değişiklik yetki yükseltiyor mu (seviye artışı, yeni agent, aktifleştirme,
    yeni araç, yeni hazırlık komutu).
    """
    satirlar: list[str] = []
    yukseltme = False
    ea, ya = eski.get("agents", {}), yeni.get("agents", {})
    for ad in sorted(set(ea) | set(ya)):
        e, y = ea.get(ad), ya.get(ad)
        if e is None:
            satirlar.append(f"➕ yeni agent: {ad}")
            yukseltme = True
            continue
        if y is None:
            satirlar.append(f"➖ agent silindi: {ad}")
            continue
        if e.get("seviye") != y.get("seviye"):
            satirlar.append(f"{ad}: seviye {e.get('seviye')} → {y.get('seviye')}")
            if (y.get("seviye") or 0) > (e.get("seviye") or 0):
                yukseltme = True
        if e.get("aktif") != y.get("aktif"):
            satirlar.append(f"{ad}: {'aktif edildi' if y.get('aktif') else 'pasif yapıldı'}")
            if y.get("aktif"):
                yukseltme = True
        if bool(e.get("otomatik_blog_yayini")) != bool(y.get("otomatik_blog_yayini")):
            satirlar.append(f"{ad}: otomatik blog yayını {'açıldı' if y.get('otomatik_blog_yayini') else 'kapatıldı'}")
            if y.get("otomatik_blog_yayini"):
                yukseltme = True
        if bool(e.get("otomatik_sosyal_yayin")) != bool(y.get("otomatik_sosyal_yayin")):
            satirlar.append(f"{ad}: otomatik sosyal medya paylaşımı {'açıldı' if y.get('otomatik_sosyal_yayin') else 'kapatıldı'}")
            if y.get("otomatik_sosyal_yayin"):
                yukseltme = True
        if bool(e.get("patrona_sorma")) != bool(y.get("patrona_sorma")):
            satirlar.append(f"{ad}: patrona sormadan çalışma {'açıldı' if y.get('patrona_sorma') else 'kapatıldı'}")
            yukseltme = True
        if e.get("takvim") != y.get("takvim"):
            satirlar.append(f"{ad}: takvim → " + ", ".join(f"{t.get('saat')} {t.get('gunler')}" for t in y.get("takvim", [])))
        if e.get("ek_araclar") != y.get("ek_araclar") or e.get("hazirlik") != y.get("hazirlik"):
            satirlar.append(f"{ad}: araç/hazırlık listesi değişti")
            yukseltme = True
        for alan in ("ad", "gorev", "model", "zaman_asimi_dk", "bildir", "egitim"):
            if e.get(alan) != y.get(alan):
                satirlar.append(f"{ad}: {alan} → {y.get(alan)}")
    return satirlar, yukseltme


# ---------------------------------------------------------------------------
# Kapı (Cloudflare Worker) istemcisi
# ---------------------------------------------------------------------------
@dataclass
class Kapi:
    url: str = os.environ.get("KAPI_URL", "").rstrip("/")
    anahtar: str = os.environ.get("KAPI_SECRET", "")

    def _istek(self, yontem: str, yol: str, govde=None) -> dict:
        if not self.url or not self.anahtar:
            raise RuntimeError("KAPI_URL veya KAPI_SECRET tanımlı değil")
        son_hata = None
        for deneme in range(3):
            try:
                r = requests.request(
                    yontem, f"{self.url}{yol}", json=govde, timeout=60,
                    headers={"Authorization": f"Bearer {self.anahtar}"},
                )
                if r.status_code >= 500:
                    raise RuntimeError(f"kapı {r.status_code}")
                r.raise_for_status()
                return r.json()
            except Exception as e:  # noqa: BLE001
                son_hata = e
                time.sleep(2 * (deneme + 1))
        raise RuntimeError(f"Kapıya ulaşılamadı: {son_hata}")

    def durum(self) -> dict:
        return self._istek("GET", "/durum")

    def nabiz(self, agent: str, basarili: bool, gorev: str = "", ozet: str = "") -> None:
        self._istek("POST", "/nabiz", {"agent": agent, "basarili": basarili, "gorev": gorev, "ozet": ozet})

    def gorsel_yukle(self, jpeg: bytes) -> str:
        """Görseli kapıya yükler; herkese açık (tahmin edilemez) adresini döner."""
        import base64
        return self._istek("POST", "/gorsel", {"veri_b64": base64.b64encode(jpeg).decode()})["url"]

    # Blog kanalları (Blogger/WordPress/Tumblr): kalıcı anahtarlar kapıda şifreli durur; buraya sadece
    # hangi kanalların bağlı olduğu ve yayın anında kısa ömürlü erişim anahtarı gelir.
    def kanal_liste(self) -> dict:
        return self._istek("GET", "/kanal/liste")

    def kanal_jeton(self, marka: str, kanal: str) -> dict:
        if not self.url or not self.anahtar:
            raise RuntimeError("KAPI_URL veya KAPI_SECRET tanımlı değil")
        r = requests.post(f"{self.url}/kanal/jeton", json={"marka": marka, "kanal": kanal}, timeout=60,
                          headers={"Authorization": f"Bearer {self.anahtar}"})
        v = r.json() if r.headers.get("content-type", "").startswith("application/json") else {}
        if r.status_code != 200 or not v.get("erisim"):
            raise RuntimeError(f"{kanal} erişim anahtarı alınamadı: {v.get('hata') or r.status_code}")
        return v

    # ChatGPT (Codex) oturumu: şifreli auth.json ve eşzamanlı kullanım kilidi
    def codex_auth_getir(self) -> str:
        return self._istek("GET", "/codex/auth").get("veri") or ""

    def codex_auth_kaydet(self, sifreli: str) -> None:
        self._istek("POST", "/codex/auth", {"veri": sifreli})

    def codex_kilit(self, sahip: str) -> bool:
        return bool(self._istek("POST", "/codex/kilit", {"sahip": sahip}).get("ok"))

    def codex_kilit_birak(self, sahip: str) -> None:
        try:
            self._istek("POST", "/codex/kilit-birak", {"sahip": sahip})
        except Exception:  # noqa: BLE001
            pass

    def onay_olustur(self, govde: dict) -> str:
        return self._istek("POST", "/onay", govde)["id"]

    def onay_getir(self, onay_id: str) -> dict:
        return self._istek("GET", f"/onay/{onay_id}")

    def onay_sonuc(self, onay_id: str, durum: str, aciklama: str = "") -> None:
        self._istek("POST", f"/onay/{onay_id}/sonuc", {"durum": durum, "aciklama": aciklama})


# ---------------------------------------------------------------------------
# Telegram (doğrudan; kapıdan bağımsız, böylece kapı çökse bile alarm gider)
# ---------------------------------------------------------------------------
def parcala(metin: str, boyut: int = 3900) -> list[str]:
    metin = metin.strip() or "(boş mesaj)"
    parcalar: list[str] = []
    while len(metin) > boyut:
        kes = metin.rfind("\n", 0, boyut)
        if kes < boyut // 2:
            kes = boyut
        parcalar.append(metin[:kes].rstrip())
        metin = metin[kes:].lstrip("\n")
    parcalar.append(metin)
    return parcalar


def telegram_gonder(metin: str) -> bool:
    jeton = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat = os.environ.get("TELEGRAM_CHAT_ID")
    if not jeton or not chat:
        print("[telegram] jeton/chat tanımlı değil, mesaj yazdırılıyor:\n" + metin)
        return False
    basarili = True
    for parca in parcala(metin):
        try:
            r = requests.post(
                f"https://api.telegram.org/bot{jeton}/sendMessage",
                json={"chat_id": chat, "text": parca, "disable_web_page_preview": True},
                timeout=20,
            )
            basarili = basarili and r.ok
        except Exception as e:  # noqa: BLE001
            print(f"[telegram] gönderilemedi: {e}", file=sys.stderr)
            basarili = False
    return basarili


# ---------------------------------------------------------------------------
# Günlük ve git
# ---------------------------------------------------------------------------
def gunluk_yaz(kayit: dict) -> Path:
    z = zaman_bilgisi()
    yol = GUNLUK / z["tarih"] / f"{z['damga']}-{kayit.get('agent', 'bilinmeyen')}-{kayit.get('tur', 'is')}.json"
    kayit = {"zaman": f"{z['tarih']} {z['saat']}", **kayit}
    json_yaz(yol, kayit)
    return yol


def git(*arg: str, kontrol: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *arg], cwd=KOK, capture_output=True, text=True, check=kontrol)


def degisen_dosyalar() -> list[str]:
    cikti = git("status", "--porcelain", "--untracked-files=all").stdout
    yollar = []
    for satir in cikti.splitlines():
        yol = satir[3:]
        if " -> " in yol:
            yol = yol.split(" -> ", 1)[1]
        yollar.append(yol.strip('"'))
    return yollar


def izinsiz_degisiklikleri_geri_al(izinli_onekler: list[str]) -> list[str]:
    """İzin verilen klasörler dışındaki bütün değişiklikleri geri alır."""
    geri_alinan = []
    for yol in degisen_dosyalar():
        if yol.startswith("calisma/") or any(yol.startswith(o) for o in izinli_onekler):
            continue
        izli = git("ls-files", "--error-unmatch", yol, kontrol=False).returncode == 0
        if izli:
            git("checkout", "--", yol, kontrol=False)
        else:
            try:
                (KOK / yol).unlink()
            except (FileNotFoundError, IsADirectoryError):
                pass
        geri_alinan.append(yol)
    return geri_alinan


def kaydet_ve_gonder(mesaj: str, yollar: list[str]) -> bool:
    """Değişiklikleri commit'leyip push eder; çakışmada 4 kez yeniden dener."""
    if not (KOK / ".git").exists():
        return False
    git("config", "user.name", "Agent Merkezi", kontrol=False)
    git("config", "user.email", "agent-merkezi@users.noreply.github.com", kontrol=False)
    git("add", "--", *yollar, kontrol=False)
    if git("diff", "--cached", "--quiet", kontrol=False).returncode == 0:
        return True  # değişiklik yok
    git("commit", "-m", mesaj, kontrol=False)
    if not git("remote", kontrol=False).stdout.strip():
        return True  # yerel deneme: uzak depo yok
    son_hata = ""
    for deneme in range(6):
        p = git("push", kontrol=False)
        if p.returncode == 0:
            return True
        son_hata = (p.stderr or p.stdout or "").strip()[-400:]
        r = git("pull", "--rebase", "--autostash", kontrol=False)
        if r.returncode != 0:
            # Gerçek çakışma (aynı anda çalışan başka bir iş aynı satırları değiştirmiş). Yarım rebase'i geri al ve
            # bu kez çakışan parçalarda BU işin değişikliğini koruyarak yeniden dene — iş sessizce kaybolmasın
            # (15.12.2026: paralel blog işlerinin kaydı çakışmada sessizce düşmüştü).
            son_hata = (r.stderr or r.stdout or "").strip()[-400:]
            git("rebase", "--abort", kontrol=False)
            if git("pull", "--rebase", "--autostash", "-X", "theirs", kontrol=False).returncode != 0:
                git("rebase", "--abort", kontrol=False)
        time.sleep(2 + deneme * 3)
    print(f"[kaydet] GÖNDERİLEMEDİ: {mesaj}\n{son_hata}", file=sys.stderr)
    return False


def github_dagit(olay: str, yuk: dict) -> bool:
    """Aynı depoda yeni bir iş başlatır (Yönetici başka bir agent'ı tetiklerken)."""
    depo = os.environ.get("GITHUB_REPOSITORY")
    jeton = os.environ.get("GITHUB_TOKEN")
    if not depo or not jeton:
        return False
    r = requests.post(
        f"https://api.github.com/repos/{depo}/dispatches",
        json={"event_type": olay, "client_payload": yuk},
        headers={"Authorization": f"Bearer {jeton}", "Accept": "application/vnd.github+json"},
        timeout=20,
    )
    return r.status_code == 204


def claude_ortami() -> dict:
    """Claude'a verilecek ortam: gizli anahtarlar çıkarılmış."""
    return {k: v for k, v in os.environ.items() if k not in GIZLI_DEGISKENLER}


# ---------------------------------------------------------------------------
# Komut satırı: `python3 araclar/ortak.py alarm "mesaj"` ve `... dogrula`
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "alarm":
        telegram_gonder(sys.argv[2])
    elif len(sys.argv) >= 2 and sys.argv[1] == "dogrula":
        h = agents_dogrula(agents_yukle())
        if h:
            print("agents.json HATALI:\n- " + "\n- ".join(h))
            sys.exit(1)
        print("agents.json geçerli.")
    else:
        print("Kullanım: ortak.py alarm <mesaj> | ortak.py dogrula")
        sys.exit(2)
