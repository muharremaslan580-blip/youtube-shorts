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

Whisper kelimeyi tahminle tamamladığı için "yumuşak" okunuşu kaçırır: Emel "kartal"ı "kartel" gibi
ince l ile okuyordu, Whisper yine "kartal" yazdı. Bu yüzden ayrıca sesin kendisi ölçülür (Praat):
ünlüleri kalın olan bir kelimenin sonundaki l'nin ikinci formantı (F2) kalın l'de ~1100-1400 Hz,
ince l'de ~1800-2200 Hz çıkar. Eşiği aşan kelimeler "YUMUŞAK L" diye listelenir. Gerçekten ince l
ile söylenen alıntılar işaretlenmez: ses uyumuna uymayanlar (termal, hilal) kendiliğinden, ünlüleri
kalın olanlar (gol, futbol, hayal) INCE_L listesinden.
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

LAG = 0.08         # Microsoft'un kelime zamanları sesten ~80 ms önde
INCE_ESIK = 1600   # bu F2'nin (Hz) üstündeki l "ince" sayılır
INCE_L = {"gol", "futbol", "hal", "hayal", "kabul", "rol", "alkol", "kontrol", "normal", "global", "lokal",
          "total", "usul", "sual", "mahsul", "kanal", "koral", "atol", "moral"}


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


_UYARILDI = []


def yumusak_l(x, kelimeler):
    """Kalın okunması gereken ama ince l ile okunan kelimeleri döndürür: [(kelime, F2), ...]."""
    try:
        import parselmouth
    except ImportError:
        if not _UYARILDI:
            print("  (yumuşak l ölçümü atlandı: pip install praat-parselmouth)")
            _UYARILDI.append(True)
        return []
    snd = parselmouth.Sound(x.astype(np.float64), sampling_frequency=m.SR)
    fo = snd.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5500,
                             window_length=0.025, pre_emphasis_from=50)
    pi = snd.to_pitch(time_step=0.005, pitch_floor=120, pitch_ceiling=450)
    out = []
    for a, b, w in kelimeler:
        k = words(w)
        if not k:
            continue
        k = k[-1]
        unlu = [c for c in k if c in "aeıioöuü"]
        # Sadece ünlüleri hep kalın olan kelimeler: ince ünlü karışık olanlar (termal, hilal) zaten
        # alıntıdır ve l'leri ince söylenir.
        if not k.endswith("l") or not unlu or any(c in "eiöü" for c in unlu) or k in INCE_L:
            continue
        f2 = []
        for t in np.arange(b + LAG - 0.09, b + LAG - 0.03, 0.005):  # sonraki kelimenin y/n'sine taşmasın
            if not np.isnan(pi.get_value_at_time(t)) and fo.get_value_at_time(1, t) < 560:
                f2.append(fo.get_value_at_time(2, t))
        if len(f2) >= 3 and np.median(f2) > INCE_ESIK:
            out.append((w, float(np.median(f2))))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fact")
    ap.add_argument("--hiz", default="+6%", help="konuşma hızı (videodaki gibi +6%%)")
    a = ap.parse_args()
    rec = recognizer()
    fact = m.load_fact(a.fact)
    farkli = toplam = yumusak = 0
    for i, sc in enumerate(fact["scenes"], 1):
        x, kelimeler = m.edge_say(sc["text"], m.DEFAULT_VOICE, a.hiz)
        for w, f2 in yumusak_l(x, kelimeler):
            yumusak += 1
            print(f"  sahne {i}: YUMUŞAK L  {w!r} ince okunuyor (l F2 {f2:.0f} Hz, kalın l ~1300): "
                  f"ekli hâlini dene (kartal -> kartallar, kartaldır) ya da cümleyi değiştir")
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
          f"(yazım farklarını ayıkla, anlamı değişenleri düzelt); yumuşak l: {yumusak}")


if __name__ == "__main__":
    main()
