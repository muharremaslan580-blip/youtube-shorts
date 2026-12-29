"""Fırtına: dallanan yıldırım, yağmur, kasaba, hava molekülleri, davul, terazi, şemsiye, kronometre."""
import math

import bpy
import numpy as np

from antik import m_kirec
from canli import goz
from karakter import m_parilti, m_saf
from kutuphane import _yalniz_kamera, kumas
from okyanus import kok
from ortak import m_plastik, yazi3
from varlik import _ara, _dag, halka
from yapi import TAU, Yapi, ekle, malzeme, rot, srgb, tas


def _kirik(p, q, r, n, sap):
    P = [np.array(p, float), np.array(q, float)]
    L = np.linalg.norm(P[1] - P[0])
    for _ in range(n):
        Y = [P[0]]
        for a, b in zip(P, P[1:]):
            m = (a + b) / 2 + r.normal(size=3) * [1, .5, .35] * sap * L
            Y += [m, b]
        P, sap = Y, sap * .52
    return np.array(P)


def yildirim_mesh(p, q, tohum=0, kalin=.03, dal=6, renk="#FFFFFF", isik="#7FA8FF", sap=.10, hale=1.0):
    """p'den q'ya inen dallı yıldırım: beyaz çekirdek ve mavi ışıma."""
    r, y = np.random.default_rng(tohum), Yapi()
    ana = _kirik(p, q, r, 5, sap)
    yol = [(ana, kalin, True)]
    L = np.linalg.norm(np.array(q, float) - p)
    for _ in range(dal):
        i = int(r.uniform(.10, .75) * len(ana))
        d = (np.array(q, float) - p) / L
        yon = d + r.normal(size=3) * [.95, .4, .25]
        u = ana[i] + yon / np.linalg.norm(yon) * L * r.uniform(.14, .36)
        yol.append((_kirik(ana[i], u, r, 4, sap * 1.1), kalin * r.uniform(.35, .60), False))
    c, h = m_saf(renk, 1.6), m_parilti(isik, .85 * hale, 2.2)
    for P, k, bas in yol:
        t = np.linspace(0, 1, len(P))
        w = k * (1 - .30 * t) if bas else k * (1 - .92 * t)
        y.boru(P, w, c, n=6)
        if hale:
            y.boru(P[::2], w[::2] * 4.2, h, n=9)
    return y.mesh("yildirim", 60)


class Yildirimlar:
    """Titreşen yıldırım: aynı uçlar arasında birkaç biçim arasında atlar. ayarla(yanan mı, sıra)."""

    def __init__(self, p, q, adet=4, tohum=0, **kw):
        self.o = []
        for i in range(adet):
            o = ekle(bpy.data.objects.new("yildirim", yildirim_mesh(p, q, tohum + i, **kw)))
            _yalniz_kamera(o)
            self.o.append(o)

    def ayarla(self, yan, sira=0):
        for i, o in enumerate(self.o):
            o.scale = (1, 1, 1) if yan and i == sira % len(self.o) else (1e-4,) * 3


def damla_cizgi(L=.16, r=.0045, renk="#BFD8FF"):
    y = Yapi()
    y.boru(np.array([[0, 0, 0], [0, 0, L / 2], [0, 0, L]]), [r, r, r * .3], m_saf(renk, .75), n=5)
    return y.mesh("yagmur", 0)


class Yagmur:
    def __init__(self, n=140, merkez=(0, 0, 1), kutu=(1.6, 1.2, 1.8), hiz=5.0, egik=.10, L=.16, r=.0045, tohum=1):
        g, m = np.random.default_rng(tohum), damla_cizgi(L, r)
        self.p, self.k, self.m, self.h, self.e = g.random((n, 3)), np.array(kutu), np.array(merkez), hiz, egik
        self.b, self.o = g.uniform(.7, 1.25, n), []
        for i in range(n):
            o = _yalniz_kamera(ekle(bpy.data.objects.new("damla", m)))
            o.rotation_euler = (0, egik, 0)
            self.o.append(o)

    def ayarla(self, t, guc=1.0):
        for i, o in enumerate(self.o):
            z = (self.p[i, 2] - self.h * self.b[i] * t / (2 * self.k[2])) % 1
            x = (self.p[i, 0] - self.e * self.h * self.b[i] * t / (2 * self.k[0])) % 1
            o.location = self.m + self.k * (2 * np.array([x, self.p[i, 1], z]) - 1)
            o.scale = ((self.b[i] if i < guc * len(self.o) else 1e-4),) * 3


def kasaba(n=26, x=(-9, 9), y0=6, y1=16, tohum=3, kule=True):
    """Gece kasabası: ışıklı pencereli evler ve kiremit çatılar; kule: ortada paratonerli yüksek yapı (tepesi z=6.4)."""
    r, y = np.random.default_rng(tohum), Yapi()
    dv = [malzeme("ev" + c, srgb(c), .9) for c in ("#4A5388", "#5A4A7E", "#3D5C86", "#6A5486")]
    ct, pc, pk = malzeme("cati", srgb("#7E3A4E"), .8), m_saf("#FFD27A", .95), malzeme("pencere_k", srgb("#232A4E"), .4)

    def ev(cx, cy, w, d, h, cati=True):
        y.kutu((cx - w / 2, cy - d / 2, -.2), (cx + w / 2, cy + d / 2, h), dv[r.integers(4)], .03)
        if cati:
            a, b = w / 2 + .10, d / 2 + .10
            V = np.array([(cx - a, cy - b, h), (cx + a, cy - b, h), (cx + a, cy + b, h), (cx - a, cy + b, h), (cx, cy - b * .6, h + w * .48), (cx, cy + b * .6, h + w * .48)])
            y.ucgen(V, np.array([(0, 1, 4), (1, 2, 5), (1, 5, 4), (2, 3, 5), (3, 0, 4), (3, 4, 5)]), ct)
        for i in range(max(1, int(w / .55))):
            for j in range(max(1, int(h / .75))):
                px, pz = cx - w / 2 + (i + .5) * w / max(1, int(w / .55)), (j + .5) * h / max(1, int(h / .75))
                y.kutu((px - .13, cy - d / 2 - .02, pz - .16), (px + .13, cy - d / 2 + .01, pz + .16), pc if r.random() < .62 else pk, .006)
    for i in range(n):
        cx, cy = x[0] + (x[1] - x[0]) * (i + r.uniform(.2, .8)) / n, y0 + (y1 - y0) * r.random()
        if kule and abs(cx) < 1.1 and cy < 12:
            cy = 13
        ev(cx, cy, r.uniform(1.0, 1.7), r.uniform(1.0, 1.6), r.uniform(1.1, 2.9))
    if kule:
        ev(0, 7.0, 1.25, 1.25, 4.6, False)
        y.kutu((-.75, 6.25, 4.6), (.75, 7.75, 4.78), dv[1], .03)
        y.donel([(4.78, .42, .42), (5.35, .30, .30), (5.62, .02, .02)], ct, n=4, M=tas(0, 7.0, 0) @ rot("Z", math.pi / 4))
        y.boru(np.array([[0, 7.0, 5.5], [0, 7.0, 6.0], [0, 7.0, 6.4]]), [.035, .025, .010], malzeme("paratoner", srgb("#C9D2E6"), .3, metal=.8), n=8)
    return y.nesne("kasaba", 30)


def molekul_mesh(r=.05, renk="#6FC3FF", yuz=True):
    """Hava molekülü: iki kaynaşık top; yüzlü olanın şaşkın gözleri var. -Y'ye bakar."""
    y, m = Yapi(), m_plastik("mol" + renk, renk, .2, isima=.18)
    for s in (1, -1):
        y.kure(r, m, c=(.62 * r * s, 0, 0), nu=14, nv=22)
    if yuz:
        B = rot("Z", -math.pi / 2)
        for s in (1, -1):
            goz(y, B, (.72 * r, .52 * r * s, .18 * r), .36 * r, 1.4, (0, 0), "#22304A", None, bebek=.52)
        y.kure((.12 * r, .20 * r, .24 * r), malzeme("mol_agiz", srgb("#3A1530"), .5), c=(.93 * r, 0, -.46 * r), nu=8, nv=14, M=B)
    return y.mesh("molekul", 60)


def davul(r=.42, d=.34):
    """Yan duran büyük davul: derisi -Y'ye bakar, ortası orijinde."""
    y, X = Yapi(), rot("X", math.pi / 2)
    y.donel([(-d / 2, r * .98, r * .98), (d / 2, r * .98, r * .98)], m_plastik("davul", "#C9202E", .35), n=48, M=X)
    dr = malzeme("davul_deri", srgb("#F7E8C8"), .7, leke=.12)
    for s in (1, -1):
        y.donel([(s * d / 2, r * .96, r * .96), (s * (d / 2 + .004), .001, .001)], dr, n=48, M=X)
        halka(y, r, r, s * d / 2, .032 * r / .42, malzeme("davul_kasnak", srgb("#FFC22E"), .35, metal=.3), n=56, m=10, M=X)
    ip = malzeme("davul_ip", srgb("#FFF3D8"), .8)
    for i in range(14):
        a, b = TAU * i / 14, TAU * (i + .5) / 14
        for u, v in ((a, b), (b, a + TAU / 14)):
            y.boru(np.array([[r * 1.01 * math.cos(u), r * 1.01 * math.sin(u), d / 2 * (1 if u == a else -1)], [r * 1.02 * math.cos(v), r * 1.02 * math.sin(v), d / 2 * (-1 if u == a else 1)]]), .009, ip, n=6, M=X)
    return y.nesne("davul", 50)


def tokmak(L=.44):
    """Davul tokmağı: tutma yeri orijinde, başı +Z'de."""
    y = Yapi()
    y.boru(np.array([[0, 0, -.06], [0, 0, L / 2], [0, 0, L]]), .016, malzeme("tokmak_sap", srgb("#B9783C"), .5), n=10)
    y.kure((.070, .070, .062), m_plastik("tokmak_bas", "#FFF3D8", .8), c=(0, 0, L), nu=14, nv=22)
    return y.nesne("tokmak", 60)


class Terazi:
    """Eşit kollu terazi: direğin dibi orijinde. ayarla(a): kolun eğikliği (rad; artı: sağ kefe iner). .sol/.sag kefelerin kökleri."""

    def __init__(self, h=1.5, L=.52, r=.34, asi=.62):
        al, self.h, self.L, self.asi = malzeme("terazi", srgb("#E8A92A"), .28, metal=.65, isima=.05), h, L, asi
        self.kok = kok("terazi")
        y = Yapi()
        y.donel([(0, .30, .30), (.05, .30, .30), (.09, .16, .16), (.14, .045, .045), (h * .5, .036, .036), (h, .040, .040)], al, n=36)
        y.kure(.062, al, c=(0, 0, h + .03), nu=12, nv=20)
        y.nesne("direk", 40).parent = self.kok
        y = Yapi()
        x = np.linspace(-1, 1, 21)
        y.boru(np.stack([L * x, 0 * x, .05 * (1 - x ** 2)], -1), _dag([.018, .034, .018], 21), al, n=12)
        self.kol = y.nesne("kol", 50)
        self.kol.parent, self.kol.location = self.kok, (0, 0, h)
        self.k = []
        for s in (-1, 1):
            q, y = kok("kefe"), Yapi()
            q.parent = self.kok
            for i in range(3):
                a = TAU * i / 3 + .5
                y.boru(np.array([[0, 0, 0], [r * .95 * math.cos(a), r * .95 * math.sin(a), -asi]]), .008, al, n=6)
            y.donel([(-asi + .012, r, r), (-asi - .02, r * .92, r * .92), (-asi - .06, r * .5, r * .5), (-asi - .07, .001, .001)], al, n=44)
            y.donel([(-asi + .012, r, r), (-asi - .008, r * .90, r * .90), (-asi - .045, r * .5, r * .5), (-asi - .052, .001, .001)], al, n=44)
            y.nesne("kefe", 50).parent = q
            self.k.append(q)
        self.sol, self.sag = self.k
        self.ayarla(0)

    def ayarla(self, a):
        self.kol.rotation_euler.y = a
        for s, q in zip((-1, 1), self.k):
            q.location = (s * self.L * math.cos(a), 0, self.h - s * self.L * math.sin(a))


def semsiye(R=.62, h=1.0, renkler=("#E8283C", "#FFFFFF")):
    """Açık şemsiye: sapın eli orijinde, kubbesi yukarıda."""
    y, n = Yapi(), 8
    for i in range(n):
        a = np.linspace(TAU * i / n, TAU * (i + 1) / n, 9)
        q = np.linspace(0, 1, 9)
        F = np.stack([np.stack([R * np.sin(1.35 * u) / math.sin(1.35) * np.cos(a) * (1 - .06 * u ** 3 * np.sin(np.linspace(0, math.pi, 9))), R * np.sin(1.35 * u) / math.sin(1.35) * np.sin(a) * (1 - .06 * u ** 3 * np.sin(np.linspace(0, math.pi, 9))),
                                h + .36 * R * (np.cos(1.35 * u) - math.cos(1.35)) / (1 - math.cos(1.35)) * 1.5 + .035 * R * u ** 3 * np.sin(np.linspace(0, math.pi, 9)) + 0 * a], -1) for u in q])
        y.izgara(F, m_plastik("semsiye" + renkler[i % len(renkler)], renkler[i % len(renkler)], .55, isima=.06))
    m = malzeme("semsiye_sap", srgb("#3A2A22"), .4, metal=.2)
    y.boru(np.array([[0, 0, -.02], [0, 0, h * .6], [0, 0, h + .54 * R + .07]]), [.014, .011, .008], m, n=10)
    t = np.linspace(0, math.pi, 10)
    y.boru(np.stack([.05 - .05 * np.cos(t), 0 * t, -.02 - .07 * np.sin(t)], -1), .016, m, n=10)
    return y.nesne("semsiye", 50)


class Kronometre:
    """Altın kasalı kronometre; ortası orijinde, -Y'ye bakar. ayarla(sn): ibre (0-60)."""

    def __init__(self, r=.36, renk="#FFC22E"):
        self.kok, X, al = kok("kronometre"), rot("X", math.pi / 2), malzeme("kron", srgb(renk), .25, metal=.55, isima=.06)
        y = Yapi()
        y.donel([(-.06, .001, .001), (-.06, r * .94, r * .94), (0, r * 1.03, r * 1.03), (.06, r * 1.0, r * 1.0), (.075, r * .93, r * .93), (.055, r * .90, r * .90)], al, n=60, M=X)
        y.donel([(.050, r * .905, r * .905), (.051, .001, .001)], malzeme("kron_yuz", srgb("#FFFDF5"), .5, isima=.12), n=60, M=X)
        kr = malzeme("kron_cizgi", srgb("#20222C"), .5)
        for i in range(60):
            L = .13 if i % 5 == 0 else .06
            y.kutu((-.004 - .004 * (i % 5 == 0), -.0565, r * (.86 - L)), (.004 + .004 * (i % 5 == 0), -.0535, r * .86), kr, .0005, M=rot("Y", TAU * i / 60))
        for a, L in ((0, .20), (.72, .13), (-.72, .13)):
            M = rot("Y", a)
            y.boru(np.array([[0, 0, r * 1.0], [0, 0, r + L * r / .36 * .5]]), .035 * r / .36, al, n=14, M=M)
            y.donel([(r + L * r / .36 * .5, .060, .060), (r + L * r / .36 * .5 + .055, .062, .062), (r + L * r / .36 * .5 + .065, .001, .001)], m_plastik("kron_dugme", "#E8283C", .3), n=22, M=M)
        y.nesne("kron", 40).parent = self.kok
        y = Yapi()
        y.boru(np.array([[0, 0, -.18 * r], [0, 0, .3 * r], [0, 0, .80 * r]]), [.020, .015, .004], m_plastik("kron_ibre", "#E8283C", .3, isima=.15), n=9)
        y.kure(.030, m_plastik("kron_ibre", "#E8283C", .3, isima=.15), nu=9, nv=16)
        self.i = y.nesne("ibre", 50)
        self.i.parent, self.i.location = self.kok, (0, -.070, 0)

    def ayarla(self, sn):
        self.i.rotation_euler.y = TAU * sn / 60
