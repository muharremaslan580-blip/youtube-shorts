"""Fabrika takımı: salon, yüzlü dev pres, yüzlü robot kol, yürüyen bant, boya havuzu, 1913 işi siyah araba, işçi kasketi."""
import math

import bpy
import numpy as np

from karakter import Yuz, _Yenilenen
from kutuphane import _yalniz_kamera, kumas
from okyanus import kok
from ortak import m_plastik, m_resim, resimli
from otomobil import m_krom, m_lastik
from varlik import Kumas, _ara, _dag, halka
from yapi import TAU, Yapi, ekle, malzeme, rot, srgb, tas

m_koyu = lambda: malzeme("fab_koyu", srgb("#3B4554"), .45, metal=.25)
m_pirinc = lambda: malzeme("fab_pirinc", srgb("#F0B63A"), .22, metal=.62, isima=.08)


def levha(y, x0, x1, z0, z1, yy, mat, uv=(1, 1)):
    """-Y'ye bakan resimli dikdörtgen."""
    P = np.array([[[x0, yy, z0], [x0, yy, z1]], [[x1, yy, z0], [x1, yy, z1]]], float)
    y.izgara(P, mat, uv=uv)


def salon(ad="fab_duvar", y=3.4, z=2.05, en=10.4, boy=7.4, zemin="fab_zemin", isima=.92, kat=3):
    """Arka duvar resmi ve zemin."""
    f = resimli("fon", en, boy, m_resim(ad, 1, isima=isima))
    f.location = (0, y, z)
    _yalniz_kamera(f)
    if zemin:
        q = Yapi()
        P = np.array([[[-4.5, -4.5, 0], [-4.5, y, 0]], [[4.5, -4.5, 0], [4.5, y, 0]]], float)
        q.izgara(P, m_resim(zemin, .32), uv=(kat, kat))
        q.nesne("zemin", 0)
    return f


# ---------------------------------------------------------------- pres
class Pres:
    """Dev pres; -Y'ye bakar, tezgâhın üstü z=.60. ayarla(p): 0 yukarıda, 1 basmış."""
    UST, ALT = 1.20, .655

    def __init__(self, renk="#FFC22E", yuz=True):
        self.kok = kok("pres")
        g, k, kr, se = m_plastik("pres" + renk, renk, .32, isima=.06), m_koyu(), m_krom(), m_resim("fab_serit", .5, isima=.10)
        y = Yapi()
        y.kutu((-.82, -.44, 0), (.82, .44, .50), g, .04)
        levha(y, -.74, .74, .14, .36, -.446, se, (3, 1))
        y.kutu((-.68, -.38, .48), (.68, .38, .60), k, .02)
        for sx in (1, -1):
            for sy in (1, -1):
                y.donel([(.46, .085, .085), (.54, .085, .085), (.55, .050, .050), (1.54, .050, .050)], kr, n=22, M=tas(.735 * sx, .32 * sy, 0))
        y.kutu((-.86, -.46, 1.50), (.86, .46, 2.02), g, .07)
        for sx in (1, -1):                                        # manometre ve uyarı lambası
            y.donel([(0, .085, .085), (.03, .085, .085), (.035, .070, .070), (.02, .066, .066), (.02, .001, .001)], k, n=28, M=tas(.62 * sx, -.455, 1.80) @ rot("X", math.pi / 2))
            y.donel([(.022, .064, .064), (.023, .001, .001)], m_plastik("kadran", "#FFFFFF", .4, isima=.25), n=28, M=tas(.62 * sx, -.455, 1.80) @ rot("X", math.pi / 2))
            y.boru(np.array([[.62 * sx, -.486, 1.80], [.635 * sx, -.488, 1.825], [.655 * sx, -.488, 1.845]]), .006, m_plastik("ibre", "#E8283C", .4), n=6)
            y.kure((.05, .05, .06), malzeme("alarm", srgb("#FF3B30"), .2, isima=.9), c=(.62 * sx, 0, 2.05), nu=9, nv=18)
        y.nesne("pres", 40).parent = self.kok
        y = Yapi()
        y.kutu((-.66, -.40, .10), (.66, .40, .30), g, .03)
        levha(y, -.60, .60, .13, .27, -.406, se, (3, 1))
        y.kutu((-.62, -.36, 0), (.62, .36, .12), k, .02)
        for x in (-.34, .34):
            y.donel([(.28, .13, .13), (.36, .13, .13), (.37, .085, .085), (1.0, .085, .085)], kr, n=26, M=tas(x, 0, 0))
        self.koc = y.nesne("koc", 40)
        self.koc.parent = self.kok
        self.yuz = Yuz(self.kok, (0, -.455, 1.82), .105, renk, 0, 1.30, "#2A6FB8", "#3A2412", None, "#7A2A10", .25, -1.42, .25, 1.35) if yuz else None

    def ayarla(self, p=0.0, titre=0.0):
        self.koc.location.z = self.UST + (self.ALT - self.UST) * p
        self.kok.location = (titre * .6, 0, titre)


# ---------------------------------------------------------------- robot kol
class Robot:
    """Turuncu robot kol, yüzü başında. ayarla(hedef, yon): hedef uç noktası, yon ucun baktığı yön."""

    def __init__(self, yer=(0, 0, 0), renk="#FF7A1A", uc="pense", L=(.66, .62), omuz=.46, yuz=True, iris="#2A6FB8", k=1.0):
        self.yer, self.renk, self.uc, self.L, self.omuz, self.k = np.array(yer, float), renk, uc, (L[0] * k, L[1] * k), omuz * k, k
        self.g, self.bas = _Yenilenen("robot"), kok("robot_bas")
        self.bas.scale = (k,) * 3
        self.yuz = Yuz(self.bas, (0, -.105, .025), .062, renk, 0, 1.12, iris, "#3A2412", None, "#7A2A10", .20, -1.35, .42, 1.0) if yuz else None

    def ayarla(self, hedef, yon=(0, 0, -1), dirsek=1, kavra=0.0, bas=(0, 0, 0)):
        k, y = self.k, Yapi()
        g, d, kr = m_plastik("robot" + self.renk, self.renk, .30, isima=.07), m_koyu(), m_krom()
        H, u = np.array(hedef, float), np.array(yon, float)
        u /= np.linalg.norm(u)
        W = H - u * .33 * k                                       # baş
        S = self.yer + [0, 0, self.omuz]
        v = W - S
        r = np.linalg.norm(v)
        a, b = self.L
        r1 = min(r, (a + b) * .999)
        v /= r + 1e-9
        W = S + v * r1
        ya = (a * a + r1 * r1 - b * b) / (2 * r1)
        n = np.array([0, 0, 1.0]) - v * v[2]
        if np.linalg.norm(n) < .2:
            n = np.array([-np.sign(v[0] or 1), 0, .3])
            n -= v * (n @ v)
        n = n / np.linalg.norm(n) * dirsek
        D = S + v * ya + n * math.sqrt(max(0, a * a - ya * ya))
        o = tas(*self.yer) @ np.diag([k, k, k, 1.0])
        y.donel([(0, .20, .20), (.05, .20, .20), (.06, .16, .16), (.16, .15, .15), (.17, .13, .13)], d, n=36, M=o)
        y.donel([(.16, .135, .135), (.30, .125, .125), (.40, .10, .10), (.42, .05, .05)], g, n=36, M=o)
        y.kure(.115 * k, d, c=S, nu=14, nv=24)
        y.boru(np.stack([S, (S + D) / 2, D]), [.085 * k, .070 * k, .070 * k], g, n=22)
        y.kure(.095 * k, d, c=D, nu=14, nv=24)
        y.boru(np.stack([D, (D + W) / 2, W]), [.070 * k, .055 * k, .050 * k], g, n=22)
        for P, c in ((S, .070), (D, .058)):                       # eklem kapakları
            y.donel([(.0, c * k, c * k), (.012, c * k, c * k), (.016, .001, .001)], kr, n=24, M=tas(P[0], P[1] - (.108 if c > .06 else .088) * k, P[2]) @ rot("X", math.pi / 2))
        h = _ara([S + n * .05 * k, D + n * .16 * k + [0, -.02 * k, 0], (D + W) / 2 + n * .13 * k, W + n * .05 * k], 8)
        y.boru(h, .014 * k, malzeme("hortum", srgb("#1E2229"), .5), n=8)
        T = np.eye(4)                                             # ucun ekseni: +Z = yon
        s = np.cross(u, [0, 1, 0])
        s = s / np.linalg.norm(s) if np.linalg.norm(s) > .1 else np.array([1.0, 0, 0])
        T[:3, 0], T[:3, 1], T[:3, 2], T[:3, 3] = s, np.cross(u, s), u, W
        T = T @ np.diag([k, k, k, 1.0])
        y.donel([(.08, .055, .055), (.15, .050, .050), (.17, .036, .036)], d, n=24, M=T)
        if self.uc == "pense":
            y.kutu((-.075, -.030, .165), (.075, .030, .205), d, .01, M=T)
            for q in (1, -1):
                x = q * (.062 - .034 * kavra)
                y.boru(np.array([[x, 0, .19], [x + q * .024, 0, .25], [x + q * .010, 0, .33]]), [.020, .018, .012], kr, n=10, M=T)
        elif self.uc == "kaynak":
            ba = malzeme("bakir", srgb("#E08A4A"), .3, metal=.5, isima=.08)
            y.boru(np.array([[0, 0, .16], [0, 0, .24], [0, 0, .30]]), [.026, .024, .014], ba, n=14, M=T)
            y.boru(np.array([[0, 0, .29], [0, 0, .31], [0, 0, .335]]), [.010, .008, .005], kr, n=9, M=T)
        elif self.uc == "sprey":
            y.kutu((-.035, -.035, .16), (.035, .035, .25), kr, .01, M=T)
            y.donel([(.25, .030, .030), (.30, .045, .045), (.305, .020, .020)], d, n=20, M=T)
        y.kure((.125 * k, .115 * k, .115 * k), g, c=W, nu=18, nv=30)
        for q in (1, -1):                                         # kulak kapakları
            y.donel([(0, .050 * k, .050 * k), (.022 * k, .046 * k, .046 * k), (.026 * k, .001, .001)], d, n=20, M=tas(W[0] + .112 * k * q, W[1], W[2]) @ rot("Y", math.pi / 2 * q))
        y.boru(np.array([W + [0, 0, .10 * k], W + [0, 0, .16 * k], W + [0, 0, .20 * k]]), .008 * k, d, n=7)
        y.kure(.022 * k, malzeme("anten", srgb("#FF3B30"), .3, isima=.8), c=W + [0, 0, .215 * k], nu=8, nv=14)
        self.g.koy(y, 45)
        self.bas.location, self.bas.rotation_euler = W, bas
        self.W = W
        return W


class Siperlik:
    """Robotun kaynakçı maskesi (baş boşluğuna bağlanır). ayarla(p): 0 kalkık, 1 inik."""

    def __init__(self, robot):
        y, m = Yapi(), m_plastik("siper", "#2B3340", .3)
        a, b = np.meshgrid(np.linspace(-1.25, 1.25, 26), np.linspace(-.62, .85, 14), indexing="ij")
        for r in (.215, .205):
            y.izgara(np.stack([r * np.sin(a) * .92, -r * np.cos(a), .205 * b + .02], -1)[:, ::(1 if r > .21 else -1)], m)
        a, b = np.meshgrid(np.linspace(-.62, .62, 16), np.linspace(-.05, .42, 6), indexing="ij")
        y.izgara(np.stack([.219 * np.sin(a) * .92, -.219 * np.cos(a), .205 * b + .02], -1), malzeme("siper_cam", srgb("#19C37D"), .08, kat=1.0, isima=.35))
        self.o = y.nesne("siper", 60)
        self.o.parent = robot.bas

    def ayarla(self, p=1.0):
        self.o.rotation_euler = (-1.25 * (1 - p), 0, 0)
        self.o.location = (0, .03 * (1 - p), .055 * (1 - p))


# ---------------------------------------------------------------- bant, havuz
class Bant:
    """X boyunca yürüyen bant; üstü z. ayarla(s): gidilen yol."""

    def __init__(self, uz=6.0, en=.9, z=.42, renk="#2C5BA8", y0=0.0, d=.24, koyu="#2A303B"):
        self.d = d
        y = Yapi()
        g, k = m_plastik("bant" + renk, renk, .4, isima=.05), malzeme("bant_ust" + koyu, srgb(koyu), .6)
        y.kutu((-uz / 2, y0 - en / 2, z - .05), (uz / 2, y0 + en / 2, z - .004), k, .004)
        for q in (1, -1):
            y.kutu((-uz / 2, y0 + q * (en / 2 + .035) - .035, z - .14), (uz / 2, y0 + q * (en / 2 + .035) + .035, z + .030), g, .012)
        for i in range(int(uz / .9) + 1):
            for q in (1, -1):
                x = -uz / 2 + .3 + .9 * i
                y.kutu((x - .04, y0 + q * (en / 2 + .035) - .03, 0), (x + .04, y0 + q * (en / 2 + .035) + .03, z - .12), g, .008)
        for i in range(int(uz / .3)):
            x = -uz / 2 + .15 + .3 * i
            y.donel([(0, .038, .038), (.012, .036, .036), (.014, .001, .001)], m_krom(), n=16, M=tas(x, y0 - en / 2 - .071, z - .055) @ rot("X", math.pi / 2))
        y.nesne("bant", 40)
        y = Yapi()
        n = int(uz / d) + 1
        for i in range(n):
            x = -uz / 2 + d * i
            y.kutu((x - .012, y0 - en / 2 + .01, z - .006), (x + .012, y0 + en / 2 - .01, z + .006), malzeme("bant_cizgi", srgb("#596273"), .5), .003)
        self.o = y.nesne("cizgiler", 40)

    def ayarla(self, s):
        self.o.location.x = (s % self.d) - self.d * .0


class Havuz:
    """Boya dolu tank; yüzey dalgalanır. dalga: [(x, y, an, güç)] halkalar."""

    def __init__(self, renk="#1FB6C9", en=2.0, boy=1.5, z=.62, dis="#E6EDF4"):
        self.z, self.dalga, self.en, self.boy = z, [], en, boy
        y, g = Yapi(), m_plastik("tank" + dis, dis, .35, isima=.06)
        a, b, k = en / 2, boy / 2, .07
        for p, q in (((-a - k, -b - k, 0), (a + k, -b, z + .10)), ((-a - k, b, 0), (a + k, b + k, z + .10)), ((-a - k, -b, 0), (-a, b, z + .10)), ((a, -b, 0), (a + k, b, z + .10))):
            y.kutu(p, q, g, .02)
        levha(y, -a, a, z - .20, z - .04, -b - k - .004, m_resim("fab_serit", .5, isima=.10), (4, 1))
        bo = m_koyu()
        y.boru(np.array([[a - .20, -b - .14, 0], [a - .20, -b - .14, .22], [a - .20, -b - .14, .34], [a - .20, -b - .05, .38]]), .045, bo, n=14)
        halka(y, .085, .085, 0, .014, m_plastik("vana", "#E8283C", .4, isima=.1), n=28, m=8, M=tas(a - .20, -b - .20, .20) @ rot("X", math.pi / 2))
        y.nesne("tank", 40)
        self.k = Kumas("boya", self._f, 96, 76, malzeme("boya_yuzey" + renk, srgb(renk), .07, kat=1.0, isima=.16))

    def _f(self, u, v, t):
        x, y = (u - .5) * self.en, (v - .5) * self.boy
        h = .010 * np.sin(7 * x + 3 * t) * np.cos(6 * y - 2.2 * t) + .006 * np.sin(13 * x - 9 * y + 4 * t)
        for a, b, an, g in self.dalga:
            q = t - an
            if q > 0:
                r = np.sqrt((x - a) ** 2 + (y - b) ** 2)
                h = h + g * np.exp(-1.7 * q) * np.sin(15 * r - 13 * q) * np.exp(-((r - .75 * q) / .42) ** 2)
        return np.stack([x, y, self.z + h], -1)

    def ayarla(self, t):
        self.k.ayarla(t)


# ---------------------------------------------------------------- 1913 işi araba
def _yay_serit(y, c, r, a0, a1, x0, x1, kal, mat, n=22, uz=None):
    """Tekerlek üstü çamurluk: YZ düzleminde yay, X'te genişlik. uz: yaya eklenecek düz uçlar [(y, z), ...]."""
    a = np.linspace(a0, a1, n)
    A = np.stack([c[1] + r * np.cos(a), c[2] + r * np.sin(a)], -1)
    N = np.stack([np.cos(a), np.sin(a)], -1)
    if uz is not None:
        A, N = np.vstack([A, uz]), np.vstack([N, np.repeat([[0, 1.0]], len(uz), 0)])
    P = np.stack([np.stack([np.full(len(A), x), A[:, 0] + N[:, 0] * k, A[:, 1] + N[:, 1] * k], -1) for x, k in ((x0, 0), (x1, 0), (x1, kal), (x0, kal))], 1)
    y.izgara(P, mat, kv=True, kapak=True)


def telli_teker(r=.25, en=.055, renk="#C98B45", n=12):
    """Tahta parmaklı ince tekerlek; ekseni X."""
    y, M, t = Yapi(), rot("Y", math.pi / 2), malzeme("parmak" + renk, srgb(renk), .5, isima=.05)
    halka(y, r - .028, r - .028, 0, .028, m_lastik(), n=44, m=10, M=M)
    halka(y, r - .058, r - .058, 0, .014, t, n=44, m=8, M=M)
    for i in range(n):
        a = TAU * i / n
        y.boru(np.array([[0, 0, 0], [0, .5 * (r - .06) * math.cos(a), .5 * (r - .06) * math.sin(a)], [0, (r - .055) * math.cos(a), (r - .055) * math.sin(a)]]), .0105, t, n=7)
    y.donel([(-.045, .034, .034), (.045, .034, .034), (.060, .022, .022), (.062, .001, .001)], m_pirinc(), n=18, M=M)
    return y.mesh("telli", 45)


class EskiAraba:
    """Siyah, pirinç farlı, bıyıklı ilk seri araba; -Y'ye bakar, tekerlek tabanı z=0. parca: "sasi", "teker", "govde", "tente" ayrı ayrı gizlenebilir."""
    _M = {}

    def __init__(self, yuz=True, renk="#1B1D24"):
        self.kok, self.p = kok("eski"), {}
        if (renk, "sasi") not in self._M:
            self._kur(renk)
        for ad in ("sasi", "govde", "tente"):
            o = ekle(bpy.data.objects.new(ad, self._M[renk, ad]))
            o.parent, self.p[ad] = self.kok, o
        self.teker = []
        for x, y0 in ((.40, -.56), (-.40, -.56), (.40, .56), (-.40, .56)):
            o = ekle(bpy.data.objects.new("teker", self._M[renk, "teker"]))
            o.parent, o.location, o["yan"] = self.kok, (x, y0, .25), 1 if x > 0 else -1
            self.teker.append(o)
        self.yuz = Yuz(self.kok, (0, -.775, .545), .085, "#F0B63A", 0, 2.25, "#6B4423", "#22242C", None, "#22242C", .25, -1.75, .55, 1.25) if yuz else None
        if yuz:                                                   # pala bıyık
            y, m = Yapi(), malzeme("eski_biyik", srgb("#7A4A24"), .7)
            for s in (1, -1):
                P = _ara([(.0, -.830, .452), (.075 * s, -.845, .432), (.150 * s, -.835, .446), (.195 * s, -.815, .492)], 7)
                y.boru(P, _dag([.026, .036, .026, .006], len(P)), m, n=14)
            self.p["biyik"] = y.nesne("biyik", 60)
            self.p["biyik"].parent = self.kok

    @classmethod
    def _kur(cls, renk):
        s, pr, d = m_plastik("eski" + renk, renk, .14, isima=.03), m_pirinc(), m_plastik("eski_deri", "#8A3B22", .55, isima=.05)
        y = Yapi()                                                # şasi
        ds = m_plastik("eski_sasi", "#4A5160", .5)
        for q in (1, -1):
            y.kutu((.20 * q - .025, -.74, .27), (.20 * q + .025, .74, .33), ds, .008)
            y.boru(np.array([[-.38, .56 * q, .25], [0, .56 * q, .25], [.38, .56 * q, .25]]), .022, ds, n=10)
        y.kutu((-.13, -.62, .26), (.13, -.30, .50), m_plastik("eski_motor", "#A7B0BD", .4, isima=.05), .02)
        for i in range(4):
            y.donel([(.50, .026, .026), (.54, .026, .026), (.55, .010, .010), (.58, .010, .010)], pr, n=12, M=tas(0, -.58 + .08 * i, 0))
        cls._M[renk, "sasi"] = y.mesh("sasi", 40)
        cls._M[renk, "teker"] = telli_teker()
        y = Yapi()                                                # gövde
        P = [np.array([[-w, yy, .34], [-w, yy, zz - .10], [-w * .55, yy, zz], [w * .55, yy, zz], [w, yy, zz - .10], [w, yy, .34]]) for yy, w, zz in ((-.72, .17, .66), (-.50, .19, .68), (-.27, .24, .71))]
        y.izgara(np.stack(P), s, kv=True, kapak=True)
        y.kutu((-.185, -.755, .33), (.185, -.715, .69), pr, .03)      # radyatör
        y.kutu((-.145, -.764, .37), (.145, -.750, .64), malzeme("petek", srgb("#5B6470"), .5, metal=.3), .01)
        y.donel([(.69, .030, .030), (.72, .030, .030), (.735, .012, .012), (.75, .001, .001)], pr, n=16, M=tas(0, -.735, 0))
        y.kutu((-.27, -.30, .31), (.27, .74, .40), s, .02)           # tekne
        for q in (1, -1):
            y.kutu((.27 * q - .022, -.30, .36), (.27 * q + .022, .74, .62), s, .015)
        y.kutu((-.28, .70, .36), (.28, .745, .74), s, .02)
        y.kutu((-.27, -.31, .36), (.27, -.27, .70), s, .015)
        for y0 in (-.02, .44):                                    # koltuklar
            y.kutu((-.25, y0 - .10, .40), (.25, y0 + .16, .52), d, .04)
            y.kutu((-.25, y0 + .12, .46), (.25, y0 + .22, .82), d, .045)
        for q in (1, -1):                                         # ön cam çerçevesi
            y.boru(np.array([[.255 * q, -.28, .68], [.255 * q, -.27, .88], [.255 * q, -.25, 1.06]]), .012, pr, n=9)
            c = (0, -.56, .25)
            _yay_serit(y, (0, -.56, .25), .30, math.radians(168), math.radians(28), .33 * q, .47 * q, .016, s, uz=[(-.24, .33), (-.16, .25)])
            _yay_serit(y, (0, .56, .25), .30, math.radians(152), math.radians(-5), .33 * q, .47 * q, .016, s)
            y.kutu((min(.29 * q, .47 * q), -.20, .235), (max(.29 * q, .47 * q), .30, .262), m_plastik("basamak", "#6B4A2E", .7), .006)
            y.donel([(0, .098, .098), (.05, .104, .104), (.075, .092, .092)], pr, n=30, M=tas(.191 * q, -.735, .545) @ rot("X", math.pi / 2))
        y.boru(np.array([[-.255, -.25, 1.06], [0, -.25, 1.06], [.255, -.25, 1.06]]), .012, pr, n=9)
        y.boru(np.array([[-.255, -.27, .87], [0, -.27, .87], [.255, -.27, .87]]), .008, pr, n=8)
        halka(y, .10, .10, 0, .011, s, n=30, m=8, M=tas(.12, -.13, .82) @ rot("X", .9))
        y.boru(np.array([[.12, -.13, .82], [.12, -.20, .72], [.12, -.26, .64]]), .010, pr, n=7)
        cls._M[renk, "govde"] = y.mesh("govde", 40)
        y, tn = Yapi(), kumas("#23252D", .8)                       # tente
        u, v = np.meshgrid(np.linspace(-1, 1, 15), np.linspace(-.34, .80, 9), indexing="ij")
        for k, ters in ((0, 1), (.018, -1)):
            y.izgara(np.stack([.31 * u, v, 1.20 - .055 * u ** 4 - .05 * np.abs(u) ** 9 + k + .012 * np.cos(9 * v)], -1)[:, ::ters], tn)
        y.boru(np.stack([np.concatenate([np.linspace(-.31, .31, 9)]), np.full(9, -.34), 1.205 - .10 * np.linspace(-1, 1, 9) ** 6], -1), .014, tn, n=8)
        y.boru(np.stack([np.concatenate([np.linspace(-.31, .31, 9)]), np.full(9, .80), 1.205 - .10 * np.linspace(-1, 1, 9) ** 6], -1), .014, tn, n=8)
        for q in (1, -1):
            for y0, y1 in ((-.25, -.30), (.30, .20), (.70, .74)):
                y.boru(np.array([[.262 * q, y0, .60 if y0 > 0 else 1.05], [.275 * q, (y0 + y1) / 2, .86 if y0 > 0 else 1.08], [.295 * q, y1, 1.11]]), .011, m_koyu(), n=8)
        cls._M[renk, "tente"] = y.mesh("tente", 50)

    def ayarla(self, yer=(0, 0, 0), don=0.0, donus=0.0, olcek=1.0, ez=0.0, yat=0.0, egim=0.0):
        K = self.kok
        K.location, K.rotation_euler, K.scale = yer, (yat, egim, don), (olcek * (1 + .4 * ez), olcek * (1 + .4 * ez), olcek * (1 - ez))
        for o in self.teker:
            o.rotation_euler = (donus, 0, 0) if o["yan"] > 0 else (-donus, 0, math.pi)

    def goster(self, *adlar):
        """Yalnız bu parçalar görünsün: sasi, teker, govde, tente, biyik."""
        for a, o in self.p.items():
            o.hide_render = a not in adlar
        for o in self.teker:
            o.hide_render = "teker" not in adlar
        if self.yuz:
            self.yuz.o.hide_render = "biyik" not in adlar


# ---------------------------------------------------------------- işçi
def kasket(renk="#6B5138"):
    """Kisi(ek=...) için düz kasket."""
    def ciz(y, G, B):
        k, M = kumas(renk), B @ tas(.004, 0, 0) @ rot("Y", .10)
        y.donel([(1.728, .108, .097), (1.752, .124, .114), (1.780, .134, .126), (1.803, .118, .112), (1.815, .070, .066), (1.818, .002, .002)], k, n=44, M=M)
        y.kure((.085, .078, .012), k, c=(.105, 0, 1.742), nu=9, nv=26, M=M)
        y.kure((.014, .014, .010), k, c=(0, 0, 1.822), nu=7, nv=12, M=M)
    return ciz


# ---------------------------------------------------------------- ışık ve düğün süsleri
def isik(h=(0, 0, .8), g=90, dolgu="#FFD9A0"):
    from sahne import alan_isigi
    alan_isigi((-1.8, -3.2, 2.8), h, g, 1.2, "#FFFFFF")
    alan_isigi((2.2, -1.8, 1.6), h, g * .35, .9, dolgu)
    alan_isigi((0, 1.2, 3.2), h, g * .5, 1.5, "#FFFFFF")


def papyon(k=1.0, renk="#1B1D24"):
    y, m = Yapi(), m_plastik("papyon" + renk, renk, .45, isima=.03)
    for s in (1, -1):
        y.donel([(.0, .020, .028), (.05, .040, .058), (.105, .048, .078), (.125, .040, .070), (.13, .001, .001)], m, n=24, M=np.diag([k, k, k, 1.0]) @ rot("Y", math.pi / 2 * s))
    y.kure((.030 * k, .040 * k, .034 * k), m, nu=10, nv=16)
    return y.nesne("papyon", 50)


def silindir_sapka(k=1.0):
    y, m = Yapi(), malzeme("silindir2", srgb("#1B1D24"), .30, kumas=.3)
    y.donel([(0, .20 * k, .20 * k), (.012 * k, .205 * k, .205 * k), (.024 * k, .19 * k, .19 * k), (.030 * k, .125 * k, .125 * k), (.20 * k, .122 * k, .122 * k), (.27 * k, .138 * k, .138 * k), (.278 * k, .130 * k, .130 * k), (.278 * k, .001, .001)], m, n=48, kapak=True)
    halka(y, .126 * k, .126 * k, .055 * k, .020 * k, m_plastik("sapka_bant", "#E8283C", .5), n=44, m=8, basik=1.5)
    return y.nesne("silindir", 45)


def yuzuk(r=.20):
    """Tek taş; halkası XZ düzleminde, ortası orijinde, taşı üstte."""
    y, al = Yapi(), malzeme("yuzuk", srgb("#FFC33A"), .16, metal=.70, isima=.12)
    halka(y, r, r, 0, r * .13, al, n=60, m=14, M=rot("X", math.pi / 2))
    for i in range(6):
        a = TAU * i / 6
        y.boru(np.array([[.20 * r * math.cos(a), .20 * r * math.sin(a), r * 1.05], [.34 * r * math.cos(a), .34 * r * math.sin(a), r * 1.30], [.36 * r * math.cos(a), .36 * r * math.sin(a), r * 1.50]]), r * .035, al, n=7)
    o = y.nesne("yuzuk", 50)
    y = Yapi()
    y.donel([(r * 1.02, .001, .001), (r * 1.42, r * .46, r * .46), (r * 1.48, r * .46, r * .46), (r * 1.62, r * .28, r * .28), (r * 1.62, .001, .001)], malzeme("elmas", srgb("#C9F1FF"), .03, kat=1.0, isima=.42), n=10)
    e = y.nesne("elmas", 0)
    e.parent = o
    return o


def dugun_cani(k=1.0):
    """Altın çan ve kurdelesi; asıldığı nokta orijin."""
    y, al = Yapi(), malzeme("dugun_can", srgb("#FFC02E"), .20, metal=.62, isima=.10)
    y.donel([(-.40 * k, .175 * k, .175 * k), (-.385 * k, .190 * k, .190 * k), (-.36 * k, .165 * k, .165 * k), (-.25 * k, .125 * k, .125 * k), (-.13 * k, .108 * k, .108 * k), (-.07 * k, .070 * k, .070 * k), (-.045 * k, .001, .001)], al, n=44)
    y.kure(.045 * k, al, c=(0, 0, -.41 * k), nu=9, nv=16)
    m = m_plastik("kurdele", "#FF5C93", .5, isima=.08)
    for s in (1, -1):
        y.donel([(0, .014 * k, .020 * k), (.06 * k, .034 * k, .052 * k), (.10 * k, .030 * k, .050 * k), (.11 * k, .001, .001)], m, n=20, M=tas(0, 0, -.03 * k) @ rot("Y", (math.pi / 2 - .35) * s))
        y.boru(np.array([[0, -.02 * k, -.03 * k], [.05 * s * k, -.03 * k, -.11 * k], [.075 * s * k, -.03 * k, -.20 * k]]), [.014 * k, .020 * k, .010 * k], m, n=9, basik=.4)
    y.kure(.026 * k, m, c=(0, -.01 * k, -.03 * k), nu=8, nv=14)
    return y.nesne("dugun_can", 45)


def cicek_kemeri(w=1.05, h=1.75, tohum=5, r=.085, sik=74):
    """Çiçekli düğün kemeri; ayakları x=±w, tepesi z=h."""
    g, y = np.random.default_rng(tohum), Yapi()
    yp = [m_plastik("kemer_yaprak" + c, c, .7, isima=.05) for c in ("#3FA34D", "#5BBF62")]
    ck = [m_plastik("kemer_cicek" + c, c, .6, isima=.16) for c in ("#FFFFFF", "#FF8FB8", "#FFD0E0", "#FF5C8E")]
    sr = m_plastik("kemer_orta", "#FFD23E", .5, isima=.3)
    d = h - w
    L = 2 * d + math.pi * w
    for i in range(sik * 3):
        s = L * (i + g.uniform(0, 1)) / (sik * 3)
        if s < d:
            p, n = np.array([-w, 0, s]), np.array([-1.0, 0, 0])
        elif s < d + math.pi * w:
            a = math.pi - (s - d) / w
            p, n = np.array([w * math.cos(a), 0, d + w * math.sin(a)]), np.array([math.cos(a), 0, math.sin(a)])
        else:
            p, n = np.array([w, 0, L - s]), np.array([1.0, 0, 0])
        b = g.uniform(0, TAU)
        c = p + r * (n * math.cos(b) - np.array([0, 1.0, 0]) * abs(math.sin(b)) * 1.1)
        if i % 3:
            y.kure((.052, .022, .052), yp[i % 2], c=c + [0, .03, 0], nu=5, nv=8)
            continue
        q, m = g.uniform(.034, .056), ck[int(g.integers(0, 4))]
        for j in range(5):
            e = TAU * j / 5 + b
            y.kure((q * .62, q * .34, q * .62), m, c=c + [q * .62 * math.cos(e), -.012, q * .62 * math.sin(e)], nu=5, nv=9)
        y.kure(q * .34, sr, c=c + [0, -.030, 0], nu=5, nv=8)
    return y.nesne("kemer", 60)
