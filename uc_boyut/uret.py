"""3D kısa videoyu baştan sona üretir: seslendirme → çekimler → yazılar → ses → birleştirme.

    python3 uc_boyut/uret.py uc_boyut/fatih-gemiler.json [--adim kare,yazi,ses,birlestir] [--isci 4]

JSON'da isteğe bağlı: sahneler (çekim dosyası), hazirlik (önce çalışacak resim betiği), ses (müzik/efekt modülü), ornek (ışın sayısı), yerine (sırada
bu videonun yerini aldığı bilgi), çekimlerde vurus ve parla (kesmedeki sarsıntı ve flaş gücü).
Çizilmiş kareler atlanır; yarıda kesilirse aynı komut kaldığı yerden sürer.
Yayın: JSON'da "yerine" varsa gunluk.py hazirla bu videoyu kendisi bulur. Yoksa --adim yayin videoyu yükleme linkine koyup yükleme bilgisini yazar. Windsor'a yükledikten sonra
python3 gunluk.py bitir <id> <video_id>; o günün otomatik görevi "zaten yüklendi" deyip durur, sıradaki videolar bir gün kayar.
Blender (bpy) yoksa: python3 -m venv cache/bpy-venv && cache/bpy-venv/bin/pip install bpy pillow
"""
import argparse
import importlib
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

BURASI = os.path.dirname(os.path.abspath(__file__))
KOK = os.path.dirname(BURASI)
sys.path[:0] = [KOK, BURASI]
import make_short as ms  # noqa: E402

FPS = 24
BPY = os.path.join(KOK, "cache", "bpy-venv", "bin", "python")


def kesimler(bilgi, tl):
    """Her çekimin ilk ve son karesi, seslendirmenin kelime zamanlarına göre."""
    bas = []
    for c in bilgi["cekimler"]:
        s = tl["scenes"][c["sahne"]]
        t = tl["words"][s["w0"] + c["kelime"]]["start"] - 0.04 if "kelime" in c else s["start"]
        bas.append(round(t * FPS))
    bas.append(round(tl["duration"] * FPS))
    return [dict(c, ilk=a, son=b) for c, a, b in zip(bilgi["cekimler"], bas, bas[1:])]


def kareleri_ciz(plan, klasor, isci, betik="cekimler.py", ornek=5, parca=36):
    os.makedirs(klasor, exist_ok=True)
    isler = []
    for c in plan:
        n = c["son"] - c["ilk"]
        k = max(1, round(n / parca))
        for i in range(k):
            a, b = n * i // k, n * (i + 1) // k
            if not all(os.path.exists(os.path.join(klasor, f"{c['ad']}_{j:04d}.png")) for j in range(a, b)):
                isler.append((c["ad"], n, a, b))
    t0 = time.time()

    def yap(i):
        ad, n, a, b = i
        kayit = os.path.join(klasor, f"{ad}_{a}.log")
        with open(kayit, "w") as f:
            r = subprocess.run([BPY, betik, ad, klasor, "--sure", str(n / FPS), "--fps", str(FPS), "--aralik", f"{a}:{b}", "--ornek", str(ornek), "--is", "1"], cwd=BURASI, stdout=f, stderr=f)
        print(f"  {ad} {a}-{b} {'tamam' if r.returncode == 0 else 'HATA, bkz. ' + kayit} ({time.time() - t0:.0f} sn)", flush=True)
        return r.returncode
    with ThreadPoolExecutor(isci) as h:
        if any(list(h.map(yap, isler))):
            sys.exit("bazı kareler çizilemedi")


def yazi_verisi(bilgi, tl, plan):
    """Başlık ve alt yazı zamanları (cümle düzeninde, asıl metinden)."""
    kel = []
    for sc, b in zip(tl["scenes"], bilgi["scenes"]):
        t = b["text"].split()
        assert len(t) == sc["w1"] - sc["w0"], (len(t), sc)
        kel += t
    sah = [dict(s, kind="fact") for s in tl["scenes"]]      # açılış cümlesine de alt yazı
    oto, parca = ms.make_chunks(tl["words"], sah), []
    for si, (sc, b) in enumerate(zip(tl["scenes"], bilgi["scenes"])):
        if "bol" in b:                                       # elle bölme: her satırda kaç kelime olacağı
            i, grup = sc["w0"], []
            for k in b["bol"]:
                grup.append(list(range(i, i + k)))
                i += k
        else:
            grup = [c["w"] for c in oto if c["scene"] == si]
        for g, sonra in zip(grup, grup[1:] + [None]):
            parca.append({"bas": tl["words"][g[0]]["start"], "son": tl["words"][sonra[0]]["start"] if sonra else sc["end"],
                          "k": [{"y": kel[i], "bas": tl["words"][i]["start"]} for i in g]})
    parca[0]["bas"] = 0
    baslik = [{"bas": c["ilk"] / FPS, "son": c["son"] / FPS, "yazi": c["baslik"], "alt": c.get("alt"), "boy": c.get("boy")} for c in plan if c.get("baslik")]
    parla = [{"t": c["ilk"] / FPS, "g": c.get("parla", 0.30)} for c in plan[1:]]
    return {"fps": FPS, "kare": plan[-1]["son"], "baslik": baslik, "parca": parca, "parla": parla}


def yazilari_ciz(veri, cikis, kare=None):
    yol = os.path.join(cikis, "yazi.json")
    with open(yol, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False)
    subprocess.run(["node", os.path.join(BURASI, "yazi", "yazi.cjs"), yol, os.path.join(cikis, "yazi"), "3"] + ([f"--kare={kare}"] if kare else []), check=True)


def sesi_kur(tl, ses, plan, cikis, beste="ses"):
    sm = importlib.import_module(beste)
    kes = {c["ad"]: c["ilk"] / FPS for c in plan}
    an = []
    if "kutuk" in kes:                       # kütüklerin yere değdiği anlar (cekimler.c_kutuk ile aynı hesap)
        c = next(c for c in plan if c["ad"] == "kutuk")
        d = (c["son"] - c["ilk"]) / FPS
        an = [0.02 + (d - 0.85) * i / 12 + 0.42 for i in range(13)]
    yol = os.path.join(cikis, "ses.wav")
    sm.karistir(tl["duration"], ses, kes, an, yol)
    return yol


def yayina_hazirla(bilgi, hedef):
    """Videoyu yükleme linkine koyar; son satıra gunluk.py hazirla ile aynı düzende JSON yazar."""
    import gunluk as g
    pub = g.load_published()
    if pub and pub[-1].get("date") == g.today():
        sys.exit(f"bugün zaten video yüklendi: {pub[-1]['fact_id']}")
    if sum(p.get("pacific_day") == g.pacific_day() for p in pub) >= g.WINDSOR_DAILY_LIMIT:
        sys.exit(f"Windsor günlük hakkı dolu, yenisi {g.windsor_reset():%d.%m.%Y %H:%M}'de açılır")
    ne_zaman = g.publish_time()
    aciklama = ms.build_description(bilgi).split("\n\nEmoji görselleri:")[0]       # 3D videoda emoji görseli yok
    print(json.dumps({"fact_id": bilgi["id"], "video_url": g.push_video(hedef), "title": bilgi["title"], "description": aciklama, "tags": bilgi.get("tags", []),
                      "category_id": "27", "made_for_kids": False, "privacy_status": "private" if ne_zaman else "public",
                      "publish_at": ne_zaman.isoformat() if ne_zaman else None}, ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("bilgi")
    ap.add_argument("--adim", default="kare,yazi,ses,birlestir")
    ap.add_argument("--isci", type=int, default=4)
    ap.add_argument("--yazi-kare", help="yalnız bu yazı kareleri, ör. 0,40")
    a = ap.parse_args()
    bilgi = ms.load_fact(a.bilgi)
    cikis = os.path.join(KOK, "out", bilgi["id"])
    os.makedirs(cikis, exist_ok=True)
    hedef = os.path.join(cikis, bilgi["id"] + ".mp4")
    if a.adim == "yayin":
        return yayina_hazirla(bilgi, hedef)
    tl, ses = ms.build(bilgi, ms.DEFAULT_VOICE, "+6%", allow_fallback=False)
    plan = kesimler(bilgi, tl)
    print("çekimler:", ", ".join(f"{c['ad']} {c['ilk']}-{c['son']}" for c in plan), flush=True)
    adim = a.adim.split(",")
    if "kare" in adim:
        if "hazirlik" in bilgi:                      # sahnelerin kullandığı resimler
            subprocess.run([sys.executable, bilgi["hazirlik"]], cwd=BURASI, check=True, stdout=subprocess.DEVNULL)
        kareleri_ciz(plan, os.path.join(cikis, "kare"), a.isci, bilgi.get("sahneler", "cekimler.py"), bilgi.get("ornek", 5))
    if "yazi" in adim:
        yazilari_ciz(yazi_verisi(bilgi, tl, plan), cikis, a.yazi_kare)
    if "ses" in adim:
        sesi_kur(tl, ses, plan, cikis, bilgi.get("ses", "ses"))
    if "birlestir" in adim:
        from birlestir import birlestir
        birlestir(plan, cikis, FPS, os.path.join(cikis, "ses.wav"), hedef, a.isci, bilgi["title"])
        print("video:", hedef, f"{os.path.getsize(hedef) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
