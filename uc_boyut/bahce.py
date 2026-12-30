"""Lale bahçesi: yüzlü lale ve soğan, tarla laleleri, yel değirmeni, karlı dağ, yurt, cami, kanal evi, mumlu kaplumbağa; sarıklı Osmanlı ve Hollandalı tüccar."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from karakter import Kollar, Yuz  # noqa: E402
from kutuphane import kumas  # noqa: E402
from okyanus import kok  # noqa: E402
from ortak import m_plastik  # noqa: E402
from varlik import _ara, _dag, halka, sarik  # noqa: E402
from yapi import TAU, Yapi, _dugum, _gurultu, _karisim, _mat, ekle, malzeme, rot, srgb, tas  # noqa: E402

YESIL = "#55A83C"


def nes(ad, me, p=(0, 0, 0)):
    o = ekle(bpy.data.objects.new(ad, me))
    o.location = p
    return o


# ---------------------------------------------------------------- lale
def m_lale(renk="#E4202C", uc="#FFC83A", h=.5):
    """Dipten uca renk değiştiren taç yaprağı (nesnenin kendi z ekseninde)."""
    def kur(nt, b, tc):
        s = _dugum(nt, "ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Object"], s.inputs[0])
        q = _mat(nt, "POWER", _mat(nt, "DIVIDE", s.outputs[2], h, clamp=True), 3.2)
        c = _karisim(nt, q, srgb(renk), srgb(uc))
        nt.links.new(c, b.inputs["Base Color"])
        nt.links.new(c, b.inputs["Emission Color"])
    return malzeme(f"lale{renk}{uc}{h:.3f}", srgb(renk), .40, isima=.16, kat=.2, kur=kur)


def tac_yapraklari(y, r, m, ac=0.0, n=3, faz=0.0, k=1.0, H=2.15, nu=13, nv=16, M=None):
    """n taç yaprağı; dibi z=0, ilk yaprak -Y'de. ac: 0 kapalı, 1 iyice açık."""
    u, v = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv), indexing="ij")
    for i in range(n):
        w = 1.14 * np.sin(math.pi * np.clip(.10 + .90 * v, 0, 1)) ** .62
        R = k * r * (np.sin(math.pi * np.clip(.06 + .62 * v, 0, 1)) ** .75 + (.95 * ac - .13) * v ** 3)
        a = faz + TAU * i / n - math.pi / 2 + u * w
        y.izgara(np.stack([R * np.cos(a), R * np.sin(a), H * r * v * (1 - .08 * u * u * v * v)], -1), m, M=M)


def uzun_yaprak(y, L, w, yon, egim, m, M=None, z0=0.0):
    """Lale yaprağı: dipten çıkıp yon açısına doğru kıvrılan, ortası oluklu şerit."""
    s, u = np.meshgrid(np.linspace(0, 1, 14), np.linspace(-1, 1, 7), indexing="ij")
    d, z = L * egim * s ** 1.8, z0 + L * (s - .42 * egim * s ** 2.4)
    g = w * np.sin(math.pi * np.clip(.16 + .84 * s, 0, 1)) ** .8
    d = d - .30 * g * (1 - u * u)
    c, q = math.cos(yon), math.sin(yon)
    y.izgara(np.stack([d * c - g * u * q, d * q + g * u * c, z], -1), m, M=M)


def lale3(renk="#E4202C", uc="#FFC83A", h=.34, r=.062, ac=.15, tohum=0):
    """Tarla lalesi; dibi z=0."""
    y, q = Yapi(), np.random.default_rng(tohum)
    ys = m_plastik("lale_yaprak", YESIL, .55, isima=.06)
    e = q.uniform(-.03, .03, 2)
    y.boru(np.array([[0, 0, 0], [e[0] * .4, e[1] * .4, h * .5], [e[0], e[1], h]]), .12 * r, ys, n=7)
    T = tas(e[0], e[1], h - .06 * r)
    hh = 2.2 * r + h
    m = m_lale(renk, uc, hh)

    for f, k, H in ((0, 1.0, 2.1), (math.pi / 3, .90, 2.2)):
        tac_yapraklari(y, r, m, ac, 3, f, k, H, 6, 8, M=T)
    for i in range(2):
        uzun_yaprak(y, h * q.uniform(.75, .95), .030, q.uniform(0, TAU), q.uniform(.35, .6), ys)
    return y.mesh("lale", 60)


class LaleK:
    """Yüzlü lale: soğanı z=0'da durur, yüzü -Y. Boyu ≈ boy + 2.2·r. .bas eğilir, .ic sallanır."""

    def __init__(self, r=.26, renk="#E4202C", uc="#FFC83A", boy=.46, sogan_=True, ac=.10, iris="#3D7A2A", kapak=None):
        self.kok, self.ic, self.bas, self.r, self.boy = kok("lalek"), kok("ic"), kok("bas"), r, boy
        self.ic.parent, self.bas.parent, self.bas.location = self.kok, self.ic, (0, 0, boy)
        ys, y = m_plastik("lale_yaprak", YESIL, .55, isima=.06), Yapi()
        y.boru(_ara([(0, 0, .06), (.012, 0, boy * .5), (0, 0, boy + .05)], 6), .155 * r, ys, n=16)
        for yon, L, e in ((.25, .92, .62), (math.pi - .25, .86, .66), (-1.2, .55, .60)):
            uzun_yaprak(y, L * boy, .19 * r + .03, yon, e, ys, z0=.10)
        if sogan_:
            _sogan(y, .60 * r, tas(0, 0, .56 * r), filiz=False)
        y.nesne("govde", 60).parent = self.ic
        y, m = Yapi(), m_lale(renk, uc, 2.25 * r)
        for f, k, H in ((0, 1.0, 2.15), (math.pi / 3, .93, 2.28)):
            tac_yapraklari(y, r, m, ac, 3, f, k, H)
        y.kure((.80 * r, .80 * r, .70 * r), m, c=(0, 0, .82 * r), nu=16, nv=28)
        self.tac = y.nesne("tac", 60)
        self.tac.parent = self.bas
        self.yuz = Yuz(self.bas, (0, -.90 * r, 1.12 * r), .205 * r, kapak or renk, aralik=1.12, iris=iris, kas="#4A1020", yanak="#FF9AA8", egim=.02, agiz_x=.16)
        self.kol = Kollar(self.ic, .078 * r, YESIL, "#FFFFFF", 1.25)

    def ayarla(self, t, sag=(1.15, -.45, .35), sol=(-1.15, -.45, .35), ps="acik", pg="acik", sal=1.0, egik=0.0, bas=(0, 0), **yuz):
        """sag/sol: ekranın sağ/sol eli, omuz hizasına göre r katı. bas: (yana yatış, öne eğiliş, dönüş)."""
        r, z = self.r, .70 * self.boy
        self.ic.rotation_euler = (0, egik + .05 * sal * math.sin(3.1 * t), 0)
        b = (*bas, 0)[:3]
        self.bas.rotation_euler = (b[1], b[0] + .06 * sal * math.sin(3.1 * t + .8), b[2])
        self.yuz.ayarla(**{**dict(acik=1.1, gul=.9, agiz=.3), **yuz})
        P = [np.array(p, float) * r + [0, 0, z] for p in (sag, sol)]
        self.kol.ayarla([((.10 * r, -.05 * r, z), tuple(P[0]), (.05 * r, -.05 * r, -.22 * r), ps), ((-.10 * r, -.05 * r, z), tuple(P[1]), (-.05 * r, -.05 * r, -.22 * r), pg)])


# ---------------------------------------------------------------- soğan
def _sogan(y, r, M, filiz=True):
    m = malzeme("sogan", srgb("#C9853F"), .55, leke=.35, leke_olcek=7, kat=.25, isima=.05)
    z = np.linspace(-1, 1, 30)
    P = [(r * (.98 * c if c < 0 else .98 * c + .62 * max(0, c - .45) ** 1.5), max(.001, r * (1 - c * c) ** .5 * (1 - .22 * max(0, c) ** 2)), max(.001, r * (1 - c * c) ** .5 * (1 - .22 * max(0, c) ** 2))) for c in z]
    y.donel(P, m, n=36, M=M)
    k = malzeme("sogan_damar", srgb("#9A5A24"), .7)
    for i in range(14):
        a = TAU * i / 14 + .11
        c = np.linspace(-.80, .92, 12)
        R = r * (1 - c * c) ** .5 * (1 - .22 * np.clip(c, 0, 1) ** 2) * 1.004
        y.boru(np.stack([R * math.cos(a), R * math.sin(a), r * (.98 * c + .62 * np.clip(c - .45, 0, 1) ** 1.5)], -1), _dag([.004 * r, .016 * r, .004 * r], 12), k, n=5, M=M)
    q = np.random.default_rng(3)
    for i in range(12):                                          # kökler
        a, b = TAU * i / 12, q.uniform(.12, .34)
        y.boru(np.array([[.2 * r * math.cos(a), .2 * r * math.sin(a), -.92 * r], [b * 1.4 * r * math.cos(a), b * 1.4 * r * math.sin(a), -1.08 * r], [b * 2.2 * r * math.cos(a), b * 2.2 * r * math.sin(a), -1.12 * r]]), .025 * r, malzeme("sogan_kok", srgb("#EAD9B0"), .8), n=5, M=M)
    if filiz:
        f = m_plastik("filiz", "#7CC84A", .5, isima=.10)
        for s in (1, -1):
            uzun_yaprak(y, .75 * r, .14 * r, 0 if s > 0 else math.pi, .28, f, M=M @ tas(0, 0, 1.05 * r))


def sogan_mesh(r=.12):
    y = Yapi()
    _sogan(y, r, tas(0, 0, r))
    return y.mesh("sogan", 60)


class SoganK:
    """Yüzlü lale soğanı; altı z=0, yüzü -Y."""

    def __init__(self, r=.28):
        self.kok, self.ic, self.r = kok("soganK"), kok("ic"), r
        self.ic.parent = self.kok
        nes("sogan", sogan_mesh(r)).parent = self.ic
        self.yuz = Yuz(self.ic, (0, -.90 * r, 1.12 * r), .20 * r, "#C9853F", aralik=1.15, iris="#5A3A1E", kas="#5A2E10", yanak="#FF9A6A", agiz_x=.12)
        self.kol = Kollar(self.ic, .072 * r, "#A8682C", "#FFFFFF", 1.25)

    def ayarla(self, t, sag=(1.4, -.4, .9), sol=(-1.4, -.4, .9), ps="acik", pg="acik", **yuz):
        r = self.r
        self.ic.rotation_euler = (0, .05 * math.sin(4 * t), 0)
        self.yuz.ayarla(**{**dict(acik=1.0, gul=1.0, agiz=.3), **yuz})
        self.kol.ayarla([((.86 * r, -.10 * r, .85 * r), tuple(r * np.array(sag)), (.05 * r, 0, -.12 * r), ps), ((-.86 * r, -.10 * r, .85 * r), tuple(r * np.array(sol)), (-.05 * r, 0, -.12 * r), pg)])


# ---------------------------------------------------------------- yapılar
def degirmen(h=1.5):
    """Hollanda yel değirmeni; tabanı z=0, yüzü -Y. Döner: (kök, kanat kökü)."""
    k, y = kok("degirmen"), Yapi()
    g, t, b = malzeme("deg_govde", srgb("#B0573A"), .8, leke=.25, leke_olcek=7, isima=.05), m_plastik("deg_cati", "#3E4A66", .5), m_plastik("deg_beyaz", "#FFFFFF", .5, isima=.10)
    y.donel([(0, .30 * h, .30 * h), (.12 * h, .285 * h, .285 * h), (.62 * h, .19 * h, .19 * h), (.62 * h, .001, .001)], g, n=8)
    halka(y, .290 * h, .290 * h, .26 * h, .018 * h, b, n=40, m=7)
    for i in range(16):
        a = TAU * i / 16
        y.boru(np.array([[.33 * h * math.cos(a), .33 * h * math.sin(a), .26 * h], [.33 * h * math.cos(a), .33 * h * math.sin(a), .33 * h]]), .006 * h, b, n=5)
    halka(y, .33 * h, .33 * h, .33 * h, .008 * h, b, n=40, m=6)
    y.donel([(.255 * h, .34 * h, .34 * h), (.27 * h, .34 * h, .34 * h), (.27 * h, .2 * h, .2 * h)], t, n=32)
    a = np.linspace(0, math.pi / 2, 10)
    y.donel([(.62 * h, .215 * h, .215 * h)] + [(.63 * h + .17 * h * math.sin(q), max(.001, .205 * h * math.cos(q)), max(.001, .205 * h * math.cos(q))) for q in a], t, n=24)
    for z, w in ((.46, .040), (.10, .050)):
        R = (.285 - .19 * (z - .12)) * h * .925
        y.kutu((-w * h, -R - .012 * h, (z - .05) * h), (w * h, -R + .05 * h, (z + .05) * h), b, .004)
        y.kutu((-w * h * .75, -R - .018 * h, (z - .038) * h), (w * h * .75, -R + .02 * h, (z + .038) * h), m_plastik("deg_cam", "#7CC6EE", .2, isima=.2), .003)
    y.nesne("govde", 35).parent = k
    kn, y = kok("kanat"), Yapi()
    kn.parent, kn.location = k, (0, -.25 * h, .70 * h)
    ah = m_plastik("deg_kol", "#7A4A2A", .7)
    y.boru(np.array([[0, .10 * h, 0], [0, -.03 * h, 0]]), .030 * h, ah, n=14)
    for i in range(4):
        M = rot("Y", TAU * i / 4)
        y.kutu((-.012 * h, -.012 * h, 0), (.012 * h, .012 * h, .62 * h), ah, .003, M=M)
        y.kutu((.014 * h, -.004 * h, .12 * h), (.125 * h, .004 * h, .60 * h), b, .002, M=M)
        for j in range(5):
            z = (.12 + .096 * (j + .5)) * h
            y.kutu((.014 * h, -.009 * h, z - .005 * h), (.125 * h, .009 * h, z + .005 * h), ah, .001, M=M)
    y.nesne("kanat", 35).parent = kn
    return k, kn


def m_karli(kaya="#7E86A0", kar="#FFFFFF", z0=1.0, yum=.5):
    """Yükseklikle karlanan kaya (dünya z'si)."""
    def kur(nt, b, tc):
        p = _dugum(nt, "ShaderNodeNewGeometry")
        s = _dugum(nt, "ShaderNodeSeparateXYZ")
        nt.links.new(p.outputs["Position"], s.inputs[0])
        g = _gurultu(nt, tc.outputs["Object"], 1.3, 4)
        z = _mat(nt, "ADD", s.outputs[2], _mat(nt, "MULTIPLY", _mat(nt, "SUBTRACT", g, .5), 2.2 * yum))
        q = _mat(nt, "DIVIDE", _mat(nt, "SUBTRACT", z, z0), .12 * yum + .02, clamp=True)
        nt.links.new(_karisim(nt, q, srgb(kaya), srgb(kar)), b.inputs["Base Color"])
    return malzeme(f"karli{kaya}{z0:.2f}{yum}", srgb(kaya), .95, kur=kur)


def karli_dag(en=4.0, h=3.0, tohum=1, kaya="#7E86A0", z0=None, na=72, nr=30):
    """Sivri, sırtlı dağ; tabanı z=0, ortası orijinde."""
    q = np.random.default_rng(tohum)
    a, p = np.meshgrid(np.linspace(0, TAU, na, endpoint=False), np.linspace(1, 0, nr), indexing="xy")
    s = sum(q.uniform(.5, 1) / k ** .7 * np.cos(k * a + q.uniform(0, TAU) + 1.2 * np.sin(5 * p + k)) for k in (3, 5, 7, 11, 17))
    z = h * (1 - p) ** 1.12 * (1 + .16 * s * p ** .6) + .10 * h * s * p * (1 - p)
    R = en / 2 * p * (1 + .12 * s * p)
    y = Yapi()
    y.izgara(np.stack([R * np.cos(a), R * np.sin(a), np.maximum(z, 0)], -1), m_karli(kaya, "#FFFFFF", z0 or .55 * h, .12 * h), kv=True)
    return y.nesne("dag", 28)


def yurt(r=.60):
    """Keçe çadır; tabanı z=0, kapısı -Y."""
    y = Yapi()
    k, b, s = malzeme("kece_yurt", srgb("#FBF3E2"), .95, leke=.08, isima=.05), m_plastik("yurt_serit", "#D8322E", .6, isima=.06), m_plastik("yurt_sari", "#FFC93A", .6, isima=.06)
    h = .62 * r
    y.donel([(0, r, r), (h, .98 * r, .98 * r), (h + .28 * r, .72 * r, .72 * r), (h + .52 * r, .26 * r, .26 * r), (h + .54 * r, .001, .001)], k, n=44)
    halka(y, .995 * r, .995 * r, h - .03 * r, .055 * r, b, n=60, m=8, basik=.6)
    for i in range(22):
        a = TAU * i / 22
        y.kure((.030 * r, .020 * r, .045 * r), s, c=(0, -1.045 * r, h - .03 * r), nu=6, nv=9, M=rot("Z", a))
    halka(y, .27 * r, .27 * r, h + .53 * r, .035 * r, m_plastik("yurt_ahsap", "#A8622C", .7), n=30, m=7)
    for i in range(9):
        a = TAU * i / 9 + .2
        y.boru(np.array([[.27 * r * math.cos(a), .27 * r * math.sin(a), h + .54 * r], [.74 * r * math.cos(a), .74 * r * math.sin(a), h + .29 * r], [1.0 * r * math.cos(a), 1.0 * r * math.sin(a), h + .01 * r]]), .010 * r, b, n=5)
    y.kutu((-.24 * r, -1.03 * r, 0), (.24 * r, -.9 * r, .60 * r), m_plastik("yurt_kapi", "#2E7FC4", .5, isima=.05), .02 * r)
    y.kutu((-.18 * r, -1.045 * r, .04 * r), (-.01 * r, -.95 * r, .55 * r), s, .01 * r)
    y.kutu((.01 * r, -1.045 * r, .04 * r), (.18 * r, -.95 * r, .55 * r), s, .01 * r)
    return y.nesne("yurt", 40)


def cami(k=1.0, minare=2):
    """Kubbeli, minareli küçük İstanbul camisi; tabanı z=0, yüzü -Y."""
    y = Yapi()
    t, u, a = malzeme("cami_tas", srgb("#F3E3C2"), .85, leke=.10, leke_olcek=3, isima=.05), m_plastik("cami_kursun", "#6F86A8", .5, isima=.04), malzeme("hel_altin0.55", srgb("#F0B030"), .26, metal=.55, isima=.10)
    pn = m_plastik("cami_cam", "#3C6EA8", .3, isima=.12)

    def kubbe(x, yy, z, r):
        q = np.linspace(0, math.pi / 2, 12)
        y.donel([(z - .06 * r, 1.04 * r, 1.04 * r), (z, 1.04 * r, 1.04 * r)] + [(z + .92 * r * math.sin(b), max(.001, r * math.cos(b)), max(.001, r * math.cos(b))) for b in q], u, n=30, M=tas(x, yy, 0))
        y.boru(np.array([[x, yy, z + .9 * r], [x, yy, z + 1.18 * r]]), .025 * r + .004, a, n=6)
        y.kure(.05 * r + .006, a, c=(x, yy, z + 1.05 * r), nu=6, nv=9)
    y.kutu((-.95 * k, -.5 * k, 0), (.95 * k, .8 * k, .70 * k), t, .02 * k)
    y.kutu((-.62 * k, -.36 * k, .70 * k), (.62 * k, .7 * k, .98 * k), t, .02 * k)
    y.donel([(.98 * k, .52 * k, .52 * k), (1.16 * k, .52 * k, .52 * k)], t, n=30, M=tas(0, .15 * k, 0))
    kubbe(0, .15 * k, 1.16 * k, .52 * k)
    for x, r, z in ((-.62, .25, .72), (.62, .25, .72)):
        kubbe(x * k, -.12 * k, z * k, r * k)
    kubbe(0, -.40 * k, .80 * k, .26 * k)
    for i in range(7):
        x = (-.78 + .26 * i) * k
        y.kutu((x - .07 * k, -.515 * k, .10 * k), (x + .07 * k, -.45 * k, .42 * k), pn, .01 * k)
        y.kure((.07 * k, .03 * k, .08 * k), pn, c=(x, -.492 * k, .42 * k), nu=8, nv=12)
    X = {2: (-1.12, 1.12), 4: (-1.12, 1.12, -1.55, 1.55)}[minare]
    for i, x in enumerate(X):
        z = (2.35 if i < 2 else 2.0) * k
        M = tas(x * k, .1 * k, 0)
        y.donel([(0, .115 * k, .115 * k), (.5 * k, .10 * k, .10 * k), (.56 * k, .075 * k, .075 * k), (z, .066 * k, .066 * k)], t, n=14, M=M)
        for q in (.55, .80):
            y.donel([(z * q - .06 * k, .07 * k, .07 * k), (z * q, .125 * k, .125 * k), (z * q + .06 * k, .125 * k, .125 * k), (z * q + .06 * k, .07 * k, .07 * k)], t, n=18, M=M)
        y.donel([(z, .088 * k, .088 * k), (z + .36 * k, .001, .001)], u, n=16, M=M)
        y.kure(.026 * k, a, c=(0, 0, z + .40 * k), nu=6, nv=9, M=M)
    return y.nesne("cami", 40)


def kanal_evi(en=.60, h=1.45, d=.5, renk="#B4452F", tur=0, isikli=False):
    """Basamaklı alınlıklı Hollanda kanal evi; tabanı z=0, yüzü -Y."""
    y = Yapi()
    m, b, c = malzeme("kev" + renk, srgb(renk), .85, leke=.18, leke_olcek=8, isima=.05), m_plastik("kev_beyaz", "#FFF9EC", .5, isima=.10), m_plastik("kev_cam" + str(isikli), "#FFD978" if isikli else "#5F86A8", .2, isima=.55 if isikli else .12)
    y.kutu((-en / 2, 0, 0), (en / 2, d, h), m, .01)
    if tur == 0:                                                 # basamaklı
        for i in range(5):
            w = en / 2 * (1 - i / 5.4)
            y.kutu((-w, 0, h + i * .085), (w, .09, h + (i + 1) * .085), m, .004)
            y.kutu((-w - .012, -.012, h + (i + 1) * .085 - .012), (w + .012, .10, h + (i + 1) * .085 + .010), b, .003)
    elif tur == 1:                                               # çan biçimli
        q = np.linspace(0, 1, 16)
        w = en / 2 * np.interp(q, [0, .25, .55, .8, 1], [1.0, .62, .50, .46, .12])
        for a, e, f in zip(q[:-1], w[:-1], w[1:]):
            y.kutu((-(e + f) / 2, 0, h + a * .46), ((e + f) / 2, .09, h + (a + 1 / 15) * .46 + .002), m, .0)
        y.boru(np.stack([np.concatenate([-w, w[::-1]]), 0 * np.concatenate([w, w]) - .006, h + .46 * np.concatenate([q, q[::-1]])], -1), .018, b, n=7)
        y.kure(.05, b, c=(0, .03, h + .49), nu=8, nv=12)
    else:                                                        # üçgen
        y.ucgen([(-en / 2, 0, h), (en / 2, 0, h), (0, 0, h + .46), (-en / 2, d, h), (en / 2, d, h), (0, d, h + .46)], [[0, 1, 2], [3, 5, 4], [0, 2, 5], [0, 5, 3], [1, 4, 5], [1, 5, 2]], m)
        y.boru(np.array([[-en / 2 - .02, -.008, h - .01], [0, -.008, h + .475], [en / 2 + .02, -.008, h - .01]]), .020, b, n=7)
    y.boru(np.array([[0, .02, h + .27], [0, -.16, h + .27]]), .012, m_plastik("kev_kiris", "#4A2E1C", .7), n=7)
    kat = 3 if h > 1.3 else 2
    for j in range(kat):
        z = .56 + j * (h - .56) / kat
        for x in (-.27, .27):
            y.kutu((x * en - .075, -.014, z), (x * en + .075, .02, z + .24), b, .004)
            y.kutu((x * en - .060, -.020, z + .015), (x * en + .060, .02, z + .225), c, .002)
            y.kutu((x * en - .005, -.026, z + .015), (x * en + .005, 0, z + .225), b, .001)
            y.kutu((x * en - .060, -.026, z + .115), (x * en + .060, 0, z + .125), b, .001)
    y.kutu((-.095, -.016, 0), (.095, .02, .42), b, .004)
    y.kutu((-.075, -.024, 0), (.075, .02, .40), m_plastik("kev_kapi%d" % tur, ("#2F7A4A", "#2E5FA8", "#8E2430")[tur], .4), .004)
    y.kure(.010, malzeme("hel_altin0.55", srgb("#F0B030"), .26, metal=.55), c=(.050, -.032, .20), nu=6, nv=8)
    return y.nesne("kanal_evi", 30)


# ---------------------------------------------------------------- kaplumbağa
class Kaplumbaga:
    """Sırtında mum taşıyan kaplumbağa; -Y'ye bakar, ayağı z=0. ayarla(t)."""

    def __init__(self, r=.20, mumlu=True, isik=0.0):
        from antik import alev_mesh
        self.kok, self.r = kok("kaplumbaga"), r
        g, k, d = m_plastik("kap_deri", "#86B84A", .6, isima=.06), malzeme("kap_kabuk", srgb("#9A6A2E"), .4, kat=.4, isima=.05), m_plastik("kap_desen", "#E2B650", .4, isima=.08)
        y, a = Yapi(), np.linspace(0, math.pi / 2, 14)
        y.donel([(.36 * r, .96 * r, 1.12 * r), (.34 * r, 1.04 * r, 1.20 * r), (.42 * r, 1.04 * r, 1.20 * r)] + [(.42 * r + .74 * r * math.sin(q), max(.001, 1.0 * r * math.cos(q)), max(.001, 1.16 * r * math.cos(q))) for q in a], k, n=40)
        for i, (th, n, b) in enumerate(((0, 1, .34), (.72, 6, .24), (1.22, 11, .17))):    # kabuk desenleri
            for j in range(n):
                f = TAU * j / n + .3 * i
                N = np.array([math.sin(th) * math.cos(f), math.sin(th) * math.sin(f), math.cos(th)])
                p = N * [1.0 * r, 1.16 * r, .74 * r] + [0, 0, .42 * r]
                M = np.eye(4)
                z = N / [1.0, 1.16, .74]
                z /= np.linalg.norm(z)
                x = np.cross([0, 1, .01], z)
                x /= np.linalg.norm(x)
                M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(z, x), z, p
                y.donel([(-.02 * r, b * r, b * r), (.035 * r, .92 * b * r, .92 * b * r), (.050 * r, .70 * b * r, .70 * b * r), (.052 * r, .001, .001)], d, n=6, M=M)
        y.kure((.80 * r, .98 * r, .22 * r), g, c=(0, 0, .34 * r), nu=10, nv=24)
        y.boru(np.array([[0, 1.0 * r, .34 * r], [0, 1.28 * r, .28 * r], [0, 1.42 * r, .22 * r]]), [.10 * r, .06 * r, .01 * r], g, n=8)
        y.nesne("govde", 50).parent = self.kok
        self.bacak = []
        for x, yy in ((-.72, -.66), (.72, -.66), (-.72, .66), (.72, .66)):
            y = Yapi()
            y.boru(np.array([[0, 0, .12 * r], [.10 * r * np.sign(x), 0, -.12 * r], [.12 * r * np.sign(x), -.04 * r, -.30 * r]]), [.20 * r, .19 * r, .20 * r], g, n=12)
            o = y.nesne("bacak", 60)
            o.parent, o.location = self.kok, (x * r, yy * r, .32 * r)
            self.bacak.append(o)
        self.bas = kok("bas")
        self.bas.parent, self.bas.location = self.kok, (0, -1.10 * r, .52 * r)
        y = Yapi()
        y.boru(np.array([[0, .22 * r, -.10 * r], [0, -.10 * r, .06 * r], [0, -.22 * r, .22 * r]]), [.20 * r, .19 * r, .22 * r], g, n=14)
        y.kure((.36 * r, .38 * r, .34 * r), g, c=(0, -.34 * r, .36 * r), nu=14, nv=24)
        y.nesne("bas", 60).parent = self.bas
        self.yuz = Yuz(self.bas, (0, -.58 * r, .46 * r), .115 * r, "#86B84A", aralik=1.25, iris="#4A2A12", kas="#4A6A1E", yanak="#FF9A8A", agiz_x=.55)
        self.alev = []
        if mumlu:
            y = Yapi()
            y.donel([(1.16 * r, .24 * r, .24 * r), (1.20 * r, .26 * r, .26 * r), (1.22 * r, .10 * r, .10 * r)], malzeme("hel_altin0.55", srgb("#F0B030"), .26, metal=.55, isima=.10), n=20)
            y.donel([(1.20 * r, .13 * r, .13 * r), (1.78 * r, .12 * r, .12 * r), (1.80 * r, .08 * r, .08 * r), (1.80 * r, .001, .001)], malzeme("mum_beyaz", srgb("#FFF4D8"), .5, isima=.30), n=16)
            y.nesne("mum", 40).parent = self.kok
            o = nes("alev", alev_mesh(.52 * r, .13 * r), (0, 0, 1.80 * r))
            o.parent, o.visible_shadow = self.kok, False
            self.alev.append(o)
            if isik:
                from kutuphane import lamba
                l = lamba((0, 0, 2.2 * r), isik, "#FFB45A", .06)
                l.parent = self.kok

    def ayarla(self, t, hiz=1.0, **yuz):
        r = self.r
        for i, o in enumerate(self.bacak):
            s = math.sin(5.2 * t * hiz + (0, math.pi, math.pi, 0)[i])
            o.rotation_euler = (.50 * s, 0, 0)
            o.location.z = .32 * r + .05 * r * max(0, math.cos(5.2 * t * hiz + (0, math.pi, math.pi, 0)[i]))
        self.bas.rotation_euler = (.06 * math.sin(5.2 * t), .10 * math.sin(2.6 * t), 0)
        for o in self.alev:
            o.scale = (1 + .10 * math.sin(23 * t), 1, 1 + .16 * math.sin(17 * t + 1))
        self.yuz.ayarla(**{**dict(acik=.8, gul=1.0, agiz=.15), **yuz})


# ---------------------------------------------------------------- insanlar
def _sakal(y, B, renk, k=1.0):
    m = malzeme("sakal" + renk, srgb(renk), .85, kabart=(46, .5))
    for x, yy, z, r in ((.052, 0, 1.556, .050), (.040, .040, 1.566, .046), (.040, -.040, 1.566, .046), (.012, .070, 1.596, .036), (.012, -.070, 1.596, .036), (.050, 0, 1.522, .034), (-.006, .082, 1.630, .024), (-.006, -.082, 1.630, .024)):
        y.kure((r, r, 1.12 * r * k), m, c=(x, yy, z), nu=9, nv=14, M=B)


def osmanli_ek(sakal="#4A2C18", tepe="#B3202A", lale_=("#E4202C", "#FFC83A"), sarikli=True, kusak="#C8302E"):
    """Büyük beyaz sarık, üstünde lale; sakal, kuşak."""
    def ek(y, G, B):
        if sarikli:
            b = malzeme("tulbent", srgb("#FFFBF0"), .85, kabart=(60, .25), isima=.10)
            sarik(y, (0, 0, 1.800), .182, .108, b, M=B, n=80, sarim=6, derin=.10)
            a = np.linspace(0, math.pi / 2, 9)
            y.donel([(1.880 + .060 * math.sin(q), max(.001, .070 * math.cos(q)), max(.001, .070 * math.cos(q))) for q in a], m_plastik("kavuk_tepe" + tepe, tepe, .7), n=22, M=B)
            if lale_:
                M = B @ tas(.140, -.075, 1.780) @ rot("Y", .34) @ rot("X", .26)
                y.boru(np.array([[0, 0, -.02], [0, 0, .13]]), .007, m_plastik("lale_yaprak", YESIL, .55, isima=.06), n=6, M=M)
                k = m_plastik("sarik_lale" + lale_[0], lale_[0], .4, isima=.16)
                for f, q in ((0, 1.0), (math.pi / 3, .9)):
                    tac_yapraklari(y, .036, k, .12, 3, f, q, 2.2, 7, 9, M=M @ tas(0, 0, .12))
        if sakal:
            _sakal(y, B, sakal)
        k = kumas(kusak)
        for z in (.930, .960, .990):
            halka(y, .170, .208, z, .022, k, n=40, m=8, M=G)
        halka(y, .175, .213, .960, .010, malzeme("hel_altin0.55", srgb("#F0B030"), .26, metal=.55, isima=.10), n=40, m=6, M=G)
    return ek


def tuccar_ek(sakal="#8A4A22", serit="#C9A23A"):
    """1630'ların Hollandalı tüccarı: geniş kenarlı siyah şapka, kırmalı beyaz yaka."""
    def ek(y, G, B):
        from ankara import _dantel_yaka
        _dantel_yaka(y, G, .165)
        k, M = malzeme("tuccar_sapka", srgb("#23242C"), .7, leke=.1), B @ tas(-.004, 0, 0) @ rot("Y", -.06)
        y.donel([(1.742, .100, .092), (1.746, .205, .200), (1.756, .207, .202), (1.762, .112, .102), (1.880, .088, .080), (1.888, .080, .074), (1.889, .001, .001)], k, n=44, M=M)
        halka(y, .114, .104, 1.776, .013, m_plastik("tuccar_serit" + serit, serit, .5), n=40, m=8, M=M)
        y.kutu((.112, -.024, 1.758), (.126, .024, 1.798), malzeme("hel_altin0.55", srgb("#F0B030"), .26, metal=.55, isima=.10), .003, M=M)
        if sakal:
            _sakal(y, B, sakal, .8)
    return ek


def harf_kup(harf, b=.24, renk="#E4202C", yazi="#FFFFFF"):
    """Harfli oyuncak küp; tabanı z=0, yüzü -Y."""
    from ortak import yazi3
    k, y = kok("harf_kup"), Yapi()
    y.kutu((-b / 2, -b / 2, 0), (b / 2, b / 2, b), m_plastik("kup" + renk, renk, .35, isima=.10), b * .10)
    y.nesne("kup", 40).parent = k
    o = yazi3(harf, b * .60, m_plastik("kup_harf" + yazi, yazi, .4, isima=.25), b * .08, b * .010)
    o.parent, o.location = k, (0, -b / 2 - b * .02, b * (.50 if harf not in "ÜİÖ" else .46))
    return k


# ---------------------------------------------------------------- ufak eşya
def sikke(r=.04):
    y = Yapi()
    y.donel([(-.12 * r, .001, .001), (-.12 * r, .92 * r, .92 * r), (-.06 * r, r, r), (.06 * r, r, r), (.12 * r, .92 * r, .92 * r), (.07 * r, .78 * r, .78 * r), (.07 * r, .001, .001)], malzeme("sikke", srgb("#FFC232"), .28, metal=.55, isima=.20), n=26)
    return y.mesh("sikke", 40)


def kral_taci(r=.14):
    """Beş uçlu taç; tabanı z=0."""
    y, al = Yapi(), malzeme("hel_altin0.55", srgb("#F0B030"), .26, metal=.55, isima=.10)
    n = 60
    a = np.arange(n) * TAU / n
    h = .55 * r + .62 * r * np.abs(1 - 2 * ((np.arange(n) * 5 / n) % 1)) ** 1.1
    for k, s in ((1.0, 1), (.93, -1)):
        y.izgara(np.stack([np.stack([k * r * np.cos(a), k * r * np.sin(a), 0 * a], -1), np.stack([1.12 * k * r * np.cos(a), 1.12 * k * r * np.sin(a), h], -1)]), al, kv=True)
    halka(y, 1.02 * r, 1.02 * r, .08 * r, .085 * r, al, n=44, m=8)
    for i in range(5):
        b = TAU * i / 5
        y.kure(.095 * r, m_plastik("tac_tas%d" % (i % 2), ("#E4202C", "#2E9BE6")[i % 2], .15, isima=.25), c=(1.12 * r * math.cos(b), 1.12 * r * math.sin(b), 1.22 * r), nu=8, nv=12)
        b += TAU / 10
        y.kure(.075 * r, m_plastik("tac_tas%d" % ((i + 1) % 2), ("#E4202C", "#2E9BE6")[(i + 1) % 2], .15, isima=.25), c=(1.06 * r * math.cos(b), 1.06 * r * math.sin(b), .30 * r), nu=8, nv=12)
    return y.nesne("tac", 50)


def bavul(w=.26):
    """Yolculuk bavulu; sapının ortası orijinde, gövdesi aşağıda."""
    y, m, k = Yapi(), malzeme("bavul", srgb("#A8602C"), .55, leke=.2, leke_olcek=5), m_plastik("bavul_kayis", "#5A2E14", .5)
    h = .72 * w
    y.kutu((-w / 2, -.16 * w, -.16 * w - h), (w / 2, .16 * w, -.16 * w), m, .05 * w)
    for x in (-.30, .30):
        y.kutu((x * w - .04 * w, -.175 * w, -.17 * w - h), (x * w + .04 * w, .175 * w, -.15 * w), k, .01 * w)
    y.boru(_ara([(-.16 * w, 0, -.15 * w), (-.14 * w, 0, -.02 * w), (0, 0, 0), (.14 * w, 0, -.02 * w), (.16 * w, 0, -.15 * w)], 5), .028 * w, k, n=8)
    y.donel([(0, .13 * w, .13 * w), (.01 * w, .13 * w, .13 * w), (.01 * w, .001, .001)], m_plastik("bavul_etiket", "#FFFFFF", .5, isima=.1), n=20, M=tas(0, -.162 * w, -.16 * w - .5 * h) @ rot("X", math.pi / 2))
    y.kure((.05 * w, .012 * w, .065 * w), m_plastik("bavul_lale", "#E4202C", .4, isima=.2), c=(0, -.176 * w, -.15 * w - .5 * h), nu=8, nv=12)
    return y.nesne("bavul", 40)


KAFTAN = (("#1E6FB0", "#F2C24A"), ("#B3202A", "#F6D27A"), ("#1F8A5B", "#FFE08A"), ("#7A3FA0", "#FFD36A"))


def kaftanli(yer, don, olcek, poz, i=0, sakal="#4A2C18", sarikli=True, durus=None, **k):
    """Osmanlı kıyafetli kişi: ipek kaftan, kürk yaka, büyük sarık."""
    from ev import Kisi
    from varlik import m_kurk, m_saray
    z, m = KAFTAN[i % 4]
    return Kisi(yer, don, olcek, poz, durus, giysi=m_saray("lale_kaftan%d" % (i % 4), z, m, (10, 7)), yaka=m_kurk(), sac=None if sarikli else sakal, biyik=sakal, ek=osmanli_ek(sakal, sarikli=sarikli, kusak=("#C8302E", "#2F7FC4", "#C8302E", "#2FA36B")[i % 4]), **k)


def tuccar(yer, don, olcek, poz, i=0, durus=None, **k):
    """1630'ların Hollandalı tüccarı."""
    from ev import Kisi
    from londra import pantolon
    r, s = (("#2A2C38", "#8A4A22"), ("#3A2A44", "#C98B3A"), ("#24403A", "#3A2618"))[i % 3]
    m = Kisi(yer, don, olcek, poz, durus, giysi=kumas(r), sac=s, biyik=s, etek=False, ek=tuccar_ek(s), **k)
    pantolon(r, "#14151A").parent = m.o
    return m


def tuy_kalem(boy=.55, renk="#2E8FE0"):
    """Kocaman renkli tüy kalem: ucu orijinde, +Z yönünde."""
    y, t = Yapi(), np.linspace(0, 1, 30)
    orta = np.stack([.10 * boy * t ** 2, 0 * t, boy * t], -1)
    y.boru(orta, _dag([.004, .012, .010, .003], 30), m_plastik("tuyk_sap", "#FFF6DC", .4, isima=.12), n=9)
    g = np.where(t < .24, 0, np.sin(math.pi * np.clip((t - .24) / .76, 0, 1) ** .62) ** .7) * .15 * boy
    v = np.linspace(-1, 1, 9)
    y.izgara(np.stack([orta[:, None, 0] + v * g[:, None] * np.where(v > 0, 1.0, .72), -.20 * np.abs(v) * g[:, None], orta[:, None, 2] - .30 * np.abs(v) * g[:, None]], -1), m_plastik("tuyk" + renk, renk, .7, isima=.14))
    y.donel([(-.004, .001, .001), (.05 * boy, .011, .011)], m_plastik("tuyk_uc", "#2A2230", .3), n=9)
    return y.nesne("tuy_kalem", 60)


def fener(r=.07, renk="#FFB33A"):
    """Işıklı kâğıt fener; ipi orijinde, gövdesi aşağıda."""
    y, m = Yapi(), malzeme("fener" + renk, srgb(renk), .6, isima=1.0)
    z = np.linspace(-1, 1, 13)
    y.donel([(-1.35 * r + r * a, max(.25 * r, r * (1 - a * a) ** .5 * (1 + .04 * math.cos(9 * math.pi * a))), max(.25 * r, r * (1 - a * a) ** .5 * (1 + .04 * math.cos(9 * math.pi * a)))) for a in z], m, n=22)
    k = m_plastik("fener_agiz", "#7A2A1E", .5)
    for s in (-2.36, -.36):
        y.donel([(s * r - .05 * r, .32 * r, .32 * r), (s * r + .06 * r, .32 * r, .32 * r)], k, n=16, kapak=True)
    y.boru(np.array([[0, 0, 0], [0, 0, -.34 * r]]), .03 * r, k, n=5)
    return y.nesne("fener", 40)
