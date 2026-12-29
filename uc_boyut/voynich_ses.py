"""Voynich videosunun sesi: gizemli müzik (celesta, yaylı pedal, koro, saat tıkırtısı, kalp atışı) ve sahne sesleri. Hepsi burada üretilir."""
import numpy as np

import make_short as ms
import ses as s
from ses import SR, TAU, dum, gum, gur, hz, koro, suz, tek, yayli, yukselis, zaman, zil

R = np.random.default_rng(1912)


# ---------------------------------------------------------------- çalgılar
def celesta(f, d=1.6, g=1.0):
    """Müzik kutusu / celesta: parlak, çabuk sönen."""
    t = zaman(d)
    y = sum(a * np.sin(TAU * f * k * t + p) * np.exp(-t / u) for k, a, u, p in ((1, 1, .55, 0), (2.0, .22, .30, 1), (3.01, .30, .16, 2), (5.42, .16, .07, 3), (8.9, .06, .03, 1)))
    return g * (y + .10 * suz(gur(d), 2500, 9000) * np.exp(-t / .006)) * np.minimum(1, t / .002)


def ped(f, d, art=.35, bir=.4):
    """Uzun yaylı pedal: ağır ağır açılıp kapanır."""
    t = zaman(d + bir)
    y = np.zeros(len(t))
    for c in (-9, -3, 4, 10):
        ff = f * 2 ** (c / 1200) * (1 + .0022 * np.sin(TAU * R.uniform(4.6, 5.6) * t + R.random() * 6))
        faz = TAU * np.cumsum(ff) / SR
        for h in range(1, 15):
            if f * h < 5200:
                y += np.sin(faz * h + R.random() * 6.28) / h ** 1.25
    return y / 4 * np.minimum(1, t / art) * np.where(t > d, np.clip(1 - (t - d) / bir, 0, 1), 1)


def titrek(f, d, hizi=13.0):
    """Tremolo yaylı: gerilim."""
    t = zaman(d)
    return ped(f, d, .05, .06)[: len(t)] * (.55 + .45 * np.abs(np.sin(TAU * hizi / 2 * t))) * np.clip((d - t) / .02, 0, 1)


def saat(yuksek):
    t = zaman(.09)
    f = 2300 if yuksek else 1750
    return (np.sin(TAU * f * t) * np.exp(-t / .006) + .6 * suz(gur(.09), 1500, 7000) * np.exp(-t / .004) + .5 * np.sin(TAU * 640 * t) * np.exp(-t / .012)) * np.minimum(1, t / .0006)


def geri_vurus(d=1.1):
    """Ters çevrilmiş zil: kesmeye doğru emilen ses."""
    return zil(d, .35)[::-1] * np.linspace(0, 1, int(d * SR)) ** 1.5


# ---------------------------------------------------------------- sahne sesleri
def yaprak_sesi(d=.32):
    """Eski, kalın bir sayfanın dönüşü."""
    t = zaman(d)
    p = t / d
    y = suz(gur(d), 700, 5200) * (.35 + .65 * np.abs(np.sin(TAU * R.uniform(9, 14) * t + R.random() * 6))) * np.sin(np.pi * p ** .7) ** 1.4
    cit = np.zeros(len(t))
    for _ in range(26):                      # parşömen çıtırtısı
        i = R.integers(0, len(t) - 200)
        cit[i:i + 160] += R.uniform(.3, 1) * R.standard_normal(160) * np.exp(-np.arange(160) / 26)
    return (y + .5 * suz(cit, 1400, 8000) * np.sin(np.pi * p)) * .55


def tuy_sesi(d):
    """Tüy kalemin parşömendeki cızırtısı."""
    t = zaman(d)
    e = np.clip(np.sin(TAU * 3.6 * t + .8 * np.sin(TAU * 1.3 * t)), 0, 1) ** .7 * (.7 + .3 * np.sin(TAU * 21 * t))
    return suz(gur(d), 1700, 6800, 2) * e * .5


def isilti(d, n, f0=1400, f1=5200):
    """Peri tozu: küçük çınlamalar."""
    y = np.zeros(int((d + .5) * SR))
    for i in range(n):
        c = celesta(R.choice([hz(k) for k in ("D6", "F6", "A6", "D7", "E7", "A7")]), .5, R.uniform(.25, 1))
        a = int((i + R.random()) / n * d * SR)
        b = min(len(y), a + len(c))
        y[a:b] += c[: b - a]
    return y


def buyume():
    """Bitkinin yerden fırlaması: yükselen esnek ses."""
    t = zaman(.5)
    f = R.uniform(.85, 1.25)
    y = np.sin(TAU * np.cumsum(f * (170 + 520 * (t / .5) ** 1.6)) / SR + 2.2 * np.sin(TAU * 27 * t)) * np.sin(np.pi * np.clip(t / .5, 0, 1)) ** 1.3
    return .45 * y + .5 * suz(gur(.5), 900, 4200) * np.sin(np.pi * t / .5) ** 2


def tus_sesi():
    """Şifre makinesinin tuşu."""
    t = zaman(.11)
    f = R.uniform(.9, 1.12)
    return (suz(gur(.11), 1100, 6500) * np.exp(-t / .006) + .7 * np.sin(TAU * 410 * f * t) * np.exp(-t / .016) + .3 * np.sin(TAU * 2900 * f * t) * np.exp(-t / .010)) * np.minimum(1, t / .0006)


def kagit_patlamasi():
    """Kâğıtların masadan havaya savrulması."""
    t = zaman(1.2)
    y = suz(gur(1.2), 500, 5600) * np.minimum(1, t / .015) * np.exp(-t / .30)
    for _ in range(9):
        a, k = int(R.uniform(.03, .75) * SR), yaprak_sesi(R.uniform(.18, .34))
        b = min(len(y), a + len(k))
        y[a:b] += R.uniform(.4, .9) * k[: b - a]
    return y


def ruzgar(d):
    t = zaman(d)
    return suz(gur(d), 250, 1100, 1.5) * (.6 + .4 * np.sin(TAU * .45 * t + 1)) * np.minimum(1, t / .3) * np.minimum(1, (d - t) / .3)


# ---------------------------------------------------------------- beste (re minör; her kesme bir ölçü başı)
def muzik(sure, kes):
    n = int((sure + 3) * SR)
    kuru, islak = np.zeros((n, 2)), np.zeros((n, 2))

    def cal(x, t, g=1.0, pan=.5, oda=.5):
        ms.add_at(kuru, x, t, g, pan)
        ms.add_at(islak, x, t, g * oda, 1 - pan)

    ad = [k for k, _ in sorted(kes.items(), key=lambda q: q[1])]
    son = {a: (kes[ad[i + 1]] if i + 1 < len(ad) else sure) for i, a in enumerate(ad)}

    def bol(a, adet):
        return kes[a], (son[a] - kes[a]) / adet

    def ezgi(a, adet, notalar, g=1.0, okt=1):
        """Celesta ezgisi: '.' susar; her ses biraz sağa sola gezer."""
        t0, b = bol(a, adet)
        for i in range(adet):
            k = notalar[i % len(notalar)]
            if k != ".":
                cal(celesta(hz(k) * okt, 1.5), t0 + i * b, .20 * g * (1.15 if i % 4 == 0 else .85), .30 + .40 * ((i * 3) % 5) / 4, .8)

    def akor(notalar, t, d, g=1.0, tur="ped"):
        for i, k in enumerate(notalar):
            p = .25 + .5 * i / max(1, len(notalar) - 1)
            cal(ped(hz(k), d) if tur == "ped" else koro(hz(k), d, 1.0, .25), t, (.15 if tur == "ped" else .24) * g, p, .7)

    # dip ses: re pedalı
    t = zaman(sure + .4)
    ds = sum(a * np.sin(TAU * f * t + p) for f, a, p in ((hz("D2"), .5, 0), (hz("D2") * 1.003, .4, 1), (hz("A2"), .28, 2), (hz("D3") * 1.002, .18, 3)))
    cal(ds * np.minimum(1, t / .05) * (.8 + .2 * np.sin(TAU * .23 * t)), 0, .10, .5, .2)

    # saat tıkırtısı: 'pes' anına kadar hiç durmaz, orada susar
    for a, adet in (("kitap", 6), ("bulus", 5), ("katip", 6), ("sayfa", 4), ("yazi", 4), ("bitki", 8), ("cozucu", 6)):
        t0, b = bol(a, adet)
        for i in range(adet):
            cal(saat(i % 2 == 0), t0 + i * b, .55 if a != "cozucu" else .78, .62 if i % 2 else .38, .5)

    # kitap: hemen gizemli tema
    cal(gum(), 0, .62)
    cal(zil(2.2, .6), 0, .20, .6)
    t0, d = kes["kitap"], son["kitap"] - kes["kitap"]
    akor(["D3", "A3", "D4", "F4"], t0, d * .52, 1.1)
    akor(["D4", "F4", "A4"], t0, d * .52, .9, "koro")
    akor(["Bb2", "F3", "Bb3", "D4"], t0 + d * .5, d * .5, 1.0)
    akor(["D4", "F4", "Bb4"], t0 + d * .5, d * .5, .8, "koro")
    ezgi("kitap", 12, ["D5", "A5", "F5", "E5", "F5", "A5", "D6", "C#6", "D6", "Bb5", "F5", "E5"], 1.25)
    # bulus: 1912, hafif vals
    t0, d = kes["bulus"], son["bulus"] - kes["bulus"]
    akor(["G2", "D3", "G3", "Bb3"], t0, d, 1.0)
    ezgi("bulus", 9, ["G5", "D5", "Bb5", "A5", "F5", "D5", "G5", "A5", "Bb5"], 1.0)
    cal(dum(58, .25), t0, .45)
    # katip: çok eski, ilahi gibi
    t0, d = kes["katip"], son["katip"] - kes["katip"]
    akor(["D3", "A3", "D4"], t0, d * .55, .9, "koro")
    akor(["C3", "G3", "C4", "E4"], t0 + d * .52, d * .48, .9, "koro")
    akor(["D3", "A3"], t0, d, .8)
    ezgi("katip", 8, ["D5", ".", "F5", "E5", "D5", ".", "C5", "."], .8)
    cal(dum(50, .35), t0, .50)
    # sayfa: hızlanan kalp ve yaylı
    t0, b = bol("sayfa", 8)
    for i, k in enumerate(["D3", "F3", "A3", "D4", "E3", "G3", "Bb3", "E4"]):
        cal(yayli(hz(k), b * .8, 1.0), t0 + i * b, .44, .35 + .3 * (i % 2), .4)
        cal(yayli(hz(k) * 2, b * .7, .8), t0 + i * b, .34, .65 - .3 * (i % 2), .4)
    akor(["Bb2", "F3", "D4"], t0, b * 8, 1.0)
    cal(yukselis(.9), kes["yazi"] - .9, .34)
    # yazi: altın harfler, büyü
    t0, d = kes["yazi"], son["yazi"] - kes["yazi"]
    cal(gum(), t0, .60)
    akor(["A2", "E3", "A3", "C#4"], t0, d, 1.0)
    akor(["A4", "C#5", "E5"], t0, d, .75, "koro")
    ezgi("yazi", 12, ["A5", "C#6", "E6", "A6", "E6", "C#6", "Bb5", "D6", "F6", "E6", "C#6", "A5"], 1.0)
    # bitki: tuhaf ve hareketli
    t0, d = kes["bitki"], son["bitki"] - kes["bitki"]
    akor(["D3", "A3", "D4", "F4"], t0, d * .5, 1.0)
    akor(["Eb3", "Bb3", "Eb4", "G4"], t0 + d * .5, d * .5, 1.0)
    ezgi("bitki", 16, ["D5", "F5", "A5", "D6", "C#6", "A5", "F5", "E5", "Eb5", "G5", "Bb5", "Eb6", "D6", "Bb5", "G5", "F5"], 1.15)
    t1, b = bol("bitki", 8)
    for i in range(8):
        cal(yayli(hz(("D2", "D3", "A2", "D3", "Eb2", "Eb3", "Bb2", "Eb3")[i]), b * .5, 1.0), t1 + i * b, .30, .42, .4)
    # cozucu: gerilim
    t0, b = bol("cozucu", 12)
    d = b * 12
    for k, p in (("D4", .3), ("Eb4", .7), ("A3", .5)):
        cal(titrek(hz(k), d) * np.linspace(.45, 1.15, int(d * SR)), t0, .22, p, .5)
    for i in range(12):
        cal(yayli(hz(("D2", "D3", "F3", "D3", "E3", "D3")[i % 6]), b * .7, 1.0), t0 + i * b, .26 + .012 * i, .4 + .2 * (i % 2), .3)
        if i % 3 == 0:
            cal(dum(62, .18), t0 + i * b, .42)
    cal(geri_vurus(.9), kes["pes"] - .9, .55)
    # pes: dev vuruş, sonra boşluk
    t0, d = kes["pes"], son["pes"] - kes["pes"]
    cal(gum(), t0, 1.0)
    cal(dum(44, .5), t0, .9)
    cal(zil(2.0, .5), t0, .34, .4)
    akor(["D3", "Ab3", "D4", "Eb4"], t0, d * .72, 1.5)
    akor(["D4", "Eb4", "Ab4"], t0, d * .72, 1.0, "koro")
    for i, k in enumerate(("Ab5", "F5", "Eb5", "D5")):
        cal(celesta(hz(k), 1.2), t0 + d * (.35 + .15 * i), .17, .35 + .1 * i, .9)
    cal(yukselis(.7), kes["sen"] - .7, .36)
    # sen: kalp atışı ve soru; tema açılıştaki yere bağlanır (döngü)
    t0, d = kes["sen"], sure - kes["sen"]
    cal(gum(), t0, .70)
    akor(["D3", "A3", "D4", "F4"], t0, d * .5, 1.1)
    akor(["D4", "F4", "A4"], t0, d * .5, .85, "koro")
    akor(["A2", "E3", "A3", "C#4"], t0 + d * .5, d * .55, 1.15)
    akor(["C#4", "E4", "A4"], t0 + d * .5, d * .55, .9, "koro")
    for i in range(4):
        cal(dum(56, .16), t0 + (.05 + .25 * i) * d, .50)
        cal(dum(50, .14), t0 + (.05 + .25 * i) * d + .17, .34)
    ezgi("sen", 10, ["D5", "A5", "F5", "E5", "F5", "A5", "C#6", "E6", "A6", "."], 1.2)

    tz = zaman(2.6)
    for k in (0, 1):
        ir = suz(np.random.default_rng(9 + k).standard_normal(len(tz)), 200, 5600, 1) * np.exp(-tz / .62)
        kuru[:, k] += ms.fft_convolve(islak[:, k], ir / np.sqrt((ir ** 2).sum()))[:n]
    y = kuru[: int(sure * SR)]
    for k in (0, 1):                         # telefon hoparlörü dipteki sesleri çalmaz
        y[:, k] -= .60 * suz(y[:, k], None, 120, 1)
    y = y / np.percentile(np.abs(y), 99.5)
    y = np.tanh(.95 * y)
    return y / np.abs(y).max()


def sahne_sesleri(sure, kes, an):
    y = np.zeros((int(sure * SR), 2))

    def koy(x, t, g, pan=.5):
        ms.add_at(y, x, t, g, pan)
    son = sorted(kes.values())[1:] + [sure]                             # her çekimin bittiği an
    bit = {a: next(q for q in son if q > t) for a, t in kes.items()}
    koy(isilti(2.6, 26), kes["kitap"] + .05, .16, .55)
    koy(yaprak_sesi(.75), kes["kitap"] + .75, .62, .5)                 # açılışta dönen yaprak
    koy(yaprak_sesi(.40), kes["bulus"] + .10, .34, .45)
    d = bit["katip"] - kes["katip"]
    koy(tuy_sesi(d - .1), kes["katip"] + .05, .62, .56)
    for i in range(14):                                                # sayfalar: çekimdeki yapraklarla aynı aralık
        t = kes["sayfa"] - .16 + i * .135
        if t + .1 < bit["sayfa"] and t > 0:
            koy(yaprak_sesi(.26), t, .70, .35 + .3 * (i % 2))
    koy(isilti(1.7, 30), kes["yazi"] + .02, .20, .45)
    for i, g in enumerate((.02, .30, .62, .95, 1.25, 1.55)):           # bitkilerin çıkış anları
        koy(buyume(), kes["bitki"] + g, .42, .3 + .4 * ((i * 2) % 5) / 4)
    koy(isilti(2.0, 14), kes["bitki"] + 1.2, .12, .6)
    t = kes["cozucu"] + .06
    while t < bit["cozucu"] - .05:
        koy(tus_sesi(), t, R.uniform(.28, .46), .72)
        t += R.uniform(.09, .20)
    koy(gum(), kes["pes"], .45)                                         # vuruş, konuşmanın altında kısılmasın
    koy(kagit_patlamasi(), kes["pes"], .85, .5)
    d = bit["sen"] - kes["sen"]
    koy(ruzgar(d), kes["sen"], .30, .5)
    koy(ms.sfx_whoosh(R, .38), kes["sen"] + .50, 1.1, .4)               # kol uzanıyor
    koy(isilti(1.6, 14), kes["sen"] + .85, .14, .5)
    for a in kes:
        if kes[a] > 0:
            koy(ms.sfx_whoosh(R, .42), kes[a] - .22, .55, R.uniform(.35, .65))
    return y


def karistir(sure, ses, kes, an, cikis):
    return s.karistir(sure, ses, kes, an, cikis, .30, .85, muzik, sahne_sesleri)
