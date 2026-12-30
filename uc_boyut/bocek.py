"""Kelebek takımı: çıplak ayaklı yüzlü kelebek (kanat çırpar, ayağını istediği yere basar), aç tırtıl, yüzlü yumurta, tat alıcı yaratıklar, dev dil, dev papatya, ısırılan yaprak, saksılı bitkiler, hamburger ve yumurta sepeti."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from karakter import Kollar, Yuz, _Yenilenen  # noqa: E402
from meyve import nes  # noqa: E402
from okyanus import kok  # noqa: E402
from ortak import m_plastik  # noqa: E402
from varlik import _ara, _dag, halka  # noqa: E402
from yapi import TAU, Yapi, malzeme, rot, srgb, tas  # noqa: E402

# renk takımları: (iç, orta, kenar, benek, gövde, şerit, bacak)
TAKIM = {
    "turuncu": ("#FFD23C", "#FF7A1E", "#3A1E2E", "#FFFFFF", "#6A3A7E", "#8A56A0", "#5A2E6E"),
    "pembe": ("#FFD0F0", "#F0469A", "#5A1E5E", "#FFE98A", "#7A3AB4", "#9A5AD0", "#6A2EA0"),
    "mavi": ("#A8F0FF", "#2A8AF0", "#14245E", "#FFFFFF", "#2E4A9A", "#4A6AC0", "#263E86"),
}
UST = [(0, 0), (.08, .24), (.30, .64), (.70, .96), (1.06, 1.04), (1.28, .88), (1.27, .58), (1.10, .30), (.78, .09), (.36, -.03)]
ALT = [(0, 0), (.36, -.01), (.74, -.10), (.98, -.32), (1.02, -.60), (.86, -.86), (.62, -.98), (.42, -.88), (.24, -.58), (.10, -.28)]


def _dis(P, n=110):
    """Kapalı, yumuşak kenar (Catmull-Rom)."""
    P = np.array(P, float)
    k, m = len(P), n // len(P)
    out = []
    for i in range(k):
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % k], P[(i + 2) % k]
        if i == 0 or i == k - 1:                                 # kök sivri kalsın
            a, d = (b, d) if i == 0 else (a, c)
        for t in np.linspace(0, 1, m, endpoint=False):
            out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)


def kanat_mesh(sekil, W, takim, s=1):
    """Yastık gibi kabarık kanat; kökü orijinde, +X'e (s=-1: -X'e) açılır, yüzü -Y."""
    ic, orta, kenar, benek, *_ = TAKIM[takim]
    D, y = _dis(sekil), Yapi()
    c = D.mean(0)
    n = len(D)
    yuk = lambda q: -.085 * W * np.sqrt(np.clip(1 - q ** 2, 0, 1)) - .004 * W
    for a, b, renk, isi in ((0, .44, ic, .16), (.44, .80, orta, .12), (.80, 1.0, kenar, .04)):
        q = np.linspace(a, b, 7)[:, None]
        for yon in (1, -1):
            X = c[0] + (D[None, :, 0] - c[0]) * q
            Z = c[1] + (D[None, :, 1] - c[1]) * q
            P = np.stack([s * X * W, np.broadcast_to(yon * yuk(q), X.shape), Z * W], -1)
            y.izgara(P, m_plastik("knt" + renk, renk, .45, isima=isi), kv=True)
    for i in range(0, n, 9):                                     # kenar benekleri
        p = c + (D[i] - c) * .905
        if np.hypot(*p) < .45:
            continue
        for yon in (1, -1):
            y.kure((.036 * W, .014 * W, .036 * W), m_plastik("knt_b" + benek, benek, .4, isima=.2), c=(s * p[0] * W, yon * yuk(.905), p[1] * W), nu=7, nv=10)
    for i in range(6, n - 6, 13):                                # damarlar
        L = np.array([np.array([.05, .02 if sekil is UST else -.02]) + (D[i] - [.05, 0]) * u for u in np.linspace(0, .80, 9)])
        e = np.linalg.norm(L - c, axis=1) / np.maximum(1e-6, np.linalg.norm(D[i] - c))
        for yon in (1, -1):
            y.boru(np.stack([s * L[:, 0] * W, yon * yuk(np.clip(e, 0, .98)), L[:, 1] * W], -1), .009 * W, m_plastik("knt" + kenar, kenar, .45, isima=.04), n=6)
    return y.mesh("kanat", 60)


def ayak_ciz(y, r, renk="#FFB489", M=None):
    """Çıplak çizgi film ayağı: bilek orijinde, parmaklar -Y'de, taban z=-.16r."""
    m, u = m_plastik("ayak" + renk, renk, .5, isima=.08), m_plastik("ayak_tirnak", "#FFE6DA", .35, isima=.15)
    y.kure((.225 * r, .37 * r, .135 * r), m, c=(0, -.14 * r, -.03 * r), nu=12, nv=20, M=M)
    y.kure((.15 * r, .16 * r, .16 * r), m, c=(0, .03 * r, .02 * r), nu=9, nv=14, M=M)
    for i, x in enumerate((-.165, -.055, .055, .165)):
        b = .080 * r * (1.12 if i in (1, 2) else 1.0)
        y.kure(b, m, c=(x * r, (-.50 + .05 * abs(x) / .165) * r, -.035 * r), nu=9, nv=14, M=M)
        y.kure((.045 * r, .020 * r, .035 * r), u, c=(x * r, (-.50 + .05 * abs(x) / .165) * r - b * .86, -.015 * r), nu=6, nv=9, M=M)


class Kelebek:
    """Yüzlü kelebek; -Y'ye bakar. Kök ayak tabanının z=0'ı; boyu yaklaşık 4.9 r, kanat açıklığı 5.2 r. ek: 'fiyonk', 'gozluk' (pilot), 'sef', 'onluk'."""

    def __init__(self, r=.2, takim="turuncu", ek=(), kirpik=False, W=2.05):
        ic, orta, kenar, benek, gov, serit, bac = TAKIM[takim]
        self.r, self.bac = r, bac
        self.kok, self.ic = kok("kelebek"), kok("ic")
        self.ic.parent = self.kok
        y, g, s_ = Yapi(), m_plastik("klb" + gov, gov, .55, isima=.08), m_plastik("klb" + serit, serit, .55, isima=.08)
        T = _ara([(q, 0, z) for z, q in ((.62, .001), (.55, .30), (.25, .52), (-.10, .58), (-.55, .60), (-.95, .46), (-1.18, .20), (-1.24, .001))], 6)
        for i in range(len(T) - 1):                               # şeritli gövde
            z = (T[i][2] + T[i + 1][2]) / 2
            y.donel([(T[i][2] * r, max(.0005, T[i][0]) * r, max(.0005, T[i][0]) * r * .92), (T[i + 1][2] * r, max(.0005, T[i + 1][0]) * r, max(.0005, T[i + 1][0]) * r * .92)], s_ if (z < -.10 and int((z + 3) / .24) % 2) else g, n=36, kapak=False)
        y.kure((.95 * r, .90 * r, .88 * r), g, c=(0, 0, 1.28 * r), nu=24, nv=40)
        for i in range(16):                                       # tüylü yaka
            a = TAU * i / 16
            y.kure((.17 * r, .17 * r, .13 * r), m_plastik("klb_yaka", "#FFF3E2", .8, isima=.14), c=(.42 * r * math.cos(a), .40 * r * math.sin(a), .52 * r), nu=8, nv=12)
        for s in (1, -1):
            y.boru(_ara(np.array([[.28 * s, 0, 2.05], [.40 * s, -.05, 2.50], [.72 * s, -.10, 2.78]]) * r, 7), .040 * r, g, n=9)
            y.kure(.115 * r, m_plastik("knt" + orta, orta, .45, isima=.12), c=(.74 * s * r, -.10 * r, 2.80 * r), nu=9, nv=14)
            if kirpik:
                for j in range(3):
                    a = .25 + .45 * j
                    p = np.array([(.36 + .30 * math.cos(a)) * s, -.86, 1.40 + .30 * math.sin(a)])
                    y.boru(np.stack([p, p + np.array([.13 * math.cos(a) * s, -.10, .13 * math.sin(a) + .03])]) * r, [.026 * r, .008 * r], m_plastik("kirpik", "#1E1430", .4), n=7)
        y.nesne("govde", 60).parent = self.ic
        self.yuz = Yuz(self.ic, (0, -.83 * r, 1.34 * r), .245 * r, kapak=serit, iris="#3A7A3E" if takim == "turuncu" else "#5A3A9A", kas=kenar, yanak="#FF9AB0", agiz_x=.30, aralik=1.18)
        self.kol = Kollar(self.ic, .105 * r, bac, k=1.0)
        self.kanat = []
        for sk, W_, z in ((UST, W * r, .42 * r), (ALT, W * r * .92, .22 * r)):
            for s in (1, -1):
                o = nes("kanat", kanat_mesh(sk, W_, takim, s), (.22 * r * s, .42 * r, z))
                o.parent = self.ic
                self.kanat.append((o, s, sk is UST))
        self.bacak = _Yenilenen("bacak", self.kok)
        self._ek(ek, r)

    def _ek(self, ek, r):
        def bagla(y, ad):
            o = y.nesne(ad, 50)
            o.parent = self.ic
            return o
        if "fiyonk" in ek:
            y, m = Yapi(), m_plastik("fiyonk", "#FF3E6E", .45, isima=.12)
            M = tas(.42 * r, -.45 * r, 2.02 * r) @ rot("Y", .35)
            for s in (1, -1):
                y.kure((.26 * r, .10 * r, .19 * r), m, c=(.27 * r * s, 0, 0), nu=10, nv=16, M=M)
            y.kure(.10 * r, m_plastik("fiyonk_orta", "#FFFFFF", .45, isima=.12), nu=8, nv=12, M=M)
            bagla(y, "fiyonk")
        if "gozluk" in ek:                                        # pilot başlığı ve gözlüğü (alnında)
            y, d, c = Yapi(), m_plastik("pilot_deri", "#7A4422", .7, isima=.05), m_plastik("pilot_cam", "#BFF0FF", .08, isima=.35)
            a = np.linspace(.35, math.pi / 2, 12)
            y.donel([(1.28 * r + .92 * r * math.sin(q), 1.00 * r * math.cos(q) + 1e-4, .95 * r * math.cos(q) + 1e-4) for q in a], d, n=44)
            halka(y, .945 * r, .90 * r, 1.60 * r, .055 * r, m_plastik("pilot_kayis", "#3A2214", .7), n=60, m=9)
            for s in (1, -1):
                M = tas(.29 * r * s, -.80 * r, 1.86 * r) @ rot("X", math.pi / 2 - .45)
                y.donel([(-.02 * r, .24 * r, .19 * r), (.10 * r, .25 * r, .20 * r), (.12 * r, .20 * r, .155 * r)], m_plastik("pilot_metal", "#E8B84A", .3, isima=.10), n=30, M=M)
                y.donel([(.105 * r, .205 * r, .16 * r), (.125 * r, .001, .001)], c, n=30, M=M)
            bagla(y, "pilot")
        if "sef" in ek:
            y, m = Yapi(), m_plastik("sef_ak", "#FFFFFF", .75, isima=.16)
            y.donel([(1.98 * r, .66 * r, .62 * r), (2.42 * r, .70 * r, .66 * r)], m, n=40, kapak=False)
            for i in range(9):
                a = TAU * i / 9
                y.kure((.34 * r, .34 * r, .36 * r), m, c=(.50 * r * math.cos(a), .48 * r * math.sin(a), 2.66 * r), nu=10, nv=16)
            y.kure((.60 * r, .58 * r, .42 * r), m, c=(0, 0, 2.86 * r), nu=12, nv=22)
            bagla(y, "sef")
        if "onluk" in ek:
            y, m = Yapi(), m_plastik("onluk_ak", "#FFFFFF", .75, isima=.16)
            u, v = np.meshgrid(np.linspace(-1, 1, 15), np.linspace(0, 1, 13), indexing="ij")
            z = .42 - 1.15 * v
            w = .50 * (1 - .35 * v ** 3)
            R = np.interp(z, [-1.0, -.55, -.10, .25, .5], [.46, .60, .58, .52, .36])
            a = u * w / np.maximum(.3, R)
            y.izgara(np.stack([(R + .05) * np.sin(a), -(R * .92 + .05) * np.cos(a), z], -1) * r, m)
            bagla(y, "onluk")

    def ayarla(self, t, sag=(1.15, -.45, .55), sol=(-1.15, -.45, .55), ps="acik", pg="acik", kanat=.18, cirp=.28, hiz=3.0, boy=2.05, z=0.0, ez=0.0, egik=0.0, one=0.0, don=0.0, ayak=((-.30, -.10, .16, 0), (.30, -.10, .16, 0)), adim=None, ds=None, dg=None, **yuz):
        """ayak: (sol, sağ) bilek yerleri (r katı; kökten) ve burun kalkıklığı; adim: yürüyüş fazı; kanat 0 düz açık - 1 arkada kapalı."""
        r = self.r
        self.ic.location = (0, 0, r * boy * (1 - .35 * ez) + z)
        self.ic.scale, self.ic.rotation_euler = (1 + .25 * ez, 1 + .25 * ez, 1 - .5 * ez), (one, egik, don)
        self.yuz.ayarla(**{**dict(acik=1.0, gul=.9), **yuz})
        d0, d1 = (-.12, 0, -.10) if ds is None else ds, (.12, 0, -.10) if dg is None else dg
        self.kol.ayarla([((-.50 * r, -.14 * r, .30 * r), np.array(sol, float) * r, np.array(d0) * r, pg), ((.50 * r, -.14 * r, .30 * r), np.array(sag, float) * r, np.array(d1) * r, ps)])
        k = kanat + cirp * (.5 + .5 * math.sin(TAU * hiz * t))
        for o, s, ust in self.kanat:
            a = (1.35 * k if ust else 1.20 * k) * s
            o.rotation_euler = (0, (-.10 if ust else .06) * s * k, a)
        y, m = Yapi(), m_plastik("klb" + self.bac, self.bac, .55, isima=.06)
        for i, s in enumerate((-1, 1)):
            x, yy, zz, a = ayak[i]
            if adim is not None:
                f = adim + (0 if s > 0 else math.pi)
                yy, zz, a = yy - .30 * math.cos(f), zz + .28 * max(0, math.sin(f)), a - .5 * max(0, math.sin(f))
            F = np.array([x, yy, zz]) * r + [0, 0, max(0, z) * (0 if z < .6 * r else 1)]
            K = np.array([.24 * r * s, 0, r * boy * (1 - .35 * ez) + z - .95 * r])
            e = np.linalg.norm(F - K)
            dz = (K + F) / 2 + np.array([.16 * s, -.35, 0]) * r * max(0, 1.15 - e / r)
            y.boru(_ara(np.stack([K, dz, F]), 5), .085 * r, m, n=11)
            ayak_ciz(y, r * 1.05, M=tas(*F) @ rot("X", a))
        self.bacak.koy(y, 60)


# ---------------------------------------------------------------- tırtıl
class Tirtil:
    """Tombul tırtıl: yol verilen noktalardan geçer (son nokta baş), baş -Y'ye bakar."""

    def __init__(self, r=.12, renk="#7ED03C", renk2="#F7E04A", kollu=True):
        self.r, self.renk, self.renk2 = r, renk, renk2
        self.kok, self.kafa, self.gov = kok("tirtil"), kok("kafa"), None
        self.kafa.parent = self.kok
        self.gov = _Yenilenen("govde", self.kok)
        y, m = Yapi(), m_plastik("trt" + renk, renk, .5, isima=.10)
        y.kure((1.18 * r, 1.08 * r, 1.12 * r), m, nu=24, nv=40)
        for s in (1, -1):
            y.boru(_ara(np.array([[.42 * s, 0, .95], [.55 * s, -.04, 1.40], [.80 * s, -.08, 1.62]]) * r, 6), .060 * r, m, n=9)
            y.kure(.15 * r, m_plastik("trt_top", "#FF7A3C", .4, isima=.14), c=(.82 * r * s, -.08 * r, 1.64 * r), nu=9, nv=14)
        y.nesne("bas", 60).parent = self.kafa
        self.yuz = Yuz(self.kafa, (0, -1.0 * r, .10 * r), .30 * r, kapak="#9ADE5C", iris="#5A3014", kas="#3E6B14", yanak="#FF9A8A", agiz_x=.26, aralik=1.18)
        self.kol = Kollar(self.kok, .115 * r, renk, k=1.0) if kollu else None

    def ayarla(self, t, yol, kafa_ek=(0, 0, 0), egik=0.0, one=0.0, don=0.0, sis=1.0, bacakli=True, eller=None, nefes=.03, **yuz):
        r, P = self.r, np.array(yol, float)
        y, m, m2 = Yapi(), m_plastik("trt" + self.renk, self.renk, .5, isima=.10), m_plastik("trt" + self.renk2, self.renk2, .5, isima=.12)
        n = len(P)
        for i, p in enumerate(P[:-1]):
            b = r * (.80 + .20 * math.sin(math.pi * (i + .8) / n)) * (sis if np.ndim(sis) == 0 else sis[i]) * (1 + nefes * math.sin(TAU * 1.5 * t + i))
            y.kure((b, b * 1.02, b), m if i % 2 else m2, c=tuple(p), nu=18, nv=30)
            for s in (1, -1):
                y.kure(.16 * r, m_plastik("trt_top", "#FF7A3C", .4, isima=.14), c=(p[0] + .30 * r * s, p[1] - .55 * b, p[2] + .80 * b), nu=7, nv=10)
                if bacakli:
                    y.boru(np.array([[p[0] + .32 * r * s, p[1] - .35 * r, p[2] - .75 * b], [p[0] + .36 * r * s, p[1] - .42 * r, p[2] - 1.20 * b]]), [.16 * r, .11 * r], m_plastik("trt_ayak", "#FF7A3C", .5, isima=.08), n=9)
        self.gov.koy(y, 60)
        self.kafa.location, self.kafa.rotation_euler = tuple(P[-1] + np.array(kafa_ek)), (one, egik, don)
        self.yuz.ayarla(**{**dict(acik=1.0, gul=.9), **yuz})
        if self.kol:
            e = eller or (((-1.0, -.5, -.4), "acik"), ((1.0, -.5, -.4), "acik"))
            q = P[-2]
            self.kol.ayarla([((q[0] - .70 * r, q[1] - .30 * r, q[2] + .15 * r), q + np.array(e[0][0]) * r, (-.05 * r, 0, -.12 * r), e[0][1]), ((q[0] + .70 * r, q[1] - .30 * r, q[2] + .15 * r), q + np.array(e[1][0]) * r, (.05 * r, 0, -.12 * r), e[1][1])])


# ---------------------------------------------------------------- yumurta
def _yum(z):
    return .74 * np.sqrt(np.clip(1 - z ** 2, 0, 1)) * (1 - .16 * z)


def yumurta_mesh(r=.12, parca="tam", renk="#FFF0B0"):
    """Dikine oluklu kelebek yumurtası; parca: tam, alt, ust (kırık kenarlı)."""
    y, n = Yapi(), 72
    f = np.linspace(0, TAU, n, endpoint=False)
    kes = .30 + .10 * np.abs(((f / TAU * 9) % 1) * 2 - 1)
    u = np.linspace(0, 1, 26)[:, None]
    a0, a1 = -math.pi / 2, math.pi / 2
    k = np.arcsin(kes)[None]
    A = a0 + (a1 - a0) * u if parca == "tam" else (a0 + (k - a0) * u if parca == "alt" else k + (a1 - k) * u)
    A = np.broadcast_to(A, (26, n))
    Z = np.sin(A)
    R = _yum(Z) * (1 + .030 * np.cos(14 * f)[None])
    y.izgara(np.stack([R * np.cos(f), R * np.sin(f), Z], -1) * r, m_plastik("yum" + renk, renk, .45, isima=.14))
    if parca != "tam":                                            # içi
        y.izgara(np.stack([R * .95 * np.cos(f), R * .95 * np.sin(f), Z * .97], -1) * r, m_plastik("yum_ic", "#FFFBE6", .6, isima=.18))
    return y.mesh("yumurta", 60)


class YumurtaK:
    """Yüzlü yumurta; ortası orijinde."""

    def __init__(self, r=.12, renk="#FFF0B0", kirik=False):
        self.kok, self.r = kok("yumurta"), r
        self.alt = nes("alt", yumurta_mesh(r, "alt" if kirik else "tam", renk))
        self.alt.parent = self.kok
        self.ust = None
        if kirik:
            self.ust = nes("ust", yumurta_mesh(r, "ust", renk))
            self.ust.parent = self.kok
        self.yuz = Yuz(self.kok, (0, -.735 * r, -.12 * r), .165 * r, kapak=renk, iris="#5A3014", kas="#B08A3A", yanak="#FF9A8A", agiz_x=.30)

    def ayarla(self, t, **yuz):
        self.yuz.ayarla(**{**dict(acik=1.0, gul=.9), **yuz})


# ---------------------------------------------------------------- tat alıcıları ve dil
class AliciK:
    """Tat alıcısı: tombul sap, tepesinde çanak, önünde yüz. Dibi orijinde, boyu ~3.4 r. parla 0-1: çanağın içi yanar."""

    def __init__(self, r=.12, renk="#B06AF0", canak="#FFD23C"):
        self.kok, self.ic, self.r = kok("alici"), kok("ic"), r
        self.ic.parent = self.kok
        y, m, k = Yapi(), m_plastik("alc" + renk, renk, .45, isima=.10), m_plastik("alc" + canak, canak, .4, isima=.14)
        y.donel([(0, 1.0 * r, 1.0 * r), (.35 * r, .82 * r, .82 * r), (1.0 * r, .74 * r, .74 * r), (1.7 * r, .70 * r, .70 * r), (2.2 * r, .50 * r, .50 * r), (2.45 * r, .30 * r, .30 * r)], m, n=36)
        y.donel([(2.40 * r, .28 * r, .28 * r), (2.62 * r, .60 * r, .60 * r), (3.00 * r, .86 * r, .86 * r), (3.10 * r, .88 * r, .88 * r), (3.08 * r, .76 * r, .76 * r), (2.80 * r, .56 * r, .56 * r), (2.74 * r, .001, .001)], k, n=40)
        y.nesne("alici", 60).parent = self.ic
        y = Yapi()
        y.kure((.60 * r, .60 * r, .20 * r), malzeme("alc_isik", srgb("#FFF6B0"), .4, isima=1.0), c=(0, 0, 2.86 * r), nu=10, nv=22)
        self.isik = y.nesne("isik", 60)
        self.isik.parent = self.ic
        self.yuz = Yuz(self.ic, (0, -.72 * r, 1.42 * r), .21 * r, kapak=renk, iris="#3A2A6E", kas="#3A1A6E", yanak="#FF9AD0", agiz_x=.30)
        self.kol = Kollar(self.ic, .10 * r, renk, k=1.0)

    def ayarla(self, t, parla=0.0, sag=(1.35, -.4, 1.6), sol=(-1.35, -.4, 1.6), egik=0.0, ez=0.0, ps="acik", pg="acik", **yuz):
        r = self.r
        self.ic.scale, self.ic.rotation_euler = (1 + .3 * ez, 1 + .3 * ez, 1 - .6 * ez), (0, egik, 0)
        self.isik.scale = (max(1e-4, parla),) * 3
        self.yuz.ayarla(**{**dict(acik=1.0, gul=.9), **yuz})
        self.kol.ayarla([((-.66 * r, -.12 * r, 1.05 * r), np.array(sol) * r, (-.1 * r, 0, -.15 * r), pg), ((.66 * r, -.12 * r, 1.05 * r), np.array(sag) * r, (.1 * r, 0, -.15 * r), ps)])


def dil_mesh(b=.5):
    """Ağızdan sarkan dev dil: kökü (0,0,0) arkada, ucu öne aşağı; pütürlü."""
    y = Yapi()
    s, u = np.meshgrid(np.linspace(0, 1, 60), np.linspace(-1, 1, 44), indexing="ij")
    w = .62 * np.sqrt(np.clip(1 - np.clip((s - .62) / .38, 0, 1) ** 2, 0, 1)) + 1e-3
    yol = _ara(np.array([[0, .30, .02], [0, -.10, .10], [0, -.50, .02], [0, -.78, -.42], [0, -.86, -.95]]), 15)
    i = s * (len(yol) - 1)
    a = np.floor(i).astype(int).clip(0, len(yol) - 2)
    f = (i - a)[..., None]
    C = yol[a] * (1 - f) + yol[a + 1] * f
    T = yol[np.minimum(a + 1, len(yol) - 1)] - yol[a]
    T = T / np.linalg.norm(T, axis=-1, keepdims=True)
    N = np.stack([0 * T[..., 0], T[..., 2], -T[..., 1]], -1)
    kal = .11 * np.sqrt(np.clip(1 - u ** 2, 0, 1)) * (1 - .3 * s) - .055 * np.exp(-(u / .10) ** 2) * (1 - .4 * s)
    put = .010 * np.maximum(0, np.sin(26 * u + 13 * np.round(s * 30 % 2)) * np.sin(60 * s)) * (np.abs(u) < .9)
    m = malzeme("dil", srgb("#FF6A8A"), .32, kat=.5, isima=.10)
    P = C + N * (kal + put)[..., None]
    P[..., 0] += u * w
    y.izgara(P * b, m)
    Q = C - N * (.05 * np.sqrt(np.clip(1 - u ** 2, 0, 1)))[..., None]
    Q[..., 0] += u * w
    y.izgara(Q * b, m)
    return y.mesh("dil", 60)


def agiz_mesh(b=.5):
    """Dilin çıktığı kocaman gülen ağız: dudak halkası, koyu iç, üst dişler; ortası orijinde, -Y'ye bakar."""
    y = Yapi()
    a = np.linspace(0, TAU, 70, endpoint=False)
    X, Z = 1.0 * np.cos(a), .52 * np.sin(a) - .16 * np.cos(2 * a) * (np.sin(a) > 0) - .02
    D = np.stack([X, 0 * X, Z], -1) * b
    y.boru(np.vstack([D, D[:1]]), .115 * b, m_plastik("dudak", "#E8384E", .35, isima=.10), n=16)
    s = np.linspace(0, 1, 5)[:, None, None]
    P = D[None] * s + np.array([0, .10 * b, 0])
    y.izgara(P, m_plastik("agiz_ic", "#5A0E1E", .8, isima=.04))
    for i in range(-3, 4):
        x = .22 * i
        z = np.interp(abs(x), [0, .5, .8], [.52, .42, .20]) - .02
        y.kutu(((x - .105) * b, -.02 * b, (z - .30) * b), ((x + .105) * b, .07 * b, (z + .06) * b), m_plastik("dis", "#FFFFFF", .3, isima=.16), .03 * b)
    return y.mesh("agiz", 60)


# ---------------------------------------------------------------- bitkiler
def papatya_mesh(R=.5, ta="#FFFFFF", gobek="#FFC21E", n=16):
    """Dev papatya: göbeği orijinde, yüzü +Z; göbek R*.36, taç yaprakları R'ye uzanır."""
    y, m = Yapi(), m_plastik("pap" + ta, ta, .6, isima=.14)
    for k, (N, h, L) in enumerate(((n, 0, 1.0), (n, .02, .86))):
        for i in range(N):
            b = TAU * (i + .5 * k) / N
            s, u = np.meshgrid(np.linspace(0, 1, 12), np.linspace(-1, 1, 7), indexing="ij")
            q = R * (.24 + (L - .24) * s)
            w = .125 * R * np.sin(math.pi * np.clip(.16 + .78 * s, 0, 1)) ** .5 * u
            z = R * (h + .10 * np.sin(math.pi * s) - .06 * s + .03 * u ** 2)
            y.izgara(np.stack([q * math.cos(b) - w * math.sin(b), q * math.sin(b) + w * math.cos(b), z], -1), m)
    y.kure((.36 * R, .36 * R, .17 * R), m_plastik("pap_g" + gobek, gobek, .7, isima=.12), c=(0, 0, .03 * R), nu=14, nv=36)
    g, k = m_plastik("pap_g2" + gobek, "#F59A12", .7, isima=.12), 90
    for i in range(k):
        q, a = .33 * R * math.sqrt((i + .5) / k), i * 2.399963
        y.kure(.022 * R, g, c=(q * math.cos(a), q * math.sin(a), .03 * R + .17 * R * math.sqrt(max(0, 1 - (q / (.36 * R)) ** 2))), nu=5, nv=8)
    return y.mesh("papatya", 60)


def yaprak_ciz(y, L=1.0, w=.32, isirik=(), renk="#5FBF3C", M=None, nu=90, nv=15):
    """Geniş yaprak: dibi orijinde, +X'e uzanır, yüzü +Z. isirik: [(u, yan ±1, yarıçap)] kenardan alınan lokmalar."""
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(-1, 1, nv), indexing="ij")
    W = w * np.sin(math.pi * np.clip(u, 0, 1) ** .75) ** .8
    E = np.where(v > 0, 1.0, -1.0)
    G = W.copy()
    for a, s, rr in isirik:
        d = np.clip(rr ** 2 - ((u - a) * L) ** 2, 0, None) ** .5
        G = np.where(E == s, np.maximum(.012, np.minimum(G, np.maximum(.012, W - 1.15 * d))), G)
    X, Y = u * L, v * G
    Z = .10 * L * np.sin(math.pi * u) - .22 * np.abs(Y) ** 1.5 + .012 * np.cos(34 * u) * np.abs(v)
    m = malzeme("yaprak" + renk, srgb(renk), .5, isima=.08, leke=.08, leke_olcek=6)
    y.izgara(np.stack([X, Y, Z], -1), m, M=M)
    d = m_plastik("yap_damar", "#CDEB8A", .5, isima=.10)
    q = np.linspace(0, .98, 20)
    y.boru(np.stack([q * L, 0 * q, .10 * L * np.sin(math.pi * q) + .006], -1), _dag([.014, .010, .003], 20), d, n=7, M=M)
    for k in np.linspace(.14, .80, 7):
        for s in (1, -1):
            e = np.linspace(0, 1, 6)
            uu = k + .12 * e
            wmax = np.interp(uu, u[:, 0], G[:, -1 if s > 0 else 0]) * .86
            yy = s * wmax * e
            y.boru(np.stack([uu * L, yy, .10 * L * np.sin(math.pi * uu) - .22 * np.abs(yy) ** 1.5 + .006], -1), .0045, d, n=5, M=M)
    return y


def saksi(y, R=.18, h=.26, renk="#D8683A"):
    m = m_plastik("saksi" + renk, renk, .7, isima=.05)
    y.donel([(0, .72 * R, .72 * R), (h * .80, R * .96, R * .96), (h * .80, R * 1.10, R * 1.10), (h, R * 1.12, R * 1.12), (h, R * .96, R * .96), (h * .90, R * .94, R * .94), (h * .90, .001, .001)], m, n=36)
    y.donel([(h * .905, R * .93, R * .93), (h * .94, .001, .001)], m_plastik("toprak_s", "#5A3A22", .95), n=30)
    return y


def kaktus(R=.17):
    y = saksi(Yapi(), R)
    m, d = m_plastik("kaktus", "#4FA85A", .6, isima=.06), m_plastik("kaktus_d", "#FFF6D8", .5, isima=.2)
    y.boru(np.array([[0, 0, .20], [0, 0, .50], [0, 0, .78]]), [.115, .13, .10], m, n=26)
    y.kure(.10, m, c=(0, 0, .78), nu=12, nv=22)
    for s, z in ((1, .44), (-1, .54)):
        y.boru(_ara(np.array([[.08 * s, 0, z], [.22 * s, 0, z + .02], [.24 * s, 0, z + .18]]), 6), .055, m, n=16)
        y.kure(.055, m, c=(.24 * s, 0, z + .18), nu=9, nv=14)
    for i in range(46):
        a, z = i * 2.4, .30 + .50 * (i / 46)
        y.boru(np.array([[.115 * math.cos(a), .115 * math.sin(a), z], [.165 * math.cos(a), .165 * math.sin(a), z + .02]]), [.006, .001], d, n=5)
    y.kure((.05, .05, .03), m_plastik("kaktus_c", "#FF5C9A", .5, isima=.14), c=(0, 0, .885), nu=8, nv=12)
    return y.nesne("kaktus", 60)


def dikenli(R=.17):
    """Mor topuzlu devedikeni."""
    y = saksi(Yapi(), R, renk="#4A8AC8")
    g, p = m_plastik("dvd_sap", "#6A8A4A", .7, isima=.05), m_plastik("dvd_mor", "#B04AD0", .6, isima=.12)
    for x, h, e in ((0, .62, 0), (.12, .44, .35), (-.13, .48, -.4)):
        u = np.array([x + .25 * math.sin(e), 0, .22 + h * .9])
        y.boru(np.array([[x * .3, 0, .22], (np.array([x * .3, 0, .22]) + u) / 2 + [.02, 0, 0], u]), .018, g, n=9)
        y.kure(.062, g, c=tuple(u), nu=10, nv=16)
        for i in range(26):
            a, b = i * 2.4, .1 + 1.1 * (i / 26)
            d = np.array([math.sin(b) * math.cos(a), math.sin(b) * math.sin(a), math.cos(b)])
            y.boru(np.stack([u + d * .05, u + d * .13]), [.011, .003], p, n=5)
        for i in range(10):
            a = i * 2.4
            d = np.array([math.cos(a), math.sin(a), -.2])
            y.boru(np.stack([u + d * .05, u + d * .10]), [.008, .001], g, n=5)
    return y.nesne("devedikeni", 60)


def yaprakli(R=.17, renk="#5FBF3C"):
    """Bol yapraklı doğru bitki."""
    y = saksi(Yapi(), R, renk="#F2B632")
    for i, (a, e, L) in enumerate([(j * 2.4, .35 + .85 * (j / 11), .52 - .012 * j) for j in range(12)]):
        yaprak_ciz(y, L, .125, renk=renk, M=tas(0, 0, .24) @ rot("Z", a) @ rot("Y", -e - .12), nu=26, nv=9)
    return y.nesne("yaprakli", 60)


def hamburger(b=.16):
    y, e = Yapi(), m_plastik("ekmek_b", "#E8A04A", .5, isima=.08)
    y.donel([(0, .001, .001), (.0, .86 * b, .86 * b), (.10 * b, .98 * b, .98 * b), (.34 * b, 1.0 * b, 1.0 * b), (.38 * b, .001, .001)], e, n=40)
    for i in range(14):
        a = TAU * i / 14
        y.kure((.26 * b, .20 * b, .05 * b), m_plastik("marul", "#7ED03C", .6, isima=.1), c=(.86 * b * math.cos(a), .86 * b * math.sin(a), .43 * b), nu=7, nv=12)
    y.donel([(.42 * b, .001, .001), (.42 * b, .98 * b, .98 * b), (.68 * b, .98 * b, .98 * b), (.70 * b, .001, .001)], m_plastik("kofte", "#6A3A1E", .8, isima=.04), n=40)
    y.kutu((-.88 * b, -.88 * b, .69 * b), (.88 * b, .88 * b, .75 * b), m_plastik("peynir_b", "#FFC21E", .4, isima=.14), .01)
    a = np.linspace(0, math.pi / 2, 12)
    y.donel([(.76 * b, .001, .001)] + [(.76 * b + .72 * b * math.sin(q), 1.03 * b * math.cos(q) + 1e-4, 1.03 * b * math.cos(q) + 1e-4) for q in a], e, n=44)
    for i in range(26):
        q, f = .15 + .85 * math.sqrt(i / 26), i * 2.4
        y.kure((.045 * b, .03 * b, .02 * b), m_plastik("susam", "#FFF3D0", .5, isima=.12), c=(1.03 * b * math.sin(q) * math.cos(f), 1.03 * b * math.sin(q) * math.sin(f), .76 * b + .73 * b * math.cos(q)), nu=5, nv=8)
    return y.nesne("hamburger", 60)


def sepet(w=.30):
    """Hasır sepet; ağzı z=0'da, kulpu yukarıda, kulpun tepesi z=.95w."""
    y, m, k = Yapi(), malzeme("hasir", srgb("#C98A46"), .85, kabart=(40, .9), isima=.05), malzeme("hasir2", srgb("#A86A30"), .85, kabart=(40, .9), isima=.05)
    for i in range(7):
        halka(y, (.34 + .022 * i) * w, (.28 + .018 * i) * w, (-.42 + .07 * i) * w, .042 * w, m if i % 2 else k, n=48, m=9)
    y.donel([(-.44 * w, .001, .001), (-.44 * w, .33 * w, .27 * w), (-.40 * w, .33 * w, .27 * w)], k, n=36)
    a = np.linspace(0, math.pi, 24)
    y.boru(np.stack([.47 * w * np.cos(a), 0 * a, .95 * w * np.sin(a)], -1), .032 * w, k, n=10)
    return y.nesne("sepet", 60)
