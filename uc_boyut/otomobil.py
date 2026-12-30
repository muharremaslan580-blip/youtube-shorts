"""Parçalarına ayrılabilen çizgi film otomobili (uzaklık alanından kesilir: kapı, kaput, bagaj, tavan, ön, arka, camlar), motor, tekerlek, koltuk ve ufak parçalar.
Araba -Y'ye bakar, tekerlek tabanı z=0, boyu 1.9."""
import hashlib
import math
import os

import bpy
import numpy as np

from canli import Govde
from karakter import Yuz
from okyanus import kok
from ortak import disli, m_plastik
from varlik import _ara, _dag, halka
from yapi import TAU, Yapi, ekle, malzeme, rot, srgb, tas

DEPO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cache", "ag")


# ---------------------------------------------------------------- uzaklık alanı
def _kutu(X, Y, Z, c, h, r):
    q = [np.abs(P - k) - (a - r) for P, k, a in zip((X, Y, Z), c, h)]
    return np.sqrt(sum(np.maximum(k, 0) ** 2 for k in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r


def _min(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * .25


def _max(a, b, k):
    return -_min(-a, -b, k)


def _ss(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


ON_AKS, ARKA_AKS, TEKER_R = -.575, .575, .235
_yf, _yb, _w = (lambda z: -.50 + .56 * (z - .60)), (lambda z: .68 - .46 * (z - .60)), (lambda z: .435 - .24 * (z - .60))


def _dis(X, Y, Z):
    """Arabanın dış yüzü."""
    ust = .635 - .105 * _ss(-Y, .42, .98) - .055 * _ss(Y, .55, .98)
    en = .515 - .055 * np.clip(np.abs(Y) / .95, 0, 1) ** 4 - .05 * _ss(Z, .45, .70) - .03 * _ss(-Z, -.34, -.16)
    alt = .17 + .10 * _ss(np.abs(Y), .72, .84)                      # tamponların arkası yüksek: tekerlek önünde sarkık kalmasın
    a = _kutu(X, Y, Z, (0, 0, (ust + alt) / 2), (en, .95, (ust - alt) / 2), .125)
    b = _kutu(X, Y, Z, (0, (_yf(Z) + _yb(Z)) / 2, .80), (_w(Z), (_yb(Z) - _yf(Z)) / 2, .275), .115)
    d = _min(a, b, .06)
    for y0 in (ON_AKS, ARKA_AKS):                                   # çamurluk boşluğu ve dudağı
        c = np.sqrt((Y - y0) ** 2 + (Z - .235) ** 2)
        d = _min(d, np.maximum(np.maximum(np.abs(c - .300) - .022, np.abs(np.abs(X) - .478) - .030), .245 - Z), .035)
        d = _max(d, -np.maximum(c - .282, .27 - np.abs(X)), .015)
    return d


def _cam(X, Y, Z):
    a = np.abs(X)
    z = np.maximum(.675 - Z, Z - .960)
    kapi = _max(_max(_yf(Z) + .115 - Y, Y - .165, .03), z, .05)
    arka = _max(_max(.235 - Y, Y - (_yb(Z) - .115), .03), z, .05)
    yan = np.maximum(np.minimum(kapi, arka), .20 - a)
    cap = _max(a - (_w(Z) - .085), z, .06)
    return np.minimum(yan, np.minimum(np.maximum(cap, Y + .12), np.maximum(cap, .42 - Y)))


_kapi = lambda X, Y, Z: np.maximum(np.maximum(_max(np.maximum(-.345 - Y, Y - .198), np.maximum(.215 - Z, Z - .988), .06), _yf(Z) + .050 - Y), .20 - np.abs(X))
_kaput = lambda X, Y, Z: np.maximum(np.maximum(np.abs(X) - .375, np.maximum(Y + .480, -.900 - Y)), .47 - Z)
_bagaj = lambda X, Y, Z: np.maximum(np.maximum(np.abs(X) - .355, .705 - Y), .40 - Z)
_tavan = lambda X, Y, Z: .652 - Z


def _parca(ad):
    B, D = .0045, .0015

    def f(X, Y, Z):
        d = _dis(X, Y, Z)
        if ad.startswith("cam"):
            g = np.maximum(np.maximum(d + .007, -(d + .037)), _cam(X, Y, Z) - .014)
            k = _kapi(X, Y, Z)
            if ad == "cam_tavan":
                return np.maximum(g, -k)
            return np.maximum(np.maximum(g, k), -X if ad == "cam_sol" else X)
        s = np.maximum(np.maximum(d, -(d + .028)), -_cam(X, Y, Z))
        kapi, kaput, bagaj, tavan = _kapi(X, Y, Z), _kaput(X, Y, Z), _bagaj(X, Y, Z), _tavan(X, Y, Z)
        if ad in ("kapi_sol", "kapi_sag"):
            return np.maximum(np.maximum(s, kapi + B), -X if ad == "kapi_sol" else X)
        if ad == "kaput":
            return np.maximum(s, kaput + B)
        if ad == "bagaj":
            return np.maximum(s, bagaj + B)
        if ad == "tavan":
            return np.maximum(np.maximum(s, tavan + D), -(kapi - D))
        r = np.maximum(np.maximum(s, -(tavan - D)), np.maximum(-(kapi - D), np.maximum(-(kaput - D), -(bagaj - D))))
        return np.maximum(r, Y + .0745 if ad == "on" else -.0745 - Y)
    return f


KUTULAR = {"kapi_sol": ((.18, -.38, .18), (.56, .23, 1.02)), "kapi_sag": ((-.56, -.38, .18), (-.18, .23, 1.02)), "kaput": ((-.40, -.94, .44), (.40, -.45, .70)), "bagaj": ((-.38, .68, .36), (.38, .98, .72)),
           "tavan": ((-.52, -.56, .62), (.52, .74, 1.10)), "on": ((-.56, -.98, .13), (.56, -.05, .70)), "arka": ((-.56, -.10, .13), (.56, .98, .70)),
           "cam_sol": ((.16, -.42, .62), (.50, .24, 1.0)), "cam_sag": ((-.50, -.42, .62), (-.16, .24, 1.0)), "cam_tavan": ((-.48, -.54, .62), (.48, .72, 1.0))}


class _Alan(Govde):
    def __init__(self, f, a, b, adim):
        super().__init__(adim)
        self.f, self.kt = f, (np.array(a, float) - 2 * adim, np.array(b, float) + 2 * adim)
        self.p = [("k", np.zeros(3), np.zeros(3), 1, 1, "#FFFFFF", .01)]

    def alan(self, X, Y, Z, tek=False):
        d = self.f(X, Y, Z) + 0 * (X + Y + Z)
        return (d, [d]) if tek else d

    def _kutu(self):
        return self.kt


def _ag(ad, adim=.0105):
    """Parça ağı; bir kez hesaplanıp diske konur."""
    with open(os.path.abspath(__file__), "rb") as f:
        s = f.read()
    im = hashlib.md5(s[s.index(b"# ---------------------------------------------------------------- uzakl"):s.index(b"class _Alan")] + str(adim).encode()).hexdigest()[:10]
    yol = os.path.join(DEPO, f"oto_{ad}_{im}.npz")
    if os.path.exists(yol):
        z = np.load(yol)
        return z["V"], z["F"]
    V, F, _ = _Alan(_parca(ad), *KUTULAR[ad], adim).ag()
    F = F[(F >= 0).all(1)]
    os.makedirs(DEPO, exist_ok=True)
    np.savez(yol + ".tmp.npz", V=V.astype(np.float32), F=F.astype(np.int32))
    os.replace(yol + ".tmp.npz", yol)
    return V, F


def _mesh(ad, V, F, mat, keskin=38):
    me = bpy.data.meshes.new(ad)
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(F.size)
    me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", (np.arange(len(F)) * 4).astype(np.int32))
    me.materials.append(mat)
    me.update(calc_edges=True)
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(keskin))
    return me


# ---------------------------------------------------------------- malzeme
m_boya = lambda r: malzeme("oto_boya" + r, srgb(r), .22, kat=1.0, isima=.10)
m_celikk = lambda: malzeme("oto_celik", srgb("#C3CEDB"), .30, metal=.55, isima=.07)
m_krom = lambda: malzeme("oto_krom", srgb("#EDF2F8"), .14, metal=.70, isima=.10)
m_lastik = lambda: malzeme("oto_lastik", srgb("#23252C"), .75)
m_camm = lambda: malzeme("oto_cam", srgb("#16324A"), .06, kat=1.0, isima=.05)


# ---------------------------------------------------------------- parçalar
def teker_mesh(r=TEKER_R, en=.17):
    """Ekseni X; ortası orijinde, dış yüzü +X."""
    y, M = Yapi(), rot("Y", math.pi / 2)
    h = en / 2
    y.donel([(-h * .80, r * .60, r * .60), (-h, r * .74, r * .74), (-h * .96, r * .93, r * .93), (-h * .60, r, r), (h * .60, r, r), (h * .96, r * .93, r * .93), (h, r * .74, r * .74), (h * .80, r * .60, r * .60)], m_lastik(), n=44, M=M)
    j = malzeme("oto_jant", srgb("#E9EEF5"), .22, metal=.45, isima=.10)
    y.donel([(h * .80, r * .62, r * .62), (h * .92, r * .58, r * .58), (h * .50, r * .52, r * .52), (h * .40, .001, .001)], malzeme("oto_jant_ic", srgb("#5C6675"), .4, metal=.4), n=44, M=M)
    halka(y, r * .60, r * .60, h * .84, r * .045, j, n=44, m=9, M=M)
    for i in range(5):
        a = TAU * i / 5
        d = np.array([0, math.cos(a), math.sin(a)])
        y.boru(np.stack([d * r * .08 + [h * .80, 0, 0], d * r * .34 + [h * .76, 0, 0], d * r * .58 + [h * .78, 0, 0]]), [r * .12, r * .09, r * .11], j, n=9)
    y.kure((h * .22, r * .15, r * .15), j, c=(h * .82, 0, 0), nu=9, nv=16)
    return y.mesh("teker", 40)


def koltuk_mesh(renk="#3B4A66"):
    y, m = Yapi(), m_plastik("koltuk" + renk, renk, .7)
    y.kutu((-.15, -.17, 0), (.15, .15, .11), m, .04)
    y.kutu((-.145, .09, .06), (.145, .20, .46), m, .045, M=tas(0, 0, 0) @ rot("X", -.12))
    y.kutu((-.075, .13, .47), (.075, .20, .60), m, .03, M=rot("X", -.12))
    return y.mesh("koltuk", 45)


def direksiyon_mesh():
    y, m = Yapi(), malzeme("direksiyon", srgb("#23252C"), .5)
    M = rot("X", 1.15)
    halka(y, .115, .115, 0, .015, m, n=40, m=9, M=M)
    for a in (.5, math.pi - .5, -math.pi / 2):
        y.boru(np.array([[0, 0, -.01], [.055 * math.cos(a), .055 * math.sin(a), -.005], [.11 * math.cos(a), .11 * math.sin(a), 0]]), .012, m, n=8, M=M)
    y.kure((.035, .035, .015), m, c=(0, 0, 0), nu=8, nv=16, M=M)
    y.boru(np.array([[0, 0, 0], [0, 0, -.10], [0, 0, -.22]]), .014, m, n=8, M=M)
    return y.mesh("direksiyon", 50)


def motor_mesh(renk="#F2A21B"):
    """Çizgi film motoru: blok, dört silindir başlığı, kasnaklar, kayış, egzoz boruları. Ortası orijinde, -Y'ye bakar, eni ≈.5."""
    y = Yapi()
    g, k, a = m_plastik("motor" + renk, renk, .35, isima=.08), malzeme("motor_koyu", srgb("#3A424F"), .5, metal=.3), m_krom()
    y.kutu((-.20, -.15, -.18), (.20, .17, .06), g, .03)
    y.kutu((-.225, -.13, .04), (.225, .15, .12), k, .02)
    y.kutu((-.17, -.10, -.25), (.17, .12, -.17), k, .025)
    for i in range(4):
        x = -.15 + .10 * i
        y.donel([(.11, .040, .040), (.17, .042, .042), (.19, .030, .030), (.20, .012, .012), (.235, .012, .012), (.24, .001, .001)], a, n=18, M=tas(x, .02, 0))
        P = _ara([(x, -.12, .09), (x * 1.05, -.19, .06), (x * 1.0, -.20, -.02)], 5)
        y.boru(P, .020, a, n=10)
    M = rot("X", math.pi / 2)
    for cx, cz, r in ((-.235, -.10, .075), (.235, -.10, .075), (0, -.255, .055)):
        y.donel([(.10, .001, .001), (.10, r, r), (.115, r * .82, r * .82), (.13, r, r), (.14, r * .9, r * .9), (.14, .001, .001)], k, n=26, M=tas(cx, 0, cz) @ M)
        y.kure((.02, .02, .012), a, c=(0, 0, .142), nu=6, nv=12, M=tas(cx, 0, cz) @ M)
    return y.mesh("motor", 40)


def civata_mesh(k=1.0):
    y, m = Yapi(), m_krom()
    y.donel([(-.045 * k, .001, .001), (-.045 * k, .013 * k, .013 * k), (.012 * k, .013 * k, .013 * k), (.012 * k, .028 * k, .028 * k), (.034 * k, .028 * k, .028 * k), (.034 * k, .001, .001)], m, n=6)
    return y.mesh("civata", 30)


def somun_mesh(k=1.0):
    y = Yapi()
    y.donel([(-.012 * k, .014 * k, .014 * k), (-.012 * k, .030 * k, .030 * k), (.012 * k, .030 * k, .030 * k), (.012 * k, .014 * k, .014 * k), (-.012 * k, .014 * k, .014 * k)], malzeme("somun", srgb("#F2C14E"), .25, metal=.5, isima=.08), n=6)
    return y.mesh("somun", 30)


def yay_mesh(k=1.0, renk="#3EC6FF"):
    y, t = Yapi(), np.linspace(0, 5 * TAU, 90)
    y.boru(np.stack([.034 * k * np.cos(t), .034 * k * np.sin(t), .13 * k * (t / t[-1] - .5)], -1), .0075 * k, m_plastik("yay" + renk, renk, .3, isima=.1), n=7)
    return y.mesh("yay", 60)


def disli_mesh(r=.055, renk="#FF8A3C"):
    y = Yapi()
    o = disli(r, 10, m_plastik("disli" + renk, renk, .35, isima=.10), .022, .35)
    me = o.data
    bpy.data.objects.remove(o)
    del y
    return me


# ---------------------------------------------------------------- araba
PATLAMA = {"kapi_sol": (.52, 0, .04), "kapi_sag": (-.52, 0, .04), "kaput": (0, -.34, .46), "bagaj": (0, .40, .40), "tavan": (0, .04, .62), "on": (0, -.52, -.02), "arka": (0, .46, -.02),
           "teker0": (.42, -.30, -.16), "teker1": (-.42, -.30, -.16), "teker2": (.42, .34, -.16), "teker3": (-.42, .34, -.16),
           "koltuk0": (.10, .02, .26), "koltuk1": (-.10, .02, .26), "direksiyon": (.10, -.10, .34), "motor": (0, -.16, .20), "sasi": (0, 0, -.12)}


class Araba:
    """.kok, .p[ad] = (nesne, orta), .yuz (far gözlü yüz; ön parçayla gider)."""

    def __init__(self, renk="#DB1524", metal=False, yuz=True, camli=True, tekerli=True, icli=True, motorlu=True, far=True, iris="#2A6FB8"):
        self.kok, self.p, self.renk = kok("araba"), {}, renk
        g = m_celikk() if metal else m_boya(renk)
        for ad in ("kapi_sol", "kapi_sag", "kaput", "bagaj", "tavan", "on", "arka"):
            self._ekle(ad, _mesh(ad, *_ag(ad), g), np.mean(KUTULAR[ad], 0))
        kr = m_krom()
        if camli:
            for ad, eb in (("cam_sol", "kapi_sol"), ("cam_sag", "kapi_sag"), ("cam_tavan", "tavan")):
                o = ekle(bpy.data.objects.new(ad, _mesh(ad, *_ag(ad), m_camm(), 60)))
                o.parent = self.p[eb][0]
        if not metal:
            for s, eb in ((1, "kapi_sol"), (-1, "kapi_sag")):       # kapı kolu ve ayna
                y = Yapi()
                y.boru(np.array([[.497 * s, .055, .575], [.522 * s, .085, .578], [.522 * s, .125, .578], [.497 * s, .155, .575]]), .012, kr, n=8)
                y.kure((.030, .045, .036), g, c=(.500 * s, -.300, .725), nu=9, nv=16)
                y.boru(np.array([[.44 * s, -.30, .68], [.47 * s, -.30, .70], [.49 * s, -.30, .715]]), .012, g, n=7)
                y.nesne("kapi_ek", 50).parent = self.p[eb][0]
            for s, eb in ((-1, "on"), (1, "arka")):                  # tamponlar
                y = Yapi()
                P = _ara([(-.475, .86 * s, .262), (-.420, .945 * s, .254), (-.20, .980 * s, .250), (.20, .980 * s, .250), (.420, .945 * s, .254), (.475, .86 * s, .262)], 6)
                y.boru(P, .032, kr, n=12)
                if s > 0:
                    for q in (1, -1):
                        y.kure((.070, .030, .050), malzeme("stop", srgb("#FF2E3C"), .2, kat=.8, isima=.5), c=(.33 * q, .930, .480), nu=10, nv=18)
                    y.kutu((-.13, .955, .36), (.13, .972, .43), m_plastik("plaka", "#FFFFFF", .5, isima=.1), .006)
                y.nesne("tampon", 50).parent = self.p[eb][0]
        if far:
            y = Yapi()
            for q in (1, -1):
                y.donel([(.0, .124, .124), (.05, .128, .128), (.062, .112, .112)], kr, n=36, M=tas(.300 * q, -.880, .475) @ rot("X", math.pi / 2 + .08))
            y.nesne("far", 50).parent = self.p["on"][0]
        self.yuz = None
        if yuz:
            self.yuz = Yuz(self.p["on"][0], (0, -.915, .475), .110, renk if not metal else "#C3CEDB", 0, 2.73, iris, "#2A1216" if not metal else "#3A424F", None, "#3A1216", .30, -.95, .34, 1.75)
        if tekerli:
            me = teker_mesh()
            for i, (x, y0) in enumerate(((1, ON_AKS), (-1, ON_AKS), (1, ARKA_AKS), (-1, ARKA_AKS))):
                o = self._ekle(f"teker{i}", me, (.445 * x, y0, TEKER_R))
                o["yan"] = x
        if icli:
            for i, x in enumerate((.20, -.20)):
                self._ekle(f"koltuk{i}", koltuk_mesh(), (x, .10, .36), yerel=True)
            self._ekle("direksiyon", direksiyon_mesh(), (.20, -.22, .66), yerel=True)
        if motorlu:
            self._ekle("motor", motor_mesh(), (0, -.62, .36), yerel=True, k=.62)
        self.ayarla()

    def _ekle(self, ad, me, orta, yerel=False, k=1.0):
        """yerel: ağın kendi ortası orijinde (teker, koltuk…)."""
        o = ekle(bpy.data.objects.new(ad, me))
        o.parent = self.kok
        self.p[ad] = (o, np.array(orta, float), yerel or ad.startswith("teker"), k)
        return o

    def ayarla(self, yer=(0, 0, 0), don=0.0, yat=0.0, egim=0.0, olcek=1.0, patla=0.0, t=0.0, donus=0.0, direksiyon=0.0, ez=0.0, kapi=0.0):
        """patla: 0 birleşik, 1 dağılmış; donus: tekerlek dönüşü (rad); kapi: kapı açıklığı (rad); ez: basıklık."""
        K = self.kok
        K.location, K.rotation_euler, K.scale = yer, (yat, egim, don), (olcek * (1 + .4 * ez), olcek * (1 + .4 * ez), olcek * (1 - ez))
        for i, (ad, (o, c, yerel, k)) in enumerate(self.p.items()):
            u = np.array(PATLAMA.get(ad, (0, 0, 0)), float) * patla
            a = np.array([.10 * math.sin(1.3 * t + i), .13 * math.sin(1.1 * t + 2 * i), .16 * math.sin(.9 * t + 3 * i)]) * min(patla, 1)
            if ad.startswith("teker"):
                ters = o["yan"] < 0
                o.rotation_euler = (donus, a[1], a[2] + (math.pi if ters else 0) + (direksiyon if ad in ("teker0", "teker1") else 0))
                if ters:
                    o.rotation_euler[0] = -donus
                o.location = c + u
                continue
            o.rotation_euler = a
            R = o.rotation_euler.to_matrix()
            if ad in ("kapi_sol", "kapi_sag") and kapi:
                q = 1 if ad == "kapi_sol" else -1
                o.rotation_euler = (a[0], a[1], a[2] + kapi * q)
                R = o.rotation_euler.to_matrix()
                m = np.array([.47 * q, -.345, 0])
                o.location = m + u - np.array(R @ o.location.__class__(m))
            elif yerel:
                o.location, o.scale = c + u, (k,) * 3
            else:
                o.location = c + u - np.array(R @ o.location.__class__(c))

    def malzeme(self, m, adlar=("kapi_sol", "kapi_sag", "kaput", "bagaj", "tavan", "on", "arka")):
        for a in adlar:
            self.p[a][0].data.materials[0] = m


class Motor:
    """Yüzlü motor (gelin). .kok, .yuz; duvak=True ise tüllü."""

    def __init__(self, k=1.0, renk="#F2A21B", duvak=False, kirpik=True):
        self.kok = kok("motor")
        o = ekle(bpy.data.objects.new("motor", motor_mesh(renk)))
        o.parent = self.kok
        self.yuz = Yuz(self.kok, (0, -.168, -.030), .062, renk, 0, 1.25, "#2E8B57", "#5A3416", "#FF6A5A", "#A8142E", .25, -1.45, .25, .9)
        if kirpik:
            y, km = Yapi(), malzeme("kirpik", srgb("#2A1420"), .6)
            for q in (1, -1):
                for a, b in ((.30, .040), (.75, .044), (1.20, .038)):
                    c, d = np.array([.077 * q, -.205, -.030]), np.array([q * math.cos(a), -.10, math.sin(a)])
                    y.boru(np.stack([c + d * .058, c + d * (.058 + b * .6), c + d * (.058 + b) + [0, 0, .010]]), [.0085, .007, .003], km, n=7)
            y.nesne("kirpik", 50).parent = self.kok
        if duvak:
            y = Yapi()
            m = malzeme("duvak", srgb("#FFFFFF"), .8, kumas=.3, isima=.30)
            a, s = np.meshgrid(np.linspace(math.radians(-15), math.radians(195), 60), np.linspace(0, 1, 16), indexing="ij")
            R = .10 + .30 * s ** .7 + .018 * np.sin(13 * a) * s
            y.izgara(np.stack([R * np.cos(a) * 1.15, .03 + R * np.sin(a) * .75, .33 - .56 * s ** 1.7], -1), m)
            for i in range(9):                                      # taç çiçekleri
                b = math.radians(-20 + 220 * i / 8)
                for j in range(5):
                    e = TAU * j / 5
                    y.kure((.020, .020, .012), m_plastik("tac" + str(i % 2), ("#FFFFFF", "#FFB3CF")[i % 2], .6, isima=.2), c=(.125 * math.cos(b) + .017 * math.cos(e), .02 + .085 * math.sin(b) - .01 + .017 * math.sin(e), .315), nu=6, nv=9)
                y.kure(.011, m_plastik("tac_orta", "#FFD23E", .5, isima=.3), c=(.125 * math.cos(b), .01 + .085 * math.sin(b), .327), nu=6, nv=9)
            y.nesne("duvak", 60).parent = self.kok
        self.kok.scale = (k,) * 3


class Saman:
    """Çevrede asılı duran ufak parçalar (cıvata, somun, yay, dişli). ayarla(t, p): p 0 → 1 yerlerine açılır."""

    def __init__(self, n=60, merkez=(0, 0, .5), kutu=(1.0, .9, .9), tohum=3, ic=.42):
        r = np.random.default_rng(tohum)
        M = [civata_mesh(1.5), somun_mesh(1.5), yay_mesh(1.1), disli_mesh(.060), civata_mesh(1.2), disli_mesh(.045, "#B977FF"), yay_mesh(.9, "#4BD37B"), somun_mesh(1.2)]
        self.o, self.m = [], np.asarray(merkez, float)
        for i in range(n):
            while True:
                d = r.uniform(-1, 1, 3)
                if ic < np.linalg.norm(d) < 1.15:
                    break
            self.o.append((ekle(bpy.data.objects.new("ufak", M[i % len(M)])), d * kutu, r.uniform(0, TAU, 3), r.uniform(.8, 1.25), r.uniform(-2, 2, 3)))

    def ayarla(self, t, p=1.0):
        for o, d, f, k, h in self.o:
            o.location = self.m + d * p + [0, 0, .02 * math.sin(2 * t + f[0])]
            o.rotation_euler = f + h * (t + 1.5 * (1 - min(p, 1)))
            o.scale = (max(1e-4, k * min(1, p * 1.5)),) * 3


def yuzey(y0, z0):
    """Verilen (y, z) noktasında yan yüzün x'i (arabanın kendi ekseninde)."""
    a, b = .20, .62
    for _ in range(22):
        m = (a + b) / 2
        if float(_dis(np.array([m]), np.array([y0]), np.array([z0]))[0]) < 0:
            a = m
        else:
            b = m
    return a
