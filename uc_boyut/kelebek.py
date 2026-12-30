"""'Kelebekler ayaklarıyla tat alır' videosunun çekimleri: dondurmaya basan kelebek, acı biber, dev ayak ile dev dil, tat alıcıları, pilot iniş, aşçı kelebek, yumurta sepeti, bitki seçimi, yumurtadan çıkan aç tırtıl."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cekimler import main  # noqa: E402
from antik import alev_mesh, alevleri_oynat  # noqa: E402
from bocek import AliciK, Kelebek, Tirtil, YumurtaK, agiz_mesh, ayak_ciz, dikenli, dil_mesh, hamburger, kaktus, papatya_mesh, sepet, yaprak_ciz, yaprakli  # noqa: E402
from cilek import acik, stud  # noqa: E402
from emoji import kalp3  # noqa: E402
from karakter import _Yenilenen  # noqa: E402
from kovan import seker  # noqa: E402
from kutuphane import yumusat  # noqa: E402
from meyve import buyutec3, nes  # noqa: E402
from okyanus import kok  # noqa: E402
from ortak import Patlama, Ucusan, dusus, gecis, hale, kirp, kivilcim_mesh, konfeti_mesh, m_plastik, sekil3, yazi3, yer, zipla  # noqa: E402
from saturn import puf_mesh  # noqa: E402
from sahne import Kamera, alan_isigi, el_titremesi  # noqa: E402
from varlik import _ara, _dag, halka  # noqa: E402
from yapi import TAU, Yapi, malzeme, rot, srgb, tas  # noqa: E402

RENKLER = ("#FFD21E", "#FF5C8A", "#FFFFFF", "#5CE07C", "#5AA8F0")


# ---------------------------------------------------------------- ortak
def kalp_mesh(b=.08, renk="#FF2E5A"):
    o = kalp3(b, renk)
    me = o.data
    bpy.data.objects.remove(o)
    return me


def isaret3(dogru, b=.30):
    """Yeşil tik ya da kırmızı çarpı; ortası orijinde, yüzü -Y."""
    y = Yapi()
    if dogru:
        y.boru(np.array([[-.42, 0, .02], [-.12, 0, -.32], [.46, 0, .40]]) * b, .11 * b, m_plastik("tik_yesil", "#2FD05A", .35, isima=.35), n=14)
        for p in ((-.42, 0, .02), (-.12, 0, -.32), (.46, 0, .40)):
            y.kure(.11 * b, m_plastik("tik_yesil", "#2FD05A", .35, isima=.35), c=tuple(np.array(p) * b), nu=8, nv=14)
    else:
        for s in (1, -1):
            q = np.array([[-.36, 0, -.36 * s], [.36, 0, .36 * s]]) * b
            y.boru(q, .11 * b, m_plastik("carpi_kirmizi", "#F01E32", .35, isima=.35), n=14)
            for p in q:
                y.kure(.11 * b, m_plastik("carpi_kirmizi", "#F01E32", .35, isima=.35), c=tuple(p), nu=8, nv=14)
    return y.nesne("isaret", 60)


def cicek_sap(p, h, renk="#4FA83A"):
    y = Yapi()
    y.boru(_ara(np.array([[p[0] - .06, p[1], p[2] - h], [p[0] + .05, p[1], p[2] - .5 * h], p]), 8), .030, m_plastik("sap_yesil", renk, .6, isima=.05), n=11)
    return y.nesne("sap", 50)


def kart10(metin="10"):
    k, y = kok("kart"), Yapi()
    y.boru(np.array([[0, .01, -.34], [0, .01, -.10]]), .014, m_plastik("pan_sap", "#B07A44", .7), n=9)
    y.donel([(-.012, .185, .185), (.012, .185, .185), (.013, .001, .001)], m_plastik("puan_ak", "#FFFFFF", .5, isima=.18), n=44, M=rot("X", math.pi / 2))
    halka(y, .185, .185, 0, .016, m_plastik("puan_kenar", "#E2203A", .4, isima=.12), n=50, m=9, M=rot("X", math.pi / 2))
    y.nesne("kart", 40).parent = k
    o = yazi3(metin, .20, m_plastik("puan_yazi", "#E2203A", .45, isima=.12), .014, .002)
    o.parent, o.location = k, (0, -.024, 0)
    return k


# ---------------------------------------------------------------- 1. cümle
def c_kanca(sure):
    """Kelebek çıplak ayaklarıyla iki top dondurmanın üstünde: gözleri keyiften kapanıyor."""
    stud("#19A8D0", "#2AB8DE", 1.0)
    k = Kelebek(.185, "turuncu")
    k.kok.location = (0, -.05, .82)
    y = Yapi()
    y.donel([(.0, .16, .16), (.03, .17, .17), (.06, .05, .05), (.20, .05, .05), (.26, .20, .20), (.52, .44, .40), (.56, .46, .42), (.55, .42, .38), (.30, .18, .18)], malzeme("kup_cam", srgb("#BDEBFF"), .08, kat=1.0, isima=.18), n=50)
    y.nesne("kup", 60)
    T = []
    for s, r1, r2 in ((-1, "#FF7AA8", "#FF9CC0"), (1, "#8ADB7A", "#A6E89A")):
        y = Yapi()
        q, a = np.meshgrid(np.linspace(.0, math.pi, 40), np.linspace(0, TAU, 70, endpoint=False), indexing="ij")
        R = .235 * (1 + .018 * np.sin(9 * a + 5 * q) * np.sin(q) + .03 * np.exp(-((q - 1.9) / .22) ** 2) * (1 + .5 * np.sin(7 * a)))
        y.izgara(np.stack([R * np.sin(q) * np.cos(a), R * np.sin(q) * np.sin(a), .92 * R * np.cos(q)], -1), malzeme("don" + r1, srgb(r1), .55, kabart=(26, .5), isima=.12, leke=.06, leke_olcek=9))
        for i in range(16):
            b, f = .35 + .9 * ((i * .618) % 1), i * 2.4
            y.kure((.012, .012, .026), m_plastik("sus%d" % (i % 3), ("#FFD21E", "#FFFFFF", "#5AA8F0")[i % 3], .4, isima=.15), c=(.236 * math.sin(b) * math.cos(f), .236 * math.sin(b) * math.sin(f), .22 * math.cos(b)), nu=5, nv=7)
        T.append((y.nesne("top", 60), s))
    H = Ucusan([kalp_mesh(.055, "#FF2E5A"), kivilcim_mesh(.012, "#FFFFFF", 1.0), kalp_mesh(.045, "#FF7AA8")], 16, (0, -.10, .95), (.62, .15, .75), (.7, 1.3), .7, 5, .4)
    c = Kamera(35)

    def kare(t):
        f = [.5 + .5 * math.sin(TAU * 2.2 * t + a) for a in (0, math.pi)]
        for (o, s), q in zip(T, f):
            o.location, o.scale = (.205 * s, -.05, .60 - .02 * q), (1 + .05 * q, 1 + .05 * q, 1 - .12 * q)
        s = math.sin(TAU * 2.2 * t)
        g = .5 + .5 * math.sin(TAU * 1.1 * t - 1.2)
        k.ayarla(t, sag=(1.10, -.55, .75 + .12 * s), sol=(-1.10, -.55, .75 - .12 * s), kanat=.06, cirp=.30, hiz=3.2, egik=.06 * s, ayak=((-1.08, .0, .08 - .24 * f[0], .1), (1.08, .0, .08 - .24 * f[1], .1)), boy=1.98, acik=1.05 if t < .30 else .30 + .75 * (g > .75), bak=(0, -.6), gul=1.0, agiz=.35 + .30 * g, kas=.7)
        H.ayarla(t)
        p = yumusat(t / sure)
        c.bak(np.array([.05 - .10 * p, -3.05 + .20 * p, 1.24]) + el_titremesi(t, .006), (0, 0, 1.08))
    return kare


def c_aci(sure):
    """Bu kez acı biberin üstüne basıyor: ayakları alev alıyor, havaya sıçrıyor."""
    stud("#F2623C", "#FA7450", 1.0, zemin="#D8502C")
    k = Kelebek(.235, "turuncu")
    y, m = Yapi(), malzeme("biber", srgb("#E8182A"), .15, kat=.8, isima=.10)
    P = _ara(np.array([[-.62, -.12, .10], [-.30, -.10, .13], [.10, -.10, .13], [.42, -.14, .12], [.66, -.22, .20]]), 9)
    y.boru(P, _dag([.10, .125, .115, .075, .012], len(P)), m, n=26)
    y.boru(_ara(np.array([[-.62, -.12, .10], [-.74, -.12, .16], [-.80, -.12, .28]]), 5), .032, m_plastik("sap_yesil", "#4FA83A", .6, isima=.05), n=10)
    y.kure((.055, .115, .115), m_plastik("sap_yesil", "#4FA83A", .6, isima=.05), c=(-.62, -.12, .10), nu=10, nv=18)
    y.nesne("biber", 60)
    al = []
    for i, (x, b) in enumerate(((-.17, 1.0), (.0, .75), (.17, 1.0), (-.32, .55), (.32, .55))):
        o = nes("alev", alev_mesh(.50, .13), (x, -.16, .16))
        al.append((o, 1.7 * i, b))
    D = [Ucusan(puf_mesh(("#FFFFFF", "#F4F4F8"), .050), 10, (.0, .0, .0), (.04, .04, .30), (.6, 1.2), 1.8, 4 + i) for i in range(2)]
    I = Patlama([kivilcim_mesh(.014, "#FFC24A", 1.2), kivilcim_mesh(.012, "#FF6A2A", 1.2)], 40, (0, -.1, .25), (.8, 2.2), (0, -.2, 1), 1.2, 1.2, 1.6, sure=.8)
    c = Kamera(35)
    T = .16

    def kare(t):
        u = max(0, t - T)
        z = max(0, 2.35 * u - 3.4 * u * u) * (t > T)
        w = math.sin(TAU * 9 * t)
        k.kok.location = (0, 0, .24 + .42 * z)
        k.ayarla(t, sag=(1.05, -.45, 1.15 + .15 * w), sol=(-1.05, -.45, 1.15 - .15 * w), kanat=0, cirp=.55, hiz=9, egik=.04 * w, ayak=((-.42, -.25 + .20 * w, .16 + .1 * w, .3 * w), (.42, -.25 - .20 * w, .16 - .1 * w, -.3 * w)) if t > T else ((-.35, -.1, .08, 0), (.35, -.1, .08, 0)), acik=1.45 if t > T else 1.1, bak=(0, 0) if t > T else (0, -.8), gul=-.7 if t > T else .8, agiz=.85 if t > T else .2, kas=1.0)
        alevleri_oynat(al, t, gecis(t, T - .06, T + .06) * 1.15)
        for i, d in enumerate(D):
            d.m = np.array([(-.26, .26)[i], .0, 1.36 + .42 * z])
            d.ayarla(t, t > T + .06)
        I.ayarla(t - T)
        p = yumusat(t / sure)
        c.bak(np.array([.04 - .08 * p, -3.10 + .16 * p, .95]) + el_titremesi(t, .006 + .014 * (t > T)), (0, 0, .56))
    return kare


# ---------------------------------------------------------------- 2. cümle
def dev_ayak(R=.95, renk="#5A2E6E"):
    """Yukarıdan inen bacak ve kocaman çıplak ayak; taban z=0'da."""
    y = Yapi()
    y.boru(_ara(np.array([[0, .02, .20], [0, .06, .75], [.03, .10, 1.4], [0, .10, 2.6]]) * np.array([1, 1, 1]), 8), .115 * R, m_plastik("klb" + renk, renk, .55, isima=.06), n=22)
    halka(y, .135 * R, .135 * R, .26 * R, .040 * R, m_plastik("klb_yaka", "#FFF3E2", .8, isima=.14), n=36, m=9)
    ayak_ciz(y, R, M=tas(0, 0, .165 * R))
    return y.nesne("ayak", 60)


def c_ayak(sure):
    """Kocaman bir kelebek ayağı yaprağa basıyor, büyüteç üstüne kayıyor."""
    stud("#7ACB4A", "#8ADA5A", 1.0)
    y = yaprak_ciz(Yapi(), 2.6, .85, M=tas(-1.3, .0, .30) @ rot("X", .10))
    y.nesne("yaprak", 60)
    a = dev_ayak(1.05)
    b = buyutec3(.40)
    D = Patlama(puf_mesh(("#D8F5B0", "#FFFFFF"), .036), 26, (0, -.2, .62), (.8, 2.0), (0, -.3, .3), 1.4, .8, 2.2, sure=.5)
    c = Kamera(35)

    def kare(t):
        g = np.clip(t / .16, 0, 1)
        e = math.exp(-14 * max(0, t - .16)) * (t > .16)
        a.location, a.scale = (0, .0, .50 + 1.0 * (1 - g * g)), (1 + .10 * e, 1 + .10 * e, 1 - .14 * e)
        D.ayarla(t - .16)
        q = zipla(t - .22, .30) if t > .22 else 0
        b.location, b.rotation_euler = (1.35 - 1.33 * min(1.05, q), -.75, .70), (0, -.5 + .3 * q, 0)
        p = yumusat(t / sure)
        c.bak(np.array([.04 - .08 * p, -2.95 + .24 * p, 1.10]) + el_titremesi(t, .006 + .02 * e), (0, 0, .62))
    return kare


def c_dil(sure):
    """Bir yanda dev dil, öbür yanda kelebek ayağı: ikisi de tat alıyor."""
    stud("#7A4AD8", "#8A5CE6", 1.0)
    g, d = nes("agiz", agiz_mesh(.40)), nes("dil", dil_mesh(.40))
    a = dev_ayak(.78)
    e = yazi3("=", .85, m_plastik("esit", "#FFD21E", .3, isima=.35), .05, .006, kenar=m_plastik("esit_k", "#3A1A78", .5))
    L = Ucusan([seker(.045), kivilcim_mesh(.012, "#FFFFFF", 1.0)], 14, (-.40, -.52, .80), (.30, .10, .50), (.7, 1.2), .5, 6)
    y = Yapi()
    y.kure((.42, .34, .10), m_plastik("minder", "#FFB0D0", .7, isima=.12), c=(.42, -.1, .56), nu=12, nv=30)
    y.nesne("minder", 60)
    c = Kamera(35)

    def kare(t):
        s = math.sin(TAU * 1.85 * t)
        g.location, g.scale = (-.40, 0, 1.12), (1 + .03 * s, 1, 1 - .03 * s)
        d.location, d.scale, d.rotation_euler = (-.40, -.02, 1.07), (1 - .02 * s, 1, 1.0 + .06 * s), (0, .07 * math.sin(TAU * 1.85 * t + 1), 0)
        q = max(0, s)
        a.location, a.rotation_euler, a.scale = (.42, -.02, .64 + .10 * q), (.06 * s, .03 * s, 0), (1, 1, 1 - .06 * max(0, -s))
        z = zipla(t - .30, .32) if t > .30 else 0
        e.location, e.scale = (.06, -.30, .98), (max(1e-4, z),) * 3
        L.ayarla(t)
        p = yumusat(t / sure)
        c.bak(np.array([.05 - .10 * p, -3.05 + .20 * p, 1.10]) + el_titremesi(t, .006), (.0, 0, .90))
    return kare


def c_alici(sure):
    """Ayağın tabanındaki tat alıcıları: çanaklarına şeker düşünce ışıldayıp seviniyorlar."""
    stud("#2A9AD8", "#3CAAE6", 1.0)
    y = Yapi()
    y.kure((3.0, 1.6, .42), malzeme("ten_zemin", srgb("#FFB489"), .6, isima=.08, leke=.10, leke_olcek=3), c=(0, .35, .12), nu=24, nv=60)
    q = np.random.default_rng(5)
    for i in range(34):                     # kıllar yalnız arkada: öne düşen yüzleri böler
        x, yy = q.uniform(-1.3, 1.3), q.uniform(.35, 1.4)
        z = .12 + .42 * math.sqrt(max(0, 1 - (x / 3) ** 2 - ((yy - .35) / 1.6) ** 2))
        y.boru(_ara(np.array([[x, yy, z - .03], [x + .02, yy, z + .12], [x + .06, yy, z + .24]]), 4), _dag([.020, .014, .004], 9), m_plastik("ten_kil", "#7A3E6E", .6, isima=.06), n=7)
    y.nesne("zemin", 60)
    A = []
    for i, (x, r, k1, k2, T) in enumerate(((-.45, .165, "#B06AF0", "#FFD23C", .22), (.0, .185, "#FF6AA8", "#8AF0FF", .62), (.46, .165, "#3FC8B0", "#FFD23C", 1.04))):
        o = AliciK(r, k1, k2)
        z = .12 + .42 * math.sqrt(max(0, 1 - (x / 3) ** 2 - ((-.10 - .35) / 1.6) ** 2))
        o.kok.location = (x, -.10, z - .05)
        A.append((o, x, z - .05, T, nes("seker", seker(.085)), Patlama([kivilcim_mesh(.012, "#FFF6B0", 1.2), kivilcim_mesh(.010, "#FFFFFF", 1.2)], 16, (x, -.12, z + 3.1 * r), (.5, 1.3), (0, 0, 1), 1.2, 1.4, 1.6, tohum=i + 2, sure=.6)))
    c = Kamera(35)

    def kare(t):
        for i, (o, x, z, T, sk, I) in enumerate(A):
            r = o.r
            tep = z + 2.95 * r
            u = t - T
            sk.location = (x, -.10, tep + .02 + max(0, -u) ** 1.6 * 4.2 if u < 0 else tep - .05 * min(1, u / .1))
            sk.rotation_euler = (3 * u + i, 2 * u, .4)
            sk.hide_render = bool(u < -.46)
            e = math.exp(-10 * u) if u > 0 else 0
            s = math.sin(TAU * 2.4 * t + i)
            g = gecis(u, 0, .10)
            o.kok.location.z = z
            o.ayarla(t, parla=g * (1 + .06 * math.sin(14 * t)), sag=(1.35, -.4, 1.5 + 1.2 * g + .25 * s * g), sol=(-1.35, -.4, 1.5 + 1.2 * g - .25 * s * g), egik=.10 * s * g, ez=.30 * e, acik=1.1 if g < .5 else 1.15 * kirp(t, .3 * i), bak=(0, 1.0 * (1 - g)), gul=.4 + .6 * g, agiz=.12 + .55 * g, kas=.4 + .5 * g)
            I.ayarla(u)
        p = yumusat(t / sure)
        c.bak(np.array([.10 - .20 * p, -2.72 + .20 * p, 1.02]) + el_titremesi(t, .006), (0, 0, .76))
    return kare


# ---------------------------------------------------------------- 3. cümle
def c_secim(sure):
    """Kelebek papatya ile yaprak arasında havada asılı: hangisi?"""
    acik("#7CCBF5")
    k = Kelebek(.185, "turuncu")
    o = nes("papatya", papatya_mesh(.40), (-.48, .20, .72))
    o.rotation_euler = (.85, 0, 0)
    cicek_sap((-.48, .24, .70), .80)
    y = Yapi()
    y.boru(_ara(np.array([[.46, .3, -.1], [.40, .3, .35], [.42, .26, .62]]), 8), .028, m_plastik("sap_yesil", "#4FA83A", .6, isima=.05), n=10)
    y.nesne("sap2", 50)
    q = yaprak_ciz(Yapi(), .78, .27, M=tas(.14, .16, .62) @ rot("X", .95)).nesne("yaprak", 60)
    S = [yazi3("?", .22, m_plastik("soru_s", "#FFD21E", .3, isima=.25), .03, .004, kenar=m_plastik("soru_sk", "#0E3A80", .5)) for _ in range(2)]
    c = Kamera(35)

    def kare(t):
        s = math.sin(TAU * 1.7 * t)
        yon = -1 if t < .52 else 1
        g = -1 + 2 * gecis(t, .46, .60)
        k.kok.location = (.10 * g, -.05, .90 + .05 * s)
        k.ayarla(t, sag=((1.20, -.45, -.05) if g > 0 else (.40, -.95, .48)), sol=((-1.20, -.45, -.05) if g < 0 else (-.40, -.95, .48)), ps="isaret" if g > 0 else "acik", pg="isaret" if g < 0 else "acik", kanat=.02, cirp=.55, hiz=7, egik=.12 * g, ayak=((-.30, .05, .30 + .05 * s, .4), (.30, .05, .30 - .05 * s, .4)), acik=1.15, bak=(.9 * yon, -.45), gul=.5, agiz=.22 + .15 * abs(s), kas=.7)
        o.rotation_euler = (.85, .05 * s, 0)
        q.rotation_euler = (0, .04 * s, 0)
        for i, w in enumerate(S):
            u = zipla(t - .10 - .46 * i, .3) if t > .10 + .46 * i else 0
            w.location, w.scale, w.rotation_euler = ((-.56, .58)[i], .1, 1.36 + .02 * s), (max(1e-4, u),) * 3, (0, .2 * math.sin(5 * t + i), 0)
        p = yumusat(t / sure)
        c.bak(np.array([.06 - .12 * p, -3.05 + .16 * p, 1.12]) + el_titremesi(t, .006), (0, 0, .92))
    return kare


def c_inis(sure):
    """Pilot gözlüklü kelebek uçak gibi süzülüp papatyanın göbeğine iniyor."""
    acik("#7CCBF5")
    R = .74
    o = nes("papatya", papatya_mesh(R), (0, .10, .50))
    cicek_sap((0, .12, .50), .8)
    k = Kelebek(.19, "turuncu", ("gozluk",))
    D = Patlama([kivilcim_mesh(.016, "#FFC21E", .8), kivilcim_mesh(.012, "#FFE98A", .8)], 60, (0, -.02, .74), (.6, 1.8), (0, -.2, .8), 1.4, 1.2, 1.8, sure=.7)
    B = Ucusan(puf_mesh(("#FFFFFF",), .030), 20, (0, 0, 0), (.05, .05, .05), (.6, 1.1), .6, 5)
    c = Kamera(35)
    T = .62

    def kare(t):
        g = np.clip(t / T, 0, 1)
        u = max(0, t - T)
        e = math.exp(-9 * u) * (t > T)
        P = np.array([-1.05 * (1 - g) ** 1.3, .05, .62 + .62 * (1 - g) ** 1.6 + .05 * math.sin(math.pi * g)])
        k.kok.location = tuple(P)
        w = math.sin(30 * t) * (1 - g)
        k.ayarla(t, sag=(1.30, -.20, .30 + .06 * w) if g < 1 else (1.10, -.5, 1.10), sol=(-1.30, -.20, .30 - .06 * w) if g < 1 else (-1.0, -.7, -.1), ps="acik", pg="acik" if g < 1 else "yumruk", kanat=.05, cirp=.10 + .25 * (g >= 1), hiz=4, egik=.38 * (1 - g) + .03 * w, ez=.55 * e, ayak=((-.36, -.55 * (1 - g) - .1, .16 + .25 * (1 - g), -.6 * (1 - g)), (.36, -.55 * (1 - g) - .1, .16 + .25 * (1 - g), -.6 * (1 - g))), acik=1.1, bak=(.6 * (1 - g), -.7 * (1 - g)), gul=.9, agiz=.25 + .4 * (g >= 1), kas=.2 if g < 1 else .8)
        o.rotation_euler, o.scale = (.34 + .05 * e * math.cos(24 * u), 0, 0), (1, 1, 1)
        o.location.z = .50 - .05 * e
        D.ayarla(t - T)
        B.m = P + [-.30, .10, .30]
        B.ayarla(t, g < 1)
        p = yumusat(t / sure)
        c.bak(np.array([.05 - .10 * p, -3.10 + .22 * p, 1.32]) + el_titremesi(t, .006 + .012 * e), (0, 0, .92))
    return kare


def c_once(sure):
    """Yakından: kelebeğin çıplak ayakları papatyanın üstünde tıp tıp geziniyor, her basışta halka parlıyor."""
    stud("#F7A8C8", "#FBB8D4", 1.0)
    R = 1.35
    o = nes("papatya", papatya_mesh(R, n=18), (0, .35, .30))
    o.rotation_euler = (.30, 0, 0)
    k = Kelebek(.46, "turuncu")
    H = [hale(.34, "#FFF6B0", 1.0, 1.5) for _ in range(2)]
    N = [Patlama([kivilcim_mesh(.016, "#FFE98A", 1.0), kivilcim_mesh(.013, "#FFFFFF", 1.0)], 16, (s * .18, -.42, .62), (.5, 1.3), (0, -.3, .8), 1.2, 1.0, 1.8, tohum=i + 3, sure=.5) for i, s in enumerate((-1, 1))]
    c = Kamera(35)
    F = 2.35

    def kare(t):
        a = [math.sin(TAU * F * t + q) for q in (0, math.pi)]
        A = []
        for i, s in enumerate((-1, 1)):
            h = max(0, a[i])
            A.append((s * .40, -.55 - .10 * h, .16 + .42 * h, -.55 * h))
            u = ((t * F + (.0 if i == 0 else .5)) - .5) % 1.0
            H[i].location, H[i].scale = (s * .184, -.30, .56), (max(1e-4, (1 - u) * (u < .6) * (.6 + 1.4 * u)),) * 3
            N[i].ayarla(u / F if t > (.5 - .5 * i) / F else -1)
        k.kok.location = (0, 0, .50)
        k.ayarla(t, sag=(1.1, -.4, .4), sol=(-1.1, -.4, .4), kanat=.1, cirp=.2, hiz=3, ayak=tuple(A), bak=(0, -1), gul=1.0)
        p = yumusat(t / sure)
        c.bak(np.array([.06 - .12 * p, -2.35 + .18 * p, .98]) + el_titremesi(t, .005), (0, 0, .66))
    return kare


def c_tadina(sure):
    """Aşçı şapkalı kelebek ayağını yaprağa daldırıp düşünüyor, sonra 10 puan veriyor."""
    stud("#F7B52A", "#FFC544", 1.0, zemin="#E89A1A")
    y = Yapi()
    y.donel([(.0, .52, .52), (.50, .50, .50), (.52, .60, .60), (.56, .60, .60), (.56, .001, .001)], m_plastik("masa_ort", "#FFFFFF", .7, isima=.10), n=60)
    y.donel([(.565, .001, .001), (.565, .40, .40), (.60, .48, .48), (.605, .47, .47), (.58, .38, .38)], m_plastik("tabak", "#E8F4FF", .2, isima=.14), n=60)
    y.nesne("masa", 60)
    yaprak_ciz(Yapi(), .74, .22, M=tas(-.37, -.18, .62)).nesne("yaprak", 60)
    k = Kelebek(.205, "mavi", ("sef", "onluk"))
    k.kok.location = (0, .05, .66)
    ka = kart10()
    K = Patlama(konfeti_mesh(RENKLER, .022), 70, (0, .6, 1.5), (1.2, 2.6), (0, 0, 1), 1.2, 2.0, 1.5, sure=1.0)
    c = Kamera(35)
    T = .72

    def kare(t):
        g = gecis(t, T, T + .12)
        w = math.sin(TAU * 3.0 * t)
        z = zipla(t - T, .32) if t > T else 0
        s = math.sin(TAU * 2.2 * t)
        d = max(0, w) * (1 - g)
        k.ayarla(t, sag=(1.05 + .35 * g, -.60, -.10 + .85 * g + .05 * s * g), sol=(-.42, -1.02, .55) if g < .5 else (-1.10, -.45, .9 + .15 * s), ps="yumruk" if g > .5 else "acik", pg="isaret" if g < .5 else "acik", kanat=.10, cirp=.22, hiz=2.6, egik=.05 * (1 - g) + .05 * s * g, z=.03 * abs(s) * g, ayak=((-.36, -.10, .16, 0), (.42, -.60, .20 + .40 * d, -.5 * d)), acik=(.45 if t < .45 else 1.1) if g < .5 else 1.15, bak=(.5, .9) if g < .5 else (0, 0), gul=.4 + .6 * g, agiz=.10 + .55 * g, kas=.3 + .6 * g)
        bpy.context.view_layer.update()
        ka.location, ka.scale, ka.rotation_euler = tuple(np.array(yer(k.ic, (1.42 * k.r, -.70 * k.r, .78 * k.r))) + [.0, -.02, .28]), (max(1e-4, z),) * 3, (0, .10 * s, 0)
        K.ayarla(t - T - .04)
        p = yumusat(t / sure)
        c.bak(np.array([.05 - .10 * p, -3.12 + .26 * p, 1.30]) + el_titremesi(t, .006), (.02, 0, 1.02))
    return kare


# ---------------------------------------------------------------- 4. cümle
def c_disi(sure):
    """Fiyonklu dişi kelebek elinde sepetle poz veriyor."""
    stud("#F2559A", "#FA6CAC", 1.0)
    k, s_ = Kelebek(.255, "pembe", ("fiyonk",), True), sepet(.36)
    Y = [YumurtaK(.062, r) for r in ("#FFF0B0", "#E8FFD0")]
    H = Ucusan([kalp_mesh(.060, "#FFFFFF"), kalp_mesh(.050, "#FFD0E4")], 14, (0, .9, 1.0), (1.6, .3, 1.6), (.7, 1.4), .35, 5, .3)
    c = Kamera(35)

    def kare(t):
        s = math.sin(TAU * 1.9 * t)
        g = gecis(t, .0, .22)
        k.kok.location = (-.06, 0, .32)
        k.ayarla(t, sag=(1.12, -.70, -.15), sol=(-1.10, -.45, .95 + .22 * math.sin(16 * t)), ps="yumruk", kanat=.02 + .8 * (1 - g), cirp=.20, hiz=3, egik=.06 * s, don=.0, acik=1.1 * (.05 if .34 < t < .44 else 1), bak=(0, 0), gul=1.0, agiz=.35, kas=.6)
        bpy.context.view_layer.update()
        q = np.array(yer(k.ic, (1.14 * k.r, -.84 * k.r, -.20 * k.r)))
        s_.location, s_.rotation_euler = tuple(q - [0, 0, .33]), (0, .06 * math.sin(7 * t), 0)
        for i, o in enumerate(Y):
            o.kok.location, o.kok.rotation_euler = tuple(q + [(-.055, .055)[i], -.03, -.30]), (0, (-.15, .15)[i], 0)
            o.ayarla(t, agiz=.2)
        H.ayarla(t)
        p = yumusat(t / sure)
        c.bak(np.array([.04 - .08 * p, -3.10 + .22 * p, 1.02]) + el_titremesi(t, .005), (0, 0, .74))
    return kare


def c_yumurta(sure):
    """Sepetteki yüzlü yumurtalar birer birer kafalarını çıkarıyor."""
    stud("#38B8A0", "#4AC8B0", 1.0)
    s_ = sepet(1.15)
    s_.location = (0, 0, .82)
    y = Yapi()
    for i in range(60):                                          # saman yatağı
        a, q = i * 2.4, .36 * math.sqrt((i + .5) / 60)
        y.boru(np.array([[q * math.cos(a), .8 * q * math.sin(a), .76], [q * math.cos(a) + .10 * math.cos(3 * a), .8 * q * math.sin(a) + .05, .82 + .03 * math.sin(5 * a)]]), .008, m_plastik("saman_y", "#F0C95A", .8, isima=.08), n=5)
    y.nesne("saman", 60)
    L = [(YumurtaK(.150, r), x, yy, T) for r, x, yy, T in (("#FFF0B0", -.27, -.14, .06), ("#FFD0E0", .27, -.14, .22), ("#E0FFD0", 0, -.20, .38), ("#D0EEFF", -.14, .14, .54), ("#FFE0C0", .15, .14, .62))]
    I = [Patlama(puf_mesh(("#FFF3C0", "#FFFFFF"), .022), 9, (x, yy - .05, .90), (.4, 1.0), (0, 0, 1), 1.2, 1.4, 2, tohum=i + 2, sure=.4) for i, (_, x, yy, _) in enumerate(L)]
    c = Kamera(35)

    def kare(t):
        for i, ((o, x, yy, T), q) in enumerate(zip(L, I)):
            z = zipla(t - T, .34) if t > T else 0
            s = math.sin(TAU * 2.0 * t + 1.3 * i)
            o.kok.location, o.kok.rotation_euler = (x, yy, .66 + (.27 + .10 * (yy > 0)) * min(1.15, z) + .010 * s), (0, .10 * s + (-.12 if x < -.2 else .12 if x > .2 else 0), 0)
            o.ayarla(t, acik=1.15 * kirp(t, .2 * i), bak=(.4 * s, .1), gul=1.0, agiz=.25 + .3 * abs(s), kas=.6)
            q.ayarla(t - T)
        s_.rotation_euler = (0, .02 * math.sin(9 * t), 0)
        p = yumusat(t / sure)
        c.bak(np.array([.05 - .10 * p, -2.20 + .16 * p, 1.30]) + el_titremesi(t, .006), (0, 0, .90))
    return kare


def c_bitki(sure):
    """Kelebek üç saksıyı ayağıyla yokluyor: kaktüs olmaz, devedikeni olmaz, yapraklı olur!"""
    stud("#5AA0F2", "#6CB0FA", 1.0)
    y = Yapi()
    y.kutu((-2.0, -.30, .10), (3.6, .40, .30), m_plastik("raf", "#F4F6FA", .5, isima=.08), .02)
    y.nesne("raf", 30)
    X = (0, 1.05, 2.10)
    for f, x in zip((kaktus, dikenli, yaprakli), X):
        o = f(.20)
        o.location, o.scale = (x, .02, .30), (.86,) * 3
    IS = [isaret3(False, .34), isaret3(False, .34), isaret3(True, .42)]
    k = Kelebek(.155, "pembe", ("fiyonk",), True)
    U = (1.00, .92, .80)
    T = (.20, .82, 1.42)
    K = Patlama(konfeti_mesh(RENKLER, .022) + [kalp_mesh(.05, "#FF2E5A")], 80, (X[2], .3, 1.2), (1.2, 2.6), (0, 0, 1), 1.2, 2.0, 1.5, sure=.9)
    D = [Patlama([kivilcim_mesh(.012, "#FFFFFF", 1.1)], 14, (X[i], -.12, U[i] + .02), (.5, 1.2), (0, -.3, .6), 1.2, .8, 1.8, tohum=i + 2, sure=.4) for i in range(3)]
    c = Kamera(35)

    def konum(t):
        A = [(-.05, (X[0] - .5, U[0] + .30)), (T[0], (X[0], U[0])), (T[0] + .26, (X[0], U[0] + .10)), (T[1] - .10, (X[1] - .12, U[1] + .26)), (T[1], (X[1], U[1])), (T[1] + .26, (X[1], U[1] + .10)), (T[2] - .10, (X[2] - .12, U[2] + .28)), (T[2], (X[2], U[2])), (9, (X[2], U[2]))]
        for (a, p), (b, q) in zip(A[:-1], A[1:]):
            if a <= t <= b:
                g = yumusat((t - a) / (b - a))
                return np.array(p) * (1 - g) + np.array(q) * g
        return np.array(A[-1][1])

    def kare(t):
        P = konum(t)
        i = 0 if t < T[0] + .26 else 1 if t < T[1] + .26 else 2
        u = t - T[i]
        iyi = i == 2 and u > .06
        kotu = i < 2 and 0 < u < .26
        w, s = math.sin(TAU * 11 * t), math.sin(TAU * 2.3 * t)
        e = math.exp(-12 * u) if u > 0 else 0
        k.kok.location = (P[0], -.02, P[1])
        k.ayarla(t, sag=(1.05, -.5, 1.05 + .2 * s) if iyi else (1.15, -.4, .8 + .2 * w * kotu), sol=(-1.05, -.5, 1.05 - .2 * s) if iyi else (-1.15, -.4, .8 - .2 * w * kotu), kanat=.04, cirp=.50 if not iyi else .28, hiz=7 if not iyi else 3, egik=.05 * w * kotu + .06 * s * iyi, ez=.25 * e, ayak=((-.30, -.05, .30, .3), (.22, -.25, .02 if u > -.08 and u < .1 else .25, -.2)) if not iyi else ((-.34, -.1, .16, 0), (.34, -.1, .16, 0)), acik=1.35 if kotu else 1.1, bak=(.7 if u > .26 else 0, -.8 if u < 0 else 0), gul=1.0 if iyi else -.8 if kotu else .5, agiz=.55 if iyi else .7 if kotu else .15, kas=.9)
        for j, o in enumerate(IS):
            q = t - T[j] - .04
            z = zipla(q, .28) if q > 0 else 0
            o.location, o.scale = (X[j], -.46, .47), (max(1e-4, z),) * 3
        for j, d in enumerate(D):
            d.ayarla(t - T[j])
        K.ayarla(t - T[2] - .06)
        cx = np.interp(t, [0, T[0] + .24, T[1] - .02, T[1] + .24, T[2] - .02, sure], [X[0], X[0] + .02, X[1], X[1] + .02, X[2], X[2]])
        p = yumusat(t / sure)
        c.bak(np.array([cx + .03 - .06 * p, -3.05 + .22 * p, 1.12]) + el_titremesi(t, .006), (cx, 0, .73))
    return kare


# ---------------------------------------------------------------- 5. cümle
def c_cikis(sure):
    """Yumurta sallanıyor, çatlıyor; tırtıl bebek kabuğu şapka gibi takıp çıkıyor."""
    acik("#A6E0FA")
    yaprak_ciz(Yapi(), 2.4, .80, M=tas(-1.2, .0, .22)).nesne("yaprak", 60)
    o = YumurtaK(.36, "#FFF0B0", kirik=True)
    o.yuz.ayarla(acik=1.0)
    z0 = .46 + .33
    b = Tirtil(.155)
    I = Patlama([nes_ for nes_ in puf_mesh(("#FFF0B0", "#FFFFFF"), .026)], 34, (0, -.1, z0 + .14), (.9, 2.2), (0, -.2, .8), 1.3, 1.6, 1.8, sure=.7)
    c = Kamera(35)
    T = .56

    def kare(t):
        g = zipla(t - T, .36) if t > T else 0
        r = gecis(t, .08, .16) * (1 - gecis(t, T, T + .1))
        o.kok.location, o.kok.rotation_euler = (.012 * math.sin(60 * t) * r, 0, z0), (0, .13 * math.sin(34 * t) * r, 0)
        o.ayarla(t, acik=1.2 if t < T else .9, bak=(0, .9 if t < T else 0), gul=.2 + .8 * (t > T), agiz=.25 + .3 * r, kas=.9)
        h = .36 * (.25 + .82 * min(1.1, g))
        s = math.sin(TAU * 2.1 * t)
        yol = [(0, .02, z0 - .10), (0, .02, z0 + .02 + .30 * h), (.01 * s, .0, z0 + .10 + .75 * h + .02 * s * (t > T + .2))]
        b.ayarla(t, yol + [(0.02 * s, -.02, z0 + .22 + 1.10 * h)], bacakli=False, sis=.92, egik=.10 * s * (t > T), eller=(((-1.5, -.6, .9 + .3 * s), "acik"), ((1.5, -.6, .9 - .3 * s), "acik")) if t > T + .1 else (((-.7, -.6, .1), "acik"), ((.7, -.6, .1), "acik")), acik=1.2, gul=1.0, agiz=.55, kas=.8)
        b.kok.hide_render = False
        for q in b.kok.children_recursive:
            q.hide_render = bool(t < T - .02)
        if t < T:
            o.ust.location, o.ust.rotation_euler = (0, 0, 0), (0, 0, 0)
        else:
            o.ust.location, o.ust.rotation_euler = (.03 * s, .0, (z0 + .22 + 1.10 * h) - z0 + .05), (0, .16 + .10 * s, 0)
        I.ayarla(t - T)
        p = yumusat(t / sure)
        c.bak(np.array([.05 - .10 * p, -3.0 + .20 * p, 1.22]) + el_titremesi(t, .006 + .014 * math.exp(-10 * max(0, t - T)) * (t > T)), (0, 0, .93))
    return kare


def c_ac(sure):
    """Aç tırtıl sofrada: elinde çatal bıçak, masaya vuruyor."""
    stud("#8E5AE0", "#9C6AEE", 1.0)
    y = Yapi()
    y.kutu((-1.6, -.62, .40), (1.6, .10, .52), m_plastik("sofra", "#D8232F", .6, isima=.06), .03)
    for i in range(12):                                          # kareli örtü
        for j in range(3):
            if (i + j) % 2:
                y.kutu((-1.56 + .26 * i, -.60 + .23 * j, .52), (-1.30 + .26 * i, -.37 + .23 * j, .5235), m_plastik("sofra_ak", "#FFFFFF", .6, isima=.12), 0)
        y.kutu((-1.56 + .26 * i, -.6215, .41), (-1.43 + .26 * i, -.6195, .51), m_plastik("sofra_ak", "#FFFFFF", .6, isima=.12), 0)
    y.donel([(.53, .001, .001), (.53, .20, .20), (.565, .27, .27), (.57, .26, .26), (.545, .19, .19)], m_plastik("tabak", "#E8F4FF", .2, isima=.14), n=60, M=tas(0, -.32, 0))
    y.nesne("sofra", 30)
    b = Tirtil(.215)
    mt = m_plastik("catal", "#D5DAE4", .22, isima=.10)
    y = Yapi()
    y.boru(np.array([[0, 0, -.10], [0, 0, .16]]), .012, mt, n=9)
    y.kutu((-.042, -.007, .14), (.042, .007, .18), mt, .006)
    for x in (-.035, 0, .035):
        y.boru(np.array([[x, 0, .16], [x, 0, .30]]), .0075, mt, n=7)
    ct = y.nesne("catal", 50)
    y = Yapi()
    y.boru(np.array([[0, 0, -.10], [0, 0, .10]]), .015, m_plastik("bicak_sap", "#3A2A4A", .5), n=9)
    y.kutu((-.022, -.005, .10), (.026, .005, .32), mt, .008)
    bc = y.nesne("bicak", 50)
    y = Yapi()                                                    # boyun peçetesi
    u, v = np.meshgrid(np.linspace(-1, 1, 15), np.linspace(0, 1, 13), indexing="ij")
    y.izgara(np.stack([.19 * u * (1 - .55 * v), -.245 - .02 * np.cos(2 * u), .10 - .26 * v - .04 * u ** 2], -1), m_plastik("pecete", "#FFFFFF", .7, isima=.16))
    pc = y.nesne("pecete", 60)
    G = [yazi3("GUR", .11, m_plastik("gur", "#FFD21E", .3, isima=.3), .016, .002, kenar=m_plastik("gur_k", "#3A1A78", .5)) for _ in range(2)]
    c = Kamera(35)

    def kare(t):
        f = TAU * 2.9 * t
        h = abs(math.sin(f))
        s = math.sin(f * .5)
        z = .03 * h
        yol = [(0, .16, .40), (0, .14, .62 + z), (0, .10, .82 + z), (.02 * s, .04, 1.14 + 1.3 * z)]
        b.ayarla(t, yol, bacakli=False, egik=.08 * s, eller=(((-1.35, -1.0, .10 + .95 * h), "yumruk"), ((1.35, -1.0, .10 + .95 * h), "yumruk")), acik=1.25, bak=(.3 * math.sin(3 * t), -.4), gul=.7, agiz=.55 + .30 * h, kas=.5)
        q = np.array(yol[2])
        for o, x in ((ct, -1.35), (bc, 1.35)):
            o.location, o.rotation_euler = tuple(q + np.array([x, -1.12, .10 + .95 * h]) * b.r + [0, -.02, .03]), (0, .10 * np.sign(x), 0)
        pc.location = tuple(q + [0, .02, .02])
        for i, o in enumerate(G):
            u = (t * 1.5 + .5 * i) % 1.0
            o.location, o.scale, o.rotation_euler = ((-.58, .58)[i] + .03 * math.sin(20 * t), .0, .92 + .28 * u), (max(1e-4, math.sin(math.pi * u)),) * 3, (0, (-.25, .25)[i], 0)
        p = yumusat(t / sure)
        c.bak(np.array([.05 - .10 * p, -3.0 + .28 * p, 1.20]) + el_titremesi(t, .006 + .006 * (1 - h)), (0, 0, .82))
    return kare


def c_secer(sure):
    """Hamburgeri burun kıvırıp itiyor; kendi yaprağını görünce gözleri parlıyor."""
    stud("#2FA8D8", "#42B6E4", 1.0)
    y = Yapi()
    y.kutu((-2.2, -.70, .36), (2.2, .20, .48), m_plastik("tezgah", "#FFFFFF", .5, isima=.10), .02)
    y.nesne("tezgah", 30)
    b, h = Tirtil(.195), hamburger(.20)
    tb = Yapi()
    tb.donel([(.0, .001, .001), (.0, .20, .20), (.035, .28, .28), (.04, .27, .27), (.015, .19, .19)], m_plastik("tabak", "#E8F4FF", .2, isima=.14), n=60)
    tb = tb.nesne("tabak", 60)
    yp = yaprak_ciz(Yapi(), .74, .22, M=tas(-.37, 0, .02) @ rot("X", .30)).nesne("yaprak", 60)
    H = [nes("kalp", kalp_mesh(.10, r)) for r in ("#FF2E5A", "#FF7AA8", "#FF2E5A")]
    ca = isaret3(False, .30)
    c = Kamera(35)
    T = .46

    def kare(t):
        g0, g1 = zipla(t, .22), gecis(t, T, T + .20)
        x = -1.2 + 1.2 * min(1.04, g0)
        h.location, h.rotation_euler = (x - 1.9 * g1, -.38, .48 + .30 * math.sin(math.pi * g1)), (0, -2.2 * g1, 0)
        g2 = zipla(t - T - .06, .30) if t > T + .06 else 0
        xx = 1.5 - 1.5 * min(1.05, g2)
        yp.location = (xx, -.42, .52)
        tb.location = (xx, -.40, .48)
        n = t > T + .20
        s = math.sin(TAU * 2.4 * t)
        yol = [(0, .16, .42), (0, .14, .62), (0, .10, .80), (.0 + .02 * s * n, .03, 1.10 + .02 * abs(s) * n)]
        w = .22 * math.sin(28 * t) * (.12 < t < T + .05)
        b.ayarla(t, yol, bacakli=False, don=w, egik=.08 * s * n, eller=(((-1.45, -1.0, .2 - .4 * math.sin(math.pi * min(1, max(0, (t - T + .1) / .25)))), "acik"), ((1.2, -.7, .3), "acik")) if not n else (((-.62, -1.05, .75), "yumruk"), ((.62, -1.05, .75), "yumruk")), acik=.55 if not n else 1.35, bak=(0, -.7) if not n else (0, -.45), gul=-.9 if not n else 1.0, agiz=.15 if not n else .6, kas=-.5 if not n else .9)
        z = zipla(t - .16, .2) * (1 - gecis(t, T, T + .08)) if t > .16 else 0
        ca.location, ca.scale = (.24, -.66, .80), (max(1e-4, z),) * 3
        for i, o in enumerate(H):
            u = ((t - T - .22 - .10 * i) * 1.3) % 1.0 if t > T + .22 + .10 * i else 0
            o.location, o.scale = ((-.42, .44, .0)[i] + .04 * math.sin(8 * u), .05, 1.15 + .35 * u + (.12 if i == 2 else 0)), (max(1e-4, math.sin(math.pi * u) * 1.2),) * 3
        p = yumusat(t / sure)
        c.bak(np.array([.05 - .10 * p, -2.90 + .24 * p, 1.12]) + el_titremesi(t, .006), (0, 0, .72))
    return kare


def c_kirt(sure):
    """Tırtıl yaprağı kıtır kıtır kemiriyor; annesi arkada gururla kanat çırpıyor."""
    acik("#A6E0FA")
    y = Yapi()
    y.boru(_ara(np.array([[-1.4, .1, .52], [-.6, .05, .58], [.3, .05, .54], [1.4, .1, .60]]), 8), .040, m_plastik("dal", "#8A5A34", .8, isima=.04), n=12)
    y.nesne("dal", 60)
    yp = _Yenilenen("yaprak")
    b = Tirtil(.145)
    a = Kelebek(.135, "pembe", ("fiyonk",), True)
    KR = Ucusan([puf_mesh(("#7ED03C",), .016)[0], puf_mesh(("#5FBF3C",), .013)[0]], 26, (0, 0, 0), (.10, .06, .10), (.7, 1.3), 1.6, 4, 2, True, -1)
    c = Kamera(35)
    B = [(.86 - .072 * i, -1, .11 + .02 * math.sin(3 * i)) for i in range(10)]
    HZ = 6.6

    def kare(t):
        n = min(9, t * HZ)
        k = int(n)
        L = [(u, s, r) for u, s, r in B[:k]] + ([(B[k][0], B[k][1], B[k][2] * (n - k))] if n - k > .05 else [])
        L = L + [(u - .02, 1, r * .9) for u, s, r in L[:max(0, len(L) - 1)]]
        y = yaprak_ciz(Yapi(), 1.02, .30, L, M=tas(-.62, -.10, .98) @ rot("Z", .0) @ rot("X", 1.05), nu=80, nv=11)
        yp.koy(y, 60)
        x = -.62 + 1.02 * (B[k][0] + .02) + .10
        cg = .5 + .5 * math.sin(TAU * HZ * t)
        s = math.sin(TAU * HZ * .5 * t)
        yol = [(x + .92 - .10 * i * 1.95 + .02 * s * (-1) ** i, .02, .74 + .030 * math.sin(TAU * 1.6 * t + 1.4 * i)) for i in range(4)] + [(x + .17, -.02, .80 + .02 * s), (x + .085, -.20, .985 + .018 * cg)]
        b.ayarla(t, yol, sis=1.0 + .12 * gecis(t, 0, sure), eller=(((-1.1, -.8, .9 + .15 * s), "yumruk"), ((-.35, -1.25, .75 - .15 * s), "yumruk")), acik=1.1 * kirp(t, .6), bak=(-.7, .1), gul=.7, agiz=.10 + .60 * cg, kas=.5)
        KR.m = np.array([x - .02, -.22, .92])
        KR.ayarla(t)
        w = math.sin(TAU * 1.4 * t)
        a.kok.location = (.40 + .05 * w, .75, 1.02 + .04 * w)
        a.ayarla(t, sag=(.55, -.85, .30), sol=(-.55, -.85, .30), kanat=.02, cirp=.55, hiz=6, ayak=((-.30, .05, .30, .4), (.30, .05, .30, .4)), acik=1.05, bak=(-.5, -.6), gul=1.0, agiz=.25, kas=.6)
        p = yumusat(t / sure)
        c.bak(np.array([.05 - .10 * p, -3.0 + .24 * p, 1.22]) + el_titremesi(t, .005), (0, 0, .96))
    return kare


CEKIM = {k[2:]: v for k, v in list(globals().items()) if k.startswith("c_")}
if __name__ == "__main__":
    main(CEKIM)
