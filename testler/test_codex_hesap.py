"""ChatGPT hesabıyla (Codex) görsel üretimi: sahte `codex` programıyla, ağ ve hesap olmadan test."""
import io
import json
import os
import stat
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "araclar"))

import codex_hesap as ch  # noqa: E402

AUTH = {"auth_mode": "chatgpt", "tokens": {"access_token": "a", "refresh_token": "r1", "id_token": "i"},
        "last_refresh": "2026-11-01T00:00:00Z"}


class SahteKapi:
    def __init__(self, auth=None):
        self.auth = ch.sifrele(json.dumps(auth).encode()) if auth else ""
        self.kilit = None
        self.kayit_sayisi = 0

    def codex_auth_getir(self):
        return self.auth

    def codex_auth_kaydet(self, v):
        self.auth, self.kayit_sayisi = v, self.kayit_sayisi + 1

    def codex_kilit(self, sahip):
        if self.kilit and self.kilit != sahip:
            return False
        self.kilit = sahip
        return True

    def codex_kilit_birak(self, sahip):
        if self.kilit == sahip:
            self.kilit = None


@pytest.fixture(autouse=True)
def sir(monkeypatch, tmp_path):
    monkeypatch.setenv("KAPI_SECRET", "test-sirri")
    monkeypatch.setattr(ch.o, "CALISMA", tmp_path)


def _png():
    from PIL import Image
    b = io.BytesIO()
    Image.new("RGB", (8, 12)).save(b, "PNG")
    return b.getvalue()


@pytest.fixture
def sahte_codex(tmp_path, monkeypatch):
    """PATH'e sahte codex: istemi ve ortamı kaydeder, sonuc.png yazar, auth.json'u 'yeniler'."""
    bin_ = tmp_path / "bin"
    bin_.mkdir()
    kayit = tmp_path / "codex-kayit.json"
    betik = bin_ / "codex"
    betik.write_text(f"""#!/usr/bin/env python3
import json, os, sys, shutil
from pathlib import Path
home = Path(os.environ["CODEX_HOME"])
a = json.loads((home / "auth.json").read_text())
a["tokens"]["refresh_token"] = "r2"
(home / "auth.json").write_text(json.dumps(a))
args = sys.argv[1:]
gorseller = [args[i + 1] for i, x in enumerate(args) if x == "-i"]
json.dump({{"args": args, "istem": sys.stdin.read(), "anahtar_var": "OPENAI_API_KEY" in os.environ,
           "kapi_sirri_var": "KAPI_SECRET" in os.environ, "gorseller": gorseller}}, open({str(kayit)!r}, "w"))
shutil.copy(gorseller[-1], "sonuc.png")
""")
    betik.chmod(betik.stat().st_mode | stat.S_IEXEC)
    monkeypatch.setenv("PATH", f"{bin_}{os.pathsep}{os.environ['PATH']}")
    return kayit


def test_sifreleme_gidip_gelir_ve_baska_sirle_acilmaz(monkeypatch):
    s = ch.sifrele(b"gizli")
    assert b"gizli" not in s.encode() and ch.coz(s) == b"gizli"
    monkeypatch.setenv("KAPI_SECRET", "baska")
    with pytest.raises(Exception):
        ch.coz(s)


def test_auth_gecerlilik():
    assert ch.auth_gecerli_mi(json.dumps(AUTH).encode())
    assert not ch.auth_gecerli_mi(json.dumps({"auth_mode": "apikey", "OPENAI_API_KEY": "x"}).encode())


def test_bagli_degilse_anlasilir_hata_ve_kilit_birakilir():
    k = SahteKapi()
    with pytest.raises(RuntimeError, match="chatgpt_bagla"):
        with ch.Oturum(k):
            pass
    assert k.kilit is None


def test_gorsel_uretilir_yenilenen_oturum_geri_yazilir(sahte_codex, monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-ucretli")
    k = SahteKapi(AUTH)
    png = _png()
    sonuc = ch.gorsel_uret("Make a post.", [b"sablon", png], k)
    assert sonuc == png
    kayit = json.loads(Path(sahte_codex).read_text())
    assert "$imagegen" in kayit["istem"] and "Make a post." in kayit["istem"]
    assert len(kayit["gorseller"]) == 2 and "--sandbox" in kayit["args"]
    assert not kayit["anahtar_var"], "ücretli API anahtarı Codex'e verilmemeli"
    assert not kayit["kapi_sirri_var"], "kapı sırrı Codex'e verilmemeli"
    assert k.kayit_sayisi == 1 and json.loads(ch.coz(k.auth))["tokens"]["refresh_token"] == "r2"
    assert k.kilit is None


def test_kilit_doluysa_bekler_ve_vazgecer():
    k = SahteKapi(AUTH)
    k.kilit = "baska-is"
    with pytest.raises(RuntimeError, match="kilit"):
        with ch.Oturum(k, bekle_sn=0):
            pass
