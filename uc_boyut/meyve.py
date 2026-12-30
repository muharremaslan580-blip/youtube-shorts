"""Manav takımı: iki yüze yakın noktalı yüzlü çilek, nokta kahramanı (minik meyve) ile içindeki bebek tohum, muz, üzüm, elma, armut, portakal; çilek çiçeği, kesik çilek, büyüteç, pankart, nokta kalabalığı."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from karakter import Kollar, Yuz, _Yenilenen  # noqa: E402
from okyanus import kok  # noqa: E402
from ortak import m_plastik, yazi3  # noqa: E402
from varlik import _ara, _dag, halka  # noqa: E402
from yapi import TAU, Yapi, ekle, malzeme, rot, srgb, tas  # noqa: E402

PROFIL = [(.40, .001), (.455, .16), (.47, .34), (.42, .60), (.30, .83), (.12, .95), (-.10, .97), (-.36, .89), (-.64, .70), (-.90, .43), (-1.07, .19), (-1.12, .001)]


def nes(ad, me, p=(0, 0, 0)):
    o = ekle(bpy.data.objects.new(ad, me))
    o.location = p
    return o


def boya(m, c, isima=None):
    """Malzemenin rengini kare kare değiştirir (c: doğrusal rgb)."""
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    c = (*tuple(c)[:3], 1.0)
    b.inputs["Base Color"].default_value = c
    b.inputs["Emission Color"].default_value = c
    if isima is not None:
        b.inputs["Emission Strength"].default_value = isima


def ton(R, k):
    x = [a for a, _ in R]
    C = np.array([srgb(c)[:3] for _, c in R])
    return tuple(np.interp(k, x, C[:, i]) for i in range(3))


# ---------------------------------------------------------------- kahraman iskeleti
class Kahraman:
    """Yüzü, eldivenli kolları ve bacakları olan meyve; -Y'ye bakar. Kökün z=0'ı ayak tabanıdır, gövde ortası r·boy yukarıda."""

    def __init__(self, r, boy, yuz, kol, bac, kol_renk, kapak, iris="#5A3014", kas="#6B1A1E", yanak="#FF9A8A", agiz_x=.30, aralik=1.18, egim=0.0, ayakkabi="#FFFFFF"):
        self.r, self.boy, self.kol_, self.bac_ = r, boy, kol, bac
        self.kok, self.ic = kok("meyve"), kok("ic")
        self.ic.parent, self.ic.location = self.kok, (0, 0, r * boy)
        self.yuz = Yuz(self.ic, (0, yuz[0] * r, yuz[1] * r), yuz[2] * r, kapak=kapak, iris=iris, kas=kas, yanak=yanak, agiz_x=agiz_x, aralik=aralik, egim=egim)
        self.kol = Kollar(self.ic, r * kol[2], kol_renk, k=1.05)
        self.bacak, self.mb, self.ma = _Yenilenen("bacak", self.kok), m_plastik("mey_bacak" + kol_renk, kol_renk, .45, isima=.06), m_plastik("mey_ayak" + ayakkabi, ayakkabi, .45, isima=.10)

    def ayarla(self, t, sag=None, sol=None, ps="acik", pg="acik", z=0.0, ez=0.0, egik=0.0, don=0.0, one=0.0, adim=None, ds=None, dg=None, **yuz):
        """sag: ekranın sağındaki el (r katı, gövde ortasından); ez: + basılır; adim: yürüyüş fazı."""
        r, k = self.r, self.kol_
        sag = (k[0] + .48, -.35, .30) if sag is None else sag
        sol = (-k[0] - .48, -.35, .30) if sol is None else sol
        self.ic.location = (0, 0, r * self.boy * (1 - .55 * ez) + z)
        self.ic.scale, self.ic.rotation_euler = (1 + .5 * ez, 1 + .5 * ez, 1 - ez), (one, egik, don)
        self.yuz.ayarla(**{**dict(acik=1.0, gul=.9), **yuz})
        sg, sl = np.array(sag, float) * r, np.array(sol, float) * r
        self.kol.ayarla([((-k[0] * r, -.12 * r, k[1] * r), sl, np.array(ds if ds is not None else (-.10, 0, -.12)) * r, pg), ((k[0] * r, -.12 * r, k[1] * r), sg, np.array(dg if dg is not None else (.10, 0, -.12)) * r, ps)])
        y, b = Yapi(), self.bac_
        for s in (1, -1):
            f = None if adim is None else adim + (0 if s > 0 else math.pi)
            F = np.array([b[0] * r * s, (-.38 * r * math.cos(f) if f is not None else 0) - .02 * r, .07 * r + (.22 * r * max(0, math.sin(f)) if f is not None else 0) + max(0, z) * .55])
            K = np.array([b[0] * r * s * .9, 0, r * self.boy + b[1] * r + z])
            y.boru(np.stack([K, (K + F) / 2 + [0, -.05 * r, 0], F]), [b[2] * r, b[2] * r * .9, b[2] * r * .85], self.mb, n=11)
            y.kure((.17 * r, .25 * r, .11 * r), self.ma, c=tuple(F + [0, -.10 * r, 0]), nu=9, nv=16)
        self.bacak.koy(y, 60)


# ---------------------------------------------------------------- çilek
def _profil(nu):
    L = _ara([(q, 0, z) for z, q in PROFIL], 9)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]
    u = np.linspace(0, s[-1], nu)
    return np.maximum(.0005, np.interp(u, s, L[:, 0])), np.interp(u, s, L[:, 2]), u


def noktalar(n=230, yuzlu=True):
    """Meyvenin üstündeki noktaların yeri, dışa doğrusu ve aşağı yönü (birim yarıçap)."""
    R, Z, u = _profil(400)
    ds = np.gradient(u)
    dR, dZ = np.gradient(R) / ds, np.gradient(Z) / ds
    A = np.cumsum(R * ds * ((Z < .33) & (Z > -1.06)))
    P, N, T = [], [], []
    for i in range(n):
        j = int(np.searchsorted(A, (i + .5) / n * A[-1]))
        a = i * 2.399963
        p = np.array([R[j] * math.cos(a), R[j] * math.sin(a), Z[j]])
        if yuzlu and p[1] < -.3 and abs(p[0]) < .56 and -.44 < p[2] < .36:
            continue
        v = np.array([-dZ[j], dR[j]]) / math.hypot(dZ[j], dR[j])
        P.append(p)
        N.append((v[0] * math.cos(a), v[0] * math.sin(a), v[1]))
        T.append((dR[j] * math.cos(a), dR[j] * math.sin(a), dZ[j]))
    return np.array(P), np.array(N), np.array(T)


def _nokta_ciz(y, r, P, N, T, m, b=1.0):
    for p, n, t in zip(P, N, T):
        t = t / (np.linalg.norm(t) + 1e-9)
        M = np.eye(4)
        M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.cross(n, t), n, t, (p - .012 * n) * r
        y.kure((.030 * r * b, .022 * r * b, .046 * r * b), m, nu=7, nv=10, M=M)


def m_cilek(renk="#EE2236"):
    return malzeme("cilek" + renk, srgb(renk), .24, kat=.5, isima=.08)


def cilek_govde(r=.5, yuzlu=True, m=None, mn=None, nu=100, nv=190, n=230, yarim=False):
    """Çukurlu gövde ve sarı noktalar; ortası orijinde. yarim: yalnız arka yarı (y>0)."""
    y = Yapi()
    R, Z, _ = _profil(nu)
    P, N, T = noktalar(n, yuzlu)
    if yarim:
        k = P[:, 1] > .03
        P, N, T = P[k], N[k], T[k]
    a = np.linspace(0, math.pi, nv // 2) if yarim else np.linspace(0, TAU, nv, endpoint=False)
    V = np.stack([R[:, None] * np.cos(a), R[:, None] * np.sin(a), np.repeat(Z[:, None], len(a), 1)], -1)
    d2 = np.min(((V[:, :, None] - P[None, None]) ** 2).sum(-1), -1)
    c = V / np.maximum(1e-6, np.linalg.norm(V, axis=-1, keepdims=True))
    V = V - c * (.040 * np.exp(-d2 / .0040))[..., None]
    y.izgara((V * r).transpose(1, 0, 2), m or m_cilek(), ku=not yarim)
    _nokta_ciz(y, r, P, N, T, mn or m_plastik("cilek_nokta", "#FFD36A", .35, isima=.14))
    return y.mesh("cilek", 60)


def cilek_yapragi(r, y=None, n=9, sap=True):
    """Çileğin yeşil tacı; gövdeyle aynı eksende."""
    y = y or Yapi()
    m, k = malzeme("cilek_yaprak", srgb("#4FB53C"), .6, isima=.06), malzeme("cilek_yaprak2", srgb("#3A9A2E"), .6, isima=.05)
    zR = lambda q: np.interp(q, [.0, .34, .60, .84, .98], [.47, .475, .42, .30, .12])
    for i in range(2 * n):
        b, L, w = TAU * i / (2 * n), (.80 if i % 2 == 0 else .60), (.155 if i % 2 == 0 else .12)
        s, u = np.meshgrid(np.linspace(0, 1, 12), np.linspace(-1, 1, 7), indexing="ij")
        q = .04 + L * s
        z = zR(q) + .035 + (.02 if i % 2 else 0) + .20 * s ** 2.6 * (1.0 if i % 2 == 0 else .7) - .03 * u ** 2
        g = w * np.sin(math.pi * np.clip(.12 + .88 * s, 0, 1)) ** .75 * u
        y.izgara(np.stack([q * math.cos(b) - g * math.sin(b), q * math.sin(b) + g * math.cos(b), z], -1) * r, m if i % 2 == 0 else k)
    if sap:
        y.boru(np.array([[0, 0, .44], [.02, 0, .62], [.10, .02, .80]]) * r, [.055 * r, .042 * r, .050 * r], m, n=12)
    return y


class Cilek(Kahraman):
    def __init__(self, r=.45):
        super().__init__(r, 1.42, (-.93, .08, .185), (.90, -.02, .085), (.27, -.68, .085), "#F0465A", "#EE2236", kas="#7A0E1C", yanak="#FF8A78", agiz_x=.22)
        nes("govde", cilek_govde(r)).parent = self.ic
        cilek_yapragi(r).nesne("tac", 60).parent = self.ic
        self.bur = None

    def burun(self, L, yon=(.80, -.60, -.03)):
        """Yalancı burnu: L boyunda uzar."""
        r = self.r
        if self.bur is None:
            self.bur = _Yenilenen("burun", self.ic)
        d = np.array(yon) / np.linalg.norm(yon)
        a = np.array([.03 * r, -.94 * r, -.085 * r])
        y, m = Yapi(), m_plastik("burun_uzun", "#FF9A5C", .4, isima=.12)
        s = np.linspace(0, 1, 9)[:, None]
        P = a + d * s * max(.10 * r, L)
        y.boru(P, _dag([.095 * r, .080 * r, .066 * r, .062 * r], 9), m, n=16)
        y.kure(.068 * r, m, c=tuple(P[-1]), nu=9, nv=14)
        if L > .35 * r:                                          # ucunda minik yaprak
            q = P[-2]
            y.kure((.035 * r, .02 * r, .10 * r), malzeme("cilek_yaprak", srgb("#4FB53C"), .6, isima=.06), c=(0, 0, .15 * r), nu=7, nv=10, M=tas(*q) @ rot("Y", .5))
        self.bur.koy(y, 60)


# ---------------------------------------------------------------- nokta (aken) ve bebek tohum
NOKTA = [(1.20, .001), (1.14, .09), (.95, .27), (.62, .57), (.22, .84), (-.20, .93), (-.60, .80), (-.88, .50), (-1.0, .001)]


def nokta_govde(y, r, renk="#F7C33C"):
    L = _ara([(q, 0, z) for z, q in NOKTA], 7)
    y.donel([(z * r, max(.0005, q) * r, max(.0005, q) * r * .90) for q, _, z in L[::-1]], malzeme("nokta" + renk, srgb(renk), .30, kat=.4, isima=.12, leke=.10, leke_olcek=5), n=46)
    y.boru(_ara(np.array([[0, 0, 1.14], [.05, 0, 1.40], [.22, 0, 1.52], [.30, 0, 1.40]]) * r, 6), _dag([.045 * r, .035 * r, .02 * r], 19), m_plastik("nokta_kuyruk", "#A8641E", .6, isima=.05), n=9)


class Nokta(Kahraman):
    """Çileğin üstündeki tek bir nokta: minik, sarı, damla biçimli meyve. dolap: göbeğindeki kapaklar açılır, içinde bebek tohum uyur."""

    def __init__(self, r=.22, dolap=False, renk="#F7C33C"):
        super().__init__(r, 1.42, (-.80, .28, .235), (.88, -.02, .10), (.34, -.80, .10), "#E8A92A", renk, kas="#7A4A12", yanak="#FF9A5A", agiz_x=.30, iris="#6B3A14")
        y = Yapi()
        nokta_govde(y, r, renk)
        y.nesne("nokta", 60).parent = self.ic
        self.k = None
        if dolap:
            self.k = []
            y = Yapi()
            y.kure((.47 * r, .08 * r, .37 * r), m_plastik("dolap_ici", "#7A3A12", .8, isima=.30), c=(0, -.80 * r, -.50 * r), nu=14, nv=30)
            halka(y, .47 * r, .37 * r, 0, .035 * r, m_plastik("dolap_kenar", "#E09A1E", .4, isima=.1), n=50, m=9, M=tas(0, -.845 * r, -.50 * r) @ rot("X", math.pi / 2))
            y.nesne("dolap", 60).parent = self.ic
            m = malzeme("nokta" + renk, srgb(renk), .30, kat=.4, isima=.12, leke=.10, leke_olcek=5)
            for s in (1, -1):
                u, v = np.meshgrid(np.linspace(0, 1, 12), np.linspace(-1, 1, 16), indexing="ij")
                x = u * .47 * np.sqrt(np.maximum(0, 1 - (.985 * v) ** 2))
                y = Yapi()
                Q = np.stack([s * (x - .47), -.105 * np.sqrt(np.maximum(0, 1 - (x / .50) ** 2)) - .0 * x, .37 * v], -1) * r
                y.izgara(Q, m)
                y.izgara(Q + np.array([0, .03 * r, 0]), m_plastik("dolap_kapak_ici", "#FFE3A0", .6, isima=.15))
                y.kure(.040 * r, m_plastik("dolap_kulp", "#C8741A", .3), c=(s * -.38 * r, -.12 * r, 0), nu=8, nv=12)
                o = y.nesne("kapak", 60)
                o.parent, o.location = self.ic, (s * .47 * r, -.80 * r, -.50 * r)
                self.k.append((o, s))
            self.bebek = Bebek(.30 * r)
            self.bebek.kok.parent, self.bebek.kok.location = self.ic, (0, -.90 * r, -.53 * r)

    def kapak(self, g):
        for o, s in self.k:
            o.rotation_euler = (0, 0, s * 2.1 * g)


class Bebek:
    """Uyuyan bebek tohum: ortası orijinde, -Y'ye bakar, başında gece takkesi."""

    def __init__(self, r=.12):
        self.kok, self.ic, self.r = kok("bebek"), kok("ic"), r
        self.ic.parent = self.kok
        y = Yapi()
        y.kure((.82 * r, .70 * r, r), malzeme("bebek_tohum", srgb("#FFF0CE"), .5, isima=.22), nu=20, nv=32)
        m, a = m_plastik("bebek_takke", "#5AA8F0", .7, isima=.14), m_plastik("bebek_ak", "#FFFFFF", .8, isima=.2)
        P = _ara(np.array([[0, 0, .62], [.02, 0, 1.0], [.22, 0, 1.38], [.62, 0, 1.36], [.82, 0, 1.10]]) * r, 6)
        y.boru(P, _dag([.64 * r, .50 * r, .30 * r, .15 * r, .05 * r], len(P)), m, n=26)
        halka(y, .64 * r, .57 * r, .62 * r, .10 * r, a, n=36, m=9)
        y.kure(.15 * r, a, c=tuple(P[-1]), nu=9, nv=14)
        y.nesne("bebek", 60).parent = self.ic
        self.yuz = Yuz(self.ic, (0, -.66 * r, .10 * r), .215 * r, kapak="#FFE2B0", iris="#6B3A14", kas="#C89A5A", yanak="#FFA08A", agiz_x=.30)
        self.kol = Kollar(self.ic, .085 * r, "#FFE2B0", "#FFF0CE", 1.0)

    def ayarla(self, t, uyku=1.0, sag=(1.05, -.45, -.25), sol=(-1.05, -.45, -.25), **yuz):
        r = self.r
        n = .5 + .5 * math.sin(3.2 * t)
        self.ic.scale = (1 + .025 * n, 1 + .025 * n, 1 + .04 * n)
        self.yuz.ayarla(**{**dict(acik=.03 if uyku > .5 else 1.1, gul=.9, agiz=.10 + .12 * n if uyku > .5 else .5, kas=.4), **yuz})
        self.kol.ayarla([((-.74 * r, -.15 * r, -.12 * r), np.array(sol) * r, (-.05 * r, 0, -.1 * r)), ((.74 * r, -.15 * r, -.12 * r), np.array(sag) * r, (.05 * r, 0, -.1 * r))])


def nokta_mesh(r=.10, renk="#F7C33C"):
    """Kalabalık için hafif nokta: kolları havada, basit yüz."""
    y, k = Yapi(), m_plastik("nk_kara", "#3A2412", .4)
    L = _ara([(q, 0, z) for z, q in NOKTA], 3)
    y.donel([(z * r, max(.0005, q) * r, max(.0005, q) * r * .90) for q, _, z in L[::-1]], m_plastik("nk" + renk, renk, .4, isima=.14), n=18)
    for s in (1, -1):
        y.kure((.20 * r, .10 * r, .22 * r), m_plastik("nk_ak", "#FFFFFF", .3, isima=.25), c=(.30 * r * s, -.74 * r, .30 * r), nu=8, nv=12)
        y.kure((.10 * r, .06 * r, .12 * r), k, c=(.28 * r * s, -.84 * r, .30 * r), nu=7, nv=10)
        y.boru(np.array([[.80 * s, 0, .05], [1.20 * s, -.05, .55], [1.25 * s, -.05, 1.15]]) * r, .10 * r, m_plastik("nk_kol", "#E8A92A", .5, isima=.1), n=8)
        y.kure(.17 * r, m_plastik("nk_ak", "#FFFFFF", .3, isima=.25), c=(1.25 * r * s, -.05 * r, 1.25 * r), nu=7, nv=10)
        y.boru(np.array([[.32 * s, 0, -.8], [.34 * s, 0, -1.35]]) * r, .10 * r, m_plastik("nk_kol", "#E8A92A", .5, isima=.1), n=7)
    y.kure((.24 * r, .07 * r, .15 * r), m_plastik("nk_agiz", "#A81E2E", .5, isima=.1), c=(0, -.86 * r, -.18 * r), nu=8, nv=12)
    return y.mesh("nokta", 60)


# ---------------------------------------------------------------- öbür meyveler
class Elma(Kahraman):
    def __init__(self, r=.3, renk="#8CCB3E"):
        super().__init__(r, 1.45, (-.97, .12, .20), (.95, 0, .09), (.32, -.80, .09), renk, renk, kas="#3E6B14", iris="#3A6B1E", agiz_x=.25)
        y, m = Yapi(), malzeme("elma" + renk, srgb(renk), .25, kat=.5, isima=.08)
        a = np.linspace(-math.pi / 2, math.pi / 2, 30)
        y.donel([(r * (.93 * math.sin(q) - .26 * math.exp(-((q - math.pi / 2) / .42) ** 2) + .12 * math.exp(-((q + math.pi / 2) / .35) ** 2)), max(.0005, r * math.cos(q) ** .72 * (1 + .05 * math.sin(q))), max(.0005, r * math.cos(q) ** .72 * (1 + .05 * math.sin(q)))) for q in a], m, n=44)
        y.boru(np.array([[0, 0, .60], [.03, 0, .85], [.10, 0, 1.12]]) * r, [.045 * r, .035 * r, .050 * r], m_plastik("mey_sap", "#7A4A22", .7), n=10)
        y.kure((.26 * r, .11 * r, .03 * r), m_plastik("mey_yaprak", "#3FA535", .5, isima=.08), nu=8, nv=16, M=tas(.32 * r, 0, 1.02 * r) @ rot("Y", -.45))
        y.nesne("elma", 60).parent = self.ic


class Portakal(Kahraman):
    def __init__(self, r=.28, renk="#FF9A1E"):
        super().__init__(r, 1.45, (-.95, .14, .20), (.95, 0, .09), (.32, -.82, .09), renk, renk, kas="#8A4408", iris="#6B3A14", agiz_x=.25)
        y = Yapi()
        y.kure((r, r, .95 * r), malzeme("portakal" + renk, srgb(renk), .42, kabart=(46, .5), isima=.08), nu=26, nv=44)
        y.boru(np.array([[0, 0, .90], [.01, 0, 1.05]]) * r, .06 * r, m_plastik("mey_sap", "#5A8A2E", .7), n=9)
        y.kure((.28 * r, .13 * r, .03 * r), m_plastik("mey_yaprak", "#3FA535", .5, isima=.08), nu=8, nv=16, M=tas(-.26 * r, 0, 1.06 * r) @ rot("Y", .35))
        y.nesne("portakal", 60).parent = self.ic


class Armut(Kahraman):
    def __init__(self, r=.28, renk="#F2D53C"):
        super().__init__(r, 1.45, (-.93, .02, .20), (.95, -.15, .09), (.32, -.85, .09), renk, renk, kas="#7A6A10", iris="#4A6B1E", agiz_x=.25)
        y = Yapi()
        L = _ara([(q, 0, z) for q, z in ((.001, -.95), (.55, -.90), (.95, -.45), (.98, -.05), (.80, .40), (.52, .85), (.42, 1.18), (.26, 1.36), (.001, 1.38))], 6)
        y.donel([(z * r, max(.0005, q) * r, max(.0005, q) * r) for q, _, z in L], malzeme("armut" + renk, srgb(renk), .35, kat=.3, isima=.08, leke=.08, leke_olcek=9), n=44)
        y.boru(np.array([[0, 0, 1.34], [.02, 0, 1.55], [.10, 0, 1.72]]) * r, [.045 * r, .035 * r, .048 * r], m_plastik("mey_sap", "#7A4A22", .7), n=10)
        y.nesne("armut", 60).parent = self.ic


class Muz(Kahraman):
    """Ayakta duran, hafif bükük muz; gozluk: güneş gözlüğü."""

    def __init__(self, r=.42, renk="#FFD92E", gozluk=False):
        super().__init__(r, 1.42, (-.40, .20, .165), (.36, -.05, .080), (.17, -.92, .080), "#F0BE1E", renk, kas="#7A5A0A", iris="#5A3A14", agiz_x=.30, yanak="#FFA25A")
        y, m, k = Yapi(), malzeme("muz" + renk, srgb(renk), .40, isima=.10, leke=.05, leke_olcek=6), m_plastik("muz_uc", "#6B4A1E", .7)
        P = _ara(np.array([[.16, 0, -1.10], [.05, 0, -.80], [-.02, 0, -.30], [.0, 0, .25], [.12, 0, .75], [.30, 0, 1.12], [.40, 0, 1.38]]) * r, 7)
        y.boru(P, _dag([.10 * r, .30 * r, .40 * r, .42 * r, .37 * r, .20 * r, .095 * r], len(P)), m, n=30)
        for a in (-2.2, -.9, .6, 2.3):                           # kabuğun kenar çizgileri
            q = _dag([.10 * r, .30 * r, .40 * r, .42 * r, .37 * r, .20 * r, .095 * r], len(P))
            y.boru(P[3:-3] + np.stack([q[3:-3] * .985 * math.cos(a), q[3:-3] * .985 * math.sin(a), 0 * q[3:-3]], -1), .012 * r, m_plastik("muz_cizgi", "#E0B010", .5), n=6)
        y.boru(np.array([[.39, 0, 1.36], [.44, 0, 1.52]]) * r, [.10 * r, .115 * r], k, n=14)
        y.kure(.115 * r, k, c=(.443 * r, 0, 1.52 * r), nu=8, nv=14)
        y.kure(.10 * r, k, c=(.16 * r, 0, -1.10 * r), nu=8, nv=14)
        y.nesne("muz", 60).parent = self.ic
        if gozluk:
            y, c, g = Yapi(), m_plastik("mg_cam", "#17181D", .06), m_plastik("mg_cerceve", "#E4202C", .3, isima=.1)
            for s in (1, -1):
                M = tas(.20 * r * s, -.60 * r, .20 * r) @ rot("X", math.pi / 2)
                y.donel([(-.02 * r, .175 * r, .145 * r), (.03 * r, .175 * r, .145 * r), (.035 * r, .15 * r, .12 * r)], g, n=30, M=M)
                y.donel([(.031 * r, .152 * r, .122 * r), (.036 * r, .001, .001)], c, n=30, M=M)
            y.boru(np.array([[-.05, -.62, .24], [0, -.63, .26], [.05, -.62, .24]]) * r, .022 * r, g, n=8)
            y.nesne("gozluk", 40).parent = self.ic


class Uzum(Kahraman):
    """Üzüm salkımı; ortadaki iri tanede yüz."""

    def __init__(self, r=.32, renk="#8E4BC8"):
        super().__init__(r, 1.45, (-.98, .16, .17), (.82, .10, .075), (.20, -.86, .075), "#7A3AB4", renk, kas="#3E1468", iris="#5A2A8A", yanak="#FF9AD0", agiz_x=.30)
        y, m, m2 = Yapi(), malzeme("uzum" + renk, srgb(renk), .18, kat=.6, isima=.10), malzeme("uzum2" + renk, srgb("#7638B0"), .20, kat=.6, isima=.10)
        y.kure((.60 * r, .50 * r, .58 * r), m, c=(0, -.48 * r, .06 * r), nu=20, nv=34)
        q, i = np.random.default_rng(3), 0
        for z, R, n in ((.62, .62, 9), (.32, .80, 11), (0, .78, 11), (-.30, .62, 9), (-.58, .42, 6), (-.84, .18, 3)):
            for j in range(n):
                a = TAU * (j + .5 * (i % 2)) / n
                if math.sin(a) < -.45 and -.2 < z < .4:
                    continue
                b = .27 * r * q.uniform(.92, 1.08)
                y.kure(b, m if (i + j) % 2 else m2, c=(R * r * math.cos(a), R * .78 * r * math.sin(a), z * r), nu=12, nv=18)
            i += 1
        y.boru(np.array([[0, 0, .70], [.02, 0, 1.02], [.14, 0, 1.22]]) * r, [.06 * r, .045 * r, .06 * r], m_plastik("mey_sap", "#7A8A2E", .7), n=10)
        for s, e in ((1, .3), (-1, .15)):
            y.kure((.34 * r, .20 * r, .04 * r), m_plastik("mey_yaprak", "#3FA535", .5, isima=.08), nu=8, nv=18, M=tas(.34 * s * r, -.05 * r, .92 * r) @ rot("Y", -e * s))
        y.nesne("uzum", 60).parent = self.ic


# ---------------------------------------------------------------- eşyalar
def buyutec3(r=.26):
    """Büyük büyüteç: camın ortası orijinde, yüzü -Y, sapı aşağı."""
    from uzaytakim import m_saydam
    k, y, mt = kok("buyutec"), Yapi(), malzeme("buy_metal", srgb("#E8A93A"), .25, metal=.55, isima=.10)
    halka(y, r, r, 0, .11 * r, mt, n=70, m=14, M=rot("X", math.pi / 2))
    y.boru(np.array([[0, 0, -1.08 * r], [0, 0, -1.5 * r], [0, 0, -2.5 * r]]), [.09 * r, .13 * r, .15 * r], m_plastik("buy_sap", "#7A3A1E", .5), n=16)
    y.nesne("cerceve", 50).parent = k
    y = Yapi()
    y.donel([(0, .97 * r, .97 * r), (.10 * r, .55 * r, .55 * r), (.12 * r, .001, .001)], m_saydam("buy_cam3", "#DDF4FF", .05, .35), n=50, M=rot("X", math.pi / 2))
    y.nesne("cam", 60).parent = k
    return k


def pankart(metin="TOHUM", b=.5, carpi=True):
    """Saplı pankart: sapın tutma yeri orijinde, levha yukarıda, yüzü -Y."""
    k, y = kok("pankart"), Yapi()
    y.boru(np.array([[0, .02, -.20], [0, .02, .30]]), .016, m_plastik("pan_sap", "#B07A44", .7), n=9)
    y.kutu((-b / 2, -.012, .24), (b / 2, .014, .24 + .52 * b), m_plastik("pan_ak", "#FFFFFF", .6, isima=.16), .010)
    y.nesne("levha", 30).parent = k
    o = yazi3(metin, .30 * b, m_plastik("pan_yazi", "#2B2230", .5), .012, .002, en=.86 * b)
    o.parent, o.location = k, (0, -.020, .24 + .26 * b)
    if carpi:
        y = Yapi()
        c = .24 + .26 * b
        for s in (1, -1):
            y.boru(np.array([[-.40 * b, -.040, c - s * .20 * b], [.40 * b, -.040, c + s * .20 * b]]), .030 * b, m_plastik("pan_carpi", "#F01E32", .4, isima=.3), n=10)
        y.nesne("carpi", 40).parent = k
    return k


def cicek_tacyapragi(r=.30):
    """Çilek çiçeğinin beyaz taç yaprağı: dibi orijinde, +X'e uzanır, yüzü yukarı."""
    y, m = Yapi(), m_plastik("cic_ak", "#FFFFFF", .7, isima=.14)
    s, u = np.meshgrid(np.linspace(0, 1, 16), np.linspace(-1, 1, 13), indexing="ij")
    w = .46 * r * np.sin(math.pi * np.clip(.10 + .80 * s ** .8, 0, 1)) ** .6
    y.izgara(np.stack([r * s * (1 + .06 * np.cos(3 * u)), w * u, .10 * r * (np.sin(math.pi * s) + 1.0 * u ** 2 * s) + .10 * r * s ** 3], -1), m)
    return y.mesh("tac", 60)


def yarim_yuz(r=.5):
    """Kesik çileğin -Y'ye bakan yüzü: kırmızı kenar, pembe et, beyaz öz ve noktalara giden damarlar."""
    y = Yapi()
    R, Z, _ = _profil(60)
    dis = np.concatenate([np.stack([R, 0 * R, Z], -1), np.stack([-R, 0 * R, Z], -1)[::-1]])
    c = np.array([0, 0, -.12])
    for i, (k, renk, puan) in enumerate(((1.0, "#E01E32", 0), (.93, "#F5485A", .002), (.70, "#FF7A86", .004), (.46, "#FFB4BA", .006), (.27, "#FFF1EE", .008))):
        D = c + (dis - c) * np.array([k * (1 if i < 4 else .75), 1, k])
        s = np.linspace(0, 1, 6)[:, None, None]
        P = (c + (D - c) * s) * r
        P[..., 1] -= puan * r + .001
        y.izgara(P, malzeme("kesik%d" % i, srgb(renk), .30, kat=.4, isima=.12))
    q = np.arange(4, len(dis) - 4, 6)
    for j in q:
        a, b = c + (dis[j] - c) * .24, c + (dis[j] - c) * .90
        y.boru(np.stack([a, b]) * r + np.array([0, -.012 * r, 0]), [.010 * r, .004 * r], m_plastik("kesik_damar", "#FFF1EE", .5, isima=.12), n=5)
        y.kure((.030 * r, .012 * r, .030 * r), m_plastik("cilek_nokta", "#FFD36A", .35, isima=.14), c=tuple(dis[j] * .985 * r + np.array([0, -.012 * r, 0])), nu=6, nv=9)
    return y.mesh("kesik", 0)
