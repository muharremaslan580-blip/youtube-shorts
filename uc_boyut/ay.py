"""'Ay her yıl bizden uzaklaşıyor' videosunun çekimleri: bavullu Ay, ip çeken Dünya, teleskoplu bilim insanı, Ay'a ayna bırakan astronot, lazer, koşan ışık tanesi, şerit metre, milimetrelik adım, 3,8 cm, uğurlama, uzayan tırnaklar, salyangozlu yarış.
Boylar ve uzaklıklar ölçekli değil, anlatım için."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cekimler import main  # noqa: E402
from ankara import isinli_fon  # noqa: E402
from bahce import bavul  # noqa: E402
from ev import Kisi  # noqa: E402
from firtina import Kronometre  # noqa: E402
from gezegen import gezegen, uzay  # noqa: E402
from gokcisim import Cisim  # noqa: E402
from karakter import _Yenilenen, ter_mesh  # noqa: E402
from kutuphane import _yalniz_kamera, kumas, spot, yumusat  # noqa: E402
from londra import pantolon  # noqa: E402
from okyanus import kok  # noqa: E402
from ortak import Patlama, Ucusan, gecis, gunes, hale, kirp, kivilcim_mesh, konfeti_mesh, m_plastik, yazi3, yer, zipla  # noqa: E402
from sahne import Kamera, alan_isigi, el_titremesi  # noqa: E402
from saturn import isiklar, puf_mesh  # noqa: E402
from uzaytakim import AynaTepsisi, ElK, Foton, Isin, Salyangoz, ay_modulu, ay_zemini, bilim_ek, cetvel_yatay, gozlemevi, metre_kasasi, serit_metre, teleskop  # noqa: E402
from varlik import _ara, _dag, halka  # noqa: E402
from venus import Astro  # noqa: E402
from yapi import TAU, Yapi, malzeme, rot, srgb, tas  # noqa: E402

ON = -math.pi / 2


# ---------------------------------------------------------------- ortak
def profesor(yer_, don, olcek, poz, **k):
    p = Kisi(yer_, don, olcek, poz, giysi=kumas("#F6F8FC"), sac="#F4F4F8", biyik="#F4F4F8", etek=False, ek=bilim_ek(), **k)
    pantolon("#4A5A78").parent = p.o
    return p


def ip_ciz(y, a, b, r=.016, sark=.02, renk="#E8C27A"):
    s = np.linspace(0, 1, 14)[:, None]
    a, b = np.asarray(a, float), np.asarray(b, float)
    y.boru(a * (1 - s) + b * s - np.array([0, 0, sark]) * np.sin(math.pi * s), r, malzeme("ip" + renk, srgb(renk), .9, kabart=(60, .8), isima=.05), n=9)


def ay_sahnesi(k=1.0, tohum=3, dunya=(.50, 7.5, 3.0, .85)):
    uzay("#5C66B8", .45, 40, (0, 4), 1.0)
    ay_zemini(tohum=tohum)
    gunes((.55, .65, -.62), 3.0 * k, "#FFF6E6", .02)
    alan_isigi((-1.6, -2.8, 2.2), (0, 0, .7), 70 * k, 1.1, "#EAF0FF")
    g, kr = gezegen("dunya", dunya[3], .3, .8, .35)
    g.location = dunya[:3]
    kr.rotation_euler.z = -2.0
    return kr


def gece_tepesi():
    """Yıldızlı gecede çimenli tepe."""
    uzay("#5C66C8", .55, 40, (0, 5), 1.1)
    y = Yapi()
    y.kure((9, 8, 1.2), malzeme("gece_cimen", srgb("#3F8F5A"), .95, leke=.2, leke_olcek=2, isima=.04), c=(0, 2.5, -1.2), nu=24, nv=60)
    y.nesne("tepe", 60)


# ---------------------------------------------------------------- 1. cümle
def c_kanca(sure):
    """Ay bavuluyla süzülüp gidiyor; Dünya gözü yaşlı, arkasından uzanıyor."""
    uzay("#7A84F0", .60, 40, (0, 0), 1.2)
    d, a, b = Cisim("dunya", .46, goz=.21), Cisim("ay2", .265, goz=.225, kol_r=.080), bavul(.30)
    isiklar((0, 0, 0), 1.15)
    ter = [Ucusan([ter_mesh(.026)], 5, (x, -.52, -.72), (.05, .02, .52), (.7, 1.2), 1.1, 3 + i, 0, True, -1) for i, x in enumerate((-.42, -.16))]
    c = Kamera(35)

    def kare(t):
        p = yumusat(t / sure)
        s = math.sin(TAU * 1.6 * t)
        d.kok.location, d.kok.rotation_euler = (-.33, 0, -.30 + .012 * s), (0, .15 + .04 * s, 0)
        d.yuz.ayarla(1.2 * kirp(t, .5), (.55, .30), -.8, .60 + .15 * math.sin(16 * t), .9, -.9)
        d.eller((-.95, -.50, -.55), (1.36 + .05 * math.sin(9 * t), -.45, .72 + .06 * s))
        w = math.sin(15 * t)
        a.kok.location, a.kok.rotation_euler = (.28 + .09 * p, -.05, .27 + .05 * p + .015 * s), (0, .10 + .07 * s, -.12)
        a.yuz.ayarla(1.0 * kirp(t, .2), (-.45, -.25), .95, .45, .6)
        a.eller((-1.20 + .16 * w, -.50, 1.05 + .05 * w), (1.18, -.45, -.42), pg="yumruk")
        bpy.context.view_layer.update()
        b.location, b.rotation_euler = tuple(yer(a.ic, (1.24 * a.r, -.48 * a.r, -.64 * a.r))), (0, .10 * math.sin(7 * t), .15)
        for x in ter:
            x.ayarla(t)
        c.bak(np.array([.06 - .10 * p, -3.08 + .14 * p, .13]) + el_titremesi(t, .006), (.0, 0, .06))
    return kare


def c_ip(sure):
    """Dünya, Ay'ı beline bağladığı iple çekiyor; Ay her yıl bir adım daha kaçıyor."""
    uzay("#9A74F0", .60, 40, (0, 0), 1.2)
    d, a = Cisim("dunya", .37, goz=.21), Cisim("ay2", .235, goz=.23, kol_r=.080)
    isiklar((0, 0, 0), 1.15)
    ip = _Yenilenen("ip")
    X = (-.02, .27, .56)
    Y = []
    for yil, x in zip((2025, 2026, 2027), X):
        o = yazi3(str(yil), .155, m_plastik("yil_sari", "#FFD21E", .3, isima=.25), .03, .004, kenar=m_plastik("yil_kenar", "#2A1C5C", .5))
        Y.append((o, x))
    T = (.10, .48, .86)
    toz = [Patlama(puf_mesh(("#FFFFFF", "#E9E2FF"), .022), 12, (x - .12, -.1, .10), (.4, .9), (-1, 0, .2), .8, .3, 2.6, tohum=5 + i, sure=.45) for i, x in enumerate(X)]
    from karakter import Terler
    tr = Terler(d.ic, [(-.30, -.24, .24), (.26, -.24, .28)], .030)
    c = Kamera(35)

    def kare(t):
        g = [gecis(t, q, q + .14) for q in T]
        x = -.26 + .24 * g[0] + .29 * g[1] + .29 * g[2]
        h = sum(math.sin(math.pi * v) for v in g)
        z = .30 + .09 * h
        cek = .5 + .5 * math.sin(20 * t)
        d.kok.location, d.kok.rotation_euler = (-.52 + .05 * sum(g) - .012 * cek, 0, -.10), (0, -.34 + .06 * cek, 0)
        d.yuz.ayarla(.55 + .5 * h, (.6, .2), -.8, .30 + .5 * h, .3, .7)
        a.kok.location, a.kok.rotation_euler = (x, -.05, z), (0, .22 - .10 * h, 0)
        a.yuz.ayarla(1.05 * kirp(t, .3), (.6 if h > .1 else -.5, .2), .9, .35 + .3 * h, .6)
        a.eller((-1.2, -.45, .75 + .25 * h), (1.25, -.45, .75 + .25 * h))
        bel = np.array([x, -.05, z - .06])
        d.eller((.42, -1.12, -.62), (1.02, -.92, -.40), (-.02, -.36, -.20), (.1, -.2, -.25), "yumruk", "yumruk")
        bpy.context.view_layer.update()
        e0, e1 = (np.array(yer(d.ic, np.array(q) * d.r)) for q in ((.47, -1.18, -.60), (1.07, -.97, -.37)))
        y = Yapi()
        ip_ciz(y, e0 + (e0 - e1) * .4 - [0, 0, .14], e0)
        ip_ciz(y, e0, e1, sark=0)
        ip_ciz(y, e1, bel + [-.21, -.09, 0], sark=.015 + .05 * (1 - min(1, h + .3)))
        halka(y, .238, .238, 0, .018, malzeme("ip#E8C27A", srgb("#E8C27A"), .9, kabart=(60, .8), isima=.05), n=50, m=9, M=tas(*bel) @ rot("Y", .22 - .10 * h))
        ip.koy(y)
        for (o, xx), v, q in zip(Y, g, T):
            o.location, o.scale = (xx - .06, -.05, .73), (max(1e-4, zipla(t - q - .06, .3) if t > q + .06 else 0),) * 3
        for q, v in zip(toz, T):
            q.ayarla(t - v)
        tr.ayarla(t, .8)
        p = yumusat(t / sure)
        c.bak(np.array([-.04 + .08 * p, -2.95 + .16 * p, .22]) + el_titremesi(t, .008), (.0, 0, .10))
    return kare


# ---------------------------------------------------------------- 2. cümle
def c_bilim(sure):
    """Gece tepede bilim insanı teleskoptan bakıp bize dönüyor; gökte Ay göz kırpıyor."""
    gece_tepesi()
    k = profesor((-.42, .05, 0), ON + .62, .78, lambda t: dict(eller=((.34, .20, 1.24), (.30 - .12 * gecis(t, .55, .68), -.16 - .30 * gecis(t, .55, .68), 1.00 + .66 * gecis(t, .55, .68))), parmak=(False, True), goz=1.0 + .4 * gecis(t, .55, .65), gul=.7, agiz=.1 + .45 * gecis(t, .55, .65) * abs(math.sin(9 * t)), kas=.3 + .6 * gecis(t, .55, .65), bas=(.10 - .55 * gecis(t, .45, .60), .10 - .08 * gecis(t, .45, .6)), egim=.12 * (1 - gecis(t, .45, .6))))
    tl, g, m = teleskop(.98, .72)
    tl.location = (.30, .10, 0)
    a = Cisim("ay2", .26, kollu=False, goz=.225)
    a.kok.location = (.50, 1.6, 1.86)
    h = hale(.60, "#FFF6D8", .7, 1.5)
    h.location = (.50, 1.95, 1.86)
    isiklar((0, 0, .8), 1.05)
    alan_isigi((1.4, -1.2, 2.4), (-.3, 0, 1.1), 26, .8, "#FFE9C0")
    c = Kamera(35)

    def kare(t):
        k.ayarla(t)
        w = 1 - gecis(t, .70, .78) * (1 - gecis(t, .95, 1.02))
        a.yuz.ayarla((1.0, 1.0 * max(.03, w)), (-.4, -.4), .95, .25, .5)
        a.kok.location.z = 1.86 + .015 * math.sin(3 * t)
        p = yumusat(t / sure)
        c.bak(np.array([.06 - .10 * p, -3.05 + .20 * p, 1.12]) + el_titremesi(t, .006), (.03, 0, .98))
    return kare


def zipla_ay(t, f=1.5):
    """Düşük yerçekiminde yumuşak sıçrama: (yükseklik, faz)."""
    u = (t * f) % 1.0
    return 4 * u * (1 - u), u


def c_apollo(sure):
    """Astronot elinde ayna tepsisiyle Ay'da zıplaya zıplaya geliyor; arkada iniş aracı, gökte Dünya."""
    ay_sahnesi(dunya=(-1.45, 8.0, 3.15, .72))
    m = ay_modulu(1.05)
    m.location, m.rotation_euler = (-.62, 1.9, -.02), (0, 0, .35)
    a = Astro(lambda t: dict(eller=((.36, .19, 1.10), (.36, -.19, 1.10)), goz=1.05 * kirp(t, .3), agiz=.45, gul=1.0, kas=.5, bas=(.05 * math.sin(4 * t), -.05), egim=.05 * math.sin(9 * t)), .92)
    tp = AynaTepsisi(.36, ayak=False)
    toz = [Patlama(puf_mesh(("#E2DED4", "#CFCBC1"), .020), 16, (.18 - .06 * i, -.05 - .30 * i, .03), (.3, .8), (0, 0, .5), 1.3, .5, 2.2, tohum=2 + i, sure=.5) for i in range(3)]
    c = Kamera(35)

    def kare(t):
        z, u = zipla_ay(t, 1.55)
        a.ayarla(t)
        a.kok.location, a.kok.rotation_euler = (.20 - .06 * t, .10 - .38 * t, .02 + .24 * z), (.05 * math.sin(TAU * u), .06 * math.sin(9.7 * t), .06 * math.sin(4 * t))
        bpy.context.view_layer.update()
        tp.kok.location, tp.kok.rotation_euler = tuple(yer(a.ic, (.40, 0, .585))), (.10, a.kok.rotation_euler.y, 0)
        tp.parla(0)
        for i, q in enumerate(toz):
            q.ayarla(t - (i + 0.0) / 1.55 - .02)
        p = yumusat(t / sure)
        c.bak(np.array([-.06 + .10 * p, -3.15 + .10 * p, 1.10]) + el_titremesi(t, .006), (.05, 0, .92))
    return kare


def c_ayna(sure):
    """Astronot aynayı Ay toprağına bırakıyor: tepsi yere oturuyor, camları ışıldıyor."""
    ay_sahnesi(dunya=(1.30, 8.0, 2.62, .72), tohum=5)
    a = Astro(lambda t: dict(eller=((.36 - .06 * gecis(t, .22, .34), .20, 1.04 + .44 * gecis(t, .30, .44)), (.36 - .10 * gecis(t, .22, .34), -.20, 1.04 - .10 * gecis(t, .30, .44))), parmak=(True, False), goz=1.1 * kirp(t, .55), agiz=.2 + .4 * gecis(t, .34, .44), gul=1.0, kas=.5, bas=(.20 - .10 * gecis(t, .3, .45), .30 - .28 * gecis(t, .30, .45)), egim=.24 * (1 - gecis(t, .22, .38))), .92)
    a.kok.location, a.kok.rotation_euler = (-.36, .20, .0), (0, 0, .30)
    tp = AynaTepsisi(.60)
    toz = Patlama(puf_mesh(("#E2DED4", "#CFCBC1"), .024), 34, (.24, -.40, .05), (.5, 1.3), (0, -.2, .35), 1.4, .5, 2.4, sure=.7)
    I = Patlama([kivilcim_mesh(.014, "#BDF3FF", 1.1), kivilcim_mesh(.010, "#FFFFFF", 1.2)], 34, (.24, -.52, .46), (.6, 1.5), (0, -.2, 1), 1.1, .3, 1.8, sure=.8)
    h = hale(.62, "#BDEBFF", .8, 1.6)
    c = Kamera(35)
    YER = .24

    def kare(t):
        a.ayarla(t)
        q = np.clip(t / YER, 0, 1)
        u = max(0, t - YER)
        tp.kok.location = (.24, -.40, .52 * (1 - q * q) + .05 * math.exp(-9 * u) * abs(math.sin(22 * u)) * (u > 0))
        tp.kok.rotation_euler = (0, .12 * (1 - q), -.12)
        tp.parla(.30 < t < .42 or .52 < t < .60 or t > .72)
        toz.ayarla(t - YER)
        I.ayarla(t - .32)
        h.location, h.scale = (.24, -.10, .30), (max(1e-4, gecis(t, .30, .42) * (1 + .08 * math.sin(16 * t))),) * 3
        p = yumusat(t / sure)
        c.bak(np.array([.06, -2.85 + .26 * p, 1.00]) + el_titremesi(t, .006), (.02, 0, .72))
    return kare


def c_olcum(sure):
    """Dünya'dan gelen yeşil ışın Ay'ın yanağındaki aynaya çarpıp geri dönüyor; Ay gıdıklanıyor."""
    uzay("#5F8AF0", .60, 40, (0, 0), 1.2)
    a = Cisim("ay2", .55, goz=.195)
    a.kok.location = (.16, .10, .20)
    d, kr = gezegen("dunya", .62, .3, .8, .35)
    d.location = (-.86, -.10, -1.25)
    isiklar((0, 0, .1), 1.15)
    tp = AynaTepsisi(.27, ayak=False, n=5, egik=1.05)
    tp.kok.location, tp.kok.rotation_euler = (-.17, -.36, -.06), (0, .18, -.45)
    I = Isin(.017)
    pl = [hale(.10, "#C8FFD4", 1.6, 1.3) for _ in range(3)]
    K = Patlama([kivilcim_mesh(.012, "#8CFFA8", 1.2)], 30, (-.18, -.46, -.04), (.5, 1.3), (-.6, -.3, .6), 1.0, .3, 2.0, sure=.7)
    p0, p1 = np.array([-.64, -.42, -.86]), np.array([-.18, -.43, -.07])
    c = Kamera(35)

    def kare(t):
        g = gecis(t, .02, .16)
        I.ayarla(p0, p0 + (p1 - p0) * g, .8 + .25 * math.sin(40 * t))
        tp.parla(t > .16)
        for i, o in enumerate(pl):
            u = (t * 1.7 + i / 3) % 1.0
            v = 2 * u if u < .5 else 2 - 2 * u
            o.location, o.hide_render = tuple(p0 + (p1 - p0) * v + [0, -.05, 0]), bool(t < .16)
        s = math.sin(26 * t) * gecis(t, .16, .28)
        a.kok.rotation_euler = (0, .05 * s, 0)
        a.yuz.ayarla((1.0 if t < .16 else .42 + .10 * s) if t < .30 else .40, (-.5, -.5), 1.0, .30 + .45 * gecis(t, .16, .26) + .12 * s, .7)
        a.eller((-1.02, -.62, .55 + .06 * s), (1.12, -.40, .30 + .10 * s))
        K.ayarla((t - .16) % .55 if t > .16 else -1)
        kr.rotation_euler.z = -1.2 + .2 * t
        p = yumusat(t / sure)
        c.bak(np.array([.05 - .08 * p, -2.95 + .20 * p, .18]) + el_titremesi(t, .006), (0, 0, .10))
    return kare


# ---------------------------------------------------------------- 3. cümle
def c_lazer(sure):
    """Gözlemevinin kubbesinden Ay'a yeşil lazer fırlıyor."""
    gece_tepesi()
    g, p, d = gozlemevi(1.0, -.80, .98)
    g.location = (-.34, .9, -.02)
    a = Cisim("ay2", .24, kollu=False, goz=.225)
    A = np.array([.62, 1.4, 2.06])
    a.kok.location = tuple(A)
    isiklar((0, 0, .8), 1.05)
    alan_isigi((-1.8, -1.5, 1.6), (-.3, .9, .6), 30, .8, "#FFE9C0")
    I = Isin(.026)
    h = hale(.42, "#8CFFA8", 1.4, 1.5)
    k = profesor((.55, .10, 0), ON - .55, .60, lambda t: dict(eller=((.20, .24, 1.62 + .10 * math.sin(22 * t)), (.20, -.24, 1.62 - .10 * math.sin(22 * t))), goz=1.4, gul=1.0, agiz=.8, kas=1.0, bas=(-.10, -.10)))
    c = Kamera(35)

    def kare(t):
        q = np.array(g.location) + p
        e = gecis(t, .10, .20)
        I.ayarla(q, q + (A - np.array([.10, .24, .12]) - q) * e, (1.0 + .35 * math.sin(45 * t)) * (t > .10))
        h.location, h.scale = tuple(q + [0, -.05, 0]), (max(1e-4, (t > .10) * (.7 + .3 * math.sin(38 * t) + .8 * math.exp(-10 * max(0, t - .10)))),) * 3
        a.yuz.ayarla(1.0 + .4 * e, (-.5, -.5), -.1 * e, .3 + .6 * e, .4 + .6 * e)
        a.kok.rotation_euler.y = .06 * math.sin(40 * t) * e
        k.ayarla(t)
        pq = yumusat(t / sure)
        c.bak(np.array([.02, -3.05 + .20 * pq, 1.16]) + el_titremesi(t, .006 + .012 * e), (.05, 0, 1.06))
    return kare


def c_gidis(sure):
    """Işık tanesi Dünya'dan Ay'daki aynaya koşuyor, sekip geri dönüyor; kronometre sayıyor."""
    uzay("#6A74E8", .60, 40, (0, 0), 1.2)
    d, a = Cisim("dunya", .40, goz=.20, kollu=False), Cisim("ay2", .25, goz=.21, kollu=False)
    D, A = np.array([-.52, .10, -.18]), np.array([.56, .10, .40])
    d.kok.location, a.kok.location = tuple(D), tuple(A)
    isiklar((0, 0, .1), 1.15)
    tp = AynaTepsisi(.20, ayak=False, n=4, egik=1.15)
    tp.kok.location, tp.kok.rotation_euler = (.40, -.16, .30), (0, .25, -.6)
    f = Foton(.125)
    kn = Kronometre(.23)
    kn.kok.location = (-.42, -.05, .50)
    y = Yapi()
    n = 15
    P = [np.array([-.24, -.25, .02]) * (1 - u) + np.array([.34, -.25, .27]) * u + np.array([0, 0, .16 * math.sin(math.pi * u)]) for u in np.linspace(0, 1, n)]
    for q in P[1:-1]:
        y.kure(.012, m_plastik("yol_nokta", "#BFFFD0", .4, isima=.6), c=tuple(q - np.array([0, -.05, .20])), nu=6, nv=9)
    y.nesne("yol", 60)
    K = Patlama([kivilcim_mesh(.012, "#8CFFA8", 1.2), kivilcim_mesh(.010, "#FFFFFF", 1.2)], 30, (.38, -.28, .30), (.6, 1.5), (-.6, -.3, .4), 1.0, .3, 2.0, sure=.5)
    c = Kamera(35)
    T0, T1 = .06, .60

    def kare(t):
        u = np.clip((t - T0) / (T1 - T0), 0, 1) if t < T1 else np.clip(1 - (t - T1 - .03) / .56, 0, 1)
        yon = 1 if t < T1 else -1
        i = u * (n - 1)
        q = P[int(i)] * (1 - i % 1) + P[min(n - 1, int(i) + 1)] * (i % 1)
        f.kok.location, f.kok.rotation_euler = tuple(q), (0, -.30 * yon * math.cos(math.pi * u), 0)
        f.ayarla(t, yon, 30, 1.0, agiz=.55 + .2 * math.sin(20 * t))
        s = math.exp(-14 * abs(t - T1))
        tp.parla(abs(t - T1) < .10)
        tp.kok.rotation_euler.y = .25 + .30 * s
        a.yuz.ayarla((1.05 + .35 * s) * kirp(t, .2), (-.6, -.3), .9, .25 + .5 * s, .5 + .4 * s)
        d.yuz.ayarla(1.05 * kirp(t, .5), (.7, .3), .9, .25 + .4 * gecis(t, 1.02, 1.12), .5)
        kn.ayarla(2.5 * 60 / 5 * np.clip((t - T0) / 1.13, 0, 1))
        kn.kok.rotation_euler = (0, .05 * math.sin(30 * t), .12)
        K.ayarla(t - T1)
        p = yumusat(t / sure)
        c.bak(np.array([.05 - .10 * p, -2.95 + .16 * p, .20]) + el_titremesi(t, .006), (.02, 0, .12))
    return kare


def roket_mesh(b=.12):
    y, r, w = Yapi(), m_plastik("roket_kirmizi", "#E2453A", .35, isima=.1), m_plastik("roket_ak", "#F6F8FC", .35, isima=.12)
    X = rot("Y", math.pi / 2)
    y.donel([(-.9 * b, .20 * b, .20 * b), (-.7 * b, .30 * b, .30 * b), (.1 * b, .33 * b, .33 * b), (.55 * b, .24 * b, .24 * b)], w, n=22, M=X)
    y.donel([(.55 * b, .24 * b, .24 * b), (.85 * b, .12 * b, .12 * b), (1.02 * b, .001, .001)], r, n=22, M=X)
    for i in range(3):
        a = TAU * i / 3 + math.pi / 2
        y.kure((.26 * b, .03 * b, .20 * b), r, c=(-.72 * b, 0, .34 * b), nu=7, nv=12, M=rot("X", a))
    y.kure((.09 * b, .05 * b, .09 * b), m_plastik("roket_cam", "#5CC8F2", .1, isima=.3), c=(.18 * b, -.31 * b, 0), nu=8, nv=12)
    return y.nesne("roket", 60)


def c_mesafe(sure):
    """Dünya ile Ay şerit metreyi iki ucundan tutmuş, araları ölçülüyor."""
    uzay("#4F9AF0", .60, 40, (0, 0), 1.2)
    d, a = Cisim("dunya", .33, goz=.21), Cisim("ay2", .21, goz=.23, kol_r=.080)
    isiklar((0, 0, .1), 1.15)
    ks = metre_kasasi(.17)
    s = serit_metre(1.0, .105, .05)
    rk = roket_mesh(.115)
    al = Ucusan(puf_mesh(("#FFE9A8", "#FFB45A", "#FFFFFF"), .016), 14, (0, 0, 0), (.02, .02, .02), (.6, 1.2), 2.0, 4)
    c = Kamera(35)

    def kare(t):
        g = zipla(t - .02, .40) if t > .02 else 0
        x0, x1 = -.20, -.20 + .50 * g
        w = .02 * math.sin(5 * t)
        d.kok.location, a.kok.location = (-.50, .05, .18 + w), (x1 + .30, .05, .22 - w)
        d.eller((-1.25, -.4, .60), (1.02, -.75, -.52), pg="yumruk")
        a.eller((-1.05, -.85, -.62), (1.25, -.4, .75 + .2 * math.sin(14 * t)), ps="yumruk")
        d.yuz.ayarla(1.05 * kirp(t, .5), (.6, -.4), .9, .35, .5)
        a.yuz.ayarla(1.05 * kirp(t, .2), (-.6, -.4), .9, .35, .5)
        ks.location, ks.rotation_euler = (x0 + .02, -.24, -.02), (0, .05 * math.sin(9 * t), 0)
        s.location, s.scale = (x0 + .06, -.24, -.02), (max(1e-3, x1 - x0 - .02), 1, 1)
        u = np.clip((t - .20) / .72, 0, 1)
        rk.location, rk.rotation_euler = (-.26 + .74 * u, -.30, .15 + .32 * math.sin(math.pi * u)), (0, -.75 * math.cos(math.pi * u), 0)
        al.m = np.array(rk.location) + [-.12 * math.cos(.75 * math.cos(math.pi * u)), 0, -.12 * math.sin(.75 * math.cos(math.pi * u))]
        al.ayarla(t, u > 0)
        p = yumusat(t / sure)
        c.bak(np.array([.05 - .10 * p, -2.95 + .18 * p, .16]) + el_titremesi(t, .006), (0, 0, .08))
    return kare


def c_milim(sure):
    """Bilim insanı dev büyüteçle bakıyor; Ay cetvelin üstünde bir milimetrelik adım atıyor."""
    from canli import goz
    oda_isigi = isinli_fon("#2F6FD0", "#3E80E4", (0, 2.6, 1.55))
    del oda_isigi
    from kutuphane import oda_havasi
    oda_havasi("#E8F0FF", .66, "#FFFFFF", .001, .1)
    alan_isigi((-1.5, -2.9, 2.6), (0, 0, 1.1), 88, 1.1, "#FFFFFF")
    alan_isigi((2.0, -1.8, 1.6), (0, 0, 1.1), 32, .9, "#FFE0C8")
    ADIM = (.62, 1.06)
    sok = lambda t: gecis(t, 1.10, 1.22)
    k = profesor((-.02, .34, -.02), ON, 1.0, lambda t: dict(eller=((.30, .30, 1.02 + .62 * sok(t)), (.27, -.17, 1.30)), goz=1.2 + .2 * sok(t), gul=.6 + .4 * sok(t), agiz=.10 + .65 * sok(t), kas=.4 + .6 * sok(t), bas=(.0, .16 - .10 * sok(t)), egim=.16 - .10 * sok(t)))
    y = Yapi()
    cm, mt = malzeme("buy_cam", srgb("#DDF4FF"), .05, kat=1.0, isima=.25), malzeme("buy_metal", srgb("#E8A93A"), .25, metal=.55, isima=.10)
    halka(y, .135, .135, 0, .017, mt, n=60, m=12, M=rot("X", math.pi / 2))
    y.donel([(-.004, .001, .001), (-.004, .130, .130), (.004, .130, .130), (.004, .001, .001)], cm, n=50, M=rot("X", math.pi / 2))
    y.boru(np.array([[0, 0, -.14], [0, 0, -.40]]), [.016, .024], m_plastik("buy_sap", "#7A3A1E", .5), n=14)
    b = y.nesne("buyutec", 50)
    gz = _Yenilenen("dev_goz")
    r = cetvel_yatay(3, .46, .30)
    r.location = (-.69, -.42, .93)
    a = Cisim("ay2", .135, goz=.235, kol_r=.085)
    ok = Yapi()
    pm = m_plastik("adim_pembe", "#FF2E6E", .4, isima=.35)
    X0 = -.69 + 1.4 * .46
    for x in (X0, X0 + .046):
        ok.kutu((x - .0045, -.452, .80), (x + .0045, -.446, .975), pm, .0)
    ok = ok.nesne("cizgiler", 0)
    et = yazi3("1 mm", .12, pm, .02, .003, kenar=m_plastik("et_kenar", "#FFFFFF", .4, isima=.15))
    K = Patlama(konfeti_mesh(("#FFD21E", "#FF5C8A", "#FFFFFF", "#5CE07C"), .018), 46, (0, .9, 1.5), (1.0, 2.2), (0, .1, 1), 1.2, 1.9, 1.6, sure=.9)
    c = Kamera(35)

    def kare(t):
        k.ayarla(t)
        s = sok(t)
        bx, bz = -.055 - .10 * s, 1.665 - .02 * math.sin(3 * t) - .06 * s
        b.location, b.rotation_euler = (bx, -.02, bz), (0, .30, 0)
        y = Yapi()
        goz(y, tas(bx, -.030, bz) @ rot("Z", -math.pi / 2), (0, 0, 0), .098, 1.15 * kirp(t, .3), (.1, -.75 + .6 * s), "#4A8ACB", malzeme("ten_dev", srgb("#D2976A"), .55, isima=.05), .2, 0, bebek=.52)
        gz.koy(y, 60)
        g = gecis(t, *ADIM)
        h = math.sin(math.pi * g)
        w = math.sin(30 * t) * (0 < g < 1)
        a.kok.location, a.kok.rotation_euler = (X0 + .046 * g, -.43, .93 + .137 + .045 * h), (0, .10 * w, 0)
        a.yuz.ayarla(1.15 * kirp(t, .6), (.5, -.7) if g < 1 else (0, 0), .8, .15 + .3 * s, .7)
        a.eller((-1.25, -.4, .5 + .3 * h), (1.25, -.4, .5 + .3 * h))
        ok.hide_render = bool(t < ADIM[1])
        et.location, et.scale = (X0 + .33, -.47, 1.05), (max(1e-4, zipla(t - ADIM[1], .3) if t > ADIM[1] else 0),) * 3
        K.ayarla(t - 1.14)
        p = yumusat(t / sure)
        c.bak(np.array([.05 - .10 * p, -2.62 + .30 * p, 1.28]) + el_titremesi(t, .005), (0, 0, 1.17))
    return kare


# ---------------------------------------------------------------- 4. cümle
def c_sonuc(sure):
    """Sahne ışıkları dolaşıyor, bilim insanı zarfı açıyor."""
    from kutuphane import oda_havasi
    oda_havasi("#FFD9E0", .40, "#FFFFFF", .012, .5)
    isinli_fon("#8E1530", "#A81C3C", (0, 2.4, 1.2))
    y = Yapi()
    y.donel([(0, .85, .85), (.10, .85, .85), (.12, .80, .80), (.12, .001, .001)], m_plastik("sahne_altin", "#F2B632", .35, isima=.10), n=70)
    y.nesne("sahne", 40)
    alan_isigi((-1.3, -2.9, 2.6), (0, 0, 1.1), 84, 1.1, "#FFF4E0")
    S = [spot((x, .9, 3.2), (0, 0, 1.0), 260, 24, .4, r) for x, r in ((-1.1, "#FFE08A"), (1.1, "#FF9AD8"))]
    k = profesor((0, .10, .12), ON, .82, lambda t: dict(eller=((.36, .13 + .05 * gecis(t, .20, .34), 1.10 + .14 * gecis(t, .20, .34)), (.36, -.13, 1.10)), goz=1.3, gul=.6, agiz=.15 + .6 * gecis(t, .28, .38), kas=.9, bas=(.06 * math.sin(20 * t), .16 - .12 * gecis(t, .28, .38)), egim=.02))
    y = Yapi()
    y.kutu((-.19, -.006, -.13), (.19, .006, .13), m_plastik("zarf", "#FFF6DE", .6, isima=.12), .004)
    y.ucgen([(-.19, -.009, .13), (.19, -.009, .13), (0, -.011, -.02)], [[0, 1, 2]], m_plastik("zarf_kapak", "#F0D9A0", .6, isima=.10))
    y.donel([(0, .034, .034), (.010, .030, .030), (.011, .001, .001)], m_plastik("zarf_muhur", "#D8232F", .35, isima=.1), n=20, M=tas(0, -.010, -.01) @ rot("X", math.pi / 2))
    z = y.nesne("zarf", 0)
    q = yazi3("?", .22, m_plastik("soru_kirmizi", "#E2203A", .4, isima=.15), .02, .003)
    y = Yapi()
    y.kutu((-.165, -.004, -.12), (.165, .004, .12), m_plastik("kart_sonuc", "#FFFFFF", .5, isima=.25), .003)
    kt = y.nesne("kart", 0)
    q.parent, q.location = kt, (0, -.012, 0)
    c = Kamera(35)

    def kare(t):
        k.ayarla(t)
        for i, s in enumerate(S):
            s.rotation_euler.y += .0
            s.location.x = (-1.1, 1.1)[i] + .5 * math.sin(11 * t + 2 * i)
        u = gecis(t, .20, .34)
        z.location, z.rotation_euler = (0, -.225, 1.04), (0, .05 * math.sin(16 * t), 0)
        kt.location, kt.rotation_euler = (.03 * u, -.205, 1.05 + .20 * u), (0, .10 * u, 0)
        p = yumusat(t / sure)
        c.bak(np.array([0, -2.50 + .30 * p, 1.34]) + el_titremesi(t, .006), (0, 0, 1.22))
    return kare


AYLAR = ("OCAK", "ŞUBAT", "MART", "NİSAN", "MAYIS", "HAZİRAN", "TEMMUZ", "AĞUSTOS", "EYLÜL", "EKİM", "KASIM", "ARALIK")


def c_yilda(sure):
    """Dev takvimin yaprakları uçuyor: on iki ay geçerken Ay parmak ucunda ilerliyor."""
    uzay("#E08AC8", .55, 40, (0, 0), 1.1)
    isiklar((0, 0, .2), 1.1)
    k, y = kok("takvim"), Yapi()
    y.kutu((-.46, 0, -.46), (.46, .05, .46), m_plastik("tak_ak", "#FFFFFF", .5, isima=.14), .02)
    y.kutu((-.46, -.010, .20), (.46, .05, .46), m_plastik("tak_kirmizi", "#E2203A", .4, isima=.12), .02)
    for i in range(5):
        for j in range(7):
            y.kutu((-.38 + .112 * j, -.006, .06 - .105 * i), (-.30 + .112 * j, .0, .13 - .105 * i), m_plastik("tak_gun", "#DDE3F0", .6), .004)
    for x in (-.28, .28):
        halka(y, .045, .045, 0, .013, m_plastik("tak_halka", "#C9CED8", .3), n=26, m=8, M=tas(x, -.01, .47) @ rot("Y", math.pi / 2))
    y.nesne("takvim", 30).parent = k
    k.location, k.scale = (0, .35, .36), (.92, .92, .92)
    L = []
    for a_ in AYLAR:
        o = yazi3(a_, .19, m_plastik("tak_yazi", "#FFFFFF", .4, isima=.3), .02, .003, en=.80)
        o.parent, o.location = k, (0, -.020, .325)
        L.append(o)
    y = Yapi()
    y.kutu((-.16, -.003, -.16), (.16, .003, .16), m_plastik("yaprak_ak", "#FFFFFF", .6, isima=.16), .001)
    y.kutu((-.16, -.005, .08), (.16, .0, .16), m_plastik("tak_kirmizi", "#E2203A", .4, isima=.12), .001)
    ym = y.mesh("yaprak", 0)
    from kus import nes
    Y = [nes("yaprak", ym) for _ in range(12)]
    a = Cisim("ay2", .20, goz=.23, kol_r=.080)
    c = Kamera(35)

    def kare(t):
        i = min(11, int(t / .072))
        for j, o in enumerate(L):
            o.hide_render = bool(j != i)
        for j, o in enumerate(Y):
            q = t - .072 * (j + 1)
            o.hide_render = bool(q < 0)
            q = max(0, q)
            s = (-1) ** j
            o.location = (s * (.22 + 2.1 * q), .24 - 1.2 * q, .24 + .55 * q - 1.6 * q * q + .05 * (j % 3))
            o.rotation_euler = (3 * q * s, 5 * q, 7 * q * s + .3 * j)
        w = math.sin(TAU * 3.2 * t)
        a.kok.location, a.kok.rotation_euler = (-.24 + .42 * t, -.30, -.06 + .035 * abs(w)), (0, .14 * w, .25)
        a.yuz.ayarla(1.1 * kirp(t, .3), (.7, -.1), .8, .15, .6)
        a.eller((-1.15, -.60, .75 + .15 * w), (1.15, -.60, .75 - .15 * w), ps="acik")
        k.rotation_euler = (0, .02 * math.sin(20 * t), 0)
        p = yumusat(t / sure)
        c.bak(np.array([.05 - .10 * p, -2.85 + .18 * p, .24]) + el_titremesi(t, .006), (0, 0, .13))
    return kare


def c_cm(sure):
    """Cetvelde pembe şerit 3,8'e kadar uzuyor; ucunda Ay, elinde bayrakla."""
    uzay("#3FB6D8", .60, 40, (0, 0), 1.1)
    isiklar((0, 0, .2), 1.15)
    U = .335
    r = cetvel_yatay(4, U, .34)
    r.location = (-.72, 0, .02)
    y = Yapi()
    y.kutu((0, -.034, -.052), (1.0, .0, .052), m_plastik("serit_pembe", "#FF2E6E", .3, isima=.35), .0)
    s = y.nesne("pembe", 0)
    a = Cisim("ay2", .235, goz=.225, kol_r=.080)
    H = [yazi3(h, b, m_plastik("cm_sari", "#FFD21E", .3, isima=.30), .07, .008, kenar=m_plastik("cm_kenar", "#7A1238", .5)) for h, b in (("3", .50), (",", .50), ("8", .50), ("CM", .30))]
    X = (-.56, -.40, -.24, .09)
    K = Patlama(konfeti_mesh(("#FFD21E", "#FF5C8A", "#FFFFFF", "#5CE07C"), .022), 80, (-.15, .4, .45), (1.2, 2.6), (0, .1, 1), 1.2, 2.0, 1.6, sure=1.1)
    c = Kamera(35)

    def kare(t):
        g = gecis(t, .04, .62)
        L = max(.002, 3.8 * U * g)
        s.location, s.scale = (-.72, -.012, .085), (L, 1, 1)
        w = math.sin(24 * t) * (g < 1)
        a.kok.location, a.kok.rotation_euler = (min(.54, -.72 + L + .02), -.10, .37 + .02 * abs(w) + .05 * abs(math.sin(9 * (t - .7))) * (t > .7)), (0, .12 * w, -.20)
        j = gecis(t, .66, .78)
        a.yuz.ayarla(1.1 * kirp(t, .4), (-.6 * j, .2 * j), 1.0, .3 + .35 * j, .5 + .3 * j)
        a.eller((-1.20, -.45, .35 + .75 * j), (1.15, -.45, .35 + .75 * j))
        for i, (o, x) in enumerate(zip(H, X)):
            t0 = (.0, .12, .06, .80)[i] + .02
            z = zipla(t - t0, .32) if t > t0 else 0
            o.location, o.scale, o.rotation_euler = (x, -.05, (.50, .39, .50, .42)[i] + .012 * math.sin(6 * t + i)), (max(1e-4, z),) * 3, (0, .05 * math.sin(5 * t + 2 * i), 0)
        K.ayarla(t - .68)
        p = yumusat(t / sure)
        c.bak(np.array([.06 - .12 * p, -2.98 + .22 * p, .32]) + el_titremesi(t, .006), (0, 0, .16))
    return kare


def c_uzak(sure):
    """Dünya'nın omzunun üstünden: Ay bavuluyla mendil sallaya sallaya uzaklaşıyor."""
    uzay("#6A74E8", .62, 40, (0, 0), 1.25)
    d, kr = gezegen("dunya", .80, .3, .6, .30)
    kol = _Yenilenen("kol")
    a, b = Cisim("ay2", .36, goz=.215, kol_r=.075), bavul(.40)
    isiklar((0, 0, .1), 1.2)
    alan_isigi((0, -1.4, 1.6), (.1, 1.5, .4), 60, .8, "#FFF2DC")
    mn = _Yenilenen("mendil")
    from karakter import Kollar
    k = Kollar(d, .070, "#3A8DE0", k=1.05)
    n = 15
    U, V = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n), indexing="ij")
    ms = malzeme("mendil", srgb("#FFFFFF"), .85, isima=.18)
    c = Kamera(35)

    def mendil(y, p, t, w, kk):
        P = np.stack([U * .30 - .05, .03 * np.sin(9 * U - 16 * t) * U, (V - .5) * .28 * (.25 + .75 * U) - .10 * U + .06 * np.sin(8 * U - 14 * t) * U], -1) * kk
        y.izgara(P @ np.array(rot("Y", -.5 * w))[:3, :3].T + np.asarray(p), ms)

    def kare(t):
        p = np.clip(t / sure, 0, 1)
        w = math.sin(TAU * 2.0 * t)
        d.location, d.rotation_euler = (.30, -.55, -1.03), (0, -.3, 0)
        kr.rotation_euler.z = 1.3
        el = np.array([-.40 + .12 * w, .05, 1.20])
        k.ayarla([((-.30, .10, .70), tuple(el), (-.06, 0, .0), "yumruk")])
        Y = .55 + 2.6 * p ** 1.1
        a.kok.location, a.kok.rotation_euler = (.10 + .24 * p, Y, .40 + .34 * p), (0, .10 * w, -.08)
        a.yuz.ayarla(1.0 * kirp(t, .6), (-.1, -.3), .8, .35 + .15 * w, .7, -.3)
        a.eller((-1.25 + .22 * w, -.40, 1.02), (1.20, -.40, -.40), ps="acik", pg="yumruk")
        bpy.context.view_layer.update()
        b.location, b.rotation_euler = tuple(yer(a.ic, (1.26 * a.r, -.43 * a.r, -.62 * a.r))), (0, .08 * math.sin(7 * t), .15)
        y = Yapi()
        mendil(y, np.array(d.location) + np.array(rot("Y", -.3))[:3, :3] @ (el + [.02, -.06, .12]), t, w, 1.0)
        mn.koy(y)
        c.bak(np.array([.04, -2.95 + .10 * p, .16]) + el_titremesi(t, .006), (.02, 0, .12))
    return kare


# ---------------------------------------------------------------- 5. cümle
def c_tirnak(sure):
    """Yüzlü elin tırnakları cetvel boyunca uzuyor; el şaşkın."""
    from kutuphane import oda_havasi
    oda_havasi("#FFF4EC", .64, "#FFFFFF", .001, .1)
    isinli_fon("#12A59A", "#1DB8AC", (0, 2.6, .1))
    alan_isigi((-1.5, -2.9, 2.0), (0, 0, .1), 92, 1.1, "#FFFFFF")
    alan_isigi((2.0, -1.8, .8), (0, 0, .1), 32, .9, "#FFE0C8")
    e = ElK(1.05)
    e.kok.location = (.03, 0, -.22)
    r = cetvel_yatay(4, .20, .16)
    r.location, r.rotation_euler = (.52, .02, .06), (0, -math.pi / 2, 0)
    c = Kamera(35)

    def kare(t):
        g = gecis(t, .12, .90)
        e.ayarla(.02 + .20 * g, acik=(1.0 + .40 * g) * kirp(t, .5), bak=(.0, .9), gul=.7 - .9 * g, agiz=.10 + .60 * g, kas=.3 + .7 * g)
        e.kok.rotation_euler = (0, .05 * math.sin(4 * t) + .012 * math.sin(50 * t) * g, .06 * math.sin(3 * t))
        p = yumusat(t / sure)
        c.bak(np.array([.05 - .10 * p, -2.75 + .22 * p, .08]) + el_titremesi(t, .006), (.02, 0, .04))
    return kare


def c_yaris(sure):
    """Yarış pisti: Ay ile tırnak baş başa kıpırdıyor, salyangoz ikisini de sollayıp geçiyor."""
    from kutuphane import oda_havasi
    from ortak import gok_perde
    from okyanus import bulutlar
    oda_havasi("#EAF6FF", .68, "#FFFFFF", .001, .1)
    gok_perde("#8FD4F7", .95)
    gunes((-.5, .8, -.8), 2.5, "#FFF2D8", .05)
    alan_isigi((-1.5, -2.9, 2.3), (0, 0, .5), 46, 1.0, "#FFF4E2")
    y = Yapi()
    y.kutu((-9, -5, -.2), (9, 18, -.01), malzeme("pist_cimen", srgb("#83C04E"), .95, leke=.2, leke_olcek=2), .01)
    y.kutu((-9, -1.03, -.1), (9, 1.65, 0), malzeme("pist", srgb("#D2603A"), .9, leke=.12, leke_olcek=3), .01)
    for yy in (-1.0, -.12, .74, 1.62):
        y.kutu((-9, yy - .022, -.05), (9, yy + .022, .004), m_plastik("pist_cizgi", "#FFFFFF", .7, isima=.1), .0)
    y.nesne("pist", 0)
    bulutlar([(-2.4, 13, 4.8, .9), (2.6, 13, 5.6, 1.0)])
    y = Yapi()
    for i in range(20):                                          # bitiş çizgisi: dama
        for j in range(3):
            y.kutu((.62 + .08 * j, -1.0 + .131 * i, .001), (.70 + .08 * j, -.869 + .131 * i, .006), m_plastik("dama%d" % ((i + j) % 2), ("#FFFFFF", "#20222C")[(i + j) % 2], .6), .0)
    y.nesne("bitis", 0)
    a, e, s = Cisim("ay2", .32, goz=.225, kol_r=.080), ElK(.64), Salyangoz(.84)
    N = []
    for m, n_, r in ((a.ic, "1", .25), (None, "2", .1)):
        o = yazi3(n_, .13, m_plastik("no_kirmizi", "#E2203A", .5), .010, .002, kenar=m_plastik("no_kenar", "#FFFFFF", .5, isima=.2))
        N.append(o)
    N[0].parent, N[0].location = a.ic, (0, -.318, -.17)
    N[1].parent, N[1].location = e.ic, (0, -.118, -.330)
    toz = Ucusan(puf_mesh(("#F2D9C4", "#FFFFFF"), .030), 16, (0, 0, .03), (.10, .10, .16), (.6, 1.3), 1.6, 4)
    c = Kamera(35)

    def kare(t):
        w = math.sin(TAU * 3 * t)
        a.kok.location, a.kok.rotation_euler = (-.10 + .05 * t, 1.22, .37 + .02 * abs(w)), (0, .10 * w, .22)
        a.yuz.ayarla(1.1, (.6 if t < .42 else 1.0, -.4), .3 - .9 * gecis(t, .40, .5), .25 + .4 * gecis(t, .40, .5), .3 + .6 * gecis(t, .4, .5))
        a.eller((-1.1, -.5 - .3 * w, .1 + .3 * w), (1.1, -.5 + .3 * w, .1 - .3 * w), ps="yumruk", pg="yumruk")
        e.kok.location, e.kok.rotation_euler = (-.26 + .05 * t, -.50, .43 + .02 * abs(w)), (0, .08 * w, .22)
        e.ayarla(.10, acik=1.1, bak=(.6 if t < .42 else 1.0, -.4), gul=.3 - .9 * gecis(t, .40, .5), agiz=.25 + .4 * gecis(t, .4, .5), kas=.3 + .6 * gecis(t, .4, .5))
        x = -1.10 + 2.1 * t
        s.kok.location, s.kok.rotation_euler = (x, .30, .02 * abs(math.sin(26 * t))), (0, -.06 * abs(math.sin(26 * t)), 0)
        s.ayarla(t, acik=1.0)
        toz.m = np.array([x - .26, .30, .02])
        toz.ayarla(t)
        p = yumusat(t / sure)
        c.bak(np.array([.04 + .06 * p, -3.0 + .16 * p, 1.95]) + el_titremesi(t, .006), (.05, .2, .10))
    return kare


def c_son(sure):
    """Dünya tırnağını törpülerken Ay bavulunu alıp sıvışıyor; Dünya fark edince uzanıyor."""
    uzay("#7A84F0", .60, 40, (0, 0), 1.2)
    d, a, b = Cisim("dunya", .46, goz=.21), Cisim("ay2", .265, goz=.225, kol_r=.080), bavul(.30)
    isiklar((0, 0, 0), 1.15)
    y = Yapi()
    y.kutu((-.15, -.006, -.020), (.13, .006, .020), m_plastik("torpu", "#FFB0C8", .8, isima=.12), .006)
    y.boru(np.array([[-.13, 0, 0], [-.24, 0, 0]]), .020, m_plastik("torpu_sap", "#D8236A", .4, isima=.08), n=12)
    tp = y.nesne("torpu", 0)
    T = Ucusan([kivilcim_mesh(.007, "#FFFFFF", .8)], 14, (-.20, -.62, -.62), (.08, .03, .16), (.6, 1.2), 2.2, 4, 1, True, -1)
    un = yazi3("!", .34, m_plastik("unlem", "#FFD21E", .3, isima=.35), .05, .006, kenar=m_plastik("unlem_k", "#C81E3C", .5))
    c = Kamera(35)
    F = .66

    def kare(t):
        p = yumusat(t / sure)
        g = gecis(t, F, F + .12)
        w, s = math.sin(26 * t), math.sin(TAU * 1.6 * t)
        d.kok.location, d.kok.rotation_euler = (-.33, 0, -.30 + .05 * math.sin(math.pi * np.clip((t - F) / .22, 0, 1)) + .012 * s), (0, -.04 * (1 - g) + .15 * g, 0)
        d.yuz.ayarla((.62 * (1 - g) + 1.4 * g), (-.1 + .65 * g, -.8 + 1.1 * g), .9 - 1.7 * g, .10 + .65 * g, .3 + .7 * g, -.8 * g)
        d.eller((-.42 - .53 * g, -1.12 + .62 * g, -.48 - .07 * g + .02 * w * (1 - g)), (.40 + .98 * g, -1.10 + .65 * g, -.42 + 1.14 * g), (-.25 * (1 - g), -.1, -.1), (.25 * (1 - g), -.1, -.1), "acik", "yumruk" if g < .5 else "acik")
        bpy.context.view_layer.update()
        tp.location = tuple(np.array(yer(d.ic, (.12 * d.r + .03 * w, -1.28 * d.r, -.44 * d.r))) + [.9 * max(0, t - F), -.3 * max(0, t - F), .9 * max(0, t - F) - 3.5 * max(0, t - F) ** 2])
        tp.rotation_euler = (0, .10 + 9 * max(0, t - F), 0)
        T.ayarla(t, t < F)
        h = abs(math.sin(TAU * 2.6 * t)) * (t < F)
        a.kok.location, a.kok.rotation_euler = (.12 + .24 * min(1, t / F) + .04 * p, -.05 + .10 * (1 - min(1, t / F)), .28 + .035 * h + .02 * p), (0, .10 * math.sin(TAU * 2.6 * t) * (t < F) + .10 * g, .30 * (1 - g) - .12 * g)
        a.yuz.ayarla(1.05, (-.9, -.3) if (t % .5) < .25 or g > .5 else (.6, 0), .5 + .4 * g, .10 + .35 * g, .7)
        a.eller((-1.20, -.50, .55 + .50 * g + .06 * math.sin(15 * t) * g), (1.18, -.45, -.42), pg="yumruk")
        bpy.context.view_layer.update()
        b.location, b.rotation_euler = tuple(yer(a.ic, (1.24 * a.r, -.48 * a.r, -.64 * a.r))), (0, .10 * math.sin(7 * t), .15)
        q = zipla(t - F, .25) if t > F else 0
        un.location, un.scale = (-.62, -.10, .32), (max(1e-4, q),) * 3
        c.bak(np.array([.06 - .02 * p, -3.10 + .05 * p, .10]) + el_titremesi(t, .006), (.0, 0, .02))
    return kare


CEKIM = {k[2:]: v for k, v in list(globals().items()) if k.startswith("c_")}
if __name__ == "__main__":
    main(CEKIM)
