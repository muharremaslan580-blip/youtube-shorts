"""'Fatih gemileri karadan yürüttü' videosunun çekimleri.

    ../cache/bpy-venv/bin/python cekimler.py <çekim> <çıkış klasörü> --sure 2.6 [--fps 24] [--kare 0,30 | --aralik 0:36] [--gen 720] [--ornek 5]

Her çekim kur(sure) ile sahneyi kurar ve t saniyesindeki hâli ayarlayan bir fonksiyon döner.
"""
import argparse
import math
import os
import sys
import time

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sahne import Kamera, alan_isigi, el_titremesi, gok, render_ayar  # noqa: E402
from varlik import (KAFTAN, Kadirga, _ara, agac, ayasofya, bayrak, bizansli, cadir, cimen, evler, fatih, galata, kilic, kutuk, laleler,  # noqa: E402
                    pelerin, sur_duvari, tug, yeniceri, zincir)
from yapi import TAU, Yapi, ekle, m_deniz, m_halat, m_toprak, deniz_zamani, rot, sis, srgb, tas, temizle  # noqa: E402

RNG = np.random.default_rng(1453)


def yumusat(p):
    p = np.clip(p, 0, 1)
    return p * p * (3 - 2 * p)


def ara_deger(a, b, p):
    return np.asarray(a, float) * (1 - p) + np.asarray(b, float) * p


def nesne(ad, me, yer=(0, 0, 0), don=0.0, renk=None, olcek=1.0):
    o = ekle(bpy.data.objects.new(ad, me))
    o.location, o.rotation_euler, o.scale = yer, (0, 0, don), (olcek,) * 3
    if renk:
        o.color = srgb(renk)
    return o


def arazi(fn, xr, yr, nx, ny, mat, ad="arazi"):
    x, y = np.meshgrid(np.linspace(*xr, nx), np.linspace(*yr, ny), indexing="ij")
    Y = Yapi()
    Y.izgara(np.stack([x, y, fn(x, y)], -1), mat)
    o = Y.nesne(ad, 0)
    o.data.shade_smooth()
    return o


def deniz(boy=3000):
    Y = Yapi()
    Y.izgara(np.array([[[a, b, 0.0] for b in (-boy, boy)] for a in (-boy, boy)], float), m_deniz())
    return Y.nesne("deniz", 0)


# ---------------------------------------------------------------- tepe seti
def dalga(x, y, s=1.0):
    return (np.sin(x * 0.21 * s + 1.3) * np.sin(y * 0.17 * s + 0.4) + 0.5 * np.sin(x * 0.47 * s - y * 0.39 * s + 2) + 0.3 * np.sin(y * 0.9 * s + x * 0.31 * s))


def tepe(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    yol = np.clip((np.abs(y) - 4.5) / 9, 0, 1)
    yol = yol * yol * (3 - 2 * yol)
    return 13.5 * np.exp(-(x / 46) ** 2) * (1 + 0.10 * yol * np.sin(y * 0.045 + 0.8)) + yol * (0.42 * dalga(x, y) + 1.5 * np.clip((np.abs(y) - 14) / 40, 0, 1))


def gemi_oturt(kok, x, fn=tepe, y=0.0, kalin=0.30):
    """Gemiyi (kızağıyla) yamaca oturt."""
    xs = np.linspace(x - 7.5, x + 7.5, 13)
    h = fn(xs, 0 * xs + y)
    e = (h[-1] - h[0]) / 15
    z = np.max(h - e * (xs - x)) + kalin + 0.42
    kok.location = (x, y, z)
    kok.rotation_euler = (0, -math.atan(e), 0)
    return z, math.atan(e)


class Cekenler:
    """Halata asılmış yürüyen yeniçeriler. Her yürüyüş fazı için ortak mesh kullanılır."""
    N = 12
    _mesh = {}

    @classmethod
    def mesh(c, i, yan, kalite):
        k = (i % c.N, yan, kalite)
        if k not in c._mesh:
            el = ((0.40, 0.05 + 0.16 * yan, 1.06), (0.56, -0.02 + 0.16 * yan, 1.10))
            c._mesh[k] = yeniceri(i / c.N, 0.55, el, kalite)
        return c._mesh[k]

    def __init__(self, xs, y0, yon, hiz, fn=tepe, kalite=1, rng=RNG):
        """xs: başlangıç x'leri; halat y=y0*yon çizgisinde, askerler iki yanında."""
        self.hiz, self.fn, self.yh, self.kalite = hiz, fn, y0 * yon, kalite
        self.a = []
        for i, x in enumerate(xs):
            yan = 1 if i % 2 else -1       # halatın hangi yanında
            o = nesne("yeniceri", self.mesh(0, -yan, kalite), renk=KAFTAN[rng.integers(len(KAFTAN))], olcek=rng.uniform(0.96, 1.05))
            self.a.append((o, x + rng.uniform(-.12, .12), self.yh + yan * 0.33, -yan, rng.random()))

    def ayarla(self, t):
        el = []
        for o, x0, y, yan, f in self.a:
            x = x0 + self.hiz * t
            z = float(self.fn(x, y))
            faz = (f + self.hiz * t / 1.25) % 1
            o.data = self.mesh(int(faz * self.N), yan, self.kalite)
            e = float(self.fn(x + .5, y) - self.fn(x - .5, y))
            o.location = (x, y, z)
            o.rotation_euler = (0, -math.atan(e) * 0.45, 0)
            el.append((x + 0.62, self.yh, z + 1.02 + 0.02 * math.sin(TAU * 2 * faz)))
        return el


class Halat:
    def __init__(self, n, r=0.045):
        self.n, self.r, self.o = n, r, None

    def ayarla(self, noktalar):
        P = np.asarray(sorted(noktalar, key=lambda p: p[0]))
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        q = np.linspace(0, s[-1], self.n)
        yol = np.stack([np.interp(q, s, P[:, i]) for i in range(3)], -1)
        y = Yapi()
        y.boru(yol, self.r, m_halat(), n=7)
        if self.o is None:
            self.o = y.nesne("halat", 60)
        else:
            self.o.data.vertices.foreach_set("co", np.concatenate(y.V).astype(np.float32).ravel())
            self.o.data.update()


def kutuk_yolu(x0, x1, ara=1.15, fn=tepe):
    me = kutuk()
    for i, x in enumerate(np.arange(x0, x1, ara)):
        o = nesne("kutuk", me, (x, RNG.uniform(-.15, .15), float(fn(x, 0)) + 0.13), RNG.normal(0, 0.02))
        o.rotation_euler = (0, RNG.random() * TAU, RNG.normal(0, 0.02))


def bitki_ort(fn, kam, n_ot, r_ot, n_lale, agaclar, yol=5.0):
    """Kameranın çevresine çimen ve lale, uzağa ağaç."""
    def sac(n, r, us):
        a, rr = RNG.random(n) * TAU, r * RNG.random(n) ** us
        x, y = kam[0] + rr * np.cos(a), kam[1] + rr * np.sin(a)
        k = np.abs(y) > yol + RNG.uniform(-0.6, 0.5, n)
        return np.stack([x[k], y[k], fn(x[k], y[k])], -1)
    if n_ot:
        cimen(RNG, sac(n_ot, r_ot, 0.72))
    if n_lale:
        laleler(RNG, sac(n_lale, r_ot * 0.75, 0.8))
    cins = {}
    for tur, x, y, s in agaclar:
        v = int(RNG.integers(2))
        if (tur, v) not in cins:
            cins[(tur, v)] = agac(RNG, tur)
        nesne(tur, cins[(tur, v)], (x, y, float(fn(x, y))), RNG.random() * TAU, olcek=s)


def sabah(az=205, yuk=17, guc=5.0, sis_y=0.0012, poz=0.05, **kw):
    y = gok(az, yuk, "#FFD9A0", "#BBD6E6", "#3F86C6", "#FFCB8A", guc, 1.0, **{"bulut": 0.85, **kw})
    sis(srgb("#FFDDB0"), sis_y, 0.95, 0.85)
    bpy.context.scene.view_settings.exposure = poz
    return y


# ---------------------------------------------------------------- çekimler
def c_tepe(sure):
    """Açılış: kadırga tepeyi aşıp kameraya doğru iner, iki yanda yeniçeriler halat çeker."""
    sabah(146, 19, 7.0, 0.0013, 0.1)
    arazi(tepe, (-120, 90), (-110, 110), 260, 260, m_toprak("yol", yol=True))
    gemi = Kadirga(yelken_aci=0.95, faz=0.4)
    kutuk_yolu(-14, 40)
    v, x0 = 1.5, 1.0
    kol = [Cekenler(x0 + 14.2 + np.arange(9) * 1.25, 2.0, yon, v, kalite=1) for yon in (1, -1)]
    hal = [Halat(60) for _ in kol]
    agaclar = [("erguvan", RNG.uniform(-60, 26), s * RNG.uniform(13, 46), RNG.uniform(1.0, 1.7)) for s in (1, -1) for _ in range(14)]
    agaclar += [("servi", RNG.uniform(-60, 10), s * RNG.uniform(20, 60), RNG.uniform(0.8, 1.2)) for s in (1, -1) for _ in range(9)]
    bitki_ort(tepe, (33, 0), 15000, 30, 260, agaclar)
    k = Kamera(27)
    alan_isigi((40, -10, 12), (12, 0, 9), 3000, 9, "#FFE9CC")

    def kare(t):
        x = x0 + v * t
        gemi_oturt(gemi.kok, x)
        gemi.kok.rotation_euler[0] = 0.018 * math.sin(t * 2.1)
        gemi.guncelle(t)
        bpy.context.view_layer.update()
        for c, h, yon in zip(kol, hal, (1, -1)):
            el = c.ayarla(t)
            b = gemi.kok.matrix_world @ __import__("mathutils").Vector((9.6, 0.5 * yon, 2.5))
            h.ayarla([tuple(b)] + el + [(el[-1][0] + 1.3, el[-1][1], el[-1][2] - 0.75)])
        p = yumusat(t / sure)
        kx = 26.4 + 0.95 * t
        k.bak(np.array([kx, 0.9 - 0.9 * p, float(tepe(kx, 0)) + 1.45 + 0.3 * p]) + el_titremesi(t, 0.025), (x + 6, 0, float(tepe(x + 6, 0)) + 5.2 + 0.3 * p), 0.012 * math.sin(t))
    return kare


# ---------------------------------------------------------------- Haliç seti
# Şehir (güney) +Y tarafında, surun dış yüzü y=60; Galata (kuzey) y=-172'den sonra. Zincir x=0 boyunca uzanır.
def sehir_h(x, y):
    p = yumusat((np.asarray(y, float) - 66) / 150)
    return 3.0 + 27 * p * (0.86 + 0.14 * np.sin(np.asarray(x, float) * 0.017 + 0.6)) + 0.5 * dalga(x, y, 0.3) * p


def kuzey_h(x, y):
    p = yumusat((-172 - np.asarray(y, float)) / 120)
    return -2.5 + 6 * yumusat((-168 - np.asarray(y, float)) / 14) + 40 * p * (0.8 + 0.2 * np.sin(np.asarray(x, float) * 0.013 + 2)) + 0.7 * dalga(x, y, 0.25) * p


def halic(sehir=True, kuzey=True, zincirli=True, zx=(-120, 58), yakin_z=0.75):
    deniz()
    if sehir:
        arazi(sehir_h, (-420, 420), (61, 420), 120, 70, m_toprak("cim"))
        me = sur_duvari(144)
        for i in range(-2, 3):
            nesne("sur", me, (i * 144, 60, 0))
        nesne("ayasofya", ayasofya(), (38, 205, float(sehir_h(38, 205)) - 2), 0.25)
        evler(RNG, 190, (-260, 260), (82, 330), lambda x, y: float(sehir_h(x, y)))
        se, er = agac(RNG, "servi"), agac(RNG, "erguvan")
        for _ in range(90):
            x, y = RNG.uniform(-240, 240), RNG.uniform(74, 300)
            nesne("agac", se if RNG.random() < 0.6 else er, (x, y, float(sehir_h(x, y))), RNG.random() * TAU, olcek=RNG.uniform(1.0, 1.7))
    if kuzey:
        arazi(kuzey_h, (-420, 420), (-520, -160), 120, 80, m_toprak("cim"))
        nesne("galata", galata(), (-34, -222, float(kuzey_h(-34, -222))))
        evler(RNG, 70, (-110, 60), (-268, -186), lambda x, y: float(kuzey_h(x, y)))
        er, ci = agac(RNG, "erguvan"), agac(RNG, "cinar")
        for _ in range(150):
            x, y = RNG.uniform(-300, 300), RNG.uniform(-420, -184)
            nesne("agac", er if RNG.random() < 0.45 else ci, (x, y, float(kuzey_h(x, y)) - 0.2), RNG.random() * TAU, olcek=RNG.uniform(1.3, 2.4))
    if zincirli:
        y0, y1 = zx

        def yol(s):
            y = y0 + (y1 - y0) * s
            uc = max(0.0, (y - 34) / 24)
            return np.array([0.35 * math.sin(y * 0.21), y, yakin_z + 0.30 * math.cos(TAU * y / 14) + 4.5 * uc ** 2])
        zincir(yol, int((y1 - y0) / 0.94))
        Y = Yapi()
        from yapi import m_tahta
        for a in (-0.62, 0, 0.62):
            Y.boru(np.array([[-2.1, a, 0], [0, a, 0], [2.1, a, 0]]), 0.33, m_tahta("duba", "#7F5733", "#3A2413"), n=16)
        for x in (-1.3, 1.3):
            Y.kutu((x - .12, -1.0, .26), (x + .12, 1.0, .42), m_tahta("duba", "#7F5733", "#3A2413"))
        me = Y.mesh("duba", 50)
        for y in np.arange(math.ceil((y0 - 7) / 14) * 14 + 7, y1 - 18, 14):
            nesne("duba", me, (0, y, 0.05), RNG.normal(0, .05))


def yuzen(gemi_kok, x, y, don, t, faz=0.0, z=-1.05):
    gemi_kok.location = (x, y, z + 0.13 * math.sin(t * 1.1 + faz))
    gemi_kok.rotation_euler = (0.035 * math.sin(t * 0.9 + faz * 2), 0.018 * math.sin(t * 1.3 + faz), don)


def gunduz(az=232, yuk=30, guc=5.0, sis_y=0.0011, poz=0.05, **kw):
    y = gok(az, yuk, "#FFE6C2", "#BFD9EA", "#3C84C8", "#FFDDB0", guc, 1.0, **{"bulut": 0.9, **kw})
    sis(srgb("#EADBC6"), sis_y, 0.95, 0.80)
    bpy.context.scene.view_settings.exposure = poz
    return y


def c_zincir(sure):
    """Su seviyesinde dev zincir, arkada surlar ve Ayasofya."""
    gunduz(236, 27)
    halic(kuzey=False)
    k = Kamera(30)

    def kare(t):
        deniz_zamani(t)
        p = t / max(sure, .1)
        k.bak(np.array([-3.3 + 0.7 * p, -31 + 5.0 * p, 1.55 + 0.75 * p]) + el_titremesi(t, 0.03), (6.5, 30, 8.6), 0.02 * math.sin(t * 1.3))
    return kare


def c_durdu(sure):
    """Zincirin arkasında bekleyen Osmanlı donanması."""
    gunduz(320, 26, 5.5)
    halic(sehir=False, kuzey=True, zx=(-110, 0))
    a, b = Kadirga(yelken_aci=0.85, kizak=False, faz=0.3), Kadirga("k2", yelken_aci=0.7, kizak=False, renk="#1F5B46", faz=1.7)
    yer = [(a.kok, -21, -57.5, 0.05), (b.kok, -33, -44, -0.12), (a.kopya(), -40, -70, 0.10), (b.kopya(), -58, -56, 0.0), (a.kopya(), -66, -34, -0.1), (b.kopya(), -72, -80, 0.12), (a.kopya(), -95, -62, 0)]
    k = Kamera(30)

    def kare(t):
        deniz_zamani(t)
        a.guncelle(t)
        b.guncelle(t)
        for i, (o, x, y, d) in enumerate(yer):
            yuzen(o, x + 0.5 * math.sin(t * .8 + i), y, d, t, i * 1.3)
        p = t / max(sure, .1)
        k.bak(np.array([6.6 - 0.8 * p, -55.5 + 1.2 * p, 1.9 + 0.3 * p]) + el_titremesi(t, 0.03), (-22, -54, 6.4), -0.015)
    return kare


TEPE_Y = -196.0


def seyir_h(x, y):
    """Fatih'in durduğu seyir tepesi."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    d = np.hypot(x * 0.8, y - (TEPE_Y - 9))
    return -3 + 37 * (1 - yumusat((d - 8) / 46)) + 0.10 * dalga(x, y, 1.5)


def seyir_tepesi():
    arazi(seyir_h, (-80, 80), (TEPE_Y - 80, TEPE_Y + 60), 200, 200, m_toprak("cim"))


def c_emir(sure):
    """Fatih arkadan, pelerini savruluyor; karşıda İstanbul."""
    gunduz(200, 20, 6.0, 0.0010, 0.05)
    halic(kuzey=False, zincirli=False)
    seyir_tepesi()
    a = Kadirga(yelken_aci=0.6, kizak=False, kurek=False)
    gem = [a.kok] + [a.kopya() for _ in range(6)]
    pos = [(-46 + 17 * i, -70 + 11 * ((i * 5) % 4), 0.4 * math.sin(i * 2.1)) for i in range(7)]
    z = float(seyir_h(0, TEPE_Y))
    m, uc = fatih()
    f = nesne("fatih", m, (0, TEPE_Y, z), math.pi / 2)
    p_ = pelerin("pelerin", "#B3121F", ruz=0.75, acil=0.5)
    p_.o.parent = f
    tm = tug(3.1)
    for x, y in ((-1.75, 0.7), (1.85, 0.9), (2.7, 0.4)):
        nesne("tug", tm, (x, TEPE_Y + y, float(seyir_h(x, TEPE_Y + y)) - 0.05), 1.2)
    ye = yeniceri(None, 0.0, ((0.30, 0.20, 1.12), (0.16, -0.25, 0.95)), 2)
    for x, y, r in ((-1.95, 0.55, 0), (2.15, 0.70, 2)):
        nesne("yeniceri", ye, (x, TEPE_Y + y, float(seyir_h(x, TEPE_Y + y))), math.pi / 2 + (0.25 if x > 0 else -0.25), KAFTAN[r])
    cimen(RNG, np.stack([(q := RNG.uniform(-5, 5, 9000)), (w := RNG.uniform(TEPE_Y - 7, TEPE_Y + 5, 9000)), seyir_h(q, w)], -1), 0.20)
    q, w = RNG.uniform(-4, 4, 130), RNG.uniform(TEPE_Y - 6, TEPE_Y + 4, 130)
    laleler(RNG, np.stack([q, w, seyir_h(q, w)], -1))
    k = Kamera(46)

    def kare(t):
        deniz_zamani(t)
        a.guncelle(t)
        for i, (o, (x, y, d)) in enumerate(zip(gem, pos)):
            yuzen(o, x + 1.2 * t, y, d, t, i)
        p_.ayarla(t + 2)
        p = yumusat(t / max(sure, .1) * 0.9 + 0.05)
        ac = math.radians(-116 + 34 * p)
        r = 6.6 - 0.5 * p
        k.bak(np.array([r * math.cos(ac), TEPE_Y + r * math.sin(ac), z + 2.35 - 0.2 * p]) + el_titremesi(t, 0.012), (0.10, TEPE_Y + 0.5, z + 1.72))
    return kare


def c_kilic(sure):
    """Fatih önden, alçak açı: kılıcını kaldırır."""
    gunduz(62, 24, 6.5, 0.0010, 0.05, esik=0.49)
    deniz()
    seyir_tepesi()
    z = float(seyir_h(0, TEPE_Y))
    bas_ = ((0.10, 0.33, 0.95), (0.40, -0.26, 1.18))
    m, uc = fatih(bas_)
    f = nesne("fatih", m, (0, TEPE_Y, z), math.pi / 2)
    p_ = pelerin("pelerin", "#B3121F", ruz=0.8, acil=0.6)
    p_.o.parent = f
    kl = nesne("kilic", kilic(1.0), olcek=1.12)
    kl.parent = f
    tm = tug(3.2)
    for x, y in ((-1.5, -1.6), (1.55, -1.7), (-2.6, -2.2), (2.7, -2.3)):
        nesne("tug", tm, (x, TEPE_Y + y, float(seyir_h(x, TEPE_Y + y)) - 0.05), 1.2)
    ye = yeniceri(None, 0.0, kalite=2)
    for i, x in enumerate((-2.1, -1.05, 1.1, 2.15, -3.1, 3.2)):
        y = -2.1 - 0.25 * (i % 2)
        nesne("yeniceri", ye, (x, TEPE_Y + y, float(seyir_h(x, TEPE_Y + y))), math.pi / 2, KAFTAN[(i * 3) % 8])
    fl = []
    for i, (x, y) in enumerate(((-1.25, -3.2), (1.9, -3.4))):
        h = float(seyir_h(x, TEPE_Y + y))
        d = Yapi()
        from yapi import m_tahta
        d.boru(np.array([[0, 0, 0], [0, 0, 2.6], [0, 0, 5.2]]), 0.035, m_tahta("sap", "#8A5A30", "#4E2C14"), n=8)
        o = d.nesne("direk")
        o.location = (x, TEPE_Y + y, h)
        b = bayrak("bayrak", 2.7, 1.75, i * 2.0)
        b.o.location, b.o.rotation_euler = (x, TEPE_Y + y, h + 4.25), (0, 0, 0.35)
        fl.append(b)
    alan_isigi((1.5, TEPE_Y + 6, z + 3.5), (0, TEPE_Y, z + 1.5), 260, 3, "#FFE6C8")
    k = Kamera(30)

    def kare(t):
        p = yumusat((t - 0.12) / 0.55)
        el = ara_deger(bas_[1], (0.20, -0.36, 1.985), p) + np.array([0, 0, 0.012 * math.sin(t * 9) * p])
        V, uc = fatih((bas_[0], tuple(el)), yalniz_v=True)
        m.vertices.foreach_set("co", V.ravel())
        m.update()
        kl.location = tuple(uc[1])
        kl.rotation_euler = (float(ara_deger(0.0, 0.10, p)), float(ara_deger(1.25, 0.14, p)), float(ara_deger(0.0, 1.35, p)))
        p_.ayarla(t + 1)
        for b in fl:
            b.ayarla(t)
        q = t / max(sure, .1)
        k.bak(np.array([0.95 - 0.35 * q, TEPE_Y + 3.05 - 0.30 * q, z + 0.62 + 0.06 * q]) + el_titremesi(t, 0.012), (0.02, TEPE_Y, z + 1.78), -0.03)
    return kare


def c_kutuk(sure):
    """Yeniçeriler yağlı kütükleri kameraya doğru sırayla yere bırakır; arkada gemi bekler."""
    sabah(118, 24, 7.0, 0.0013, 0.22)
    alan_isigi((13, -5, float(tepe(13, 0)) + 5), (3, 0, float(tepe(3, 0))), 1100, 3, "#FFE3BC")
    arazi(tepe, (-150, 24), (-90, 90), 240, 240, m_toprak("yol", yol=True))
    g = Kadirga(yelken_aci=0.95, faz=1.0)
    gemi_oturt(g.kok, -16.5)
    N = 10
    mes = [yeniceri(None, 0.10 + 0.98 * p, ((0.40 - 0.05 * p, 0.17, 1.02 - 0.06 * p), (0.40 - 0.05 * p, -0.17, 1.02 - 0.06 * p)), 1) for p in np.linspace(0, 1, N)]
    kme = kutuk(5.0)
    sira, n = [], 13
    for i in range(n):
        x = -4.4 + i * 1.2
        h = float(tepe(x, 0))
        o = nesne("kutuk", kme, (x, 0, h))
        o.rotation_euler = (0, RNG.random() * TAU, RNG.normal(0, 0.012))
        ik = [nesne("yeniceri", mes[0], (x, s * 2.72, float(tepe(x, s * 2.72))), -s * math.pi / 2, KAFTAN[RNG.integers(8)], RNG.uniform(.97, 1.04)) for s in (1, -1)]
        sira.append((o, ik, h, 0.02 + (sure - 0.85) * i / (n - 1)))
    kutuk_yolu(-28, -5)
    agaclar = [("erguvan", RNG.uniform(-60, -4), s * RNG.uniform(13, 46), RNG.uniform(1.0, 1.7)) for s in (1, -1) for _ in range(12)]
    agaclar += [("servi", RNG.uniform(-60, -12), s * RNG.uniform(18, 50), RNG.uniform(0.8, 1.2)) for s in (1, -1) for _ in range(6)]
    bitki_ort(tepe, (8, 0), 12000, 22, 200, agaclar)
    k = Kamera(23)

    def kare(t):
        g.guncelle(t)
        for o, ik, h, bas in sira:
            p = float(yumusat((t - bas) / 0.50))
            geri = float(yumusat((t - bas - 0.75) / 0.45))
            j = int(round((p if geri <= 0 else 1 - geri) * (N - 1)))
            for a in ik:
                a.data = mes[j]
            e = 0.10 + 0.98 * p
            zz = 0.94 + 0.05 * math.cos(e) - 0.46 * math.sin(e)
            o.location[2] = h + max(0.135, zz - 0.02 if p < 1 else 0)
        q = t / max(sure, .1)
        kx = 13.0 - 0.9 * q
        k.bak(np.array([kx, 0.55 - 0.45 * q, float(tepe(kx, 0)) + 2.45 - 0.2 * q]) + el_titremesi(t, 0.02), (-6, 0, float(tepe(-6, 0)) + 1.75), 0.01 * math.sin(t * 1.7))
    return kare


def c_yetmis(sure):
    """Kervan: tepenin sırtından Haliç'e, kameraya doğru inen gemiler."""
    sabah(150, 23, 6.5, 0.0012, 0.05)
    deniz()

    def h(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        s = 1 - yumusat((x + 60) / 150)
        yol = yumusat((np.abs(y) - 5) / 12)
        return -3 + 35 * s * (1 + 0.10 * yol * np.sin(y * 0.031 + 1.0)) + yol * yumusat(s * 6) * (0.8 * dalga(x, y, 0.45) + 1.2)
    arazi(h, (-135, 110), (-170, 230), 260, 300, m_toprak("yol", yol=True))
    a, b = Kadirga(yelken_aci=0.85, faz=0.2), Kadirga("k2", yelken_aci=0.95, renk="#1F5B46", faz=2.2)
    v = 2.0
    x0 = [54 - 27 * i for i in range(7)]
    gem = [a.kok, b.kok, a.kopya(), b.kopya(), a.kopya(), b.kopya(), a.kopya()]
    kol, hal = [], []
    for i, x in enumerate(x0):
        if i == 0:
            continue               # öndeki gemi suya giriyor, artık halata gerek yok
        for yon in (1, -1):
            kol.append((i, Cekenler(x + 12.6 + np.arange(5) * 1.25, 2.1, yon, v, fn=h, kalite=1 if i < 3 else 0), yon))
            hal.append(Halat(22, 0.06))
    yan = [Cekenler(x + np.arange(-6, 7) * 1.5, 3.9, yon, v, fn=h, kalite=1 if i < 2 else 0) for i, x in enumerate(x0[:5]) for yon in (1, -1)]
    me = kutuk()
    for x in np.arange(-110, 72, 1.5):
        nesne("kutuk", me, (x, 0, float(h(x, 0)) + 0.13))
    cins = {(t, i): agac(RNG, t) for t in ("erguvan", "servi", "cinar") for i in range(2)}
    n = 0
    while n < 300:
        x, y = RNG.uniform(-125, 58), RNG.uniform(-70, 190)
        if abs(y) < 13 or (y < 0 and x > 8):
            continue
        t = ("erguvan", "servi", "cinar", "erguvan")[RNG.integers(4)]
        nesne(t, cins[(t, int(RNG.integers(2)))], (x, y, float(h(x, y)) - 0.2), RNG.random() * TAU, olcek=RNG.uniform(1.0, 1.9))
        n += 1
    ye, tm = yeniceri(None, 0.0, ((0.14, 0.27, 0.95), (0.16, -0.30, 1.96)), 1), tug(3.4)
    for i, (x, y) in enumerate(((56.5, -10.4), (54.4, -9.4), (57.6, -8.8), (52.4, -10.6), (54.8, -11.9), (58.4, -11.4), (50.2, -9.8))):
        nesne("yeniceri", ye, (x, y, float(h(x, y))), 2.2 + 0.2 * (i % 3), KAFTAN[(i * 3) % 8])
    for x, y in ((53.4, -11.4), (56.9, -12.2)):
        nesne("tug", tm, (x, y, float(h(x, y)) - .05), 1.0)
    ca, cb = cadir(), cadir("#EFE6D2", "#B3202A")
    for i, (x, y, s) in enumerate(((40, -17, 1.0), (30, -20.5, 1.35), (21, -16.5, 1.0), (9, -19, 1.2), (-4, -16.8, 1.0), (-14, -20, 1.2), (17, -25, 1.1), (-30, -17.5, 1.1))):
        nesne("cadir", cb if i % 3 else ca, (x, y, float(h(x, y))), 0.4 * i, olcek=s)
    k = Kamera(26)

    def kare(t):
        from mathutils import Vector
        deniz_zamani(t)
        a.guncelle(t)
        b.guncelle(t)
        for o, x in zip(gem, x0):
            gemi_oturt(o, x + v * t, h)
        bpy.context.view_layer.update()
        for (i, c, yon), hl in zip(kol, hal):
            hl.ayarla([tuple(gem[i].matrix_world @ Vector((9.6, 0.5 * yon, 2.5)))] + c.ayarla(t))
        for c in yan:
            c.ayarla(t)
        q = yumusat(t / max(sure, .1) * 0.92 + 0.04)
        k.bak(np.array([93 - 4 * q, -23 + 5 * q, 15.5 + 4.5 * q]) + el_titremesi(t, 0.04), (36, 2.5, 10.5 + 0.8 * q))
    return kare


def _halic_dolu(n, tohum=5):
    r = np.random.default_rng(tohum)
    a, b = Kadirga(yelken_aci=0.75, kizak=False, faz=0.5), Kadirga("k2", yelken_aci=0.9, kizak=False, renk="#1F5B46", faz=1.9)
    gem, yer = [a.kok, b.kok], []
    gem += [(a if i % 2 else b).kopya() for i in range(n - 2)]
    ad = [(-9, 18, 1.45), (13, 4, 1.75), (-24, -8, 1.3), (30, -14, 1.7), (2, -26, 1.5), (-40, 14, 1.4), (46, 14, 1.8)]
    while len(ad) < n:
        p = (r.uniform(-95, 95), r.uniform(-150, -30), r.uniform(1.1, 2.0))
        if all(math.hypot(p[0] - q[0], (p[1] - q[1])) > 17 for q in ad):
            ad.append(p)
    return a, b, list(zip(gem, ad))


def c_surdan(sure):
    """Surun üstündeki muhafızların arkasından: Haliç Osmanlı gemisi dolu."""
    gunduz(150, 24, 6.0, 0.0012, 0.05)
    halic(sehir=False, zincirli=False)
    nesne("sur", sur_duvari(144), (0, 60, 0))
    a, b, gem = _halic_dolu(24)
    me = bizansli(2)
    for x, y, d in ((-1.25, 61.5, 0.10), (0.95, 61.35, -0.14), (3.0, 61.6, -0.25), (-3.3, 61.55, 0.2)):
        nesne("muhafiz", me, (x, y, 9.0), -math.pi / 2 + d, "#4A2C7A" if x != 0.95 else "#8E1B2E")
    k = Kamera(30)

    def kare(t):
        deniz_zamani(t)
        a.guncelle(t)
        b.guncelle(t)
        for i, (o, (x, y, d)) in enumerate(gem):
            yuzen(o, x, y + 0.9 * t, d, t, i * 0.9)
        q = yumusat(t / max(sure, .1) * 0.9 + 0.05)
        k.bak(np.array([0.05, 66.6 - 1.7 * q, 11.75 + 0.15 * q]) + el_titremesi(t, 0.02), (0.6, 20, 2.2 + 0.4 * q))
    return kare


def c_dondu(sure):
    """Muhafızlar önden: ellerini başlarına götürürler."""
    gunduz(238, 26, 5.5, 0.0011, 0.05)
    deniz()
    nesne("sur", sur_duvari(72), (12, 60, 0))
    N = 9
    dur, sok = ((0.20, 0.30, 1.02), (0.22, -0.34, 1.30)), ((0.13, 0.185, 1.70), (0.13, -0.185, 1.70))
    mes = [bizansli(2, False, False, eller=(ara_deger(dur[0], sok[0], p), ara_deger(dur[1], sok[1], p)), egim=-0.10 * p) for p in np.linspace(0, 1, N)]
    ad = []
    for i, (x, y, d, r) in enumerate(((0.0, 61.25, 0.0, "#8E1B2E"), (-1.5, 61.75, 0.15, "#4A2C7A"), (1.55, 61.7, -0.18, "#4A2C7A"), (-3.1, 61.9, 0.2, "#24508C"), (3.2, 61.9, -0.2, "#24508C"))):
        ad.append((nesne("muhafiz", mes[0], (x, y, 9.0), -math.pi / 2 + d, r), 0.10 + 0.16 * abs(x)))
    k = Kamera(33)

    def kare(t):
        for o, g in ad:
            p = float(yumusat((t - g) / 0.35))
            o.data = mes[int(round(p * (N - 1)))]
        q = t / max(sure, .1)
        k.bak(np.array([0.55 - 0.3 * q, 57.6 + 0.55 * q, 10.35 + 0.05 * q]) + el_titremesi(t, 0.018 + 0.02 * math.exp(-abs(t - .3) * 5)), (0.0, 61.3, 10.72))
    return kare


def c_fetih(sure):
    """Kulenin tepesinde dalgalanan sancak, kılıç kaldıran yeniçeriler, arkada Ayasofya."""
    gunduz(222, 25, 6.0, 0.0011, 0.05, esik=0.48, kay=0.12)
    halic(kuzey=False, zincirli=False)
    kx, ky, z = 12.0, 59.5, 15.0
    from yapi import m_altin, m_tahta
    d = Yapi()
    d.boru(np.array([[0, 0, 0], [0, 0, 4], [0, 0, 8.4]]), [0.09, 0.08, 0.06], m_tahta("sap", "#8A5A30", "#4E2C14"), n=12)
    d.kure(0.16, m_altin(), c=(0, 0, 8.5), nu=10, nv=16)
    o = d.nesne("direk")
    o.location = (kx, ky, z)
    b = bayrak("sancak", 5.4, 3.5, 0.0, 1.35)
    b.o.location, b.o.rotation_euler = (kx, ky, z + 6.55), (0, 0, 0.10)
    ye = yeniceri(None, -0.06, ((0.14, 0.27, 0.95), (0.16, -0.30, 1.96)), 2)
    kme = kilic()
    ad = []
    # ikisi mazgalın üstünde, ötekiler kule tabanında
    for x, y, zz, r, dn in ((-1.87, -3.88, 1.25, 0, -1.75), (1.87, -3.88, 1.25, 2, -1.35), (-3.0, -1.2, 0.5, 3, -1.9), (0.7, -1.9, 0.5, 1, -1.5), (3.2, -0.8, 0.5, 4, -1.2)):
        a = nesne("yeniceri", ye, (kx + x, ky + y, z + zz), dn, KAFTAN[r])
        s = nesne("kilic", kme, olcek=1.1)
        s.parent, s.location, s.rotation_euler = a, (0.15, -0.31, 2.03), (0.10, 0.12, 1.35)
        ad.append((a, x * 1.7 + y, z + zz))
    k = Kamera(29)

    def kare(t):
        deniz_zamani(t)
        b.ayarla(t)
        for a, f, zz in ad:
            a.location[2] = zz + 0.05 * abs(math.sin(t * 5.5 + f))
            a.rotation_euler[0] = 0.03 * math.sin(t * 5.5 + f)
        q = t / max(sure, .1)
        ac = math.radians(-105 + 13 * q)
        r = 12.4 - 0.8 * q
        k.bak(np.array([kx + r * math.cos(ac), ky + r * math.sin(ac), z + 0.7 + 1.1 * q]) + el_titremesi(t, 0.02), (kx + 0.9, ky, z + 4.0))
    return kare


CEKIM = {k[2:]: v for k, v in list(globals().items()) if k.startswith("c_")}


def main(cekim=None):
    """cekim: çekim adı → kurucu; verilmezse bu dosyadakiler."""
    cekim = cekim or CEKIM
    ap = argparse.ArgumentParser()
    ap.add_argument("cekim")
    ap.add_argument("cikis")
    ap.add_argument("--sure", type=float, default=2.5)
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--kare", help="yalnız bu kareler (varsa üstüne yazar), ör. 0,30")
    ap.add_argument("--aralik", help="ilk:son kare (son hariç); çizilmiş kareler atlanır, ör. 0:36")
    ap.add_argument("--gen", type=int, default=720)
    ap.add_argument("--ornek", type=int, default=5)
    ap.add_argument("--is", type=int, default=0, dest="isp")
    a = ap.parse_args()
    t0 = time.time()
    temizle()
    render_ayar(a.gen, a.gen * 16 // 9, a.ornek, is_parcacigi=a.isp)
    kare = cekim[a.cekim](a.sure)
    n = max(1, round(a.sure * a.fps))
    ilk, son = (int(x) for x in a.aralik.split(":")) if a.aralik else (0, n)
    liste = [int(x) for x in a.kare.split(",")] if a.kare else range(ilk, son)
    os.makedirs(a.cikis, exist_ok=True)
    print(f"kurulum {time.time() - t0:.1f} sn", flush=True)
    for i in liste:
        yol = os.path.join(a.cikis, f"{a.cekim}_{i:04d}.png")
        if not a.kare and os.path.exists(yol):
            continue
        t1 = time.time()
        kare(i / a.fps)
        bpy.context.scene.cycles.seed = i
        gecici = yol[:-4] + ".yarim.png"         # yarım kalan dosya bitmiş sanılmasın
        bpy.context.scene.render.filepath = gecici
        bpy.ops.render.render(write_still=True)
        os.replace(gecici, yol)
        print(f"{a.cekim} {i + 1}/{n} {time.time() - t1:.1f} sn", flush=True)


if __name__ == "__main__":
    main()
