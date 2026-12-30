"""3D videonun sesi: seslendirme + destansı müzik (davul, yaylı, pirinç, koro) + sahne sesleri. Hepsi burada üretilir, hazır kayıt yok."""
import os

import numpy as np

import make_short as ms

SR = ms.SR
TAU = 2 * np.pi
R = np.random.default_rng(1453)


def hz(n):
    """'D3' -> Hz"""
    ad = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[n[0]] + n.count("#") - n[1:].count("b")
    return 440 * 2 ** ((ad + 12 * (int(n[-1]) + 1) - 69) / 12)


def zaman(d):
    return np.arange(int(d * SR)) / SR


def suz(x, alt=None, ust=None, dik=2.0):
    """Yumuşak kenarlı bant süzgeci (Fourier)."""
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = np.ones(len(f))
    if alt:
        g *= 1 / (1 + (alt / np.maximum(f, 1e-3)) ** (2 * dik))
    if ust:
        g *= 1 / (1 + (f / ust) ** (2 * dik))
    return np.fft.irfft(np.fft.rfft(x) * g, len(x))


def gur(d):
    return R.standard_normal(int(d * SR))


# ---------------------------------------------------------------- çalgılar
def dum(f0=54, uz=0.30):
    """Kös / büyük davul."""
    t = zaman(1.3)
    y = np.sin(TAU * np.cumsum(f0 * (1 + 1.7 * np.exp(-t / 0.030))) / SR) * np.exp(-t / uz)
    y += 0.25 * np.sin(TAU * f0 * 1.59 * t) * np.exp(-t / 0.12) + 0.5 * suz(gur(1.3), 60, 900) * np.exp(-t / 0.028)
    return np.tanh(1.7 * y) * np.minimum(1, t / 0.002)


def tek():
    t = zaman(0.25)
    return (0.8 * suz(gur(0.25), 900, 4200) * np.exp(-t / 0.022) + 0.4 * np.sin(TAU * 330 * t) * np.exp(-t / 0.035)) * np.minimum(1, t / 0.001)


def zil(d=2.0, uz=0.55):
    t = zaman(d)
    y = suz(gur(d), 4200, 13000) * np.exp(-t / uz)
    for f in (3170, 4230, 5410, 6890, 8210):
        y += 0.10 * np.sin(TAU * f * t + R.random() * 6) * np.exp(-t / (uz * 0.8))
    return y * np.minimum(1, t / 0.002) * 0.6


def yayli(f, d, g=1.0):
    """Kısa, sert yaylı vuruşu (çello/kontrbas)."""
    t = zaman(d + 0.25)
    y = np.zeros(len(t))
    for c in (-6, 0, 7):
        for h in range(1, 13):
            if f * h < 6000:
                y += np.sin(TAU * f * 2 ** (c / 1200) * h * t + R.random() * 6.28) / h ** 1.05 * np.exp(-t * (1 + 0.22 * h) / 0.30)
    return g * y / 3 * np.minimum(1, t / 0.008) * np.where(t > d, np.exp(-(t - d) / 0.05), 1)


def pirinc(f, d, g=1.0, art=0.05):
    """Pirinç: güçlendikçe parlaklaşır."""
    t = zaman(d + 0.45)
    e = np.minimum(1, t / art) * (0.82 + 0.18 * np.exp(-t / 0.25)) * np.where(t > d, np.exp(-(t - d) / 0.13), 1)
    vib = 1 + 0.0035 * np.sin(TAU * 5.1 * t) * np.clip((t - 0.25) / 0.3, 0, 1)
    y = np.zeros(len(t))
    for c in (-5, 4):
        faz = TAU * np.cumsum(f * 2 ** (c / 1200) * vib) / SR
        for h in range(1, 16):
            if f * h < 7000:
                y += np.sin(faz * h + R.random()) * e ** (1 + 0.16 * h) / h ** 0.85
    return g * y / 2


def koro(f, d, g=1.0, art=0.22):
    """'Aa' diyen koro: çok sesli, formantlı."""
    t = zaman(d + 0.7)
    e = np.minimum(1, t / art) * np.where(t > d, np.exp(-(t - d) / 0.25), 1)
    y = np.zeros(len(t))
    for _ in range(4):
        ff = f * 2 ** (R.uniform(-13, 13) / 1200) * (1 + 0.004 * np.sin(TAU * R.uniform(4.5, 6) * t + R.random() * 6))
        faz = TAU * np.cumsum(ff) / SR
        for h in range(1, 26):
            fr = f * h
            if fr > 5000:
                break
            a = sum(k * np.exp(-((fr - m) / b) ** 2) for m, b, k in ((720, 210, 1.0), (1150, 230, 0.6), (2800, 420, 0.22))) + 0.10 / h
            y += a * np.sin(faz * h + R.random() * 6.28)
    return g * y / 4 * e


def yukselis(d):
    """Geçiş öncesi yükselen hışırtı."""
    t = zaman(d)
    p = t / d
    y = suz(gur(d), 500, 2500) * (1 - p) + suz(gur(d), 2500, 9000) * p
    return y * p ** 2.2 * 0.5


def gum():
    """Sahne vuruşu: derine inen patlama."""
    t = zaman(2.4)
    y = np.sin(TAU * np.cumsum(30 + 62 * np.exp(-t / 0.22)) / SR) * np.exp(-t / 0.62)
    return np.tanh(1.5 * (y + 0.6 * suz(gur(2.4), 40, 420) * np.exp(-t / 0.16))) * np.minimum(1, t / 0.003)


# ---------------------------------------------------------------- sahne sesleri
def zincir_sesi():
    t = zaman(0.7)
    y = sum(a * np.sin(TAU * f * R.uniform(.96, 1.05) * t + R.random() * 6) * np.exp(-t / u) for f, a, u in ((690, .6, .10), (1130, 1, .13), (1790, .8, .10), (2560, .7, .08), (3700, .5, .06), (5200, .3, .04)))
    return (y + 1.4 * suz(gur(0.7), 1500, 7000) * np.exp(-t / 0.018)) * np.minimum(1, t / 0.001) * 0.4


def kilic_sesi():
    t = zaman(1.5)
    y = 0.8 * suz(gur(1.5), 3200, 12000) * np.clip(t / 0.28, 0, 1) ** 2 * np.where(t > 0.28, np.exp(-(t - 0.28) / 0.07), 1)
    for f, u in ((2950, .5), (4180, .42), (5630, .36), (7240, .25), (8900, .18)):
        y += 0.20 * np.sin(TAU * f * t + 4 * np.sin(TAU * 3 * t) * 0.05) * np.clip((t - 0.16) / 0.12, 0, 1) * np.exp(-np.maximum(t - 0.26, 0) / u)
    return y


def kutuk_sesi():
    t = zaman(0.5)
    f = R.uniform(0.9, 1.12)
    y = np.sin(TAU * np.cumsum(70 * f * (1 + 0.8 * np.exp(-t / 0.02))) / SR) * np.exp(-t / 0.09)
    y += 0.7 * np.sin(TAU * 236 * f * t) * np.exp(-t / 0.045) + 0.5 * np.sin(TAU * 410 * f * t) * np.exp(-t / 0.028) + 0.5 * suz(gur(0.5), 150, 1800) * np.exp(-t / 0.02)
    return y * np.minimum(1, t / 0.001)


def deniz_sesi(d):
    t = zaman(d)
    return suz(gur(d), 180, 2200, 1.0) * (0.55 + 0.45 * np.sin(TAU * 0.33 * t + 1) * np.sin(TAU * 0.13 * t)) * np.minimum(1, t / 0.25) * np.minimum(1, (d - t) / 0.25) * 0.5


# ---------------------------------------------------------------- beste
def muzik(sure, kes):
    """kes: çekim adı -> başlangıç saniyesi. Her kesme bir ana vuruşa denk gelir."""
    n = int((sure + 3) * SR)
    kuru, islak = np.zeros((n, 2)), np.zeros((n, 2))

    def cal(x, t, g=1.0, pan=0.5, oda=0.35):
        ms.add_at(kuru, x, t, g, pan)
        ms.add_at(islak, x, t, g * oda, 1 - pan)

    ad = [k for k, _ in sorted(kes.items(), key=lambda q: q[1])]
    son = {a: (kes[ad[i + 1]] if i + 1 < len(ad) else sure) for i, a in enumerate(ad)}

    def vurus(a, adet, b=None):
        """Bölümü eşit vuruşlara böl: başlangıç zamanları ve vuruş boyu."""
        s, e = kes[a], son[b or a]
        return s + np.arange(adet) * (e - s) / adet, (e - s) / adet

    def davul(vt, b, kalip, g=1.0):
        """kalip: sekizliklerde D (düm), t (tek), . (sus)"""
        for i, k in enumerate(kalip):
            t = vt[0] + i * b / 2
            if t < vt[-1] + b - 0.01:
                if k == "D":
                    cal(dum(), t, 0.95 * g, 0.5)
                elif k == "d":
                    cal(dum(74, 0.2), t, 0.55 * g, 0.42)
                elif k == "t":
                    cal(tek(), t, 0.62 * g, 0.62)

    def dizi(vt, b, notalar, g=1.0, okt=1.0):
        """Sekizlik yaylı ostinatosu."""
        for i in range(len(vt) * 2):
            f = hz(notalar[i % len(notalar)]) * okt
            v = g * (1.0 if i % 4 == 0 else 0.72)
            cal(yayli(f, b / 2 * 0.8, v), vt[0] + i * b / 2, 0.20, 0.40)
            cal(yayli(f * 2, b / 2 * 0.7, v), vt[0] + i * b / 2, 0.22, 0.30)
            cal(yayli(f * 4, b / 2 * 0.6, v), vt[0] + i * b / 2, 0.13, 0.70)

    def akor(notalar, t, d, g=1.0, tur=pirinc, art=0.05):
        for i, k in enumerate(notalar):
            cal(tur(hz(k), d, 1.0, art), t, (0.17 if tur is pirinc else 0.24) * g, 0.28 + 0.44 * i / max(1, len(notalar) - 1), 0.5)

    # dip ses: baştan sona D
    t = zaman(sure + 0.4)
    ds = sum(a * np.sin(TAU * f * t + p) for f, a, p in ((hz("D1"), .6, 0), (hz("D1") * 1.004, .5, 1), (hz("D2"), .5, 2), (hz("A2"), .16, 3), (hz("D2") * 2.003, .12, 4)))
    cal(ds * np.minimum(1, t / 0.05) * (0.8 + 0.2 * np.sin(TAU * 0.21 * t)), 0, 0.12, 0.5, 0.2)

    # açılış: hemen tam güç
    vt, b = vurus("tepe", 7)
    cal(gum(), 0, 0.75)
    cal(zil(), 0, 0.30, 0.6)
    davul(vt, b, "D.t.D.t.Dt.tDd")
    dizi(vt, b, ["D2", "D2", "F2", "D2", "E2", "D2", "C2", "D2"])
    akor(["D3", "A3", "D4", "F4"], vt[0], b * 2.6)
    akor(["Bb2", "F3", "Bb3", "D4"], vt[3], b * 1.7, 0.9)
    akor(["C3", "G3", "C4", "E4"], vt[5], b * 1.7, 0.95)
    # zincir: gizemli, hafif
    vt, b = vurus("zincir", 8, "durdu")
    dizi(vt, b, ["D2", "A2", "D2", "F2"], 0.55)
    akor(["D3", "F3", "A3"], vt[0], b * 3, 0.8, koro, 0.3)
    davul(vt, b, "D.......D...d.d.", 0.75)
    akor(["Bb2", "D3", "F3", "Bb3"], kes["durdu"], son["durdu"] - kes["durdu"] - 0.1, 0.62)
    # emir: gerilim, kalp atışı
    vt, b = vurus("emir", 7)
    akor(["G2", "D3", "G3", "Bb3"], vt[0], b * 3.6, 0.75, koro, 0.4)
    akor(["A2", "E3", "A3", "C#4"], vt[4], b * 2.8, 0.95, koro, 0.3)
    davul(vt, b, "Dd..Dd..Dd.dDdDd", 0.62)
    cal(yukselis(1.25), kes["kilic"] - 1.25, 0.50)
    # kılıç: patlama
    vt, b = vurus("kilic", 4)
    cal(gum(), vt[0], 1.0)
    cal(zil(2.4, 0.7), vt[0], 0.42, 0.4)
    akor(["D2", "D3", "A3", "D4", "A4"], vt[0], b * 3.3, 1.25)
    akor(["D4", "F#4", "A4"], vt[0], b * 3.3, 0.9, koro, 0.06)
    davul(vt, b, "D...D.dd")
    # kütükler: iş temposu
    vt, b = vurus("kutuk", 6)
    dizi(vt, b, ["D2", "D2", "F2", "D2", "G2", "D2", "F2", "E2"], 1.05)
    davul(vt, b, "D.ttD.t.D.dd", 0.85)
    akor(["D3", "A3", "D4"], vt[0], b * 2.8, 0.55)
    akor(["F3", "C4", "F4"], vt[3], b * 2.8, 0.65)
    # kervan: en geniş yer
    vt, b = vurus("yetmis", 8)
    cal(gum(), vt[0], 0.8)
    cal(zil(2.2, 0.6), vt[0], 0.34, 0.62)
    davul(vt, b, "D.t.Dtt.D.t.DdDd")
    dizi(vt, b, ["Bb1", "Bb1", "D2", "F2", "Bb1", "Bb1", "D2", "F2", "C2", "C2", "E2", "G2", "C2", "C2", "E2", "G2"], 0.95)
    akor(["Bb2", "F3", "Bb3", "D4"], vt[0], b * 3.8, 1.0)
    akor(["C3", "G3", "C4", "E4"], vt[4], b * 3.8, 1.05)
    akor(["D4", "F4", "Bb4"], vt[0], b * 3.8, 0.85, koro)
    akor(["E4", "G4", "C5"], vt[4], b * 3.8, 0.9, koro)
    for i, d, k in ((0, 1.5, "D4"), (1.5, .5, "F4"), (2, 2, "G4"), (4, 1.5, "E4"), (5.5, .5, "G4"), (6, 2, "A4")):
        cal(pirinc(hz(k), b * d * 0.94), vt[0] + i * b, 0.27, 0.45, 0.5)
    # sur: şaşkınlık
    vt, b = vurus("surdan", 5)
    cal(gum(), vt[0], 0.55)
    akor(["D3", "F3", "Ab3", "D4"], vt[0], b * 4.8, 0.95, koro, 0.12)
    for i in range(20):
        cal(yayli(hz("D4") * (1 if i % 2 else 2 ** (1 / 12)), 0.07), vt[0] + i * b / 4, 0.06 + 0.004 * i, 0.3 + 0.4 * (i % 2), 0.4)
    # donup kaldı: tek vuruş, sessizlik, yükseliş
    s = kes["dondu"]
    cal(dum(46, 0.4), s, 1.1)
    akor(["D3", "Eb3", "Ab3", "D4", "Eb4"], s, 0.16, 1.15)
    cal(yukselis(0.95), kes["fetih"] - 0.95, 0.55)
    # fetih: majör, zafer
    vt, b = vurus("fetih", 7)
    cal(gum(), vt[0], 1.0)
    cal(zil(2.6, 0.8), vt[0], 0.42, 0.4)
    cal(zil(1.8, 0.5), vt[4], 0.28, 0.65)
    davul(vt, b, "D.t.Dtt.D.t.D.")
    dizi(vt, b, ["D2", "D2", "F#2", "A2", "D2", "D2", "F#2", "A2", "G2", "G2", "A2", "A2", "D2", "D2"], 0.9)
    akor(["D3", "A3", "D4", "F#4"], vt[0], b * 3.8, 1.05)
    akor(["G2", "D3", "G3", "B3"], vt[4], b * 0.95, 1.0)
    akor(["D3", "A3", "D4", "F#4"], vt[5], b * 1.9, 1.1)
    akor(["F#4", "A4", "D5"], vt[0], b * 3.8, 0.62, koro, 0.08)
    akor(["D4", "F#4", "A4"], vt[4], b * 2.8, 0.75, koro)
    for i, d, k in ((0, 1, "A4"), (1, 1.5, "D5"), (2.5, .5, "C#5"), (3, 1, "D5"), (4, 1, "B4"), (5, 2, "A4")):
        cal(pirinc(hz(k), b * d * 0.94), vt[0] + i * b, 0.24, 0.45, 0.5)

    tz = zaman(2.4)
    for k in (0, 1):
        ir = suz(np.random.default_rng(5 + k).standard_normal(len(tz)), 160, 5200, 1) * np.exp(-tz / 0.55)
        kuru[:, k] += ms.fft_convolve(islak[:, k], ir / np.sqrt((ir ** 2).sum()))[:n]
    y = kuru[: int(sure * SR)]
    # telefon hoparlörü kalın sesleri çalmaz: dibi hafiflet, vuruş tepelerini yumuşakça bastır
    for k in (0, 1):
        y[:, k] -= 0.62 * suz(y[:, k], None, 125, 1)
    y = y / np.percentile(np.abs(y), 99.5)
    y = np.tanh(0.9 * y)
    return y / np.abs(y).max()


def sahne_sesleri(sure, kes, kutuk_an):
    n = int(sure * SR)
    y = np.zeros((n, 2))
    for a, b, g in (("zincir", "emir", 0.30), ("emir", "kilic", 0.16), ("surdan", "fetih", 0.22)):
        for k in (0, 1):
            d = kes[b] - kes[a]
            x = deniz_sesi(d)
            i = int(kes[a] * SR)
            y[i:i + len(x), k] += g * x[: n - i]
    for dt, g in ((0.02, .6), (0.34, .35), (0.61, .45), (1.02, .30), (1.38, .8), (1.52, .55), (1.90, .4), (2.45, .35)):
        ms.add_at(y, zincir_sesi(), kes["zincir"] + dt, 0.30 * g, R.uniform(.25, .75))
    ms.add_at(y, kilic_sesi(), kes["kilic"] + 0.10, 0.42, 0.42)
    for i, t in enumerate(kutuk_an):
        ms.add_at(y, kutuk_sesi(), kes["kutuk"] + t, 0.16 + 0.30 * (i / max(1, len(kutuk_an) - 1)) ** 1.5, 0.35 + 0.3 * (i % 2))
    for a in kes:
        if kes[a] > 0:
            ms.add_at(y, ms.sfx_whoosh(R, 0.42), kes[a] - 0.22, 0.5, R.uniform(.35, .65))
    return y


def parcalar(sure, ses, kes, an, muzik_g=0.29, efekt_g=0.9, beste=None, efekt=None):
    """Karışımın üç katmanı, son düzeyleriyle: konuşma (tek kanal), müzik ve efekt (iki kanal).
    beste(sure, kes) ve efekt(sure, kes, an) verilmezse bu dosyadakiler (Fatih) kullanılır."""
    n = int(sure * SR)
    v = ms.ff_f32(ses[:n], SR, "highpass=f=75,equalizer=f=220:t=q:w=1.0:g=-1.5,equalizer=f=3500:t=q:w=1.3:g=2.5,"
                  "acompressor=threshold=-21dB:ratio=2.8:attack=6:release=90:makeup=2")[:n]
    v = np.pad(v, (0, n - len(v)))
    v = v / (np.abs(v).max() + 1e-9) * 0.9
    m = (beste or muzik)(sure, kes)
    # sesin anlaşıldığı 1-4 kHz bölgesinde müziği biraz geri çek
    for k in (0, 1):
        m[:, k] -= 0.45 * suz(m[:, k], 1100, 4200, 1)
    duck = ms.duck_curve(v)[:n]
    return v, m * (muzik_g * duck)[:, None], (efekt or sahne_sesleri)(sure, kes, an) * (efekt_g * (0.45 + 0.55 * duck))[:, None]


def karistir(sure, ses, kes, an, cikis, *kazanc_ve_beste):
    """Üç katmanı toplar, -14 LUFS'a getirir ve cikis dosyasına yazar. Son parametreler parcalar() ile aynı."""
    v, m, e = parcalar(sure, ses, kes, an, *kazanc_ve_beste)
    mix = np.stack([v, v], 1) + m + e
    f = int(0.05 * SR)
    mix[-f:] *= np.linspace(1, 0, f)[:, None]
    ham = cikis + ".f32"
    mix.astype(np.float32).tofile(ham)
    ms.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", ham,
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=9,alimiter=limit=0.89", "-ar", str(SR), "-c:a", "pcm_s16le", cikis])
    os.remove(ham)
