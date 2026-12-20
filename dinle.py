#!/usr/bin/env python3
"""Seslendirmeyi dinleyerek kontrol eder.

    python3 dinle.py facts/003-kara-kartal.json [--hiz +6%]

Her sahneyi videodaki gibi Emel'e okutur, Whisper (konuşma tanıma) ile yazıya döker ve metinle
karşılaştırır. Farklı duyulan kelimeleri listeler. İlk çalıştırmada Whisper small modelini
(~640 MB) GitHub'dan cache/asr/ altına indirir.

Listede Whisper'ın kendi yazım farkları da çıkar ("klübün", "fener bahçe", rakamla "6 0", bitişik
yazılan kelimeler). Bunlar sorun değildir. Asıl bakılacak olan, anlamı değişen kelimelerdir:
"kartı alın" (kartallar), "rekip" (rakip), "fadişah" (padişah), "odacı" (Audace) gibi. Öyle bir
kelime varsa cümleyi değiştirip tekrar dinlet. Aynı cümle her seferinde biraz farklı
okunabildiği için şüpheli cümleyi iki kez dinletmek iyi olur.
"""
import argparse
import difflib
import os
import re
import subprocess
import sys

import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import make_short as m  # noqa: E402

MODEL = "sherpa-onnx-whisper-small"
MODEL_DIR = os.path.join(ROOT, "cache", "asr", MODEL)
MODEL_URL = f"https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/{MODEL}.tar.bz2"


def ensure_model():
    if os.path.exists(os.path.join(MODEL_DIR, "small-tokens.txt")):
        return
    os.makedirs(os.path.dirname(MODEL_DIR), exist_ok=True)
    tar = MODEL_DIR + ".tar.bz2"
    print("Whisper modeli indiriliyor (~640 MB, bir kez)...", flush=True)
    subprocess.run(["curl", "-sfL", "--retry", "3", "-o", tar, MODEL_URL], check=True)
    subprocess.run(["tar", "xjf", tar, "-C", os.path.dirname(MODEL_DIR)], check=True)
    os.remove(tar)


def recognizer():
    import sherpa_onnx
    ensure_model()
    f = lambda n: os.path.join(MODEL_DIR, n)  # noqa: E731
    return sherpa_onnx.OfflineRecognizer.from_whisper(
        encoder=f("small-encoder.onnx"), decoder=f("small-decoder.onnx"), tokens=f("small-tokens.txt"),
        language="tr", task="transcribe", num_threads=max(1, min(4, os.cpu_count() or 1)))


def to16k(x):
    pcm = (np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()
    out = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "s16le", "-ar", str(m.SR), "-ac", "1", "-i", "-",
                          "-ar", "16000", "-f", "s16le", "-"], input=pcm, capture_output=True, check=True).stdout
    return np.frombuffer(out, np.int16).astype(np.float32) / 32768


def words(s):
    s = s.replace("İ", "i").replace("I", "ı").lower().replace("'", "").replace("’", "")
    return re.findall(r"[0-9a-zçğıöşüâîû]+", s)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fact")
    ap.add_argument("--hiz", default="+6%", help="konuşma hızı (videodaki gibi +6%%)")
    a = ap.parse_args()
    rec = recognizer()
    fact = m.load_fact(a.fact)
    farkli = toplam = 0
    for i, sc in enumerate(fact["scenes"], 1):
        x, _ = m.edge_say(sc["text"], m.DEFAULT_VOICE, a.hiz)
        st = rec.create_stream()
        st.accept_waveform(16000, to16k(x))
        rec.decode_stream(st)
        yazilan, duyulan = words(sc["text"]), words(st.result.text)
        toplam += len(yazilan)
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, yazilan, duyulan).get_opcodes():
            if op != "equal":
                farkli += max(i2 - i1, j2 - j1)
                print(f"  sahne {i}: {' '.join(yazilan[i1:i2]) or '-':32} => {' '.join(duyulan[j1:j2]) or '-'}")
    print(f"{os.path.basename(a.fact)}: {toplam} kelimeden {farkli} tanesi farklı duyuldu "
          f"(yazım farklarını ayıkla, anlamı değişenleri düzelt)")


if __name__ == "__main__":
    main()
