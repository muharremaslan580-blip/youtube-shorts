"""Uzay takımı: çizgi film Ay'ı, Ay toprağı ve iniş aracı, yansıtıcı ayna tepsisi, gözlemevi ve lazer, koşan ışık tanesi, şerit metre, cetvel, bilim insanı ve teleskobu, tırnağı uzayan el, salyangoz."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gokcisim  # noqa: E402
from canli import goz  # noqa: E402
from karakter import Kollar, Yuz, _Yenilenen  # noqa: E402
from kovan import m_saydam  # noqa: E402
from kutuphane import _yalniz_kamera, kumas, m_isik  # noqa: E402
from okyanus import kok  # noqa: E402
from ortak import hale, m_plastik, yazi3  # noqa: E402
from varlik import _ara, _dag, halka  # noqa: E402
from yapi import TAU, Yapi, malzeme, rot, srgb, tas  # noqa: E402

gokcisim.RENK["ay2"] = dict(kapak="#D6D2C6", iris="#3E5C8A", kas="#6E6A60", yanak="#FFA8A0", kol="#DEDACF", don=-math.radians(90))


# ---------------------------------------------------------------- Ay'ın üstü
def ay_zemini(en=7.0, on=-4.0, arka=13.0, tohum=3, duz=.9, renk="#D2CEC4", n=160):
    """Kraterli Ay toprağı; orijinin çevresi düz, ufuk hafifçe kavisli."""
    q = np.random.default_rng(tohum)
    X, Y = np.meshgrid(np.linspace(-en, en, n), on + (arka - on) * np.linspace(0, 1, n) ** 1.5, indexing="ij")
    z = .06 * np.sin(1.3 * X + .7) * np.cos(1.1 * Y) + .03 * np.sin(2.9 * X - 1.7 * Y)
    for _ in range(60):
        x, yy, r = q.uniform(-en, en), on + (arka - on) * q.random() ** 1.3, q.uniform(.20, .80)
        if math.hypot(x, yy) < duz + r:
            continue
        d = np.hypot(X - x, Y - yy) / r
        z += np.where(d < 1, -.24 * r * (1 - d * d), 0) + .11 * r * np.exp(-((d - 1) / .22) ** 2)
    z = z * np.clip((np.hypot(X, Y) - .5 * duz) / (.8 * duz), 0, 1) - .011 * np.maximum(0, Y) ** 2
    y, m = Yapi(), malzeme("ay_toprak" + renk, srgb(renk), .95, leke=.12, leke_olcek=4, kabart=(10, .5))
    y.izgara(np.stack([X, Y, z], -1), m)
    for _ in range(34):
        x, yy = q.uniform(-en, en) * .6, on + 7 * q.random()
        if math.hypot(x, yy) > duz * .8:
            r = q.uniform(.02, .07)
            y.kure((r, r * .8, r * .7), m, c=(x, yy, -.011 * max(0, yy) ** 2 + .02), nu=7, nv=10)
    return y.nesne("ay_zemini", 60)


def ay_modulu(k=1.0):
    """Dört bacaklı, altın folyolu iniş aracı; -Y'ye bakar, tabanı z=0, boyu ≈ 1.6k."""
    y = Yapi()
    al, ak = malzeme("modul_folyo", srgb("#EDAE3C"), .34, metal=.5, isima=.12, leke=.22, leke_olcek=9, kabart=(24, .7)), m_plastik("modul_ak", "#E9ECF2", .5, isima=.07)
    kr, s, S8 = m_plastik("modul_koyu", "#2B2E38", .25), m_plastik("modul_gri", "#9BA2AE", .5), rot("Z", math.pi / 8)
    y.donel([(.42 * k, .001, .001), (.42 * k, .46 * k, .46 * k), (.50 * k, .53 * k, .53 * k), (.82 * k, .53 * k, .53 * k), (.88 * k, .46 * k, .46 * k), (.88 * k, .001, .001)], al, n=8, M=S8)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        d = np.array([math.cos(a), math.sin(a), 0]) * k
        y.boru(np.stack([d * .50 + [0, 0, .80 * k], d * .92 + [0, 0, .06 * k]]), .024 * k, al, n=9)
        y.boru(np.stack([d * .46 + [0, 0, .46 * k], d * .80 + [0, 0, .24 * k]]), .015 * k, s, n=7)
        y.donel([(0, .10 * k, .10 * k), (.02 * k, .13 * k, .13 * k), (.05 * k, .05 * k, .05 * k), (.06 * k, .001, .001)], al, n=22, M=tas(*(d * .92)))
    y.donel([(.88 * k, .30 * k, .30 * k), (.95 * k, .39 * k, .35 * k), (1.26 * k, .39 * k, .35 * k), (1.38 * k, .27 * k, .25 * k), (1.40 * k, .13 * k, .13 * k), (1.48 * k, .13 * k, .13 * k), (1.48 * k, .001, .001)], ak, n=8, M=S8)
    for q in (1, -1):
        y.donel([(0, .085 * k, .070 * k), (.012 * k, .085 * k, .070 * k), (.013 * k, .001, .001)], kr, n=3, M=tas(.155 * q * k, -.325 * k, 1.15 * k) @ rot("X", math.pi / 2) @ rot("Z", math.pi / 2))
        y.boru(np.array([[.075 * q, -.50, .86], [.075 * q, -.66, .10]]) * k, .012 * k, s, n=7)
    y.kutu((-.10 * k, -.342 * k, .91 * k), (.10 * k, -.322 * k, 1.05 * k), s, .008)
    for i in range(7):
        u = i / 6
        y.boru(np.array([[-.075, -.50 - .16 * u, .86 - .76 * u], [.075, -.50 - .16 * u, .86 - .76 * u]]) * k, .010 * k, s, n=6)
    y.boru(np.array([[.22, .05, 1.34], [.30, .05, 1.52]]) * k, .010 * k, s, n=6)
    a = np.linspace(.02, 1.15, 9)
    y.donel([(.10 * k * (1 - math.cos(q)), .15 * k * math.sin(q), .15 * k * math.sin(q)) for q in a], ak, n=26, M=tas(.30 * k, .03 * k, 1.53 * k) @ rot("X", .9) @ rot("Y", .4))
    return y.nesne("ay_modulu", 30)


class AynaTepsisi:
    """Köşe yansıtıcılarla dolu ayna tepsisi; tabanı orijinde, yüzü -Y ve yukarı. parla(g): ışın vurunca yanar."""

    def __init__(self, b=.5, n=6, ayak=True, egik=.95):
        self.kok, self.ic, self.b = kok("ayna"), kok("ayna_ic"), b
        self.ic.parent = self.kok
        y = Yapi()
        mt, ak, cm = malzeme("ayna_metal", srgb("#C9CED8"), .30, metal=.5, isima=.08), m_plastik("ayna_kasa", "#F2F4F8", .4, isima=.10), malzeme("ayna_cam", srgb("#8FD4FF"), .06, kat=1.0, isima=.30)
        y.kutu((-b / 2, -b / 2, -.05 * b), (b / 2, b / 2, .05 * b), ak, .02 * b)
        self.p = []
        for i in range(n):
            for j in range(n):
                x, yy, r = (i - (n - 1) / 2) * b * .92 / n, (j - (n - 1) / 2) * b * .92 / n, .37 * b / n
                y.donel([(.05 * b, r * 1.18, r * 1.18), (.075 * b, r * 1.18, r * 1.18), (.075 * b, r, r)], mt, n=16, M=tas(x, yy, 0))
                y.donel([(.066 * b, r, r), (.072 * b, .001, .001)], cm, n=16, M=tas(x, yy, 0))
                self.p.append((x, yy))
        y.nesne("tepsi", 30).parent = self.ic
        y, m = Yapi(), malzeme("ayna_isik", srgb("#D8FFE0"), .4, isima=1.0)
        for x, yy in self.p:
            y.donel([(.080 * b, .36 * b / n, .36 * b / n), (.082 * b, .001, .001)], m, n=14, M=tas(x, yy, 0))
        self.l = _yalniz_kamera(y.nesne("isilti", 0))
        self.l.parent = self.ic
        z = .5 * b * math.sin(egik) + .10 * b
        self.ic.location, self.ic.rotation_euler = (0, 0, z if ayak else 0), (egik, 0, 0)
        if ayak:
            y = Yapi()
            for s in (1, -1):
                y.boru(np.array([[.40 * s * b, -.10 * b, .02 * b], [.40 * s * b, .12 * b, z]]), .022 * b, mt, n=8)
                y.boru(np.array([[.40 * s * b, .40 * b, .02 * b], [.40 * s * b, .12 * b, z]]), .022 * b, mt, n=8)
                y.kutu((.40 * s * b - .05 * b, -.18 * b, 0), (.40 * s * b + .05 * b, .48 * b, .03 * b), mt, .01 * b)
            y.nesne("ayak", 40).parent = self.kok
        self.parla(0)

    def parla(self, g):
        self.l.hide_render = bool(g < .5)


# ---------------------------------------------------------------- gözlemevi, lazer, ışık tanesi
def gozlemevi(k=1.0, yon=-.75, kalk=.95):
    """Yarığından teleskop çıkan beyaz kubbe; tabanı z=0. (kök, namlu ucu, yön) yerel eksenlerde."""
    o, y = kok("gozlemevi"), Yapi()
    ak, ky = malzeme("gzl_ak", srgb("#F4F6FA"), .5, leke=.05, isima=.10), m_plastik("gzl_koyu", "#272B45", .7)
    kr, sr = m_plastik("gzl_kirmizi", "#E2453A", .4, isima=.06), m_isik("gzl_pencere", "#FFD27A", 1.3)
    y.donel([(0, .64 * k, .64 * k), (.46 * k, .62 * k, .62 * k), (.46 * k, .68 * k, .68 * k), (.54 * k, .68 * k, .68 * k), (.54 * k, .001, .001)], ak, n=56)
    halka(y, .683 * k, .683 * k, .50 * k, .018 * k, kr, n=56, m=8)
    for a in (-2.35, -.95):
        y.kutu((-.07 * k, -.02 * k, .17 * k), (.07 * k, .02 * k, .33 * k), sr, .008, M=rot("Z", a + math.pi / 2) @ tas(0, -.625 * k, 0))
    y.kutu((-.10 * k, -.03 * k, 0), (.10 * k, .02 * k, .32 * k), kr, .01, M=tas(0, -.625 * k, 0))
    U, E = np.meshgrid(np.linspace(0, 1, 70), np.linspace(0, math.pi / 2 - .001, 26), indexing="ij")
    for R, m in ((.62, ak), (.595, ky)):
        h = np.arcsin(np.clip(.21 / np.maximum(1e-3, np.cos(E)), 0, 1))
        A = yon + h + (TAU - 2 * h) * U
        y.izgara(np.stack([R * k * np.cos(E) * np.cos(A), R * k * np.cos(E) * np.sin(A), .54 * k + R * k * np.sin(E)], -1), m)
    e = np.linspace(0, math.acos(.21), 24)
    for s in (1, -1):
        a = yon + s * np.arcsin(np.clip(.21 / np.cos(e), 0, 1))
        y.boru(np.stack([.622 * k * np.cos(e) * np.cos(a), .622 * k * np.cos(e) * np.sin(a), .54 * k + .622 * k * np.sin(e)], -1), .020 * k, ak, n=8)
    d = np.array([math.cos(kalk) * math.cos(yon), math.cos(kalk) * math.sin(yon), math.sin(kalk)])
    p = np.array([0, 0, .58 * k])
    y.boru(np.stack([p + .05 * k * d, p + .78 * k * d]), .115 * k, m_plastik("gzl_tup", "#3E7FD8", .35, isima=.10), n=26)
    for u in (.55, .78):
        y.boru(np.stack([p + (u - .03) * k * d, p + (u + .03) * k * d]), .135 * k, ak, n=26)
    y.nesne("gozlemevi", 40).parent = o
    return o, p + .82 * k * d, d


class Isin:
    """İki nokta arasında yeşil lazer: parlak öz ve yumuşak kılıf. ayarla(p0, p1, g): g kalınlık katı, 0 kapalı."""

    def __init__(self, r=.016, renk="#4CFF78", oz="#D8FFE0"):
        self.o = []
        for i, (R, m) in enumerate(((r, m_isik("lazer_oz" + oz, oz, 1.0)), (2.8 * r, m_saydam("lazer_kilif", renk, .30, .0, 1.0, 1.0)))):
            y = Yapi()
            y.boru(np.array([[0, 0, 0], [0, 0, 1.0]]), R, m, n=18)
            self.o.append(_yalniz_kamera(y.nesne("isin%d" % i, 60)))

    def ayarla(self, p0, p1, g=1.0):
        from mathutils import Matrix, Vector
        a, b = Vector(p0), Vector(p1)
        d = b - a
        M = Matrix.Translation(a) @ d.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((max(1e-4, g), max(1e-4, g), max(1e-4, d.length), 1))
        for o in self.o:
            o.matrix_world = M
            o.hide_render = bool(g < .02 or d.length < .01)


class Foton:
    """Koşan ışık tanesi: ortası orijinde, -Y'ye bakar. ayarla(t, yon): yon +1 sağa, -1 sola koşar."""

    def __init__(self, r=.15, renk="#5CF07C"):
        self.r, self.kok, self.ic = r, kok("foton"), kok("ic")
        self.ic.parent = self.kok
        y = Yapi()
        y.kure(r, m_plastik("foton" + renk, renk, .3, isima=.55), nu=20, nv=32)
        y.nesne("foton", 60).parent = self.ic
        h = hale(2.3 * r, "#8CFFA8", .9, 1.6)
        h.parent, h.location = self.kok, (0, .6 * r, 0)
        self.yuz = Yuz(self.ic, (0, -.93 * r, .20 * r), .235 * r, renk, iris="#14522A", kas="#14702F", yanak="#C8FF8A", agiz_x=.30)
        self.kol, self.bac, self.m = Kollar(self.ic, .10 * r, "#3FD863", "#FFFFFF", 1.1), _Yenilenen("bacak", self.ic), m_plastik("foton_bacak", "#3FD863", .4, isima=.35)

    def ayarla(self, t, yon=1, f=26.0, kos=1.0, **yuz):
        r, w = self.r, f * t
        self.ic.rotation_euler = (0, .20 * yon * kos, .60 * yon * kos)
        self.ic.location = (0, 0, .10 * r * abs(math.sin(w)) * kos)
        self.yuz.ayarla(**{**dict(acik=1.15, gul=1.0, agiz=.6, kas=.6), **yuz})
        s = math.sin(w) * kos
        self.kol.ayarla([((-.92 * r, -.10 * r, 0), (-1.45 * r, -.55 * r * s - .3 * r, .05 * r + .55 * r * s), (-.2 * r, 0, -.2 * r), "yumruk"), ((.92 * r, -.10 * r, 0), (1.45 * r, .55 * r * s - .3 * r, .05 * r - .55 * r * s), (.2 * r, 0, -.2 * r), "yumruk")])
        y = Yapi()
        for q in (1, -1):
            a = w + (0 if q > 0 else math.pi)
            F = np.array([.36 * r * q, .85 * r * math.cos(a) * kos, -1.72 * r + .50 * r * max(0, math.sin(a)) * kos])
            K = np.array([.36 * r * q, -.30 * r + .30 * r * math.cos(a) * kos, -1.25 * r + .22 * r * max(0, math.sin(a)) * kos])
            y.boru(np.stack([[.34 * r * q, 0, -.80 * r], K, F]), [.13 * r, .11 * r, .10 * r], self.m, n=9)
            y.kure((.20 * r, .32 * r, .15 * r), m_plastik("foton_ayakkabi", "#FFFFFF", .4, isima=.3), c=tuple(F + [0, -.12 * r, 0]), nu=9, nv=14)
        self.bac.koy(y, 60)


# ---------------------------------------------------------------- ölçü
def serit_metre(L=1.0, h=.12, adim=.05):
    """Sarı çelik şerit: x=0…L, ortası z=0, yüzü -Y."""
    y, s, k = Yapi(), m_plastik("metre_sari", "#FFD21E", .4, isima=.16), m_plastik("metre_kara", "#20222C", .5)
    y.kutu((0, -.006, -h / 2), (L, .006, h / 2), s, .001)
    for i in range(1, int(L / adim)):
        u = .62 if i % 5 == 0 else .34
        y.kutu((i * adim - .0035, -.0085, h / 2 - u * h), (i * adim + .0035, -.0060, h / 2 - .002), k if i % 5 else m_plastik("metre_kirmizi", "#D8232F", .5), .0)
    return y.nesne("serit", 0)


def metre_kasasi(b=.22):
    y = Yapi()
    y.kutu((-b / 2, -.28 * b, -b / 2), (b / 2, .28 * b, b / 2), m_plastik("metre_kasa", "#E2453A", .35, isima=.08), .16 * b)
    y.donel([(0, .30 * b, .30 * b), (.03 * b, .30 * b, .30 * b), (.031 * b, .001, .001)], m_plastik("metre_kara", "#20222C", .5), n=30, M=tas(0, -.27 * b, 0) @ rot("X", math.pi / 2))
    return y.nesne("kasa", 40)


def cetvel_yatay(n=4, u=.36, h=.30, renk="#FFE08A"):
    """Yatay cetvel: x=0 sıfır çizgisi, 1 cm = u, üst kenarı z=0, yüzü -Y."""
    k, y = kok("cetvel"), Yapi()
    c = m_plastik("cetvel_cizgi", "#3A2A1E", .6)
    y.kutu((-.14 * u, -.02, -h), ((n + .14) * u, .02, 0), m_plastik("cetvel" + renk, renk, .45, isima=.12), .008)
    for i in range(n * 10 + 1):
        L = .46 if i % 10 == 0 else .32 if i % 5 == 0 else .20
        w = .012 * u if i % 5 else .020 * u
        y.kutu((i * u / 10 - w, -.0225, -L * h), (i * u / 10 + w, -.0195, -.012), c, .0)
    y.nesne("cetvel", 0).parent = k
    for i in range(n + 1):
        o = yazi3(str(i), .36 * h, c, .008, .001)
        o.parent, o.location = k, (i * u, -.024, -.72 * h)
    return k


# ---------------------------------------------------------------- bilim insanı
def bilim_ek(sac="#F4F4F8", gozluk="#2B2E38", kravat="#D8232F"):
    """Beyaz önlüğün eteği ve yakası, kabarık ak saç, yuvarlak gözlük (Kisi için ek)."""
    def ek(y, G, B):
        o, s, g = kumas("#F6F8FC"), malzeme("bilim_sac" + sac, srgb(sac), .9, kumas=.4, isima=.10), m_plastik("bilim_gozluk", gozluk, .3)
        y.donel([(1.02, .164, .204), (.95, .172, .214), (.72, .180, .220), (.50, .192, .230), (.50, .180, .218)], o, n=40, M=G)
        y.ucgen([(.150, -.055, 1.455), (.150, .055, 1.455), (.186, 0, 1.24)], [[0, 1, 2], [0, 2, 1]], m_plastik("bilim_gomlek", "#8FC4F2", .7), M=G)
        y.kure((.012, .020, .060), m_plastik("bilim_kravat" + kravat, kravat, .5), c=(.176, 0, 1.33), nu=8, nv=12, M=G)
        q = np.random.default_rng(4)
        for i in range(26):
            a = q.uniform(.75, TAU - .75)
            e = q.uniform(-.15, 1.15)
            y.kure(q.uniform(.034, .058), s, c=(.118 * math.cos(a) * math.cos(e) - .012, .125 * math.sin(a) * math.cos(e), 1.690 + .115 * math.sin(e)), nu=8, nv=12, M=B)
        for z in (1, -1):
            M = B @ tas(.119, .037 * z, 1.690) @ rot("Y", math.pi / 2)
            halka(y, .034, .034, 0, .0048, g, n=30, m=7, M=M)
            y.boru(np.array([[.116, .070 * z, 1.695], [.060, .098 * z, 1.700], [-.01, .102 * z, 1.694]]), .0042, g, n=6, M=B)
        y.boru(np.array([[.119, -.006, 1.696], [.123, 0, 1.699], [.119, .006, 1.696]]), .0048, g, n=6, M=B)
    return ek


def teleskop(k=1.0, kalk=.75):
    """Üç ayaklı teleskop: sağ-yukarı bakar, göz ucu solda; tabanı z=0. (nesne, göz ucu, ağız) yerel."""
    y = Yapi()
    ak, kr, s = m_plastik("tel_ak", "#F4F6FA", .3, isima=.08), m_plastik("tel_kirmizi", "#E2453A", .35, isima=.08), m_plastik("tel_ayak", "#8A5A34", .6)
    c, d = np.array([0, 0, 1.02 * k]), np.array([math.cos(kalk), 0, math.sin(kalk)])
    for a in (.4, 2.5, 4.6):
        y.boru(np.array([[0, 0, .98 * k], [.36 * k * math.cos(a), .30 * k * math.sin(a), 0]]), [.026 * k, .018 * k], s, n=9)
    y.kure(.055 * k, kr, c=(0, 0, .99 * k), nu=10, nv=16)
    P = np.stack([c - .40 * k * d, c + .46 * k * d])
    y.boru(P, [.070 * k, .095 * k], ak, n=26)
    y.boru(np.stack([c + .44 * k * d, c + .54 * k * d]), .115 * k, kr, n=26)
    y.boru(np.stack([c - .12 * k * d, c - .06 * k * d]), .092 * k, kr, n=26)
    y.boru(np.stack([c - .54 * k * d, c - .40 * k * d]), .034 * k, m_plastik("tel_koyu", "#2B2E38", .4), n=16)
    return y.nesne("teleskop", 40), c - .56 * k * d, c + .55 * k * d


# ---------------------------------------------------------------- tırnak ve salyangoz
PARMAK = ((-.168, .235, .33, .050, .10), (-.057, .260, .40, .054, .03), (.057, .258, .38, .053, -.04), (.166, .225, .28, .046, -.12))


class ElK:
    """Yüzlü el (elin sırtı -Y'ye bakar), parmaklar yukarı; avuç ortası orijinde. tirnak: beyaz ucun boyu."""

    def __init__(self, k=1.0, ten="#F2BE96", kol="#3E7FD8"):
        self.kok, self.ic, self.k = kok("el"), kok("el_ic"), k
        self.ic.parent = self.kok
        m = malzeme("el_ten" + ten, srgb(ten), .55, isima=.10)
        y = Yapi()
        y.kure((.245 * k, .115 * k, .270 * k), m, nu=22, nv=36)
        y.boru(np.array([[0, .01, -.20], [0, .01, -.34], [0, .01, -.44]]) * k, [.150 * k, .125 * k, .130 * k], m, n=30)
        y.boru(np.array([[0, .01, -.40], [0, .01, -.62]]) * k, [.175 * k, .185 * k], kumas(kol), n=34)
        halka(y, .176 * k, .176 * k, -.41 * k, .024 * k, m_plastik("manset", "#FFFFFF", .6, isima=.1), n=40, m=9, M=tas(0, .01 * k, 0))
        for x, z, L, r, e in PARMAK:
            d = np.array([-e, 0, 1.0])
            d /= np.linalg.norm(d)
            a = np.array([x, 0, z - .08])
            y.boru(np.stack([a, a + d * (L * .5), a + d * (L - .02)]) * k, [1.05 * r * k, r * k, .94 * r * k], m, n=20)
        y.boru(_ara(np.array([[-.17, -.01, -.06], [-.33, -.03, .02], [-.40, -.03, .16]]) * k, 6), _dag([.075 * k, .062 * k, .050 * k], 13), m, n=20)
        y.nesne("el", 60).parent = self.ic
        self.yuz = Yuz(self.ic, (0, -.108 * k, .055 * k), .064 * k, ten, iris="#5A3A1E", kas="#7A4A2A", yanak="#FF8E80", agiz_x=.35)
        self.t = _Yenilenen("tirnak", self.ic)

    def _tirnak(self, y, a, d, r, L):
        """a: parmak ucu, d: parmak yönü; tırnak yatağı pembe, uzayan ucu ak."""
        k = self.k
        s = np.cross(d, [0, 1.0, 0])
        for z0, z1, renk, puan in ((-.115, .012, "#FFB9AE", 0), (.012, .030 + L, "#FFFDF4", 1)):
            u, v = np.meshgrid(np.linspace(-1, 1, 15), np.linspace(0, 1, 14), indexing="ij")
            w = np.ones_like(v)
            if puan:
                w = np.sqrt(np.clip(1 - np.clip((v - .80) / .20, 0, 1) ** 2, 0, 1)) * (1 - .06 * v)
            else:
                w = np.sqrt(np.clip(1 - np.clip((.30 - v) / .30, 0, 1) ** 2, .02, 1))
            b = 1.05 * u * w
            P = (a[None, None] + (z0 + (z1 - z0) * v)[..., None] * d + (.88 * r * np.sin(b))[..., None] * s - (r * (.96 * np.cos(b) + .10) + .10 * np.maximum(0, (z0 + (z1 - z0) * v)) ** 2 * 6)[..., None] * np.array([0, 1.0, 0])) * k
            m = m_plastik("tirnak" + renk, renk, .18, isima=.16)
            y.izgara(P, m)
            y.izgara(P + np.array([0, .010 * k, 0]), m)

    def ayarla(self, tirnak=.0, **yuz):
        self.yuz.ayarla(**{**dict(acik=1.0, gul=.8), **yuz})
        y = Yapi()
        for i, (x, z, L, r, e) in enumerate(PARMAK):
            d = np.array([-e, 0, 1.0])
            d /= np.linalg.norm(d)
            self._tirnak(y, np.array([x, 0, z - .08]) + d * L, d, r, tirnak * (1, 1.12, 1.05, .9)[i])
        d = np.array([-.42, 0, .90])
        self._tirnak(y, np.array([-.405, -.03, .19]), d / np.linalg.norm(d), .050, tirnak * .9)
        self.t.koy(y, 60)


class Salyangoz:
    """+X'e giden salyangoz; tabanı z=0, boyu ≈ .6k."""

    def __init__(self, k=1.0, kabuk="#FF8A3C", govde="#F5D79A"):
        self.kok, self.k = kok("salyangoz"), k
        m, s, s2 = m_plastik("sal_govde", govde, .4, isima=.10), m_plastik("sal_kabuk", kabuk, .3, isima=.10), m_plastik("sal_kabuk2", "#D9541E", .35, isima=.08)
        y = Yapi()
        y.boru(_ara(np.array([[-.34, 0, .02], [-.10, 0, .055], [.14, 0, .06], [.25, 0, .13], [.29, 0, .24]]) * k, 6), _dag([.012 * k, .070 * k, .075 * k, .062 * k, .066 * k], 25), m, n=18)
        y.kure(.078 * k, m, c=(.30 * k, 0, .26 * k), nu=12, nv=20)
        a = np.linspace(0, 2.35 * TAU, 90)
        R = .165 * (1 - a / a[-1]) ** .85
        P = np.stack([-.05 - R * np.cos(a + .9), 0 * a - .030 * (a / a[-1]) ** 2, .235 + R * np.sin(a + .9)], -1) * k
        y.boru(P, _dag([.088 * k, .080 * k, .062 * k, .046 * k, .030 * k], 90), s, n=16)
        for q in (1, -1):
            y.boru(np.stack([P[:, 0], P[:, 1] + q * _dag([.088, .080, .062, .046, .030], 90) * k * .93, P[:, 2]], -1), .012 * k, s2, n=6)
        y.nesne("salyangoz", 60).parent = self.kok
        self.g = _Yenilenen("goz", self.kok)

    def ayarla(self, t, **g):
        y, k, m = Yapi(), self.k, m_plastik("sal_govde", "#F5D79A", .4, isima=.10)
        for s in (1, -1):
            u = .02 * math.sin(7 * t + s)
            c = np.array([.39 + u, .075 * s, .43 + .5 * u]) * k
            y.boru(np.stack([np.array([.31, .035 * s, .30]) * k, c]), [.020 * k, .015 * k], m, n=9)
            goz(y, np.eye(4), tuple(c), .050 * k, g.get("acik", 1.0), g.get("bak", (0, 0)), "#5A3A1E", m, .4, -.95, bebek=.55)
        y.boru(np.array([[.375, -.040, .235], [.372, -.010, .218], [.360, .030, .222]]) * k, .0075 * k, m_plastik("sal_agiz", "#7A3A14", .6), n=6)
        self.g.koy(y, 60)
