"""Blog editörü: patrona giden blog taslağının başına editör kararı yazılır."""
import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK / "araclar"))

import calistir  # noqa: E402


def _taslak(tmp_path, monkeypatch):
    cikti = tmp_path / "cikti"
    (cikti / "onaylar").mkdir(parents=True)
    monkeypatch.setattr(calistir.o, "CIKTI", cikti)
    f = cikti / "onaylar" / "b1.json"
    f.write_text(json.dumps({"baslik": "X", "ozet": "özet", "eylem": {
        "tur": "kanal_paylas", "marka": "emmar", "kanal": "blogger", "baslik": "Ghid", "metin": "<p>text</p>"}}))
    (cikti / "onaylar" / "m1.json").write_text(json.dumps({"eylem": {"tur": "meta_paylas"}}))
    return f


def test_sorunsuz_taslaga_yesil_not(tmp_path, monkeypatch):
    f = _taslak(tmp_path, monkeypatch)
    istemler = []
    monkeypatch.setattr(calistir, "claude_calistir",
                        lambda a, i: istemler.append((a, i)) or {"hata": False, "metin": '{"sorunsuz": true, "sorunlar": []}'})
    s = calistir.editor_kontrol()
    assert s == {"b1.json": []} and len(istemler) == 1          # sadece blog taslağı denetlenir
    assert istemler[0][0]["araclar"] == ["Read", "Glob", "Grep"]  # editör dosya değiştiremez
    calistir.editor_notu_yaz(s)
    assert json.loads(f.read_text())["ozet"].startswith("✅ Bütün kontrollerden geçti")


def test_sorunlu_taslaga_uyari_ve_okunamayan_cevap(tmp_path, monkeypatch):
    f = _taslak(tmp_path, monkeypatch)
    monkeypatch.setattr(calistir, "claude_calistir", lambda a, i: {
        "hata": False, "metin": 'Sonuç: {"sorunsuz": false, "sorunlar": ["girişte 5 ölçü, tabloda 7 satır"]}'})
    s = calistir.editor_kontrol()
    assert s["b1.json"] == ["girişte 5 ölçü, tabloda 7 satır"]
    calistir.editor_notu_yaz(s)
    assert "EDİTÖR UYARISI" in json.loads(f.read_text())["ozet"]
    monkeypatch.setattr(calistir, "claude_calistir", lambda a, i: {"hata": False, "metin": "tamam"})
    assert calistir.editor_kontrol()["b1.json"] == ["editör cevabı okunamadı"]
