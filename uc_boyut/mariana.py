"""'Everest okyanusun dibinde kaybolur' videosunun çekimleri. Kesitlerde 1 km = 0.1 birim: çukur 1.1, dağ 0.885. Komut düzeni cekimler.py ile aynı."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cekimler import main, nesne  # noqa: E402
from ev import Kisi  # noqa: E402
from gezegen import gezegen, uzay  # noqa: E402
from kutuphane import _yalniz_kamera, duzlem, huzme, kumas, lamba, m_huzme, m_isik, oda_havasi, spot, yumusat  # noqa: E402
from londra import pantolon  # noqa: E402
from okyanus import (Deniz, FenerBaligi, Gosterge, Suru, Varil, balik_mesh, balina, bulutlar, dagci_takimi, dalgic_takimi, dalis_araci, damla_mesh, derinlik_cubugu, everest, flama, fon,  # noqa: E402
                     kabarcik_mesh, kabin, kok, ok_mesh, tekne, toz_mesh, yonelt, zemin_kesit)
from ortak import Patlama, Ucusan, gecis, hale, konfeti_mesh, m_plastik, m_resim, yazi3, zipla  # noqa: E402
from sahne import Kamera, alan_isigi, el_titremesi  # noqa: E402
from yapi import TAU, Yapi, ekle, m_altin, malzeme, srgb  # noqa: E402

ON = -math.pi / 2
S = .10                                                 # kesitlerde 1 km
DERIN, DAG = 11.0 * S, 8.849 * S


def gunes(yon, guc, renk="#FFF0D0", aci=.05):
    from mathutils import Vector
    l = bpy.data.lights.new("gunes", "SUN")
    l.energy, l.angle, l.color = guc, aci, srgb(renk)[:3]
    o = ekle(bpy.data.objects.new("gunes", l))
    o.rotation_euler = Vector(yon).to_track_quat("-Z", "Y").to_euler()
    return o


def gok_perde(renk="#8FD0F7", guc=.9, y=30, z=14):
    g = nesne("gok", _duz(80, 60, malzeme("gok" + renk, srgb(renk), 1, isima=guc)), (0, y, z))
    return _yalniz_kamera(g)


def _duz(en, boy, mat):
    y = Yapi()
    y.izgara(np.array([[[-en / 2, 0, -boy / 2], [-en / 2, 0, boy / 2]], [[en / 2, 0, -boy / 2], [en / 2, 0, boy / 2]]], float), mat)
    return y.mesh("duz", 0)


# ---------------------------------------------------------------- açılış: dağ denize batıyor
def c_batis(sure):
    """Everest denize düşüp batıyor; küçük teknedeki kaptan ağzı açık bakıyor."""
    oda_havasi("#BFE3F7", .75, "#BFE3F7", .004, .3)
    gok_perde("#7CC4F2", .95)
    fon("su_fon", -8.5, 0.35, 5.5, 14, .95)
    d = Deniz(2.4, -1.25, 6.0, -2.3, .055, a0=.14, a1=.80)
    B = 1.62
    ev = everest(B, .92)
    fl = flama(.26, direk=.34)
    fl.kok.parent, fl.kok.location = ev, (0, 0, B)
    bulutlar([(-2.4, 9, 3.1, .8), (2.7, 9, 3.6, 1.0)], isima=.7)
    t_ = tekne(.66)
    kp = Kisi((0, 0, 0), ON, .215, lambda t: dict(eller=((.10, .16, 1.72), (.10, -.16, 1.72)), goz=1.45, agiz=.75 + .2 * math.sin(11 * t), gul=-.3, kas=1.0, bas=(.55, -.12)), giysi=kumas("#F2C230"), sac=None, etek=False)
    pantolon("#2A4272").parent = kp.o
    kp.o.parent, kp.o.location = t_, (.13, 0, .030)
    gunes((.45, .62, -.60), 3.6)
    alan_isigi((-1.5, -3.4, 1.8), (0, 0, .3), 70, 1.4, "#DFF4FF")
    dm = [damla_mesh(.018), damla_mesh(.026), damla_mesh(.012, "#FFFFFF")]
    P1 = Patlama(dm, 190, (0, -.80, .02), (1.6, 4.0), (0, -.15, .8), 1.05, 5.0, .9, (.35, 1.1), 5, 1.25)
    P2 = Patlama(dm, 130, (0, -.72, .02), (1.3, 3.0), (0, -.15, 1), .62, 5.0, .9, (.6, 1.5), 6, 1.1)
    kb = Ucusan([kabarcik_mesh(.030), kabarcik_mesh(.018), kabarcik_mesh(.045)], 60, (0, -.72, -1.55), (.62, .20, 1.45), (.5, 1.4), .75, 5, .3)
    c = Kamera(35)
    BAT = 1.40

    def kare(t):
        g = min(1, max(0, t + .10) / (BAT + .10))
        z = -.92 - .84 * g ** 1.7 - .75 * max(0, t - BAT) ** 1.0
        ev.location = (0, 0, z + .012 * math.sin(26 * t) * (t < BAT))
        ev.rotation_euler = (0, .05 * math.sin(3.2 * t), 2.75 + .20 * t)
        d.A = .050 + .045 * math.exp(-1.6 * t) + .075 * math.exp(-3 * max(0, t - BAT)) * (t > BAT)
        d.ayarla(t * 1.4)
        fl.ayarla(t)
        P1.ayarla(t + .24)
        P2.ayarla(t - BAT)
        kb.ayarla(t)
        x = .62
        h = d.h(x, -.95, t * 1.4)
        t_.location = (x, -.95, h + .02)
        t_.rotation_euler = (.10 * math.sin(4 * t), .16 * math.sin(3.4 * t + 1), math.pi - .30)
        kp.ayarla(t)
        s = yumusat(t / sure)
        v = .02 * math.exp(-5 * max(0, t - BAT)) * (t > BAT) + .012 * math.exp(-5 * t)
        c.bak(np.array([.10 - .16 * s, -4.05 + .24 * s, .42 - .10 * s]) + el_titremesi(t, .010) + [v * math.sin(80 * t), 0, v * math.sin(97 * t)], (0, 0, .02 - .16 * s))
    return kare


# ---------------------------------------------------------------- küre: en derin yer
def c_kure(sure):
    """Dünya dönüp Büyük Okyanus'a geliyor; Mariana'ya raptiye saplanıyor."""
    uzay("#2A3E8C", .34)
    R = .60
    k, g = gezegen("dunya", R, isilti=.9, dolgu=.42)
    k.location = (0, 0, -.02)
    k.rotation_euler = (.12, 0, 0)
    LON, LAT = math.radians(142.2), math.radians(11.35)
    n = np.array([math.cos(LAT) * math.cos(LON), math.cos(LAT) * math.sin(LON), math.sin(LAT)])
    y = Yapi()                                                  # raptiye
    y.donel([(0, .002, .002), (.05, .008, .008), (.17, .010, .010)], malzeme("igne", srgb("#E9EDF4"), .25, metal=.8), n=12)
    y.donel([(.15, .012, .012), (.165, .058, .058), (.20, .050, .050), (.24, .062, .062), (.30, .060, .060), (.33, .036, .036), (.335, .001, .001)], m_plastik("raptiye", "#FF2E3E", .22, isima=.20), n=28)
    ig = y.nesne("igne", 50)
    ig.parent = g
    from mathutils import Matrix
    M0 = yonelt(R * n, n)
    ha = []
    for i in range(3):                                          # yayılan halkalar
        y = Yapi()
        a = np.linspace(0, TAU, 49)
        y.boru(np.stack([.10 * np.cos(a), .10 * np.sin(a), 0 * a + .012], -1), .0055, m_isik("dalga_halka", "#FFE66B", 2.2), n=7)
        o = _yalniz_kamera(y.nesne("halka", 60))
        o.parent, o.matrix_local = g, Matrix(M0)
        ha.append(o)
    alan_isigi((-2.2, -2.6, 2.0), (0, 0, 0), 190, 1.2, "#FFF1D6")
    alan_isigi((2.4, -1.0, -.6), (0, 0, 0), 50, 1.0, "#7FB4FF")
    AN = .50
    c = Kamera(35)

    def kare(t):
        q = 1 - (1 - min(1, t / .55)) ** 3
        g.rotation_euler.z = ON - LON + .27 - 2.6 * (1 - q) + .10 * (t - .55) * (t > .55)
        u = t - AN + .16
        h = max(0, 1 - u / .16) ** 1.0 * .55 if u < .16 else .018 * math.exp(-9 * (u - .16)) * abs(math.sin(26 * (u - .16)))
        ig.matrix_local = Matrix(M0 @ np.block([[np.eye(3), np.array([[0], [0], [h - .02]])], [np.zeros((1, 3)), np.ones((1, 1))]]))
        ig.scale = (1, 1, 1) if u > 0 else (1e-4,) * 3
        for i, o in enumerate(ha):
            p = (t - AN - .16 * i) / .55
            o.scale = (max(1e-4, .3 + 1.9 * p) if 0 < p < 1 else 1e-4,) * 2 + (1,)
        s = yumusat(t / sure)
        c.bak(np.array([.02 * s, -2.75 + .55 * s, .10 + .06 * s]) + el_titremesi(t, .006), (.03 * s, 0, .10 - .02 * s))
    return kare


# ---------------------------------------------------------------- çukurun kesiti
def dip_z(x, y):
    """Deniz tabanı: ortada 11 km'ye inen dik çukur, yanlarda yayla."""
    q = np.clip((np.abs(x + .03 * np.sin(7 * y)) - .50) / .15, 0, 1)
    q = q * q * (3 - 2 * q)
    yy = np.clip((y - .95) / .30, 0, 1)
    k = np.maximum(q, yy * yy * (3 - 2 * yy))
    return -DERIN + k * (.52 + .035 * np.sin(9 * x + 2) + .03 * np.sin(11 * y + 4 * x)) + .008 * np.sin(23 * x) * np.sin(19 * y)


def kesit_sahnesi():
    oda_havasi("#BFE3F7", .72, "#BFE3F7", .004, .3)
    gok_perde("#7CC4F2", .95)
    fon("su_fon", -2.2, .10, 3.4, 9, .72)
    zemin_kesit(dip_z, 1.9, 0.0, 2.4, -2.9)
    d = Deniz(1.9, -.02, 3.3, -DERIN, .012, a0=.20, a1=.66, alt="#0A3F86", taban=lambda x: dip_z(x, 0 * x), sik=2.2)
    derinlik_cubugu(S)
    y = yazi3("KM", .052, m_plastik("cubuk_ak", "#FFFFFF", .4, isima=.35), .010, .0015, kenar=m_plastik("cubuk_kenar", "#10233F", .5))
    y.location = (-.66 + .185, -.05, -10 * S)
    gunes((.40, .70, -.62), 3.2)
    alan_isigi((-1.2, -2.6, 1.4), (0, .4, -.6), 62, 1.2, "#E9F8FF")
    lamba((0, .28, -.72), 2.2, "#8FE6FF", .25)
    bulutlar([(-1.7, 7, 1.55, .5), (1.8, 7, 1.75, .6)], isima=.7)
    return d


def c_cukur(sure):
    """Kesit: tekneden sarkan iskandil çukurun derinliğine iniyor."""
    d = kesit_sahnesi()
    t_ = tekne(.30)
    y = Yapi()
    y.donel([(-.050, .001, .001), (-.040, .020, .020), (0, .022, .022), (.030, .012, .012), (.050, .006, .006)], m_altin(), n=22)
    ag = y.nesne("iskandil", 50)
    y = Yapi()
    y.boru(np.array([[0, 0, 0], [0, 0, -.5], [0, 0, -1.0]]), .0045, m_plastik("ip_beyaz", "#FFFFFF", .5, isima=.5), n=7)
    ip = _yalniz_kamera(y.nesne("ip", 50))
    su = Suru([balik_mesh("#FF8A2A", b=.022), balik_mesh("#FFD23C", "#2A6CFF", b=.020)], 14, (-.55, .55, -.26), (.5, .25, .10), .55, 1, (.8, 1.2), 4)
    kb = Ucusan([kabarcik_mesh(.008), kabarcik_mesh(.012)], 24, (0, .3, -1.05), (.42, .2, .95), (.6, 1.3), .5, 5, .3)
    c = Kamera(35)

    def kare(t):
        d.ayarla(t * 1.5)
        su.ayarla(t)
        kb.ayarla(t)
        h = d.h(0, .3, t * 1.5)
        t_.location, t_.rotation_euler = (.06, .30, h + .008), (0, .06 * math.sin(4 * t), 0)
        z = -.10 - .72 * yumusat((t + .12) / (sure + .1))
        ag.location = (.012 * math.sin(5 * t), .30, z)
        ip.location, ip.scale = (0, .30, .02), (1, 1, abs(z - .06))
        s = yumusat(t / sure)
        c.bak(np.array([.08 - .05 * s, -3.05 + .55 * s, .26 - .22 * s]) + el_titremesi(t, .006), (0, .1, -.50 - .16 * s))
    return kare


def c_dip(sure):
    """Zifiri karanlık dip: iskandil çarpıyor, toz kalkıyor, fener balığı şaşırıyor."""
    oda_havasi("#1E3F86", .30, "#081A3C", .055, .75)
    fon("derin_fon", -3.0, 5.0, 5.0, 12, .85)
    from cekimler import arazi
    arazi(lambda x, y: -.62 + .05 * np.sin(2.1 * x + 1) * np.sin(1.7 * y) + .02 * np.sin(7 * x) * np.sin(6 * y + 1) + .10 * np.clip(y - 1.5, 0, 3), (-3.5, 3.5), (-2.6, 5.0), 90, 90, malzeme("dip_kum", srgb("#8C7F86"), .95, leke=.35, leke_olcek=4, kabart=(24, .8)))
    y = Yapi()
    al = m_altin()
    y.donel([(-.16, .001, .001), (-.13, .075, .075), (0, .082, .082), (.10, .050, .050), (.16, .022, .022), (.19, .022, .022)], al, n=34)
    a = np.linspace(0, TAU, 25)
    y.boru(np.stack([.035 * np.cos(a), 0 * a, .215 + .035 * np.sin(a)], -1), .010, al, n=9)
    y.boru(np.array([[0, 0, .24], [0, 0, 2.0], [0, 0, 5.0]]), .010, m_plastik("ip_beyaz", "#FFFFFF", .5, isima=.4), n=8)
    ag = y.nesne("iskandil", 50)
    fb = FenerBaligi(.30)
    tz = Patlama([kabarcik_mesh(.030), kabarcik_mesh(.05)], 14, (-.30, -.30, -.52), (.4, 1.0), (0, -.2, 1), 1.0, -.6, 1.6, (.6, 1.3), 5, 1.3)
    tb = Patlama([toz_mesh(.13), toz_mesh(.18)], 46, (-.30, -.30, -.56), (.35, 1.15), (0, -.15, .30), 1.1, .10, 2.6, (.5, 1.3), 7, 1.4)
    kr = Ucusan([kabarcik_mesh(.008)], 30, (0, 0, -.6), (.8, .5, 1.9), (.5, 1.2), .15, 9, .3)
    alan_isigi((-1.4, -2.6, 1.6), (0, 0, -.2), 46, 1.0, "#9CC8FF")
    lm = lamba((-.30, -.75, .10), 0, "#FFE2A0", .10)
    AN = .47
    c = Kamera(35)

    def kare(t):
        u = max(0, AN - t)
        z = -.42 + 3.6 * u + (.03 * math.exp(-8 * (t - AN)) * abs(math.sin(24 * (t - AN))) if t > AN else 0)
        ag.location = (-.30, -.30, z)
        ag.rotation_euler.y = .10 * math.sin(6 * t) * (t < AN) + .16 * gecis(t, AN, AN + .12)
        lm.data.energy = 9 * gecis(t, AN - .1, AN + .1)
        tz.ayarla(t - AN)
        tb.ayarla(t - AN)
        kr.ayarla(t)
        s = gecis(t, AN, AN + .14)
        g = 1 - (1 - min(1, max(0, t + .15) / .8)) ** 2
        fb.kok.location = (.46 - .06 * g + .20 * s * math.exp(-3.5 * max(0, t - AN)), -.18, -.06 + .025 * math.sin(3 * t) + .10 * s * math.exp(-4 * max(0, t - AN)))
        fb.kok.rotation_euler = (0, -.10 * s, math.pi + .62 + .05 * math.sin(4 * t))
        fb.ayarla(.12 + .88 * s * (.75 + .25 * math.sin(10 * t)))
        q = yumusat(t / sure)
        v = .014 * math.exp(-6 * max(0, t - AN)) * (t > AN)
        c.bak(np.array([-.06 + .10 * q, -2.62 + .26 * q, .16]) + el_titremesi(t, .008) + [v * math.sin(80 * t), 0, v * math.sin(95 * t)], (.04, 0, .02))
    return kare


# ---------------------------------------------------------------- Everest
def bulut_denizi(z=.0, n=26, renk="#FFF3E6"):
    r = np.random.default_rng(12)
    L = []
    for i in range(n):
        y = r.uniform(-.6, 6.5)
        L.append((r.uniform(-1.6, 1.6) * (1 + .35 * y), y, z + r.uniform(-.16, .05) + .02 * y, r.uniform(.30, .55) * (1 + .12 * y)))
    return bulutlar(L, renk, .22, 9)


def c_dag(sure):
    """Bulutların üstünde Everest; sarı metre şeridi dibinden tepesine açılıyor."""
    oda_havasi("#A9CBF2", .70, "#CFE2F5", .012, .5)
    gok_perde("#6FB4EE", .90)
    B = 2.05
    ev = everest(B, .80)
    ev.location, ev.rotation_euler = (.06, .9, -.95), (0, 0, .35)
    fl = flama(.26, direk=.36)
    fl.kok.location = (.06, .9, B - .95)
    b1 = bulut_denizi(-.72)
    bulutlar([(-.85, -.75, -1.02, .42), (-.30, -.85, -1.12, .44), (.28, -.80, -1.08, .46), (.86, -.70, -1.0, .44), (.0, -1.0, -1.42, .60), (-.75, -.95, -1.42, .60), (.75, -.95, -1.42, .60)], "#FFF3E6", .22, 4)
    y = Yapi()
    y.izgara(np.array([[[-.115, 0, 0], [-.115, 0, 1]], [[.115, 0, 0], [.115, 0, 1]]], float), m_resim("metre_serit", .4, isima=.25))
    se = y.nesne("serit", 0)
    uv = se.data.uv_layers[0].uv
    y = Yapi()                                                  # metrenin gövdesi
    y.kutu((-.17, -.06, -.17), (.17, .10, .13), m_plastik("metre_kutu", "#E2231A", .3), .05)
    y.kutu((-.12, -.075, -.10), (.12, -.05, .07), m_plastik("metre_ak", "#FBFAF5", .4), .02)
    ku = y.nesne("metre", 40)
    x0, y0, z0 = -.52, -.05, -.66
    ku.location = (x0, y0, z0 - .10)
    y = Yapi()
    y.kutu((-.13, -.02, -.012), (.13, .02, .030), malzeme("metre_uc", srgb("#C9D0DA"), .3, metal=.7), .006)
    uc = y.nesne("uc", 40)
    gunes((.55, .55, -.52), 3.8, "#FFE6BE")
    alan_isigi((-1.8, -3.0, 1.2), (0, .5, .2), 90, 1.3, "#DCEBFF")
    pat = Patlama([damla_mesh(.012, "#FFE68A"), damla_mesh(.009, "#FFFFFF")], 40, (x0, y0 - .05, B - .95), (.6, 1.6), (0, -.2, .6), 1.0, 1.5, 1.6, sure=.7)
    c = Kamera(35)
    TEP = B - .95 - z0
    koy = np.array([0, 0, 1, 0, 1, 1, 0, 1], np.float32)

    def kare(t):
        q = 1 - (1 - min(1, max(0, t + .10) / .88)) ** 2.2
        L = max(.02, TEP * q)
        se.location, se.scale = (x0, y0, z0), (1, 1, L)
        uv.foreach_set("vector", np.where(np.arange(8) % 2 == 0, koy, koy * q).astype(np.float32))
        se.data.update()
        uc.location = (x0, y0, z0 + L)
        ku.rotation_euler.y = .05 * math.sin(40 * t) * (q < .995)
        pat.ayarla(t - .80)
        fl.ayarla(t)
        b1.location.x = .10 * t
        s = yumusat(t / sure)
        c.bak(np.array([.02, -3.35 + .24 * s, -.25 + .30 * s]) + el_titremesi(t, .010), (0, .3, .13 + .06 * s))
    return kare


def c_zirve(sure):
    """Dağcı zirveye bayrağı dikiyor, kollarını kaldırıyor; altında bulut denizi."""
    oda_havasi("#A9CBF2", .72, "#CFE2F5", .010, .5)
    gok_perde("#5FA9EC", .92)
    B = 2.6
    ev = everest(B, 1.0, sivri=1.0)
    ev.location, ev.rotation_euler = (0, .15, -B - .30), (0, 0, .9)
    ar = everest(1.7, .9, tohum=9)
    ar.location = (-1.9, 5.5, -1.85)
    ar2 = everest(1.5, 1.0, tohum=14)
    ar2.location, ar2.rotation_euler = (2.3, 6.5, -1.8), (0, 0, 1.2)
    b1 = bulut_denizi(-1.05, 30)
    DIK = .42

    def poz(t):
        s = gecis(t, DIK, DIK + .20)
        i = gecis(t, .0, DIK)
        w = .05 * math.sin(13 * t) * s
        sag = np.array([.30, -.20, 1.62 - .26 * i]) * (1 - s) + np.array([.06, -.40, 1.92 + w]) * s
        sol = np.array([.30, -.02, 1.42 - .26 * i]) * (1 - s) + np.array([.06, .40, 1.92 - w]) * s
        return dict(eller=(tuple(sol), tuple(sag)), goz=.95 + .25 * s, agiz=.12 + .70 * s * (.7 + .3 * math.sin(11 * t) ** 2), gul=1.0, kas=.7 * s, bas=(-.15 * (1 - s) + .10 * math.sin(4 * t) * s, .14 * (1 - s) - .10 * s), egim=.16 * i * (1 - s))
    KO = .56
    a = Kisi((-.10, 0, -.36), ON, KO, poz, giysi=kumas("#E8452C", .6), sac=None, ek=dagci_takimi(), etek=False)
    pantolon("#23305A", "#FFC93C").parent = a.o
    y = Yapi()
    y.kure((.082, .070, .078), kumas("#FFC93C", .7), nu=10, nv=16)
    em = y.mesh("eldiven", 60)
    el = [nesne("eldiven", em) for _ in range(2)]
    fl = flama(.43, direk=1.12, k=1.6)
    bz, me = ("#2E86FF", "#FFFFFF", "#E2231A", "#2FB45A", "#FFD23C"), []       # dua bayrakları
    for r in bz:
        y = Yapi()
        y.izgara(np.array([[[-.045, 0, -.10], [-.045, 0, 0]], [[.045, 0, -.10], [.045, 0, 0]]], float), m_plastik("dua" + r, r, .6, isima=.12))
        me.append(y.mesh("dua", 0))
    P0, P1 = np.array([.27, -.04, .62]), np.array([1.05, .30, -.45])
    u = np.linspace(0, 1, 30)
    yol = P0 + (P1 - P0) * u[:, None] - np.array([0, 0, 1]) * (.30 * u * (1 - u))[:, None]
    y = Yapi()
    y.boru(yol, .004, malzeme("ip", srgb("#F2EFE6"), .9), n=6)
    y.nesne("ip", 50)
    db = [(nesne("dua", me[i % 5], tuple(yol[2 + 3 * i])), i) for i in range(9)]
    gunes((.50, .62, -.50), 3.9, "#FFE6BE")
    alan_isigi((-1.5, -2.6, 1.0), (0, 0, .3), 62, 1.2, "#DCEBFF")
    kr = Ucusan([damla_mesh(.007, "#FFFFFF")], 60, (0, -.3, -.8), (1.0, .8, 2.2), (.5, 1.4), .35, 6, .3, True, -1)
    pat = Patlama(konfeti_mesh(b=.018), 70, (.10, -.12, .55), (1.0, 2.4), (0, -.2, 1), .9, 2.0, 1.5, sure=1.6)
    c = Kamera(35)

    def kare(t):
        a.ayarla(t)
        for o, q in zip(el, a.uc):
            o.location = (-.10 + q[1] * KO, -q[0] * KO, -.36 + q[2] * KO)
            o.scale = (KO * 1.12,) * 3
        i = 1 - (1 - min(1, max(0, t + .05) / (DIK + .05))) ** 2
        fl.kok.location = (.27 - .02 * (1 - i), -.05, -.42 + .34 * (1 - i))
        fl.kok.rotation_euler = (0, .06 * math.sin(30 * (t - DIK)) * math.exp(-6 * max(0, t - DIK)) * (t > DIK) + .10 * (1 - i), 0)
        fl.ayarla(t)
        for o, j in db:
            o.rotation_euler = (.5 * math.sin(9 * t + j), .2 * math.sin(7 * t + 2 * j), .55)
        kr.ayarla(t)
        pat.ayarla(t - DIK)
        b1.location.x = .12 * t
        s = yumusat(t / sure)
        c.bak(np.array([.28 - .34 * s, -2.55 + .20 * s, .34 + .10 * s]) + el_titremesi(t, .010), (.08, 0, .20))
    return kare


# ---------------------------------------------------------------- dağ çukura iniyor
def c_indir(sure):
    """Kocaman bir vinç kancası Everest'i çukura indiriyor."""
    d = kesit_sahnesi()
    g = kok()
    ev = everest(DAG, .60)
    ev.parent = g
    y, ha = Yapi(), malzeme("halat_c", srgb("#2A2E38"), .5, metal=.5)
    KZ = 1.22
    a = np.linspace(0, TAU, 40)
    kus = lambda z, r: np.stack([r * np.cos(a), r * np.sin(a) * .92, 0 * a + z], -1)
    y.boru(kus(.33 * DAG, .285), .014, m_plastik("kusak", "#FFC93C", .5, isima=.1), n=9, basik=1.6)
    for q in (.6, 2.4, 3.9, 5.6):
        p = np.array([.285 * math.cos(q), .262 * math.sin(q), .33 * DAG])
        y.boru(np.array([p, (p + [0, 0, KZ]) / 2 * [1, 1, 1], [0, 0, KZ]]), .006, ha, n=7)
    sr = m_plastik("kanca", "#FFC93C", .3, isima=.05)
    y.kutu((-.075, -.045, KZ + .12), (.075, .045, KZ + .28), sr, .02)
    b = np.linspace(-2.2, 1.35, 24)
    y.boru(np.stack([.055 * np.cos(b), 0 * b, KZ + .045 + .055 * np.sin(b)], -1), .018, malzeme("kanca_c", srgb("#8E99A8"), .3, metal=.8), n=10)
    y.boru(np.array([[0, 0, KZ + .28], [0, 0, KZ + 1.2], [0, 0, KZ + 2.6]]), .012, ha, n=8)
    v = y.nesne("vinc", 50)
    v.parent = g
    dm = [damla_mesh(.009), damla_mesh(.013), damla_mesh(.007, "#FFFFFF")]
    pa = Patlama(dm, 90, (0, .30, .02), (.8, 1.7), (0, -.2, 1), .8, 3.4, 1.0, (.6, 1.4), 5, .9)
    kb = Ucusan([kabarcik_mesh(.010), kabarcik_mesh(.016)], 46, (0, .28, -1.05), (.40, .15, .95), (.6, 1.4), .8, 5, .3)
    c = Kamera(35)

    def kare(t):
        q = float(yumusat((t + .22) / (sure + .12)))
        z = -.30 + (-DERIN + .02 + .30) * q
        g.location, g.rotation_euler = (0, .42, z), (0, .035 * math.sin(6 * t), math.pi + .3 - .3 * q)
        d.A = .012 + .022 * math.exp(-2 * t)
        d.ayarla(t * 1.6)
        pa.ayarla(t + .10)
        kb.ayarla(t)
        s = yumusat(t / sure)
        c.bak(np.array([.05, -3.10 + .16 * s, .34 - .08 * s]) + el_titremesi(t, .006), (0, .1, -.42 - .08 * s))
    return kare


def c_kesit(sure):
    """Everest çukurda duruyor; tepesiyle deniz yüzü arasında 2 km daha su var."""
    d = kesit_sahnesi()
    ev = everest(DAG, .60)
    ev.location, ev.rotation_euler = (0, .42, -DERIN + .02), (0, 0, math.pi)
    fl = flama(.085, direk=.11, k=.42)
    fl.kok.location = (0, .42, -DERIN + .02 + DAG)
    t_ = tekne(.30)
    PZ = -DERIN + .02 + DAG
    kr = m_plastik("iki_ok", "#FF3B30", .3, isima=.55)
    y = Yapi()
    y.kutu((-.017, -.008, 0), (.017, .008, 1), kr, .001)
    go = y.nesne("ok_govde", 0)
    uc = []
    for s in (1, -1):
        y = Yapi()
        y.donel([(0, .048, .048), (.068, .001, .001)], kr, n=20, kapak=True)
        o = y.nesne("ok_uc", 40)
        o.rotation_euler.x = 0 if s > 0 else math.pi
        uc.append(o)
    y = Yapi()                                                  # tepe hizası çizgisi
    for i in range(12):
        y.kutu((-.02 + .034 * i, -.003, -.003), (.0 + .034 * i, .003, .003), kr, .0005)
    cz = y.nesne("hiza", 0)
    ya = yazi3("2 KM", .165, m_plastik("iki_yazi", "#FFFFFF", .3, isima=.45), .030, .004, kenar=m_plastik("iki_ok", "#FF3B30", .3, isima=.55))
    su = Suru([balik_mesh("#FF8A2A", b=.022), balik_mesh("#FFD23C", "#2A6CFF", b=.020)], 12, (.75, .30, -.10), (.35, .10, .035), .45, -1, (.8, 1.2), 6)
    kb = Ucusan([kabarcik_mesh(.008), kabarcik_mesh(.012)], 26, (0, .3, -1.05), (.42, .2, .95), (.6, 1.3), .4, 5, .3)
    c = Kamera(35)
    X, Y = .17, .10
    AN = 1.16

    def kare(t):
        d.ayarla(t * 1.5)
        su.ayarla(t)
        kb.ayarla(t)
        fl.ayarla(t)
        t_.location, t_.rotation_euler = (-.30 + .10 * t, .40, d.h(-.2, .4, t * 1.5) + .008), (0, .05 * math.sin(4 * t), 0)
        q = gecis(t, .34, .78)
        a, b = PZ + .012, PZ + .012 + (-.012 - PZ - .012) * q
        go.location, go.scale = (X, Y, a + .03 * q), (1, 1, max(1e-3, b - a - .06 * q))
        uc[0].location, uc[1].location = (X, Y, b - .068), (X, Y, a + .068)
        for o in uc:
            o.scale = (max(1e-4, q),) * 3
        cz.location, cz.scale = (0, Y, PZ), (max(1e-3, gecis(t, .18, .40)), 1, 1)
        k = zipla(t - AN, .36)
        ya.scale, ya.location, ya.rotation_euler = (k,) * 3, (.47, Y - .03, PZ + .105), (0, .04 * math.sin(7 * t), 0)
        s = yumusat(t / sure)
        c.bak(np.array([.05 + .06 * s, -2.95 + 1.06 * s, .30 - .16 * s]) + el_titremesi(t, .006), (.04 + .08 * s, .1, -.46 + .155 * s))
    return kare


def c_dalgic(sure):
    """Tepedeki dağcı suyun altında: maske, şnorkel, baloncuk; üstünden balina geçiyor."""
    oda_havasi("#4FB4DC", .70, "#1B82B4", .050, .70)
    fon("su_fon", -6.0, 5.2, 6.0, 15, .95)
    B = 2.6
    ev = everest(B, 1.0, sivri=1.0)
    ev.location, ev.rotation_euler = (0, .15, -B - .30), (0, 0, .9)

    def poz(t):
        w = .10 * math.sin(6 * t)
        u = gecis(t, .30, .55)
        return dict(eller=((.16, .42, 1.42 + w), (.16, -.42, 1.42 - w)), goz=1.0 + .45 * u, agiz=.10 + .18 * abs(math.sin(9 * t)), gul=-.3, kas=.9, bas=(.12 * math.sin(3 * t), -.05 - .22 * u), bak=(.15, .9 * u), egim=.03 * math.sin(5 * t))
    KO = .56
    a = Kisi((-.10, 0, -.36), ON, KO, poz, giysi=kumas("#E8452C", .6), sac=None, ek=dalgic_takimi(), etek=False)
    pantolon("#23305A", "#FFC93C").parent = a.o
    y = Yapi()
    y.kure((.082, .070, .078), kumas("#FFC93C", .7), nu=10, nv=16)
    em = y.mesh("eldiven", 60)
    el = [nesne("eldiven", em) for _ in range(2)]
    fl = flama(.43, direk=1.12, k=1.6)
    fl.kok.location = (.27, -.05, -.42)
    ba = balina(1.15)
    sr = Suru([balik_mesh("#FF8A2A", b=.050), balik_mesh("#FFD23C", "#2A6CFF", b=.045), balik_mesh("#FF5D8F", "#FFFFFF", b=.045)], 16, (-1.1, .25, .15), (.7, .45, .45), .95, 1, (.7, 1.2), 5)
    n1 = Ucusan([kabarcik_mesh(.020), kabarcik_mesh(.032), kabarcik_mesh(.014)], 26, (-.20, -.12, .78), (.05, .05, 1.0), (.5, 1.3), .9, 5, .3)
    n2 = Ucusan([kabarcik_mesh(.012), kabarcik_mesh(.020)], 40, (0, .2, -1.0), (1.0, .8, 2.4), (.5, 1.3), .25, 8, .3)
    gunes((.25, .45, -.85), 2.6, "#D8F6FF", .2)
    alan_isigi((-1.5, -2.6, 1.4), (0, 0, .3), 90, 1.2, "#D8F4FF")
    c = Kamera(35)

    def kare(t):
        a.ayarla(t)
        for o, q in zip(el, a.uc):
            o.location = (-.10 + q[1] * KO, -q[0] * KO, -.36 + q[2] * KO)
            o.scale = (KO * 1.12,) * 3
        fl.ayarla(t * .45)
        ba.location = (.95 - 1.10 * t, 1.55, 1.02 + .04 * math.sin(3 * t))
        ba.rotation_euler = (0, .05 * math.sin(3 * t), math.pi + .10)
        sr.ayarla(t)
        n1.ayarla(t)
        n2.ayarla(t)
        s = yumusat(t / sure)
        c.bak(np.array([-.10 + .16 * s, -2.55 + .16 * s, .30]) + el_titremesi(t, .012), (.02, 0, .24))
    return kare


# ---------------------------------------------------------------- basınç
def derin_su(guc=.34):
    oda_havasi("#2A5CB0", guc, "#0A2048", .045, .7)
    fon("derin_fon", -6.0, 4.6, 5.0, 12, .95)


def c_basinc(sure):
    """Sac varil derine indikçe eziliyor, gösterge kırmızıya dayanıyor."""
    derin_su(.42)
    v = Varil(.33, .92)
    g = Gosterge(.235)
    g.kok.location, g.kok.rotation_euler = (.325, -.62, .49), (0, 0, -.10)
    ok = ok_mesh()
    O = [(nesne("ok", ok), np.array([math.cos(q), 0, math.sin(q)]), q) for q in (0, math.pi, -math.pi / 2, .78, math.pi - .78, -.78, math.pi + .78)]
    n = Ucusan([kabarcik_mesh(.014), kabarcik_mesh(.024), kabarcik_mesh(.036)], 46, (0, 0, -1.2), (.75, .4, 2.6), (.5, 1.3), .55, 5, .3)
    EZ = (.46, .92, 1.36, 1.74)
    pt = [Patlama([kabarcik_mesh(.020), kabarcik_mesh(.034)], 26, (0, -.2, 0), (.7, 1.7), (0, -.2, .6), 1.2, -1.0, 1.8, (.5, 1.3), 5 + i, .9) for i in range(4)]
    alan_isigi((-1.6, -2.6, 1.9), (0, 0, 0), 150, 1.0, "#FFEBCB")
    alan_isigi((1.8, -.8, -.8), (0, 0, 0), 60, .8, "#4F9CFF")
    kl = lamba((0, -1.2, .2), 0, "#FF3A2A", .3)
    c = Kamera(35)

    def kare(t):
        k = 0
        for i, e in enumerate(EZ):
            u = t - e
            if u > 0:
                k += (.20, .24, .26, .30)[i] * (1 - math.exp(-26 * u) * math.cos(40 * u))
            pt[i].ayarla(u)
        v.ayarla(min(1.05, k))
        z = .06 * max(0, 1 - t / .5)
        v.o.location, v.o.rotation_euler = (-.10, 0, -.10 + z + .015 * math.sin(3 * t)), (.12 * math.sin(2 * t), .10 + .10 * k, .55 * t)
        g.ayarla(min(1, .05 + .95 * min(1, max(0, t) / 1.80) ** 1.1) + .012 * math.sin(60 * t))
        s_ = max([math.exp(-7 * (t - e)) for e in EZ if t > e] or [0])
        for o, d, q in O:
            r = .50 - .13 * k + .05 * math.sin(11 * t) - .05 * s_
            o.location = np.array([-.10, -.10, -.10]) + d * r * [1, 1, 1.35]
            o.rotation_euler = (0, -q + math.pi, 0)
            o.scale = (.80,) * 3
        kl.data.energy = 26 * s_
        n.ayarla(t)
        w = yumusat(t / sure)
        c.bak(np.array([.06, -2.72 + .24 * w, .10]) + el_titremesi(t, .008) + [.016 * s_ * math.sin(83 * t), 0, .016 * s_ * math.sin(97 * t)], (.03, 0, .06))
    return kare


def c_bin(sure):
    """Solda bir küp, sağa bin küp yağıyor: 1.000 kat."""
    derin_su(.46)
    duzlem("yer", (-6, 6), (-4, 5), -.60, malzeme("bin_yer", srgb("#1F4C96"), .6, leke=.15, leke_olcek=2))
    A, G = .072, .0055
    ren = ("#FFC93C", "#FFB52E", "#FF9F2A", "#FFD75E")
    r = np.random.default_rng(3)
    K = []
    for k in range(10):
        y = Yapi()
        for i in range(10):
            for j in range(10):
                m = m_plastik("kup" + ren[r.integers(4)], ren[r.integers(4)], .35, isima=.06)
                p = np.array([(i - 4.5) * A, (j - 4.5) * A, 0])
                y.kutu(p + [-A / 2 + G, -A / 2 + G, G], p + [A / 2 - G, A / 2 - G, A - G], m, .008)
        o = y.nesne("kat", 30)
        K.append(o)
    y = Yapi()
    y.kutu((-A / 2 + G, -A / 2 + G, G), (A / 2 - G, A / 2 - G, A - G), m_plastik("kup#FF4B3E", "#FF4B3E", .35, isima=.15), .008)
    tek = y.nesne("tek", 30)
    X = .20
    dn = .42
    bl = nesne("balik", balik_mesh("#FF8A2A", b=.075))
    ya = yazi3("1", .16, m_plastik("bin_yazi", "#FFFFFF", .3, isima=.35), .03, .004, kenar=m_plastik("bin_kenar", "#10233F", .5))
    yb = yazi3("1.000", .20, m_plastik("bin_yazi", "#FFFFFF", .3, isima=.35), .035, .005, kenar=m_plastik("bin_kenar2", "#E2231A", .4, isima=.2))
    tz = Patlama([kabarcik_mesh(.018), kabarcik_mesh(.030)], 50, (X, -.45, -.55), (.6, 1.6), (0, -.3, .5), 1.2, -.6, 1.8, (.5, 1.3), 5, 1.1)
    n = Ucusan([kabarcik_mesh(.012), kabarcik_mesh(.020)], 34, (0, .2, -.9), (.8, .5, 2.4), (.5, 1.3), .3, 5, .3)
    alan_isigi((-1.7, -2.8, 2.3), (0, 0, 0), 170, 1.0, "#FFF0D6")
    alan_isigi((1.9, -.6, 1.4), (0, 0, 0), 70, .8, "#5AA0FF")
    c = Kamera(35)
    T0, DT = -.02, .034

    def kare(t):
        son = T0 + 9 * DT + .17
        for k, o in enumerate(K):
            u = t - (T0 + k * DT)
            z = -.60 + k * A
            h = max(0, 1.5 - .5 * 95 * max(0, u) ** 2) if u >= 0 else 1.5
            o.location, o.rotation_euler = (X, 0, z + h), (0, 0, dn)
            o.scale = (1, 1, 1) if u >= 0 else (1e-4,) * 3
        q = t - son
        s_ = math.exp(-7 * q) if q > 0 else 0
        tek.location, tek.rotation_euler = (-.50, -.42, -.60 + .05 * abs(math.sin(18 * q)) * s_), (0, 0, .5)
        ya.location = (-.50, -.46, -.40 + .05 * abs(math.sin(18 * q)) * s_)
        kk = zipla(q, .34)
        yb.scale, yb.location, yb.rotation_euler = (kk,) * 3, (X, -.40, .30 + .012 * math.sin(6 * t)), (0, .04 * math.sin(8 * t), 0)
        bl.location, bl.rotation_euler = (-.50, -.42, -.12 + .02 * math.sin(4 * t) + .05 * s_), (0, -.10 - .35 * gecis(t, son, son + .2), -.35 + .20 * math.sin(15 * t))
        tz.ayarla(q)
        n.ayarla(t)
        w = yumusat(t / sure)
        c.bak(np.array([-.10 + .16 * w, -2.90 + .26 * w, .16]) + el_titremesi(t, .008) + [.022 * s_ * math.sin(83 * t), 0, .022 * s_ * math.sin(97 * t)], (.0, 0, -.20))
    return kare


# ---------------------------------------------------------------- 1960
def c_inis(sure):
    """Çelik küreli dalış aracı karanlığa iniyor."""
    derin_su(.34)
    a = dalis_araci(.92)
    g = kok()
    a.parent = g
    hz = []
    for x in (-.20, .26):
        h = huzme((x * .92, -.075, -.20), (x * 1.25, -.60, -1.75), .05, .95, m_huzme("arac_isik", "#FFF2C4", .75, 1.3))
        h.parent = a
        hz.append(h)
    n = Ucusan([kabarcik_mesh(.012), kabarcik_mesh(.020), kabarcik_mesh(.030)], 60, (0, .1, -1.3), (.75, .4, 2.8), (.5, 1.3), 1.1, 5, .3)
    sr = Suru([balik_mesh("#7FE6FF", "#2A6CFF", b=.040)], 12, (1.2, .5, -.5), (.5, .3, .35), .9, -1, (.7, 1.2), 5)
    alan_isigi((-1.6, -2.8, 2.0), (0, 0, 0), 150, 1.0, "#CFE4FF")
    alan_isigi((1.8, -.6, .8), (0, 0, 0), 60, .8, "#FFD9A0")
    lamba((.04, -.70, -.45), 3.0, "#FFE39A", .1)
    c = Kamera(35)

    def kare(t):
        s = yumusat(t / sure)
        g.location = (0, 0, .40 - .46 * float(s) + .012 * math.sin(4 * t))
        g.rotation_euler = (0, .10 - .06 * float(s) + .03 * math.sin(3 * t), -.42 + .20 * float(s))
        n.ayarla(t)
        sr.ayarla(t)
        c.bak(np.array([.0, -2.62 + .22 * s, .10]) + el_titremesi(t, .008), (0, 0, -.02))
    return kare


def c_ilk(sure):
    """Kürenin penceresinde iki kâşif: dibe varıyorlar, camdan fener balığıyla göz göze geliyorlar."""
    derin_su(.36)
    from cekimler import arazi
    arazi(lambda x, y: -.86 + .05 * np.sin(2.1 * x + 1) * np.sin(1.7 * y) + .02 * np.sin(7 * x) * np.sin(6 * y + 1) + .10 * np.clip(y - 1.5, 0, 3), (-3.5, 3.5), (-2.6, 5.0), 90, 90, malzeme("dip_kum", srgb("#8C7F86"), .95, leke=.35, leke_olcek=4, kabart=(24, .8)))
    g = kok()
    R = .66
    kabin(R).parent = g
    y, tu, ak = Yapi(), m_plastik("batiskaf_t", "#F0572A", .35), m_plastik("batiskaf", "#F4F2EA", .35)
    y.donel([(-2.4, .80, .80), (2.4, .80, .80)], ak, n=60, M=np.array([[0, 0, 1.0, 0], [0, 1, 0, .25], [-1, 0, 0, 1.36], [0, 0, 0, 1]]))
    y.donel([(-.50, .806, .806), (.50, .806, .806)], tu, n=60, M=np.array([[0, 0, 1.0, 0], [0, 1, 0, .25], [-1, 0, 0, 1.36], [0, 0, 0, 1]]))
    y.nesne("govde", 60).parent = g
    AN, GOR = .30, 1.30

    def kasif(yan, f):
        def p(t):
            s, q = gecis(t, AN, AN + .18), gecis(t, GOR, GOR + .12)
            w = .06 * math.sin(14 * t + f) * s * (1 - q)
            e1, e2 = np.array([.24, .20, 1.40 + .22 * s + w]), np.array([.24, -.20, 1.40 + .22 * s - w])
            (e1 if yan > 0 else e2)[1:] = (.10 * yan, 1.36 + .04 * s)
            return dict(eller=(tuple(e1 + [0, 0, .06 * q]), tuple(e2 + [0, 0, .06 * q])), goz=1.0 + .45 * q, agiz=.12 + .60 * s * (1 - q) * (.7 + .3 * math.sin(11 * t + f) ** 2) + .65 * q, gul=1.0 - 1.4 * q, kas=.4 * s + .6 * q,
                        bas=(-.18 * yan * (1 - q) + .55 * q + .06 * math.sin(5 * t + f), -.02), bak=(.2 * yan * (1 - q) + .9 * q, 0))
        return p
    KO = .70
    A = []
    for x, yan, f, sac, giy, bi in ((-.195, 1, 0, "#3A2618", "#2F6FC2", None), (.195, -1, 1.6, "#C9A25A", "#3E9A5A", None)):
        k = Kisi((x, .02, -1.62 * KO - .045), ON, KO, kasif(yan, f), giysi=kumas(giy), yaka=kumas("#F2EFE6"), sac=sac, biyik=bi, etek=False)
        k.o.parent = g
        A.append(k)
    li = lamba((0, -.18, .34), 5.5, "#FFD9A0", .06)
    li.parent = g
    fb = FenerBaligi(.21)
    tb = Patlama([toz_mesh(.16), toz_mesh(.22)], 60, (0, -.25, -.78), (.6, 1.7), (0, -.15, .22), 1.2, .10, 2.4, (.6, 1.4), 7, 1.9)
    n = Ucusan([kabarcik_mesh(.012), kabarcik_mesh(.020)], 40, (0, .2, -1.0), (.8, .8, 2.4), (.5, 1.3), .30, 5, .3)
    alan_isigi((-1.7, -2.8, 1.6), (0, 0, 0), 110, 1.0, "#CFE4FF")
    alan_isigi((1.8, -1.2, .8), (0, 0, 0), 50, .8, "#FFD9A0")
    c = Kamera(35)

    def kare(t):
        z = .34 * max(0, 1 - max(0, t) / AN) ** 1.4 if t < AN else .02 * math.exp(-7 * (t - AN)) * abs(math.sin(20 * (t - AN)))
        g.location = (0, 0, z + .02)
        g.rotation_euler.y = .02 * math.sin(3 * t)
        for k in A:
            k.ayarla(t)
        tb.ayarla(t - AN)
        n.ayarla(t)
        q = gecis(t, GOR - .45, GOR)
        w = gecis(t, GOR, GOR + .14)
        fb.kok.location = (.98 - .40 * q + .05 * w * math.exp(-4 * max(0, t - GOR)), -.72, -.36 + .02 * math.sin(4 * t))
        fb.kok.rotation_euler = (0, -.08 * w, math.pi - .55)
        fb.ayarla(.08 + .92 * w * (.8 + .2 * math.sin(12 * t)))
        s = yumusat(t / sure)
        v = .016 * math.exp(-6 * max(0, t - AN)) * (t > AN)
        c.bak(np.array([-.04 + .10 * s, -2.80 + .24 * s, .10]) + el_titremesi(t, .008) + [v * math.sin(80 * t), 0, v * math.sin(97 * t)], (.02, 0, .08))
    return kare


CEKIM = {k[2:]: v for k, v in list(globals().items()) if k.startswith("c_")}

if __name__ == "__main__":
    main(CEKIM)
