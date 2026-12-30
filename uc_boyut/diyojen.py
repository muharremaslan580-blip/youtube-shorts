"""'Gölge etme' diyen Sinoplu Diyojen videosunun çekimleri: küpünün önünde güneşlenen filozof, Sinop, geri saran zaman, vazgeçilen eşyalar, küp ev, Büyük İskender ve meşhur cevap."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cekimler import main  # noqa: E402
from ankara import isinli_fon  # noqa: E402
from canli import Hayvan, kopek  # noqa: E402
from ev import Kisi  # noqa: E402
from harita_cizim import Harita  # noqa: E402
from hellen import (amfora, at, ayakta_bacak, bacak_binici, diyojen_ek, gozluk_ciz, iskender_ek, kalkan, kandil, kase, kopya, kup_ev, m_altin2, m_sakal, marti, mizrak,  # noqa: E402
                    oturan_bacak, saman, sandik, sehir_tabelasi, servi, tabure, tac_mesh, tapinak, tut, uzum, yastik, zeytin)
from karakter import GunesK, Yuz  # noqa: E402
from kutuphane import _yalniz_kamera, kumas, lamba, m_isik, oda_havasi, yumusat  # noqa: E402
from okyanus import Deniz, kok, tekne  # noqa: E402
from ortak import Patlama, Ucusan, gecis, gunes, hale, kirp, kivilcim_mesh, m_plastik, m_resim, resimli, sarsinti, yazi3, yer, zipla  # noqa: E402
from sahne import Kamera, alan_isigi, el_titremesi  # noqa: E402
from varlik import Kumas, halka, sur_duvari  # noqa: E402
from yapi import TAU, Yapi, ekle, malzeme, rot, srgb, tas  # noqa: E402

ON = -math.pi / 2
AK = "#F6F2EA"


# ---------------------------------------------------------------- ortak parçalar
def hava(renk="#E4F1FF", guc=.62):
    oda_havasi(renk, guc, "#FFFFFF", .001, .1)


def gokyuzu(ad="hel_gok", z=2.6, y=16, k=1.0):
    f = resimli(ad, 17 * k, 21 * k, m_resim(ad, 1, isima=.95))
    f.location = (0, y, z)
    return _yalniz_kamera(f)


def zemin(renk="#EBCB92", x=9, on=-6, arka=15):
    y, r = Yapi(), np.random.default_rng(5)
    y.kutu((-x, on, -.2), (x, arka, 0), malzeme("hel_zemin" + renk, srgb(renk), .95, leke=.14, leke_olcek=1.6, kabart=(9, .35)), .01)
    y.nesne("zemin", 0)
    y, m = Yapi(), malzeme("hel_cakil", srgb("#C7A874"), .9)
    for _ in range(46):
        b = r.uniform(.012, .034)
        y.kure((b, b * r.uniform(.7, 1), b * .55), m, c=(r.uniform(-1.6, 1.6), r.uniform(-1.7, 2.6), .004), nu=6, nv=9)
    y.nesne("cakil", 40)


def duvar(y0=3.0, h=.92):
    """Beyaz badanalı alçak avlu duvarı, üstü kiremitli."""
    y, m, c = Yapi(), malzeme("hel_badana", srgb("#FBF4E6"), .85, leke=.06, kabart=(7, .25), isima=.04), malzeme("hel_kiremit", srgb("#D3683E"), .8, leke=.2, leke_olcek=6)
    y.kutu((-7, y0, 0), (7, y0 + .28, h), m, .03)
    for i in range(58):
        x = -5.8 + i * .2
        y.boru(np.array([[x, y0 - .10, h + .015], [x, y0 + .14, h + .115], [x, y0 + .38, h + .015]]), .085, c, n=9)
    y.nesne("duvar", 40)


def avlu(yon=(.25, .8, -.55), guc=3.3, uzak=True, sag=1):
    hava()
    gokyuzu()
    zemin()
    duvar()
    for x, yy, h, t in ((-1.75 * sag, 4.3, 3.0, 1), (-2.45 * sag, 5.0, 3.5, 2), (2.35 * sag, 4.7, 3.2, 3)):
        servi(h, t).location = (x, yy, 0)
    zeytin(1.9, 2).location = (1.45 * sag, 4.2, 0)
    if uzak:
        t = tapinak()
        t.location, t.scale, t.rotation_euler = (.35 * sag, 11.5, .55), (.80,) * 3, (0, 0, .10)
        y = Yapi()
        y.kure((6.0, 3.2, .75), malzeme("hel_tepe", srgb("#A9B86A"), .9, leke=.2, leke_olcek=3), c=(.3 * sag, 11.5, 0), nu=14, nv=40)
        y.nesne("tepe", 60)
    return gunes(yon, guc, "#FFF1D2", .03)


def ev_onu():
    """Güneş vuran yüksek beyaz duvar: kocaman gölge bu duvarda okunur. Mavi panjurlu pencere, üstten sarkan begonvil."""
    hava()
    gokyuzu()
    zemin()
    duvar(1.9, 2.02)
    y, a, m = Yapi(), m_plastik("panjur", "#2F7FD0", .5, isima=.05), malzeme("pencere_ic", srgb("#3A2A22"), .8)
    y.kutu((-1.20, 1.86, .98), (-.86, 1.92, 1.50), m, .005)
    for x in (-1.36, -.84):
        y.kutu((x, 1.84, .95), (x + .16, 1.885, 1.53), a, .008)
        for i in range(6):
            y.kutu((x + .025, 1.825, 1.005 + .085 * i), (x + .135, 1.845, 1.055 + .085 * i), a, .004)
    y.kutu((-1.26, 1.80, .90), (-.80, 1.92, .95), malzeme("hel_mermer#F4EAD6", srgb("#F4EAD6"), .75, leke=.08, isima=.10), .008)
    y.nesne("pencere", 30)
    y, r = Yapi(), np.random.default_rng(8)
    P, Y_ = [m_plastik("begonvil%d" % i, c, .6, isima=.08) for i, c in enumerate(("#E8328C", "#FF5FAE", "#C81F78"))], m_plastik("begonvil_y", "#4C9A3C", .7, isima=.04)
    for i in range(210):
        q = r.uniform(0, 1)
        x, z = 1.72 - 1.05 * q ** 1.4 + r.normal(0, .06), 2.10 - (.95 * (1 - q) ** 1.5) * r.uniform(0, 1) + r.normal(0, .03)
        b = r.uniform(.026, .048)
        y.kure((b, b * .7, b * .8), P[i % 3] if r.random() < .72 else Y_, c=(x, 1.84 - r.uniform(0, .10), z), nu=6, nv=9)
    y.nesne("begonvil", 60)
    return gunes((.10, .8, -.31), 3.2, "#FFF1D2", .02)


class Diyojen:
    """otur: ayaklarını uzatmış oturur (yerin z'si oturduğu yerdir). .D["g"]: gözlüğün alna kalkması."""

    def __init__(self, yer_, don, olcek, poz, otur=True, gozluk=False, durus=None, parmak=(False, False), ac=.6):
        self.D, ek0 = {"g": 0.0}, diyojen_ek()

        def ek(y, G, B):
            ek0(y, G, B)
            if gozluk:
                gozluk_ciz(y, B, self.D["g"])
        z = yer_[2] - (.80 * olcek if otur else 0)
        self.k = Kisi((yer_[0], yer_[1], z), don, olcek, poz, durus, giysi=kumas("#C29A62"), sac=None, etek=False, biyik=AK, parmak=parmak, ek=ek)
        self.b = oturan_bacak(ac=ac) if otur else bacak_etekli()
        self.b.parent = self.k.o
        self.o = self.k.o

    def ayarla(self, t):
        self.k.ayarla(t)


def bacak_etekli(etek="#C29A62"):
    """Ayakta duran Diyojen: diz altına inen etek, çıplak ayaklar."""
    b = ayakta_bacak()
    y = Yapi()
    a = np.linspace(0, TAU, 49)
    kiv = lambda k: 1 + k * np.sin(9 * a)
    y.izgara(np.stack([np.stack([rx * kiv(k) * np.cos(a), ry * kiv(k) * np.sin(a), z + 0 * a], -1) for z, rx, ry, k in ((.98, .165, .205, .0), (.80, .185, .225, .02), (.60, .200, .235, .05), (.44, .215, .245, .075), (.445, .195, .225, .075), (.62, .17, .2, .04))]), kumas(etek))
    o = y.nesne("etek", 60)
    o.parent = b
    return b


def iskender(yer_, don, olcek, poz, D, bacak=True, asker=False, pel="#C2202E", parmak=(False, False), durus=None):
    k = Kisi(yer_, don, olcek, poz, durus, giysi=kumas("#B3202A" if not asker else "#2E5FA8"), sac=None, etek=False, parmak=parmak, ek=iskender_ek(D, pel, migfer=asker))
    if bacak:
        ayakta_bacak(zirh=True).parent = k.o
    return k


def sakin(t, f=0.0):
    return .010 * math.sin(2.4 * t + f)


def golge_adam(x=0.0, y=-1.75, s=1.62):
    """Kamerada görünmeyen, yalnızca gölgesi düşen İskender."""
    k = iskender((x, y, 0), ON + math.pi, s, lambda t: dict(eller=((-.02, .34, 1.02), (-.02, -.34, 1.02)), bas=(1.05, 0)), {"t": 0, "ruz": .2}, asker=True)
    m = mizrak(2.25)                                               # gölgesi duvarda okunan mızrak
    m.parent, m.location = k.o, (.06, -.52, -.10)
    for o in (k.o, *k.o.children):
        o.visible_camera = False
    return k


def gunes_banyosu(poz, gozluk=True, parmak=(False, False), bak=0.0, kopekli=True):
    """Küpünün önünde güneşlenen Diyojen; ilk ve son çekim aynı yerde geçer."""
    ev_onu()
    e = kup_ev()
    e.location, e.rotation_euler = (.06, .16, 0), (0, 0, .10)
    saman(190, (-.95, .85), (-1.05, .16))
    d = Diyojen((-.04, -.52, .02), ON + bak, .98, poz, gozluk=gozluk, parmak=parmak)
    y = Yapi()
    y.kutu((-.42, -1.40, -.002), (.36, -.24, .022), kumas("#C8463A"), .012)
    for yy in (-1.34, -1.26, -.38, -.30):
        y.kutu((-.425, yy, -.001), (.365, yy + .03, .0235), kumas("#F6E2B0"), .004)
    y.nesne("kilim", 30)
    return d


# ---------------------------------------------------------------- 1: gölge
def c_kanca(sure):
    """Güneşlenen Diyojen'in üstüne koca bir gölge düşüyor; gözlüğü kaldırıp bağırıyor."""
    def poz(t):
        k = gecis(t, .30, .46)
        s = max(0, math.sin(TAU * 3.2 * (t - .42))) if t > .42 else 0
        return dict(eller=((-.10 * (1 - k) + .52 * k, .13 + .10 * k, 1.66 - .06 * k + .05 * k * math.sin(16 * t)), (-.10 * (1 - k) + .16 * k, -.13 - .24 * k, 1.66 - .62 * k)), egim=-.30 + .22 * k, bas=(.05 * k, .10 - .02 * k),
                    goz=1.0 + .35 * k, bak=(.3 * k, .4 * k), agiz=.10 + k * (.62 + .38 * s), gul=.9 - 1.5 * k, kas=-.2 - 1.0 * k)
    d = gunes_banyosu(poz)
    g = golge_adam()
    c = Kamera(35)

    def kare(t):
        k = gecis(t, .02, .34)
        g.o.location.x = -.36 + 1.75 * (1 - k)
        d.D["g"] = zipla(t - .32, .22) if t > .32 else 0
        d.ayarla(t)
        w = yumusat(t / sure)
        c.bak(np.array([.06, -3.05 + .42 * w, 1.10 - .06 * w]) + el_titremesi(t, .006) + sarsinti(t, .46, .016), (.0, -.3, .74 + .02 * w))
    return kare


# ---------------------------------------------------------------- 2: Sinop
def c_sinop(sure):
    """Sinop tabelasının arkasından Diyojen fırlıyor; surlar, deniz, martılar."""
    hava()
    gokyuzu(z=3.4)
    dz = Deniz(en=5.0, on=1.5, arka=15.5, dip=-1.0, A=.035)
    for p in dz.p:
        p.o.location.z = -.16
    y = Yapi()
    y.kutu((-6, -5, -.4), (6, 1.5, 0), malzeme("hel_rihtim", srgb("#D9C7A2"), .9, leke=.18, leke_olcek=2, kabart=(5, .4)), .03)
    y.nesne("rihtim", 0)
    y = Yapi()
    y.kure((5.2, 2.6, 1.15), malzeme("hel_yarimada", srgb("#6FA84E"), .9, leke=.25, leke_olcek=3), c=(3.4, 10.5, -.25), nu=16, nv=44)
    y.nesne("yarimada", 60)
    s = ekle(bpy.data.objects.new("sur", sur_duvari(uz=64, yuk=7, ara=16, kule=(6.5, 11))))
    s.location, s.scale, s.rotation_euler = (2.6, 8.2, -.1), (.115,) * 3, (0, 0, -.10)
    t_ = [tekne(.95, "#D8362B"), tekne(.8, "#2E6FD8")]
    m = [marti(1.5) for _ in range(3)]
    tb = sehir_tabelasi(en=1.16, h=1.02)
    d = Diyojen((0, .30, 0), ON, .90, lambda t: dict(eller=((.20, .30, 1.44), (.20, -.30, 1.44)), goz=1.35 * kirp(t, .5), agiz=.35 + .35 * abs(math.sin(9 * t)), gul=1.0, kas=.8, bas=(.10 * math.sin(7 * t), .02)), otur=False)
    gunes((.4, .8, -.8), 3.3, "#FFF1D2", .03)
    alan_isigi((-1.4, -3, 1.8), (0, 0, 1.1), 40, 1.0)
    c = Kamera(35)

    def kare(t):
        dz.ayarla(t)
        z = zipla(t + .10, .34)
        tb.scale = (max(1e-3, z),) * 3
        tb.rotation_euler = (0, .03 * math.sin(20 * t) * math.exp(-5 * t), 0)
        k = zipla(t - .10, .36) if t > .10 else 0
        d.o.location.z = -.95 * (1 - k)
        d.ayarla(t)
        for i, (o, x, yy) in enumerate(((t_[0], -1.55, 4.0), (t_[1], .9, 5.6))):
            o.location, o.rotation_euler = (x + .15 * t, yy, -.10 + .02 * math.sin(3 * t + i)), (.05 * math.sin(2.4 * t + i), 0, .25 - .6 * i)
        for i, (o, cirp) in enumerate(m):
            o.location = (-1.0 + .75 * i + .5 * t, 3.2 + .7 * i, 2.05 + .32 * (i % 2) + .05 * math.sin(5 * t + i))
            o.rotation_euler = (0, 0, -.25)
            cirp(.5 * math.sin(13 * t + 2 * i))
        w = yumusat(t / sure)
        c.bak(np.array([-.18 + .12 * w, -3.05 + .25 * w, 1.40]) + el_titremesi(t, .006), (0, 0, 1.18))
    return kare


# ---------------------------------------------------------------- 3: adı
def c_ad(sure):
    """Karanlık küpte iki göz; sonra Diyojen ve köpeği fırlıyor."""
    avlu()
    e = kup_ev()
    e.location = (0, .10, 0)
    saman(150, (-.9, .9), (-.75, .1))
    lm = lamba((0, .55, 1.0), 0, "#FFC27A", .1)

    def poz(t):
        k = gecis(t, .12, .26)
        q = .06 * math.sin(11 * t)
        return dict(eller=((.10 + .26 * k, .30 + .20 * k, 1.05 + .42 * k + q), (.10 + .26 * k, -.30 - .20 * k, 1.05 + .42 * k - q)), egim=.10 + .16 * k, bas=(.10 * math.sin(6 * t), -.10), goz=1.3 * kirp(t, .9), agiz=.12 + .55 * k * abs(math.sin(8 * t)), gul=1.0, kas=.7)
    d = Diyojen((0, .52, 0), ON, .86, poz, otur=False)
    goz_ = []
    for s in (1, -1):
        y = Yapi()
        y.kure((.052, .02, .062), m_isik("goz_parla", "#FFFFFF", .95), nu=12, nv=20)
        y.kure((.024, .012, .030), malzeme("goz_kara2", srgb("#0C0A0A"), .2), c=(0, -.018, 0), nu=10, nv=16)
        o = _yalniz_kamera(y.nesne("goz", 60))
        o.location = (.085 * s, .30, .70)
        goz_.append(o)
    kp = Hayvan(kopek, (.53, -.42, 0), ON - .25, .92, lambda t: dict(otur=1.0, agiz=.35 + .3 * abs(math.sin(9 * t)), dil=.5, kuyruk=math.sin(16 * t), kulak=.4, goz_=kirp(t, .4), bas=(-.25, -.05, .10 * math.sin(5 * t)), tasma="#2E7BE0"))
    pt = Patlama([m for m in (saman_teli(),)], 36, (0, -.05, .55), (1.4, 3.0), (0, -.55, 1), 1.0, 5.0, 1.2, (.8, 1.4), sure=1.1)
    alan_isigi((-1.2, -3, 1.9), (0, 0, .8), 36, 1.0)
    c = Kamera(35)

    def kare(t):
        k = zipla(t - .13, .34) if t > .13 else 0
        d.o.location = (0, .95 - .72 * k, -.66 + .12 * k)
        d.o.scale = (.86,) * 3 if t > .13 else (1e-3,) * 3
        d.ayarla(t)
        b = 1 if t < .13 else 0
        for o in goz_:
            o.scale = (b + 1e-4, b + 1e-4, (b * kirp(t, .02, .5) if b else 0) + 1e-4)
        lm.data.energy = 14 * gecis(t, .13, .3)
        kp.ayarla(t)
        q = zipla(t - .62, .36) if t > .62 else 0
        kp.kok.scale = (max(1e-3, .92 * q),) * 3
        pt.ayarla(t - .14)
        w = yumusat(t / sure)
        c.bak(np.array([.05 + .10 * w, -2.75 - .25 * w, .96]) + el_titremesi(t, .006) + sarsinti(t, .16, .014), (.05 * w, 0, .78))
    return kare


def saman_teli():
    y = Yapi()
    y.boru(np.array([[-.09, 0, 0], [0, .004, .006], [.09, 0, 0]]), .006, malzeme("hel_saman0", srgb("#E8C45A"), .8, isima=.06), n=5)
    return y.mesh("saman_teli", 0)


# ---------------------------------------------------------------- 4: 2.400 yıl geriye
def blok(w, d, kat, renk):
    """Oyuncak gibi apartman; önü -Y."""
    y, m, h = Yapi(), m_plastik("blok" + renk, renk, .6, isima=.06), .30 * kat + .14
    y.kutu((-w / 2, -d / 2, 0), (w / 2, d / 2, h), m, .02)
    y.kutu((-w / 2 - .03, -d / 2 - .03, h - .05), (w / 2 + .03, d / 2 + .03, h + .03), m_plastik("blok_b", "#F4F6FA", .5, isima=.06), .01)
    c, b = m_plastik("blok_cam", "#7FD1FF", .12, isima=.18), m_plastik("blok_b", "#F4F6FA", .5, isima=.06)
    n = max(2, int(w / .24))
    for i in range(kat):
        for j in range(n):
            x, z = -w / 2 + w * (j + .5) / n, .16 + .30 * i
            y.kutu((x - .075, -d / 2 - .012, z), (x + .075, -d / 2 + .01, z + .17), b, .004)
            y.kutu((x - .058, -d / 2 - .020, z + .017), (x + .058, -d / 2, z + .153), c, .003)
    y.boru(np.array([[w * .28, 0, h], [w * .28, 0, h + .28]]), .010, malzeme("anten", srgb("#6B7280"), .4, metal=.5), n=7)
    for i in range(3):
        y.boru(np.array([[w * .28 - .07 + .015 * i, 0, h + .14 + .055 * i], [w * .28 + .07 - .015 * i, 0, h + .14 + .055 * i]]), .006, malzeme("anten", srgb("#6B7280"), .4, metal=.5), n=6)
    return y.nesne("blok", 40)


class BuyukSaat:
    """Geriye saran kocaman saat; ortası orijinde, yüzü -Y."""

    def __init__(self, r=.52):
        self.kok = kok("saat")
        y, al, k = Yapi(), m_altin2(), malzeme("saat_kara", srgb("#23262F"), .4)
        M = rot("X", math.pi / 2)
        y.donel([(0, .001, .001), (0, r, r), (-.03, r, r), (-.03, .001, .001)][::-1], m_plastik("saat_ak", "#FFFDF5", .45, isima=.18), n=60, M=M)
        halka(y, r, r, .0, .045, al, n=64, m=10, M=M)
        for i in range(12):
            a = TAU * i / 12
            y.kutu((-.016 if i % 3 else -.024, -.014, r * (.80 if i % 3 else .72)), (.016 if i % 3 else .024, -.002, r * .92), k, .003, M=rot("Y", a))
        y.nesne("kadran", 50).parent = self.kok
        self.kol = []
        for L, en, renk in ((.50, .026, "#23262F"), (.76, .018, "#E8283C")):
            y, m = Yapi(), m_plastik("kol" + renk, renk, .4)
            y.kutu((-en, -.034, -.10 * r), (en, -.020, L * r), m, .006)
            y.kure((.045, .02, .045), m, c=(0, -.03, 0), nu=8, nv=16)
            o = y.nesne("kol", 40)
            o.parent = self.kok
            self.kol.append(o)

    def ayarla(self, a):
        self.kol[1].rotation_euler.y, self.kol[0].rotation_euler.y = a, a / 12


def c_yil(sure):
    """Saat geriye sarıyor: apartmanlar yere batıyor, tapınak ve serviler yükseliyor."""
    hava()
    gokyuzu(z=3.0)
    zemin("#D9C48E")
    gunes((.35, .8, -.8), 3.2, "#FFF1D2", .03)
    B = []
    for i, (x, yy, w, kat, r) in enumerate(((-1.12, .7, .62, 5, "#FF7E5F"), (-.42, 1.25, .60, 7, "#4C8DF6"), (.32, .85, .66, 4, "#FFC93C"), (1.02, 1.30, .62, 6, "#8E6CEF"), (-.80, -.20, .50, 2, "#36C28B"), (.78, -.10, .52, 2, "#FF9A3C"))):
        o = blok(w, .5, kat, r)
        o.location = (x, yy, 0)
        B.append((o, .30 * kat + .5, .26 + .045 * i))
    tp = tapinak()
    tp.scale, tp.rotation_euler = (.46,) * 3, (0, 0, 0)
    S = [(servi(1.7, 1), -1.28, .9, .66), (servi(1.5, 2), 1.30, .8, .74), (zeytin(.95, 3), -.92, -.35, .82), (zeytin(.85, 4), .98, -.30, .90)]
    am = [(ekle(bpy.data.objects.new("amf", amfora(.42))), -.38, -.55, .98), (ekle(bpy.data.objects.new("amf", amfora(.34, "#8C4A2A", "#F0C27A"))), .42, -.60, 1.04)]
    st = BuyukSaat(.47)
    toz = [Patlama([puf_mesh()], 16, (x, .2, .06), (.6, 1.5), (0, -.5, .7), 1.0, -.1, 2.4, (.7, 1.5), sure=.7, tohum=j) for j, x in enumerate((-.9, 0, .9))]
    c = Kamera(35)

    def kare(t):
        for o, h, a in B:
            k = yumusat((t - a) / .36)
            o.location.z = -h * k
            o.rotation_euler.y = .10 * math.sin(26 * t) * (0 < k < 1)
            o.hide_render = bool(k >= 1)
        k = zipla(t - .66, .55, 1.4) if t > .66 else 0
        tp.location = (0, 1.25, -1.75 * (1 - k))
        for o, x, yy, a in S:
            o.location, o.scale = (x, yy, 0), (max(1e-3, zipla(t - a, .4) if t > a else 0),) * 3
        for o, x, yy, a in am:
            o.location, o.scale = (x, yy, 0), (max(1e-3, zipla(t - a, .4) if t > a else 0),) * 3
        q = 1 - (1 - min(1, t / 1.15)) ** 1.6
        st.ayarla(-TAU * 5 * q)
        z = zipla(t + .16, .4) * (1 - yumusat((t - 1.22) / .22))
        st.kok.location, st.kok.scale = (0, -.35, 1.68), (max(1e-3, z),) * 3
        for i, p in enumerate(toz):
            p.ayarla(t - .34 - .10 * i)
        w = yumusat(t / sure)
        c.bak(np.array([-.25 + .35 * w, -3.75 + .45 * w, 1.62]) + el_titremesi(t, .006) + sarsinti(t, .40, .018), (0, .2, 1.12 - .06 * w))
    return kare


def puf_mesh(renk="#EBD9B4", r=.085):
    y = Yapi()
    for c, k in (((0, 0, 0), 1), ((.7, .1, .1), .7), ((-.6, .2, 0), .75), ((.1, .2, .6), .7)):
        y.kure(k * r, malzeme("puf" + renk, srgb(renk), .9, isima=.12), c=np.array(c) * r, nu=8, nv=12)
    return y.mesh("puf", 60)


# ---------------------------------------------------------------- 5: Sinop'ta doğdu
class Bebek:
    """Kil çanağın içinde kundaklı, ak sakallı, emzikli bebek Diyojen; önü -Y."""

    def __init__(self, ten="#E9B08A"):
        self.kok = kok("bebek")
        y, m, b = Yapi(), malzeme("hel_kil#C8743C", srgb("#C8743C"), .8, leke=.28, leke_olcek=2.4, kabart=(12, .35), isima=.05), malzeme("hel_bant", srgb("#6E2F14"), .8)
        y.donel([(0, .001, .001), (0, .15, .15), (.03, .17, .17), (.16, .25, .25), (.27, .235, .235), (.29, .255, .255), (.315, .255, .255), (.315, .215, .215), (.20, .20, .20), (.15, .001, .001)], m, n=44)
        for z, r in ((.11, .226), (.20, .254)):
            halka(y, r, r, z, .009, b, n=48, m=7)
        y.nesne("canak", 60).parent = self.kok
        self.bas = kok("bas")
        self.bas.parent = self.kok
        y, t, s = Yapi(), malzeme("hel_ten" + ten, srgb(ten), .5), m_sakal()
        y.kure((.185, .165, .172), t, c=(0, 0, .17), nu=18, nv=30)
        for q in (1, -1):
            y.kure((.022, .034, .042), t, c=(.183 * q, .01, .155), nu=8, nv=12)
        for c, r in (((0, -.118, .060), (.115, .052, .058)), ((.072, -.098, .070), (.056, .046, .052)), ((-.072, -.098, .070), (.056, .046, .052)), ((0, -.122, .012), (.072, .042, .046)), ((0, -.118, -.030), (.036, .030, .038))):
            y.kure(r, s, c=c, nu=9, nv=14)
        y.boru(np.array([[0, -.02, .335], [.030, -.035, .375], [.006, -.045, .405], [-.022, -.035, .385]]), [.014, .012, .009, .003], s, n=8)
        k = kumas("#8FC7E8")
        y.kure((.200, .185, .140), k, c=(0, .03, -.03), nu=12, nv=24)
        pm = m_plastik("emzik", "#FF5A6E", .3, isima=.08)          # emzik
        y.kure((.056, .014, .040), pm, c=(0, -.172, .105), nu=9, nv=18)
        halka(y, .024, .024, 0, .007, m_plastik("emzik_h", "#FFD23C", .3, isima=.08), n=24, m=7, M=tas(0, -.196, .100) @ rot("X", .9))
        y.nesne("bas", 60).parent = self.bas
        self.yuz = Yuz(self.bas, (0, -.150, .205), .036, ten, aralik=1.5, iris="#5A3A1E", kas="#F6F2EA", agiz_y=-9)

    def ayarla(self, t):
        self.bas.location = (0, 0, .335 + .012 * math.sin(7 * t))
        self.bas.rotation_euler = (0, .10 * math.sin(6 * t), .16 * math.sin(4 * t))
        self.yuz.ayarla(acik=1.15 * kirp(t, .3, 1.2), bak=(.2 * math.sin(3 * t), 0), gul=.8, agiz=0, kas=.7)


def igne(renk="#E8283C"):
    """Harita iğnesi: ucu orijinde."""
    y = Yapi()
    y.donel([(0, .002, .002), (.12, .030, .030), (.24, .085, .085), (.32, .118, .118), (.40, .112, .112), (.46, .070, .070), (.485, .001, .001)], m_plastik("igne" + renk, renk, .25, isima=.10), n=36)
    y.kure((.052, .052, .052), m_plastik("igne_b", "#FFFFFF", .3, isima=.2), c=(0, -.080, .355), nu=10, nv=18)
    return y.nesne("igne", 60)


def c_dogdu(sure):
    """Haritada Sinop'a iğne düşüyor, yanında sakallı bir bebek beliriyor."""
    hava("#FFF0DC", .60)
    H = Harita((26, 45), (33, 45), 1400)
    en = 3.6
    boy = en * H.h / H.w
    sx, sy = H.oran(35.15, 41.95)
    X, Y_ = sx * en, sy * boy
    ah = malzeme("hel_masa", srgb("#2F6FB5"), .9, leke=.12, leke_olcek=3, kabart=(60, .3))
    y = Yapi()
    y.kutu((-14, -5, -.2), (14, 30, -.012), ah, .01)
    y.nesne("masa", 0)
    o = resimli("harita_sinop", en, boy, m_resim("harita_sinop", .8, isima=.10))
    o.rotation_euler, o.location = (-math.pi / 2, 0, 0), (0, 0, .002)
    ig = igne()
    ad = yazi3("SİNOP", .30, m_plastik("ad_beyaz", "#FFFFFF", .4, isima=.45), .07, .010, kenar=m_plastik("ad_kenar", "#D8202E", .5, isima=.10))
    b = Bebek()
    kv = Patlama([kivilcim_mesh(.013, "#FFD24A", 1.6)], 36, (X, Y_ - .34, .30), (.9, 2.2), (0, -.4, 1), 1.0, 2.6, 1.8, sure=.9)
    toz = Patlama([puf_mesh("#F3E2BC", .05)], 14, (X, Y_, .03), (.5, 1.2), (0, -.2, .5), 1.0, 0, 2.6, sure=.6, tohum=3)
    gunes((.45, .55, -.9), 2.6, "#FFF1D2", .04)
    alan_isigi((-1.3, -1.6, 2.2), (X, Y_, .3), 34, 1.0)
    c = Kamera(35)

    def kare(t):
        a = .44
        k = min(1, max(0, (t - .16) / (a - .16)))
        e = math.exp(-9 * max(0, t - a))
        ig.location, ig.scale = (X, Y_ + .02, 2.0 * (1 - k * k)), (1.25 * (1 + .18 * e * math.sin(40 * (t - a)) * (t > a)),) * 3
        ig.rotation_euler = (.10, 0, 0)
        z = zipla(t - .50, .36) if t > .50 else 0
        ad.location, ad.scale, ad.rotation_euler = (X, Y_ + .36, .80), (max(1e-3, z),) * 3, (-.42, 0, 0)
        z = zipla(t - .80, .42) if t > .80 else 0
        b.kok.location, b.kok.scale = (X, Y_ - .50, .0), (max(1e-3, 1.42 * z),) * 3
        b.ayarla(t)
        kv.ayarla(t - .84)
        toz.ayarla(t - a)
        w, u = yumusat(t / .62), yumusat((t - .55) / .9)
        c.bak(np.array([X * w, Y_ - 3.9 + 1.05 * w + .25 * u, 3.7 - 1.25 * w - .55 * u]) + el_titremesi(t, .006) + sarsinti(t, a, .016), (X * w, Y_ - .55 * (1 - w) - .22 * w, .10 + .22 * u))
    return kare


# ---------------------------------------------------------------- 6: eşyalar
def c_esya(sure):
    """Eşyalarını bir bir fırlatıp ellerini çırpıyor."""
    avlu(sag=-1)
    e = kup_ev()
    e.location = (.05, .75, 0)
    saman(110, (-.8, .8), (-.3, .7))
    A = (.02, .16, .30, .44, .58)                                  # fırlatma anları
    ms = [amfora(.40), tabure(), yastik("#D8503A"), kase(), kandil()]
    V = [(-1.5, -2.6, 2.6), (1.9, -2.0, 2.9), (-.9, -3.0, 2.8), (1.3, -2.8, 2.5), (-1.9, -1.8, 3.0)]
    O = [ekle(bpy.data.objects.new("esya", m)) for m in ms]

    def poz(t):
        k = gecis(t, .74, .88)
        u = max([math.exp(-((t - a - .02) / .055) ** 2) * (1 if i % 2 else -1) for i, a in enumerate(A)], key=abs)
        s, q = max(0, u), max(0, -u)
        el = .07 * math.sin(38 * t) * (t < 1.25)
        return dict(eller=((.26 + .16 * s + .06 * k, (.36 + .10 * s) * (1 - k) + .05 * k, (1.10 + .52 * s) * (1 - k) + (1.24 + el) * k), (.26 + .16 * q + .06 * k, -(.36 + .10 * q) * (1 - k) - .05 * k, (1.10 + .52 * q) * (1 - k) + (1.24 - el) * k)),
                    egim=.10 * (1 - k), bas=(.20 * u, .02 - .08 * k), goz=1.2 * kirp(t, .8) * (1 - .3 * k), agiz=.45 * (1 - k) + .20 * k, gul=.6 + .4 * k, kas=.5, bak=(.6 * u, .2))
    d = Diyojen((0, -.05, 0), ON, .92, poz, otur=False)
    pt = Patlama([saman_teli()], 30, (0, -.1, .9), (1.2, 2.4), (0, -.3, 1), 1.2, 5.0, 1.2, (.7, 1.2), sure=1.2)
    alan_isigi((-1.2, -3, 1.9), (0, 0, 1.0), 40, 1.0)
    c = Kamera(35)

    def kare(t):
        d.ayarla(t)
        for i, (o, a, v) in enumerate(zip(O, A, V)):
            q = t - a
            p0 = np.array([.40 * (1 if i % 2 else -1), -.25, 1.42])
            if q < 0:
                o.location, o.scale = (p0[0], .10 - .02 * i, .62 + .10 * i), (1e-3,) * 3
            else:
                o.location = p0 + np.array(v) * q + [0, 0, -3.4 * q * q]
                o.scale = (min(1.0, .5 + 6 * q) * 1.05,) * 3
                o.rotation_euler = (5 * q + i, 3.4 * q * (1 if i % 2 else -1), 4 * q)
        pt.ayarla(t - .02)
        w = yumusat(t / sure)
        c.bak(np.array([.10 - .16 * w, -3.25 + .38 * w, 1.28]) + el_titremesi(t, .007), (0, 0, 1.00))
    return kare


# ---------------------------------------------------------------- 7: evi bir küp
def c_kup(sure):
    """Akşam oldu: fenerli, bacalı, kapı levhalı küp ev ve kapısında köpeği."""
    hava("#B09BE8", .62)
    gokyuzu("hel_gece", z=3.0)
    zemin("#B98F6E")
    for x, yy, h, t in ((-1.9, 3.6, 3.0, 1), (-2.6, 4.4, 3.4, 2), (2.2, 3.9, 3.1, 3)):
        servi(h, t).location = (x, yy, 0)
    gunes((.5, .75, -.6), .75, "#B9A6FF", .05)
    e = kup_ev()
    e.location = (0, .10, 0)
    saman(90, (-.36, .36), (.16, .60), .24)
    lamba((.02, .85, .98), 34, "#FFB45A", .07)
    d = Diyojen((-.02, .42, .235), ON + .12, .60, lambda t: dict(eller=((.26, .36 + .05 * math.sin(9 * t), 1.52 + .08 * math.sin(9 * t)), (.18, -.26, 1.02)), egim=-.06, bas=(.12, .02 + sakin(t)), goz=1.1 * kirp(t, 1.1), agiz=.30, gul=1.0, kas=.5), ac=.5)
    kp = Hayvan(kopek, (.52, -.42, 0), ON - .45, .80, lambda t: dict(otur=1.0, kuyruk=math.sin(9 * t), agiz=.25, goz_=kirp(t, .5), kulak=.2, bas=(-.30, 0, .10 * math.sin(3 * t)), tasma="#2E7BE0"))
    bc = kok("baca")                                              # baca ve dumanı
    y, m = Yapi(), malzeme("hel_kil#C8743C", srgb("#C8743C"), .8, leke=.28, leke_olcek=2.4, kabart=(12, .35), isima=.05)
    y.donel([(-.12, .085, .085), (.24, .080, .080), (.245, .108, .108), (.30, .108, .108), (.30, .070, .070), (.10, .06, .06)], m, n=26)
    y.nesne("baca", 40).parent = bc
    dm = Ucusan([puf_mesh("#D9CCF2", .06)], 9, (.22, .95, 1.66), (.05, .05, .75), (.6, 1.5), .55, 4)
    ps = Yapi()                                                    # paspas
    ps.kutu((-.34, -.20, 0), (.34, .20, .022), kumas("#8E2F3A"), .01)
    ps.kutu((-.30, -.165, .003), (.30, .165, .0245), kumas("#D8A24A"), .008)
    ps.kutu((-.265, -.135, .005), (.265, .135, .0265), kumas("#8E2F3A"), .008)
    ps = ps.nesne("paspas", 30)
    lv = kok("levha")
    y, ah = Yapi(), malzeme("hel_ahsap", srgb("#9A6232"), .7, leke=.3, leke_olcek=5)
    y.boru(np.array([[0, .05, 0], [0, .05, 1.02]]), .026, ah, n=10)
    y.nesne("direk", 40).parent = lv
    q = resimli("levha_diyojen", .58, .22, m_resim("levha_diyojen", .6, isima=.30), kalin=.03)
    q.parent, q.location, q.rotation_euler = lv, (0, 0, .84), (0, -.04, 0)
    fn = kok("fener")
    y = Yapi()
    y.boru(np.array([[.16, .05, 0], [.16, .05, 1.10], [.10, .03, 1.18], [0, 0, 1.16]]), .022, ah, n=10)
    y.kutu((-.065, -.065, .84), (.065, .065, .86), malzeme("fener_d", srgb("#3A2A22"), .5, metal=.4), .006)
    y.kutu((-.065, -.065, 1.03), (.065, .065, 1.05), malzeme("fener_d", srgb("#3A2A22"), .5, metal=.4), .006)
    y.kure((.048, .048, .085), m_isik("fener_i", "#FFC25A", 2.6), c=(0, 0, .945), nu=12, nv=18)
    y.nesne("fener", 40).parent = fn
    fl = lamba((.84, .20, .92), 0, "#FFB45A", .06)
    alan_isigi((-1.4, -3, 1.6), (0, 0, .7), 26, 1.0, "#FFD9B8")
    c = Kamera(35)

    def kare(t):
        d.ayarla(t)
        kp.ayarla(t)
        dm.ayarla(t + 2, gecis(t, .30, .6))
        for o, yer_, a in ((bc, (.22, .95, 1.30), .20), (lv, (-.62, -.22, 0), .46), (fn, (.84, .30, 0), .74), (ps, (0, -.62, 0), .98)):
            o.location, o.scale = yer_, (max(1e-3, zipla(t - a, .38) if t > a else 0),) * 3
        fl.data.energy = 11 * gecis(t, .78, .95) * (1 + .06 * math.sin(23 * t))
        w = yumusat(t / 1.5)
        c.bak(np.array([-.10 + .10 * w, -2.45 - 1.05 * w, .92 + .16 * w]) + el_titremesi(t, .006), (0, 0, .70 + .12 * w))
    return kare


# ---------------------------------------------------------------- 8: rivayet
def c_friz(sure):
    """Vazo resmi için: küpünde oturan Diyojen ile İskender'in simsiyah gölgeleri (yalnız diyojen_cizim kullanır)."""
    oda_havasi("#FFFFFF", 1.0, "#FFFFFF", .001, .1)
    y = Yapi()
    y.kutu((-9, 4, -9), (9, 4.1, 9), m_isik("friz_ak", "#FFFFFF", 1.0), .01)
    f = y.nesne("friz_fon", 0)
    e = kup_ev()
    e.location, e.rotation_euler = (-.60, 0, 0), (0, 0, math.pi / 2)
    d = Diyojen((-.52, -.1, .10), 0, .74, lambda t: dict(eller=((.55, .10, 1.62), (.10, -.34, 1.05)), egim=-.10, bas=(0, -.05)), parmak=(True, True))
    k = iskender((.86, 0, 0), math.pi, .80, lambda t: dict(eller=((.34, .30, 1.42), (.44, -.20, 1.30)), egim=.05), {"t": .3, "ruz": .30}, asker=True, parmak=(True, True))
    m = mizrak(1.45)
    kp = Hayvan(kopek, (.30, -.1, 0), math.pi, .62, lambda t: dict(otur=1.0))
    kl = kup_ev(.10, .2)
    kl.hide_render = True
    c = Kamera(35)
    kara, kahve = malzeme("friz_kara", srgb("#000000"), 1.0), m_isik("friz_kahve", "#7A7A7A", .5)

    def kare(t):
        d.ayarla(t)
        k.ayarla(t)
        kp.ayarla(t)
        tut(m, k, (.36, .30, .10), (.36, .30, 1.42))
        for o in bpy.data.objects:
            if o.type == "MESH" and o is not f:
                for i in range(len(o.data.materials)):
                    o.data.materials[i] = kahve if o is e else kara
        c.bak((.0, -5.7, .83), (.0, 0, .83))
    return kare


def vazo():
    """Resimli büyük vazo; .kok döner, resmi -Y'ye bakar."""
    k, h = kok("vazo"), 1.62
    y, m, b = Yapi(), malzeme("vazo_kil", srgb("#DE7F3A"), .35, kat=.4, isima=.06), malzeme("vazo_kara", srgb("#1D120E"), .25, kat=.6)
    q = np.array([(0, .19), (.05, .20), (.08, .12), (.14, .20), (.30, .435), (.44, .520), (.60, .520), (.72, .42), (.80, .25), (.86, .165), (.94, .160), (.965, .24), (1.0, .245)])
    z = np.linspace(0, 1, 60)
    r = np.interp(z, q[:, 0], q[:, 1])
    for _ in range(3):
        r[2:-2] = (r[1:-3] + 2 * r[2:-2] + r[3:-1]) / 4
    y.donel([(a * h, c, c) for a, c in zip(z, r)] + [(h, .19, .19), (.9 * h, .12, .12)], m, n=72)
    for a, c in ((.02, .012), (.115, .010), (.27, .018), (.735, .020), (.83, .012), (.985, .012)):
        halka(y, np.interp(a, z, r), np.interp(a, z, r), a * h, c, b, n=70, m=8)
    for s in (1, -1):
        y.boru(np.array([[s * .15, 0, .925 * h], [s * .40, 0, .93 * h], [s * .50, 0, .84 * h], [s * .43, 0, .70 * h]]), .036, b, n=11)
    y.nesne("vazo", 60).parent = k
    z0, z1, A = .27, .73, 2.15

    def fn(u, v, t):
        a, zz = -math.pi / 2 + A * (u - .5), z0 + (z1 - z0) * v
        R = np.interp(zz, z, r) + .005
        return np.stack([R * np.cos(a), R * np.sin(a), zz * h], -1)
    s = Kumas("friz", fn, 70, 30, m_resim("friz", .35, isima=.08, kat=.4))
    s.ayarla(0)
    s.o.parent = k
    return k


def c_rivayet(sure):
    """Dönüp duran vazoda siyah figürler: Diyojen ile İskender."""
    hava("#FFE6C8", .55)
    isinli_fon("#A83A24", "#94301C")
    v = vazo()
    y = Yapi()
    y.kutu((-.42, -.42, -.9), (.42, .42, -.05), malzeme("hel_mermer#F4EAD6", srgb("#F4EAD6"), .75, leke=.08, isima=.10), .03)
    y.kutu((-.52, -.52, -.10), (.52, .52, 0), malzeme("hel_mermer#F4EAD6", srgb("#F4EAD6"), .75, leke=.08, isima=.10), .02)
    y.nesne("kaide", 40)
    alan_isigi((-1.5, -2.6, 2.5), (0, 0, .8), 70, 1.0)
    alan_isigi((1.8, -1.4, 1.2), (0, 0, .8), 26, .8, "#FFC27A")
    tz = Ucusan([kivilcim_mesh(.008, "#FFD98A", 1.4)], 24, (0, -.4, -.2), (.95, .4, 2.0), (.6, 1.4), .3, 5)
    c = Kamera(35)

    def kare(t):
        v.rotation_euler.z = -7.5 * (1 - min(1, t / .50)) ** 2
        tz.ayarla(t + 3)
        w = yumusat(t / sure)
        c.bak(np.array([0, -2.85 + .45 * w, .98]) + el_titremesi(t, .006), (0, 0, .84))
    return kare


# ---------------------------------------------------------------- 9: Büyük İskender
def binici(H, s=.80, yuk=.86, geri=-.03):
    """At matrisinden binicinin 4x4 duruşu (Hayvan.ayarla'dan sonra çağrılır)."""
    def durus(t):
        x, yy, z = H.kok.location
        return tas(x, yy, z) @ rot("Z", H.kok.rotation_euler.z) @ np.diag([*([H.kok.scale[0]] * 3), 1.0]) @ H.ek[0] @ tas(geri, 0, 1.13 - yuk * s) @ np.diag([s, s, s, 1.0])
    return durus


def c_iskender(sure):
    """Şahlanan atın üstünde, pelerini uçuşan Büyük İskender."""
    hava("#FFE9C4", .60)
    isinli_fon("#F6A92B", "#F08F1E", merkez=(0, 3.4, 1.35), n=13, R=8)
    y = Yapi()
    y.kure((2.6, 1.5, .55), malzeme("hel_kaya", srgb("#B07A44"), .9, leke=.3, leke_olcek=2.5, kabart=(4, .8)), c=(0, .1, -.52), nu=16, nv=40)
    y.nesne("kaya", 50)
    h = Hayvan(at, (-.04, 0, .0), ON + .62, 1.0, lambda t: dict(sah=.52 * yumusat((t + .05) / .34) + .05 * math.sin(8 * t), bas=(.10 * math.sin(6 * t), -.10, 0), agiz=.9 * gecis(t, .05, .25), t=t, kuyruk=.8 * math.sin(6 * t), goz_=1.15))
    D = {"t": 0, "ruz": .62}
    k = iskender((0, 0, 0), ON, .80, lambda t: dict(eller=((.24, .20, 1.10), (.16, -.40, 1.72 + .03 * math.sin(9 * t))), egim=.22, bas=(-.35, -.05), goz=1.15 * kirp(t, .7), agiz=.55, gul=.8, kas=.5), D, bacak=False, durus=binici(h))
    bacak_binici().parent = k.o
    m = mizrak(1.9)
    toz = Patlama([puf_mesh("#E9C48C", .075)], 22, (-.25, -.1, .02), (1.0, 2.6), (0, -.6, .7), 1.1, .4, 2.0, (.7, 1.6), sure=1.0)
    kv = Ucusan([kivilcim_mesh(.010, "#FFF0B0", 1.6)], 34, (0, -.5, .1), (1.0, .7, 2.6), (.6, 1.5), .5, 3)
    gunes((.45, .75, -.75), 3.2, "#FFF1D2", .03)
    alan_isigi((-1.6, -3.2, 1.6), (0, 0, 1.2), 60, 1.0)
    c = Kamera(35)

    def kare(t):
        D["t"] = t
        h.ayarla(t)
        k.ayarla(t)
        tut(m, k, (.18, -.40, .80), (.18, -.40, 1.72))
        toz.ayarla(t - .02)
        kv.ayarla(t + 2)
        w = yumusat(t / sure)
        c.bak(np.array([-.25 + .2 * w, -4.05 + .5 * w, .80]) + el_titremesi(t, .007) + sarsinti(t, .30, .014), (.02, 0, 1.27))
    return kare


# ---------------------------------------------------------------- 10: dile benden
def c_dile(sure):
    """İskender kollarını açıyor; altın, taç, üzüm, saray, at bir bir beliriyor."""
    avlu()
    D = {"t": 0, "ruz": .22}

    def poz(t):
        k = gecis(t, .22, .50)
        q = .05 * math.sin(8 * t)
        return dict(eller=((.22 + .06 * k, .30 + .28 * k, 1.05 + .42 * k + q), (.22 + .06 * k, -.30 - .28 * k, 1.05 + .42 * k - q)), egim=.04, bas=(.14 * math.sin(4 * t), .02), goz=1.2 * kirp(t, 1.0), agiz=.25 + .40 * abs(math.sin(9 * t)), gul=1.0, kas=.6)
    k = iskender((0, .10, 0), ON, .98, poz, D)
    A = []
    for i, x in enumerate((-.92, .92)):
        s = iskender((x, 1.10, 0), ON, .90, lambda t, i=i: dict(eller=((.20, .36, 1.18), (.20, -.36, 1.18)), goz=kirp(t, .3 + i), agiz=.1, gul=.5, bas=(0, 0)), D, asker=True)
        A.append((s, mizrak(1.95), 1 if x > 0 else -1))
    H = []
    ks = Yapi()                                                    # tacın yastığı ve sütunu
    ks.donel([(0, .15, .15), (.03, .15, .15), (.05, .115, .115), (.44, .10, .10), (.46, .15, .15), (.50, .15, .15), (.50, .001, .001)], malzeme("hel_mermer#F4EAD6", srgb("#F4EAD6"), .75, leke=.08, isima=.10), n=26)
    tk = kok("tacli")
    ks.nesne("sutun", 40).parent = tk
    q = ekle(bpy.data.objects.new("yastik", yastik("#7B3FE4")))
    q.parent, q.location, q.scale = tk, (0, 0, .55), (.80, .80, .8)
    q = tac_mesh(.125)
    q.parent, q.location, q.rotation_euler = tk, (0, 0, .60), (-.12, 0, 0)
    sr = kok("saray")
    q = tapinak()
    q.parent, q.scale = sr, (.155,) * 3
    uz = kok("uzum")
    q = uzum()
    q.parent, q.scale = uz, (1.05,) * 3
    am = kok("amf")
    q = ekle(bpy.data.objects.new("amf", amfora(.46, "#3D6FB0", "#F0C27A")))
    q.parent = am
    sn = kok("sandik")
    sandik().parent = sn
    H = [(sn, (-.50, -.62, 0), .16, 1.05), (tk, (.54, -.55, 0), .42, 1.0), (uz, (-.72, -.30, 1.42), .66, 1.0), (sr, (.74, -.10, 1.02), .90, 1.0), (am, (.06, -.92, 0), 1.16, .92)]
    y = Yapi()                                                     # saray bir bulutta durur
    for c_, r in (((0, 0, -.10), .20), ((.24, 0, -.09), .15), ((-.24, 0, -.09), .15), ((.40, 0, -.07), .10), ((-.40, 0, -.07), .10)):
        y.kure((r, r * .8, r * .55), m_plastik("bulut_ak", "#FFFFFF", .8, isima=.25), c=c_, nu=10, nv=18)
    y.nesne("bulut", 60).parent = sr
    kv = [Patlama([kivilcim_mesh(.011, "#FFE27A", 1.8)], 22, tuple(np.array(p) + [0, -.15, .30]), (.7, 1.7), (0, -.4, 1), 1.2, 1.8, 2.0, sure=.7, tohum=i) for i, (_, p, _, _) in enumerate(H)]
    alan_isigi((-1.4, -3.2, 2.0), (0, 0, 1.0), 46, 1.0)
    c = Kamera(35)

    def kare(t):
        D["t"] = t
        k.ayarla(t)
        for s, m, y_ in A:
            s.ayarla(t)
            tut(m, s, (.20, .36 * y_, .05), (.20, .36 * y_, 1.18))
        for i, (o, p, a, b) in enumerate(H):
            z = zipla(t - a, .40) if t > a else 0
            sz = .03 * math.sin(3 * t + i) if p[2] > .5 else 0
            o.location, o.scale = (p[0], p[1], p[2] + sz), (max(1e-3, b * z),) * 3
            o.rotation_euler = (0, .06 * math.sin(4 * t + i) * (p[2] > .5), 0)
            kv[i].ayarla(t - a - .03)
        w = yumusat(t / sure)
        c.bak(np.array([-.12 + .24 * w, -3.68 + .28 * w, 1.46]) + el_titremesi(t, .006), (0, 0, 1.13))
    return kare


# ---------------------------------------------------------------- 11-12: cevap
def karsisinda(poz, D, isk, asker_x=(-.66, 1.02), gozluk=True, parmak=(False, False), don=.0, boy=1.0):
    """Güneş İskender'in arkasında: gölgesi öndeki Diyojen'in üstüne düşüyor."""
    hava("#DCEBFF", .60)
    gokyuzu()
    zemin()
    duvar(4.2)
    for x, h, t in ((-2.4, 3.2, 1), (2.6, 3.0, 2)):
        servi(h, t).location = (x, 5.6, 0)
    y = Yapi()
    y.kure((.62, .05, .62), m_isik("gunes_disk", "#FFF3B0", 1.6), c=(.12, 9, 3.05), nu=14, nv=40)
    _yalniz_kamera(y.nesne("gunes_disk", 60))
    h = hale(3.4, "#FFE9A0", .75, 2.2)
    h.location = (.12, 8.8, 3.05)
    gunes((-.02, -.8, -.42), 3.4, "#FFEBC0", .03)
    alan_isigi((-1.0, -3.2, 1.8), (0, 0, .9), 58, 1.2, "#FFF4E6")
    y = Yapi()
    y.kutu((-.62, -1.45, -.002), (.24, -.28, .022), kumas("#C8463A"), .012)
    for yy in (-1.39, -1.31, -.42, -.34):
        y.kutu((-.625, yy, -.001), (.245, yy + .03, .0235), kumas("#F6E2B0"), .004)
    y.nesne("kilim", 30)
    saman(90, (-.9, .6), (-1.2, .0))
    d = Diyojen((-.20, -.58, .02), ON + don, .92, poz, gozluk=gozluk, parmak=parmak)
    k = iskender((.10, .95, 0), ON, 1.06 * boy, isk, D)
    A = []
    for i, x in enumerate(asker_x):
        s = iskender((x, 1.10 + .1 * i, 0), ON, .98 * boy, lambda t, i=i: dict(eller=((.24, .26, 1.02), (.24, -.26, 1.02)), egim=.34 + .02 * math.sin(3 * t + i), bas=(.30 if i == 0 else -.30, .12), goz=1.35 * kirp(t, .4 + .5 * i), agiz=.16, gul=.2, kas=.8, bak=(0, -.5)), D, asker=True)
        A.append(s)
    return d, k, A


def c_cevap(sure):
    """Herkes eğilmiş cevabı bekliyor; Diyojen sakalını sıvazlayıp düşünüyor."""
    D = {"t": 0, "ruz": .20}

    def poz(t):
        s = .035 * math.sin(7.5 * t) * (1 - gecis(t, 1.42, 1.55))
        k = gecis(t, 1.46, 1.66)
        return dict(eller=((.26 + .16 * k, .06 + .20 * k, 1.40 + s + .30 * k), (.12, -.34, .98)), egim=-.14 + .08 * k, bas=(-.16 + .30 * gecis(t, .55, .8) - .14 * k, -.12 + .10 * k), goz=1.05 * kirp(t, .9), bak=(.8 - 1.6 * gecis(t, .55, .75) + .8 * k, .8 - .7 * k), agiz=.05 + .25 * k, gul=.25 + .4 * k, kas=.4 + .5 * k)
    d, k, A = karsisinda(poz, D, lambda t: dict(eller=((.26, .24, 1.04), (.26, -.24, 1.04)), egim=.36 + .015 * math.sin(3 * t), bas=(.05 * math.sin(2 * t), .12), goz=1.3 * kirp(t, .6), agiz=.15 + .1 * abs(math.sin(5 * t)), gul=.8, kas=.9, bak=(0, -.5)))
    d.D["g"] = 1.0
    c = Kamera(35)

    def kare(t):
        D["t"] = t * .5
        for x in (d, k, *A):
            x.ayarla(t)
        w = yumusat(t / sure)
        c.bak(np.array([-.10 + .06 * w, -3.75 + .62 * w, 1.16]) + el_titremesi(t, .006), (0, -.2, .98 - .06 * w))
    return kare


def c_golge(sure):
    """'Gölge etme!' diye bağırınca İskender yana sıçrıyor, güneş yeniden vuruyor."""
    D = {"t": 0, "ruz": .30}

    def poz(t):
        s = abs(math.sin(TAU * 2.6 * (t - .02)))
        q = .012 * math.sin(60 * t) * gecis(t, .04, .12)
        return dict(eller=((.50, .30 + q, 1.52), (.34, -.40, 1.10)), egim=.10, bas=(q, -.10 + q), goz=1.45, bak=(0, .1), agiz=.55 + .45 * s, gul=-.5, kas=-1.1)
    kac = lambda t: gecis(t, .40, .62)
    d, k, A = karsisinda(poz, D, lambda t: dict(eller=((.10, .30 + .36 * kac(t), 1.05 + .75 * kac(t)), (.10, -.30 - .36 * kac(t), 1.05 + .75 * kac(t))), egim=.30 - .50 * kac(t), bas=(0, .05), goz=1.45, agiz=.2 + .7 * kac(t), gul=-.3, kas=1.0), parmak=(True, False), boy=.87)
    d.D["g"] = 1.0
    dm = Patlama([saman_teli()], 34, (-.20, -.75, .06), (.8, 2.0), (0, -.1, 1), 1.6, 4.0, 1.4, (.5, 1.0), sure=.8)
    c = Kamera(35)

    def kare(t):
        D["t"] = t
        q = kac(t)
        k.o.location = (.10 + 1.15 * q, .95, .34 * math.sin(math.pi * q))
        k.o.rotation_euler = (0, .0, ON + .5 * q)
        A[0].o.location.x = -.66 - .75 * q
        A[1].o.location.x = 1.02 + 1.2 * q
        for x in (d, k, *A):
            x.ayarla(t)
        dm.ayarla(t - .06)
        w = yumusat(t / .5)
        c.bak(np.array([-.14, -2.70 + .30 * w, 1.02]) + el_titremesi(t, .006) + sarsinti(t, .05, .020) + sarsinti(t, .42, .016), (-.12, -.3, .90))
    return kare


# ---------------------------------------------------------------- 13: başka ihsan istemem
def c_ihsan(sure):
    """Güneş geri geldi: gözlük takılı, hediyeler kenara; en sonda yine bir gölge."""
    def poz(t):
        k = 1 - gecis(t, .16, .34)                                 # gözlüğü indirir
        e = gecis(t, .62, .76) * (1 - gecis(t, 1.18, 1.34))       # elinin tersiyle iter
        s = .10 * math.sin(20 * t) * e
        a = max(k, e)
        return dict(eller=((-.10 * (1 - a) + .34 * a, .13 + .34 * e + .02 * k, 1.66 - .06 * k - .36 * e + s), (-.10, -.13, 1.66)), egim=-.30 + .05 * e, bas=(.22 * e, .10 + sakin(t)), goz=1.0, agiz=.10 + .45 * abs(math.sin(8 * t)) * gecis(t, .02, .1) * (1 - gecis(t, 1.30, 1.42)), gul=1.0, kas=-.1)
    d = gunes_banyosu(poz)
    kp = Hayvan(kopek, (-.66, -.46, 0), ON + .30, .78, lambda t: dict(otur=1.0, agiz=.30 + .12 * math.sin(6 * t), dil=.5, kuyruk=math.sin(9 * t), goz_=.0, gul=1.0, bas=(.20, -.25, .06 * math.sin(3 * t)), tasma="#2E7BE0"))
    g = golge_adam(1.5)
    gs = GunesK(.165)
    gs.kok.location = (.69, .02, 1.42)
    for o in gs.kok.children_recursive:
        o.visible_shadow = False
    sn = kok("sandik")
    sandik().parent = sn
    tc = tac_mesh(.125)
    am = ekle(bpy.data.objects.new("amf", amfora(.42, "#3D6FB0", "#F0C27A")))
    toz = Patlama([puf_mesh("#EBD9B4", .06)], 16, (.74, -.6, .06), (.7, 1.6), (.7, -.3, .6), 1.0, 0, 2.2, sure=.7)
    c = Kamera(35)

    def kare(t):
        d.D["g"] = 1 - gecis(t, .16, .36)
        d.ayarla(t)
        kp.ayarla(t)
        gs.ayarla(t)
        gs.yuz.ayarla(acik=1.1 * kirp(t, .6), gul=1.0, agiz=.35 + .2 * math.sin(5 * t), kas=.4, bak=(-.4, -.4))
        gs.kok.scale = (max(1e-3, zipla(t + .06, .4)),) * 3
        q = max(0, t - .74)                                       # hediyeler sağdan dışarı kayar
        for o, p, v, w in ((sn, (.78, -.52, 0), 2.2, -.7), (tc, (.62, -1.02, .02), 2.8, 4.0), (am, (.92, -.98, 0), 2.5, 2.4)):
            o.location = (p[0] + v * q * min(1, q / .12), p[1], p[2] + abs(math.sin(9 * q)) * .10 * (q > 0))
            o.rotation_euler = (0, w * q, 0)
        toz.ayarla(t - .76)
        g.o.location.x = 2.7 - 1.31 * gecis(t, sure - .40, sure)
        w = yumusat(t / sure)
        c.bak(np.array([.06, -3.30 + .25 * w, 1.16 - .06 * w]) + el_titremesi(t, .006), (.0, -.3, .84 - .10 * w))
    return kare


CEKIM = {k[2:]: v for k, v in list(globals().items()) if k.startswith("c_")}
if __name__ == "__main__":
    main(CEKIM)
