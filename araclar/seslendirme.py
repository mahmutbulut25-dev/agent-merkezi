#!/usr/bin/env python3
"""Romence seslendirme — Piper TTS, "ro_RO-mihai-medium" sesi (veri seti CC0, depo MIT: ticari kullanım serbest).

Ses modeli ilk kullanımda Hugging Face'ten indirilir (GitHub Actions'ta önbelleklenir). Anahtar gerekmez.
"ambalajshop punct ro" gibi okunuşlar seslendirme metninde yazılır; ekrandaki yazı ayrıdır.
"""
from __future__ import annotations

import os
import re
import wave
from pathlib import Path

import numpy as np
import requests

SES = "ro_RO-mihai-medium"
KOK_URL = "https://huggingface.co/rhasspy/piper-voices/resolve/main/ro/ro_RO/mihai/medium/"
KLASOR = Path(os.environ.get("PIPER_SES_KLASORU", str(Path.home() / ".piper")))
SR_HEDEF = 44100

_ses = None


def _model() -> Path:
    KLASOR.mkdir(parents=True, exist_ok=True)
    for ad in (f"{SES}.onnx", f"{SES}.onnx.json"):
        p = KLASOR / ad
        if not p.exists() or p.stat().st_size == 0:
            r = requests.get(KOK_URL + ad, timeout=180)
            r.raise_for_status()
            p.write_bytes(r.content)
    return KLASOR / f"{SES}.onnx"


def _yukle():
    global _ses
    if _ses is None:
        from piper import PiperVoice
        _ses = PiperVoice.load(str(_model()))
    return _ses


def okunus(metin: str) -> str:
    """Ekran metnini doğal okunuşa çevirir (site adı, işaretler)."""
    t = metin.replace("ambalajshop.ro", "ambalajshop punct ro").replace("AmbalajShop.ro", "ambalajshop punct ro")
    t = t.replace("/", " sau ").replace("—", ",").replace("–", ",")
    t = re.sub(r"(\d+)\s*[xX×]\s*(\d+)", r"\1 pe \2", t)
    t = re.sub(r"\bcm\b", "centimetri", t, flags=re.I)
    t = re.sub(r"\bbuc\b\.?", "bucăți", t, flags=re.I)
    return re.sub(r"\s+", " ", t).strip()


def seslendir(metin: str, gecici: Path) -> np.ndarray:
    """Metni seslendirir, 44.1 kHz mono float dizi döner (tepe ≈ 0.9)."""
    ses = _yukle()
    yol = gecici / f"ses-{abs(hash(metin))}.wav"
    with wave.open(str(yol), "wb") as w:
        ses.synthesize_wav(okunus(metin), w)
    with wave.open(str(yol), "rb") as w:
        sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    yol.unlink(missing_ok=True)
    if sr != SR_HEDEF:
        n = int(len(x) * SR_HEDEF / sr)
        x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
    return x / (np.max(np.abs(x)) + 1e-9) * 0.9
