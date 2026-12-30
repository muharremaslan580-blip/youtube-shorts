"""Müzik ve efekt takımı: her video kendi kısa notasını (<ad>_ses.py) bu çalgılar, sesler ve Beste sınıfıyla yazar. Hazır kayıt yok, hepsi burada üretilir."""
import math

import numpy as np

import make_short as ms
import ses as s
from ses import SR, TAU, dum, gum, gur, hz, koro, pirinc, suz, tek, yayli, yukselis, zaman, zil  # noqa: F401
from voynich_ses import celesta, geri_vurus, isilti, kagit_patlamasi, ped, ruzgar, saat, titrek, tus_sesi, tuy_sesi, yaprak_sesi  # noqa: F401

R = np.random.default_rng(2027)


def _son(y, d=.02):
    """Tıkırtı olmasın diye sonu yumuşak kapat."""
    n = min(len(y), int(d * SR))
    y[-n:] *= np.linspace(1, 0, n)
    return y


# ---------------------------------------------------------------- çalgılar
def cekme(f, d=.9, sonme=.35, parlak=1.0, konum=.22, cift=0.0, g=1.0):
    """Çekmeli tel."""
    t = zaman(d)
    y = np.zeros(len(t))
    for c in ((0,) if not cift else (-cift / 2, cift / 2)):
        ff = f * 2 ** (c / 1200)
        for h in range(1, 30):
            fr = ff * h * math.sqrt(1 + .00012 * h * h)
            if fr > 9500:
                break
            y += abs(math.sin(math.pi * h * konum)) / h ** (1.75 - .55 * parlak) * np.sin(TAU * fr * t + R.random() * .4) * np.exp(-t * (1 + .20 * h / max(.3, parlak)) / sonme)
    y = y * (.6 if cift else 1) + .22 * suz(gur(d), 400, 5200) * np.exp(-t / .004)
    return g * _son(y * np.minimum(1, t / .0012))


def pizz(f, g=1.0):
    """Yaylıyı parmakla çekme."""
    return cekme(f, .55, .13, .8, .30, 0, g * 1.25)


def ud(f, d=1.0, g=1.0):
    return cekme(f, d, .42, .62, .16, 3, g * 1.15)


def kanun(f, d=1.1, g=1.0):
    return cekme(f, d, .60, 1.55, .11, 7, g * .9)


def gitar(f, d=1.2, g=1.0):
    return cekme(f, d, .55, .95, .19, 0, g)


def klavinet(f, d=.35, g=1.0):
    """70'lerin elektrikli klavyesi: "vah" diye açılıp kapanan keskin tel."""
    t = zaman(d)
    fc, y = 520 + 2300 * np.exp(-t / .07), np.zeros(len(t))
    for h in range(1, 24):
        fr = f * h
        if fr > 7000:
            break
        y += abs(math.sin(math.pi * h * .13)) / h ** .55 * np.sin(TAU * fr * t + h) / (1 + ((fr - fc) / 700) ** 2)
    return g * .8 * _son(y * np.exp(-t / .16) * np.minimum(1, t / .002) + .12 * suz(gur(d), 800, 5000) * np.exp(-t / .004), .03)


def marimba(f, d=.8, g=1.0):
    t = zaman(d)
    y = np.sin(TAU * f * t) * np.exp(-t / .24) + .30 * np.sin(TAU * f * 3.93 * t + 1) * np.exp(-t / .06) + .12 * np.sin(TAU * f * 9.4 * t) * np.exp(-t / .022)
    return g * _son((y + .18 * suz(gur(d), 300, 3500) * np.exp(-t / .005)) * np.minimum(1, t / .0012))


def piyano(f, d=1.0, g=1.0):
    t = zaman(d + .3)
    u = 1.5 * (220 / f) ** .45
    y = np.zeros(len(t))
    for c in (-1.5, 1.2):
        for h in range(1, 20):
            fr = f * 2 ** (c / 1200) * h * math.sqrt(1 + .0004 * h * h)
            if fr > 8000:
                break
            y += np.sin(TAU * fr * t + R.random() * 6.28) / h ** 1.35 * (.75 * np.exp(-t * (1 + .28 * h) / (u * .45)) + .25 * np.exp(-t * (1 + .10 * h) / u))
    y = y / 1.6 + .20 * suz(gur(d + .3), 200, 2600) * np.exp(-t / .008)
    return g * _son(y * np.minimum(1, t / .002) * np.where(t > d, np.exp(-(t - d) / .07), 1))


def flut(f, d, g=1.0):
    t = zaman(d + .12)
    e = np.minimum(1, t / .045) * np.where(t > d, np.clip(1 - (t - d) / .12, 0, 1), 1) * (.9 + .1 * np.sin(TAU * 5.2 * t))
    faz = TAU * np.cumsum(f * (1 + .005 * np.sin(TAU * 5.2 * t) * np.clip((t - .12) / .2, 0, 1))) / SR
    y = np.sin(faz) + .32 * np.sin(2 * faz + 1) + .14 * np.sin(3 * faz + 2) + .05 * np.sin(4 * faz)
    return g * (y + .10 * suz(gur(d + .12), f * .9, f * 3.2)) * e


def ney(f, d, g=1.0):
    """Nefesli, hafif kayarak giren üfleme."""
    t = zaman(d + .18)
    kay = 1 - .035 * np.exp(-t / .05)
    faz = TAU * np.cumsum(f * kay * (1 + .008 * np.sin(TAU * 4.6 * t) * np.clip((t - .2) / .3, 0, 1))) / SR
    e = np.minimum(1, t / .08) * np.where(t > d, np.clip(1 - (t - d) / .18, 0, 1), 1)
    y = np.sin(faz) + .55 * np.sin(2 * faz + .6) + .30 * np.sin(3 * faz + 1.4) + .10 * np.sin(4 * faz)
    return g * .8 * (y + .30 * suz(gur(d + .18), f, f * 4)) * e


def teremin(f, d, g=1.0, a=None):
    """Uzay filmi teremini: notaya kayarak girer ve titrer. a: kaymanın başladığı Hz."""
    t = zaman(d + .18)
    fr = f * ((a or f * .90) / f) ** np.exp(-t / .055) * (1 + .013 * np.sin(TAU * 6 * t) * np.clip((t - .08) / .15, 0, 1))
    faz = TAU * np.cumsum(fr) / SR
    e = np.minimum(1, t / .05) * np.where(t > d, np.clip(1 - (t - d) / .18, 0, 1), 1)
    return g * (np.sin(faz) + .22 * np.sin(2 * faz + .4) + .08 * np.sin(3 * faz)) * e


def klarnet(f, d, g=1.0):
    t = zaman(d + .08)
    e = np.minimum(1, t / .03) * np.where(t > d, np.clip(1 - (t - d) / .08, 0, 1), 1)
    faz = TAU * np.cumsum(f * (1 + .004 * np.sin(TAU * 5 * t) * np.clip((t - .15) / .2, 0, 1))) / SR
    return g * sum(a * np.sin(h * faz) for h, a in ((1, 1), (3, .42), (5, .22), (7, .12), (2, .06), (9, .05))) * e


def pad(f, d, g=1.0, art=.25):
    """Yumuşak elektronik zemin."""
    t = zaman(d + .5)
    e = np.minimum(1, t / art) * np.where(t > d, np.clip(1 - (t - d) / .5, 0, 1), 1)
    y = sum(np.sin(TAU * f * 2 ** (c / 1200) * h * t + R.random() * 6.28) / h ** 1.6 for c in (-7, 0, 6) for h in range(1, 9) if f * h < 4500)
    return g * y / 3 * e * (.85 + .15 * np.sin(TAU * .7 * t))


def bas(f, d, g=1.0):
    """Yuvarlak bas (telefonda da duyulsun diye üst sesleri var)."""
    t = zaman(d + .06)
    y = sum(a * np.sin(TAU * f * h * t) for h, a in ((1, 1), (2, .55), (3, .32), (4, .20), (5, .10), (6, .06)))
    return g * np.tanh(1.2 * y) * np.minimum(1, t / .006) * np.exp(-t / .55) * np.where(t > d, np.clip(1 - (t - d) / .06, 0, 1), 1)


# ---------------------------------------------------------------- vurmalılar
def kik():
    t = zaman(.35)
    return np.tanh(2.2 * np.sin(TAU * np.cumsum(48 + 130 * np.exp(-t / .018)) / SR) * np.exp(-t / .11)) + .25 * suz(gur(.35), 1500, 6000) * np.exp(-t / .003)


def trampet(g=1.0):
    t = zaman(.22)
    return g * (.55 * np.sin(TAU * 195 * t) * np.exp(-t / .04) + .8 * suz(gur(.22), 1400, 8500) * np.exp(-t / .055)) * np.minimum(1, t / .001)


def alkis():
    t = zaman(.22)
    e = sum(np.where(t > a, np.exp(-(t - a) / b), 0) for a, b in ((0, .006), (.011, .006), (.022, .006), (.030, .055)))
    return suz(gur(.22), 900, 5200) * e * .8


def marakas(g=1.0):
    t = zaman(.07)
    return g * suz(gur(.07), 4500, 12000) * np.sin(np.pi * np.clip(t / .06, 0, 1)) ** 2 * .6


def dumbelek(k):
    """Darbuka: D düm, t tek, k ka."""
    t = zaman(.32)
    if k == "D":
        y = np.sin(TAU * np.cumsum(98 * (1 + .9 * np.exp(-t / .012))) / SR) * np.exp(-t / .13) + .3 * np.sin(TAU * 205 * t) * np.exp(-t / .05)
        return np.tanh(1.8 * y) + .2 * suz(gur(.32), 300, 2500) * np.exp(-t / .006)
    f, u = (560, .040) if k == "t" else (470, .028)
    return (.8 * np.sin(TAU * f * t) + .4 * np.sin(TAU * f * 1.62 * t)) * np.exp(-t / u) + .7 * suz(gur(.32), 1800, 7500) * np.exp(-t / .012)


# ---------------------------------------------------------------- efektler
def pat(f=1.0):
    """Baloncuk gibi 'pop'."""
    t = zaman(.16)
    y = np.sin(TAU * np.cumsum(f * (260 + 900 * np.clip(t / .07, 0, 1) ** 1.5)) / SR) * np.exp(-t / .035)
    return (y + .35 * suz(gur(.16), 1200, 6000) * np.exp(-t / .004)) * np.minimum(1, t / .001)


def soru(f=1.0):
    """Meraklı 'hm?' : yukarı kayan ses."""
    t = zaman(.34)
    y = np.sin(TAU * np.cumsum(f * (330 + 330 * np.clip((t - .06) / .20, 0, 1) ** 1.4) * (1 + .02 * np.sin(TAU * 11 * t))) / SR)
    return (y + .3 * np.sin(2 * np.arcsin(np.clip(y, -1, 1)))) * np.sin(np.pi * t / .34) ** .7 * .8


def kitap_gum(ag=1.0):
    """Masaya düşen kitap."""
    t = zaman(.45)
    y = np.sin(TAU * np.cumsum(ag * (85 + 90 * np.exp(-t / .02))) / SR) * np.exp(-t / .08) + .8 * suz(gur(.45), 180, 1500) * np.exp(-t / .035) + .45 * suz(gur(.45), 1500, 6000) * np.exp(-t / .012)
    return y * np.minimum(1, t / .0008)


def tahta_tik():
    t = zaman(.12)
    return (np.sin(TAU * 1050 * t) * np.exp(-t / .010) + .6 * np.sin(TAU * 420 * t) * np.exp(-t / .022) + .5 * suz(gur(.12), 1500, 6000) * np.exp(-t / .004)) * np.minimum(1, t / .0006)


def tebesir(d, hizi=3.2):
    """Tahtada tebeşir: çizgi çizgi hışırtı, arada ince gıcırtı."""
    t = zaman(d)
    c = np.clip(np.sin(TAU * hizi / 2 * t + .3), -1, 1)
    e = np.abs(c) ** .5 * (.72 + .28 * np.sin(TAU * 47 * t + 2 * np.sin(TAU * 7 * t)))
    y = suz(gur(d), 1500, 7200) * e
    gic = np.sin(TAU * np.cumsum(2350 + 260 * np.sin(TAU * 1.3 * t)) / SR) * np.clip(np.sin(TAU * hizi / 4 * t + 1), 0, 1) ** 9
    tik = np.zeros(len(t))
    for k in range(int(d * hizi)):
        a = int(k / hizi * SR)
        q = tahta_tik()[: len(t) - a]
        tik[a:a + len(q)] += .5 * q
    return _son((y * .75 + .05 * gic + tik) * np.minimum(1, t / .02))


def kursun(d):
    """Kâğıtta kurşun kalem."""
    t = zaman(d)
    return _son(suz(gur(d), 1100, 5200) * (.35 + .65 * np.abs(np.sin(TAU * 2.4 * t))) * (.8 + .2 * np.sin(TAU * 31 * t)) * np.minimum(1, t / .03) * .7)


def okul_zili(d=.9):
    t = zaman(d + .5)
    y = np.zeros(len(t))
    v = zaman(.4)
    b = sum(a * np.sin(TAU * f * v + p) * np.exp(-v / u) for f, a, u, p in ((1480, 1, .16, 0), (2210, .7, .12, 1), (3390, .6, .08, 2), (4710, .4, .05, 3), (6100, .25, .03, 4)))
    for i in range(int(d * 17)):
        a = int((i / 17) * SR)
        y[a:a + len(b)] += b[: len(y) - a] * R.uniform(.7, 1)
    return y * .5


def can(f=880, d=2.0):
    """Tek çan vuruşu."""
    t = zaman(d)
    return _son(sum(a * np.sin(TAU * f * k * t + p) * np.exp(-t / u) for k, a, u, p in ((1, 1, .8, 0), (2.0, .5, .5, 1), (2.76, .6, .4, 2), (4.07, .35, .25, 3), (5.4, .25, .15, 1), (.5, .4, 1.1, 2)))) * np.minimum(1, zaman(d) / .002) * .6


def sihir(d=1.0, yukari=True):
    """Pırıltılı yükseliş."""
    y = np.zeros(int((d + .6) * SR))
    dizi = [hz(k) for k in ("C5", "D5", "E5", "G5", "A5", "C6", "D6", "E6", "G6", "A6", "C7", "D7", "E7", "G7")]
    dizi = dizi if yukari else dizi[::-1]
    for i, f in enumerate(dizi):
        c = celesta(f, .5, .5 + .5 * i / len(dizi))
        a = int(d * (i / len(dizi)) ** .85 * SR)
        y[a:a + len(c)] += c[: len(y) - a]
    return y


def kalabalik(d, f=1.0):
    """Uzaktan sevinen kalabalık."""
    t = zaman(d)
    y = np.zeros(len(t))
    for m, b in ((520, 160), (900, 240), (1500, 420), (2600, 700)):
        y += suz(gur(d), m * f - b, m * f + b, 1.5) * (.7 + .3 * np.sin(TAU * R.uniform(2, 5) * t + R.random() * 6))
    return y * np.minimum(1, t / .12) * np.minimum(1, (d - t) / .3)


def dalga(d):
    return s.deniz_sesi(d)


def hisirti(d=.42, g=1.0):
    return ms.sfx_whoosh(R, d) * g


def _serp(y, x, t, g=1.0):
    a = int(t * SR)
    if 0 <= a < len(y):
        x = x[: len(y) - a]
        y[a:a + len(x)] += g * x


def fisek(d=1.7, f=1.0):
    """Havai fişek: güm, ardından çıtırtı."""
    t = zaman(d)
    y = np.sin(TAU * np.cumsum(f * (62 + 110 * np.exp(-t / .03))) / SR) * np.exp(-t / .15) + .9 * suz(gur(d), 150, 1700) * np.exp(-t / .10) + .5 * suz(gur(d), 1700, 7500) * np.exp(-t / .035)
    v = zaman(.018)
    cit = [suz(gur(.018), a, a * 2.4) * np.exp(-v / .004) for a in (1800, 2600, 3600)]
    for a in np.sort(R.uniform(.16, d * .9, int(48 * d))):
        _serp(y, cit[R.integers(3)], a, .55 * R.random() * math.exp(-1.6 * a / d))
    return _son(y, .1)


def islik(d=.5):
    """Göğe çıkan fişek."""
    t = zaman(d)
    y = np.sin(TAU * np.cumsum(900 + 1700 * (t / d) ** 1.4 + 45 * np.sin(TAU * 27 * t)) / SR)
    return (.55 * y + .5 * suz(gur(d), 1500, 6000)) * np.minimum(1, t / .05) * np.minimum(1, (d - t) / .07) * .6


def cark(d, en_az=9, en_cok=44, son=.6):
    """Hızlanıp yavaşlayan sayaç tıkırtısı."""
    v = zaman(.03)
    tik = [(np.sin(TAU * a * v) * np.exp(-v / .005) + .7 * suz(gur(.03), 1500, 7000) * np.exp(-v / .003)) for a in (1500, 1750, 2050)]
    y, t, i = np.zeros(int((d + .05) * SR)), 0.0, 0
    while t < d:
        p = t / d
        h = en_az + (en_cok - en_az) * math.sin(math.pi * p ** (1 / (2 * son))) ** 1.1
        _serp(y, tik[i % 3], t, .55 + .45 * (1 - (h - en_az) / (en_cok - en_az)))
        t, i = t + 1 / h, i + 1
    return y


def calar_zil(d=.8):
    """İki çanlı çalar saat."""
    t, v = zaman(d + .25), zaman(.25)
    y = np.zeros(len(t))
    c = [sum(a * np.sin(TAU * f * k * v + p) * np.exp(-v / u) for k, a, u, p in ((1, 1, .10, 0), (1.52, .6, .07, 1), (2.44, .5, .05, 2), (3.6, .3, .03, 3))) for f in (2150, 2480)]
    for i in range(int(d * 23)):
        _serp(y, c[i % 2], i / 23, R.uniform(.7, 1))
    return y * .5


def yirtma(d=.32):
    """Kâğıt yırtılması."""
    t = zaman(d)
    e = np.abs(np.sin(TAU * np.cumsum(70 + 110 * t / d) / SR)) ** 3 * (.6 + .4 * np.interp(t, np.linspace(0, d, 24), R.random(24)))
    return _son((suz(gur(d), 1300, 9500) * e + .35 * suz(gur(d), 500, 2500) * e) * np.minimum(1, t / .015) * (1.1 - .5 * t / d), .05)


def horlama(d=.85):
    """Horrr... püf."""
    t = zaman(d)
    a, b = np.clip(np.sin(np.pi * np.clip(t / (.55 * d), 0, 1)), 0, 1), np.clip(np.sin(np.pi * np.clip((t - .62 * d) / (.38 * d), 0, 1)), 0, 1)
    h = np.abs(np.sin(np.pi * 27 * t + .6 * np.sin(TAU * 3 * t))) ** 4
    return suz(gur(d), 180, 1100) * h * a * 1.5 + .5 * suz(gur(d), 900, 3200) * b


def boing(f=1.0):
    """Fırlayan yay."""
    t = zaman(.7)
    fr = f * (210 + 190 * np.exp(-t / .06) + 70 * np.sin(TAU * 13 * t) * np.exp(-t / .22))
    y = np.sin(TAU * np.cumsum(fr) / SR)
    return _son((y + .45 * np.sin(3 * np.arcsin(np.clip(y, -1, 1))) + .2 * np.sin(TAU * np.cumsum(fr * 2.7) / SR)) * np.exp(-t / .20) * np.minimum(1, t / .002))


def kayan_duduk(d, a, b):
    """Kaydırmalı düdük: a Hz'den b Hz'e."""
    t = zaman(d)
    f = a * (b / a) ** (t / d) * (1 + .012 * np.sin(TAU * 6.5 * t))
    faz = TAU * np.cumsum(f) / SR
    return (np.sin(faz) + .18 * np.sin(2 * faz) + .10 * np.sin(3 * faz) + .10 * suz(gur(d), 1200, 5000)) * np.minimum(1, t / .03) * np.minimum(1, (d - t) / .05) * .8


def puf():
    """Duman bulutu."""
    t = zaman(.55)
    return _son((suz(gur(.55), 200, 1500) * np.exp(-t / .11) + .6 * suz(gur(.55), 1500, 6500) * np.exp(-t / .05) + .5 * np.sin(TAU * np.cumsum(150 * np.exp(-t / .08) + 60) / SR) * np.exp(-t / .07)) * np.minimum(1, t / .006))


def parti_dudugu(d=.45, f=392):
    """Kâğıt dilli parti düdüğü."""
    t = zaman(d)
    faz = TAU * np.cumsum(f * (1 + .10 * np.clip(t / .08, 0, 1) - .10 * np.clip((t - d + .1) / .1, 0, 1)) * (1 + .012 * np.sin(TAU * 21 * t))) / SR
    y = suz(sum(np.sin(h * faz) / h ** .7 for h in range(1, 14)), 500, 4200)
    return y * (.75 + .25 * np.sin(TAU * 34 * t)) * np.minimum(1, t / .02) * np.minimum(1, (d - t) / .05) * .5


def tokmak():
    """Kürsü tokmağı."""
    t = zaman(.35)
    return (np.sin(TAU * np.cumsum(190 + 120 * np.exp(-t / .01)) / SR) * np.exp(-t / .055) + .7 * np.sin(TAU * 760 * t) * np.exp(-t / .022) + .6 * suz(gur(.35), 700, 4800) * np.exp(-t / .009)) * np.minimum(1, t / .0007)


def roket(d=1.4, gec=.5):
    """Yanımızdan geçen roket. gec: önümüzden geçtiği anın oranı."""
    t = zaman(d)
    u = t / d
    k = np.exp(-((u - gec) / np.where(u < gec, .30, .24)) ** 2)
    x, p = gur(d), 1 / (1 + np.exp((u - gec) * 20))
    return _son((1.7 * suz(x, 110, 620) + suz(x, 600, 3000) * (.25 + .75 * p)) * k * (.78 + .22 * np.sin(TAU * 29 * t)))


def baloncuk(n=6, d=.7, tohum=1, f=1.0):
    """Yükselen baloncuklar: blub blub."""
    r = np.random.default_rng(tohum)
    x = np.zeros(int(SR * (d + .12)))
    for i in range(n):
        q = r.uniform(.045, .095)
        t = zaman(q)
        f0 = f * r.uniform(330, 820)
        p = np.sin(TAU * np.cumsum(f0 * (1 + 1.5 * (t / q) ** 1.6)) / SR) * np.sin(np.pi * t / q) ** .8 * r.uniform(.5, 1)
        k = int(SR * d * (i + r.uniform(0, .8)) / n)
        x[k:k + len(p)] += p[:len(x) - k]
    return _son(x)


def sicrama(d=1.0, g=1.0):
    """Suya düşen koca bir şey: gümbürtü, şapırtı, damlalar."""
    t, n = zaman(d), gur(d)
    y = 1.1 * suz(n, 180, 1100) * np.exp(-t / .15) + .55 * suz(n, 1300, 6500) * np.exp(-t / .24) * (1 - np.exp(-t / .025))
    y += .9 * np.sin(TAU * np.cumsum(48 + 70 * np.exp(-t / .05)) / SR) * np.exp(-t / .13)
    b = baloncuk(9, d * .75, 4, 1.5)
    k = int(SR * .16)
    m = min(len(b), len(y) - k)
    y[k:k + m] += .22 * b[:m]
    return _son(y * g)


def sonar(f=1040, d=1.2):
    """Denizaltı sonarı: ping ve yankısı."""
    t = zaman(d)
    p = lambda q: np.where(t >= q, np.sin(TAU * f * (t - q)) * np.exp(-np.maximum(0, t - q) / .16) * np.minimum(1, np.maximum(0, t - q) / .006), 0)
    return _son(p(0) + .30 * p(.34) + .12 * p(.68))


def ezilme(f=1.0, d=.42, tohum=2):
    """Basınçla göçen sac: çatırtı ve metal tınısı."""
    r = np.random.default_rng(tohum)
    t = zaman(d)
    k = np.repeat(r.uniform(0, 1, int(d / .011) + 2), int(SR * .011))[:len(t)] ** 2
    y = 1.3 * suz(gur(d) * k, 250 * f, 2600 * f) * np.exp(-t / .12)
    for h, a in ((212, 1.0), (347, .8), (563, .6), (911, .42), (1430, .25)):
        y += .30 * a * np.sin(TAU * h * f * t * (1 - .05 * t / d) + r.uniform(0, 6)) * np.exp(-t / (.13 + .05 * a))
    y += .8 * np.sin(TAU * np.cumsum(55 + 60 * np.exp(-t / .03)) / SR) * np.exp(-t / .09)
    return _son(y)


def balina_sesi(d=1.2):
    """Balina ezgisi: uzayan, bükülen inilti."""
    t = zaman(d)
    u = t / d
    f = 185 + 190 * np.sin(np.pi * u) ** 1.4 - 40 * u + 5 * np.sin(TAU * 6.5 * t)
    faz = TAU * np.cumsum(f) / SR
    return _son(sum(np.sin(k * faz) / k ** 1.5 for k in (1, 2, 3, 4, 5)) * np.sin(np.pi * np.clip(u, 0, 1)) ** .7)


def cam_sesi(d=.8, g=1.0):
    """Cam patlaması: çatırtı ve saçılan kırıklar."""
    r, t = np.random.default_rng(12), zaman(d)
    y = 1.0 * suz(gur(d), 1800, 9000) * np.exp(-t / .05) + .5 * suz(gur(d), 300, 1800) * np.exp(-t / .03)
    for i in range(26):
        a, f = r.uniform(0, .5) ** 1.5 * d * 1.2, r.uniform(2300, 7400)
        k = int(a * SR)
        q = t[: max(0, len(t) - k)]
        y[k:] += .16 * r.uniform(.4, 1) * np.sin(TAU * f * q) * np.exp(-q / r.uniform(.02, .09))
    return _son(y * g)


def cizirti(d, g=1.0):
    """Karlı televizyon ekranı."""
    t = zaman(d)
    return g * _son(suz(gur(d), 900, 7000) * (.75 + .25 * np.sin(TAU * 50 * t)) * np.minimum(1, t / .01), .03)


def elektro(f, d=.4, g=1.0):
    """Bozuk (distorsiyonlu) elektro gitar; kök ve beşli birlikte."""
    t = zaman(d)
    y = np.zeros(len(t))
    for k, a in ((1, 1.0), (1.4983, .75), (2, .45)):
        for c in (-.0022, .0022):
            ff = f * k * (1 + c)
            for h in range(1, int(min(12, 5200 / ff)) + 1):
                y += a / h * np.sin(TAU * ff * h * t + R.random() * TAU)
    y = np.tanh(1.9 * y * (.55 + .45 * np.exp(-t / .12)))
    y = suz(y, 110, 3600, 1) + .22 * suz(gur(d), 900, 4000) * np.exp(-t / .006)
    return g * _son(y * np.minimum(1, t / .002) * np.exp(-t / max(.12, d * .9)), .03)


def carpma(d=.35, tohum=1, g=1.0):
    """Elektrik çarpması: cızırtılı, kesik kesik."""
    r, t = np.random.default_rng(tohum), zaman(d)
    vz = np.sign(np.sin(TAU * 100 * t + 2.4 * np.sin(TAU * 37 * t))) * .5 + .5
    k = np.repeat(r.uniform(.15, 1, int(d * 90) + 2) ** 1.6, int(SR / 90) + 1)[: len(t)]
    y = suz(gur(d), 1400, 9000) * (.35 + .65 * vz) * k + .45 * suz(np.sign(np.sin(TAU * np.cumsum(180 + 900 * k) / SR)), 500, 5000) * k
    return g * _son(y * np.exp(-t / (.55 * d)) * np.minimum(1, t / .001), .03)


def gok_gurultusu(d=1.6, f=1.0, catirti=1.0, tohum=1):
    """Önce çatırtı, sonra yuvarlanan gümbürtü (telefonda da duyulsun diye 200 Hz üstü de var)."""
    r, t = np.random.default_rng(tohum), zaman(d)
    y = catirti * (suz(gur(d), 700, 7500) * np.exp(-t / .045) + .7 * suz(gur(d), 300, 3000) * np.exp(-t / .11))
    z = np.zeros(len(t))
    for a in np.concatenate([[0], np.sort(r.uniform(.04, .62 * d, int(6 * d) + 2))]):
        u = np.clip(t - a, 0, None)
        z += r.uniform(.45, 1) * (t >= a) * np.minimum(1, u / .02) * np.exp(-u / r.uniform(.10, .28)) * math.exp(-1.1 * a / d)
    y += z * (1.3 * suz(gur(d), 38 * f, 170 * f, 1.5) + .75 * suz(gur(d), 170 * f, 620 * f, 1.5))
    return _son(y * np.minimum(1, t / .002) * .62, .25 * d)


def yagmur(d, g=1.0, tohum=3):
    """Yağmur: yumuşak hışırtı ve tek tek damlalar."""
    r, t = np.random.default_rng(tohum), zaman(d)
    y = .30 * suz(gur(d), 1300, 8500) * (.85 + .15 * np.sin(TAU * .9 * t))
    v = zaman(.03)
    for a in r.uniform(0, max(.01, d - .04), int(38 * d)):
        f = r.uniform(1100, 3600)
        _serp(y, np.sin(TAU * np.cumsum(f * (1 + .5 * v / .03)) / SR) * np.exp(-v / .006), a, r.uniform(.10, .38))
    return g * _son(y * np.minimum(1, t / .10), .12)


def _girtlak(f0, bicim, d, egim=1.0, nefes=.05, tavan=5200):
    """Gırtlak sesi: f0(t) doğuşkanları, bicim(u) = [(orta Hz, genişlik, güç), ...] ağız biçimiyle süzülür."""
    t = zaman(d)
    u, faz, y = t / d, TAU * np.cumsum(f0) / SR, np.zeros(len(t))
    B = bicim(u)
    for k in range(1, int(tavan / f0.min()) + 1):
        a = sum(g / (1 + ((k * f0 - F) / w) ** 2) for F, w, g in B) * k ** -egim
        y += a * np.where(k * f0 < tavan * 1.3, 1, 0) * np.sin(k * faz + .7 * k)
    return y / (np.abs(y).max() + 1e-9) + nefes * suz(gur(d), 900, 5000)


def miyav(d=.46, f=560):
    """Kedi: mi-aa-uv."""
    t = zaman(d)
    u = t / d
    ara = lambda *p: np.interp(u, (0, .16, .42, .72, 1), p)
    f0 = f * ara(.86, 1.12, 1.26, 1.05, .74) * (1 + .012 * np.sin(TAU * 7 * t))
    y = _girtlak(f0, lambda _: [(ara(320, 480, 950, 760, 380), 170, 1.0), (ara(2300, 2300, 1600, 1150, 850), 240, 1.1), (ara(3000, 3100, 2900, 2600, 2400), 380, .6)], d, .55)
    return _son(y * ara(.25, .75, 1, .8, .25) * np.minimum(1, t / .03) * np.minimum(1, (d - t) / .06))


def mele(d=.62, f=330, g=1.0):
    """Keçi: me-e-e-e."""
    t = zaman(d)
    u = t / d
    tr = .5 + .5 * np.sin(TAU * 10.5 * t - 1.2)
    f0 = f * (1.06 - .10 * u + .035 * tr + .10 * np.exp(-t / .05))
    ac = np.clip((t - .05) / .05, 0, 1)
    y = _girtlak(f0, lambda _: [(320 + 330 * ac, 150, 1.0), (1300 + 600 * ac, 260, 1.3), (2700, 420, .9)], d, .45, .07)
    return _son(g * y * (1 - .62 * np.clip((t - .10) / .08, 0, 1) * tr) * np.minimum(1, t / .03) * np.minimum(1, (d - t) / .08))


def mo(d=.80, f=150, g=1.0):
    """İnek: mööö."""
    t = zaman(d)
    u = t / d
    ara = lambda *p: np.interp(u, (0, .14, .45, .78, 1), p)
    f0 = f * ara(.78, 1.0, 1.10, 1.02, .74) * (1 + .010 * np.sin(TAU * 5.5 * t))
    y = _girtlak(f0, lambda _: [(ara(260, 330, 480, 430, 300), 110, 1.0), (ara(700, 800, 980, 900, 700), 170, .75), (2300, 420, .30)], d, .35, .05, 3800)
    return _son(g * y * ara(.30, .80, 1, .85, .30) * np.minimum(1, t / .05) * np.minimum(1, (d - t) / .12))


def anir(d=.80, f=300, g=1.0):
    """Eşek: ii-aa, ii-aa."""
    t = zaman(d)
    p = (t / d * 2) % 1
    ii = p < .42
    f0 = f * np.where(ii, 1.75 + .10 * p, 1.0 - .22 * (p - .42)) * (1 + .03 * np.sin(TAU * 31 * t))
    y = _girtlak(f0, lambda _: [(np.where(ii, 420, 820), 170, 1.0), (np.where(ii, 2300, 1350), 260, .9), (2900, 400, .6)], d, .30, .16)
    z = np.where(ii, np.sin(np.pi * np.clip(p / .42, 0, 1)) ** .5 * .55, np.sin(np.pi * np.clip((p - .42) / .58, 0, 1)) ** .5)
    return _son(g * y * z * np.minimum(1, t / .02) * np.minimum(1, (d - t) / .06))


def raspberi(d=.55, f=62, g=1.0):
    """Dil çıkarma: prrrrt."""
    t = zaman(d)
    u = t / d
    f0 = f * (1.25 - .45 * u + .10 * np.sin(TAU * 7 * t))
    faz = np.cumsum(f0) / SR % 1
    vur = np.exp(-faz / .16) * np.minimum(1, faz / .02)
    y = vur * (.9 * suz(gur(d), 250, 1700) + .55 * np.sin(TAU * 420 * faz / f0.mean() * f0.mean() / 70) + .5 * suz(gur(d), 1700, 5200))
    return _son(g * y / (np.abs(y).max() + 1e-9) * np.minimum(1, t / .02) * np.minimum(1, (d - t) / .05))


def yuvarlanma(d=1.0, g=1.0):
    """Ağır taşın yuvarlanması: gittikçe hızlanan gümbürtü ve çakıl çıtırtısı."""
    t = zaman(d)
    u = t / d
    faz = TAU * np.cumsum(5 + 7 * u) / SR
    y = suz(gur(d), 60, 420) * (.65 + .35 * np.sin(faz)) + .35 * suz(gur(d), 420, 1500) * (.55 + .45 * np.sin(2 * faz + 1))
    for a in R.uniform(0, max(.01, d - .05), int(26 * d)):
        i = int(a * SR)
        v = zaman(.03)
        k = np.sin(TAU * R.uniform(900, 2400) * v) * np.exp(-v / .004) * R.uniform(.10, .30)
        y[i:i + len(k)] += k[:len(y) - i]
    return _son(g * y / (np.abs(y).max() + 1e-9) * (.45 + .55 * u) * np.minimum(1, t / .05), .04)


def moloz(d=.9, n=16, g=1.0):
    """Yıkılan duvardan dökülen taşlar."""
    y = np.zeros(int(d * SR))
    for a in np.sort(R.uniform(0, 1, n) ** 1.4 * (d - .16)):
        v = zaman(.15)
        f = R.uniform(150, 420)
        k = (np.sin(TAU * np.cumsum(f * (1 + .8 * np.exp(-v / .01))) / SR) * np.exp(-v / .035) + .7 * suz(gur(.15), 500, 3800) * np.exp(-v / .014)) * R.uniform(.35, 1)
        i = int(a * SR)
        y[i:i + len(k)] += k[:len(y) - i]
    return _son(g * y / (np.abs(y).max() + 1e-9), .05)


def vak(f=900, d=.20, g=1.0):
    """Lastik ördek: vik-vak."""
    t = zaman(d)
    u = t / d
    f0 = f * np.where(u < .55, .72 + .55 * np.sin(np.pi * np.clip(u / .55, 0, 1)) ** .7, .80 - .35 * (u - .55))
    faz = TAU * np.cumsum(f0) / SR
    y = np.sin(faz) + .55 * np.sin(2 * faz + .4) + .35 * np.sin(3 * faz) + .18 * np.sin(5 * faz) + .10 * gur(d)
    z = np.where(u < .5, np.sin(np.pi * np.clip(u / .5, 0, 1)) ** .5, np.where(u > .58, .6 * np.sin(np.pi * np.clip((u - .58) / .42, 0, 1)) ** .6, 0))
    return _son(g * suz(y, 450, 6500) * z / 1.6)


def kisne(d=1.0, f=620, g=1.0):
    """At kişnemesi: tizden titreyerek aşağı iner, sonunda burnundan solur."""
    t = zaman(d)
    u = t / d
    tr = np.sin(TAU * np.cumsum(9.0 + 5.0 * u) / SR)
    f0 = f * np.interp(u, (0, .10, .30, .75, 1), (1.25, 1.95, 1.75, 1.05, .72)) * (1 + (.045 + .05 * u) * tr)
    y = _girtlak(f0, lambda _: [(1050, 320, 1.0), (2150, 420, .95), (3300, 520, .5)], d, .35, .10)
    z = np.interp(u, (0, .05, .30, .70, .86, 1), (0, .8, 1.0, .75, .25, .10)) * (1 - (.18 + .35 * u) * (.5 - .5 * tr))
    q = np.interp(u, (.74, .80, .92, 1), (0, 1, .6, 0)) * (.5 + .5 * np.sin(TAU * 27 * t))
    return _son(g * (y * z + .55 * q * suz(gur(d), 300, 2600)), .04)


def marti_sesi(n=2, d=.26, f=900, g=1.0):
    """Martı: kesik kesik 'kiyau'."""
    y = np.zeros(int((n * d * 1.05 + .1) * SR))
    t = zaman(d)
    u = t / d
    for k in range(n):
        f0 = f * (1 - .05 * k) * np.interp(u, (0, .22, .50, 1), (1.05, 1.62, 1.45, .92))
        q = _girtlak(f0, lambda _: [(1700, 420, 1.0), (3100, 560, .8)], d, .25, .05) * np.sin(np.pi * np.clip(u, 0, 1)) ** .6
        _serp(y, q, k * d * 1.05, (1.0, .85, .7, .6)[k % 4])
    return _son(g * y, .03)


def vizilti(d=.6, f=205, g=1.0, a=None):
    """Arı vızıltısı; a verilirse perde f'den a'ya kayar."""
    v = zaman(d)
    h = np.linspace(f, a or f, len(v)) * (1 + .035 * np.sin(TAU * 5.5 * v) + .012 * np.sin(TAU * 23 * v))
    p = np.cumsum(h) / SR
    y = sum(np.sin(TAU * k * p) / k ** .75 for k in range(1, 9)) * (.72 + .28 * np.sin(TAU * 2 * p + .6))
    return _son(g * suz(y, 160, 2600) * gur(d) / 3.2, .04)


def altin(n=10, d=.6, g=1.0):
    """Altın şıngırtısı."""
    y = np.zeros(int((d + .35) * SR))
    v = zaman(.32)
    for a in np.sort(R.uniform(0, d, n)):
        h = R.uniform(2600, 4300)
        _serp(y, sum(c * np.sin(TAU * h * k * v) * np.exp(-v / e) for k, c, e in ((1, 1.0, .075), (1.51, .6, .050), (2.32, .35, .028))) * np.minimum(1, v / .0008), a, R.uniform(.35, 1))
    return _son(g * y / (np.abs(y).max() + 1e-9), .04)


def bilye(d=1.0, n=40, g=1.0, f=(1500, 3600)):
    """Kavanoza dökülen cam bilyeler."""
    y = np.zeros(int(d * SR))
    for a in np.sort(R.uniform(0, max(.01, d - .07), n)):
        v = zaman(.06)
        h = R.uniform(*f)
        k = (np.sin(TAU * h * v) * np.exp(-v / .012) + .45 * np.sin(TAU * 1.52 * h * v) * np.exp(-v / .006) + .30 * np.sin(TAU * .42 * h * v) * np.exp(-v / .009)) * R.uniform(.3, 1)
        i = int(a * SR)
        y[i:i + len(k)] += k[:len(y) - i]
    return _son(g * y / (np.abs(y).max() + 1e-9), .03)


def cik(f=1.0, d=.13):
    """Tavşanın incecik sesi."""
    t = zaman(d)
    f0 = f * (900 + 700 * np.sin(np.pi * np.clip(t / d, 0, 1) ** .7))
    faz = TAU * np.cumsum(f0) / SR
    return (np.sin(faz) + .35 * np.sin(2 * faz) + .12 * np.sin(3 * faz)) * np.sin(np.pi * t / d) ** .6


def saplak():
    """Televizyonun tepesine inen tokat."""
    t = zaman(.35)
    return _son(1.1 * suz(gur(.35), 500, 4200) * np.exp(-t / .018) + 1.0 * np.sin(TAU * np.cumsum(120 + 90 * np.exp(-t / .02)) / SR) * np.exp(-t / .07) + .25 * np.sin(TAU * 612 * t) * np.exp(-t / .06))


def tv_mac(d, g=1.0):
    """Küçük hoparlörden gelen maç uğultusu."""
    t = zaman(d)
    return g * _son(suz(kalabalik(d, 1.0), 500, 2600) * (.8 + .2 * np.sin(TAU * 2.1 * t)))


def fermuar_sesi(d=.8, g=1.0):
    """Açılan fermuar: hızlanan diş tıkırtısı."""
    t = zaman(d)
    f = 46 + 70 * (t / d) ** .8
    dis = np.maximum(0, np.sin(TAU * np.cumsum(f) / SR)) ** 6
    y = suz(gur(d), 1300, 6800) * dis + .35 * suz(gur(d), 2400, 5200) * (.4 + .6 * t / d)
    return g * _son(y * np.minimum(1, t / .015), .03)


def flas(g=1.0):
    """Fotoğraf makinesi: iki tıkırtı ve ince flaş çınlaması."""
    t = zaman(.42)
    y = 1.0 * suz(gur(.42), 1800, 7500) * np.exp(-t / .010)
    k = int(.055 * SR)
    y[k:] += .8 * suz(gur(.42), 900, 5200)[:len(y) - k] * np.exp(-t[:len(y) - k] / .014)
    return g * _son(y + .10 * np.sin(TAU * np.cumsum(3100 + 2600 * t) / SR) * np.exp(-t / .12))


def hupletme(d=.55, g=1.0):
    """Pipetten içecek çekme: incelen, titreyen hüp."""
    t = zaman(d)
    q = np.clip(np.sin(TAU * np.cumsum(17 + 16 * t / d) / SR), 0, 1)
    y = suz(gur(d), 500, 2600) * (.35 + .65 * q) + .5 * np.sin(TAU * np.cumsum(330 + 420 * (t / d) ** 1.6) / SR) * q
    return g * _son(y * np.minimum(1, t / .03), .05)


def titreme(d=.8, g=1.0):
    """Birbirine vuran dişler."""
    r, y, t0 = np.random.default_rng(5), np.zeros(int((d + .1) * SR)), 0.0
    while t0 < d:
        t = zaman(.03)
        x = (np.sin(TAU * r.uniform(1500, 2100) * t) + .6 * np.sin(TAU * r.uniform(2700, 3300) * t)) * np.exp(-t / .006)
        _serp(y, x, t0, r.uniform(.6, 1))
        t0 += r.uniform(.045, .062) + (.09 if r.random() < .08 else 0)
    return g * _son(y)


def hav(f=1.0, d=.19):
    """Köpek havlaması. f: ses inceliği."""
    t = zaman(d + .07)
    faz = TAU * np.cumsum(f * (250 + 300 * np.exp(-((t - .035) / .045) ** 2))) / SR
    x = sum(np.sin(k * faz + k) / k ** .5 for k in range(1, 13)) + .8 * gur(d + .07)
    y = .5 * suz(x, 160, 480) + suz(x, 520 * f, 1300 * f) + .55 * suz(x, 1600 * f, 2900 * f)
    return _son(y * np.minimum(1, t / .010) * np.exp(-np.maximum(0, t - .075) / .034) * .55)


def kokla(n=3, ara=.115):
    """Hızlı koklama: fık fık fık."""
    x = np.zeros(int(SR * (n * ara + .1)))
    for i in range(n):
        t = zaman(.085)
        p = suz(gur(.085), 1300, 5200) * np.sin(np.pi * np.clip(t / .085, 0, 1)) ** 1.6 * (.8 + .2 * (i % 2))
        a = int(SR * i * ara)
        x[a:a + len(p)] += p
    return _son(x)


def korna(d=.15, f=1.0):
    """Eski otobüs kornası: düt düt."""
    t = zaman(d)
    y = sum(np.sign(np.sin(TAU * a * f * t)) * .5 + np.sin(TAU * a * f * t) for a in (349, 440))
    y = suz(y, 250, 2600) * np.minimum(1, t / .008) * np.minimum(1, (d - t) / .02)
    return _son(np.r_[y, np.zeros(int(SR * .055)), y])


def polis_dudugu(d=.45):
    """Bilyeli düdük."""
    t = zaman(d)
    w = .5 + .5 * np.sin(TAU * 34 * t)
    faz = TAU * np.cumsum(2350 + 130 * w) / SR
    return _son((np.sin(faz) * (.45 + .55 * w) + .12 * suz(gur(d), 2000, 6000)) * np.minimum(1, t / .02) * np.minimum(1, (d - t) / .05) * .8)


def gicirti(d=.6, f=1.0):
    """Zorlanan tahtanın gıcırtısı."""
    t = zaman(d)
    h = f * (46 + 60 * np.abs(np.sin(5.2 * t)) + 30 * t / d)
    faz = np.cumsum(h) / SR
    v = np.r_[0, np.diff(np.floor(faz))] * (1 + .4 * np.sin(11 * t))
    return _son((2.2 * suz(v * 14, 380, 1500) + .9 * suz(v * 14, 1800, 3400)) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .5)


def org(f, d, g=1.0):
    """Kilise orgu: düğün marşı için."""
    t = zaman(d)
    y = sum(a * np.sin(TAU * f * k * (1 + .0007 * q) * t + 1.7 * q + k) for k, a in ((1, 1.0), (2, .62), (3, .28), (4, .32), (6, .12), (8, .09)) for q in (-1, 1))
    return g * _son(y * .24 * np.minimum(1, t / .016) * np.minimum(1, (d - t) / .05))


def metal(f=1.0, d=.5, g=1.0):
    """Demire demir vuruşu: çınlayan örs sesi."""
    t = zaman(d)
    y = sum(a * np.sin(TAU * fr * f * t + i) * np.exp(-t / u) for i, (fr, a, u) in enumerate(((412, .5, .13), (1080, 1.0, .17), (1730, .8, .12), (2510, .7, .09), (3620, .5, .06), (5230, .35, .04))))
    return g * _son((.40 * y + .8 * suz(gur(d), 900, 7000) * np.exp(-t / .006)) * np.minimum(1, t / .0006))


def pres_vurus(g=1.0):
    """Tonlarca ağırlıkta pres: güm ve demir uğultusu."""
    t = zaman(.75)
    y = np.sin(TAU * np.cumsum(58 + 90 * np.exp(-t / .028)) / SR) * np.exp(-t / .17) + .75 * suz(gur(.75), 170, 1500) * np.exp(-t / .055)
    return g * _son(y + .45 * metal(.42, .75) + .20 * metal(.9, .75))


def buhar(d=.5, g=1.0):
    """Pistondan kaçan buhar."""
    t = zaman(d)
    return g * _son(suz(gur(d), 1700, 9500) * np.minimum(1, t / .012) * np.exp(-t / (.38 * d)), .04)


def servo(d=.5, a=300, b=560, g=1.0):
    """Robot eklemi: vıııt."""
    t = zaman(d)
    f = a + (b - a) * np.sin(np.pi / 2 * np.minimum(1, t / (.8 * d))) + 6 * np.sin(TAU * 31 * t)
    p = np.cumsum(f) / SR
    y = sum(np.sin(TAU * k * p) / k ** 1.1 for k in (1, 2, 3, 5, 7)) + .10 * suz(gur(d), 2000, 6000)
    return g * _son(suz(y, 260, 3800) * .5 * np.minimum(1, t / .02) * np.minimum(1, (d - t) / .05))


def kaynak_sesi(d=.20, tohum=1, g=1.0):
    """Nokta kaynağı: çat ve kısa cızırtı."""
    r, t = np.random.default_rng(tohum), zaman(d)
    k = np.repeat(r.uniform(0, 1, int(d * 260) + 2) ** 2.2, int(SR / 260) + 1)[: len(t)]
    return g * _son(suz(gur(d), 1500, 9500) * (.25 + 1.2 * k) * np.exp(-t / (.42 * d)) + .7 * suz(gur(d), 500, 3000) * np.exp(-t / .005), .02)


def ahuga(d=.62, g=1.0):
    """1910'ların arabası: a-huuu-ga."""
    t = zaman(d)
    q = t / d
    f = np.interp(q, [0, .12, .30, .62, .72, 1], [210, 330, 470, 500, 330, 210])
    p = np.cumsum(f) / SR
    y = np.sign(np.sin(TAU * p)) * .5 + np.sin(TAU * p) + .35 * np.sin(TAU * 2.01 * p)
    y = suz(y * (.72 + .28 * np.sign(np.sin(TAU * 46 * t))), 280, 2800)
    return g * _son(y * np.interp(q, [0, .05, .60, .68, .74, .95, 1], [0, 1, 1, .35, 1, .7, 0]), .02)


def plak(d=.42):
    """Plak cızırtısı: hızla geri sarma, ileri, geri."""
    t = zaman(d)
    v = np.sin(np.pi * np.clip(t / (.42 * d), 0, 1)) - 1.2 * np.sin(np.pi * np.clip((t - .42 * d) / (.24 * d), 0, 1)) + 1.4 * np.sin(np.pi * np.clip((t - .66 * d) / (.34 * d), 0, 1))
    faz = TAU * np.cumsum(260 + 1500 * np.abs(v)) / SR
    return _son((.55 * np.sign(np.sin(faz)) * .5 + .7 * np.sin(faz * .5) + .8 * suz(gur(d), 900, 5200)) * np.abs(v) ** .8 * .8)


def kuslar(d, n=7):
    """Sabah kuşları."""
    y = np.zeros(int((d + .3) * SR))
    for a in np.sort(R.uniform(0, d * .92, n)):
        f0, v = R.uniform(2700, 4300), zaman(.075)
        for k in range(R.integers(2, 5)):
            _serp(y, np.sin(TAU * np.cumsum(f0 * (1 + R.uniform(.12, .35) * np.sin(np.pi * v / .075))) / SR) * np.sin(np.pi * v / .075) ** 2, a + k * .095, R.uniform(.35, .8))
    return y


# ---------------------------------------------------------------- nota yazma
class Beste:
    """Kesmelere oturan beste: her çekim eşit vuruşlara bölünür. kes: çekim adı → başlangıç saniyesi."""
    VUR = {"K": (kik, .80), "S": (trampet, .42), "A": (alkis, .55), "h": (marakas, .30), "D": (lambda: dumbelek("D"), .70), "t": (lambda: dumbelek("t"), .42), "k": (lambda: dumbelek("k"), .32),
           "B": (dum, .85), "T": (tek, .50), "z": (lambda: zil(.35, .06), .16), "Z": (lambda: zil(2.0, .5), .30), "G": (gum, .80), "x": (lambda: saat(True), .60), "y": (lambda: saat(False), .60)}

    def __init__(self, sure, kes):
        self.sure, self.kes = sure, kes
        self.n = int((sure + 3) * SR)
        self.kuru, self.islak = np.zeros((self.n, 2)), np.zeros((self.n, 2))
        ad = [k for k, _ in sorted(kes.items(), key=lambda q: q[1])]
        self.son = {a: (kes[ad[i + 1]] if i + 1 < len(ad) else sure) for i, a in enumerate(ad)}

    def cal(self, x, t, g=1.0, pan=.5, oda=.45):
        ms.add_at(self.kuru, x, t, g, pan)
        ms.add_at(self.islak, x, t, g * oda, 1 - pan)

    def boy(self, a):
        return self.son[a] - self.kes[a]

    def ezgi(self, a, notalar, calgi=celesta, g=.2, okt=1, bas_=0.0, bit=1.0, tut=.9, pan=.5, gez=.35, oda=.7, adet=None):
        """Çekimin [bas_, bit] arasına eşit aralıkla notalar. '.' susar, '-' öncekini uzatır, 'C5+E5' birlikte çalar."""
        n = notalar.split() if isinstance(notalar, str) else list(notalar)
        d = self.boy(a) * (bit - bas_) / (adet or len(n))
        for i, k in enumerate(n):
            if k in ".-":
                continue
            uz = 1
            while i + uz < len(n) and n[i + uz] == "-":
                uz += 1
            for q in k.split("+"):
                f = hz(q) * okt
                try:
                    x = calgi(f, d * uz * tut)
                except TypeError:
                    x = calgi(f)
                self.cal(x, self.kes[a] + self.boy(a) * bas_ + i * d, g * (1.12 if i % 4 == 0 else .9), np.clip(pan + gez * (((i * 3) % 5) / 4 - .5), .1, .9), oda)

    def akor(self, a, dizi, calgi=ped, g=.15, oda=.6):
        """dizi: 'C3 G3 E4 | F3 A3 C4 *2' : | akorları ayırır, *n o akorun payı."""
        p = []
        for k in dizi.split("|"):
            q = k.split()
            pay = float(q.pop()[1:]) if q[-1].startswith("*") else 1.0
            p.append((q, pay))
        top, t = sum(x for _, x in p), self.kes[a]
        for q, x in p:
            d = self.boy(a) * x / top
            for i, k in enumerate(q):
                self.cal(calgi(hz(k), d * .98), t, g, .25 + .5 * i / max(1, len(q) - 1), oda)
            t += d

    def ritim(self, a, kalip, g=1.0, bas_=0.0, bit=1.0):
        """kalip: her harf bir vuruş dilimi; boşlukla ayrılan dizeler aynı anda çalar."""
        for dize in kalip.split():
            d = self.boy(a) * (bit - bas_) / len(dize)
            for i, k in enumerate(dize):
                if k != ".":
                    f, v = self.VUR[k]
                    self.cal(f(), self.kes[a] + self.boy(a) * bas_ + i * d, v * g * (1.0 if i % 2 == 0 else .82), {"h": .68, "A": .42, "S": .55, "t": .62, "k": .38, "z": .66, "x": .6, "y": .4}.get(k, .5), .25 if k in "Kh" else .4)

    def bitir(self, oda=.55, dip=.60, ust=5600):
        tz = zaman(2.4)
        for k in (0, 1):
            ir = suz(np.random.default_rng(9 + k).standard_normal(len(tz)), 200, ust, 1) * np.exp(-tz / oda)
            self.kuru[:, k] += ms.fft_convolve(self.islak[:, k], ir / np.sqrt((ir ** 2).sum()))[: self.n]
        y = self.kuru[: int(self.sure * SR)]
        for k in (0, 1):                             # telefon hoparlörü dipteki sesleri çalmaz
            y[:, k] -= dip * suz(y[:, k], None, 120, 1)
        y = np.tanh(.95 * y / np.percentile(np.abs(y), 99.5))
        return y / np.abs(y).max()


class Efekt:
    """Sahne sesleri katmanı."""

    def __init__(self, sure, kes, gecis=.5):
        self.sure, self.kes, self.y = sure, kes, np.zeros((int(sure * SR), 2))
        son = sorted(kes.values())[1:] + [sure]
        self.bit = {a: next(q for q in son if q > t) for a, t in kes.items()}
        for a, t in kes.items():
            if t > 0 and gecis:
                self.koy(ms.sfx_whoosh(R, .42), t - .22, gecis, R.uniform(.35, .65))

    def koy(self, x, t, g=1.0, pan=.5):
        ms.add_at(self.y, x, t, g, pan)

    def an(self, a, dt, x, g=1.0, pan=.5):
        """a çekiminin dt. saniyesine ses koy."""
        self.koy(x, self.kes[a] + dt, g, pan)

    def boy(self, a):
        return self.bit[a] - self.kes[a]


def karistirici(muzik, efekt, muzik_g=.30, efekt_g=.85):
    """uret.py'nin çağırdığı karistir fonksiyonunu verir. efekt(sure, kes, an). `.ayar` denetle.py'nin katmanları ayrı ölçmesi için."""
    def karistir(sure, ses, kes, an, cikis):
        s.karistir(sure, ses, kes, an, cikis, *karistir.ayar)
    karistir.ayar = (muzik_g, efekt_g, muzik, efekt)
    return karistir
