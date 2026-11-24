"""Patronun ChatGPT hesabı (abonelik) ile bulutta görsel üretimi — Codex CLI üzerinden, EK ÜCRET YOK.

OpenAI'nin resmî Codex aracı ChatGPT hesabıyla giriş yapar; içindeki görsel üretimi ayrı ücret almaz,
ChatGPT planının Codex kullanım hakkından düşer (Free planda yok; Plus ve üstünde var).
Resmî yöntem: "Maintain Codex account auth in CI/CD" — auth.json güvenli yerde saklanır, her çalışmada
geri yüklenir, Codex gerekirse yeniler, yenilenmiş dosya geri yazılır.

Güvenli saklama: auth.json, KAPI_SECRET'ten türetilen anahtarla AES-GCM ile ŞİFRELENİP kontrol kapısında
(Cloudflare KV) tutulur. Depoya, loglara, Telegram'a, Claude'a asla düşmez.
Aynı anda iki iş aynı dosyayı kullanmasın diye kapıda kilit alınır (OpenAI uyarısı: eşzamanlı kullanma).

Bağlama (bir kere, telefondan): Telegram'a /chatgpt_bagla → GitHub'da `codex login --device-auth` çalışır,
giriş linki ve tek kullanımlık kod Telegram'a gelir → patron linki açıp ChatGPT hesabıyla girer, kodu yazar.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
import uuid
from pathlib import Path

import ortak as o

ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


# ---------------------------------------------------------------------------
# Şifreleme ve kapıda saklama
# ---------------------------------------------------------------------------
def _anahtar() -> bytes:
    sir = os.environ.get("KAPI_SECRET", "")
    if not sir:
        raise RuntimeError("KAPI_SECRET yok")
    return hashlib.sha256(f"{sir}:codex-auth:v1".encode()).digest()


def sifrele(veri: bytes) -> str:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    nonce = os.urandom(12)
    return base64.b64encode(nonce + AESGCM(_anahtar()).encrypt(nonce, veri, b"codex")).decode()


def coz(metin: str) -> bytes:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    ham = base64.b64decode(metin)
    return AESGCM(_anahtar()).decrypt(ham[:12], ham[12:], b"codex")


def auth_gecerli_mi(veri: bytes) -> bool:
    try:
        d = json.loads(veri)
    except Exception:  # noqa: BLE001
        return False
    return str(d.get("auth_mode", "")).lower() in ("chatgpt", "chatgptauthtokens") and bool(
        (d.get("tokens") or {}).get("refresh_token"))


def bagli_mi(kapi) -> bool:
    try:
        return bool(kapi.codex_auth_getir())
    except Exception:  # noqa: BLE001
        return False


class Oturum:
    """with Oturum(kapi) as home: ... → kilit al, auth.json'u geçici CODEX_HOME'a koy, sonra geri yaz, kilidi bırak."""

    def __init__(self, kapi, bekle_sn: int = 600):
        self.kapi, self.bekle_sn, self.sahip = kapi, bekle_sn, uuid.uuid4().hex
        self.home: Path | None = None

    def __enter__(self) -> Path:
        bas = time.time()
        while not self.kapi.codex_kilit(self.sahip):
            if time.time() - bas > self.bekle_sn:
                raise RuntimeError("ChatGPT hesabı başka bir işte kullanılıyor (kilit), sonra tekrar denenecek")
            time.sleep(20)
        try:
            sifreli = self.kapi.codex_auth_getir()
            if not sifreli:
                raise RuntimeError("ChatGPT hesabı bağlı değil. Telegram'a /chatgpt_bagla yazın.")
            veri = coz(sifreli)
            self.home = Path(tempfile.mkdtemp(prefix="codex-home-"))
            os.chmod(self.home, 0o700)
            (self.home / "config.toml").write_text('cli_auth_credentials_store = "file"\n', encoding="utf-8")
            yol = self.home / "auth.json"
            yol.write_bytes(veri)
            os.chmod(yol, 0o600)
            self._ilk = veri
            return self.home
        except Exception:
            self.kapi.codex_kilit_birak(self.sahip)
            raise

    def __exit__(self, *exc):
        try:
            if self.home and (self.home / "auth.json").exists():
                yeni = (self.home / "auth.json").read_bytes()
                # Codex yenilediyse (ya da her durumda) güncel dosyayı geri yaz — OpenAI'nin önerdiği "write back".
                if auth_gecerli_mi(yeni) and yeni != self._ilk:
                    self.kapi.codex_auth_kaydet(sifrele(yeni))
        finally:
            self.kapi.codex_kilit_birak(self.sahip)
            if self.home:
                shutil.rmtree(self.home, ignore_errors=True)
        return False


def codex_ortami(home: Path) -> dict:
    env = o.claude_ortami()  # gizliler (KAPI_SECRET, OPENAI_API_KEY, ...) zaten çıkarılmış
    env.pop("OPENAI_API_KEY", None)  # API anahtarı ASLA: ücretli API'ye düşmesin, plan kullanılsın
    env["CODEX_HOME"] = str(home)
    return env


# ---------------------------------------------------------------------------
# Görsel üretimi
# ---------------------------------------------------------------------------
CODEX_ISTEMI = """$imagegen Use ONLY the built-in image generation tool (no API calls, no scripts, no downloads).
{referans}
{istem}
Generate exactly ONE image, vertical portrait (1024x1536 or closest 2:3/4:5). Then save the final image file as
./sonuc.png in the current working directory. Do nothing else. Do not edit or create any other file."""


def gorsel_uret(istem: str, gorseller: list[bytes], kapi, zaman_asimi_sn: int = 900) -> bytes:
    """Codex (ChatGPT hesabı) ile görsel üretir, PNG baytlarını döner."""
    if not shutil.which("codex"):
        raise RuntimeError("Codex CLI kurulu değil (npm install -g @openai/codex)")
    is_klasoru = Path(tempfile.mkdtemp(prefix="codex-is-", dir=o.CALISMA))
    yollar = []
    for i, g in enumerate(gorseller, 1):
        p = is_klasoru / f"referans-{i}.png"
        p.write_bytes(g)
        yollar.append(p)
    if len(yollar) == 2:
        referans = ("Attached images: the FIRST attached image is the brand style reference (logo, colors, ad layout), "
                    "the SECOND is the real product photo: use it ONLY for the small application inset; "
                    "keep the central hero zone EMPTY (the real photo is placed there afterwards).")
    else:
        referans = "The attached image is the real product photo."
    komut = ["codex", "exec", "--skip-git-repo-check", "--ephemeral", "--sandbox", "workspace-write",
             "-C", str(is_klasoru), "-o", str(is_klasoru / "son-mesaj.txt")]
    for p in yollar:
        komut += ["-i", str(p)]
    komut.append("-")
    with Oturum(kapi) as home:
        r = subprocess.run(komut, input=CODEX_ISTEMI.format(referans=referans, istem=istem), cwd=is_klasoru,
                           capture_output=True, text=True, timeout=zaman_asimi_sn, env=codex_ortami(home))
        sonuc = is_klasoru / "sonuc.png"
        if not sonuc.exists():
            adaylar = sorted((home / "generated_images").rglob("*.png"), key=lambda p: p.stat().st_mtime) \
                if (home / "generated_images").exists() else []
            if adaylar:
                sonuc = adaylar[-1]
        if not sonuc.exists():
            hata = ANSI.sub("", (r.stderr or "") + (r.stdout or ""))
            if "usage_limit" in hata or "429" in hata:
                raise RuntimeError("ChatGPT planının Codex kullanım hakkı doldu (limit yenilenince tekrar denenecek)")
            if "401" in hata or ("refresh" in hata.lower() and "fail" in hata.lower()):
                raise RuntimeError("ChatGPT oturumu geçersiz. Telegram'a /chatgpt_bagla yazıp yeniden bağlayın.")
            raise RuntimeError("Codex görsel üretemedi: " + hata.strip()[-300:])
        return sonuc.read_bytes()


# ---------------------------------------------------------------------------
# Bağlama (cihaz kodu ile giriş) — /chatgpt_bagla
# ---------------------------------------------------------------------------
def giris(kapi, bekle_sn: int = 900) -> int:
    if not shutil.which("codex"):
        o.telegram_gonder("❌ Codex CLI kurulu değil, bağlantı yapılamadı.")
        return 1
    home = Path(tempfile.mkdtemp(prefix="codex-giris-"))
    os.chmod(home, 0o700)
    (home / "config.toml").write_text('cli_auth_credentials_store = "file"\n', encoding="utf-8")
    p = subprocess.Popen(["codex", "login", "--device-auth"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         text=True, env=codex_ortami(home))
    satirlar: list[str] = []
    gonderildi = False
    bas = time.time()
    try:
        for satir in p.stdout:  # type: ignore[union-attr]
            temiz = ANSI.sub("", satir).strip()
            if temiz:
                satirlar.append(temiz)
            link = next((m for s in satirlar for m in re.findall(r"https://\S+", s)), None)
            kod = next((m for s in satirlar for m in re.findall(r"\b[A-Z0-9]{4,5}-[A-Z0-9]{4,5}\b", s)), None)
            if not gonderildi and link and kod:
                o.telegram_gonder(
                    "🔗 ChatGPT hesabını bağlama (bir kere yapılır)\n"
                    f"1. Bu linki aç: {link}\n"
                    "2. Kendi ChatGPT hesabınla giriş yap.\n"
                    f"3. Şu kodu yaz: {kod}\n"
                    "Kod 15 dakika geçerli. Bu kodu kimseyle paylaşma.\n"
                    "Link açılmazsa: ChatGPT → Ayarlar → Güvenlik → 'Codex için cihaz kodu ile giriş'i aç, sonra tekrar /chatgpt_bagla yaz.")
                gonderildi = True
            if time.time() - bas > bekle_sn:
                break
        p.wait(timeout=max(5, bekle_sn - (time.time() - bas)))
    except Exception:  # noqa: BLE001
        p.kill()
    try:
        yol = home / "auth.json"
        if p.returncode == 0 and yol.exists() and auth_gecerli_mi(yol.read_bytes()):
            kapi.codex_auth_kaydet(sifrele(yol.read_bytes()))
            o.telegram_gonder("✅ ChatGPT hesabın bağlandı. Sosyal medya görselleri artık bilgisayarın kapalıyken de "
                              "ChatGPT ile üretilecek (ek ücret yok, planının kullanım hakkından düşer).")
            return 0
        if not gonderildi:
            o.telegram_gonder("❌ Giriş linki alınamadı. Ayrıntı: " + " | ".join(satirlar[-4:])[:400])
        else:
            o.telegram_gonder("⌛ Bağlantı tamamlanmadı (süre doldu ya da giriş yapılmadı). Tekrar /chatgpt_bagla yazabilirsin.")
        return 1
    finally:
        shutil.rmtree(home, ignore_errors=True)
