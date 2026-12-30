"""Yeraltı şehri takımı: kesiti görünen kat kat şehir, peribacaları, balonlar, taş kapı, mağara odası, köylüler, askerler, dört ayaklılar (koyun, keçi, inek, eşek), 1963 evi."""
import math

import bpy
import numpy as np

from antik import m_kirec
from canli import Govde, goz, m_deri_renkli
from ev import Kisi, yuzlu
from kutuphane import _yalniz_kamera, kumas, m_isik
from karakter import Kollar, Yuz
from okyanus import kok
from ortak import hale, m_plastik, yazi3
from varlik import _ara, _dag, halka
from yapi import TAU, Yapi, _dugum, _mat, ekle, malzeme, rot, srgb, tas

TUF = ("#E8CB98", "#DDB27C", "#EAD2A6", "#D2A06A", "#E3BD86")


# ---------------------------------------------------------------- gürültü
_G = np.random.default_rng(77).uniform(-1, 1, (64, 64))


def gur2(x, z):
    """Yumuşak iki boyutlu gürültü (-1..1)."""
    xi, zi = np.floor(x).astype(int), np.floor(z).astype(int)
    fx, fz = x - xi, z - zi
    fx, fz = fx * fx * (3 - 2 * fx), fz * fz * (3 - 2 * fz)
    a = lambda i, k: _G[(xi + i) % 64, (zi + k) % 64]
    return (a(0, 0) * (1 - fx) + a(1, 0) * fx) * (1 - fz) + (a(0, 1) * (1 - fx) + a(1, 1) * fx) * fz


def _ss(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def m_kesit():
    """Rengi "renk", ışıması "kor" özniteliğinden gelen taş."""
    def kur(nt, b, tc):
        a = _dugum(nt, "ShaderNodeAttribute", attribute_name="renk")
        nt.links.new(a.outputs["Color"], b.inputs["Base Color"])
        k = _dugum(nt, "ShaderNodeAttribute", attribute_name="kor")
        nt.links.new(k.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = 1.0
    return malzeme("kesit_tas", puruz=.92, kur=kur)


class Oda:
    """x: ortası, z: tabanı, w, h: eni boyu, isik: lambasının gücü, sira: ne zaman yanacağı."""

    def __init__(self, x, z, w, h=.40, isik=1.0, sira=0.0, lx=None):
        self.x, self.z, self.w, self.h, self.isik, self.sira = x, z, w, h, isik, sira
        self.lx = x if lx is None else lx


class Kesit:
    """Toprağın kesilmiş yüzü: odalar arkaya oyulmuş. yollar: [((x, z), (x, z), yarıçap)] tünel, merdiven ve bacalar."""

    def __init__(self, odalar, yollar=(), x=(-2.2, 2.2), z=(-5.6, 0.0), adim=.020, derin=.52, tohum=1, ek=None, ust=True, arka=12.0):
        self.odalar, self.derin = odalar, derin
        nx, nz = int((x[1] - x[0]) / adim) + 1, int((z[1] - z[0]) / adim) + 1
        X, Z = np.meshgrid(np.linspace(*x, nx), np.linspace(*z, nz), indexing="ij")
        D = np.full(X.shape, 9.0)
        for o in odalar:
            r = min(.17, .42 * o.h)
            qx, qz = np.abs(X - o.x) - (o.w / 2 - r), np.abs(Z - o.z - o.h / 2) - (o.h / 2 - r)
            ust_ = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qz, 0) ** 2) + np.minimum(np.maximum(qx, qz), 0) - r
            k = .05
            qx, qz = np.abs(X - o.x) - (o.w / 2 - k), np.abs(Z - o.z - o.h / 2) - (o.h / 2 - k)
            alt_ = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qz, 0) ** 2) + np.minimum(np.maximum(qx, qz), 0) - k
            D = np.minimum(D, np.where(Z > o.z + o.h / 2, ust_, alt_))
        for a, b, r in yollar:
            a, b = np.array(a, float), np.array(b, float)
            u = b - a
            t = np.clip(((X - a[0]) * u[0] + (Z - a[1]) * u[1]) / (u @ u + 1e-9), 0, 1)
            D = np.minimum(D, np.hypot(X - a[0] - u[0] * t, Z - a[1] - u[1] * t) - r)
        if ek is not None:
            D = ek(X, Z, D)
        D = D + .010 * gur2(X * 9 + 3, Z * 9) + .005 * gur2(X * 23, Z * 23 + 7)
        S = _ss(-D, -.006, .050)
        Y = derin * S + .012 * gur2(X * 5, Z * 5) * (1 - S) + .02 * gur2(X * 7, Z * 7 + 20) * S
        P = np.stack([X, Y, Z], -1)
        # renk: yatay katmanlar, içerisi daha koyu
        kat = Z * 2.3 + .30 * gur2(X * .8, Z * .8) + 40 + tohum
        i, f = np.floor(kat).astype(int) % len(TUF), kat - np.floor(kat)
        T = np.array([srgb(c)[:3] for c in TUF])
        f = _ss(f, .72, 1.0)[..., None]
        C = T[i] * (1 - f) + T[(i + 1) % len(TUF)] * f
        C = C * (1 + .10 * gur2(X * 14, Z * 14))[..., None]
        kenar = np.exp(-(D / .030) ** 2)[..., None]               # oyma kenarları açık
        C = C * (1 + .22 * kenar) * (1 - .42 * S[..., None])
        C = np.clip(C, 0, 1)
        self.S, self.X, self.Z = S, X, Z
        self.W = []
        for o in odalar:                                          # her odanın ışık payı
            d = np.hypot((X - o.lx) / (.36 + .30 * o.w), (Z - o.z - .60 * o.h) / .30)
            ic = _ss(-(np.maximum(np.abs(X - o.x) - o.w / 2 - .05, np.abs(Z - o.z - o.h / 2) - o.h / 2 - .05)), -.03, .03)
            self.W.append((np.exp(-d ** 2) * 1.0 + .22) * ic * S)
        y = Yapi()
        y.izgara(P, m_kesit())
        self.me = y.mesh("kesit", 0)
        self.me.shade_smooth()
        self.o = ekle(bpy.data.objects.new("kesit", self.me))
        n = X.size
        self.me.attributes.new("renk", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.concatenate([C.reshape(-1, 3), np.ones((n, 1))], 1).astype(np.float32).ravel())
        self.kor = self.me.attributes.new("kor", "FLOAT_COLOR", "POINT").data
        self.k0 = (C * np.array([1.0, .60, .24])).reshape(-1, 3)
        self.lamba = []
        for o in odalar:
            if o.isik:
                q = Yapi()
                q.kure((.017, .017, .024), m_isik("kandil", "#FFD27A", 5), nu=7, nv=12)
                a = q.nesne("kandil", 60)
                a.location = (o.lx, .30, o.z + .66 * o.h)
                b = hale(.20 + .08 * o.w, "#FFB64A", .55, 2.0)
                b.location = (o.lx, .20, o.z + .66 * o.h)
                self.lamba.append((o, a, b))
        self.isikla(1.0)
        if ust:                                                   # toprağın üstü
            U, V = np.meshgrid(np.linspace(-7, 7, 90), np.linspace(0, 1, 60) ** 1.6 * arka, indexing="ij")
            H = .05 * gur2(U * 1.3, V * 1.3 + 9) * _ss(V, .05, .8) + .16 * gur2(U * .35, V * .35) * _ss(V, 1.5, 5)
            q = Yapi()
            q.izgara(np.stack([U, V - .004, H + z[1] - .002], -1), m_kirec("#E6CF9E", .5))
            q.nesne("ust", 0).data.shade_smooth()

    def isikla(self, g):
        """g: tek sayı ya da odaya göre işlev g(oda) → 0-1."""
        G = [(g(o) if callable(g) else g) * o.isik for o in self.odalar]
        w = sum(k * W for k, W in zip(G, self.W)) if G else 0 * self.X
        E = self.k0 * (1.15 * np.minimum(w, 1.25)).reshape(-1, 1)
        self.kor.foreach_set("color", np.concatenate([E, np.ones((len(E), 1))], 1).astype(np.float32).ravel())
        self.me.update()
        for (o, a, b) in self.lamba:
            k = max(1e-4, (g(o) if callable(g) else g))
            a.scale = b.scale = (k,) * 3


def sehir_plani(kat=10, x=(-1.55, 1.55), z0=-.30, ara=.52, tohum=4, h=.38, bos=None):
    """Rastgele ama bağlantılı kat planı → (odalar, yollar). bos: (x0, x1) dikey olarak boş bırakılacak şerit (baca)."""
    r, O, Y = np.random.default_rng(tohum), [], []
    onceki = None
    for k in range(kat):
        z = z0 - h - ara * k
        parca = [(x[0], x[1])] if bos is None else [(x[0], bos[0]), (bos[1], x[1])]
        kat_o = []
        for a, b in parca:
            c = a
            while b - c > .42:
                w = min(b - c, r.uniform(.52, 1.05))
                if b - c - w < .42:
                    w = b - c
                kat_o.append(Oda((c + c + w) / 2, z, w - .13, h * r.uniform(.86, 1.0), 1.0, k + r.uniform(0, .8), c + w / 2 + r.uniform(-.16, .16) * w))
                c += w
        for p, q in zip(kat_o, kat_o[1:]):                        # yan odalar arası geçit
            if bos is None or not (p.x < bos[0] and q.x > bos[1]) or k % 3 == 1:
                Y.append(((p.x, z + .11), (q.x, z + .11), .085))
        if onceki:                                                # üst kattan merdiven
            p, q = onceki[int(r.integers(len(onceki)))], None
            q = min(kat_o, key=lambda o: abs(abs(o.x - p.x) - .45))
            if bos is None or (p.x - bos[0]) * (q.x - bos[0]) > 0:
                Y.append(((p.x, p.z + .08), (q.x, q.z + q.h * .7), .075))
        O += kat_o
        onceki = kat_o
    return O, Y


# ---------------------------------------------------------------- yüzey
def peribacasi(h=1.0, tohum=1, kapak=True, renk="#EBD3A8", pencere=2):
    """Ayağı z=0; -Y'ye bakan küçük kapı ve pencereler."""
    r, y = np.random.default_rng(tohum), Yapi()
    a, u = np.linspace(0, TAU, 41)[:-1], np.linspace(0, 1, 26)
    pr = np.interp(u, [0, .10, .35, .62, .80, .90, 1], [.44, .36, .27, .20, .13, .11, .02 if not kapak else .10]) * h
    A, U = np.meshgrid(a, u, indexing="ij")
    R = pr[None, :] * (1 + .10 * np.sin(3 * A + 5 * U + tohum) + .07 * gur2(A * 1.9 + tohum * 3, U * 7) + .035 * np.sin(9 * A + tohum))
    P = np.stack([R * np.cos(A), R * np.sin(A), U * h * (.86 if kapak else 1)], -1).transpose(1, 0, 2)
    y.izgara(P, m_kirec(renk, .5), kv=True, kapak=True)
    if kapak:                                                     # koyu bazalt şapka
        q = np.linspace(0, 1, 9)
        kr = np.interp(q, [0, .10, .30, .75, 1], [.09, .185, .165, .085, .008]) * h
        A2, Q = np.meshgrid(a, q, indexing="ij")
        R2 = kr[None, :] * (1 + .08 * np.sin(2 * A2 + tohum) + .06 * gur2(A2 * 2 + 5, Q * 3 + tohum))
        ex, ey = r.uniform(-.02, .02, 2) * h
        y.izgara(np.stack([ex + R2 * np.cos(A2), ey + R2 * np.sin(A2), h * (.82 + .24 * Q) + .02 * h * np.cos(A2 + tohum)], -1).transpose(1, 0, 2), m_kirec("#8A6A52", .6), kv=True, kapak=True)
    d = malzeme("peri_kapi", srgb("#4A2C18"), .9)
    s = malzeme("peri_isik", srgb("#FFC45A"), .5, isima=.75)
    for i in range(pencere):
        z = (.10 if i == 0 else .30 + .17 * i) * h
        x = (0 if i == 0 else r.uniform(-.07, .07)) * h
        w, b = ((.055, .15) if i == 0 else (.030, .055))
        rr = float(np.interp(z / h, u * (.86 if kapak else 1), pr))
        t = np.linspace(0, math.pi, 9)
        H = np.vstack([[(-w, 0), (w, 0)], np.stack([w * np.cos(t), b * .62 + w * np.sin(t)], -1) / 1.0])
        V = np.array([[x + p[0] * h / h * h, -math.sqrt(max(1e-6, rr * rr - (x + p[0] * h) ** 2)) * 1.10 - .008 * h, z - (.07 if i == 0 else 0) * h + p[1] * h] for p in H])
        y.ucgen(V, [(0, j, j + 1) for j in range(1, len(V) - 1)] + [(0, j + 1, j) for j in range(1, len(V) - 1)], d if i == 0 else s)
    return y.mesh("peribacasi", 60)


def balon(renkler=("#E8283C", "#FFC93C", "#FFFFFF"), r=.5, dilim=12):
    """Sıcak hava balonu; ortası orijinde."""
    y = Yapi()
    u = np.linspace(0, 1, 18)
    th = u * math.pi * .86
    R, Z = r * np.sin(th) * (1 + .02 * np.cos(3 * th)), r * np.cos(th) * 1.06 - .10 * r * u ** 4
    for i in range(dilim):
        a = np.linspace(TAU * i / dilim, TAU * (i + 1) / dilim, 5)
        s = 1 + .030 * np.sin(np.linspace(0, math.pi, 5))
        P = np.stack([np.stack([R * k * math.cos(b), R * k * math.sin(b), Z], -1) for b, k in zip(a, s)])
        c = renkler[i % len(renkler)]
        y.izgara(P[::-1], m_plastik("balon" + c, c, .5, isima=.10))
    zb = Z[-1]
    sp = malzeme("balon_sepet", srgb("#8A5A32"), .8)
    y.kutu((-.105 * r / .5, -.105 * r / .5, zb - .52 * r), (.105 * r / .5, .105 * r / .5, zb - .30 * r), sp, .012)
    for sx in (1, -1):
        for sy in (1, -1):
            y.boru(np.array([[.09 * sx * r / .5, .09 * sy * r / .5, zb - .32 * r], [.10 * sx * r / .5, .10 * sy * r / .5, zb - .1 * r], [R[-1] * .72 * sx, R[-1] * .72 * sy, zb]]), .006 * r / .5, sp, n=6)
    y.kure((.035 * r / .5, .035 * r / .5, .07 * r / .5), m_isik("balon_alev", "#FFB23A", 4), c=(0, 0, zb - .12 * r), nu=7, nv=12)
    return y.mesh("balon", 50)


def ot_kumesi(n=60, x=(-3, 3), y=(.05, 3), tohum=2, renk=("#8FA34A", "#B5B45A")):
    r, q = np.random.default_rng(tohum), Yapi()
    for i in range(n):
        c = np.array([r.uniform(*x), r.uniform(*y), 0])
        for _ in range(6):
            a, L = r.uniform(0, TAU), r.uniform(.04, .09)
            q.boru(np.stack([c, c + [.25 * L * math.cos(a), .25 * L * math.sin(a), .6 * L], c + [.7 * L * math.cos(a), .7 * L * math.sin(a), L]]), [.007, .005, .001], m_plastik("ot" + renk[i % 2], renk[i % 2], .8), n=5)
    return q.nesne("ot", 50)


# ---------------------------------------------------------------- taş kapı ve oda
def tas_kapi(r=.62, kal=.20, delik=.105, renk="#D8B27C"):
    """Değirmen taşı gibi yuvarlak kapı; ekseni Y, ortası orijinde, ortasında gözetleme deliği."""
    y = Yapi()
    n = 72
    a = np.linspace(0, TAU, n + 1)[:-1]
    K = [(-kal / 2, delik), (-kal / 2, r * .55), (-kal / 2, r * .93), (-kal * .34, r * .995), (kal * .34, r * .995), (kal / 2, r * .93), (kal / 2, r * .55), (kal / 2, delik), (0, delik * .92), (-kal / 2, delik)]
    P = []
    for d, q in K:
        s = q * (1 + (.018 * np.sin(5 * a + 1) + .020 * gur2(a * 3 + 2, 0 * a + d * 9)) * (q > r * .8)) + 0 * a
        P.append(np.stack([s * np.cos(a), d + .012 * gur2(np.cos(a) * 4 * q / r + 5, np.sin(a) * 4 * q / r + d * 11), s * np.sin(a)], -1))
    y.izgara(np.stack(P), m_kirec(renk, .7), kv=True)
    halka(y, delik * 1.12, delik * 1.12, 0, .018, m_kirec("#B98F5C", .5), n=36, m=8, M=tas(0, -kal / 2, 0) @ rot("X", math.pi / 2))
    return y.nesne("tas_kapi", 45)


class Duvar:
    """Oyma duvar: -Y'ye bakan yüz ve içine oyulmuş açıklıklar. oyuk(X, Z) → uzaklık (eksi: boşluk), derinlik; zemin ve yan duvarlarıyla."""

    def __init__(self, oyuk, x=(-2.4, 2.4), z=(0, 3.0), y0=1.2, adim=.030, renk=0, kor=None, zemin=True, on=-4.5, koyu=1.0):
        nx, nz = int((x[1] - x[0]) / adim) + 1, int((z[1] - z[0]) / adim) + 1
        X, Z = np.meshgrid(np.linspace(*x, nx), np.linspace(*z, nz), indexing="ij")
        D, L = oyuk(X, Z)
        D = D + .012 * gur2(X * 6, Z * 6)
        S = _ss(-D, -.008, .06)
        Y = y0 + L * S + (.035 * gur2(X * 2.2, Z * 2.2) + .014 * gur2(X * 8, Z * 8)) * (1 - S)
        C = np.array(srgb(TUF[renk])[:3]) * (1 + .08 * gur2(X * 3, Z * 9))[..., None] * (1 + .12 * np.exp(-(D / .05) ** 2))[..., None] * (1 - .80 * S[..., None]) * koyu
        E = 0 * C if kor is None else kor(X, Z, S, D)
        q = Yapi()
        q.izgara(np.stack([X, Y, Z], -1), m_kesit())
        me = q.mesh("duvar", 0)
        me.shade_smooth()
        self.o = ekle(bpy.data.objects.new("duvar", me))
        for ad, K in (("renk", np.clip(C, 0, 1)), ("kor", E)):
            me.attributes.new(ad, "FLOAT_COLOR", "POINT").data.foreach_set("color", np.concatenate([K.reshape(-1, 3), np.ones((X.size, 1))], 1).astype(np.float32).ravel())
        if zemin:
            q = Yapi()
            U, V = np.meshgrid(np.linspace(x[0], x[1], 40), np.linspace(on, y0 + 2.5, 50), indexing="ij")
            q.izgara(np.stack([U, V, .018 * gur2(U * 3, V * 3)], -1), m_kirec("#C99F68", .6))
            q.nesne("zemin", 0).data.shade_smooth()


def kemer(X, Z, cx, w, h, z0=0.0):
    """Üstü yuvarlak kapı boşluğu."""
    r = w / 2
    return np.where(Z > z0 + h - r, np.hypot(X - cx, Z - (z0 + h - r)) - r, np.abs(X - cx) - r)


# ---------------------------------------------------------------- insanlar
def basortu(renk="#C94F3D"):
    def ciz(y, G, B):
        k, M = kumas(renk), B
        a, u = np.meshgrid(np.linspace(-2.25, 2.25, 30), np.linspace(0, 1, 9), indexing="ij")
        P = np.stack([-.012 - (.128 + .010 * u) * np.cos(a) * (1 - .10 * u), .120 * np.sin(a) * (1 + .10 * u), 1.780 - .235 * u - .02 * np.cos(2 * a) * u], -1)
        y.izgara(P[:, ::-1], k, M=M)
        y.kure((.118, .113, .062), k, c=(-.010, 0, 1.768), nu=11, nv=26, M=M)
        y.donel([(1.535, .145, .165), (1.50, .165, .195), (1.44, .150, .190)], k, n=30, M=G)
    return ciz


def bant(renk="#B5452E"):
    def ciz(y, G, B):
        halka(y, .112, .101, 1.752, .014, kumas(renk), n=36, m=8, M=B, basik=1.4)
    return ciz


def kece(renk="#E9DFC8"):
    def ciz(y, G, B):
        M = B @ tas(.002, 0, 0) @ rot("Y", -.06)
        y.donel([(1.742, .112, .101), (1.80, .106, .096), (1.86, .080, .072), (1.885, .040, .036), (1.888, .001, .001)], kumas(renk), n=36, M=M)
        halka(y, .113, .102, 1.748, .013, kumas("#B5452E"), n=36, m=8, M=M)
    return ciz


def migfer(renk="#8D99A8"):
    """Sade demir miğfer ve omuzluk (hiçbir orduya ait değil)."""
    def ciz(y, G, B):
        m, M = malzeme("migfer" + renk, srgb(renk), .32, metal=.55, isima=.03), B @ tas(.002, 0, 0)
        y.donel([(1.730, .122, .110), (1.742, .128, .116), (1.80, .114, .103), (1.862, .074, .067), (1.895, .024, .022), (1.935, .010, .010), (1.95, .001, .001)], m, n=40, M=M)
        a, u = np.meshgrid(np.linspace(1.15, TAU - 1.15, 26), np.linspace(0, 1, 6), indexing="ij")
        y.izgara(np.stack([.122 * np.cos(a) * (1 + .12 * u), .110 * np.sin(a) * (1 + .12 * u), 1.738 - .20 * u], -1), m, M=M)
        y.kutu((.112, -.010, 1.655), (.132, .010, 1.745), m, .004, M=M)
        for s in (1, -1):
            y.kure((.075, .070, .052), m, c=(0, .205 * s, 1.430), nu=9, nv=16, M=G)
    return ciz


KOYLU = [dict(giysi="#A8683E", sac="#2B1C12", ek=bant("#E9C46A"), biyik="#2B1C12"), dict(giysi="#6E7F4E", sac=None, ek=basortu("#F2E3C6")), dict(giysi="#8C4B4B", sac="#4A2E1A", ek=kece(), biyik="#4A2E1A"),
         dict(giysi="#C9A15A", sac=None, ek=basortu("#C94F3D")), dict(giysi="#5B7A94", sac="#1E1510", ek=bant("#FFFFFF")), dict(giysi="#D98B5F", sac="#D9D5CC", ek=kece("#7A4A2A"), biyik="#E3DFD6")]


def koylu(i, yer, don, olcek, poz, **kw):
    q = dict(KOYLU[i % len(KOYLU)])
    q["giysi"] = kumas(q["giysi"])
    return Kisi(yer, don, olcek, poz, **{**q, **kw})


def koylu_mesh(i, el=0, **kw):
    """Kesitteki minik insanlar için durağan ağ. el: 0 iki yanda, 1 el sallar, 2 önde, 3 iki el havada."""
    q = dict(KOYLU[i % len(KOYLU)])
    q["giysi"] = kumas(q["giysi"])
    E = [((.10, .26, .98), (.10, -.26, .98)), ((.12, .34, 1.78), (.10, -.26, .98)), ((.36, .10, 1.10), (.36, -.10, 1.12)), ((.10, .32, 1.82), (.10, -.32, 1.82))][el]
    return yuzlu(E, goz=1.1, gul=.9, agiz=.35, **{**q, **kw})[0]


def minikler(yerler, tohum=3, olcek=.165):
    """[(x, y, z)] noktalarına minik köylüler; dönen işlev her karede kıpırdatır: ayarla(t, g) g(i) → 0-1 büyüklük."""
    r = np.random.default_rng(tohum)
    M = {(i, e): koylu_mesh(i, e) for i in range(6) for e in ((0, 1, 2, 3)[i % 4], (1, 3)[i % 2])}
    L = list(M.values())
    K = []
    for j, p in enumerate(yerler):
        o = ekle(bpy.data.objects.new("minik", L[int(r.integers(len(L)))]))
        o.location = p
        K.append((o, np.array(p, float), -math.pi / 2 + r.uniform(-.7, .7), olcek * r.uniform(.80, 1.05), r.uniform(0, TAU), r.uniform(5, 9)))

    def ayarla(t, g=lambda i: 1.0):
        for i, (o, p, d, k, f, h) in enumerate(K):
            q = max(1e-4, g(i))
            o.location = p + [0, 0, .010 * abs(math.sin(h * t + f))]
            o.rotation_euler = (0, .05 * math.sin(h * t + f), d + .15 * math.sin(.5 * h * t + f))
            o.scale = (k * q,) * 3
    ayarla.K = K
    return ayarla


# ---------------------------------------------------------------- dört ayaklılar
def dortayak(tur="koyun", faz=None, bas=(0, 0, 0), agiz=0.0, goz_=1.0, bak=(0, 0), kulak=0.0, kuyruk=0.0, adim=.016, cene=0.0):
    """+X'e bakar, ayak tabanı z=0. tur: koyun, keci, inek, esek, kuzu. bas: (yana, aşağı, eğik); cene: geviş için çenenin yana kayması."""
    T = {"koyun": dict(b=(.27, .175, .180), z=.40, h=(.335, .50), k=(.105, .068, .078), r="#F4EBD8", y="#4A3A33", a="#3A2D28", bk=.30, br=.030),
         "keci": dict(b=(.25, .135, .150), z=.46, h=(.345, .66), k=(.100, .062, .074), r="#C98B55", y="#C98B55", a="#5B3A22", bk=.36, br=.028),
         "inek": dict(b=(.38, .205, .220), z=.56, h=(.520, .74), k=(.135, .095, .105), r="#FBF6EC", y="#FBF6EC", a="#F1E7D6", bk=.40, br=.046),
         "esek": dict(b=(.33, .165, .180), z=.56, h=(.470, .86), k=(.150, .075, .088), r="#9A9690", y="#9A9690", a="#7D7973", bk=.42, br=.036)}[tur]
    g, y = Govde(adim), Yapi()
    z0, L = T["z"] + (.012 * abs(math.sin(faz)) if faz is not None else 0), T["b"][0]
    g.elips((0, 0, 0), T["b"], T["r"], tas(0, 0, z0), .05)
    if tur == "koyun":                                            # yün topakları
        r = np.random.default_rng(5)
        for _ in range(34):
            v = r.normal(size=3)
            v /= np.linalg.norm(v)
            g.elips(v * np.array(T["b"]) * .90 + [0, 0, z0], (.070, .066, .066), T["r"], k=.018)
    else:
        g.elips((0, 0, 0), (T["b"][0] * .55, T["b"][1] * .96, T["b"][2] * 1.02), T["r"], tas(-L * .55, 0, z0 + .01), .05)
        g.elips((0, 0, 0), (T["b"][0] * .45, T["b"][1] * .92, T["b"][2] * 1.05), T["r"], tas(L * .60, 0, z0 + .01), .05)
    for i, (sx, sy) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):   # bacaklar
        f = 0 if faz is None else faz + (0 if sx * sy > 0 else math.pi)
        dx, dz = (0, 0) if faz is None else (.10 * math.cos(f), .05 * max(0, math.sin(f)))
        x, yy = L * .66 * sx, T["b"][1] * .55 * sy
        ust = (x, yy, z0 - T["b"][2] * .45)
        g.yol([ust, (x + .35 * dx - .012 * sx, yy, T["bk"] * .48 + .5 * dz), (x + dx, yy, .055 + dz)], (T["br"] * 1.6, T["br"] * 1.05, T["br"]), T["a"], .025)
        g.elips((x + dx + .008, yy, .024 + dz), (T["br"] * 1.25, T["br"] * 1.12, .026), "#3B2A20", k=.010)
    H = np.array([T["h"][0], 0, T["h"][1] + (z0 - T["z"])])
    g.kapsul((L * .74, 0, z0 + T["b"][2] * .35), H + [-.05, 0, -.03], T["b"][1] * .56, T["k"][1] * .92, T["r"] if tur != "koyun" else T["y"], .05)
    B = tas(*H) @ rot("Z", bas[0]) @ rot("Y", bas[1]) @ rot("X", bas[2])
    kx, ky, kz = T["k"]
    if tur == "koyun":
        g.elips((0, 0, 0), (kx * 1.05, ky * 1.02, kz), T["y"], B @ rot("Y", .42), .02)
        g.elips((.5 * kx, 0, -.42 * kz), (kx * .62, ky * .74, kz * .62), T["y"], B, .03)
        for q in range(9):
            a = TAU * q / 9
            g.elips((-.034 + .026 * math.cos(a), .046 * math.sin(a), kz * .92), (.042, .040, .036), T["r"], B, .014)
    else:
        g.elips((-.01, 0, .01), (kx * .74, ky * 1.02, kz), T["y"], B, .03)
        uc = {"inek": "#F3B7A6", "esek": "#F4EFE6", "keci": "#F2DFC3"}[tur]
        g.elips((kx * .78, 0, -.46 * kz), (kx * .58, ky * (.98 if tur == "inek" else .80), kz * .58), uc, B, .05)
        g.elips((kx * .70 + .01 * cene, .022 * cene, -kz * (.86 + .30 * agiz)), (kx * .44, ky * .66, kz * .26), uc, B, .020)
    ku = {"koyun": (.055, .024, .018), "keci": (.060, .024, .016), "inek": (.070, .034, .020), "esek": (.034, .020, .130)}[tur]
    for s in (1, -1):
        if tur == "esek":
            E = B @ tas(-.050, .046 * s, kz * .86) @ rot("X", -s * (.24 + .3 * kulak)) @ rot("Y", -.22)
            g.elips((0, 0, .10), (.030, .036, .125), T["y"], E, .020)
            g.elips((.022, 0, .10), (.016, .020, .090), "#E9C9BC", E, .006)
        else:
            E = B @ tas(-.040, ky * .92 * s, kz * .46) @ rot("X", -s * (.35 - .5 * kulak)) @ rot("Z", s * math.pi / 2)
            g.elips((.055, 0, 0), ku, T["y"], E, .018)
        if tur in ("keci", "inek"):
            m = malzeme("boynuz", srgb("#E9DCC0" if tur == "inek" else "#6B5440"), .5)
            P = [(-.030, .040 * s, kz * .86), (-.055, .085 * s, kz * 1.35), (-.045, .110 * s, kz * 1.95)] if tur == "inek" else [(-.030, .032 * s, kz * .86), (-.080, .050 * s, kz * 1.75), (-.170, .070 * s, kz * 2.05)]
            y.boru(_ara(P, 5), _dag([.022, .016, .004], 11), m, n=10, M=B)
        gx, gz = (.62, .42) if tur != "koyun" else (.74, .30)
        goz(y, B @ tas(kx * gx * .72, ky * .58 * s, kz * gz) @ rot("Z", .45 * s), (0, 0, 0), kz * .40, goz_, (bak[0], bak[1]), "#5A3A1E", malzeme("kapak_" + tur, srgb(T["y"]), .7), .2, 0, bebek=.52)
        nk = malzeme("burun_deligi", srgb("#5A2E28" if tur != "koyun" else "#1E1614"), .6)
        nx = kx * (1.30 if tur != "koyun" else 1.02)
        y.kure((.007, .011, .013), nk, c=(nx, .026 * s, -kz * (.36 if tur != "koyun" else .46)), nu=6, nv=10, M=B)
    if tur == "keci":
        y.boru(np.array([[kx * .80, 0, -kz * 1.05], [kx * .80, 0, -kz * 1.6], [kx * .72, 0, -kz * 2.1]]), [.028, .020, .003], malzeme("keci_sakal", srgb("#F2DFC3"), .9), n=9, M=B)
    if tur == "esek":
        y.boru(_ara([H + [-.04, 0, .09], H + [-.13, 0, -.02], (L * .60, 0, z0 + T["b"][2] * 1.02)], 5), _dag([.030, .036, .018], 11), malzeme("yele", srgb("#4A4642"), .95), n=9, basik=.6)
    if tur == "inek":
        r = np.random.default_rng(3)
        for c in ((.05, .20, z0 + .06), (-.22, -.20, z0 + .08), (.20, -.21, z0 - .02), (-.24, .19, z0 - .06), (-.02, 0, z0 + .23), (.52, -.09, .78)):
            k = r.uniform(.10, .15)
            g.boya(np.eye(4), lambda P, c=np.array(c), k=k: np.clip((k * (1 + .25 * np.sin(23 * P[:, 0]) * np.cos(19 * P[:, 2])) - np.linalg.norm(P - c, axis=1)) / .012, 0, 1), "#8A4B2C")
        g.elips((-.16, 0, z0 - .22), (.075, .080, .060), "#F3B7A6", k=.02)
    K = _ara([(-L * .98, 0, z0 + T["b"][2] * .5), (-L * 1.16, .05 * kuyruk, z0 + .02), (-L * 1.18, .14 * kuyruk, z0 - .16)], 5) if tur in ("inek", "esek") else np.array([[-L * .96, 0, z0 + .07], [-L * 1.10, .04 * kuyruk, z0 + .09], [-L * 1.20, .08 * kuyruk, z0 + (.10 if tur == "keci" else .02)]])
    y.boru(K, _dag([.020, .014, .012], len(K)) if tur in ("inek", "esek") else [.034, .036, .018], malzeme("kuyruk_" + tur, srgb(T["r"]), .8), n=9)
    if tur in ("inek", "esek"):
        y.kure((.026, .026, .050), malzeme("puskul_" + tur, srgb("#4A3426"), .9), c=K[-1] - [0, 0, .035], nu=8, nv=12)
    return g, y


def dortayak_mesh(tur, **kw):
    """Durağan tek ağ → boş nesne altında iki parça; döndürür: kök."""
    g, y = dortayak(tur, adim=kw.pop("adim", .022), **kw)
    k = kok(tur)
    for m in (g.mesh(tur + "_deri", m_deri_renkli()), y.mesh(tur + "_sert", 50)):
        ekle(bpy.data.objects.new(tur, m)).parent = k
    return k


def kopya(k):
    """Kökün altındaki ağları paylaşan ikinci kopya."""
    q = kok(k.name)
    for c in k.children:
        o = ekle(bpy.data.objects.new(c.name, c.data))
        o.parent, o.location, o.rotation_euler, o.scale = q, c.location, c.rotation_euler, c.scale
    return q


def mesale(L=.62):
    """Meşale: tutulan yeri orijinde, +Z'ye uzanır; alevini Ates ile ekle. Döner: (nesne, alev yüksekliği)."""
    y = Yapi()
    y.boru(np.array([[0, 0, -.18], [0, 0, .1], [0, 0, L * .72]]), [.016, .018, .024], malzeme("mesale", srgb("#7A4A24"), .85), n=11)
    y.donel([(L * .66, .030, .030), (L * .72, .046, .046), (L * .86, .044, .044), (L * .90, .020, .020)], malzeme("mesale_bas", srgb("#3A2418"), .95), n=18)
    return y.nesne("mesale", 50), L * .90


# ---------------------------------------------------------------- 1963 evi
def tas_evi(k=1.0):
    """Kesme taştan küçük köy evi (kesitin üstüne); ayağı z=0, -Y'ye bakar, eni ≈.9."""
    y, m, d = Yapi(), m_kirec("#EFD9A8", .5), m_kirec("#D9B97E", .5)
    y.kutu((-.46, 0, 0), (.46, .60, .52), m, .012)
    y.kutu((-.50, -.04, .52), (.50, .64, .58), d, .012)
    y.kutu((-.50, -.04, .58), (-.44, .64, .66), d, .010)
    y.kutu((.44, -.04, .58), (.50, .64, .66), d, .010)
    kp = malzeme("ev_kapi", srgb("#2E7A8C"), .5)
    y.kutu((-.10, -.012, 0), (.10, .01, .33), kp, .006)
    for x in (-.30, .30):
        y.kutu((x - .080, -.012, .16), (x + .080, .01, .36), malzeme("ev_cam", srgb("#FFD98A"), .4, isima=.8), .006)
        y.kutu((x - .095, -.022, .135), (x + .095, .0, .160), d, .004)
        y.boru(np.array([[x, -.016, .16], [x, -.016, .26], [x, -.016, .36]]), .006, kp, n=6)
        y.boru(np.array([[x - .08, -.016, .26], [x, -.016, .26], [x + .08, -.016, .26]]), .006, kp, n=6)
    y.kutu((.22, .30, .56), (.32, .42, .80), d, .008)
    o = y.nesne("ev", 30)
    o.scale = (k,) * 3
    return o


def balyoz(L=.62):
    """Tutulan ucu orijinde, +Z'ye uzanır, başı yukarıda (X boyunca)."""
    y = Yapi()
    y.boru(np.array([[0, 0, -.20], [0, 0, .2], [0, 0, L]]), [.019, .017, .018], malzeme("sap", srgb("#C98B4E"), .6), n=12)
    y.kutu((-.115, -.050, L - .045), (.115, .050, L + .055), malzeme("balyoz", srgb("#5F6B7A"), .35, metal=.5, isima=.03), .014)
    return y.nesne("balyoz", 45)


def isikli_delik(r=.34, tohum=3):
    """Kenarı kırık, içi ışıldayan delik; -Y'ye bakar (duvarın önüne konur)."""
    g = np.random.default_rng(tohum)
    a = np.linspace(0, TAU, 29)[:-1]
    R = r * (1 + g.uniform(-.16, .16, len(a)))
    y = Yapi()
    V = np.vstack([[0, 0, 0], np.stack([R * np.cos(a), 0 * a, R * np.sin(a)], -1)])
    y.ucgen(V, [(0, i + 1, (i + 1) % len(a) + 1) for i in range(len(a))], malzeme("delik", srgb("#1A0E06"), 1.0))
    return y.nesne("delik", 0)


# ---------------------------------------------------------------- köstebek rehber
class Kostebek:
    """Madenci kasklı köstebek; -Y'ye bakar, ayağı z=0, boyu ≈ .74. eller(sol, sag): ekranın solundaki ve sağındaki el, her biri (x, y, z, parmak)."""

    def __init__(self, renk="#5E5270", karin="#B9A3B8", fener=True):
        self.kok, self.ic = kok("kostebek"), kok("kostebek_ic")
        self.ic.parent = self.kok
        g = Govde(.018)
        g.elips((0, 0, .22), (.205, .180, .225), renk, k=.06)
        g.elips((0, -.010, .475), (.172, .158, .172), renk, k=.06)
        g.elips((0, -.085, .205), (.135, .110, .155), karin, k=.03)
        g.kapsul((0, -.115, .430), (0, -.225, .440), .074, .044, karin, .032)
        for s in (1, -1):
            g.elips((.105 * s, -.105, .030), (.068, .098, .034), "#F6A8A0", k=.018)
            g.elips((.158 * s, .010, .515), (.030, .022, .034), renk, k=.018)
        o = ekle(bpy.data.objects.new("kostebek", g.mesh("kostebek", m_deri_renkli())))
        o.parent = self.ic
        y = Yapi()
        y.kure((.042, .034, .036), m_plastik("kostebek_burun", "#FF6F91", .18), c=(0, -.272, .455), nu=11, nv=20)
        sr = m_plastik("kask", "#FFC21E", .25, isima=.06)
        M = tas(0, .022, .628) @ rot("X", -.16)
        y.donel([(-.010, .176, .176), (.004, .184, .184), (.016, .158, .154), (.060, .146, .140), (.105, .102, .098), (.126, .044, .042), (.130, .001, .001)], sr, n=44, M=M)
        ko = malzeme("kask_fener", srgb("#4A4F5C"), .35, metal=.5)
        y.donel([(0, .040, .040), (.044, .046, .046), (.052, .042, .042)], ko, n=26, M=M @ tas(0, -.128, .058) @ rot("X", math.pi / 2))
        y.donel([(.050, .037, .037), (.0505, .001, .001)], m_isik("kask_isik", "#FFF6C8", 3.0 if fener else .8), n=24, M=M @ tas(0, -.130, .058) @ rot("X", math.pi / 2))
        y.nesne("kostebek_sert", 50).parent = self.ic
        self.isik = None
        if fener:
            self.isik = hale(.26, "#FFEFA8", .50, 2.2)
            self.isik.parent, self.isik.location = self.ic, (0, -.200, .715)
        self.yuz = Yuz(self.ic, (0, -.136, .545), .054, renk, .04, 1.18, "#7A4B2A", "#2E2538", "#FF9FB0", "#3A1524", .30, -3.62, .78, 1.05)
        self.kol = Kollar(self.ic, .034, renk, "#F6A8A0", 1.02)
        self.eller()

    def eller(self, sol=(-.24, -.10, .20, "acik"), sag=(.24, -.10, .20, "acik")):
        k = []
        for s, e in ((-1, sol), (1, sag)):
            k.append(((.165 * s, -.02, .335), e[:3], (.050 * s, .01, -.030), e[3] if len(e) > 3 else "acik"))
        self.kol.ayarla(k)


class Rakamlar:
    """Hızlı değişen iki basamaklı sayı (0-99); ortası orijinde, -Y'ye bakar."""

    def __init__(self, boy=.30, renk="#FFD23C", kenar="#2A1708", ek="m", levha=None):
        self.kok = kok("rakamlar")
        if levha:                                                 # arkasındaki tahta levha
            y = Yapi()
            y.kutu((-.92 * boy, .035, -.74 * boy), (1.24 * boy, .075, .74 * boy), malzeme("levha" + levha, srgb(levha), .7, leke=.15), .03 * boy / .27)
            y.kutu((-.86 * boy, .028, -.68 * boy), (1.18 * boy, .040, .68 * boy), malzeme("levha_ic", srgb("#5A2E14"), .75, leke=.12), .02)
            y.nesne("levha", 30).parent = self.kok
        m, k = m_plastik("rakam" + renk, renk, .3, isima=.35), m_plastik("rakam_k" + kenar, kenar, .5)
        self.r = []
        for i in range(2):
            L = []
            for d in range(10):
                o = yazi3(str(d), boy, m, .05, .006, kenar=k)
                o.parent, o.location = self.kok, ((i - .5) * boy * .56 - .10 * boy, 0, 0)
                L.append(o)
            self.r.append(L)
        if ek:
            o = yazi3(ek, boy * .62, m, .05, .006, kenar=k)
            o.parent, o.location = self.kok, (boy * .74, 0, -.10 * boy)
        self.ayarla(0)

    def ayarla(self, n):
        n = int(np.clip(round(n), 0, 99))
        for L, d in zip(self.r, (n // 10, n % 10)):
            for j, o in enumerate(L):
                o.scale = ((1.0 if j == d and not (L is self.r[0] and d == 0) else 1e-4),) * 3


def cetvel(boy=6.2, adim=10, son=85, x=-.44, y0=-.04):
    """Bacanın kenarında kırmızı beyaz derinlik cetveli: boy birim = son metre."""
    k, y = kok("cetvel"), Yapi()
    ak, kr = m_plastik("cetvel_ak", "#FFFFFF", .4, isima=.25), m_plastik("cetvel_kr", "#E2231A", .4, isima=.25)
    n = 17
    for i in range(n):
        y.donel([(-boy * (i + 1) / n, .020, .020), (-boy * i / n, .020, .020)], kr if i % 2 == 0 else ak, n=14, kapak=True)
    y.nesne("cubuk", 40).parent = k
    kn = m_plastik("cetvel_kenar", "#3A1A0A", .5)
    for m in range(adim, son, adim):
        o = yazi3(str(m), .105, ak, .016, .002, kenar=kn)
        o.parent, o.location = k, (-.115, 0, -boy * m / son)
    k.location = (x, y0, 0)
    return k


def kova(r=.21, h=.24):
    """Tahta kuyu kovası; tabanı z=0, kulpu ve ipi yukarıda (ip 9 birim)."""
    y = Yapi()
    th, dm = malzeme("kova", srgb("#A8703C"), .7, leke=.2), malzeme("kova_demir", srgb("#4A4D55"), .4, metal=.6)
    y.donel([(0, .001, .001), (0, r * .84, r * .84), (h * .5, r * .94, r * .94), (h, r, r), (h, r * .90, r * .90), (.03, r * .76, r * .76), (.03, .001, .001)], th, n=30)
    for z in (.05, h - .05):
        halka(y, r * (.86 + .15 * z / h), r * (.86 + .15 * z / h), z, .012, dm, n=36, m=7)
    a = np.linspace(0, math.pi, 15)
    y.boru(np.stack([r * np.cos(a), 0 * a, h - .02 + 1.55 * r * np.sin(a)], -1), .010, dm, n=9)
    y.boru(np.array([[0, 0, h - .02 + 1.55 * r], [0, 0, 2], [0, 0, 9]]), .013, malzeme("ip", srgb("#D9B779"), .9), n=9)
    return y.nesne("kova", 45)


def tunel(w=1.5, h=1.75, y=(-4.0, 9.0), renk=1, egri=.0):
    """-Y'den +Y'ye uzanan oyma tünel (içeriden görünür)."""
    t = np.linspace(-.30, math.pi + .30, 46)
    r = w / 2
    X, Z = r * np.cos(t), np.maximum(0, (h - r) + r * np.sin(t))
    X, Z = np.concatenate([[r * .98] * 6, X, [-r * .98] * 6]), np.concatenate([np.linspace(0, h - r - .30 * r, 6), Z, np.linspace(h - r - .30 * r, 0, 6)])
    V = np.linspace(y[0], y[1], 130)
    P = np.stack([np.stack([X * (1 + .055 * gur2(t_ * 1.7 + np.arange(len(X)) * .16, 0 * X + t_ * 1.1)) + egri * (t_ / 9) ** 2, 0 * X + t_, Z * (1 + .045 * gur2(np.arange(len(X)) * .21 + 9, 0 * X + t_ * 1.4))], -1) for t_ in V])
    q = Yapi()
    q.izgara(P, m_kirec(TUF[renk], .8))
    U, W = np.meshgrid(np.linspace(-r * 1.05, r * 1.05, 16), V, indexing="ij")
    q.izgara(np.stack([U + egri * (W / 9) ** 2, W, .02 * gur2(U * 4, W * 4)], -1), m_kirec("#B98C58", .6))
    o = q.nesne("tunel", 0)
    o.data.shade_smooth()
    return o
