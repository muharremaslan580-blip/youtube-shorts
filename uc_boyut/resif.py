"""Mercan resifi ve denizatları: kesesi büyüyen, kuyruğu kıvrılan denizatı, yavrular, mercanlar, sallanan yosun, kum, yumurtalar."""
import math

import bpy
import numpy as np

from karakter import Yuz
from okyanus import kabarcik_mesh, kok
from ortak import m_plastik
from varlik import _ara, _dag, halka
from yapi import TAU, Yapi, ekle, malzeme, rot, srgb, tas


# ---------------------------------------------------------------- denizatı
def _omurga(ns, kuyruk=1.0, kivir=0.0, L=1.62):
    """Boyundan kuyruk ucuna (y, z) çizgisi; öne eğim açısı. Gövdenin ortası orijinde."""
    s = np.linspace(0, 1, ns)
    th = np.interp(s, [0, .10, .22, .34, .44, .52, .58], [-.62, -.24, .16, .14, -.16, -.32, -.28]) + kivir * np.sin(math.pi * np.clip(s / .58, 0, 1)) * .5
    q = np.clip((s - .56) / .44, 0, 1)
    th = th + kuyruk * 7.0 * q ** 1.7 + (1 - kuyruk) * .5 * q
    ds = L / (ns - 1)
    y, z = -np.cumsum(np.sin(th)) * ds, -np.cumsum(np.cos(th)) * ds
    k = int(.30 * (ns - 1))
    return s, np.stack([y - y[k], z - z[k]], -1), th


def _kabuk(ns, na, kuyruk=1.0, kivir=0.0, karin=0.0, halka_=26, siv=1.0):
    """Gövde yüzeyi (ns, na, 3); phi=0 karın."""
    s, C, th = _omurga(ns, kuyruk, kivir)
    ph = np.linspace(0, TAU, na, endpoint=False)
    r = np.interp(s, [0, .05, .14, .26, .36, .46, .56, .70, .85, 1], [.072, .082, .112, .150, .148, .108, .078, .056, .036, .013])[:, None]
    on, ya = np.clip(np.cos(ph), 0, 1)[None], np.abs(np.sin(ph))[None]
    B = np.exp(-np.abs((s - .352) / .122) ** 2.7)[:, None] * karin
    testere = (.5 + .5 * np.cos(TAU * halka_ * s))[:, None] ** 3
    duz = 1 - .92 * np.clip(on * 1.6, 0, 1) * (s[:, None] < .56)
    k = 1 + siv * testere * duz * (.045 + .075 * np.clip(np.cos(4 * (ph - math.pi / 4)), 0, 1)[None] ** 6)
    a = r * k + .195 * B * on ** .62 + .085 * B * ya
    N, T = np.stack([-np.cos(th), np.sin(th)], -1), np.stack([-np.sin(th), -np.cos(th)], -1)
    c = C[:, None] + a[..., None] * np.cos(ph)[None, :, None] * N[:, None] + (.05 * B * on)[..., None] * T[:, None]
    return np.stack([a * np.sin(ph)[None] * .92, c[..., 0], c[..., 1]], -1), s, C, th


def _yuzler(ns, na):
    i, j = np.meshgrid(np.arange(ns - 1), np.arange(na), indexing="ij")
    k = lambda a, b: a * na + b % na
    return np.stack([k(i, j), k(i, j + 1), k(i + 1, j + 1), k(i + 1, j)], -1).reshape(-1, 4), i.ravel(), j.ravel()


def _ag(ad, V, F, mats, idx):
    me = bpy.data.meshes.new(ad)
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(F.size)
    me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", (np.arange(len(F)) * 4).astype(np.int32))
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", idx.astype(np.int32))
    me.update(calc_edges=True)
    me.shade_smooth()
    return me


def _kafa(y, renk, koyu, anne, k=1.0, M=None, ayrinti=1.0):
    """Kafatası, boru burun, taç. Merkez orijinde, -Y'ye bakar."""
    n = lambda a: max(6, int(a * ayrinti))
    g, c = m_plastik("denizati" + renk, renk, .38, isima=.10), m_plastik("denizati" + koyu, koyu, .42, isima=.08)
    y.kure((.128, .150, .138), g, c=(0, .015, 0), nu=n(18), nv=n(30), M=M)
    P = _ara([(0, -.06, -.035), (0, -.20, -.080), (0, -.330, -.100)], n(8))
    y.boru(P, np.interp(np.linspace(0, 1, len(P)), [0, .4, .8, 1], [.090, .060, .053, .060]), g, n=n(20), M=M)
    y.kure((.064, .048, .060), g, c=(0, -.332, -.100), nu=n(12), nv=n(20), M=M)
    for i in range(5):                                              # taç
        a = TAU * i / 5 + math.pi / 2
        u = np.array([math.cos(a), math.sin(a)])
        t = np.array([[*(u * .030), .115], [*(u * .055), .165], [*(u * .085), .205]]) + [0, .03, 0]
        y.boru(t, [.026, .018, .012], c, n=n(9), M=M)
        y.kure(.019, c, c=t[-1], nu=n(8), nv=n(12), M=M)
    for i, (py, pz, b) in enumerate(((.150, .055, .050), (.162, -.020, .046), (.150, -.090, .040))):   # ense dikenleri
        y.boru(np.array([[0, py - .02, pz], [0, py + b * .6, pz + .012], [0, py + b, pz + .035]]), [.026, .015, .005], c, n=n(8), M=M)
    if anne:                                                        # saçında çiçek
        for i in range(5):
            a = TAU * i / 5
            y.kure((.034, .012, .034), m_plastik("cicek_d", "#FF4F8B", .5, isima=.14), c=(.105 + .036 * math.cos(a), -.045, .130 + .036 * math.sin(a)), nu=8, nv=12, M=M)
        y.kure((.018, .014, .018), m_plastik("cicek_o", "#FFD23E", .5, isima=.2), c=(.105, -.055, .130), nu=8, nv=12, M=M)


def _yan_yuzgec(renk, r=.10):
    y, a, s = Yapi(), np.linspace(-1.0, 1.0, 15), np.linspace(.12, 1, 6)
    A, S = np.meshgrid(a, s, indexing="ij")
    R = r * S * (1 - .10 * np.cos(14 * A))
    y.izgara(np.stack([R * np.cos(A), .018 * np.sin(14 * A) * S, R * np.sin(A)], -1), m_plastik("yuzgec" + renk, renk, .5, isima=.22))
    return y.mesh("yan_yuzgec", 60)


class DenizAti:
    """-Y'ye bakan denizatı; gövde ortası orijinde, boyu yaklaşık 1.3. .bas kafanın, .yuz yüzün, .kese ağzın nesnesi."""
    NS, NA = 150, 36

    def __init__(self, renk="#FF8F1F", karin="#FFE7B0", koyu="#D9541A", anne=False, biyik=False, iris="#5A3416"):
        self.kok, (V, s, _, _) = kok("denizati"), _kabuk(self.NS, self.NA)
        F, i, j = _yuzler(self.NS, self.NA)
        ph = (j + .5) * TAU / self.NA
        kb = (np.cos(ph) > .60) & (i / self.NS < .60)
        g, kr = m_plastik("denizati" + renk, renk, .38, isima=.10), m_plastik("denizati" + karin, karin, .45, isima=.10)
        self.o = ekle(bpy.data.objects.new("denizati_govde", _ag("govde", V.reshape(-1, 3), F, [g, kr], kb * 1)))
        self.o.parent = self.kok
        u, v = np.meshgrid(np.linspace(0, 1, 26), np.linspace(0, 1, 6), indexing="ij")
        self.u, self.v = u, v
        y = Yapi()
        y.izgara(np.stack([u, v, 0 * u], -1), m_plastik("yuzgec" + koyu, koyu, .5, isima=.22))
        self.sirt = y.nesne("sirt_yuzgeci", 60)
        self.sirt.parent = self.kok
        self.bas = kok("denizati_bas")
        self.bas.parent = self.kok
        y = Yapi()
        _kafa(y, renk, koyu, anne)
        if biyik:
            for q in (1, -1):
                P = _ara([(.004 * q, -.383, -.074), (.050 * q, -.384, -.086), (.092 * q, -.366, -.074), (.112 * q, -.350, -.040)], 6)
                y.boru(P, _dag([.015, .020, .013, .004], len(P)), m_plastik("biyik", "#4A2A16", .5), n=9)
        if anne:
            km = malzeme("kirpik", srgb("#2A1420"), .6)
            for q in (1, -1):
                for a, b in ((.35, .046), (.80, .050), (1.25, .044)):
                    c = np.array([.069 * q, -.150, .038])
                    d = np.array([q * math.cos(a), -.15, math.sin(a)])
                    y.boru(np.stack([c + d * .058, c + d * (.058 + b * .6) + [0, -.010, 0], c + d * (.058 + b) + [0, -.012, .012]]), [.0085, .007, .003], km, n=7)
        k = y.nesne("kafa", 55)
        k.parent = self.bas
        self.yuz = Yuz(self.bas, (0, -.118, .038), .060, renk, 0, 1.15, iris, "#3A1A10" if not anne else "#6A2A5A", "#FF7A6A" if not anne else "#FF6FA0", "#7A1420" if anne else "#4A1512", .30, -2.35, 4.35, .74)
        self.kulak = []
        for q in (1, -1):
            f = ekle(bpy.data.objects.new("yan_yuzgec", _yan_yuzgec(koyu)))
            f.parent, f.location, f.scale = self.bas, (.112 * q, .070, -.030), (q, 1, 1)
            self.kulak.append((f, q))
        self.kese = kok("kese")                                     # kese ağzı: dudak ve karanlık iç
        self.kese.parent = self.kok
        y, K = Yapi(), rot("X", math.pi / 2)
        halka(y, .068, .046, 0, .015, m_plastik("denizati" + koyu, koyu, .42, isima=.08), n=40, m=10, M=K)
        y.kure((.062, .012, .040), malzeme("kese_ic", srgb("#5A1A10"), .7), c=(0, .004, 0), nu=8, nv=24)
        y.nesne("kese_agzi", 55).parent = self.kese
        if anne:                                                    # kese yalnızca babada olur
            for q in self.kese.children:
                q.hide_render = True
        self.ayarla(0)

    def ayarla(self, t, yer=(0, 0, 0), don=0.0, egim=0.0, yat=0.0, karin=0.0, kuyruk=1.0, kivir=0.0, bas=(0, 0, 0), kese=0.0, olcek=1.0, ez=0.0):
        """don: kendi çevresinde; egim: yana; yat: öne; karin: 0-1.4; kuyruk: 1 kıvrık, 0 düz; bas: (yana dön, öne eğ, yana yatır); kese: ağız açıklığı."""
        k = self.kok
        k.location, k.rotation_euler = yer, (yat, egim, don)
        k.scale = (olcek * (1 + .5 * ez), olcek * (1 + .5 * ez), olcek * (1 - ez))
        V, s, C, th = _kabuk(self.NS, self.NA, kuyruk, kivir, karin)
        me = self.o.data
        me.vertices.foreach_set("co", V.astype(np.float32).ravel())
        me.update()
        N = lambda q: np.array([-math.cos(q), math.sin(q)])
        ss = .30 + .17 * self.u.ravel()                             # sırt yüzgeci
        cy, cz, tt = np.interp(ss, s, C[:, 0]), np.interp(ss, s, C[:, 1]), np.interp(ss, s, th)
        r = np.interp(ss, [.26, .36, .46, .56], [.146, .144, .104, .075]) * .97 + .17 * self.v.ravel() * np.sin(math.pi * np.clip(self.u.ravel(), .02, .98)) ** .6
        x = .040 * self.v.ravel() * np.sin(15 * self.u.ravel() - 24 * t)
        self.sirt.data.vertices.foreach_set("co", np.stack([x, cy + r * np.cos(tt), cz - r * np.sin(tt)], -1).astype(np.float32).ravel())
        self.sirt.data.update()
        self.bas.location = (0, C[0, 0] - .012, C[0, 1] + .065)
        self.bas.rotation_euler = (-bas[1], bas[2], bas[0])
        for f, q in self.kulak:
            f.rotation_euler = (0, -.15 * q, q * (.55 + .40 * math.sin(26 * t)))
        i = int(.238 * (self.NS - 1))
        n, p = N(th[i]), V[i, 0]
        self.kese.location = p + np.array([0, n[0], n[1]]) * (.004 + .030 * min(karin, 1.2) * kese) + np.array([0, 0, .012 * kese * min(karin, 1)])
        self.kese.rotation_euler = (math.atan2(-n[1], -n[0]) - .62 * min(karin, 1.2), 0, 0)
        self.kese.scale = (.70 + .45 * kese, 1, .16 + 1.15 * kese)

    def kese_yeri(self):
        """Kese ağzının sahnedeki yeri ve baktığı yön."""
        M = self.kok.matrix_basis @ self.kese.matrix_basis
        p, u = M.to_translation(), M.to_3x3() @ M.to_translation().__class__((0, -1, 0))
        return np.array(p), np.array(u.normalized())


def yavru_mesh(renk="#FFB03A", koyu="#E8641A", ince=False):
    """Minik denizatı (denizatının aynısı, az köşeli); boyu yaklaşık 1.3, kullanırken küçültülür."""
    ns, na = (90, 14) if ince else (54, 9)
    V, *_ , th = _kabuk(ns, na, 1.0, 0, .10, 14, .8)
    _, C, _ = _omurga(ns)
    y = Yapi()
    y.izgara(V, m_plastik("denizati" + renk, renk, .38, isima=.10), kv=True)
    M = tas(0, C[0, 0] - .012, C[0, 1] + .065) @ np.diag([1.45, 1.45, 1.45, 1.0])     # bebek: koca kafa
    _kafa(y, renk, koyu, False, 1, M, .75 if ince else .5)
    b, w = malzeme("yavru_goz", srgb("#16121A"), .12, kat=.8), m_plastik("yavru_ak", "#FFFFFF", .3, isima=.25)
    for q in (1, -1):
        n = (12, 20) if ince else (7, 10)
        y.kure((.052, .036, .058), w, c=(.074 * q, -.112, .036), nu=n[0], nv=n[1], M=M)
        y.kure((.036, .022, .042), b, c=(.072 * q, -.133, .036), nu=n[0], nv=n[1], M=M)
        y.kure(.012, m_plastik("goz_isik", "#FFFFFF", .3, isima=1.2), c=(.082 * q, -.156, .054), nu=5, nv=8, M=M)
    P = np.stack([.030 * np.linspace(-1, 1, 9), 0 * np.linspace(-1, 1, 9) - .382, -.112 + .022 * np.linspace(-1, 1, 9) ** 2], -1)
    y.boru(P, .0055, malzeme("yavru_agiz", srgb("#4A1512"), .5), n=6, M=M)
    r, a = np.meshgrid(np.linspace(.0, .11, 4), np.linspace(.30, .47, 9), indexing="xy")
    s = np.linspace(0, 1, ns)
    cy, cz, tt = np.interp(a, s, C[:, 0]), np.interp(a, s, C[:, 1]), np.interp(a, s, th)
    R = np.interp(a, [.26, .36, .46, .56], [.14, .14, .10, .07]) + r
    y.izgara(np.stack([.018 * np.sin(60 * a) * r / .11, cy + R * np.cos(tt), cz - R * np.sin(tt)], -1), m_plastik("yuzgec" + koyu, koyu, .5, isima=.22))
    return y.mesh("yavru", 60)


RENKLER = (("#FFB03A", "#E8641A"), ("#FF6FA5", "#C22E6E"), ("#FFE04A", "#E09A12"), ("#4FD6E0", "#1489A8"), ("#B98CFF", "#6A3FD0"))


def yumurta_mesh(r=.045, renk="#FF9A5A"):
    """İçi parlak yumurta."""
    y = Yapi()
    y.kure((r, r, r * 1.08), m_plastik("yumurta" + renk, renk, .18, isima=.30), nu=12, nv=18)
    y.kure(r * .22, m_plastik("goz_isik", "#FFFFFF", .3, isima=1.2), c=(-r * .40, -r * .72, r * .52), nu=6, nv=9)
    return y.mesh("yumurta", 60)


# ---------------------------------------------------------------- resif
def dal_mercan(renk="#FF5A6E", tohum=1, h=.6, kalin=.045):
    """Dallanan mercan; dibi orijinde."""
    y, r, m = Yapi(), np.random.default_rng(tohum), m_plastik("mercan" + renk, renk, .6, isima=.12)

    def dal(p, d, L, k, n):
        q = p + d * L
        o = (p + q) / 2 + r.normal(0, .10 * L, 3)
        y.boru(np.stack([p, o, q]), [k, k * .85, k * .72], m, n=9)
        y.kure(k * .74, m, c=q, nu=7, nv=10)
        if n:
            for i in range(r.integers(2, 4)):
                e = d + r.normal(0, .55, 3) * [1, .7, .5] + [0, 0, .25]
                dal(q, e / np.linalg.norm(e), L * r.uniform(.62, .85), k * .72, n - 1)
    for i in range(3):
        d = np.array([r.uniform(-.6, .6), r.uniform(-.3, .3), 1.0])
        dal(np.array([.05 * (i - 1), 0, -.03]), d / np.linalg.norm(d), h * .36, kalin, 3)
    return y.nesne("dal_mercan", 60)


def boru_sunger(renk="#B565F0", tohum=2, h=.5):
    y, r = Yapi(), np.random.default_rng(tohum)
    m, ic = m_plastik("mercan" + renk, renk, .6, isima=.12), malzeme("sunger_ic", srgb("#2A1040"), .8)
    for i in range(6):
        a, u = TAU * i / 6 + r.uniform(-.3, .3), r.uniform(.55, 1.0) * h
        k = r.uniform(.055, .080)
        M = tas(.105 * math.cos(a), .09 * math.sin(a), -.02) @ rot("Y", .22 * math.cos(a)) @ rot("X", -.20 * math.sin(a))
        y.donel([(0, k * .75, k * .75), (u * .5, k * .92, k * .92), (u * .94, k * 1.05, k * 1.05), (u, k * 1.0, k * 1.0), (u * .985, k * .74, k * .74), (u * .8, k * .66, k * .66)], m, n=22, M=M)
        y.donel([(u * .84, k * .68, k * .68), (u * .84, .001, .001)], ic, n=16, M=M)
    return y.nesne("boru_sunger", 55)


def beyin_mercan(renk="#FFC43E", r=.22):
    y = Yapi()
    a, b = np.meshgrid(np.linspace(0, math.pi * .56, 46), np.linspace(0, TAU, 110, endpoint=False), indexing="ij")
    k = 1 + .045 * np.sin(9 * b + 5 * np.sin(5 * a)) * np.sin(a) + .040 * np.sin(17 * a + 3 * np.sin(4 * b))
    y.izgara(np.stack([r * k * np.sin(a) * np.cos(b) * 1.1, r * k * np.sin(a) * np.sin(b), r * k * np.cos(a) * .9], -1), m_plastik("mercan" + renk, renk, .7, isima=.10), kv=True)
    return y.nesne("beyin_mercan", 60)


def yelpaze(renk="#FF8AC4", tohum=4, h=.55):
    """Düz, tüllü yelpaze mercan."""
    y, r, m = Yapi(), np.random.default_rng(tohum), m_plastik("mercan" + renk, renk, .6, isima=.12)

    def dal(p, a, L, k, n):
        q = p + L * np.array([math.sin(a), .06 * r.normal(), math.cos(a)])
        y.boru(np.stack([p, (p + q) / 2, q]), [k, k * .9, k * .8], m, n=6)
        if n:
            for e in (-.38, .36):
                dal(q, a + e + r.uniform(-.12, .12), L * .80, k * .78, n - 1)
    for a in (-.55, -.18, .20, .58):
        dal(np.zeros(3), a, h * .28, .017, 4)
    return y.nesne("yelpaze", 60)


class Yosun:
    """Akıntıda sallanan deniz çayırı; dipler verilen noktalarda. ayarla(t)."""

    def __init__(self, noktalar, h=.55, en=.030, renk="#2FB56A", tohum=1, adet=7):
        r = np.random.default_rng(tohum)
        n = len(noktalar) * adet
        self.p = np.repeat(np.asarray(noktalar, float), adet, 0) + np.c_[r.normal(0, .060, n), r.normal(0, .040, n), np.zeros(n)]
        self.h, self.f, self.e = h * r.uniform(.55, 1.15, n), r.uniform(0, TAU, n), r.uniform(-.25, .25, (n, 2))
        self.s, self.en = np.linspace(0, 1, 9), en
        F = np.concatenate([[[b * 18 + 2 * k, b * 18 + 2 * k + 1, b * 18 + 2 * k + 3, b * 18 + 2 * k + 2] for k in range(8)] for b in range(n)])
        self.o = ekle(bpy.data.objects.new("yosun", _ag("yosun", self._v(0), F, [m_plastik("yosun" + renk, renk, .6, isima=.12)], np.zeros(len(F)))))

    def _v(self, t):
        s = self.s[None]
        x = self.p[:, :1] + self.h[:, None] * (self.e[:, :1] * s + .16 * s ** 1.5 * np.sin(1.9 * t + self.f[:, None] + 2.4 * s))
        y = self.p[:, 1:2] + self.h[:, None] * self.e[:, 1:] * s
        z = self.p[:, 2:] + self.h[:, None] * s
        w = self.en * (1 - s ** 2.5) * .5 + .001
        return np.stack([np.stack([x - w, y, z], -1), np.stack([x + w, y + .004, z], -1)], 2).reshape(-1, 3)

    def ayarla(self, t):
        self.o.data.vertices.foreach_set("co", self._v(t).astype(np.float32).ravel())
        self.o.data.update()


def kum(en=14, on=-5, arka=9, renk="#F0DCA6", tohum=1):
    r = np.random.default_rng(tohum)
    x, y_ = np.meshgrid(np.linspace(-en / 2, en / 2, 160), np.linspace(on, arka, 160), indexing="ij")
    z = .020 * np.sin(9 * y_ + 1.6 * np.sin(1.7 * x)) + .05 * np.sin(1.1 * x + 1) * np.sin(.9 * y_) + .03 * np.sin(2.3 * x - 1.3 * y_ + r.uniform(0, 3))
    y = Yapi()
    y.izgara(np.stack([x, y_, z], -1), malzeme("kum" + renk, srgb(renk), .95, leke=.12, leke_olcek=3))
    return y.nesne("kum", 60)


def denizyildizi(renk="#FF5A3C", r=.10):
    y = Yapi()
    a, s = np.meshgrid(np.linspace(0, TAU, 80, endpoint=False), np.linspace(0, 1, 9), indexing="ij")
    R = r * (.55 + .45 * np.cos(5 * a)) ** .75 + .035
    y.izgara(np.stack([R * s * np.cos(a), R * s * np.sin(a), .035 * (1 - s ** 2) + .004], -1).transpose(1, 0, 2), m_plastik("yildiz" + renk, renk, .6, isima=.10), kv=True)
    return y.nesne("denizyildizi", 60)


def resif(tohum=1, acik=.62, z=0.0, yakin=True):
    """Ortası boş, iki yanı mercanlı deniz dibi. Yosun listesi döner."""
    r = np.random.default_rng(tohum)
    kum().location.z = z
    T = (lambda s: dal_mercan("#FF5A6E", s, .75), lambda s: boru_sunger("#B565F0", s, .55), lambda s: yelpaze("#FF8AC4", s, .70), lambda s: beyin_mercan("#FFC43E", .24),
         lambda s: dal_mercan("#FF9A3C", s, .60), lambda s: boru_sunger("#3EC6E0", s, .45), lambda s: yelpaze("#8A6BFF", s, .80), lambda s: dal_mercan("#E84FA0", s, .55))
    yer = [(-acik - .25, .55), (acik + .22, .50), (-acik - .62, 1.2), (acik + .66, 1.15), (-acik - .05, 1.9), (acik + .10, 2.0), (-acik - 1.3, 2.6), (acik + 1.4, 2.5), (0, 3.4), (-.9, 4.2), (1.0, 4.4)]
    if yakin:
        yer += [(-acik - .05, -.35), (acik + .10, -.30)]
    for i, (x, y) in enumerate(yer):
        o = T[(i + tohum) % len(T)](tohum * 10 + i)
        o.location, o.rotation_euler, o.scale = (x + r.uniform(-.06, .06), y, z - .02), (0, 0, r.uniform(-.4, .4)), (r.uniform(.85, 1.25) * (.62 if i >= 11 else 1),) * 3
    for i in range(3):
        o = denizyildizi(("#FF5A3C", "#FFC43E", "#FF8AC4")[i])
        o.location, o.rotation_euler = (r.uniform(-.55, .55), r.uniform(-.5, .3), z + .02), (0, 0, r.uniform(0, 6))
    Y = [Yosun([(-acik + r.uniform(-.5, .1), .9 + .5 * i, z) for i in range(4)] + [(acik + r.uniform(-.1, .5), .8 + .5 * i, z) for i in range(4)], .75, .034, "#2FB56A", tohum),
         Yosun([(-acik - .30, .05, z), (acik + .34, .0, z), (-.3, 2.6, z), (.5, 2.9, z)], .55, .030, "#8CCB3E", tohum + 1)]
    return Y


def kabarciklar(n=26, merkez=(0, .4, 1.0), kutu=(1.0, .8, 1.3), hiz=.45, tohum=3):
    from ortak import Ucusan
    return Ucusan([kabarcik_mesh(b) for b in (.014, .022, .032)], n, merkez, kutu, (.6, 1.5), hiz, tohum, .2)


class Yavrular:
    """Yavru sürüsü. koy(i, ...) tek tek; fiskir(...) keseden fışkırtıp yerlerine yüzdürür."""

    def __init__(self, n, boy=.17, tohum=1, ince=False):
        M, r = [yavru_mesh(*q, ince=ince) for q in RENKLER], np.random.default_rng(tohum)
        self.o = [ekle(bpy.data.objects.new("yavru", M[i % 5])) for i in range(n)]
        self.b, self.f, self.d = boy * r.uniform(.80, 1.20, n), r.uniform(0, TAU, n), r.uniform(-.9, .9, n)

    def koy(self, i, yer, don=0.0, egim=0.0, k=1.0):
        o = self.o[i]
        o.location, o.rotation_euler, o.scale = yer, (0, egim, don), (max(1e-4, self.b[i] * k),) * 3

    def fiskir(self, t, anlar, p0, hedef, sure=.9):
        p0 = np.asarray(p0, float)
        for i, (a, h) in enumerate(zip(anlar, hedef)):
            u = np.clip((t - a) / sure, 0, 1)
            e = 1 - (1 - u) ** 3
            f, h = self.f[i], np.asarray(h, float)
            y = p0 + (h - p0) * e + [.02 * math.sin(2.3 * t + f), 0, .10 * math.sin(math.pi * e) + .03 * e * math.sin(4.2 * t + f)]
            self.koy(i, y, self.d[i] + (1 - e) * 9, .18 * math.sin(5 * t + f) + (1 - e) * 4, 0 if t < a else .35 + .65 * min(1, u * 2.2))


def simge(erkek=True, r=.12, renk=None):
    """Erkek (ok) ya da dişi (artı) simgesi; halkanın ortası orijinde."""
    y, m, K = Yapi(), m_plastik("simge%d" % erkek, renk or ("#2F7BFF" if erkek else "#FF4F9A"), .3, isima=.25), rot("X", math.pi / 2)
    halka(y, r, r, 0, r * .24, m, n=48, m=14, M=K)
    if erkek:
        d = np.array([.7071, 0, .7071])
        y.boru(np.stack([d * r, d * r * 1.7, d * r * 2.35]), r * .22, m, n=14)
        for q in ((-1, 0, 0), (0, 0, -1)):
            y.boru(np.stack([d * r * 2.35, d * r * 2.35 + np.array(q) * r * .45, d * r * 2.35 + np.array(q) * r * .85]), r * .22, m, n=14)
            y.kure(r * .22, m, c=d * r * 2.35 + np.array(q) * r * .85, nu=8, nv=12)
        y.kure(r * .22, m, c=d * r * 2.35, nu=8, nv=12)
    else:
        y.boru(np.array([[0, 0, -r], [0, 0, -1.8 * r], [0, 0, -2.5 * r]]), r * .22, m, n=14)
        y.boru(np.array([[-.70 * r, 0, -1.75 * r], [0, 0, -1.75 * r], [.70 * r, 0, -1.75 * r]]), r * .22, m, n=14)
        for p in ((0, 0, -2.5 * r), (-.70 * r, 0, -1.75 * r), (.70 * r, 0, -1.75 * r)):
            y.kure(r * .22, m, c=p, nu=8, nv=12)
    return y.nesne("simge", 60)
