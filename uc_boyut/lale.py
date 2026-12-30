"""'Lale aslında Hollanda'nın değil!' videosunun çekimleri: devrilen Hollanda dekoru, yabani lale, dünya, dağlar, sarayda sevgi, İstanbul, yolculuk haritası,
lale bahçesi, ferman, mumlu kaplumbağalar, mezat, taçlı soğan, terazi, TULIP küpleri, tülbent, sarık ile lale."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cekimler import main  # noqa: E402
from ankara import harfler, isinli_fon  # noqa: E402
from antik import bozkir  # noqa: E402
from bahce import *  # noqa: E402,F403
from canli import Hayvan  # noqa: E402
from emoji import kalp3  # noqa: E402
from fabrika import silindir_sapka  # noqa: E402
from firtina import Terazi  # noqa: E402
from gezegen import gezegen  # noqa: E402
from hellen import marti, servi, tut  # noqa: E402
from karakter import GunesK, m_saf  # noqa: E402
from kutuphane import _yalniz_kamera, kalem, lamba, oda_havasi, spot, yumusat  # noqa: E402
from okyanus import bulutlar, kok, ok_mesh  # noqa: E402
from ortak import Havai, Patlama, Ucusan, gecis, gok_perde, gunes, hale, kirp, kivilcim_mesh, konfeti_mesh, m_plastik, m_resim, resimli, yazi3, yer, zipla  # noqa: E402
from sahne import Kamera, alan_isigi, el_titremesi  # noqa: E402
from saturn import puf_mesh  # noqa: E402
from varlik import Kumas, galata, halka, sarik  # noqa: E402
from yapi import TAU, Yapi, ekle, malzeme, rot, srgb, tas  # noqa: E402
from yeralti import dortayak  # noqa: E402

ON = -math.pi / 2
RENK = (("#E4202C", "#FFC83A"), ("#FFC83A", "#FF8A2A"), ("#FF6FA5", "#FFFFFF"), ("#FFFFFF", "#FF6FA5"), ("#8E4FC0", "#FFFFFF"), ("#FF7A2A", "#FFE04A"))


# ---------------------------------------------------------------- ortak
def acik_hava(gok="#8FD4F7", cimen="#7DB84A", k=1.0, tumsek=.25, duz=4.0):
    oda_havasi("#EAF6FF", .66, "#FFFFFF", .001, .1)
    gok_perde(gok, .95)
    gunes((-.5, .8, -.8), 2.5 * k, "#FFF2D8", .05)
    alan_isigi((-1.5, -2.9, 2.3), (0, 0, .8), 44 * k, 1.0, "#FFF4E2")
    if cimen:
        bozkir(renk=cimen, tumsek=tumsek, duz=duz)


def daglar(y0=0.0):
    for x, y, e, h, q in ((-3.0, 10, 7, 5, 1), (3.3, 12, 8, 6.2, 2), (.4, 15, 8, 5.2, 3)):
        karli_dag(e, h, q).location = (x, y + y0, -.1)


def gor(o, a):
    for x in [o, *o.children_recursive]:
        x.hide_render = not bool(a)


def konus(t, f=8):
    return .12 + .5 * abs(math.sin(f * t))


def tarla(P, boy=(.8, 1.2), tohum=0, r=.062, h=.34, renkler=None):
    """Lale kümesi; [(nesne, boy)]. Mesh'ler paylaşılır."""
    q, R = np.random.default_rng(tohum), renkler or RENK
    M = [lale3(*R[i % len(R)], h=h, r=r, ac=.05 + .1 * (i % 3), tohum=i + tohum) for i in range(2 * len(R))]
    L = []
    for i, p in enumerate(P):
        o = nes("lale", M[int(q.integers(len(M)))], p)
        b = q.uniform(*boy)
        o.scale, o.rotation_euler = (b,) * 3, (0, 0, q.uniform(0, TAU))
        L.append((o, b))
    return L


def salla(L, t, g=.07, f=2.6):
    for i, (o, b) in enumerate(L):
        o.rotation_euler.x, o.rotation_euler.y = .4 * g * math.sin(f * 1.3 * t + i), g * math.sin(f * t + .9 * o.location.x + .4 * i)


class Dekor:
    """Karton Hollanda sahnesi: arkası destekli resim panosu ile yel değirmeni. .kok x ekseninde devrilir."""

    def __init__(self, y=1.7, en=3.3):
        b = en * 1900 / 1500
        self.kok = kok("dekor")
        self.kok.location = (0, y, 0)
        o = resimli("pano", en, b, m_resim("hollanda_dekor", .8, isima=.16), .04)
        o.parent, o.location = self.kok, (0, 0, b / 2)
        y_, m = Yapi(), malzeme("pano_tahta", srgb("#C08A4E"), .8, leke=.2)
        for x in (-en * .32, en * .32):
            y_.boru(np.array([[x, .06, b * .8], [x, .9, 0]]), .035, m, n=8)
        y_.nesne("destek", 0).parent = self.kok
        self.deg, self.kanat = degirmen(1.35)
        self.deg.location = (.64, y - .70, 0)


# ---------------------------------------------------------------- 1. cümle
def c_kanca(sure):
    """Lale, Hollanda manzarasının önünde 'yok yok' diye parmak sallıyor."""
    acik_hava()
    d = Dekor()
    a = LaleK(.29)
    q = np.random.default_rng(1)
    T = tarla([(s * q.uniform(.42, 1.1), q.uniform(-.35, .75), 0) for i in range(12) for s in (1, -1)], tohum=3)
    c = Kamera(35)

    def kare(t):
        h = math.sin(TAU * 2.6 * t)
        d.kanat.rotation_euler = (0, 2.4 * t + .4, 0)
        a.ayarla(t, sag=(1.30 + .30 * h, -.75, 1.55), ps="isaret", sol=(-1.15, -.55, -.05), pg="yumruk", bas=(.05 * h, 0, .30 * h), acik=1.15 * kirp(t, .5), gul=-.35, agiz=konus(t), kas=.5, kizgin=.25)
        salla(T, t)
        w = yumusat(t / sure)
        c.bak(np.array([-.10 + .16 * w, -2.72 + .20 * w, .92]) + el_titremesi(t, .006), (0, 0, .70))
    return kare


def c_degil(sure):
    """Pano arkaya devriliyor: ardından karlı dağlar ve yurt çıkıyor."""
    acik_hava()
    daglar()
    y = yurt(1.0)
    y.location = (-1.35, 8.0, 0)
    d = Dekor()
    a = LaleK(.29)
    P = Patlama(puf_mesh(r=.10), 34, (0, 2.6, .1), (.8, 2.0), (0, -.4, .7), 1.6, .6, 2.6, (.6, 1.5), sure=.8)
    K = Patlama(konfeti_mesh(), 60, (0, .5, .9), (1.4, 2.8), (0, -.2, 1), 1.1, 2.4, 1.5, sure=1.2)
    c = Kamera(35)

    def kare(t):
        g = min(1.0, max(0, (t - .02) / .30)) ** 2
        s = .10 * abs(math.sin(16 * (t - .32))) * math.exp(-8 * (t - .32)) if t > .32 else 0
        d.kok.rotation_euler = (-1.53 * g + s, 0, 0)
        d.deg.rotation_euler = (-1.50 * min(1.0, max(0, (t - .06) / .30)) ** 2 + s, 0, 0)
        d.kanat.rotation_euler = (0, 2.4 * t + 4.0, 0)
        z = gecis(t, .30, .42)
        a.kok.location.z = .16 * max(0, math.sin(math.pi * (t - .30) / .34)) if .30 < t < .64 else 0
        a.ayarla(t, sag=(1.45, -.35, .4 + 1.5 * z), sol=(-1.45, -.35, .4 + 1.5 * z), bas=(.06 * math.sin(9 * t), 0, 0), acik=1.25, gul=.2 + .8 * z, agiz=.35 + .4 * z, kas=.8)
        P.ayarla(t - .32)
        K.ayarla(t - .36)
        b = math.exp(-7 * (t - .32)) if t > .32 else 0
        c.bak(np.array([.05, -2.60, .92]) + [.02 * b * math.sin(80 * t), 0, .02 * b * math.sin(97 * t)], (0, 0, .70 + .05 * gecis(t, .1, .6)))
    return kare


# ---------------------------------------------------------------- 2. cümle
def c_yabani(sure):
    """Yabani lale: dişlerini gösterip pençe atıyor, arkadaşları da."""
    acik_hava(cimen="#A9A35A", tumsek=.5, duz=2.2)
    daglar(-1)
    y, m, q = Yapi(), malzeme("kaya_boz", srgb("#A79C8C"), .95, leke=.3, leke_olcek=3), np.random.default_rng(4)
    for i in range(16):
        x, w = q.uniform(-1.5, 1.5), q.uniform(.08, .22)
        y.kure((w, w * .8, w * .6), m, c=(x, q.uniform(.45, 1.9), .02), nu=6, nv=9)
    y.nesne("kayalar", 20)
    a = LaleK(.27, "#D81E28", "#FFB020", .40, sogan_=False, ac=.22, iris="#C8701A")
    b = [LaleK(.17, "#FF7A2A", "#FFE04A", .28, sogan_=False, ac=.2, iris="#C8701A"), LaleK(.17, "#FFC83A", "#FF7A2A", .26, sogan_=False, ac=.2, iris="#C8701A")]
    for s, k in zip((-1, 1), b):
        k.kok.location = (.60 * s, .30, 0)
    T = tarla([(q.uniform(-1.4, 1.4), q.uniform(.5, 1.8), 0) for i in range(18)], tohum=5, renkler=RENK[:2])
    R = Ucusan([lale_yapragi("#FF7A2A"), lale_yapragi("#E4202C")], 12, (0, .2, .5), (1.2, .5, .9), (.8, 1.3), .7, 5)
    c = Kamera(35)

    def kare(t):
        v = math.sin(TAU * 2.2 * t)
        g = gecis(t, .05, .20)
        a.ayarla(t, sag=(1.05, -1.0 - .25 * v, 1.25 + .35 * v), sol=(-1.05, -1.0 + .25 * v, 1.25 - .35 * v), bas=(.10 * v, .10 * g, 0), acik=1.2, gul=.1, agiz=.35 + .45 * g, kizgin=1.0, dis=True)
        for i, k in enumerate(b):
            v2 = math.sin(TAU * 2.2 * t + 1 + 2 * i)
            k.ayarla(t, sag=(1.0, -1.0, 1.2 + .4 * v2), sol=(-1.0, -1.0, 1.2 - .4 * v2), bas=(.12 * v2, .1, 0), acik=1.15, gul=.1, agiz=.5, kizgin=.9, dis=True)
        salla(T, t, .16, 5)
        R.ayarla(t)
        w = yumusat(t / sure)
        c.bak(np.array([.05 - .1 * w, -2.75 + .35 * w, .78]) + el_titremesi(t, .010), (0, 0, .62))
    return kare


def lale_yapragi(renk):
    y = Yapi()
    y.kure((.035, .008, .055), m_plastik("ucan_yaprak" + renk, renk, .5, isima=.15), nu=7, nv=10)
    return y.mesh("yaprak", 60)


def c_asya(sure):
    """Dünya Hollanda'dan Orta Asya'ya dönüyor; tam oradan dev bir lale fırlıyor."""
    oda_havasi("#DDEBFF", .55, "#FFFFFF", .001, .1)
    isinli_fon("#1E7FD0", "#2E93E2", (0, 3.0, .95))
    alan_isigi((-1.6, -2.9, 2.6), (0, 0, .9), 95, 1.1, "#FFF6E6")
    alan_isigi((2.0, -1.8, 1.4), (0, 0, .9), 30, .9, "#BFE0FF")
    r = .60
    k, d = gezegen("dunya", r, dolgu=.24)
    k.location, k.rotation_euler = (0, 0, .80), (-.05, 0, 0)
    lo, la = math.radians(70), math.radians(41)
    n = np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)])
    l = nes("dev_lale", lale3("#E4202C", "#FFC83A", .27, .110, .12, 2))
    l.parent, l.location = d, tuple(n * r * .985)
    from mathutils import Vector
    l.rotation_mode = "QUATERNION"
    l.rotation_quaternion = Vector(n).to_track_quat("Z", "Y")
    y = Yapi()
    halka(y, .085, .085, 0, .014, m_plastik("yer_halka", "#FFE04A", .3, isima=.5), n=40, m=8)
    h = y.nesne("halka", 60)
    h.parent, h.location, h.rotation_mode = d, tuple(n * r * 1.004), "QUATERNION"
    h.rotation_quaternion = l.rotation_quaternion
    K = Patlama([kivilcim_mesh(.010, "#FFE27A", 1.4)], 40, (0, -.52, 1.26), (.5, 1.4), (0, -.3, 1), 1.2, 1.2, 2.0, sure=.6)
    c = Kamera(35)

    def kare(t):
        w = yumusat(min(1, t / .30))
        d.rotation_euler = (0, 0, ON - math.radians(8 + 62 * w))
        z = zipla(t - .26, .34) if t > .26 else 0
        l.scale = (max(1e-4, z),) * 3
        h.scale = ((1 + .25 * math.sin(14 * t)) * min(1, z + 1e-4),) * 3
        K.ayarla(t - .30)
        c.bak(np.array([0, -2.75 + .25 * yumusat(t / sure), 1.05]) + el_titremesi(t, .006), (0, 0, 1.07))
    return kare


def c_dag(sure):
    """Dağ eteğinde yurt; laleler peş peşe fışkırıyor, koyunun burnunun dibinde bile."""
    acik_hava(tumsek=.4, duz=3.0)
    daglar()
    y = yurt(.62)
    y.location, y.rotation_euler = (-.62, 2.1, 0), (0, 0, .25)
    s = GunesK(.62)
    s.kok.location = (.45, 9.0, 3.2)
    q = np.random.default_rng(7)
    P = sorted([(q.uniform(-1.3, 1.3), y_, 0) for y_ in np.linspace(-.55, 2.6, 46)], key=lambda p: -p[1])
    P = [p for p in P if not (abs(p[0] + .62) < .75 and 1.2 < p[1] < 3) and not (abs(p[0]) < .42 and p[1] < .5) and not (.25 < p[0] < 1.05 and .0 < p[1] < 1.0)]
    T = tarla(P, (.9, 1.35), 8)
    k = Hayvan(dortayak, (.62, .55, 0), ON + .55, 1.0, lambda t: dict(bas=(-.35, .10 * math.sin(6 * t), .08 * math.sin(5 * t)), goz_=(1.35 if t > .55 else .9) * kirp(t, .3), agiz=.55 * gecis(t, .55, .7), kulak=.5 * math.sin(7 * t), kuyruk=math.sin(9 * t)), tur="koyun")
    o = nes("burun", lale3("#FF6FA5", "#FFFFFF", .36, .070, .12, 4), (.40, .02, 0))
    a = LaleK(.23, boy=.36, sogan_=False)
    a.kok.location = (-.10, -.30, 0)
    pu = Patlama(puf_mesh(("#B98A56", "#8E6236", "#D8B27A"), .04), 26, (-.10, -.34, .05), (.5, 1.2), (0, -.2, 1), 1.0, 2.0, 2.0, sure=.6)
    c = Kamera(35)

    def kare(t):
        for i, (l, b) in enumerate(T):
            u = t - .04 - .95 * i / len(T)
            l.scale = (max(1e-4, b * zipla(u, .30)) if u > 0 else 1e-4,) * 3
        salla(T, t)
        u = t - .52
        o.scale = (max(1e-4, zipla(u, .3)) if u > 0 else 1e-4,) * 3
        u = t - .84
        z = zipla(u, .36) if u > 0 else 0
        a.kok.scale = (max(1e-4, z),) * 3
        a.ayarla(t, sag=(1.35, -.4, 1.9 + .2 * math.sin(14 * t)), sol=(-1.35, -.4, 1.9 - .2 * math.sin(14 * t)), acik=1.2 * kirp(t, .2), gul=1.0, agiz=.65)
        pu.ayarla(t - .84)
        s.kok.location.z = .9 + 1.45 * yumusat(t / .8)
        s.ayarla(t)
        k.ayarla(t)
        w = yumusat(t / sure)
        c.bak(np.array([.10 - .15 * w, -2.95 + .30 * w, 1.10]) + el_titremesi(t, .007), (0, .1, .78))
    return kare


# ---------------------------------------------------------------- 3. cümle
def saray_oda(k=1.0):
    """Çini duvarlı saray odası."""
    oda_havasi("#FFF0DC", .60, "#FFFFFF", .001, .1)
    for i in (-1, 0, 1):
        resimli("cini", 1.9, 1.9, m_resim("cini_duvar", .25, isima=.12, kat=.5)).location = (1.9 * i, 1.30, 1.45)
    y, a = Yapi(), malzeme("hel_altin0.55", srgb("#F0B030"), .26, metal=.55, isima=.10)
    y.kutu((-3, 1.18, 0), (3, 1.4, .42), m_plastik("saray_alt", "#1F4F8E", .5, isima=.05), .01)
    y.kutu((-3, 1.15, .42), (3, 1.4, .50), a, .01)
    y.kutu((-3, 1.24, 2.40), (3, 1.4, 2.52), a, .01)
    y.kutu((-3, 1.27, 2.52), (3, 1.4, 4.2), m_plastik("saray_ust", "#FFF3DC", .8), .01)
    y.kutu((-3, -4, -.1), (3, 1.4, 0), malzeme("hali", srgb("#A8202C"), .95, leke=.12, leke_olcek=6), .01)
    for i in range(9):
        y.kutu((-3, -.9 + .02 * 0 - .55 * i, 0), (3, -.86 - .55 * i, .003), a, .001)
    y.nesne("saray", 0)
    alan_isigi((-1.6, -2.9, 2.6), (0, 0, 1.0), 92 * k, 1.1, "#FFF4E0")
    alan_isigi((2.1, -1.8, 1.5), (0, 0, 1.0), 34 * k, .9, "#FFD29A")


def kaide(h=.6, r=.24):
    y, a = Yapi(), malzeme("hel_altin0.55", srgb("#F0B030"), .26, metal=.55, isima=.10)
    m = malzeme("mermer_kaide", srgb("#FBF5E8"), .35, leke=.06, isima=.05)
    y.donel([(0, r * 1.1, r * 1.1), (.06, r * 1.1, r * 1.1), (.09, r * .72, r * .72), (h - .10, r * .66, r * .66), (h - .06, r * .95, r * .95), (h, r * .95, r * .95), (h, .001, .001)], m, n=36)
    halka(y, r * .80, r * .80, .10, .018, a, n=40, m=8)
    halka(y, r * .80, r * .80, h - .085, .018, a, n=40, m=8)
    return y.nesne("kaide", 40)


def c_sultan(sure):
    """Sarıklı bey laleyi kokluyor, kalpler uçuşuyor; lale mahcup."""
    saray_oda()
    kaide(.58, .23).location = (.27, .0, 0)
    a = LaleK(.24, boy=.30, sogan_=False)
    a.kok.location = (.27, 0, .58)
    y = Yapi()
    y.donel([(0, .10, .10), (.02, .13, .13), (.13, .165, .165), (.15, .15, .15), (.13, .14, .14), (.13, .001, .001)], m_plastik("saksi_mavi", "#1F6FB8", .3, isima=.08), n=32)
    halka(y, .162, .162, .132, .014, malzeme("hel_altin0.55", srgb("#F0B030"), .26, metal=.55, isima=.10), n=36, m=8)
    y.nesne("saksi", 50).location = (.27, 0, .58)
    k = kaftanli((-.36, .10, 0), ON + .62, .88, lambda t: dict(
        eller=((.40, .46, 1.02 + .02 * math.sin(5 * t)), (.40, .20, 1.10)), goz=(1.1 if t < .25 else .04), gul=1.0, agiz=.05 if t < .9 else .35, kas=.4,
        bas=(.42, .10 + .14 * gecis(t, .25, .45) - .16 * gecis(t, .85, 1.0)), egim=.05 + .13 * gecis(t, .2, .5) - .10 * gecis(t, .85, 1.05)), 0)
    H = Ucusan([kalp3(.075, r).data for r in ("#FF2E4C", "#FF7FA8", "#FFFFFF")], 20, (.0, -.15, 1.05), (.62, .12, .85), (.7, 1.5), .55, 6, .4)
    b = kalp3(.30, "#FF2E4C")
    c = Kamera(35)

    def kare(t):
        k.ayarla(t)
        g = gecis(t, .30, .5)
        a.ayarla(t, sag=(1.0, -.9, 1.0 + .2 * g), sol=(-.85, -1.0, 1.0 + .2 * g), bas=(-.10 * g, 0, -.30 * g), acik=(1.1 if t < .5 else .55) * kirp(t, .9), gul=1.0, agiz=.08 + .3 * g, bak=(-.5, .3))
        H.ayarla(t, gecis(t, .30, .55))
        z = zipla(t - .92, .4) if t > .92 else 0
        b.location, b.scale, b.rotation_euler = (.0, -.30, 1.66 + .02 * math.sin(7 * t)), (max(1e-4, z * (1 + .08 * math.sin(16 * t))),) * 3, (0, .12 * math.sin(5 * t), 0)
        w = yumusat(t / sure)
        c.bak(np.array([.06 - .10 * w, -2.72 + .30 * w, 1.24]) + el_titremesi(t, .006), (0, 0, 1.20))
    return kare


def c_istanbul(sure):
    """Bavullu lale rıhtımda el sallıyor; arkada cami, kule ve deniz."""
    acik_hava(gok="#9ADBF5", cimen=None)
    y = Yapi()
    y.kutu((-4, -4, -.4), (4, .75, 0), malzeme("rihtim", srgb("#D9CDB6"), .9, leke=.2, leke_olcek=3), .02)
    y.nesne("rihtim", 0)
    su = Kumas("su", lambda u, v, t: np.stack([9 * (2 * u - 1), .7 + 9 * v, -.30 + .035 * np.sin(9 * u * 5 + 3 * t + 6 * v) + .03 * np.sin(30 * v - 2.5 * t + 4 * u)], -1), 90, 60, m_plastik("bogaz", "#2FA6DA", .12, isima=.10))
    y = Yapi()
    for x, r in ((-3.2, 3.2), (.6, 3.4), (3.6, 3.0)):
        y.kure((r, 1.6, .75), malzeme("tepe_yesil", srgb("#7FBF56"), .95, leke=.2), c=(x, 10.0, -.32), nu=12, nv=30)
    q = np.random.default_rng(5)
    for i in range(26):
        x = q.uniform(-3.6, 3.6)
        w, h = q.uniform(.16, .26), q.uniform(.20, .36)
        r = ("#F6D9B0", "#F2B78A", "#FFF1D8", "#E89A78")[i % 4]
        y.kutu((x - w, 8.6 - .3 * (i % 2), -.3), (x + w, 9.0, h + .16 * (i % 2)), malzeme("ev" + r, srgb(r), .8, isima=.06), .01)
        z = h + .16 * (i % 2)
        y.ucgen([(x - w - .03, 8.25, z), (x + w + .03, 8.25, z), (x, 8.25, z + .16), (x - w - .03, 9.0, z), (x + w + .03, 9.0, z), (x, 9.0, z + .16)], [[0, 1, 2], [3, 5, 4], [0, 2, 5], [0, 5, 3], [1, 4, 5], [1, 5, 2]], m_plastik("kiremit", "#C8553A", .8))
    y.nesne("sehir", 0)
    cami(1.05, 4).location = (-.95, 9.9, .35)
    o = nes("galata", galata(), (1.55, 9.8, .3))
    o.scale = (.036,) * 3
    bulutlar([(-2.2, 14, 4.6, .8), (2.4, 14, 5.2, 1.0)])
    M = [marti(1.2), marti(1.0)]
    a = LaleK(.26, boy=.42, sogan_=False)
    b = bavul(.34)
    c = Kamera(35)

    def kare(t):
        su.ayarla(t)
        x = .10 - .16 * gecis(t, 0, .7)
        h = abs(math.sin(TAU * 1.9 * t))
        a.kok.location = (x, 0, .05 * h)
        a.ayarla(t, sag=(1.35, -.5, 1.55 + .35 * math.sin(17 * t)), sol=(-1.35, -.45, -.10), pg="yumruk", bas=(.06 * math.sin(12 * t), 0, .15), acik=1.15 * kirp(t, .2), gul=1.0, agiz=konus(t, 9))
        b.location, b.rotation_euler = tuple(yer(a.ic, (-1.35 * .26, -.45 * .26, .70 * .42 - .10 * .26 - .02))), (.10 * math.sin(12 * t), .06 * math.sin(9 * t), 0)
        for i, (m, cirp) in enumerate(M):
            m.location, m.rotation_euler = (-.75 + 1.3 * i + .5 * t, 2.2 + i, 1.62 + .22 * i + .05 * math.sin(5 * t + i)), (0, 0, .25)
            cirp(t + .3 * i) if callable(cirp) else None
        c.bak(np.array([.04, -2.75 + .15 * t, .95]) + el_titremesi(t, .006), (0, 0, .72))
    return kare


def c_yol(sure):
    """Eski haritada lale İstanbul'dan zıplaya zıplaya Hollanda'ya varıyor."""
    oda_havasi("#FFE9CC", .55, "#2A1A10", .008, .3)
    y = Yapi()
    y.kutu((-3, .10, -1), (3, .2, 4), malzeme("duvar_ahsap", srgb("#5C3218"), .7, leke=.35, leke_olcek=4), .01)
    y.nesne("duvar", 0)
    en, boy = 1.62, 1.62 * 1.138
    Z0 = 1.12
    Kumas("harita", lambda u, v, t: np.stack([en * (u - .5), .06 - .10 * (np.abs(2 * u - 1) ** 6 + .6 * np.abs(2 * v - 1) ** 8), Z0 + boy * (v - .5)], -1), 40, 50, m_resim("harita_avrupa", .8, isima=.18)).ayarla(0)
    N = [np.array([en * a, 0, Z0 + boy * b]) for a, b in ((.333, -.218), (.033, .006), (-.240, .131))]

    def yol_(u):
        """0-1: İstanbul → Viyana → Hollanda; hafif kavisli."""
        i, f = (0, u / .56) if u < .56 else (1, (u - .56) / .44)
        p = N[i] * (1 - f) + N[i + 1] * f
        return p + [0, 0, .10 * math.sin(math.pi * f) * (1 if i else 1.2)]
    D = []
    for u in np.linspace(.03, .96, 25):
        y = Yapi()
        y.kure((.017, .012, .017), m_plastik("yol_nokta", "#D2202C", .5, isima=.25), nu=7, nv=10)
        D.append((u, nes("nokta", y.mesh("nokta", 60), tuple(yol_(u) + [0, .035, 0]))))
    a = LaleK(.092, boy=.13, sogan_=False)
    dg, kn = degirmen(.33)
    dg.location = (N[2][0] - .17, -.02, N[2][2] - .06)
    c_ = cami(.115, 2)
    c_.location = (N[0][0] + .07, -.03, N[0][2] - .03)
    L = yazi3("İSTANBUL", .115, m_plastik("yol_yazi", "#C2202E", .4, isima=.2), .03, .003, kenar=m_plastik("yol_kenar", "#FFF6DC", .4, isima=.1))
    L.location = (N[0][0] - .11, -.12, N[0][2] - .13)
    V = yazi3("HOLLANDA", .115, m_plastik("yol_yazi", "#C2202E", .4, isima=.2), .03, .003, kenar=m_plastik("yol_kenar", "#FFF6DC", .4, isima=.1))
    V.location = (N[2][0] + .06, -.12, N[2][2] - .14)
    K = Patlama(konfeti_mesh(b=.015), 44, tuple(N[2] + [.20, -.1, -.02]), (.5, 1.2), (0, -.4, 1), 1.1, 1.4, 2.0, sure=.8)
    alan_isigi((-1.6, -2.9, 2.6), (0, 0, 1.1), 80, 1.1, "#FFF0D8")
    alan_isigi((2.0, -1.7, 1.4), (0, 0, 1.1), 26, .9, "#FFC98A")
    c = Kamera(35)
    VAR = .98

    def kare(t):
        u = yumusat(np.clip((t - .06) / (VAR - .06), 0, 1))
        p = yol_(u)
        h = abs(math.sin(math.pi * 5 * u)) if u < 1 else .5 * abs(math.sin(9 * (t - VAR)))
        a.kok.location = (p[0], -.14 - .10 * h, p[2] + .11 * h)
        a.ayarla(t, sag=(1.3, -.5, 1.0 + .9 * h), sol=(-1.3, -.5, 1.0 + .9 * h), acik=1.2, gul=1.0, agiz=.3 + .3 * h, bak=(-.4, .2) if u < 1 else (0, 0))
        for v, o in D:
            o.scale = (1.0 if v < u else 1e-4,) * 3
        q = zipla(t - VAR + .10, .36) if t > VAR - .10 else 0
        dg.scale, V.scale = (max(1e-4, q),) * 3, (max(1e-4, q),) * 3
        kn.rotation_euler = (0, 4 * t, 0)
        K.ayarla(t - VAR)
        w = yumusat(t / sure)
        c.bak(np.array([.18 - .28 * w, -2.55 + .06 * w, 1.02]) + el_titremesi(t, .006), (.07 - .09 * w, 0, .955))
    return kare


# ---------------------------------------------------------------- 4. cümle
def bahce(isikli=True):
    """Köşklü, servili saray bahçesi; ön yanlarda lale tarhları."""
    if isikli:
        acik_hava(tumsek=.1, duz=6)
    cami(.95, 2).location = (0, 6.0, 0)
    for i, (x, y_) in enumerate(((-1.35, 3.6), (1.35, 3.6), (-2.1, 5.0), (2.1, 5.0))):
        servi(2.5 + .2 * (i % 2), i + 1).location = (x, y_, 0)


def c_saray(sure):
    """Bahçede herkesin elinde bir lale: hep birlikte sallanıp kokluyorlar."""
    bahce()
    q = np.random.default_rng(9)
    T = tarla([(x + q.uniform(-.05, .05), y_, 0) for y_ in np.linspace(1.0, 2.8, 6) for x in np.linspace(-1.5, 1.5, 15)], (.8, 1.1), 11)
    K, L = [], []
    for i, x in enumerate((-.52, .52, 0)):
        def poz(t, i=i):
            w = math.sin(TAU * 1.9 * t + (0, math.pi, 0)[i] * 0)
            return dict(eller=((.30, .16, 1.00 + .03 * w), (.30, -.30 + .04 * w, 1.20 + .05 * abs(w))), goz=.05 if (t * 1.9 + .33 * i) % 1 > .55 else 1.1, gul=1.0, agiz=.25 * abs(w), kas=.5, bas=(.10 * w, .12), egim=.05)
        K.append(kaftanli((x, (.18, .18, -.12)[i], 0), ON, (.80, .80, .84)[i], poz, i, ("#4A2C18", "#D8D2C6", "#7A3A1A")[i]))
        L.append(nes("el_lale", lale3(*(RENK[0], RENK[2], RENK[1])[i], .34, .072, .1, i + 3)))
    c = Kamera(35)

    def kare(t):
        w = math.sin(TAU * 1.9 * t)
        for k, l in zip(K, L):
            k.o.rotation_euler = (0, .05 * w, ON)
            k.ayarla(t)
            tut(l, k, (.34, -.30 + .04 * w, 1.16 + .05 * abs(w)), (.36, -.27 + .10 * w, 1.70))
        salla(T, t, .12, 4)
        p = yumusat(t / sure)
        c.bak(np.array([.10 - .2 * p, -3.05 + .30 * p, 1.35]) + el_titremesi(t, .006), (0, 0, 1.12))
    return kare


def c_ferman(sure):
    """Lale koca fermana kendi adını yazıyor: LALE DEVRİ."""
    saray_oda()
    en, boy = 1.06, 1.06 * 1500 / 1100
    zo, xo = 1.13, -.19
    f = kok("ferman")
    f.location = (xo, .35, zo)
    resimli("ferman", en, boy, m_resim("ferman_lale", .8, isima=.16), .015).parent = f
    y, a = Yapi(), malzeme("hel_altin0.55", srgb("#F0B030"), .26, metal=.55, isima=.10)
    for z in (-boy / 2, boy / 2):
        y.boru(np.array([[-en / 2 - .05, .01, z], [en / 2 + .05, .01, z]]), .040, malzeme("ferman_rulo", srgb("#F6E7C2"), .8), n=16)
        for s in (1, -1):
            y.kure(.055, a, c=(s * (en / 2 + .07), .01, z), nu=10, nv=16)
    y.nesne("rulo", 50).parent = f
    zl = zo + boy * (.5 - .432)
    L = harfler("LALE", .33, ("#D2202C",), .205, .06, "#FFF3D0")
    p = tuy_kalem(.62)
    xk, yk, zk = .50, -.16, .40
    a_ = LaleK(.175, boy=.26, sogan_=False)
    kaide(zk, .18).location = (xk, yk, 0)
    a_.kok.location = (xk, yk, zk)
    S = [Patlama([kivilcim_mesh(.008, "#FFE27A", 1.5)], 18, (xo + x, .20, zl), (.4, 1.0), (0, -.7, .3), 1.4, 1.2, 2.0, sure=.45, tohum=i) for i, (_, x) in enumerate(L)]
    K = Patlama(konfeti_mesh(b=.018), 70, (0, -.1, 1.5), (.7, 1.9), (0, -.3, 1), 1.2, 2.0, 1.6, sure=1.0)
    c = Kamera(35)
    T0 = [.20 + .155 * i for i in range(4)]
    SON = T0[-1] + .16

    def kare(t):
        for i, (o, x) in enumerate(L):
            u = t - T0[i]
            o.location, o.scale = (xo + x, .30, zl + (.02 * math.sin(8 * t + i) if t > SON else 0)), (max(1e-4, zipla(u, .22)) if u > 0 else 1e-4,) * 3
            S[i].ayarla(u)
        i = float(np.clip((t - T0[0]) / .155, -1, 3.9))
        x = xo + (i - 1.5) * .205
        q = gecis(t, SON, SON + .15)
        uc = np.array([x + .04 * math.sin(40 * t) * (t < SON), .24, zl - .06 + .10 * math.sin(33 * t) * (t < SON)]) * (1 - q) + np.array([.30, -.22, 1.02]) * q
        p.location, p.rotation_euler = tuple(uc), (.35, .50 + .15 * math.sin(20 * t), 0)
        g = (np.array(uc) - [xk, yk, zk + .70 * .26]) / .175
        a_.kok.location.z = zk + (.10 * abs(math.sin(11 * (t - SON))) if t > SON else 0)
        a_.ayarla(t, sag=(1.2, -.5, .3 + 1.3 * q), sol=(max(-2.2, g[0]) + .1, max(-.7, min(1.2, g[1])), min(2.6, g[2])), pg="yumruk", bas=(-.10 * (1 - q), 0, -.35 * (1 - q)), acik=1.1, gul=1.0, agiz=.1 + .5 * q, bak=(-.7 * (1 - q), .5 * (1 - q)))
        K.ayarla(t - SON)
        w = yumusat(t / sure)
        c.bak(np.array([.05, -2.75 + .22 * w, 1.15]) + el_titremesi(t, .006), (.02, 0, 1.02))
    return kare


def c_devir(sure):
    """Gece bahçesi: sırtı mumlu kaplumbağalar laleler arasında yürüyor, gökte havai fişek."""
    oda_havasi("#5566D8", .80, "#0A1030", .004, .3)
    gok_perde("#1D2C86", .95)
    bozkir(renk="#4E9E4E", tumsek=.1, duz=6)
    cami(.85, 2).location = (0, 7.0, 0)
    for i, x in enumerate((-2.0, 2.0)):
        servi(1.9, i + 1).location = (x, 5.6, 0)
    lamba((-1.2, 5.6, .6), 160, "#FFB45A", .2)
    lamba((1.2, 5.6, .6), 160, "#FFB45A", .2)
    fr = [fener(.085, ("#FFB33A", "#FF5C7A", "#5CD6FF", "#FFE46A")[i % 4]) for i in range(9)]
    y = Yapi()
    ip = lambda x: 1.32 - .16 * x * x
    y.boru(np.array([[x, 1.6, ip(x)] for x in np.linspace(-1.8, 1.8, 21)]), .006, m_plastik("fener_ip", "#FFF0C8", .6), n=6)
    y.nesne("fener_ipi", 0)
    y, q = Yapi(), np.random.default_rng(3)
    for i in range(90):
        r = q.uniform(.02, .055)
        y.kure(r, m_saf("#FFF6D0", 1.0), c=(q.uniform(-8, 8), 24, q.uniform(.5, 9)), nu=5, nv=7)
    _yalniz_kamera(y.nesne("yildizlar", 0))
    y = Yapi()
    y.kure(1.0, m_saf("#FFF3C4", 1.0), c=(-3.4, 22, 4.6), nu=16, nv=26)
    _yalniz_kamera(y.nesne("ay", 60))
    T = tarla([(x + q.uniform(-.06, .06), y_, 0) for y_ in (1.45, 1.8, 2.2, 2.7) for x in np.linspace(-1.7, 1.7, 15)] + [(s * q.uniform(.62, 1.0), q.uniform(-.7, .9), 0) for s in (1, -1) for _ in range(7)], (.8, 1.15), 13)
    K = [Kaplumbaga(.215, isik=9), Kaplumbaga(.17, isik=6), Kaplumbaga(.17, isik=6)]
    Y0 = [(0, .42), (-.46, 1.02), (.46, 1.08)]
    F = [Havai((-2.3, 13, 1.9), .08, "#FF4F7A", 1.5, 90, 1.5, 1), Havai((2.3, 13, 2.2), .40, "#FFC93C", 1.6, 100, 1.5, 2), Havai((-1.4, 13, 2.9), .76, "#5CE0FF", 1.4, 90, 1.5, 3)]
    alan_isigi((-1.6, -2.9, 2.4), (0, .4, .4), 80, 1.2, "#C9D2FF")
    alan_isigi((1.8, -2.4, 1.2), (0, .4, .3), 52, .9, "#FFD29A")
    c = Kamera(35)

    def kare(t):
        for i, (k, (x, y_)) in enumerate(zip(K, Y0)):
            k.kok.location = (x, y_ - .26 * t, 0)
            k.kok.rotation_euler = (0, .03 * math.sin(5.2 * t + i), (0, .28, -.28)[i])
            k.ayarla(t + .3 * i, acik=1.0 * kirp(t, .4 * i), gul=1.0, agiz=.2)
        for f in F:
            f.ayarla(t)
        for i, o in enumerate(fr):
            x = (i - 4) * .40
            o.location, o.rotation_euler = (x, 1.6, ip(x)), (0, .14 * math.sin(3 * t + i), 0)
        salla(T, t, .06)
        w = yumusat(t / sure)
        c.bak(np.array([.06 - .1 * w, -2.35 + .20 * w, .98]) + el_titremesi(t, .006), (0, 0, .47 + .03 * w))
    return kare


# ---------------------------------------------------------------- 5. cümle
def sokak(isikli=False):
    """Hollanda kanal evleri sırası ve taş meydan."""
    acik_hava(gok="#A9DCF5", cimen=None)
    y = Yapi()
    y.kutu((-6, -4, -.1), (6, 3.2, 0), malzeme("meydan", srgb("#C9B79C"), .95, leke=.25, leke_olcek=5), .01)
    y.nesne("meydan", 0)
    for i, (r, t, h) in enumerate((("#4F7FA8", 2, 1.55), ("#B4452F", 0, 1.75), ("#D98A3A", 1, 1.60), ("#6A9A5A", 2, 1.70), ("#C85A6A", 0, 1.55))):
        kanal_evi(.78, h, .6, r, t).location = ((i - 2) * .80, 2.3, 0)
    bulutlar([(-1.6, 12, 5.0, .8), (2.0, 12, 5.8, .9)])


def c_muzayede(sure):
    """Hollandalı tüccarlar 'ben! ben!' diye zıplayıp para sallıyor."""
    sokak()
    K = []
    for i, (x, y_) in enumerate(((-.54, .16), (.54, .20), (0, -.10))):
        f = (0, 2.1, 4.0)[i]

        def poz(t, f=f, i=i):
            w = math.sin(TAU * 2.6 * t + f)
            return dict(eller=((.20, .24, 1.62 + .10 * w), (.24, -.20, 1.18 - .05 * w)) if i != 1 else ((.24, .20, 1.18 - .05 * w), (.20, -.24, 1.62 + .10 * w)), goz=1.35, gul=.7, agiz=.35 + .45 * abs(w), kas=.9, bas=(.10 * w, -.12))
        K.append((tuccar((x, y_, 0), ON, (.80, .80, .84)[i], poz, i), f))
    Kz = [para_kesesi(.085) for _ in K]
    P = Ucusan([sikke(.045)], 18, (0, .45, .55), (.95, .25, 1.25), (.8, 1.2), .6, 5, 1.6, False)
    c = Kamera(35)

    def kare(t):
        for i, ((k, f), kz) in enumerate(zip(K, Kz)):
            h = abs(math.sin(TAU * 1.3 * t + f / 2))
            k.o.location.z = .10 * h
            k.ayarla(t)
            bpy.context.view_layer.update()
            w = math.sin(TAU * 2.6 * t + f)
            kz.location = tuple(yer(k.o, (.21, .25 if i != 1 else -.25, 1.72 + .10 * w)))
            kz.rotation_euler = (0, .3 * w, 0)
        P.ayarla(t)
        w = yumusat(t / sure)
        c.bak(np.array([-.08 + .16 * w, -3.05 + .25 * w, 1.35]) + el_titremesi(t, .008), (0, 0, 1.12))
    return kare


def para_kesesi(r=.09):
    y, m = Yapi(), malzeme("kese_deri", srgb("#B4783A"), .7, leke=.2, leke_olcek=6)
    y.donel([(-r, .001, .001), (-.95 * r, .5 * r, .5 * r), (-.5 * r, .95 * r, .95 * r), (0, r, r), (.5 * r, .72 * r, .72 * r), (.80 * r, .34 * r, .34 * r), (1.0 * r, .52 * r, .52 * r), (1.15 * r, .58 * r, .58 * r), (1.0 * r, .3 * r, .3 * r)], m, n=26)
    halka(y, .38 * r, .38 * r, .80 * r, .07 * r, m_plastik("kese_ip", "#E4202C", .5), n=26, m=7)
    y.donel([(-.93 * r, .42 * r, .42 * r), (-1.0 * r, .40 * r, .40 * r), (-1.0 * r, .001, .001)], malzeme("sikke", srgb("#FFC232"), .28, metal=.55, isima=.20), n=24, M=tas(0, 0, .02 * r) @ rot("X", math.pi / 2))
    return y.nesne("kese", 50)


def c_sogan(sure):
    """Kadife minderde taçlı soğan; iki tüccar ağzı açık bakıyor."""
    oda_havasi("#4A2A6A", .62, "#1A0E2A", .004, .3)
    isinli_fon("#6A2C8E", "#7D3AA6", (0, 3.0, 1.1))
    kaide(.62, .30)
    y = Yapi()
    a = np.linspace(-math.pi, math.pi, 41)
    s = np.linspace(-math.pi / 2, math.pi / 2, 15)
    ke = lambda q, n: np.sign(q) * np.abs(q) ** n
    y.izgara(np.stack([np.stack([.34 * ke(np.cos(v), .5) * ke(np.cos(a), .5), .28 * ke(np.cos(v), .5) * ke(np.sin(a), .5), .70 + .085 * np.sin(v) + 0 * a], -1) for v in s]), malzeme("kadife", srgb("#D21F3A"), .6, kumas=.8, isima=.05))
    al = malzeme("hel_altin0.55", srgb("#F0B030"), .26, metal=.55, isima=.10)
    for sx in (1, -1):
        for sy in (1, -1):
            y.kure(.036, al, c=(.33 * sx, .27 * sy, .70), nu=8, nv=12)
    y.nesne("minder", 60)
    b = SoganK(.25)
    b.kok.location = (0, 0, .765)
    tc = kral_taci(.115)
    K = [tuccar((s * .62, .42, -.32), ON - s * .75, .82, lambda t, s=s: dict(eller=((.30, .12, 1.10), (.30, -.12, 1.10)), goz=1.5, gul=.4, agiz=.55 + .2 * math.sin(6 * t + s), kas=1.0, bas=(-.35 * s * -1, .02), egim=.10), i) for i, s in enumerate((-1, 1))]
    h = hale(.95, "#FFE9A0", .55, 1.6)
    h.location = (0, .30, 1.05)
    P = Ucusan([kivilcim_mesh(.011, "#FFF0B0", 1.6)], 34, (0, -.1, .75), (.75, .3, .95), (.6, 1.4), .4, 6)
    alan_isigi((-1.5, -2.9, 2.6), (0, 0, 1.0), 92, 1.0, "#FFF4E0")
    alan_isigi((1.9, -1.7, 1.4), (0, 0, 1.0), 34, .9, "#FFC9E0")
    c = Kamera(35)

    def kare(t):
        z = zipla(t - .04, .36) if t > .04 else 0
        b.kok.scale = ((.9 + .1 * z),) * 3
        b.ayarla(t, sag=(1.45, -.5, 1.0 + .5 * abs(math.sin(6 * t))), sol=(-1.45, -.5, 1.0 + .5 * abs(math.sin(6 * t))), acik=(.62 if t > .3 else 1.0) * kirp(t, .1), gul=1.0, agiz=.35, kas=.6)
        u = 1 - math.exp(-9 * max(0, t - .02))
        tc.location, tc.rotation_euler = tuple(yer(b.ic, (0, 0, 2.02 * .25 + .55 * (1 - u)))), (0, .05 * math.sin(4 * t), .6 * t)
        for k in K:
            k.ayarla(t)
        P.ayarla(t)
        w = yumusat(t / sure)
        c.bak(np.array([-.05 + .1 * w, -2.75 + .35 * w, 1.25]) + el_titremesi(t, .006), (0, 0, 1.06))
    return kare


def c_ev(sure):
    """Terazide ev ile soğan: soğan konunca ev havaya fırlıyor."""
    sokak()
    T = Terazi(1.42, .46, .30, .60)
    T.kok.location = (0, -.05, 0)
    e = kanal_evi(.60, 1.30, .5, "#FFF3E0", 0)
    e.parent, e.scale, e.location = T.sol, (.40,) * 3, (0, -.08, -.60)
    b = SoganK(.17)
    b.kok.parent = T.sag
    P = Ucusan([sikke(.045)], 30, (0, -.2, .3), (.95, .3, 1.7), (.8, 1.2), .75, 5, 1.6, False, -1)
    K = Patlama([sikke(.036)], 46, (.42, -.25, .85), (.9, 2.0), (0, -.4, 1), 1.1, 2.6, 1.4, sure=1.1, golgesiz=False)
    c = Kamera(35)
    D = .20                                                      # soğanın kefeye değdiği an

    def kare(t):
        a = -.22 if t < D else -.22 + .52 * (1 - math.exp(-6 * (t - D)) * math.cos(11 * (t - D)))
        T.ayarla(a)
        u = np.clip(t / D, 0, 1)
        b.kok.location = (0, -.05, -.60 + .80 * (1 - u * u))
        b.ayarla(t, sag=(1.3, -.6, .8 + 1.0 * gecis(t, .9, 1.05)), sol=(-1.3, -.6, .8), acik=1.0, gozluk="#14151A" if t > .55 else None, gul=1.0, agiz=.30)
        e.rotation_euler = (0, .10 * math.sin(13 * t) * math.exp(-2 * max(0, t - D)), .12 * math.sin(3 * t))
        P.ayarla(t, gecis(t, .60, .75))
        K.ayarla(t - .62)
        s = math.exp(-9 * (t - D)) if t > D else 0
        w = yumusat(t / sure)
        c.bak(np.array([-.06 + .12 * w, -2.90 + .25 * w, 1.15]) + [.012 * s * math.sin(80 * t), 0, .012 * s * math.sin(97 * t)] + el_titremesi(t, .006), (0, 0, .98))
    return kare


# ---------------------------------------------------------------- 6. cümle
def masa_onu(r1, r2, masa_="#8A4A2A"):
    oda_havasi("#FFF0E0", .62, "#FFFFFF", .001, .1)
    isinli_fon(r1, r2, (0, 3.0, 1.0))
    y = Yapi()
    y.kutu((-3, -1.2, .30), (3, 1.0, .42), malzeme("lale_masa" + masa_, srgb(masa_), .5, leke=.25, leke_olcek=4), .02)
    y.nesne("masa", 0)
    alan_isigi((-1.6, -2.9, 2.6), (0, 0, 1.0), 88, 1.1, "#FFF6E6")
    alan_isigi((2.0, -1.8, 1.5), (0, 0, 1.0), 32, .9, "#FFD2A8")


KUP = ("#E4202C", "#2E7FC4", "#FFB21E", "#3FA34A", "#8E4FC0", "#FF6FA5", "#1FA8A0")


def c_tulip(sure):
    """Silindir şapkalı İngiliz lale; önüne TULIP küpleri tek tek düşüyor."""
    masa_onu("#1F4FA0", "#2A60B8")
    a = LaleK(.235, boy=.24, sogan_=False)
    a.kok.location = (0, .12, .42)
    s = silindir_sapka(1.0)
    H = [harf_kup(h, .215, KUP[i]) for i, h in enumerate("TULIP")]
    p = Patlama(puf_mesh(r=.03), 22, (0, -.35, .46), (.4, 1.0), (0, -.3, .4), 1.5, .8, 3.0, sure=.5)
    c = Kamera(35)
    T0 = [.62 + .075 * i for i in range(5)]

    def kare(t):
        g = gecis(t, .60, .72)
        a.ayarla(t, sag=(1.25, -.8, .1 + .9 * g), sol=(-1.25, -.8, .1 + .9 * g), bas=(.08 * math.sin(4 * t), 0, 0), acik=1.1 * kirp(t, .3), gul=.9, agiz=konus(t, 10), kas=.5)
        bpy.context.view_layer.update()
        s.location, s.rotation_euler = tuple(yer(a.bas, (.03, 0, 2.02 * .235 + .06 * max(0, math.sin(9 * t))))), (0, a.bas.rotation_euler.y + .12, 0)
        for i, o in enumerate(H):
            u = t - T0[i]
            z = .9 * (1 - min(1, (u + .18) / .18) ** 2) if u < 0 else .07 * abs(math.sin(16 * u)) * math.exp(-8 * u)
            o.location, o.scale = ((i - 2) * .236, -.34, .42 + z), (1.0 if u > -.18 else 1e-4,) * 3
            o.rotation_euler = (0, 0, .10 * math.sin(3 * t + i) * (u > 0))
        p.ayarla(t - T0[2])
        w = yumusat(t / sure)
        c.bak(np.array([.06 - .12 * w, -2.72 + .20 * w, .92]) + el_titremesi(t, .006), (0, 0, .69))
    return kare


def c_tulbent(sure):
    """TÜLBENT küpleri; ipte lale oyalı tülbent, sonra altına TULIP düşüyor."""
    masa_onu("#1E9A8E", "#28AC9F", "#8A4A2A")
    y = Yapi()
    y.boru(np.array([[-1.6, .42, 1.56], [0, .42, 1.50], [1.6, .42, 1.56]]), .010, m_plastik("ip", "#FFF6E0", .7), n=7)
    for x in (-.27, .27):
        y.kutu((x - .016, .37, 1.455), (x + .016, .45, 1.56), m_plastik("mandal", "#FFB21E", .5), .004)
    y.nesne("ip", 40)
    m = m_resim("tulbent_oya", .85, isima=.16)
    K = Kumas("tulbent", lambda u, v, t: np.stack([.64 * (u - .5) * (1 + .04 * np.sin(3 * t)), .42 + .06 * (1 - v) * np.sin(7 * u * 2 + 5 * t) + .05 * (1 - v) * np.sin(4 * t + 5 * v), 1.50 - .56 * (1 - v) - .03 * np.sin(math.pi * u) * v], -1), 40, 40, m)
    U = [harf_kup(h, .182, KUP[i]) for i, h in enumerate("TÜLBENT")]
    A = [harf_kup(h, .215, KUP[i]) for i, h in enumerate("TULIP")]
    T0 = [.98 + .06 * i for i in range(5)]
    y = Yapi()
    y.kutu((-.72, .0, .715), (.72, .22, .74), malzeme("raf", srgb("#F6E7C2"), .6), .008)
    y.kutu((-.70, .08, .42), (-.66, .20, .72), malzeme("raf", srgb("#F6E7C2"), .6), .004)
    y.kutu((.66, .08, .42), (.70, .20, .72), malzeme("raf", srgb("#F6E7C2"), .6), .004)
    y.nesne("raf", 0)
    ok_ = nes("ok", ok_mesh("#FFD21E", .22, .05))
    ok_.rotation_euler = (0, math.pi / 2, 0)
    Ps = Patlama([kivilcim_mesh(.008, "#FFF0B0", 1.4)], 26, (0, -.05, .66), (.6, 1.6), (0, -.6, .6), 1.4, 1.2, 2.0, sure=.6)
    c = Kamera(35)

    def kare(t):
        K.ayarla(t)
        for i, o in enumerate(U):
            u = t + .04 - .03 * i
            o.location, o.scale = ((i - 3) * .200, .10, .74 + .05 * abs(math.sin(8 * t - .5 * i)) * math.exp(-1.2 * t)), (max(1e-4, zipla(u + .10, .25)),) * 3
        for i, o in enumerate(A):
            u = t - T0[i]
            o.location, o.scale = ((i - 2) * .238, -.15, .42 + .06 * abs(math.sin(15 * u)) * math.exp(-7 * u) * (u > 0)), (max(1e-4, zipla(u, .25)) if u > 0 else 1e-4,) * 3
        z = zipla(t - .55, .3) if t > .55 else 0
        ok_.scale, ok_.location = (max(1e-4, z * (1 - gecis(t, .92, 1.0))),) * 3, (0, -.12, .46 + .03 * math.sin(12 * t))
        Ps.ayarla(t - 1.05)
        w = yumusat(t / sure)
        c.bak(np.array([.06 - .12 * w, -2.80 + .15 * w, 1.00]) + el_titremesi(t, .006), (0, 0, .72))
    return kare


def sarik_ustu(k=1.0, tepe="#B3202A"):
    """Başlık olarak sarık mesh'i; tabanı z=0, taşıyıcı nesne."""
    y, b = Yapi(), malzeme("tulbent", srgb("#FFFBF0"), .85, kabart=(60, .25), isima=.10)
    sarik(y, (0, 0, .40 * k), 1.0 * k, .60 * k, b, n=90, sarim=6, derin=.10)
    a = np.linspace(0, math.pi / 2, 9)
    y.donel([(.80 * k + .34 * k * math.sin(q), max(.001, .40 * k * math.cos(q)), max(.001, .40 * k * math.cos(q))) for q in a], m_plastik("kavuk_tepe" + tepe, tepe, .7), n=26)
    return y.nesne("sarik", 60)


def c_sarik(sure):
    """Sarık ile lale yan yana; araya kocaman '=' çakılıyor."""
    saray_oda()
    kaide(.74, .20).location = (.42, 0, 0)
    k = kaftanli((-.42, .10, 0), ON + .12, .86, lambda t: dict(eller=((.24, .30, 1.02), (.26, -.22, 1.50 + .04 * math.sin(9 * t))), goz=1.3 * kirp(t, .1), gul=.7, agiz=.25 + .3 * gecis(t, .3, .4), kas=.9, bas=(.42 - .30 * gecis(t, .34, .46), 0)), 1)
    a = LaleK(.25, boy=.26, sogan_=False)
    a.kok.location = (.42, 0, .74)
    e = kok("esit")
    for r_, m, b_ in ((.034, m_plastik("esit_ak", "#FFFFFF", .4, isima=.2), .030), (.030, m_plastik("esit", "#E4202C", .3, isima=.2), 0)):
        y = Yapi()
        for z in (-.060, .060):
            y.kutu((-.115 - b_, -.03 + b_, z - r_ - b_), (.115 + b_, .03 + b_, z + r_ + b_), m, .012)
        y.nesne("esit", 40).parent = e
    Kv = Patlama([kivilcim_mesh(.010, "#FFF0B0", 1.4)], 30, (0, -.35, 1.42), (.5, 1.3), (0, -.6, .3), 1.4, 1.2, 2.0, sure=.5)
    c = Kamera(35)

    def kare(t):
        k.ayarla(t)
        a.ayarla(t, sag=(1.05, -.6, .2), sol=(-1.35, -.9, .9), ps="yumruk", pg="isaret", acik=1.3 * kirp(t, .3), gul=.4, agiz=.45, kas=1.0, bak=(-.9, 0), bas=(-.06, 0, -.25))
        z = zipla(t - .30, .3) if t > .30 else 0
        e.location, e.scale, e.rotation_euler = (.02, -.35, 1.42), (max(1e-4, z * 1.15),) * 3, (0, .10 * math.sin(9 * t), 0)
        Kv.ayarla(t - .32)
        w = yumusat(t / sure)
        c.bak(np.array([-.05 + .1 * w, -2.75 + .25 * w, 1.28]) + el_titremesi(t, .006), (0, 0, 1.22))
    return kare


def c_benzer(sure):
    """Takas: beyin başında lale, lalenin başında sarık; arkaya Hollanda dekoru iniyor."""
    acik_hava()
    d = Dekor(1.7)
    q = np.random.default_rng(1)
    T = tarla([(s * q.uniform(.42, 1.1), q.uniform(-.35, .75), 0) for i in range(12) for s in (1, -1)], tohum=3)
    daglar()
    k = kaftanli((-.40, .10, 0), ON + .15, .76, lambda t: dict(eller=((.22, .26, 1.05 + .5 * gecis(t, .12, .3)), (.26, -.22, 1.05 + .5 * gecis(t, .12, .3))), goz=1.3 * kirp(t, .3) if t < .75 else .04, gul=1.0, agiz=.3 + .4 * abs(math.sin(11 * t)), kas=.8, bas=(.25, -.05)), 1, sarikli=False, takke=None)
    tac, y = kok("tac"), Yapi()
    m = m_lale("#E4202C", "#FFC83A", .40)
    for f, k_, H_ in ((0, 1.0, 2.15), (math.pi / 3, .93, 2.28)):
        tac_yapraklari(y, .165, m, .12, 3, f, k_, H_)
    y.nesne("tac", 60).parent = tac
    a = LaleK(.26, boy=.42)
    a.kok.location = (.38, -.12, 0)
    s = sarik_ustu(.27)
    P = Patlama(puf_mesh(r=.05), 24, (-.40, -.05, 1.45), (.5, 1.2), (0, -.3, .5), 1.5, .5, 3.0, sure=.5)
    P2 = Patlama(puf_mesh(r=.05), 24, (.38, -.25, 1.00), (.5, 1.2), (0, -.3, .5), 1.5, .5, 3.0, sure=.5, tohum=9)
    K = Patlama(konfeti_mesh(), 80, (0, 0, 1.2), (1.2, 2.6), (0, -.2, 1), 1.1, 2.2, 1.5, sure=1.4)
    c = Kamera(35)

    def kare(t):
        z = zipla(t - .06, .34) if t > .06 else 0
        k.ayarla(t)
        k.o.rotation_euler = (0, .04 * math.sin(9 * t), ON + .15)
        bpy.context.view_layer.update()
        tac.location, tac.scale = tuple(yer(k.o, (.0, 0, 1.735))), (max(1e-4, z),) * 3
        tac.rotation_euler = (.02, .04 * math.sin(9 * t) + .03 * math.sin(14 * t), 0)
        j = abs(math.sin(7 * t))
        a.kok.location.z = .05 * j
        a.ayarla(t, sag=(1.3, -.5, 1.0 + .8 * j), sol=(-1.3, -.5, 1.0 + .8 * j), acik=(1.2 if t < .75 else .04), gul=1.0, agiz=.3 + .4 * abs(math.sin(10 * t)), bas=(.05 * math.sin(9 * t), 0, -.15))
        bpy.context.view_layer.update()
        s.location, s.scale = tuple(yer(a.bas, (0, .0, 1.72 * .26))), (max(1e-4, z),) * 3
        s.rotation_euler = (0, a.bas.rotation_euler.y, 0)
        P.ayarla(t - .06)
        P2.ayarla(t - .06)
        K.ayarla(t - .12)
        v = np.clip((t - .98) / .22, 0, 1)                        # dekor yukarıdan iniyor
        g = .10 * abs(math.sin(18 * (t - 1.20))) * math.exp(-9 * (t - 1.20)) if t > 1.20 else 0
        d.kok.location.z = 5.0 * (1 - v * v) + g
        d.deg.location.z = 5.0 * (1 - v * v) + g
        d.kanat.rotation_euler = (0, 2.4 * t, 0)
        salla(T, t)
        w = yumusat(t / sure)
        c.bak(np.array([.05 - .1 * w, -2.95 + .20 * w, 1.10]) + el_titremesi(t, .006), (0, 0, .97))
    return kare


CEKIM = {k[2:]: v for k, v in list(globals().items()) if k.startswith("c_")}
if __name__ == "__main__":
    main(CEKIM)
