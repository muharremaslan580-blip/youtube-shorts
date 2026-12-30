"""Bal dünyası: tombul arı, cam bal kavanozu, akan bal, petek duvarı; bozulan yiyecekler, aç mikroplar, su damlası, Mısır mezarı ve kâşifi."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from karakter import Kollar, Yuz  # noqa: E402
from kutuphane import kumas  # noqa: E402
from okyanus import _ozel, kok  # noqa: E402
from ortak import m_plastik, m_resim  # noqa: E402
from varlik import Kumas, _ara, _dag, halka  # noqa: E402
from yapi import TAU, Yapi, _dugum, _karisim, _mat, ekle, malzeme, rot, srgb, tas  # noqa: E402

SARI, KOYU = "#FFC61A", "#3A2412"


# ---------------------------------------------------------------- malzemeler
def m_bal(ad="bal", acik="#FFBE22", koyu="#C86400", isima=.36, puruz=.07):
    """İçinden ışık geçiyormuş gibi duran bal: ortası açık, kenarı koyu kehribar."""
    def kur(nt, b, tc):
        f = _dugum(nt, "ShaderNodeLayerWeight")
        f.inputs[0].default_value = .52
        c = _karisim(nt, f.outputs["Facing"], srgb(acik), srgb(koyu))
        nt.links.new(c, b.inputs["Base Color"])
        nt.links.new(c, b.inputs["Emission Color"])
    return malzeme("m_" + ad, srgb(acik), puruz, kat=1.0, isima=isima, kur=kur)


def m_saydam(ad, renk="#EAF7FF", taban=.05, ken=.60, us=2.4, guc=1.0):
    """Kenarı parlayan ince cam ya da zar."""
    def kur(nt, out):
        f = _dugum(nt, "ShaderNodeLayerWeight")
        f.inputs[0].default_value = .45
        em, tr, mx = (_dugum(nt, "ShaderNode" + k) for k in ("Emission", "BsdfTransparent", "MixShader"))
        em.inputs["Color"].default_value, em.inputs["Strength"].default_value = srgb(renk), guc
        nt.links.new(_mat(nt, "ADD", taban, _mat(nt, "MULTIPLY", ken, _mat(nt, "POWER", f.outputs["Facing"], us)), clamp=True), mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return _ozel(f"saydam_{ad}{renk}{taban}{ken}", kur)


def golgesiz(o):
    o.visible_shadow = o.visible_diffuse = False
    return o


# ---------------------------------------------------------------- arı
class Ari:
    """Tombul arı: ortası orijinde, yarıçapı r, yüzü -Y. ayarla(t, ...) kanat, el ve yüz; .kok taşınır/döndürülür."""

    def __init__(self, r=.24, goz_=.235, kas=KOYU):
        self.kok, self.ic, self.r = kok("ari"), kok("ari_ic"), r
        self.ic.parent = self.kok
        y, s, k = Yapi(), m_plastik("ari_sari", SARI, .42, isima=.12), m_plastik("ari_koyu", KOYU, .45)
        B = [(-1.0, -.80, s), (-.80, -.56, k), (-.56, -.30, s), (-.30, -.06, k), (-.06, 1.0, s)]
        for a, b, m in B:
            z = np.linspace(a, b, 26 if b == 1.0 else 9)
            q = np.sqrt(np.clip(1 - z ** 2, 1e-6, 1))
            sis = 1.012 if m is k else 1.0
            y.donel([(r * c, .98 * r * e * sis, .88 * r * e * sis) for c, e in zip(z, q)], m, n=44)
        y.donel([(-1.30 * r, .001, .001), (-1.12 * r, .055 * r, .055 * r), (-.95 * r, .12 * r, .12 * r)], k, n=16, M=tas(0, .10 * r, 0))
        for q in (1, -1):                                          # duyarga ve ayak
            y.boru(_ara([(q * .24 * r, -.10 * r, .90 * r), (q * .34 * r, -.18 * r, 1.25 * r), (q * .56 * r, -.30 * r, 1.42 * r)], 6), _dag([.055 * r, .045 * r, .035 * r], 13), k, n=9)
            y.kure(.105 * r, k, c=(q * .58 * r, -.31 * r, 1.44 * r), nu=10, nv=16)
            y.kure((.13 * r, .17 * r, .10 * r), k, c=(q * .30 * r, -.22 * r, -.98 * r), nu=9, nv=14)
        y.nesne("ari", 60).parent = self.ic
        self.kanat = []
        for q in (1, -1):
            y = Yapi()
            y.kure((.60 * r, .035 * r, .36 * r), m_saydam("kanat", "#DDF4FF", .42, .5, 2.0), c=(q * .62 * r, 0, .10 * r), nu=14, nv=30, M=rot("Y", -q * .62))
            y.kure((.40 * r, .030 * r, .24 * r), m_saydam("kanat", "#DDF4FF", .42, .5, 2.0), c=(q * .42 * r, .03 * r, -.02 * r), nu=12, nv=26, M=rot("Y", q * .10))
            o = golgesiz(y.nesne("kanat", 60))
            o.parent, o.location = self.ic, (q * .45 * r, .62 * r, .42 * r)
            self.kanat.append((o, q))
        self.yuz = Yuz(self.ic, (0, -.80 * r, .36 * r), goz_ * r, SARI, aralik=1.12, iris="#7A4A1E", kas=kas, yanak="#FF8E5A", egim=.10, agiz_x=.20)
        self.kol = Kollar(self.ic, .075 * r, KOYU, "#FFFFFF", 1.25)

    def ayarla(self, t, sag=(1.15, -.55, -.20), sol=(-1.15, -.55, -.20), ps="acik", pg="acik", ucus=1.0, **yuz):
        """sag/sol: ekranın sağındaki ve solundaki el (r katı); yuz: Yuz.ayarla seçenekleri."""
        r = self.r
        self.ic.location = (0, 0, .07 * r * ucus * math.sin(9 * t))
        self.ic.rotation_euler = (0, .05 * ucus * math.sin(6 * t), 0)
        for o, q in self.kanat:
            a = .55 * math.sin(TAU * 10.3 * t) * ucus
            o.rotation_euler = (.25, -q * a * .5, q * (.35 + a))
        self.yuz.ayarla(**{**dict(acik=1.1, gul=.9, agiz=.3), **yuz})
        self.kol.ayarla([((.88 * r, -.18 * r, -.10 * r), tuple(r * np.array(sag)), (.05 * r, -.05 * r, -.14 * r), ps), ((-.88 * r, -.18 * r, -.10 * r), tuple(r * np.array(sol)), (-.05 * r, -.05 * r, -.14 * r), pg)])


# ---------------------------------------------------------------- kavanoz ve bal
KAV = [(0, .001), (0, .88), (.025, .955), (.08, 1.0), (.70, 1.0), (.79, .945), (.86, .82), (.885, .79), (1.0, .79)]


class Kavanoz:
    """Cam bal kavanozu: tabanı z=0. dolu: balın yüksekliği (h katı). .kok .kapak (kapat/ac ile)."""

    def __init__(self, r=.34, h=.80, dolu=.80, etiket="etiket_bal", kapak=True, renk="#E8283C", mat=None):
        self.kok, self.r, self.h, self.dolu = kok("kavanoz"), r, h, dolu
        z, q = np.array([a for a, _ in KAV]), np.array([b for _, b in KAV])
        y = Yapi()
        y.donel([(a * h, max(.001, b * r), max(.001, b * r)) for a, b in KAV], m_saydam("kav", "#F2FBFF", .035, .62, 2.6), n=64)
        halka(y, .80 * r, .80 * r, h, .018 * r / .34, m_saydam("kav_agiz", "#FFFFFF", .35, .6, 1.5), n=56, m=8)
        o = golgesiz(y.nesne("cam", 60))
        o.parent = self.kok
        y = Yapi()
        zz = np.linspace(.018, dolu, 40)
        P = [(a * h, .955 * r * np.interp(a, z[1:], q[1:]), .955 * r * np.interp(a, z[1:], q[1:])) for a in zz]
        R = P[-1][1]
        y.donel([(.018 * h, .001, .001)] + P + [(dolu * h + .004, .97 * R, .97 * R), (dolu * h - .006, .90 * R, .90 * R), (dolu * h - .008, .001, .001)], mat or m_bal(), n=64)
        self.bal = y.nesne("bal", 60)
        self.bal.parent = self.kok
        y = Yapi()                                                 # camdaki parlama
        for a0, z0, z1, g, k in ((-2.32, .16, .72, .060, .55), (-2.10, .30, .66, .022, .45)):
            y.boru(np.stack([np.array([1.004 * r * math.cos(a0), 1.004 * r * math.sin(a0), zq * h]) for zq in np.linspace(z0, z1, 9)]), _dag([.002, g * r / .34 * .5, g * r / .34 * .5, .002], 9), m_saydam("parlama", "#FFFFFF", k, .2, 1.0), n=8, basik=.3)
        golgesiz(y.nesne("parlama", 60)).parent = self.kok
        if etiket:
            a, z0, z1 = 1.95, .22 * h, .62 * h

            def fn(u, v, t):
                b = -math.pi / 2 + a * (u - .5)
                return np.stack([1.012 * r * np.cos(b), 1.012 * r * np.sin(b), z0 + (z1 - z0) * v], -1)
            k = Kumas("etiket", fn, 40, 12, m_resim(etiket, .55, isima=.16))
            k.ayarla(0)
            k.o.parent = self.kok
        self.kapak = None
        if kapak:
            self.kapak = kok("kapak")
            y, m = Yapi(), m_plastik("kapak" + renk, renk, .3, isima=.08)
            R = .86 * r
            y.donel([(0, .97 * R, .97 * R), (.0, R, R), (.105 * h, R, R), (.128 * h, .95 * R, .95 * R), (.132 * h, .001, .001)], m, n=56)
            for i in range(30):
                b = TAU * i / 30
                y.boru(np.array([[1.005 * R * math.cos(b), 1.005 * R * math.sin(b), .012 * h], [1.005 * R * math.cos(b), 1.005 * R * math.sin(b), .100 * h]]), .030 * R, m, n=7)
            y.nesne("kapak", 40).parent = self.kapak
            self.kapak.parent = self.kok
            self.kapat()

    def kapat(self, p=1.0, yan=1, don=0.0):
        """p: 1 kapalı, 0 kalkıp yana kaymış."""
        q = 1 - p
        self.kapak.location = (yan * .95 * self.r * q ** 1.3, -.10 * q, .885 * self.h + .42 * self.h * math.sin(math.pi * min(1, q * .62)))
        self.kapak.rotation_euler = (0, yan * .85 * q, don)


class Akan:
    """Yukarıdan akan bal: z1'den z0'a inen, kıvrılan ip."""

    def __init__(self, r=.05, z0=0.0, z1=1.5, mat=None):
        def fn(u, v, t):
            z, a = z0 + (z1 - z0) * v, TAU * u
            q = r * (.72 + .55 * v ** 2 + .10 * np.sin(9 * v - 7 * t)) * (1 + .7 * np.exp(-(v / .05) ** 2))
            x = .22 * r * np.sin(5 * v + 5 * t) * (1 - v)
            return np.stack([x + q * np.cos(a), q * np.sin(a), z], -1)
        self.k = Kumas("akan_bal", fn, 26, 40, mat or m_bal())
        self.o = self.k.o

    def ayarla(self, t):
        self.k.ayarla(t)


def damla(r=.05, mat=None, k=2.3):
    """Ucu yukarıda damla; ortası yuvarlak kısmın merkezinde."""
    y = Yapi()
    b = np.linspace(-math.pi / 2 + 1e-3, .62, 18)
    P = [(r * math.sin(a), r * math.cos(a), r * math.cos(a)) for a in b]
    z0, w0 = P[-1][0], P[-1][1]
    P += [(z0 + (k * r - z0) * q, max(.0008, w0 * (1 - q) ** 1.35), max(.0008, w0 * (1 - q) ** 1.35)) for q in np.linspace(.12, 1, 9)]
    y.donel(P, mat or m_bal(), n=28)
    return y.mesh("damla", 60)


def bal_kasigi(L=.95, balli=True):
    """Ahşap bal kaşığı; topuzu orijinde, sapı +Z."""
    y, m = Yapi(), malzeme("kasik_ahsap", srgb("#C98A4A"), .6, leke=.3, leke_olcek=8)
    y.boru(np.array([[0, 0, .10], [0, 0, L * .6], [0, 0, L]]), [.018, .016, .022], m, n=12)
    P = []
    for i in range(7):
        z = -.12 + .036 * i
        R = .085 * math.sqrt(max(.12, 1 - ((z - 0) / .14) ** 2))
        P += [(z, .55 * R, .55 * R), (z + .006, R, R), (z + .022, R, R), (z + .028, .55 * R, .55 * R)]
    y.donel([(-.128, .001, .001)] + P + [(.135, .016, .016)], m, n=30)
    if balli:
        y.kure((.090, .090, .125), m_saydam("kasik_bal", "#FFAA12", .62, .38, 1.4, .95), nu=14, nv=26)
    return y.nesne("kasik", 50)


def petek_duvar(x=2.2, z=(-1.2, 3.6), y0=2.2, r=.24, tohum=3, renk=("#FFB21E", "#FFC643", "#F79F12", "#FFBB33")):
    """Altıgen petek duvarı, yüzü -Y."""
    y, rr, ic = Yapi(), np.random.default_rng(tohum), m_plastik("petek_ic", "#E07F00", .5, isima=.14)
    ms = [m_plastik("petek" + c, c, .55, isima=.16) for c in renk]
    dx, dz, j, zz = 1.5 * r, math.sqrt(3) * r, 0, z[0]
    for i in range(int(2 * x / dx) + 1):
        X = -x + i * dx
        for j in range(int((z[1] - z[0]) / dz) + 2):
            Z, d = z[0] + dz * (j + .5 * (i % 2)), rr.uniform(0, .10)
            M = tas(X, y0 - d, Z) @ rot("X", math.pi / 2)
            y.donel([(-.30, .97 * r, .97 * r), (0, .97 * r, .97 * r), (.012, .93 * r, .93 * r), (.012, .78 * r, .78 * r), (-.05, .74 * r, .74 * r)], ms[rr.integers(0, 4)], n=6, M=M)
            y.donel([(-.045, .76 * r, .76 * r), (-.045, .001, .001)], ic, n=6, M=M)
    return y.nesne("petek", 25)


def masa_ustu(renk="#B9743A", y1=1.4, x=3.0):
    y = Yapi()
    m = malzeme("hel_masa_ust" + renk, srgb(renk), .5, leke=.28, leke_olcek=3.2, kat=.2)
    n = 7
    for i in range(n):
        a = -1.6 + (y1 + 1.6) * i / n
        y.kutu((-x, a, -.10), (x, a + (y1 + 1.6) / n - .012, 0), m, .008)
    return y.nesne("masa_ust", 30)


# ---------------------------------------------------------------- bozulan yiyecekler (asama: 0 taze, 1 bayat, 2 küflü)
def _kuf(y, noktalar, r, tohum=2):
    k = [malzeme("kuf%d" % i, srgb(c), .95, kabart=(60, .8), isima=.04) for i, c in enumerate(("#6FA08A", "#9CC2A6", "#E6EFE2", "#4E7F6C"))]
    q = np.random.default_rng(tohum)
    for p, n in noktalar:
        p, n = np.array(p, float), np.array(n, float)
        for i in range(9):
            d = q.normal(size=3)
            d -= n * (d @ n)
            b = r * q.uniform(.35, .8)
            y.kure(b, k[i % 4], c=p + d * r * .55 + n * b * .2, nu=7, nv=10)


def elma(asama=0, r=.17):
    y, k = Yapi(), ("#E4202C", "#A8482A", "#6A4024")[asama]
    a = np.linspace(0, math.pi, 30)
    s = (1.0, .95, .84)[asama]
    m = malzeme("elma%d" % asama, srgb(k), (.18, .45, .8)[asama], kat=(.8, .2, 0)[asama], leke=(.10, .4, .45)[asama], leke_olcek=9, kabart=None if asama == 0 else (9, .4 * asama), isima=.05)
    P = [(r * s * (.93 * math.cos(b) - .16 * math.exp(-(b / .42) ** 2) + .06), max(.001, r * s * math.sin(b) * (1.06 - .10 * math.cos(b) * -1)), max(.001, r * s * math.sin(b) * (1.06 + .10 * math.cos(b)))) for b in a]
    y.donel(P[::-1], m, n=36, M=tas(0, 0, .82 * r * s))
    y.boru(np.array([[0, 0, 1.55 * r * s], [.02, 0, 1.85 * r * s], [.05, 0, 2.02 * r * s]]), [.010, .009, .011], malzeme("elma_sap", srgb("#5B3A1E"), .8), n=8)
    if asama < 2:
        y.kure((.075, .008, .034), m_plastik("elma_yaprak%d" % asama, ("#54B83A", "#8A8A3A")[asama], .5), c=(.085, 0, 1.92 * r * s), nu=8, nv=16, M=tas(0, 0, 0))
    else:
        _kuf(y, [((-.09, -.10, .20), (-.5, -.7, .5)), ((.11, -.08, .13), (.7, -.6, .2))], .055)
    return y.mesh("elma", 60)


def kurtcuk():
    """Elmadan çıkan güleç kurtçuk; -Y'ye bakar."""
    y, m = Yapi(), m_plastik("kurt", "#B6E04A", .4, isima=.12)
    P = _ara([(0, .02, -.03), (.01, -.03, .06), (.05, -.05, .12), (.06, -.07, .18)], 6)
    y.boru(P, _dag([.030, .034, .034, .040], len(P)), m, n=14)
    y.kure(.048, m, c=(.06, -.075, .195), nu=12, nv=20)
    for s in (1, -1):
        y.kure(.017, malzeme("goz_ak", srgb("#FCFBF5"), .15, kat=.6), c=(.06 + .021 * s, -.112, .208), nu=8, nv=12)
        y.kure(.008, malzeme("goz_kara", srgb("#17130F"), .12, kat=.8), c=(.06 + .021 * s, -.127, .208), nu=7, nv=10)
    return y.mesh("kurt", 60)


def ekmek(asama=0, b=.40):
    """Dik duran tost dilimi, yüzü -Y, tabanı z=0."""
    from ortak import sekil3
    a = np.linspace(-.35, math.pi + .35, 26)
    ust = [(b * (.50 * math.cos(q)), b * (.72 + .30 * math.sin(q))) for q in a]
    P = [(-.43 * b, 0), (.43 * b, 0), (.45 * b, .52 * b)] + ust + [(-.45 * b, .52 * b)]
    P = np.array(P)
    kb, ic = (("#C47A34", "#FBE8BE"), ("#9A6230", "#E3CD98"), ("#6F4A2C", "#B9AE84"))[asama]
    k = kok("ekmek")
    o = sekil3([P], malzeme("ekmek_kabuk%d" % asama, srgb(kb), .8, leke=.2, leke_olcek=7), .10, .02)
    o.parent = k
    c = P.mean(0)
    o = sekil3([(P - c) * [.88, .88] + c], malzeme("ekmek_ic%d" % asama, srgb(ic), .95, kabart=(34, .7), leke=.12, leke_olcek=16), .108, .012)
    o.parent = k
    if asama:
        y = Yapi()
        N = [((-.10, -.06, .30), (0, -1, 0)), ((.09, -.06, .15), (0, -1, 0))] + ([((.10, -.06, .33), (0, -1, 0)), ((-.09, -.06, .10), (0, -1, 0)), ((0, -.06, .22), (0, -1, 0))] if asama == 2 else [])
        _kuf(y, [((p[0] * b / .4, p[1], p[2] * b / .4), n) for p, n in N], .050 if asama == 2 else .030, 5)
        y.nesne("kuf", 60).parent = k
    return k


def peynir(asama=0, b=.36):
    """Delikli peynir dilimi; kesik yüzü -Y, tabanı z=0."""
    y, r = Yapi(), ("#FFCF3A", "#D9B04A", "#A79A5E")[asama]
    m = malzeme("peynir%d" % asama, srgb(r), .5, leke=(.05, .2, .35)[asama], leke_olcek=6, isima=.08)
    h = .60 * b
    V = [(-b * .60, -.12, 0), (b * .60, -.12, 0), (b * .52, .20, 0), (-b * .60, -.12, h), (b * .60, -.12, h * .82), (b * .52, .20, h * .82)]
    y.ucgen(V, [[0, 2, 1], [3, 4, 5], [0, 1, 4], [0, 4, 3], [1, 2, 5], [1, 5, 4], [2, 0, 3], [2, 3, 5]], m)
    d = malzeme("peynir_delik%d" % asama, srgb(("#E3A516", "#A8822E", "#6E6638")[asama]), .7)
    for x, z, q in ((-.30, .30, .13), (.05, .55, .10), (.28, .26, .15), (-.05, .16, .07), (-.38, .70, .08), (.42, .60, .07)):
        y.kure((q * b, .012, q * b), d, c=(x * b, -.121, z * h / .82), nu=9, nv=18)
    if asama == 2:
        _kuf(y, [((-.10, -.13, .17), (0, -1, 0)), ((.12, -.13, .05), (0, -1, 0)), ((.02, .02, .20), (0, 0, 1))], .055, 9)
    return y.mesh("peynir", 20)


def sinek(b=.022):
    y = Yapi()
    k = malzeme("sinek", srgb("#1B1D22"), .4)
    y.kure((1.3 * b, .8 * b, .8 * b), k, nu=8, nv=12)
    y.kure(.62 * b, k, c=(1.4 * b, 0, .2 * b), nu=8, nv=12)
    for s in (1, -1):
        y.kure(.28 * b, m_plastik("sinek_goz", "#E23A3A", .3), c=(1.75 * b, .38 * b * s, .38 * b), nu=6, nv=8)
        y.kure((.9 * b, .5 * b, .05 * b), m_saydam("kanat", "#DDF4FF", .42, .5, 2.0), c=(-.3 * b, .8 * b * s, .8 * b), nu=6, nv=12)
    return y.mesh("sinek", 60)


# ---------------------------------------------------------------- mikroplar ve damla
class Mikrop:
    """tur: "basil" | "kok" | "mantar". Ayağı z=0, yüzü -Y, boyu ≈ 2.2·r."""

    def __init__(self, tur="kok", renk="#7AD13C", r=.20, sapka=None):
        self.kok, self.ic, self.r, self.tur = kok("mikrop"), kok("mikrop_ic"), r, tur
        self.ic.parent = self.kok
        y, m = Yapi(), m_plastik("mik" + renk, renk, .32, isima=.14)
        koyu_ = "#%02X%02X%02X" % tuple(int(int(renk[i:i + 2], 16) * .68) for i in (1, 3, 5))
        k, yuz_z, kr = m_plastik("mik" + koyu_, koyu_, .4, isima=.08), 1.20, renk
        if tur == "kok":
            y.kure((r, .92 * r, r), m, c=(0, 0, 1.05 * r), nu=22, nv=36)
            q = np.random.default_rng(7)
            for i in range(40):                                    # yumrular
                z = 1 - 2 * (i + .5) / 40
                a = i * 2.399963
                d = np.array([math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z])
                if d[1] < -.35 and abs(d[0]) < .72 and -.55 < d[2] < .72:
                    continue
                y.boru(np.array([d * .92 * r, d * 1.18 * r]) + [0, 0, 1.05 * r], [.05 * r, .04 * r], k, n=7)
                y.kure(.085 * r * q.uniform(.8, 1.2), k, c=d * 1.22 * r + [0, 0, 1.05 * r], nu=7, nv=10)
        elif tur == "basil":
            z = np.linspace(-1, 1, 30)
            P = [(r * (1.25 + 1.20 * c), .74 * r * (1 - abs(c) ** 4.5) ** .5 + .001, .70 * r * (1 - abs(c) ** 4.5) ** .5 + .001) for c in z]
            y.donel(P, m, n=36)
            for i in range(56):                                    # kirpikler
                a, c = i * 2.399963, -.92 + 1.84 * (i + .5) / 56
                R = .72 * r * (1 - abs(c) ** 4.5) ** .5
                d = np.array([math.cos(a), math.sin(a), 0])
                if d[1] < -.55 and c > -.35:
                    continue
                p = d * R + [0, 0, r * (1.25 + 1.20 * c)]
                y.boru(np.array([p, p + d * .16 * r + [0, 0, -.05 * r], p + d * .26 * r + [0, 0, -.14 * r]]), [.028 * r, .022 * r, .008 * r], k, n=5)
            yuz_z = 1.62
        else:
            kr = "#FFF0D2"
            t = m_plastik("mantar_govde", kr, .6, isima=.10)
            y.donel([(0, .001, .001), (0, .56 * r, .52 * r), (.10 * r, .66 * r, .60 * r), (.50 * r, .64 * r, .58 * r), (1.25 * r, .56 * r, .52 * r), (1.30 * r, .001, .001)], t, n=34)
            a = np.linspace(0, math.pi / 2, 16)
            y.donel([(1.12 * r, .30 * r, .30 * r), (1.08 * r, 1.02 * r, .98 * r)] + [(1.16 * r + 1.02 * r * math.sin(b), max(.001, 1.16 * r * math.cos(b)), max(.001, 1.10 * r * math.cos(b))) for b in a], m, n=46)
            b_ = m_plastik("mantar_benek", "#FFFFFF", .6, isima=.16)
            for x, z in ((-.62, .42), (.05, .62), (.66, .40), (-.18, .22), (.36, .20), (-.86, .14)):
                yy = -math.sqrt(max(.01, 1 - (x / 1.16) ** 2 - (z / 1.02) ** 2)) * 1.10
                d = np.array([x / 1.16 ** 2, yy / 1.1 ** 2, z / 1.02 ** 2])
                d /= np.linalg.norm(d)
                y.kure((.17 * r, .06 * r, .15 * r), b_, c=(x * r, yy * r, (1.16 + z) * r), nu=9, nv=16)
            yuz_z = .74
        if tur != "mantar":
            for s in (1, -1):
                y.kure((.24 * r, .30 * r, .12 * r), k, c=(s * .38 * r, -.10 * r, .08 * r), nu=9, nv=14)
        y.nesne("mikrop", 60).parent = self.ic
        on, ax = {"kok": (.84, .24), "basil": (.66, .42), "mantar": (.55, .42)}[tur]
        self.yuz = Yuz(self.ic, (0, -on * r, yuz_z * r), (.23 if tur != "mantar" else .19) * r, kr, aralik=1.12, iris="#C22A2A" if tur != "mantar" else "#5A3A8E", kas="#241418", agiz_x=ax)
        self.kol = Kollar(self.ic, .075 * r, koyu_ if tur != "mantar" else kr, "#FFFFFF", 1.2)
        self.om = {"kok": (.90, 1.0), "basil": (.68, 1.05), "mantar": (.56, .62)}[tur]

    def ayarla(self, t, sag=(1.35, -.4, 1.1), sol=(-1.35, -.4, 1.1), ps="acik", pg="acik", kuru=0.0, zip_=0.0, egik=0.0, **yuz):
        """kuru: 0-1 suyu çekilmiş, büzülmüş."""
        r = self.r
        self.ic.location = (0, 0, zip_)
        self.ic.scale = ((1 - .34 * kuru) * (1 + .03 * math.sin(8 * t)), 1 - .34 * kuru, (1 - .20 * kuru) * (1 - .03 * math.sin(8 * t)))
        self.ic.rotation_euler = (0, egik + .06 * math.sin(5 * t), 0)
        self.yuz.ayarla(**{**dict(acik=1.0, gul=.8, agiz=.4, kizgin=.6, dis=True), **yuz})
        x, z = self.om
        self.kol.ayarla([((x * r, -.10 * r, z * r), tuple(r * np.array(sag)), (.06 * r, -.05 * r, -.10 * r), ps), ((-x * r, -.10 * r, z * r), tuple(r * np.array(sol)), (-.06 * r, -.05 * r, -.10 * r), pg)])


class SuDamlasi:
    """Yüzlü su damlası; ayağı z=0."""

    def __init__(self, r=.12):
        self.kok, self.r = kok("su"), r
        o = ekle(bpy.data.objects.new("damla", damla(r, m_plastik("su_damlasi", "#2FA8F5", .10, isima=.22), 2.5)))
        o.parent, o.location = self.kok, (0, 0, r)
        y = Yapi()
        y.kure((.10 * r, .03 * r, .26 * r), m_plastik("su_parlak", "#FFFFFF", .2, isima=.6), c=(-.52 * r, -.78 * r, 1.45 * r), nu=8, nv=12, M=np.eye(4))
        y.nesne("parlak", 60).parent = self.kok
        self.yuz = Yuz(self.kok, (0, -.86 * r, 1.12 * r), .23 * r, "#2FA8F5", aralik=1.15, iris="#123A6B", kas="#0E3E77", yanak="#FF9AB0", agiz_x=.1)
        self.kol = Kollar(self.kok, .085 * r, "#1C86D1", "#FFFFFF", 1.15)

    def ayarla(self, t, sag=(1.5, -.4, .7), sol=(-1.5, -.4, .7), **yuz):
        r = self.r
        self.yuz.ayarla(**{**dict(acik=1.1, gul=-.4, agiz=.15, kas=.3, kizgin=-.8), **yuz})
        self.kol.ayarla([((.86 * r, -.1 * r, .95 * r), tuple(r * np.array(sag)), (.05 * r, 0, -.1 * r)), ((-.86 * r, -.1 * r, .95 * r), tuple(r * np.array(sol)), (-.05 * r, 0, -.1 * r))])


class Peroksit:
    """H₂O₂ molekülü: iki kırmızı oksijen, iki beyaz hidrojen, boks eldivenleri. Ortası orijinde."""

    def __init__(self, r=.17):
        self.kok, self.r = kok("h2o2"), r
        y, o, h, b = Yapi(), m_plastik("oksijen", "#F0323C", .2, isima=.16), m_plastik("hidrojen", "#FFFFFF", .2, isima=.22), m_plastik("bag", "#C9CED8", .3)
        for s in (1, -1):
            y.kure(r, o, c=(s * .80 * r, 0, 0), nu=20, nv=32)
            y.kure(.62 * r, h, c=(s * 1.55 * r, 0, 1.12 * r), nu=16, nv=26)
            y.boru(np.array([[s * .9 * r, 0, .2 * r], [s * 1.5 * r, 0, 1.0 * r]]), .20 * r, b, n=10)
        y.nesne("molekul", 60).parent = self.kok
        self.yuz = [Yuz(self.kok, (s * .80 * r, -.80 * r, .18 * r), .25 * r, "#F0323C", aralik=1.1, iris="#3A2412", agiz_x=.1) for s in (-1, 1)]
        self.g = []
        for s in (-1, 1):
            y, m = Yapi(), m_plastik("boks", "#2E6BE0", .28, isima=.10)
            y.kure((.46 * r, .52 * r, .46 * r), m, nu=14, nv=24)
            y.kure((.18 * r, .24 * r, .26 * r), m, c=(-s * .40 * r, .05 * r, .16 * r), nu=10, nv=16)
            y.donel([(0, .30 * r, .30 * r), (.26 * r, .34 * r, .34 * r)], m_plastik("boks_b", "#FFFFFF", .5, isima=.1), n=22, M=tas(0, .42 * r, 0) @ rot("X", -math.pi / 2))
            e = y.nesne("eldiven", 60)
            e.parent = self.kok
            self.g.append(e)

    def ayarla(self, t, sol=(-2.3, -.9, -.5), sag=(2.3, -.9, -.5), **yuz):
        r = self.r
        for e, p in zip(self.g, (sol, sag)):
            e.location = tuple(r * np.array(p))
        for f in self.yuz:
            f.ayarla(**{**dict(acik=1.1, gul=.7, agiz=.3, kizgin=.8, kas=.1), **yuz})


# ---------------------------------------------------------------- Mısır
def misir_kupu(h=.62, renk="#D89A5A", bant="#1F6FB5", altin="#F0B030", tohum=1):
    """Ağzı bezle bağlı bal küpü; tabanı z=0."""
    k, y = kok("misir_kup"), Yapi()
    m, b, a = malzeme("mk" + renk, srgb(renk), .8, leke=.25, leke_olcek=5, kabart=(14, .4), isima=.05), m_plastik("mk_b" + bant, bant, .5, isima=.05), malzeme("hel_altin0.55", srgb("#F0B030"), .26, metal=.55, isima=.10)
    q = [(0, .001), (0, .16), (.04, .19), (.30, .30), (.62, .38), (.78, .36), (.88, .27), (.93, .235), (1.0, .245), (1.0, .18)]
    z = np.linspace(0, 1, 40)
    r = np.interp(z, [c for c, _ in q[1:-1]], [d for _, d in q[1:-1]])
    r[1:-1] = (r[:-2] + 2 * r[1:-1] + r[2:]) / 4
    y.donel([(0, .001, .001)] + [(c * h, d * h, d * h) for c, d in zip(z, r)] + [(h, .17 * h, .17 * h), (.8 * h, .15 * h, .15 * h)], m, n=48)
    R = lambda c: float(np.interp(c, z, r)) * h
    for c, w, mm in ((.50, .016, a), (.56, .030, b), (.62, .014, a), (.80, .016, b)):
        halka(y, R(c) + .001, R(c) + .001, c * h, w * h, mm, n=52, m=8, basik=1.2)
    for i in range(16):
        t = TAU * i / 16
        y.kure((.020 * h, .008 * h, .030 * h), a if i % 2 else b, c=(0, -R(.71) - .002, .71 * h), nu=7, nv=10, M=rot("Z", t))
    y.nesne("misir_kup", 50).parent = k
    kp, y, bz = kok("bez"), Yapi(), malzeme("bez", srgb("#EADBB6"), .95, leke=.15, leke_olcek=7, kabart=(50, .5))
    t = np.linspace(0, TAU, 61)
    y.izgara(np.stack([np.stack([d * h * (1 + k_ * np.sin(9 * t)) * np.cos(t), d * h * (1 + k_ * np.sin(9 * t)) * np.sin(t), c * h + 0 * t], -1) for c, d, k_ in ((.86, .335, .10), (.915, .27, .05), (.955, .262, .01), (1.03, .255, .0), (1.075, .19, .0), (1.09, .09, 0), (1.092, .001, 0))]), bz)
    halka(y, .270 * h, .270 * h, .945 * h, .016 * h, malzeme("ip", srgb("#9A6232"), .9), n=44, m=8)
    y.nesne("bez", 60).parent = kp
    kp.parent = k
    return k, kp


def lahit():
    """Ayakta duran altın-lacivert lahit; tabanı z=0, boyu ≈ 2.0, yüzü -Y. Döner: (kök, yüzü)."""
    k, y = kok("lahit"), Yapi()
    a, l, t = malzeme("lahit_altin", srgb("#EDAF33"), .30, metal=.45, isima=.10), m_plastik("lahit_mavi", "#1E4FA8", .35, isima=.06), m_plastik("lahit_turkuaz", "#1FB5B0", .4, isima=.06)
    P = np.array([(0, .001, .001), (0, .25, .19), (.10, .28, .21), (.55, .30, .22), (1.02, .37, .25), (1.28, .43, .26), (1.42, .40, .25), (1.50, .30, .23), (1.56, .24, .21)])
    z = np.linspace(0, 1.56, 60)
    rx, ry = np.interp(z, P[1:, 0], P[1:, 1]), np.interp(z, P[1:, 0], P[1:, 2])
    y.donel([(0, .001, .001)] + list(zip(z, rx, ry)), a, n=48)
    for i, c in enumerate(np.arange(.16, 1.02, .115)):
        halka(y, np.interp(c, z, rx) + .002, np.interp(c, z, ry) + .002, c, .022, (l, t)[i % 2], n=52, m=8)
    for i, c in enumerate((1.30, 1.355, 1.41)):                    # gerdanlık
        halka(y, np.interp(c, z, rx) + .004, np.interp(c, z, ry) + .006, c, .022, (t, l, t)[i], n=52, m=8)
    for s in (1, -1):                                              # çapraz kollar, asa ve kamçı
        y.boru(_ara([(s * .37, -.10, 1.20), (s * .20, -.27, 1.10), (-s * .12, -.31, 1.20)], 6), .046, a, n=12)
        y.kure(.056, a, c=(-s * .13, -.32, 1.215), nu=10, nv=16)
        y.boru(np.array([[-s * .13, -.35, 1.06], [-s * .15, -.355, 1.24], [-s * .19, -.33, 1.42]]), .016, l, n=8)
    H = tas(0, -.03, 1.73)
    y.kure((.165, .150, .185), a, nu=18, nv=30, M=H)
    for i, q in enumerate(np.linspace(-1.0, 1.0, 17)):            # nemes başlığı
        c = 1.74 + .215 * q
        w = .235 * math.sqrt(max(.02, 1 - max(0, q) ** 2)) + .05 * max(0, -q)
        halka(y, w, .175 * math.sqrt(max(.05, 1 - max(0, q) ** 2)), c, .018, (a, l)[i % 2], n=44, m=7, M=tas(0, .055, 0))
    y.kure((.225, .165, .215), l, c=(0, .065, 1.745), nu=16, nv=30)
    y.boru(np.array([[0, -.17, 1.60], [0, -.20, 1.50], [0, -.21, 1.43]]), [.030, .026, .018], l, n=10)
    for s in (1, -1):                                              # sürmeli göz uçları
        y.boru(np.array([[s * .085, -.165, 1.765], [s * .115, -.150, 1.768], [s * .150, -.120, 1.755]]), [.011, .010, .005], l, n=7)
    y.kure((.020, .026, .034), a, c=(0, -.182, 1.715), nu=9, nv=14)
    y.boru(_ara([(0, -.15, 1.90), (0, -.22, 1.95), (0, -.20, 2.02)], 5), .022, a, n=9)
    y.nesne("lahit", 55).parent = k
    yz = Yuz(k, (0, -.150, 1.762), .040, "#EDAF33", aralik=1.45, iris="#2A1A10", kas="#1E4FA8", agiz_y=-2.35, agiz_x=.75, agiz_b=.8)
    return k, yz


def mumya_ek(ten="#E9DDBF"):
    """Sargı bezleri: gövde, baş ve sarkan uçlar."""
    from kutuphane import GV

    def ek(y, G, B):
        m, k = malzeme("sargi", srgb(ten), .95, leke=.12, leke_olcek=9, kabart=(50, .4)), malzeme("sargi_k", srgb("#CDBE98"), .95)
        for i in range(12):
            z = .93 + .042 * i
            a, b = np.interp(z, GV[:, 0], GV[:, 1]), np.interp(z, GV[:, 0], GV[:, 2])
            halka(y, a + .008, b + .008, 0, .019, (m, k)[i % 2], n=36, m=7, M=G @ tas(0, 0, z) @ rot("X", .10 * (-1) ** i) @ rot("Y", .06 * (-1) ** i))
        for i in range(20):
            z = .05 + .044 * i
            halka(y, .163, .201, 0, .020, (k, m)[i % 2], n=34, m=6, M=tas(0, 0, z) @ rot("X", .09 * (-1) ** i) @ rot("Y", .05 * (-1) ** i))
        for z, rx, ry, q in ((1.790, .070, .062, .12), (1.765, .094, .080, -.10), (1.738, .106, .090, .08), (1.632, .108, .090, -.16), (1.585, .094, .078, .10), (1.555, .076, .062, -.08)):
            halka(y, rx, ry, 0, .017, m if q > 0 else k, n=36, m=7, M=B @ tas(.010, 0, z) @ rot("X", q))
        y.boru(np.array([(B @ [-.09, .05, 1.76, 1])[:3], (B @ [-.17, .09, 1.70, 1])[:3], (B @ [-.20, .10, 1.58, 1])[:3]]), .018, m, n=8, basik=.4)
    return ek


def kasif_ek(sac="#5A3A22"):
    """Kâşif: mantar şapka, yuvarlak gözlük, boyun fuları, çanta kayışı."""
    def ek(y, G, B):
        s, b = malzeme("kasif_sapka", srgb("#E9D3A0"), .85, leke=.08, isima=.04), kumas("#7A4A26")
        M = B @ tas(-.006, 0, 0) @ rot("Y", -.05)
        y.donel([(1.742, .168, .156), (1.752, .200, .186), (1.760, .198, .184), (1.768, .128, .116)], s, n=40, M=M)
        a = np.linspace(0, math.pi / 2, 12)
        y.donel([(1.762 + .118 * math.sin(q), max(.001, .126 * math.cos(q)), max(.001, .114 * math.cos(q))) for q in a], s, n=36, M=M)
        y.kure((.018, .018, .012), s, c=(0, 0, 1.884), nu=8, nv=12, M=M)
        halka(y, .129, .117, 1.775, .012, b, n=40, m=8, M=M)
        g = malzeme("kasif_gozluk", srgb("#2B2118"), .3)
        for t in (1, -1):
            halka(y, .037, .037, 0, .0045, g, n=30, m=7, M=B @ tas(.112, .0365 * t, 1.690) @ rot("Y", math.pi / 2))
            y.boru(np.array([[.108, .073 * t, 1.694], [.04, .094 * t, 1.698]]), .004, g, n=6, M=B)
        y.boru(np.array([[.116, -.004, 1.694], [.116, .004, 1.694]]), .004, g, n=6, M=B)
        f = kumas("#D8322E")
        halka(y, .170, .206, .905, .030, b, n=40, m=8, M=G)       # kemer
        y.kutu((.186, -.042, .872), (.206, .042, .938), malzeme("hel_altin0.55", srgb("#F0B030"), .26, metal=.55, isima=.10), .006, M=G)
        halka(y, .088, .096, 1.490, .026, f, n=32, m=9, M=G)
        y.ucgen([tuple((G @ np.array([*p, 1]))[:3]) for p in ((.115, .07, 1.482), (.115, -.07, 1.482), (.172, 0, 1.36))], [[0, 1, 2]], f)
        y.boru(_ara([(-.10, .190, 1.42), (.10, .150, 1.38), (.195, -.02, 1.20), (.10, -.215, 1.00)], 6), .018, b, n=9, basik=.4, M=G)
    return ek


# ---------------------------------------------------------------- mutfak
def fayans(renk="#2FB4AC", y0=1.35, x=2.4, z=(-.6, 3.4), b=.30, tohum=4):
    """Pahlı karo duvar, yüzü -Y."""
    y, r = Yapi(), np.random.default_rng(tohum)
    c = [int(renk[i:i + 2], 16) for i in (1, 3, 5)]
    ms = [m_plastik("fayans%s%d" % (renk, i), "#%02X%02X%02X" % tuple(min(255, int(q * k)) for q in c), .22, isima=.10) for i, k in enumerate((.92, 1.0, 1.07))]
    y.kutu((-x, y0, z[0]), (x, y0 + .1, z[1]), malzeme("derz_ak", srgb("#E9F4F0"), .9, isima=.1), .001)
    for i in range(int(2 * x / b)):
        for j in range(int((z[1] - z[0]) / b)):
            y.kutu((-x + i * b + .006, y0 - .022, z[0] + j * b + .006), (-x + (i + 1) * b - .006, y0 + .02, z[0] + (j + 1) * b - .006), ms[r.integers(0, 3)], .012)
    return y.nesne("fayans", 30)


def kasa(en=.44, h=.44, d=.36):
    """Tahta meyve kasası; tabanı z=0."""
    y, m, k = Yapi(), malzeme("kasa", srgb("#D9A05A"), .7, leke=.3, leke_olcek=6), malzeme("kasa_k", srgb("#B57A3A"), .75, leke=.3, leke_olcek=6)
    n = 3
    for i in range(n):
        a, b = h * i / n + .010, h * (i + 1) / n - .010
        y.kutu((-en / 2, -d / 2, a), (en / 2, -d / 2 + .02, b), m, .005)
        for s in (1, -1):
            y.kutu((s * en / 2 - .01, -d / 2, a), (s * en / 2 + .01, d / 2, b), m, .004)
    for s in (1, -1):
        y.kutu((s * (en / 2 - .035) - .03, -d / 2 - .016, 0), (s * (en / 2 - .035) + .03, -d / 2, h), k, .004)
        for q in (.17, .5, .83):
            y.kure(.009, malzeme("civi", srgb("#5A5F6B"), .4, metal=.6), c=(s * (en / 2 - .035), -d / 2 - .018, q * h), nu=6, nv=8)
    y.kutu((-en / 2, -d / 2, h - .02), (en / 2, d / 2, h), m, .005)
    return y.nesne("kasa", 30)


def ag(r=.5, tohum=3):
    """Köşe örümcek ağı: köşesi orijinde, +X ve -Z'ye açılır, yüzü -Y."""
    y, m = Yapi(), malzeme("ag", srgb("#F4F6FA"), .7, isima=.35)
    A = np.linspace(.04, math.pi / 2 - .04, 6)
    for a in A:
        y.boru(np.array([[0, 0, 0], [r * math.cos(a), 0, -r * math.sin(a)]]), .0032, m, n=4)
    for k in range(1, 7):
        q = r * k / 6.8
        P = []
        for a, b in zip(A[:-1], A[1:]):
            for u in np.linspace(0, 1, 6)[:-1]:
                s = q * (1 - .16 * math.sin(math.pi * u))
                P.append((s * math.cos(a + (b - a) * u), 0, -s * math.sin(a + (b - a) * u)))
        P.append((q * math.cos(A[-1]), 0, -q * math.sin(A[-1])))
        y.boru(np.array(P), .0026, m, n=4)
    return y.nesne("ag", 60)


def seker(b=.09):
    y = Yapi()
    y.kutu((-b / 2,) * 3, (b / 2,) * 3, malzeme("kesme_seker", srgb("#FFFFFF"), .8, kabart=(70, .7), isima=.12), b * .10)
    return y.mesh("seker", 40)


def limon(r=.13):
    """Ortası orijinde, uçları ±Z."""
    y, m = Yapi(), malzeme("limon", srgb("#FFE02E"), .45, kabart=(80, .35), isima=.12, kat=.3)
    z = np.linspace(-1, 1, 34)
    y.donel([(r * 1.18 * c + r * .16 * np.sign(c) * max(0, abs(c) - .86) / .14, max(.001, r * (1 - abs(c) ** 2.3) ** .55 + .10 * r * (abs(c) > .9) * (1 - abs(c)) * 10), max(.001, r * (1 - abs(c) ** 2.3) ** .55)) for c in z], m, n=34)
    return y.nesne("limon", 60)


def damlalik(L=.9):
    """Cam damlalık: ucu orijinde, +Z'ye uzanır, lastik başı üstte."""
    y = Yapi()
    y.donel([(0, .014, .014), (.12, .018, .018), (.20, .050, .050), (.62, .050, .050), (.66, .040, .040)], m_saydam("damlalik", "#EAF7FF", .16, .6, 2.0), n=26)
    y.donel([(.02, .008, .008), (.20, .038, .038), (.42, .038, .038), (.42, .001, .001)], m_plastik("peroksit_su", "#7CC8FF", .1, isima=.35), n=22)
    y.donel([(.63, .066, .066), (.68, .066, .066), (.69, .052, .052), (.78, .075, .075), (.88, .066, .066), (.94, .030, .030), (.95, .001, .001)], m_plastik("lastik", "#E8283C", .45, isima=.08), n=28)
    return y.nesne("damlalik", 60)


def dedektif(o, r):
    """Arının başına kareli dedektif şapkası (r: arı yarıçapı)."""
    y, m, k = Yapi(), kumas("#A8743C"), kumas("#7A4E24")
    M = tas(0, .02 * r, .80 * r) @ rot("X", .10)
    a = np.linspace(0, math.pi / 2, 12)
    y.donel([(.52 * r * math.sin(q), max(.001, .62 * r * math.cos(q)), max(.001, .60 * r * math.cos(q))) for q in a], m, n=34, M=M)
    for s in (1, -1):
        y.kure((.42 * r, .36 * r, .045 * r), m, c=(0, s * .62 * r, -.02 * r), nu=9, nv=22, M=M @ rot("X", -s * .22))
        y.kure((.10 * r, .30 * r, .26 * r), k, c=(s * .52 * r, 0, .16 * r), nu=10, nv=18, M=M)
    halka(y, .625 * r, .605 * r, .02 * r, .05 * r, k, n=36, m=8, M=M)
    y.kure(.07 * r, k, c=(0, 0, .55 * r), nu=8, nv=12, M=M)
    s = y.nesne("sapka", 60)
    s.parent = o
    return s


def parti_sapkasi(h=.16, renk=("#FF4D9D", "#FFE04A")):
    """Koni şapka: tabanı z=0."""
    y = Yapi()
    n = 6
    for i in range(n):
        a, b = i / n, (i + 1) / n
        y.donel([(a * h, .42 * h * (1 - a), .42 * h * (1 - a)), (b * h, .42 * h * (1 - b) + .0005, .42 * h * (1 - b) + .0005)], m_plastik("parti" + renk[i % 2], renk[i % 2], .5, isima=.12), n=24)
    y.kure(.13 * h, m_plastik("parti_pon", "#FFFFFF", .8, isima=.2), c=(0, 0, 1.02 * h), nu=9, nv=14)
    return y.nesne("parti_sapkasi", 50)
