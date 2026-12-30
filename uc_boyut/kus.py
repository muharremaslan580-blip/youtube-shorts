"""Kuş dünyası: boynu eğilip bükülen, rengi değişen flamingo; gri yavru, yuva ve yumurta, yüzlü karides, alg, sürü (duran ve uçan), sulak alan, İzmir Saat Kulesi."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from canli import goz  # noqa: E402
from karakter import Kollar, Yuz, _Yenilenen  # noqa: E402
from kutup import dirsek  # noqa: E402
from okyanus import kok  # noqa: E402
from ortak import m_plastik  # noqa: E402
from varlik import _ara, _dag, halka  # noqa: E402
from yapi import TAU, Yapi, ekle, malzeme, rot, srgb, tas  # noqa: E402

GOVDE = [(0, "#DADCE2"), (.35, "#FFE3EA"), (.65, "#FFB3C9"), (1.0, "#FF7FA8"), (1.35, "#FF4C88")]
KANAT = [(0, "#A9AEBB"), (.35, "#F3C6D2"), (.65, "#FF8DB0"), (1.0, "#FF4F86"), (1.35, "#F01F68")]


def nes(ad, me, p=(0, 0, 0)):
    o = ekle(bpy.data.objects.new(ad, me))
    o.location = p
    return o


def _ton(R, k):
    x = [a for a, _ in R]
    C = np.array([srgb(c) for _, c in R])
    return tuple(np.interp(k, x, C[:, i]) for i in range(3)) + (1.0,)


def _boya(m, c):
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = c
    b.inputs["Emission Color"].default_value = c


# ---------------------------------------------------------------- flamingo
def boyun(H, n=30, dusuk=None):
    """Gövdeden başa S kıvrımı; H: başın yeri (gövde ekseninde)."""
    H = np.asarray(H, float)
    P = np.array([.16, 0, .93])
    w = np.clip((H[2] - .55) / .60, 0, 1) if dusuk is None else 1 - dusuk
    w = w * w * (3 - 2 * w)
    a, b = np.array([.40, 0, .05]) * w + np.array([.34, 0, .34]) * (1 - w), np.array([-.52, 0, -.10]) * w + np.array([.02, 0, .62]) * (1 - w)
    s = np.linspace(0, 1, n)[:, None]
    return (1 - s) ** 3 * P + 3 * (1 - s) ** 2 * s * (P + a) + 3 * (1 - s) * s ** 2 * (H + b) + s ** 3 * H


def _govde_ciz(y, m, mk, kanat=True):
    y.kure((.255, .150, .160), m, c=(0, 0, 0), nu=18, nv=30, M=tas(0, 0, .86) @ rot("Y", -.20))
    y.kure((.12, .10, .11), m, c=(.13, 0, .92), nu=12, nv=20)
    for i, (a, b) in enumerate(((0, 0), (.22, .05), (-.22, .05), (.42, .12), (-.42, .12))):             # kuyruk
        y.kure((.105, .030, .022), mk if i % 2 else m, c=(-.085, 0, 0), nu=8, nv=12, M=tas(-.20, 0, .88) @ rot("Z", a) @ rot("Y", -.35 - b))


def _kanat_mesh(m, mk, yan):
    """Omzu orijinde, aşağı-arkaya sarkan kanat."""
    y, k = Yapi(), m_plastik("flam_siyah", "#2B2230", .5)
    y.kure((.175, .032, .092), m, c=(-.05, 0, -.055), nu=12, nv=22)
    for i in range(5):
        y.kure((.105 - .006 * i, .016, .030), mk, c=(-.10 - .012 * i, yan * .012, -.040 - .026 * i), nu=8, nv=12, M=rot("Y", .16 - .05 * i))
    for i in range(3):
        y.kure((.065, .012, .020), k, c=(-.185 - .008 * i, yan * .004, -.085 - .022 * i), nu=7, nv=10, M=rot("Y", .10))
    return y.mesh("kanat", 60)


def _bas_ciz(y, M, m, mk, acik=1.0, bak=(0, 0), agiz=0.0, kas=0.0, kizgin=0.0, gul=.5, iris="#2E7FC4", kirpik=True, gozlu=True, k=1.0):
    """Kafa: ortası M'nin orijininde, gagası +X."""
    kr, si = m_plastik("gaga_acik", "#FFE9DC", .35, isima=.10), m_plastik("gaga_siyah", "#241C24", .25)
    y.kure((.092, .074, .078), m, nu=16, nv=26, M=M)
    U = _ara([(.045, 0, -.004), (.105, 0, .000), (.152, 0, -.030), (.172, 0, -.085)], 7)
    n = len(U)
    c = int(n * .62)
    R = _dag([.052, .047, .036, .012], n)
    y.boru(U[:c + 1], R[:c + 1], kr, n=16, M=M)
    y.boru(U[c:], R[c:] * 1.02, si, n=16, M=M)
    y.kure(.012, si, c=tuple(U[-1]), nu=6, nv=9, M=M)
    L = _ara([(.0, 0, 0), (.055, 0, -.012), (.100, 0, -.046)], 7)
    A = M @ tas(.045, 0, -.036) @ rot("Y", .06 + .75 * agiz)
    y.boru(L, _dag([.038, .030, .009], len(L)), kr, n=14, M=A)
    if agiz > .1:
        y.kure((.040, .026, .014 + .012 * agiz), m_plastik("gaga_ic", "#B3193F", .5), c=(.030, 0, .010), nu=8, nv=12, M=A)
    if not gozlu:
        for s in (1, -1):
            y.kure(.014, si, c=(.040, .062 * s, .030), nu=7, nv=10, M=M)
        return
    ks = m_plastik("flam_kas", "#A8124E", .5)
    for s in (1, -1):
        yy, z, r = .050 * s, .046, .043
        goz(y, M, (.040, yy, z), r, acik, bak, iris, m, .35 * max(0, gul), .55 * s, bebek=.50)
        if kirpik:
            for j, a in enumerate((.35, .72, 1.08)):
                d = np.array([.62, s * (.35 + .55 * a), .30 + .35 * np.clip(acik, 0, 1)])
                d /= np.linalg.norm(d)
                p = np.array([.040, yy, z]) + d * r * 1.06
                y.boru(np.stack([p, p + .55 * r * d + [0, 0, .10 * r], p + .85 * r * d + [0, 0, .45 * r]]), [.0050, .0042, .0010], si, n=5, M=M)
        i, o = 1.40 + .30 * kas - .5 * kizgin, 1.25 + .30 * kas + .35 * kizgin
        y.boru(_ara([(.075, .020 * s, z + i * r), (.066, .052 * s, z + (i + o) / 2 * r + .006), (.040, .086 * s, z + o * r)], 5), _dag([.006, .009, .003], 11), ks, n=7, M=M)
        y.kure((.010, .022, .015), m_plastik("flam_yanak", "#FF3F77", .7, isima=.08), c=(.066, .058 * s, -.012), nu=7, nv=12, M=M)


def _bacak_ciz(y, m, kalca, ayak, a=.38, b=.40):
    K, F = np.array(kalca, float), np.array(ayak, float)
    F[2] += .012
    D, F = dirsek(K, F, a, b, (-1, 0, .15))
    y.boru(np.stack([K + [0, 0, .06], K, D]), [.030, .020, .013], m, n=9)
    y.boru(np.stack([D, F]), [.013, .011], m, n=8)
    y.kure(.020, m, c=tuple(D), nu=7, nv=10)
    y.kure((.055, .040, .011), m, c=tuple(F + [.034, 0, -.002]), nu=7, nv=14)


class Flamingo:
    """+X'e bakar, ayakları z=0, boyu ≈ 1.6·olcek. ayarla(t, …) her karede çağrılır; renk: 0 gri-beyaz, 1 pembe, 1.35 çok pembe."""
    no = 0

    def __init__(self, yer=(0, 0, 0), don=0.0, olcek=1.0, renk=1.0, kirpik=True, iris="#2E7FC4"):
        Flamingo.no += 1
        self.kok, self.ic = kok("flamingo"), kok("ic")
        self.kok.location, self.kok.rotation_euler, self.kok.scale = yer, (0, 0, don), (olcek,) * 3
        self.ic.parent = self.kok
        self.m, self.mk = m_plastik(f"flam{Flamingo.no}", "#FF7FA8", .5, isima=.10), m_plastik(f"flamk{Flamingo.no}", "#FF4F86", .5, isima=.10)
        y = Yapi()
        _govde_ciz(y, self.m, self.mk)
        self.govde = y.nesne("govde", 60)
        self.govde.parent = self.ic
        self.kan = []
        for s in (1, -1):
            o = nes("kanat", _kanat_mesh(self.m, self.mk, s), (.05, .132 * s, .955))
            o.parent = self.ic
            self.kan.append((o, s))
        self.d, self.b = _Yenilenen("boyun", self.ic), _Yenilenen("bacak", self.kok)
        self.kir, self.iris = kirpik, iris
        self.renkle(renk)
        self.ayarla(0)

    def renkle(self, k):
        _boya(self.m, _ton(GOVDE, k))
        _boya(self.mk, _ton(KANAT, k))

    def ayarla(self, t, kafa=(.30, 0, 1.50), bas=(0, 0, 0), kanat=0.0, cirp=0.0, tek=0.0, adim=None, egim=0.0, lokma=None, bukuk=None, z=0.0, salin=1.0, **yuz):
        """kafa: başın yeri; bas: (yana dönüş, aşağı eğiliş, yatış); kanat: 0 kapalı … 1 havada; tek: tek ayak üstünde; adim: yürüyüş fazı; lokma: boyundan inen topak (0 baş … 1 gövde)."""
        H = np.array(kafa, float) + [0, .010 * salin * math.sin(2.1 * t), .012 * salin * math.sin(2.7 * t)]
        self.ic.rotation_euler, self.ic.location = (0, egim, 0), (0, 0, z)
        y = Yapi()
        P = boyun(H, dusuk=bukuk)
        n = len(P)
        R = _dag([.088, .062, .050, .046, .048], n)
        if lokma is not None and 0 <= lokma <= 1:
            R = R + .042 * np.exp(-(((np.linspace(1, 0, n) - lokma) / .085) ** 2))
        y.boru(P, R, self.m, n=18)
        M = tas(*H) @ rot("Z", bas[0]) @ rot("Y", bas[1]) @ rot("X", bas[2])
        _bas_ciz(y, M @ tas(.018, 0, .016) @ np.diag([1.28, 1.28, 1.28, 1.0]), self.m, self.mk, kirpik=self.kir, iris=self.iris, **yuz)
        self.d.koy(y, 60)
        self.M = M
        for o, s in self.kan:
            a = 2.05 * kanat + .55 * cirp * math.sin(22 * t)
            o.rotation_euler, o.scale = (s * a, -.10 * kanat, 0), (1 + .15 * kanat, 1, 1 + .95 * kanat)
        y = Yapi()
        for s in (1, -1):
            k = (-.02, .052 * s, .76 + z)
            if adim is not None:
                f = adim + (0 if s > 0 else math.pi)
                a = (.02 + .16 * math.cos(f), .052 * s, .10 * max(0, math.sin(f)))
            else:
                q = tek if s < 0 else 0
                a = (.02 * (1 - q) + .10 * q, .052 * s, .46 * q)
            _bacak_ciz(y, self.mk, k, a)
        self.b.koy(y, 50)

    def nokta(self, p=(0, 0, 0)):
        """Kafanın yerel p noktasının dünya konumu."""
        from ortak import yer
        return yer(self.ic, tuple((self.M @ np.array([*p, 1.0]))[:3]))


def flamingo_mesh(tur="dik", renk=1.0, tohum=0):
    """Sürü için hafif, tek ağ. tur: dik, su (kafası suda), uyku, ucan0/ucan1/ucan2 (kanat yukarı/düz/aşağı)."""
    y, q = Yapi(), int(round(renk * 20))
    m, mk = m_plastik(f"suru{q}", "#FF7FA8", .55, isima=.12), m_plastik(f"suruk{q}", "#FF4F86", .55, isima=.12)
    _boya(m, _ton(GOVDE, renk))
    _boya(mk, _ton(KANAT, renk))
    si = m_plastik("flam_siyah", "#2B2230", .5)
    if tur.startswith("ucan"):
        y.kure((.23, .095, .095), m, c=(0, 0, 0), nu=9, nv=14)
        P = _ara([(.16, 0, .01), (.40, 0, .03), (.62, 0, .0)], 5)
        y.boru(P, _dag([.070, .042, .036], len(P)), m, n=9)
        y.kure((.062, .048, .050), m, c=(.65, 0, 0), nu=8, nv=12)
        y.boru(np.array([[.69, 0, 0], [.77, 0, -.012], [.80, 0, -.050]]), [.032, .024, .006], si, n=7)
        for s in (1, -1):
            y.boru(np.array([[-.16, .03 * s, -.01], [-.72, .03 * s, -.03]]), .012, mk, n=5)
            a = (.75, .08, -.55)[int(tur[-1])]
            M = rot("X", s * a)
            for i in range(6):
                y.kure((.075 - .004 * i, .10, .012), (mk if i < 3 else si), c=(.02 - .030 * i, s * (.14 + .105 * i), 0), nu=6, nv=10, M=M)
            y.kure((.10, .26, .020), m, c=(.05, s * .24, .006), nu=7, nv=12, M=M)
        return y.mesh("ucan", 60)
    _govde_ciz(y, m, mk)
    for s in (1, -1):
        y.kure((.175, .030, .092), mk, c=(-.02, .140 * s, .90), nu=8, nv=12)
        y.kure((.070, .016, .040), si, c=(-.20, .118 * s, .84), nu=6, nv=9)
        _bacak_ciz(y, mk, (-.02, .052 * s, .76), (.02, .052 * s, 0) if not (tur == "uyku" and s < 0) else (.10, .052 * s, .46))
    H, b = {"dik": ((.30, 0, 1.50), 0), "su": ((.52, 0, .10), 1.9), "uyku": ((-.02, .10, 1.10), .5)}[tur]
    P = boyun(H, 16) if tur != "uyku" else _ara([(.16, 0, .93), (.34, 0, 1.04), (.26, .06, 1.18), (.05, .10, 1.12)], 5)
    y.boru(P, _dag([.088, .060, .048, .046], len(P)), m, n=11)
    _bas_ciz(y, tas(*H) @ rot("Z", math.pi if tur == "uyku" else 0) @ rot("Y", b), m, mk, gozlu=False)
    return y.mesh("flamingo", 60)


class Suru:
    """Kopya flamingolar: [(x, y, dön, boy)] noktalarında durur; hafifçe sallanır."""

    def __init__(self, P, tohum=0, renk=(.8, 1.0, 1.2)):
        q = np.random.default_rng(tohum)
        M = {(t, r): flamingo_mesh(t, r) for t in ("dik", "su", "uyku") for r in renk}
        self.a = []
        for x, y_, d, b in P:
            o = nes("suru", M[(("dik", "su", "dik", "uyku", "su")[int(q.integers(5))], renk[int(q.integers(len(renk)))])], (x, y_, 0))
            o.rotation_euler, o.scale = (0, 0, d), (b,) * 3
            self.a.append((o, q.uniform(0, TAU), d))

    def ayarla(self, t):
        for o, f, d in self.a:
            o.rotation_euler = (.02 * math.sin(2 * t + f), .035 * math.sin(2.6 * t + f), d + .06 * math.sin(1.3 * t + f))


class Ucanlar:
    """Uçan sürü: V dizilişi, kanat çırpar. ayarla(t): konum başlangıç + yön·t."""

    def __init__(self, P, don=0.0, boy=.5, hiz=(1.2, 0, .12), tohum=1, renk=1.1):
        q = np.random.default_rng(tohum)
        M = [flamingo_mesh(f"ucan{i}", renk) for i in range(3)]
        self.a = []
        for p in P:
            k = kok("ucan")
            o = [nes("u", m) for m in M]
            for x in o:
                x.parent = k
            k.rotation_euler, k.scale = (0, 0, don), (boy * q.uniform(.9, 1.1),) * 3
            self.a.append((k, o, np.array(p, float), q.uniform(0, 1)))
        self.h = np.array(hiz, float)

    def ayarla(self, t):
        for k, o, p, f in self.a:
            i = (0, 1, 2, 1)[int((t * 3.4 + f) * 4) % 4]
            for j, x in enumerate(o):
                x.hide_render = j != i
            k.location = p + self.h * t + [0, 0, .05 * math.sin(TAU * (t * 3.4 + f))]


# ---------------------------------------------------------------- yavru
class Yavru:
    """Gri, tombul, pofuduk flamingo yavrusu: -Y'ye bakar, ayakları z=0, boyu ≈ .62·olcek."""

    def __init__(self, yer=(0, 0, 0), don=0.0, olcek=1.0, renk="#BFC3CE", karin="#F4F4F6"):
        self.kok, self.ic = kok("yavru"), kok("ic")
        self.kok.location, self.kok.rotation_euler, self.kok.scale = yer, (0, 0, don), (olcek,) * 3
        self.ic.parent = self.kok
        t, k = malzeme("yavru_tuy" + renk, srgb(renk), .95, kumas=.9, kabart=(60, .7), isima=.06), malzeme("yavru_karin" + karin, srgb(karin), .95, kumas=.9, kabart=(60, .7), isima=.10)
        self.t = t
        y = Yapi()
        y.kure((.150, .140, .145), t, c=(0, 0, .27), nu=18, nv=30)
        y.kure((.115, .095, .115), k, c=(0, -.058, .255), nu=14, nv=24)
        y.boru(np.array([[0, .02, .33], [0, 0, .42], [0, -.01, .48]]), [.085, .070, .080], t, n=18)
        y.kure((.112, .106, .102), t, c=(0, -.012, .515), nu=18, nv=30)
        q = np.random.default_rng(5)
        for i in range(7):                                       # tepe tüyleri
            a, l = q.uniform(-.7, .7), q.uniform(.05, .085)
            y.boru(np.array([[.03 * a, .0, .60], [.05 * a, .005, .60 + .6 * l], [.13 * a, -.012, .60 + l]]), [.012, .009, .002], t, n=6)
        y.kure((.05, .06, .05), t, c=(0, .145, .30), nu=8, nv=14)
        y.nesne("govde", 60).parent = self.ic
        self.kan = []
        for s in (1, -1):
            y = Yapi()
            y.kure((.030, .062, .088), t, c=(0, .01, -.070), nu=10, nv=16)
            o = y.nesne("kanat", 60)
            o.parent, o.location = self.ic, (.138 * s, 0, .345)
            self.kan.append((o, s))
        self.y, self.b = _Yenilenen("yuz", self.ic), _Yenilenen("bacak", self.kok)
        self.ayarla(0)

    def ayarla(self, t, kanat=0.0, cirp=0.0, adim=None, z=0.0, ez=0.0, don=0.0, egik=0.0, acik=1.0, bak=(0, 0), agiz=0.0, kas=0.3, kizgin=0.0, gul=.6):
        """kanat: 0 kapalı … 1 havada; ez: + basılır, - uzar."""
        self.ic.location, self.ic.scale, self.ic.rotation_euler = (0, 0, z), (1 + .5 * ez, 1 + .5 * ez, 1 - ez), (0, egik, don)
        for o, s in self.kan:
            o.rotation_euler = (0, -s * (.12 + 1.9 * kanat + .5 * cirp * abs(math.sin(20 * t))), 0)
        y, M = Yapi(), tas(0, -.012, .515) @ rot("Z", -math.pi / 2)
        g, u, ks = m_plastik("yavru_gaga", "#8E93A3", .4, isima=.05), m_plastik("gaga_siyah", "#241C24", .25), m_plastik("yavru_kas", "#4E5364", .6)
        U = _ara([(.085, 0, -.018), (.130, 0, -.018), (.160, 0, -.042)], 6)
        y.boru(U[:9], _dag([.034, .030, .022], len(U))[:9], g, n=14, M=M)
        y.boru(U[8:], _dag([.034, .030, .010], len(U))[8:], u, n=14, M=M)
        A = M @ tas(.080, 0, -.036) @ rot("Y", .05 + .8 * agiz)
        y.boru(np.array([[0, 0, 0], [.036, 0, -.004], [.066, 0, -.018]]), [.027, .020, .006], g, n=12, M=A)
        if agiz > .1:
            y.kure((.026, .018, .012), m_plastik("gaga_ic", "#B3193F", .5), c=(.020, 0, .010), nu=7, nv=10, M=A)
        for s in (1, -1):
            goz(y, M, (.074, .048 * s, .024), .040, acik, bak, "#5A3A1E", self.t, .35 * max(0, gul), .22 * s, bebek=.60)
            i, o = 1.35 + .30 * kas - .5 * kizgin, 1.22 + .30 * kas + .35 * kizgin
            y.boru(_ara([(.098, .022 * s, .024 + .040 * i), (.095, .048 * s, .030 + .040 * (i + o) / 2), (.078, .076 * s, .024 + .040 * o)], 5), _dag([.005, .008, .003], 11), ks, n=7, M=M)
            y.kure((.010, .020, .013), malzeme("yavru_yanak", srgb("#FF9AB0"), .8), c=(.094, .070 * s, -.024), nu=7, nv=12, M=M)
        self.y.koy(y, 60)
        y = Yapi()
        for s in (1, -1):
            f = None if adim is None else adim + (0 if s > 0 else math.pi)
            F = np.array([.060 * s, -.02 + (.075 * math.cos(f) if f is not None else 0), .012 + (.05 * max(0, math.sin(f)) if f is not None else 0)])
            m = m_plastik("yavru_bacak", "#8E93A3", .5, isima=.05)
            y.boru(np.stack([[.058 * s, .0, .18 + z], (np.array([.058 * s, .03, .10 + .6 * z])), F]), [.020, .016, .013], m, n=8)
            y.kure((.032, .044, .010), m, c=(F[0], F[1] - .022, F[2] - .003), nu=7, nv=12)
        self.b.koy(y, 50)


# ---------------------------------------------------------------- yuva, yumurta
def yuva(r=.30, h=.22):
    y, m, q = Yapi(), malzeme("yuva_camur", srgb("#A87B52"), .95, leke=.3, leke_olcek=6, kabart=(9, .9)), np.random.default_rng(2)
    y.donel([(0, 1.25 * r, 1.25 * r), (.35 * h, 1.06 * r, 1.06 * r), (.85 * h, .88 * r, .88 * r), (h, .80 * r, .80 * r), (h * 1.02, .70 * r, .70 * r), (.72 * h, .46 * r, .46 * r), (.62 * h, .001, .001)], m, n=44)
    for i in range(46):
        a, b = q.uniform(0, TAU), q.uniform(.72, .92)
        z = h * q.uniform(.85, 1.06)
        d = q.uniform(.4, .9)
        p = np.array([b * r * math.cos(a), b * r * math.sin(a), z])
        y.boru(np.stack([p, p + .12 * d * np.array([-math.sin(a), math.cos(a), .25]), p + .22 * d * np.array([-math.sin(a + .5), math.cos(a + .5), .2])]), .007, malzeme("yuva_dal" + str(i % 2), srgb(("#C9A15E", "#8E6A3A")[i % 2]), .9), n=5)
    return y.nesne("yuva", 40)


def _yumurta_ag(r, z0, z1, k=0.0, ters=False):
    """Yumurtanın z0..z1 (birim yükseklik -1..1) arası; k: kırık kenarın testere boyu."""
    a, v = np.linspace(0, TAU, 73)[:-1], np.linspace(0, 1, 18)[:, None]
    t = k * (np.abs(((a / TAU * 11) % 1) * 2 - 1) - .5)
    A, B = (z0 + (t if ters else 0 * a)), (z1 + (0 * a if ters else t))
    z = np.clip(A[None] * (1 - v) + B[None] * v, -1, 1)
    R = r * np.sqrt(np.maximum(0, 1 - z * z)) * (1 - .16 * z)
    return np.stack([R * np.cos(a), R * np.sin(a), 1.28 * r * z], -1)


def yumurta(r=.13, parca="tam", renk="#FFFDF6"):
    """parca: tam, alt, ust. Ortası orijinde."""
    y, m = Yapi(), malzeme("flam_yumurta", srgb(renk), .5, kat=.2, isima=.12, leke=.05, leke_olcek=9)
    A = {"tam": (-1, 1, 0, False), "alt": (-1, .10, .26, False), "ust": (.10, 1, .26, True)}[parca]
    y.izgara(_yumurta_ag(r, *A), m, kv=True)
    if parca != "tam":
        y.izgara(_yumurta_ag(r * .955, *A), malzeme("yumurta_ici", srgb("#FFE9C8"), .8), kv=True)
    return y.nesne("yumurta", 60)


# ---------------------------------------------------------------- karides, alg
def _karides_govde(y, b, renk="#FF8A5C", koyu="#F2602F", M=None):
    m, k = m_plastik("kar" + renk, renk, .35, isima=.12), m_plastik("kark" + koyu, koyu, .4, isima=.10)
    P = _ara([(0, -.02, .10), (0, .015, .02), (0, .03, -.08), (.02, .025, -.17), (.075, .010, -.225), (.135, -.005, -.205)], 8) * b
    R = _dag([.082, .090, .080, .062, .042, .024], len(P)) * b
    y.boru(P, R, m, n=20, M=M)
    y.kure(.084 * b, m, c=tuple(P[0]), nu=12, nv=20, M=M)
    for i in np.linspace(9, len(P) - 5, 5).astype(int):
        d = P[i + 1] - P[i - 1]
        d /= np.linalg.norm(d)
        u = np.cross(d, [0, 1, 0])
        u /= np.linalg.norm(u)
        w, a = np.cross(d, u), np.linspace(0, TAU, 25)
        y.boru(np.stack([P[i] + 1.02 * R[i] * (np.cos(q) * u + np.sin(q) * w) for q in a]), .011 * b, k, n=6, M=M)
    for a in (-.55, 0, .55):
        d = np.array([math.cos(.6 + a), 0, math.sin(.6 + a)])
        y.kure((.050 * b, .012 * b, .022 * b), k, c=(.045 * b, 0, 0), nu=7, nv=10, M=(np.eye(4) if M is None else M) @ tas(*(P[-1])) @ rot("Y", -(.6 + a)))
    return P


def karides_mesh(b=.3, renk="#FF8A5C", koyu="#F2602F"):
    """Yüzsüz küçük karides (tanecik olarak)."""
    y = Yapi()
    P = _karides_govde(y, b, renk, koyu)
    for s in (1, -1):
        y.kure(.020 * b, m_plastik("gaga_siyah", "#241C24", .25), c=(.034 * b * s, -.095 * b, .125 * b), nu=6, nv=9)
        y.boru(np.array([[.02 * s, -.07, .16], [.06 * s, -.12, .26], [.14 * s, -.10, .32]]) * b, [.006 * b, .005 * b, .001 * b], m_plastik("kark" + koyu, koyu, .4, isima=.10), n=5)
    return y.mesh("karides", 60)


class Karides:
    """Yüzlü karides: -Y'ye bakar, ortası orijinde, boyu ≈ .45·b/.. (b=1 → .45)."""

    def __init__(self, b=1.0, renk="#FF8A5C", koyu="#F2602F"):
        self.kok, self.ic, self.b_ = kok("karides"), kok("ic"), b
        self.ic.parent = self.kok
        y = Yapi()
        _karides_govde(y, b, renk, koyu)
        for s in (1, -1):
            for j in range(3):
                y.boru(np.array([[.05 * s, .0, -.02 - .05 * j], [.10 * s, -.03, -.05 - .05 * j], [.105 * s, -.045, -.09 - .05 * j]]) * b, [.010 * b, .008 * b, .003 * b], m_plastik("kark" + koyu, koyu, .4, isima=.10), n=6)
        y.nesne("govde", 60).parent = self.ic
        self.yuz = Yuz(self.ic, (0, -.090 * b, .118 * b), .030 * b, renk, aralik=1.20, iris="#5A2A14", kas="#A8330E", yanak="#FF5A5A", agiz_x=.55)
        self.kol = Kollar(self.ic, .020 * b, koyu, "#FFFFFF", 1.25)
        self.ant = _Yenilenen("anten", self.ic)
        self.k = koyu

    def ayarla(self, t, sag=(.20, -.06, .10), sol=(-.20, -.06, .10), ps="acik", pg="acik", **yuz):
        b = self.b_
        self.ic.rotation_euler = (0, .10 * math.sin(5 * t), .08 * math.sin(3.1 * t))
        self.yuz.ayarla(**{**dict(acik=1.0, gul=1.0, agiz=.35), **yuz})
        self.kol.ayarla([((.070 * b, -.02 * b, .02 * b), tuple(b * np.array(sag)), (.02 * b, 0, -.03 * b), ps), ((-.070 * b, -.02 * b, .02 * b), tuple(b * np.array(sol)), (-.02 * b, 0, -.03 * b), pg)])
        y = Yapi()
        for s in (1, -1):
            w = .04 * math.sin(6 * t + s)
            y.boru(_ara(np.array([[.025 * s, -.05, .17], [.06 * s, -.09, .26], [(.13 + w) * s, -.10, .32], [(.24 + 1.6 * w) * s, -.09, .33]]) * b, 5), _dag([.008 * b, .006 * b, .002 * b], 16), m_plastik("kark" + self.k, self.k, .4, isima=.10), n=6)
        self.ant.koy(y)


def alg(r=.08, tohum=0):
    """Alg topağı: yeşil, turuncu benekli."""
    y, q = Yapi(), np.random.default_rng(tohum)
    for i in range(15):
        d = q.normal(size=3)
        d /= np.linalg.norm(d)
        c = ("#6FBF4A", "#8FD05A", "#4FA63E", "#FF9A4A")[i % 4]
        y.kure(r * q.uniform(.30, .46), m_plastik("alg" + c, c, .5, isima=.10), c=tuple(d * r * .62), nu=7, nv=11)
    return y.mesh("alg", 60)


# ---------------------------------------------------------------- mekân
def kamis(P, h=.75, tohum=1):
    """Kamış öbekleri; P: dipler."""
    y, q = Yapi(), np.random.default_rng(tohum)
    s, k = m_plastik("kamis_sap", "#7FA84A", .7, isima=.05), m_plastik("kamis_bas", "#8A5A2E", .9)
    for p in P:
        for i in range(8):
            a, l = q.uniform(0, TAU), h * q.uniform(.6, 1.15)
            b = np.array(p, float) + [.09 * math.cos(a) * q.random(), .07 * math.sin(a) * q.random(), 0]
            u = b + [.12 * l * math.cos(a), .08 * l * math.sin(a), l]
            y.boru(np.stack([b, (b + u) / 2 + [0, 0, .04 * l], u]), [.010, .008, .003], s, n=5)
            if i % 2:
                d = (u - b) / np.linalg.norm(u - b)
                y.boru(np.stack([u - .02 * d, u + .12 * d]), [.020, .016], k, n=8)
    return y.nesne("kamis", 50)


def su(z=0.0, renk="#5CC8DA", A=.012, en=16, on=-5, arka=16):
    """Sığ, parlak su yüzeyi; .ayarla(t)."""
    from varlik import Kumas
    fn = lambda u, v, t: np.stack([en * (2 * u - 1), on + (arka - on) * v ** 1.6, z + A * (np.sin(14 * en * u + 2.6 * t + 9 * v) + .8 * np.sin(26 * v * 5 - 2.2 * t + 5 * u) + .6 * np.sin(23 * en * u - 3.1 * t - 40 * v))], -1)
    return Kumas("su", fn, 150, 90, m_plastik("sig_su" + renk, renk, .10, isima=.10))


def ada(P, renk="#C9A978"):
    """Suyun üstüne çıkan yassı çamur adacıkları: [(x, y, rx, ry, h)]"""
    y, m = Yapi(), malzeme("ada" + renk, srgb(renk), .95, leke=.25, leke_olcek=3, kabart=(7, .6))
    for x, yy, rx, ry, h in P:
        y.kure((rx, ry, h), m, c=(x, yy, 0), nu=12, nv=40)
    return y.nesne("ada", 60)


def saat_kulesi(h=2.4):
    """İzmir Saat Kulesi'nin oyuncak hâli: sekizgen, üç katlı, dört çeşmeli, minik kubbeli; tabanı z=0."""
    y = Yapi()
    t, k, g = malzeme("kule_mermer", srgb("#FBF1DF"), .55, leke=.08, isima=.07), m_plastik("kule_golge", "#7E6A58", .8), m_plastik("kule_yesil", "#4FA48E", .45, isima=.05)
    al = malzeme("hel_altin0.55", srgb("#F0B030"), .26, metal=.55, isima=.10)
    u = h / 2.4

    def kemer(M, w, z0, z1):
        y.kutu((-w, -.006, z0), (w, .02, z1), k, .002, M=M)
        a = np.linspace(-.35, math.pi + .35, 15)
        y.izgara(np.stack([np.stack([1.18 * w * np.cos(a), 0 * a - .006, z1 + .5 * w + 1.18 * w * np.sin(a)], -1), np.stack([0 * a, 0 * a - .006, 0 * a + z1 + .3 * w], -1)]), k, M=M)
        y.boru(np.stack([1.28 * w * np.cos(a), 0 * a - .012, z1 + .5 * w + 1.28 * w * np.sin(a)], -1), .012 * u, t, n=6, M=M)

    def kat(z0, z1, r, n=8, sac=.03):
        y.donel([(z0, r, r), (z1, r * .97, r * .97), (z1 + .01 * u, r + sac * u, r + sac * u), (z1 + .05 * u, r + sac * u, r + sac * u), (z1 + .055 * u, .001, .001)], t, n=n, M=rot("Z", math.pi / 8))
    y.donel([(0, .60 * u, .60 * u), (.05 * u, .60 * u, .60 * u), (.05 * u, .54 * u, .54 * u), (.10 * u, .54 * u, .54 * u), (.10 * u, .001, .001)], t, n=8, M=rot("Z", math.pi / 8))
    kat(.10 * u, .78 * u, .30 * u, sac=.05)
    kat(.83 * u, 1.36 * u, .225 * u, sac=.06)
    kat(1.41 * u, 1.80 * u, .185 * u, sac=.04)
    for i in range(8):
        A = rot("Z", TAU * i / 8)
        kemer(A @ tas(0, -.278 * u, 0), .060 * u, .22 * u, .50 * u)
        kemer(A @ tas(0, -.209 * u, 0), .048 * u, .92 * u, 1.14 * u)
        b = TAU * i / 8 + math.pi / 8
        for r, z0, z1 in ((.315, .10, .78), (.237, .83, 1.36), (.12, 1.85, 2.06)):
            y.boru(np.array([[r * u * math.cos(b), r * u * math.sin(b), z0 * u], [r * u * math.cos(b), r * u * math.sin(b), z1 * u]]), .016 * u, t, n=8)
        for r, z in ((.275, 1.41),):
            y.boru(np.array([[r * u * math.cos(b), r * u * math.sin(b), z * u], [r * u * math.cos(b), r * u * math.sin(b), (z + .10) * u]]), .012 * u, t, n=6)
    halka(y, .275 * u, .275 * u, 1.51 * u, .012 * u, t, n=40, m=6)
    for i in range(4):
        A = rot("Z", TAU * i / 4)
        M = A @ tas(0, -.180 * u, 1.61 * u) @ rot("X", math.pi / 2)
        y.donel([(0, .125 * u, .125 * u), (.02 * u, .125 * u, .125 * u), (.024 * u, .105 * u, .105 * u), (.022 * u, .001, .001)], al, n=36, M=M)
        y.donel([(.023 * u, .104 * u, .104 * u), (.026 * u, .001, .001)], m_plastik("kule_kadran", "#FFFFFF", .4, isima=.25), n=36, M=M)
        y.boru(np.array([[0, 0, .034 * u], [0, .070 * u, .034 * u]]), .007 * u, k, n=5, M=M)
        y.boru(np.array([[0, 0, .034 * u], [.050 * u, -.028 * u, .034 * u]]), .008 * u, k, n=5, M=M)
        B = rot("Z", TAU * i / 4 + math.pi / 4) @ tas(0, -.46 * u, 0)                     # köşe çeşmeleri
        for sx in (1, -1):
            for sy in (1, -1):
                y.boru(np.array([[.075 * sx * u, .075 * sy * u, .10 * u], [.075 * sx * u, .075 * sy * u, .40 * u]]), .014 * u, t, n=8, M=B)
        y.kutu((-.10 * u, -.10 * u, .40 * u), (.10 * u, .10 * u, .45 * u), t, .006, M=B)
        a = np.linspace(0, math.pi / 2, 9)
        y.donel([(.45 * u + .10 * u * math.sin(q), max(.001, .092 * u * math.cos(q)), max(.001, .092 * u * math.cos(q))) for q in a], g, n=20, M=B)
        y.kure(.012 * u, al, c=(0, 0, .56 * u), nu=6, nv=8, M=B)
    y.donel([(1.85 * u, .085 * u, .085 * u), (2.06 * u, .085 * u, .085 * u)], k, n=12)
    y.donel([(2.06 * u, .15 * u, .15 * u), (2.10 * u, .15 * u, .15 * u), (2.105 * u, .001, .001)], t, n=8, M=rot("Z", math.pi / 8))
    a = np.linspace(0, math.pi / 2, 12)
    y.donel([(2.10 * u + .17 * u * math.sin(q), max(.001, .115 * u * math.cos(q) ** .8), max(.001, .115 * u * math.cos(q) ** .8)) for q in a], g, n=26)
    y.boru(np.array([[0, 0, 2.26 * u], [0, 0, 2.40 * u]]), .010 * u, al, n=6)
    y.kure(.022 * u, al, c=(0, 0, 2.31 * u), nu=7, nv=10)
    return y.nesne("saat_kulesi", 30)


def palmiye(h=1.8, tohum=1):
    y, q = Yapi(), np.random.default_rng(tohum)
    P = _ara([(0, 0, 0), (.05 * h, 0, .45 * h), (.02 * h, 0, h)], 9)
    y.boru(P, _dag([.060, .042, .045], len(P)), malzeme("palm_govde", srgb("#A9794A"), .9, leke=.3, leke_olcek=9), n=12)
    m = m_plastik("palm_yaprak", "#4FAE4A", .6, isima=.06)
    for i in range(11):
        a, e = TAU * i / 11 + q.uniform(-.2, .2), q.uniform(.75, 1.05)
        s, u = np.meshgrid(np.linspace(0, 1, 12), np.linspace(-1, 1, 5), indexing="ij")
        d, z = .62 * e * s, .26 * e * s - .62 * e * s ** 2.3
        w = .085 * np.sin(math.pi * np.clip(.10 + .90 * s, 0, 1)) ** .7
        y.izgara(np.stack([.02 * h + d * math.cos(a) - w * u * math.sin(a), d * math.sin(a) + w * u * math.cos(a), h + z - .05 * np.abs(u)], -1), m)
    return y.nesne("palmiye", 60)
