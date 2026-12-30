#!/usr/bin/env python3
"""Türkçe "ilginç bilgiler" YouTube Shorts üreticisi.

Bir bilgi dosyasından (facts/*.json) seslendirmeli, altyazılı, müzikli
1080x1920 dikey video üretir.

Kullanım:
    python3 make_short.py facts/001-noel-baba.json
    python3 make_short.py facts/001-noel-baba.json --check          # sadece kontrol
    python3 make_short.py facts/001-noel-baba.json --stills 0.5,6,20 # birkaç kare önizleme
"""
import argparse
import asyncio
import difflib
import glob
import hashlib
import json
import os
import re
import shutil
import ssl
import subprocess
import sys
import time
import unicodedata
import urllib.parse
import wave

import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(ROOT, "cache")
FLUENT_LIST = os.path.join(ROOT, "assets", "fluent3d.txt")
FLUENT_RAW = "https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/"
PIPER_DIR = os.path.join(ROOT, "models", "vits-piper-tr_TR-fettah-medium")
PIPER_URL = "https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-tr_TR-fettah-medium.tar.bz2"
CA_BUNDLE = "/root/.ccr/ca-bundle.crt"
SR = 48000
DEFAULT_VOICE = "tr-TR-EmelNeural"
LOOP_TAIL = 0.6     # son cümleden sonraki es (sn): video hemen başa dönsün
HOOK_MAX_WORDS = 6  # ilk cümle ~2 saniyede bitmeli
MAX_WORDS = 55      # hedef 20-25 saniye


def log(*a):
    print(*a, flush=True)


def run(cmd, inp=None):
    r = subprocess.run(cmd, input=inp, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"komut başarısız: {' '.join(map(str, cmd[:8]))}\n{r.stderr.decode(errors='replace')[-2000:]}")
    return r.stdout


# ---------------------------------------------------------------- metin yardımcıları
def tr_lower(s):
    return s.replace("I", "ı").replace("İ", "i").lower()


def tr_upper(s):
    return s.replace("i", "İ").replace("ı", "I").upper()


def norm_key(s):
    return re.sub(r"[^0-9a-zçğıöşüâîû]", "", tr_lower(s))


def display_token(tok):
    t = tok.strip("\"“”«»()").rstrip(".,;:…")
    return tr_upper(t)


ONES = ["", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz"]
TENS = ["", "on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş", "seksen", "doksan"]


def _three(n):
    h, r = divmod(n, 100)
    t, o = divmod(r, 10)
    out = []
    if h:
        out.append("yüz" if h == 1 else ONES[h] + " yüz")
    if t:
        out.append(TENS[t])
    if o:
        out.append(ONES[o])
    return " ".join(out)


def int_words(n):
    if n == 0:
        return "sıfır"
    scales = ["", "bin", "milyon", "milyar", "trilyon"]
    parts, i = [], 0
    while n:
        n, c = divmod(n, 1000)
        if c:
            parts.append("bin" if (i == 1 and c == 1) else (_three(c) + " " + scales[i]).strip())
        i += 1
    return " ".join(reversed(parts))


NUM_RE = re.compile(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?")


def num_words(s):
    if "," in s:
        a, b = s.split(",")
        return int_words(int(a.replace(".", ""))) + " virgül " + int_words(int(b))
    return int_words(int(s.replace(".", "")))


def piper_text(text):
    """Yedek ses (Piper) sayıları ve işaretleri okuyamadığı için metni sadeleştirir."""
    t = re.sub(r"%\s*(\d)", r"yüzde \1", text)
    t = NUM_RE.sub(lambda m: num_words(m.group(0)), t)
    t = t.replace("’", "'")
    t = re.sub(r"(\w)'(\w)", r"\1\2", t)
    return t.translate(str.maketrans("âîûÂÎÛ", "aiuAIU"))


def syllables(word):
    return max(1, sum(1 for ch in tr_lower(word) if ch in "aeıioöuüâîû"))


# ---------------------------------------------------------------- ses: Microsoft (Edge) + yedek Piper
def ff_f32(x, sr_in, filters=None, sr_out=SR):
    cmd = ["ffmpeg", "-loglevel", "error", "-f", "f32le", "-ac", "1", "-ar", str(sr_in), "-i", "pipe:0"]
    if filters:
        cmd += ["-af", filters]
    cmd += ["-f", "f32le", "-ac", "1", "-ar", str(sr_out), "pipe:1"]
    return np.frombuffer(run(cmd, x.astype(np.float32).tobytes()), dtype=np.float32).copy()


def decode_audio(data):
    out = run(["ffmpeg", "-loglevel", "error", "-i", "pipe:0", "-f", "f32le", "-ac", "1", "-ar", str(SR), "pipe:1"], data)
    return np.frombuffer(out, dtype=np.float32).copy()


async def _edge(text, voice, rate):
    import edge_tts
    import edge_tts.communicate as ec
    if os.path.exists(CA_BUNDLE):
        ctx = ssl.create_default_context(cafile=CA_BUNDLE)
        for name in ("_SSL_CTX", "SSL_CTX"):
            if hasattr(ec, name):
                setattr(ec, name, ctx)
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    c = edge_tts.Communicate(text, voice, rate=rate, proxy=proxy, boundary="WordBoundary")
    audio, words = bytearray(), []
    async for ch in c.stream():
        if ch["type"] == "audio":
            audio += ch["data"]
        elif ch["type"] == "WordBoundary":
            words.append((ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7, ch["text"]))
    return bytes(audio), words


def edge_say(text, voice, rate):
    last = None
    for attempt in range(4):
        try:
            data, words = asyncio.run(_edge(text, voice, rate))
            if not data:
                raise RuntimeError("boş ses döndü")
            return decode_audio(data), words
        except Exception as e:  # ağ hatası vb.
            last = e
            log(f"   Microsoft sesi hata ({attempt + 1}/4): {e}")
            time.sleep(2 + 4 * attempt)
    raise RuntimeError(f"Microsoft sesi alınamadı: {last}")


class Piper:
    def __init__(self):
        if not os.path.isdir(PIPER_DIR):
            log("   yedek ses modeli indiriliyor...")
            os.makedirs(os.path.dirname(PIPER_DIR), exist_ok=True)
            run(["bash", "-c", f"curl -sfL '{PIPER_URL}' | tar -xj -C '{os.path.dirname(PIPER_DIR)}'"])
        import sherpa_onnx
        onnx = glob.glob(os.path.join(PIPER_DIR, "*.onnx"))[0]
        cfg = sherpa_onnx.OfflineTtsConfig(
            model=sherpa_onnx.OfflineTtsModelConfig(
                vits=sherpa_onnx.OfflineTtsVitsModelConfig(
                    model=onnx, tokens=os.path.join(PIPER_DIR, "tokens.txt"),
                    data_dir=os.path.join(PIPER_DIR, "espeak-ng-data")),
                num_threads=os.cpu_count() or 4),
            max_num_sentences=1)
        self.tts = sherpa_onnx.OfflineTts(cfg)

    def say(self, text):
        a = self.tts.generate(piper_text(text), sid=0, speed=1.0)
        x = ff_f32(np.asarray(a.samples, dtype=np.float32), a.sample_rate)
        lo, hi = trim_bounds(x)
        dur = (hi - lo) / SR
        toks = [t for t in text.split() if norm_key(t)]
        w = [sum(syllables(p) for p in piper_text(t).split()) + (0.7 if t[-1] in ",;:" else 0) for t in toks]
        tot, cur, words = sum(w), 0.0, []
        for t, wt in zip(toks, w):
            s = lo / SR + cur / tot * dur
            words.append((s, s + (wt - (0.7 if t[-1] in ",;:" else 0)) / tot * dur, t))
            cur += wt
        return x, words


def trim_bounds(x, thr_db=-45.0):
    win = int(SR * 0.01)
    n = max(1, len(x) // win)
    rms = np.sqrt((x[: n * win].reshape(n, win) ** 2).mean(1) + 1e-12)
    idx = np.where(rms > rms.max() * 10 ** (thr_db / 20))[0]
    if len(idx) == 0:
        return 0, len(x)
    bos = np.where(np.diff(idx) > 40)[0]                 # cümle bittikten çok sonra gelen minik tık, sesten sayılmasın
    if len(bos) and idx[-1] - idx[bos[-1] + 1] < 8:
        idx = idx[: bos[-1] + 1]
    return max(0, idx[0] * win - int(0.02 * SR)), min(len(x), (idx[-1] + 1) * win + int(0.05 * SR))


def align(tokens, bounds, dur):
    """Senaryodaki kelimeleri sesin kelime zamanlarına eşler."""
    tk = [norm_key(t) for t in tokens]
    bk = [norm_key(b[2]) for b in bounds]
    times = [None] * len(tokens)
    sm = difflib.SequenceMatcher(a=tk, b=bk, autojunk=False)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            times[blk.a + k] = (bounds[blk.b + k][0], bounds[blk.b + k][1])
    known = [i for i, t in enumerate(times) if t]
    if not known:  # hiç eşleşme yoksa hece oranıyla dağıt
        w = [syllables(t) for t in tokens]
        tot, cur = sum(w), 0
        for i, wt in enumerate(w):
            times[i] = (cur / tot * dur, (cur + wt) / tot * dur)
            cur += wt
        return times
    i = 0
    while i < len(tokens):
        if times[i] is not None:
            i += 1
            continue
        j = i
        while j < len(tokens) and times[j] is None:
            j += 1
        s0 = times[i - 1][1] if i > 0 else 0.0
        e0 = times[j][0] if j < len(tokens) else dur
        seg = max(0.05, e0 - s0) / (j - i)
        for k in range(i, j):
            times[k] = (s0 + (k - i) * seg, s0 + (k - i + 1) * seg)
        i = j
    return times


# ---------------------------------------------------------------- emoji görselleri (Microsoft Fluent 3D, MIT)
_FL = None


def fluent_index():
    global _FL
    if _FL is None:
        _FL = {}
        with open(FLUENT_LIST, encoding="utf-8") as f:
            for line in f:
                p = line.strip()
                if p:
                    key = p.split("/")[1].lower()
                    if key not in _FL or "/Default/" in p:
                        _FL[key] = p
    return _FL


def emoji_path(spec):
    idx = fluent_index()
    s = spec.strip()
    p = idx.get(s.lower())
    if not p:
        cps = [c for c in s if c not in "\ufe0f\u200d" and not (0x1F3FB <= ord(c) <= 0x1F3FF)]
        if cps:
            try:
                p = idx.get(unicodedata.name(cps[0]).lower())
            except ValueError:
                p = None
    return p


def custom_path(spec):
    """Kendi görselimiz (ör. assets/custom/soccer_ball_bw.png): depo içindeki bir PNG yolu."""
    s = spec.strip()
    if not s.lower().endswith(".png"):
        return None
    p = os.path.normpath(os.path.join(ROOT, s))
    return p if p.startswith(ROOT + os.sep) and os.path.isfile(p) else None


def resolve_emoji(spec, download=True):
    c = custom_path(spec)
    if c:
        return c
    p = emoji_path(spec)
    if not p:
        log(f"   ! emoji bulunamadı: {spec!r} (yerine ampul kullanılacak)")
        p = fluent_index()["light bulb"]
    dst = os.path.join(CACHE, "emoji", os.path.basename(p))
    if download and not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        run(["curl", "-sfL", "--retry", "3", "-o", dst, FLUENT_RAW + urllib.parse.quote(p)])
    return dst


# ---------------------------------------------------------------- müzik ve efektler (tamamen burada üretilir, telif yok)
def midi_hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


PROGS = [
    [(45, [57, 60, 64, 67]), (41, [57, 60, 65, 69]), (48, [55, 60, 64, 67]), (43, [55, 59, 62, 67])],
    [(50, [62, 66, 69, 73]), (45, [61, 64, 69, 73]), (47, [59, 62, 66, 71]), (43, [59, 62, 67, 71])],
    [(41, [53, 57, 60, 64]), (43, [55, 59, 62, 67]), (45, [57, 60, 64, 69]), (40, [55, 59, 64, 67])],
]


def fft_convolve(x, ir):
    n = len(x) + len(ir) - 1
    nf = 1 << (n - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, nf) * np.fft.rfft(ir, nf), nf)[: len(x)]


def synth_music(dur, seed, bpm=96):
    rng = np.random.default_rng(seed)
    prog = PROGS[seed % len(PROGS)]
    beat = 60.0 / bpm
    chord_len = 8 * beat
    n = int((dur + 1) * SR)
    L, R = np.zeros(n), np.zeros(n)
    k, t0 = 0, 0.0
    while t0 < dur:
        bass, tones = prog[k % len(prog)]
        a = int(t0 * SR)
        b = min(n, int((t0 + chord_len + 1.4) * SR))
        tt = np.arange(b - a) / SR
        env = np.minimum(1, tt / 0.9) * np.where(tt > chord_len, np.exp(-(tt - chord_len) / 0.45), 1.0)
        env *= 1 + 0.12 * np.sin(2 * np.pi * 0.3 * tt)
        for m in tones:
            for cents, pan in ((-7, 0.25), (7, 0.75)):
                f = midi_hz(m) * 2 ** (cents / 1200)
                w = sum((1 / h ** 1.6) * np.sin(2 * np.pi * f * h * tt + rng.random() * 6.283) for h in range(1, 6))
                L[a:b] += 0.040 * env * w * (1 - pan) * 2
                R[a:b] += 0.040 * env * w * pan * 2
        sub = 0.15 * env * np.sin(2 * np.pi * midi_hz(bass) * tt)
        L[a:b] += sub
        R[a:b] += sub
        pattern = [0, 1, 2, 3, 2, 1, 2, 3]
        step = beat / 2
        for s in range(int(round(chord_len / step))):
            ia = int((t0 + s * step) * SR)
            if ia >= n:
                break
            ib = min(n, ia + int(0.7 * SR))
            t2 = np.arange(ib - ia) / SR
            f = midi_hz(tones[pattern[s % 8]] + 12)
            note = (np.sin(2 * np.pi * f * t2) + 0.3 * np.sin(4 * np.pi * f * t2) + 0.08 * np.sin(6 * np.pi * f * t2))
            note *= np.exp(-t2 / 0.22) * np.minimum(1, t2 / 0.004) * (0.9 + 0.2 * rng.random())
            pan = 0.3 if s % 2 == 0 else 0.7
            L[ia:ib] += 0.11 * note * (1 - pan)
            R[ia:ib] += 0.11 * note * pan
        for bb in range(0, int(round(chord_len / beat)), 2):
            ia = int((t0 + bb * beat) * SR)
            if ia >= n:
                break
            ib = min(n, ia + int(0.35 * SR))
            t3 = np.arange(ib - ia) / SR
            freq = 46 + 70 * np.exp(-t3 / 0.035)
            kick = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t3 / 0.11) * 0.22
            L[ia:ib] += kick
            R[ia:ib] += kick
        t0 += chord_len
        k += 1
    # basit oda yankısı
    irt = np.arange(int(1.6 * SR)) / SR
    for ch, sd in ((L, 1), (R, 2)):
        ir = np.random.default_rng(seed + sd).standard_normal(len(irt)) * np.exp(-irt / 0.45)
        ir[0] = 0
        wet = fft_convolve(ch, ir / np.sqrt((ir ** 2).sum()))
        ch += 0.22 * wet
    st = np.stack([L, R], 1)[: int(dur * SR)]
    fi, fo = int(0.8 * SR), int(2.2 * SR)
    st[:fi] *= np.linspace(0, 1, fi)[:, None]
    st[-fo:] *= np.linspace(1, 0, fo)[:, None]
    return (st / (np.abs(st).max() + 1e-9) * 0.8).astype(np.float32)


def sfx_whoosh(rng, dur=0.5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    fc = 250 + 4200 * np.sin(np.pi * t / dur) ** 2
    alpha = 1 - np.exp(-2 * np.pi * fc / SR)
    y, lp = np.zeros(n), 0.0
    for i in range(n):
        lp += alpha[i] * (noise[i] - lp)
        y[i] = lp
    y -= np.convolve(y, np.ones(48) / 48, "same")
    y *= np.sin(np.pi * t / dur) ** 2
    return y / (np.abs(y).max() + 1e-9) * 0.30


def sfx_pop():
    t = np.arange(int(0.12 * SR)) / SR
    f = 420 + 900 * t / 0.12
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.03) * np.minimum(1, t / 0.002)
    return y * 0.35


def sfx_ding():
    t = np.arange(int(1.8 * SR)) / SR
    y = sum(a * np.sin(2 * np.pi * 1318.5 * r * t) * np.exp(-t / (0.6 / r)) for a, r in ((1, 1), (0.5, 2.0), (0.3, 2.76), (0.15, 5.4)))
    y *= np.minimum(1, t / 0.002)
    return y / np.abs(y).max() * 0.22


def add_at(buf, x, t, gain=1.0, pan=0.5):
    a = int(max(0, t) * SR)
    if a >= len(buf):
        return
    b = min(len(buf), a + len(x))
    buf[a:b, 0] += x[: b - a] * gain * (1 - pan) * 2
    buf[a:b, 1] += x[: b - a] * gain * pan * 2


def duck_curve(v):
    hop = int(0.01 * SR)
    n = len(v) // hop
    env = np.sqrt((v[: n * hop].reshape(n, hop) ** 2).mean(1))
    ref = np.percentile(env[env > 1e-4], 90) if np.any(env > 1e-4) else 1.0
    e = np.clip(env / (ref + 1e-9), 0, 1)
    out, cur = np.zeros(n), 0.0
    for i, val in enumerate(e):
        cur += (0.5 if val > cur else 0.04) * (val - cur)
        out[i] = cur
    curve = np.interp(np.arange(len(v)), np.arange(n) * hop, out)
    return 1.0 - 0.55 * curve


# ---------------------------------------------------------------- senaryo -> zaman çizelgesi
def load_fact(path):
    with open(path, encoding="utf-8") as f:
        fact = json.load(f)
    for key in ("id", "title", "scenes"):
        if key not in fact:
            raise ValueError(f"bilgi dosyasında '{key}' eksik")
    if len(fact["title"]) > 100 or "<" in fact["title"] or ">" in fact["title"]:
        raise ValueError("başlık 100 karakteri geçmemeli ve < > içermemeli")
    seed = int(hashlib.md5(fact["id"].encode()).hexdigest()[:8], 16)
    scenes = [dict(s) for s in fact["scenes"]]
    # "Takip et" kapanışı eklenmez: izleyicilerin çoğu orada çıkıyordu. Video son cümlede bitip başa döner.
    for i, s in enumerate(scenes):
        s["kind"] = "outro" if s.get("outro") else ("hook" if i == 0 else "normal")
    fact["scenes"] = scenes
    fact["_seed"] = seed
    return fact


def make_chunks(words, scenes):
    chunks = []
    for si, sc in enumerate(scenes):
        if sc["kind"] == "hook":
            continue
        cur = []

        def flush():
            if cur:
                chunks.append({"w": list(cur), "start": words[cur[0]]["start"], "scene": si})
                cur.clear()

        for wi in range(sc["w0"], sc["w1"]):
            text_len = len(" ".join(words[j]["d"] for j in cur + [wi]))
            if cur and (len(cur) >= 3 or text_len > 17):
                flush()
            cur.append(wi)
            if words[wi]["p"]:
                flush()
        flush()
    for i, ch in enumerate(chunks):
        nxt = chunks[i + 1] if i + 1 < len(chunks) else None
        ch["end"] = nxt["start"] if nxt and nxt["scene"] == ch["scene"] else scenes[ch["scene"]]["end"]
    return chunks


def build(fact, voice, rate, allow_fallback=True):
    engine = "edge"
    piper = None
    for attempt in range(2):
        try:
            t, pieces, words, scenes = 0.15, [], [], []
            for si, sc in enumerate(fact["scenes"]):
                log(f"   sahne {si + 1}/{len(fact['scenes'])}: {sc['text'][:60]}")
                if engine == "edge":
                    x, bounds = edge_say(sc["text"], voice, rate)
                else:
                    piper = piper or Piper()
                    x, bounds = piper.say(sc["text"])
                lo, hi = trim_bounds(x)
                x = x[lo:hi].copy()
                f = int(0.006 * SR)
                x[:f] *= np.linspace(0, 1, f)
                x[-f:] *= np.linspace(1, 0, f)
                off, dur = lo / SR, len(x) / SR
                bounds = [(s - off, e - off, w) for s, e, w in bounds]
                toks = [tk for tk in sc["text"].split() if norm_key(tk)]
                times = align(toks, bounds, dur)
                scenes.append({"start": t, "w0": len(words), "kind": sc["kind"], "emoji": sc.get("emoji", "light bulb"),
                               "big": sc.get("big"), "small": sc.get("small")})
                for tk, (s, e) in zip(toks, times):
                    words.append({"d": display_token(tk), "start": round(t + max(0.0, s), 3),
                                  "end": round(t + max(0.0, e), 3), "p": tk[-1] in ".,;:!?…"})
                scenes[-1]["w1"] = len(words)
                pieces.append((t, x))
                t += dur + (0.32 if si < len(fact["scenes"]) - 1 else 0)
            break
        except RuntimeError as e:
            if engine == "edge" and allow_fallback:
                log(f"   !! {e}\n   !! yedek sese (Piper fettah) geçiliyor")
                engine = "piper"
                continue
            raise
    duration = round(t + (1.8 if scenes[-1]["kind"] == "outro" else LOOP_TAIL), 3)
    scenes[0]["start"] = 0.0
    for i, sc in enumerate(scenes):
        if i > 0:
            sc["start"] = round(max(scenes[i - 1]["start"] + 0.5, sc["start"] - 0.06), 3)
    for i, sc in enumerate(scenes):
        sc["end"] = scenes[i + 1]["start"] if i + 1 < len(scenes) else duration
    voice_track = np.zeros(int((duration + 0.5) * SR), dtype=np.float32)
    for st, x in pieces:
        a = int(st * SR)
        voice_track[a: a + len(x)] += x
    return {"duration": duration, "scenes": scenes, "words": words, "engine": engine}, voice_track


def mix_audio(tl, voice_track, seed, out_wav):
    dur = tl["duration"]
    n = int(dur * SR)
    v = ff_f32(voice_track[:n], SR, "highpass=f=75,equalizer=f=220:t=q:w=1.0:g=-1.5,"
               "equalizer=f=3500:t=q:w=1.3:g=2.0,acompressor=threshold=-21dB:ratio=2.5:attack=6:release=90:makeup=2")[:n]
    if len(v) < n:
        v = np.pad(v, (0, n - len(v)))
    v = v / (np.abs(v).max() + 1e-9) * 0.9
    mix = np.zeros((n, 2), dtype=np.float32)
    mix[:, 0] += v
    mix[:, 1] += v
    music = synth_music(dur, seed)[:n]
    mix[: len(music)] += music * (0.17 * duck_curve(v)[: len(music)])[:, None]
    f = int(0.05 * SR)
    mix[-f:] *= np.linspace(1, 0, f)[:, None]  # döngü noktasında tık sesi olmasın
    rng = np.random.default_rng(seed)
    add_at(mix, sfx_pop(), 0.03, 0.9)
    for sc in tl["scenes"][1:]:
        add_at(mix, sfx_whoosh(rng), sc["start"] - 0.25, 0.8, 0.3 + 0.4 * rng.random())
        if sc["kind"] == "outro":
            add_at(mix, sfx_ding(), sc["start"] + 0.35, 0.9)
    raw = out_wav + ".raw.f32"
    mix.astype(np.float32).tofile(raw)
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", raw,
         "-af", "loudnorm=I=-14:TP=-1.5:LRA=9,alimiter=limit=0.89", "-ar", str(SR), "-c:a", "pcm_s16le", out_wav])
    os.remove(raw)


def title_emoji(title):
    """Başlıktaki emojiler (ör. '🐙'), hashtag'ler hariç."""
    return "".join(tok for tok in title.split() if not tok.startswith("#")
                   and all(unicodedata.category(ch) in ("So", "Sk", "Mn", "Cf") for ch in tok))


def build_description(fact):
    tags = fact.get("hashtags") or ["#shorts", "#bilgi", "#ilginçbilgiler", "#bunubiliyormuydun"]
    desc = fact.get("description", "").strip()
    emoji = title_emoji(fact.get("title", ""))
    if emoji and not desc.startswith(emoji):
        desc = f"{emoji} {desc}"  # açıklama da konunun emojisiyle başlasın
    lines = [desc, "", " ".join(tags)]
    if fact.get("sources"):
        lines += ["", "Kaynaklar:"] + [f"• {s}" for s in fact["sources"]]
    lines += ["", "Emoji görselleri: Microsoft Fluent Emoji (MIT lisansı)."]
    return "\n".join(lines).replace("<", "(").replace(">", ")").strip()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fact")
    ap.add_argument("--out", default=os.path.join(ROOT, "out"))
    ap.add_argument("--voice", default=DEFAULT_VOICE)
    ap.add_argument("--rate", default="+6%")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--workers", type=int, default=max(1, min(4, (os.cpu_count() or 4) - 1)))
    ap.add_argument("--stills", help="sadece bu saniyelerde önizleme karesi üret, ör. 0.5,6,20")
    ap.add_argument("--check", action="store_true", help="ses/görüntü üretmeden dosyayı ve emojileri kontrol et")
    ap.add_argument("--no-fallback", action="store_true", help="Microsoft sesi alınamazsa yedek sese geçme")
    a = ap.parse_args()

    t0 = time.time()
    fact = load_fact(a.fact)
    if a.check:
        ok = True
        for sc in fact["scenes"]:
            spec = sc.get("emoji", "light bulb")
            p = custom_path(spec) or emoji_path(spec)
            ok &= bool(p)
            log(("   ok  " if p else "   YOK ") + f"{sc.get('emoji')!r:28} {sc['text'][:70]}")
            if re.search(r"\d\.(?=\s|$)", sc["text"]):
                ok = False
                log("   NOKTA sayıdan sonra nokta var: ses sıra sayısı okur (\"Yıl 1941.\" = bin dokuz yüz kırk birinci)."
                    " Virgül kullan: \"Yıl 1941, ...\"")
            if re.search(r"\d\.\d{3}(?=[,;:!?])", sc["text"]):
                ok = False
                log("   NOKTA binlik noktalı sayıdan hemen sonra noktalama var: ses \"nokta\" diye okur"
                    " (\"6.000,\" = altı nokta sıfır sıfır sıfır). \"6 bin\" yaz.")
        if fact["scenes"][0].get("big"):
            ok = False
            log("   İLK SAHNEDE big KARTI: ilk cümle kocaman yazıyla ekranda, kart onunla çakışır. Kartı sonraki sahneye koy.")
        hook = len(fact["scenes"][0]["text"].split())
        if hook > HOOK_MAX_WORDS:
            ok = False
            log(f"   UZUN İLK CÜMLE: {hook} kelime. İlk sahne en çarpıcı bilgi olsun ve ~2 saniyede bitsin"
                f" (en fazla {HOOK_MAX_WORDS} kelime).")
        words = sum(len(s["text"].split()) for s in fact["scenes"])
        if words > MAX_WORDS:
            ok = False
            log(f"   UZUN: {words} kelime. Hedef 20-25 saniye, en fazla {MAX_WORDS} kelime.")
        est = words / 2.45 + 0.32 * (len(fact["scenes"]) - 1) + 0.75
        log(f"   {len(fact['scenes'])} sahne, {words} kelime (~{est:.0f} sn), başlık {len(fact['title'])} karakter")
        sys.exit(0 if ok else 1)

    out = os.path.join(a.out, fact["id"])
    os.makedirs(out, exist_ok=True)
    log(f"[1/4] seslendirme ({a.voice})")
    tl, voice_track = build(fact, a.voice, a.rate, allow_fallback=not a.no_fallback)
    tl["chunks"] = make_chunks(tl["words"], tl["scenes"])
    tl.update(theme=fact.get("theme", "space"), seed=fact["_seed"] % 100000,
              kicker=fact.get("kicker", "🤯 BUNU BİLİYOR MUYDUN?"),
              hand=resolve_emoji("backhand index pointing up"))
    for sc in tl["scenes"]:
        sc["emoji"] = resolve_emoji(sc["emoji"])
    with open(os.path.join(out, "timeline.json"), "w", encoding="utf-8") as f:
        json.dump(tl, f, ensure_ascii=False, indent=1)
    hook_end = tl["words"][tl["scenes"][0]["w1"] - 1]["end"]
    log(f"   süre {tl['duration']:.1f} sn (ilk cümle {hook_end:.1f} sn), {len(tl['words'])} kelime, ses: {tl['engine']}")
    if hook_end > 2.6:
        log("   UYARI: ilk cümle 2,5 saniyeyi geçiyor, kısalt")
    if tl["duration"] > 26:
        log("   UYARI: video 25 saniyeyi geçiyor, kısalt")

    render = ["node", os.path.join(ROOT, "render.cjs"), os.path.join(out, "timeline.json"), out, str(a.fps), str(a.workers)]
    if a.stills:
        subprocess.run(render + [f"--stills={a.stills}"], check=True)
        log(f"önizleme kareleri: {out}")
        return

    log("[2/4] müzik ve ses karışımı")
    wav = os.path.join(out, "audio.wav")
    mix_audio(tl, voice_track, fact["_seed"], wav)
    log("[3/4] görüntü (kare kare)")
    subprocess.run(render, check=True)
    log("[4/4] birleştirme")
    silent = os.path.join(out, "video_sessiz.mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(out, "segs.txt"), "-c", "copy", silent])
    final = os.path.join(out, f"{fact['id']}.mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-movflags", "+faststart", "-shortest", final])
    for p in glob.glob(os.path.join(out, "seg_*.mp4")) + [silent, os.path.join(out, "segs.txt")]:
        os.remove(p)
    meta = {"title": fact["title"], "description": build_description(fact), "tags": fact.get("tags", []),
            "category_id": "27", "made_for_kids": False, "file": final,
            "duration": tl["duration"], "voice": a.voice if tl["engine"] == "edge" else "piper-fettah"}
    with open(os.path.join(out, "meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    size = os.path.getsize(final) / 1e6
    log(f"TAMAM: {final} ({size:.1f} MB, {tl['duration']:.1f} sn) — {time.time() - t0:.0f} sn sürdü")


if __name__ == "__main__":
    main()
