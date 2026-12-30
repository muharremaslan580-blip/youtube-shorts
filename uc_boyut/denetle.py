"""3D videoyu yayından önce denetler: kelime zamanları, ön izleme levhası, ses ölçümü, bitmiş videonun kontrolü.

    python3 uc_boyut/denetle.py zaman  uc_boyut/x.json                      # cümlelerin, kelimelerin ve çekimlerin zamanları (çekim dosyasını yazmadan önce)
    python3 uc_boyut/denetle.py onizle uc_boyut/x.json [kanca:5,20 dil]     # küçük kareler, gerçek başlık ve alt yazıyla → out/<id>/onizleme.png
    python3 uc_boyut/denetle.py ses    uc_boyut/x.json                      # ses düzeyi, konuşmanın müzik+efekte üstünlüğü, Whisper'ın duyduğu
    python3 uc_boyut/denetle.py video  uc_boyut/x.json [--dinle]            # bitmiş mp4: ölçü, düzey, siyah/donuk kare, çekim levhası → out/<id>/denetim.png

onizle: çekim adı verilmezse hepsi, kare verilmezse çekimin başı, ortası, sonu. --isci paralel iş (video çizilirken 2), --sutun levhadaki sütun.
Sınırlar: her cümlede konuşma 300-4000 Hz'de müzik+efektten en az 3 dB (iyisi 8+) yüksek; -14 ± 1 LUFS; siyah ya da donuk kare yok.
Yüzler ve asıl nesne üstten %30-62 arasında: üstte başlık (tek satır %10-20, iki satır %10-30), %62-73'te alt yazı var.
"""
import argparse
import contextlib
import glob
import importlib
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageDraw

import uret as u
from uret import BPY, BURASI, FPS, KOK, ms

SR = 48000
KUTU = (432, 768)


def ac(konu):
    b = ms.load_fact(konu)
    with contextlib.redirect_stdout(io.StringIO()):
        tl, ses = ms.build(b, ms.DEFAULT_VOICE, "+6%", allow_fallback=False)
    cikis = os.path.join(KOK, "out", b["id"])
    os.makedirs(cikis, exist_ok=True)
    return b, tl, ses, u.kesimler(b, tl), cikis


def zaman(konu, a):
    b, tl, _, plan, _ = ac(konu)
    print(f"süre {tl['duration']:.2f} sn, {plan[-1]['son']} kare")
    for i, (s, x) in enumerate(zip(tl["scenes"], b["scenes"])):
        print(i, f"{s['start']:.2f}-{s['end']:.2f}", " ".join(f"{q}@{tl['words'][s['w0'] + j]['start'] - s['start']:.2f}" for j, q in enumerate(x["text"].split())))
    print("çekimler:", ", ".join(f"{c['ad']} {(c['son'] - c['ilk']) / FPS:.2f} sn" for c in plan))


def levha(resimler, sutun, yol):
    g, y = resimler[0].size
    L = Image.new("RGB", (g * sutun, y * -(-len(resimler) // sutun)))
    for i, r in enumerate(resimler):
        L.paste(r, (g * (i % sutun), y * (i // sutun)))
    L.save(yol)
    print("levha:", yol, L.size, f"{len(resimler)} kare")


def onizle(konu, a):
    b, tl, _, plan, cikis = ac(konu)
    uzun = {c["ad"]: c["son"] - c["ilk"] for c in plan}
    istek = {}
    for s in a.cekim or uzun:
        ad, _, k = s.partition(":")
        n = uzun[ad]
        istek[ad] = [int(x) for x in k.split(",")] if k else sorted({min(3, n - 1), n // 2, n - 1})
    if "hazirlik" in b:
        subprocess.run([sys.executable, b["hazirlik"]], cwd=BURASI, check=True, stdout=subprocess.DEVNULL)
    d = tempfile.mkdtemp()

    def ciz(ad):
        with open(os.path.join(d, ad + ".log"), "w+") as f:
            r = subprocess.run([BPY, b.get("sahneler", "cekimler.py"), ad, d, "--sure", str(uzun[ad] / FPS), "--kare", ",".join(map(str, istek[ad])),
                                "--gen", "330", "--ornek", "3", "--is", "1"], cwd=BURASI, stdout=f, stderr=f)
            f.seek(0)
            print(f"  {ad}", "tamam" if r.returncode == 0 else "HATA\n" + "".join(f.readlines()[-6:]), flush=True)
    with ThreadPoolExecutor(a.isci) as h:
        list(h.map(ciz, istek))
    ilk = {c["ad"]: c["ilk"] for c in plan}
    kare = sorted((ilk[os.path.basename(p)[:-9]] + int(p[-8:-4]), p) for p in glob.glob(d + "/*_????.png"))
    if not kare:
        sys.exit("hiç kare çizilemedi")
    with contextlib.redirect_stdout(io.StringIO()):
        u.yazilari_ciz(u.yazi_verisi(b, tl, plan), d, ",".join(str(k) for k in sorted({k for k, _ in kare})))
    R = []
    for k, p in kare:
        r = Image.open(p).convert("RGBA").resize(KUTU, Image.LANCZOS)
        for q in glob.glob(d + f"/yazi/*{k:04d}*.png")[:1]:
            r = Image.alpha_composite(r, Image.open(q).convert("RGBA").resize(KUTU, Image.LANCZOS))
        ImageDraw.Draw(r).text((4, 4), os.path.basename(p)[:-4], fill="white")
        R.append(r.convert("RGB"))
    levha(R, min(a.sutun, len(R)), os.path.join(cikis, "onizleme.png"))
    shutil.rmtree(d)


def oku(yol, kanal, hiz):
    x = subprocess.run(["ffmpeg", "-v", "error", "-i", yol, "-f", "f32le", "-ac", str(kanal), "-ar", str(hiz), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(x, np.float32).reshape(-1, kanal)


def duzey(yol):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", yol, "-af", "ebur128=framelog=quiet:peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    return " ".join(" ".join(s.split()) for s in r.splitlines() if re.match(r"\s+(I|LRA|Peak):", s))


def sozcukler(metin):
    return re.sub(r"[^a-zçğıöşü0-9 ]", "", metin.replace("İ", "i").replace("I", "ı").lower().replace("'", "")).split()


def dinlet(b, yol, bicim=("olduğu gibi",)):
    """Whisper'a dinletir. Bazen konuşma temizken bile cümle atlar: o zaman üç biçim de denenir (--dinle)."""
    import dinle
    r, m = dinle.recognizer(), oku(yol, 1, 16000)[:, 0]
    bos, y, n = np.zeros(6000, np.float32), len(m) // 2, 16000

    def duy(x):
        q = r.create_stream()
        q.accept_waveform(n, x)
        r.decode_stream(q)
        return q.result.text.strip()
    yollar = {"olduğu gibi": lambda: duy(m), "başında sessizlik": lambda: duy(np.concatenate([bos, m, bos])),
              "iki yarım": lambda: duy(np.concatenate([bos, m[:y + n]])) + " | " + duy(np.concatenate([bos, m[y - n:]]))}
    bek = [w for s in b["scenes"] for w in sozcukler(s["text"])]
    for ad in bicim or yollar:
        t = yollar[ad]()
        var = set(sozcukler(t))
        print(f"duyulan [{ad}] {sum(w in var for w in bek)}/{len(bek)} sözcük, duyulmayan: {', '.join(w for w in bek if w not in var) or '-'}\n    {t}", flush=True)


def ses(konu, a):
    b, tl, soz, plan, cikis = ac(konu)
    ad = b.get("ses", "ses")
    yol = u.sesi_kur(tl, soz, plan, cikis, ad)
    print("düzey:", duzey(yol))
    s, sm = importlib.import_module("ses"), importlib.import_module(ad)
    kes = {c["ad"]: c["ilk"] / FPS for c in plan}
    v, m, e = s.parcalar(tl["duration"], soz, kes, [], *getattr(sm.karistir, "ayar", ()))
    guc = lambda x: (s.suz(x, 300, 4000, 2) ** 2).mean() + 1e-12  # noqa: E731
    fark = lambda x, y: 10 * np.log10(guc(x) / guc(y))  # noqa: E731
    m, e = m.mean(1), e.mean(1)
    print("konuşmanın üstünlüğü (300-4000 Hz, dB):")
    for i, c in enumerate(tl["scenes"]):
        q = slice(int(c["start"] * SR), int(c["end"] * SR))
        f = fark(v[q], m[q] + e[q])
        print(f"  cümle {i}: müziğe {fark(v[q], m[q]):5.1f}  efekte {fark(v[q], e[q]):5.1f}  ikisine {f:5.1f}{'   ZAYIF' if f < 3 else ''}")
    W = []
    for w in tl["words"]:
        q = slice(int(w["start"] * SR), int(max(w.get("end", w["start"] + .3), w["start"] + .12) * SR))
        W.append((fark(v[q], m[q] + e[q]), "müzik" if guc(m[q]) > guc(e[q]) else "efekt", w["d"], w["start"]))
    print("  en zayıf sözcükler:", ", ".join(f"{d}@{t:.2f} {f:.1f} ({k})" for f, k, d, t in sorted(W)[:7]))
    print("çekim düzeyleri (dB):", ", ".join(f"{c['ad']} {20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9):.0f}" for c in plan
                                             for x in [oku_kes(yol, c)]))
    dinlet(b, yol)


def oku_kes(yol, c, _on={}):  # noqa: B006
    if yol not in _on:
        _on[yol] = oku(yol, 2, SR)
    return _on[yol][int(c["ilk"] / FPS * SR):int(c["son"] / FPS * SR)]


def video(konu, a):
    b, _, _, plan, cikis = ac(konu)
    yol = os.path.join(cikis, b["id"] + ".mp4")
    print(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height,r_frame_rate,nb_frames", "-show_entries",
                          "format=duration,size", "-of", "compact=p=0:nk=0", yol], capture_output=True, text=True, check=True).stdout.strip())
    # ses bir kare kısa kalınca video da bir kare erken biter: son çekimde sondan üçüncü kareye bakılır
    sec = [x for c in plan for x in (c["ilk"] + 1, (c["ilk"] + c["son"]) // 2, c["son"] - (3 if c is plan[-1] else 1))]
    g, y = 216, 384

    def kareler():
        x = subprocess.run(["ffmpeg", "-v", "error", "-i", yol, "-vf", "select='" + "+".join(f"eq(n,{k})" for k in sec) + f"',scale={g}:{y}",
                            "-vsync", "0", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
        return [Image.frombytes("RGB", (g, y), x[i:i + g * y * 3]) for i in range(0, len(x), g * y * 3)]

    def donuk():
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", yol, "-vf", "scale=270:-2,blackdetect=d=0.05:pix_th=0.06,freezedetect=n=0.0008:d=0.25",
                            "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
        return [s.split("] ")[-1] for s in r.splitlines() if re.search(r"black_start|freeze_(start|dur)", s)]
    with ThreadPoolExecutor(3) as h:
        R, D, S = h.submit(kareler), h.submit(donuk), h.submit(duzey, yol)
        print("düzey:", S.result())
        print("siyah/donuk kare:", "; ".join(D.result()) or "yok")
        R = R.result()
    if len(R) != len(sec):
        print(f"UYARI: {len(sec)} kare beklenirken {len(R)} kare okundu; videonun kare sayısı plandan farklı")
    for r, k in zip(R, sec):
        ImageDraw.Draw(r).text((3, y - 12), str(k), fill="white")
    levha(R, 12, os.path.join(cikis, "denetim.png"))
    dinlet(b, yol, () if a.dinle else ("olduğu gibi",))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("is_", metavar="iş", choices=["zaman", "onizle", "ses", "video"])
    ap.add_argument("konu")
    ap.add_argument("cekim", nargs="*")
    ap.add_argument("--isci", type=int, default=4)
    ap.add_argument("--sutun", type=int, default=9)
    ap.add_argument("--dinle", action="store_true", help="Whisper'a üç ayrı biçimde dinlet")
    a = ap.parse_args()
    {"zaman": zaman, "onizle": onizle, "ses": ses, "video": video}[a.is_](os.path.abspath(a.konu), a)
