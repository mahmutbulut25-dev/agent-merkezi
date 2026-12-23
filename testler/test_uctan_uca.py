"""Uçtan uca testler: gerçek çalıştırıcı, sahte Claude, sahte kontrol kapısı, geçici git deposu."""
import json
import os
import shutil
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parent.parent

SAHTE_CLAUDE = r'''#!/usr/bin/env python3
import json, os, re, sys
from pathlib import Path
istem = sys.stdin.read()
ad = re.search(r"kod adı: ([a-z0-9-]+)", istem).group(1)
Path(os.environ["FAKE_KAYIT"]).write_text(json.dumps({
    "kapi_secret_gorunur": "KAPI_SECRET" in os.environ,
    "meta_gorunur": "META_HESAPLAR" in os.environ,
    "istem": istem, "argv": sys.argv[1:],
}))
s = os.environ.get("FAKE_SENARYO", "")
if s == "hata":
    print(json.dumps({"type": "result", "subtype": "error_during_execution", "is_error": True, "result": "bir şey oldu"}))
    sys.exit(0)
if s in ("onay", "onay_ve_izinsiz", "onay_yanlis_fiyat", "onay_duzeltilir"):
    Path("calisma/veri").mkdir(parents=True, exist_ok=True)
    Path("calisma/veri/katalog-ambalajshop.json").write_text(json.dumps({"marka": "ambalajshop", "katalog": {
        "https://ambalajshop.ro/urun/cutii-pizza": {"link": "https://ambalajshop.ro/urun/cutii-pizza",
            "baslik": "Cutii pizza 32 cm", "aciklama": "", "foto": "https://ambalajshop.ro/a.jpg",
            "varyantlar": [{"baslik": "Cutii pizza 32 cm 100 buc", "fiyat": "94.00 RON", "stokta": True}]}}}))
    yanlis = s == "onay_yanlis_fiyat" or (s == "onay_duzeltilir" and "OTOMATİK DÜZELTME" not in istem)
    metin = "Cutii pizza 32 cm, de la 90 RON (TVA inclus)" if yanlis else "Cutii pizza"
    Path("calisma/cikti/onaylar").mkdir(parents=True, exist_ok=True)
    Path("calisma/cikti/onaylar/p1.json").write_text(json.dumps({
        "baslik": "Pizza kutusu paylaşımı", "ozet": "Test", "icerik": "Text RO\n— TR: çeviri",
        "eylem": {"tur": "meta_paylas", "marka": "ambalajshop", "platformlar": ["facebook"],
                  "metin": metin, "foto_url": "https://ambalajshop.ro/a.jpg",
                  "urun_link": "https://ambalajshop.ro/urun/cutii-pizza", "gorsel_yazilari": []}}))
if s == "dogrudan_meta":
    Path("calisma/cikti/eylemler").mkdir(parents=True, exist_ok=True)
    Path("calisma/cikti/eylemler/x.json").write_text(json.dumps({"aciklama": "paylas", "eylem": {
        "tur": "meta_paylas", "marka": "ambalajshop", "platformlar": ["facebook"], "metin": "x"}}))
if s == "onay_ve_izinsiz":
    Path("CLAUDE.md").write_text("bozuldu")
    Path("araclar/kotu.py").write_text("print('x')")
    Path(f"hafiza/{ad}").mkdir(parents=True, exist_ok=True)
    Path(f"hafiza/{ad}/not.md").write_text("öğrendim")
if s.startswith("yetki"):
    k = json.loads(Path("config/agents.json").read_text())
    k["agents"]["sosyal-medya"]["seviye"] = 2
    Path("config/agents.json").write_text(json.dumps(k, ensure_ascii=False, indent=2))
print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "result": "✅ Rapor metni"}))
'''


class SahteKapi(BaseHTTPRequestHandler):
    durum = {"durduruldu": False}
    istekler: list = []
    onaylar: dict = {}

    def log_message(self, *a):
        pass

    def _yaz(self, veri, kod=200):
        govde = json.dumps(veri).encode()
        self.send_response(kod)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(govde)))
        self.end_headers()
        self.wfile.write(govde)

    def _govde(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}")

    def do_GET(self):
        assert self.headers.get("Authorization") == "Bearer test-sirri"
        SahteKapi.istekler.append(("GET", self.path, None))
        if self.path == "/durum":
            return self._yaz({**SahteKapi.durum, "bekleyen_onaylar": [], "nabizlar": {}})
        if self.path.startswith("/onay/"):
            return self._yaz(SahteKapi.onaylar[self.path.split("/")[2]])
        self._yaz({}, 404)

    def do_POST(self):
        g = self._govde()
        SahteKapi.istekler.append(("POST", self.path, g))
        if self.path == "/onay":
            return self._yaz({"id": "abcd1234"})
        self._yaz({"ok": True})


@pytest.fixture()
def kapi():
    SahteKapi.durum = {"durduruldu": False}
    SahteKapi.istekler = []
    SahteKapi.onaylar = {}
    sunucu = HTTPServer(("127.0.0.1", 0), SahteKapi)
    threading.Thread(target=sunucu.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{sunucu.server_port}"
    sunucu.shutdown()


@pytest.fixture()
def depo(tmp_path):
    hedef = tmp_path / "depo"
    shutil.copytree(KOK, hedef, ignore=shutil.ignore_patterns(".git", "calisma", "__pycache__", ".pytest_cache", "node_modules"))
    # testte ağa çıkan hazırlık komutlarını kapat
    k = json.loads((hedef / "config/agents.json").read_text())
    for a in k["agents"].values():
        a["hazirlik"] = []
        a.pop("patrona_sorma", None)  # onay akışı testleri; patrona_sorma ayrı testte açılır
    (hedef / "config/agents.json").write_text(json.dumps(k, ensure_ascii=False, indent=2))
    for komut in (["init", "-q", "-b", "main"], ["add", "-A"],
                  ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "ilk"]):
        subprocess.run(["git", *komut], cwd=hedef, check=True)
    bin_ = tmp_path / "bin"
    bin_.mkdir()
    (bin_ / "claude").write_text(SAHTE_CLAUDE)
    (bin_ / "claude").chmod(0o755)
    return hedef


def calistir(depo, kapi_url, olay_turu, yuk, senaryo="", tmp=None):
    olay = depo.parent / "olay.json"
    olay.write_text(json.dumps({"action": olay_turu, "client_payload": yuk}))
    kayit = depo.parent / "claude-kayit.json"
    env = {k: v for k, v in os.environ.items() if not k.startswith(("TELEGRAM", "GITHUB"))}
    env.update(
        PATH=f"{depo.parent / 'bin'}:{env['PATH']}", GITHUB_EVENT_NAME="repository_dispatch",
        GITHUB_EVENT_PATH=str(olay), KAPI_URL=kapi_url, KAPI_SECRET="test-sirri",
        META_HESAPLAR='{"x":1}', FAKE_SENARYO=senaryo, GORSEL_URETIMI="kapali", ONAY_TEKRAR_SN="0", FAKE_KAYIT=str(kayit),
    )
    r = subprocess.run([sys.executable, "araclar/calistir.py"], cwd=depo, env=env, capture_output=True, text=True, timeout=120)
    claude = json.loads(kayit.read_text()) if kayit.exists() else None
    if kayit.exists():
        kayit.unlink()
    return r, claude


def son_commit_dosyalari(depo):
    return subprocess.run(["git", "show", "--name-only", "--format=", "HEAD"], cwd=depo, capture_output=True, text=True).stdout


def test_onay_akisi_ve_guvenlik(depo, kapi):
    r, claude = calistir(depo, kapi, "agent-calistir", {"agent": "sosyal-medya", "gorev": "gunluk-taslaklar", "kaynak": "manuel"}, "onay_ve_izinsiz")
    assert r.returncode == 0, r.stderr
    # Claude gizli anahtarları görmedi
    assert claude["kapi_secret_gorunur"] is False and claude["meta_gorunur"] is False
    assert "Yetki seviyen: 1" in claude["istem"]
    # Onay kapıya gitti, eylem bozulmadan
    onay = [g for (y, p, g) in SahteKapi.istekler if p == "/onay"]
    assert len(onay) == 1 and onay[0]["eylem"]["metin"] == "Cutii pizza" and onay[0]["agent"] == "sosyal-medya"
    # İzinsiz değişiklikler geri alındı, izinli hafıza kaydedildi
    assert (depo / "CLAUDE.md").read_text() != "bozuldu"
    assert not (depo / "araclar/kotu.py").exists()
    assert (depo / "hafiza/sosyal-medya/not.md").exists()
    dosyalar = son_commit_dosyalari(depo)
    assert "hafiza/sosyal-medya/not.md" in dosyalar and "hafiza/gunluk/" in dosyalar
    assert "Onayınıza sunuldu" in r.stdout and "geri alındı" in r.stdout


def test_seviye0_onay_sunamaz(depo, kapi):
    r, _ = calistir(depo, kapi, "agent-calistir", {"agent": "site-sagligi", "gorev": "gunluk-kontrol", "kaynak": "manuel"}, "onay")
    assert r.returncode == 0, r.stderr
    assert not [p for (_, p, _) in SahteKapi.istekler if p == "/onay"]
    assert "seviye 0 onay sunamaz" in r.stdout


def test_durdurulmus_sistemde_takvim_calismaz(depo, kapi):
    SahteKapi.durum = {"durduruldu": True}
    r, claude = calistir(depo, kapi, "agent-calistir", {"agent": "site-sagligi", "gorev": "gunluk-kontrol", "kaynak": "takvim"})
    assert r.returncode == 0 and claude is None
    assert "atlandi" in son_commit_dosyalari(depo)


def test_pasif_agent_takvimle_calismaz(depo, kapi):
    r, claude = calistir(depo, kapi, "agent-calistir", {"agent": "dagitim", "gorev": "x", "kaynak": "takvim"})
    assert r.returncode == 0 and claude is None


def test_takvimli_calisma_nabiz_gonderir(depo, kapi):
    r, _ = calistir(depo, kapi, "agent-calistir", {"agent": "yonetici", "gorev": "brifing", "kaynak": "takvim"})
    assert r.returncode == 0, r.stderr
    nabiz = [g for (_, p, g) in SahteKapi.istekler if p == "/nabiz"]
    assert nabiz and nabiz[0]["agent"] == "yonetici" and nabiz[0]["basarili"] is True


def test_yonetici_izinsiz_yetki_yukseltemez(depo, kapi):
    r, _ = calistir(depo, kapi, "agent-calistir", {"agent": "yonetici", "gorev": "brifing", "kaynak": "takvim"}, "yetki")
    k = json.loads((depo / "config/agents.json").read_text())
    assert k["agents"]["sosyal-medya"]["seviye"] == 1
    assert "yetki yükseltmeye çalıştı" in r.stdout


def test_patron_isterse_yetki_degisir(depo, kapi):
    r, claude = calistir(depo, kapi, "mesaj", {"metin": "sosyal medyayı seviye 2 yap"}, "yetki")
    assert "PATRONUN TELEGRAM MESAJI" in claude["istem"]
    k = json.loads((depo / "config/agents.json").read_text())
    assert k["agents"]["sosyal-medya"]["seviye"] == 2
    assert "Ayar değişikliği" in r.stdout and "1 → 2" in r.stdout
    assert "config/agents.json" in son_commit_dosyalari(depo)


def test_onaylanan_is_uygulanir_ve_ogrenilir(depo, kapi):
    SahteKapi.onaylar["abcd1234"] = {"id": "abcd1234", "agent": "blog-yazari", "baslik": "Blog taslağı",
                                     "durum": "onaylandi", "eylem": {"tur": "bilgi"}}
    r, _ = calistir(depo, kapi, "onay-sonucu", {"onay_id": "abcd1234", "karar": "evet"})
    assert r.returncode == 0, r.stderr
    sonuc = [g for (_, p, g) in SahteKapi.istekler if p == "/onay/abcd1234/sonuc"]
    assert sonuc and sonuc[0]["durum"] == "uygulandi"
    gb = (depo / "hafiza/blog-yazari/geri-bildirim.jsonl").read_text()
    assert '"karar": "onaylandi"' in gb


def test_onaylanmamis_kayit_uygulanmaz(depo, kapi):
    SahteKapi.onaylar["abcd1234"] = {"id": "abcd1234", "agent": "x", "baslik": "B", "durum": "bekliyor", "eylem": {"tur": "bilgi"}}
    r, _ = calistir(depo, kapi, "onay-sonucu", {"onay_id": "abcd1234", "karar": "evet"})
    assert r.returncode == 1 and "onaylı görünmüyor" in r.stdout


def test_patrona_sorma_taslagi_duzeltilecege_koyar(depo, kapi):
    k = json.loads((depo / "config/agents.json").read_text())
    k["agents"]["sosyal-medya"]["patrona_sorma"] = True
    # Depoda o gün gerçekten bekleyen taslak olabilir; test kendi taslağını saysın.
    shutil.rmtree(depo / "hafiza/sosyal-medya/duzeltilecek", ignore_errors=True)
    (depo / "config/agents.json").write_text(json.dumps(k, ensure_ascii=False, indent=2))
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qam", "ayar"], cwd=depo, check=True)
    r, _ = calistir(depo, kapi, "agent-calistir", {"agent": "sosyal-medya", "gorev": "gunluk-taslaklar", "kaynak": "manuel"}, "onay_ve_izinsiz")
    assert r.returncode == 0, r.stderr
    # Patrona onay GİTMEDİ; taslak bir sonraki çalışmada düzeltilmek üzere agent'ın klasörüne kondu
    assert not [p for (_, p, _) in SahteKapi.istekler if p == "/onay"]
    kondu = list((depo / "hafiza/sosyal-medya/duzeltilecek").glob("*.json"))
    assert len(kondu) == 1 and json.loads(kondu[0].read_text())["eylem"]["metin"] == "Cutii pizza"


def test_duzeltme_notu_agenta_gider(depo, kapi):
    SahteKapi.onaylar["abcd1234"] = {"id": "abcd1234", "agent": "sosyal-medya", "baslik": "Paylaşım",
                                     "icerik": "eski metin", "durum": "duzeltiliyor", "eylem": {"tur": "bilgi"}}
    r, claude = calistir(depo, kapi, "onay-sonucu", {"onay_id": "abcd1234", "karar": "duzelt", "not": "daha kısa olsun"}, "onay")
    assert r.returncode == 0, r.stderr
    assert "DÜZELTME İSTENDİ" in claude["istem"] and "daha kısa olsun" in claude["istem"]
    assert "duzeltme-istendi" in (depo / "hafiza/sosyal-medya/geri-bildirim.jsonl").read_text()
    assert [p for (_, p, _) in SahteKapi.istekler if p == "/onay"]


def test_claude_hatasi_bildirilir(depo, kapi):
    r, _ = calistir(depo, kapi, "agent-calistir", {"agent": "yonetici", "gorev": "brifing", "kaynak": "takvim"}, "hata")
    assert "❌" in r.stdout and "hata verdi" in r.stdout
    nabiz = [g for (_, p, g) in SahteKapi.istekler if p == "/nabiz"]
    assert nabiz and nabiz[0]["basarili"] is False


def test_kapiya_ulasilamazsa_is_yapilmaz(depo):
    r, claude = calistir(depo, "http://127.0.0.1:9", "agent-calistir", {"agent": "yonetici", "gorev": "brifing", "kaynak": "takvim"})
    assert r.returncode == 1 and claude is None and "güvenlik için" in r.stdout


def test_bekci_yanlis_fiyatli_taslagi_patrona_gondermez(depo, kapi):
    r, _ = calistir(depo, kapi, "agent-calistir", {"agent": "sosyal-medya", "gorev": "gunluk-taslaklar"}, "onay_yanlis_fiyat")
    assert r.returncode == 0, r.stderr
    assert not [p for (_, p, _) in SahteKapi.istekler if p == "/onay"]
    gb = (depo / "hafiza/sosyal-medya/geri-bildirim.jsonl").read_text()
    assert "bekci-reddetti" in gb and "90" in gb


def test_bekci_reddi_ajana_bir_kez_otomatik_duzelttirilir(depo, kapi):
    r, claude = calistir(depo, kapi, "agent-calistir", {"agent": "sosyal-medya", "gorev": "gunluk-taslaklar"}, "onay_duzeltilir")
    assert r.returncode == 0, r.stderr
    assert "OTOMATİK DÜZELTME TURU" in claude["istem"] and "90" in claude["istem"]
    assert [p for (_, p, _) in SahteKapi.istekler if p == "/onay"]


def test_gorselsiz_taslak_onaya_gitmez(depo, kapi):
    """Patron kesin talimatı: ChatGPT çerçeveli görseli üretilemeyen taslak onaya gönderilmez."""
    olay = depo.parent / "olay.json"
    olay.write_text(json.dumps({"action": "agent-calistir", "client_payload": {"agent": "sosyal-medya", "gorev": "g"}}))
    env = {k: v for k, v in os.environ.items() if not k.startswith(("TELEGRAM", "GITHUB"))}
    env.update(PATH=f"{depo.parent / 'bin'}:{env['PATH']}", GITHUB_EVENT_NAME="repository_dispatch",
               GITHUB_EVENT_PATH=str(olay), KAPI_URL=kapi, KAPI_SECRET="test-sirri", META_HESAPLAR='{"x":1}',
               FAKE_SENARYO="onay", FAKE_KAYIT=str(depo.parent / "k.json"))
    r = subprocess.run([sys.executable, "araclar/calistir.py"], cwd=depo, env=env, capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr
    assert not [p for (_, p, _) in SahteKapi.istekler if p == "/onay"]
    gunluk = "".join(f.read_text() for f in (depo / "hafiza/gunluk").rglob("*sosyal-medya-calisma.json"))
    assert "görsel üretilemedi" in gunluk


def test_blog_yazari_ayni_gun_iki_kez_yazmaz(depo, kapi):
    sys.path.insert(0, str(KOK / "araclar"))
    import ortak
    bugun = ortak.zaman_bilgisi()["tarih"]
    d = depo / "hafiza/blog-yazari"
    d.mkdir(parents=True, exist_ok=True)
    (d / "yazilanlar.jsonl").write_text(json.dumps({"tarih": bugun, "marka": "emmar", "slug": "x"}) + "\n")
    r, claude = calistir(depo, kapi, "agent-calistir", {"agent": "blog-yazari", "gorev": "blog-emmar", "kaynak": "takvim"})
    assert r.returncode == 0 and claude is None
    r, claude = calistir(depo, kapi, "agent-calistir", {"agent": "blog-yazari", "gorev": "blog-ferroshop", "kaynak": "takvim"})
    assert r.returncode == 0 and claude is not None


def test_dogrudan_eylem_turu_agent_bazinda_sinirli(depo, kapi):
    a = json.loads((depo / "config/agents.json").read_text())
    a["agents"]["seo-analist"]["seviye"] = 2
    a["agents"]["seo-analist"]["dogrudan_eylemler"] = ["bilgi"]
    (depo / "config/agents.json").write_text(json.dumps(a))
    r, claude = calistir(depo, kapi, "agent-calistir", {"agent": "seo-analist", "gorev": "test", "kaynak": "manuel"},
                         senaryo="dogrudan_meta")
    assert "doğrudan uygulanamaz" in r.stdout, r.stdout + r.stderr
    assert "Doğrudan uygulayabileceğin eylem türleri SADECE: bilgi" in claude["istem"]
