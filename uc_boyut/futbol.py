"""Futbol sahnelerinin parçaları: Jules Rimet kupası (temsilî), oyuncular, tribün, çim, flama."""
import math

import bpy
import numpy as np

from canli import Govde
from cekimler import nesne
from ev import yuzlu
from kutuphane import kumas
from ortak import m_resim, resimli
from varlik import halka
from yapi import TAU, Yapi, ekle, m_altin, malzeme, rot, srgb, tas


def m_kupa_altin():
    return malzeme("kupa_altin", srgb("#F7B52E"), .24, metal=.72, isima=.17)       # tam metal olursa yeşil/mavi çevreyi yansıtıp yeşile kaçıyor


def rimet_mesh(adim=.0075):
    """Kanatlı zafer tanrıçasının taşıdığı çanak; boyu 1, tabanı z=0, -Y'ye bakar."""
    al, g = m_kupa_altin(), Govde(adim)
    X = "#F0AE3A"
    g.kapsul((0, 0, .225), (0, 0, .47), .050, .036, X, .02)
    for i in range(11):                                            # eteğin kıvrımları
        a = TAU * i / 11 + .2
        g.kapsul((.056 * math.cos(a), .050 * math.sin(a), .205), (.026 * math.cos(a), .024 * math.sin(a), .455), .0145, .008, X, .010)
    g.kapsul((0, 0, .46), (0, -.004, .575), .036, .044, X, .02)
    for s in (1, -1):
        g.elips((.022 * s, -.036, .560), (.021, .017, .020), X, k=.015)
        g.elips((.046 * s, 0, .590), (.028, .026, .024), X, k=.02)
        g.yol([(.060 * s, 0, .592), (.108 * s, -.012, .668), (.084 * s, -.012, .768)], (.0165, .0135, .0105), X, .012)
        for j, (tx, tz, b) in enumerate(((.094, .800, .021), (.142, .785, .022), (.176, .735, .022), (.186, .668, .020), (.170, .605, .017))):       # kanat tüyleri
            P = np.array([[.040, .034, .575 - .008 * j], [.6 * tx, .052, .575 + .52 * (tz - .575)], [tx, .046, tz]]) * [s, 1, 1]
            g.yol(P, (.017, b, .006), X, .007)
    g.kapsul((0, 0, .60), (0, -.006, .640), .0165, .0155, X, .012)
    g.elips((0, -.012, .668), (.028, .032, .036), X, k=.010)
    g.elips((0, .012, .690), (.030, .028, .024), X, k=.010)
    y = Yapi()
    V, F, _ = g.ag()
    y.V.append(V)
    y.F4.append(F + y.n)
    y.U4.append(np.zeros((len(F), 4, 2)))
    y.M4.append(np.full(len(F), y.slot(al)))
    y.n += len(V)
    c = [(.758, .022), (.772, .066), (.800, .106), (.858, .136), (.935, .156), (.952, .172), (.966, .172), (.968, .158), (.950, .146), (.860, .122), (.800, .086), (.790, .002)]
    y.donel([(z, r, r) for z, r in c], al, n=10, M=rot("Z", math.pi / 10))
    for z in (.838, .905):
        halka(y, *([.130 if z < .87 else .1505] * 2), z, .0035, al, n=10, m=6, M=rot("Z", math.pi / 10))
    mavi = malzeme("lapis", srgb("#17379A"), .16, kat=1.0, leke=.45, leke_olcek=14)
    K = rot("Z", math.pi / 8)
    y.donel([(0, .142, .142), (.026, .142, .142), (.032, .128, .128)], al, n=8, M=K, kapak=True)
    y.donel([(.030, .126, .126), (.168, .106, .106)], mavi, n=8, M=K)
    y.donel([(.166, .112, .112), (.176, .120, .120), (.196, .116, .116), (.206, .080, .080), (.214, .060, .060)], al, n=8, M=K, kapak=True)
    for i in range(4):
        y.kutu((-.034, -.1165, .055), (.034, -.098, .140), al, .006, M=rot("Z", i * math.pi / 2) @ tas(0, 0, 0) @ rot("X", -.12) @ tas(0, .008, 0))
    return y.mesh("rimet", 32)


_RM = {}


def rimet(boy=.36, yer=(0, 0, 0)):
    """Kupa nesnesi; tabanı yer'de, boyu boy."""
    if "m" not in _RM:
        _RM["m"] = rimet_mesh()
    o = ekle(bpy.data.objects.new("rimet", _RM["m"]))
    o.scale, o.location = (boy,) * 3, yer
    return o


def forma(renk="#C81E2A", yaka="#FFFFFF"):
    return dict(giysi=kumas(renk, .75), yaka=kumas(yaka, .75))


def tribun(uzak=16.0, en=34.0, boy=17.0, z0=1.4, isima=.55):
    o = resimli("tribun", en, boy, m_resim("tribun", 1, isima=isima))
    o.location, o.rotation_euler = (0, uzak, z0 + boy / 2 * math.cos(.30)), (-.30, 0, 0)
    y = Yapi()
    y.kutu((-en / 2, uzak - boy * .15 - .9, 0), (en / 2, uzak - boy * .15 - .5, z0 + .25), malzeme("duvar_tribun", srgb("#E9E6DD"), .7), .02)
    y.nesne("tribun_duvar", 0)
    return o


def cim(x=(-20, 20), y=(-8, 16), serit=1.6):
    """Şeritli saha çimi."""
    a, b = malzeme("cim_a", srgb("#2E8B3A"), .95, leke=.35, leke_olcek=9, kabart=(60, .8)), malzeme("cim_b", srgb("#3FA64B"), .95, leke=.35, leke_olcek=9, kabart=(60, .8))
    p, i = Yapi(), 0
    u = y[0]
    while u < y[1]:
        p.izgara(np.array([[[x[0], u, 0], [x[0], u + serit, 0]], [[x[1], u, 0], [x[1], u + serit, 0]]], float), (a, b)[i % 2])
        u, i = u + serit, i + 1
    return p.nesne("cim", 0)


class Oyuncu:
    """Sevinen futbolcu: poz(t) → yuzlu ayarları; ayaklar kadraj dışında kalır."""

    def __init__(self, yer, don=0.0, olcek=1.0, poz=None, **kw):
        self.poz, self.kw = poz, {**dict(etek=False, gul=1.0, agiz=.7), **kw}
        self.m, _ = yuzlu(**{**self.kw, **poz(0)})
        self.o = nesne("oyuncu", self.m, yer, don - math.pi / 2, olcek=olcek)
        self.z = yer[2]
        y = Yapi()
        so = kumas("#F4F2EC", .8)
        y.donel([(.975, .170, .210), (.93, .183, .216), (.84, .184, .216), (.76, .166, .204), (.70, .120, .160)], so, n=36)
        for s in (1, -1):
            y.boru(np.array([[0, .092 * s, .90], [.004, .104 * s, .74], [.006, .110 * s, .58]]), [.130, .140, .144], so, n=22)
            y.boru(np.array([[0, .10 * s, .72], [.01, .105 * s, .45], [0, .105 * s, .10]]), [.088, .070, .055], malzeme("ten_bacak", srgb("#E0A57C"), .55), n=16)
        nesne("sort", y.mesh("sort", 50), (0, 0, 0)).parent = self.o

    def ayarla(self, t, zip_=0.0):
        V, uc = yuzlu(yalniz_v=True, **{**self.kw, **self.poz(t)})
        self.m.vertices.foreach_set("co", V.ravel())
        self.m.update()
        self.o.location.z = self.z + zip_
        return uc
