"""'Yıldırım Güneş'ten 5 kat sıcak' videosunun çekimleri: kollu şimşek ile terleyen güneş, davulcu fırtına bulutu, patlayan hava. Komut düzeni cekimler.py ile aynı."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from antik import bozkir, tabela  # noqa: E402
from cekimler import main  # noqa: E402
from ev import Kisi  # noqa: E402
from firtina import Kronometre, Terazi, Yagmur, Yildirimlar, davul, kasaba, molekul_mesh, semsiye, tokmak  # noqa: E402
from gezegen import gezegen, uzay  # noqa: E402
from karakter import BulutK, GunesK, Simsek, Terler, Yuz, m_saf  # noqa: E402
from kutuphane import _yalniz_kamera, kumas, oda_havasi, yumusat  # noqa: E402
from kutup import Termometre  # noqa: E402
from londra import pantolon  # noqa: E402
from okyanus import kok  # noqa: E402
from ortak import Patlama, Ucusan, gecis, gunes, hale, kivilcim_mesh, m_plastik, m_resim, resimli, sekil3, yazi3, zipla  # noqa: E402
from sahne import Kamera, alan_isigi, el_titremesi  # noqa: E402
from varlik import halka  # noqa: E402
from yapi import TAU, Yapi, ekle, malzeme, rot, srgb, tas  # noqa: E402

ON = -math.pi / 2


# ---------------------------------------------------------------- ortak
def gok(ad, guc=.95, y=30, z=7.4, en=40):
    g = resimli("gok", en, en * 1400 / 1100, m_resim(ad, 1, isima=guc))
    g.location = (0, y, z)
    return _yalniz_kamera(g)


def isinli_fon(r1, r2, merkez=(0, 2.6, 1.2), n=14, R=6.0):
    """Ortadan yayılan iki renkli ışın deseni; döndürülebilir kök verir."""
    k = kok("fon")
    y = Yapi()
    for i in range(2 * n):
        a, b = TAU * i / (2 * n), TAU * (i + 1) / (2 * n)
        y.ucgen(np.array([(0, 0, 0), (R * math.cos(a), 0, R * math.sin(a)), (R * math.cos(b), 0, R * math.sin(b))]), np.array([(0, 2, 1)]), m_saf((r1, r2)[i % 2], 1.0))
    _yalniz_kamera(y.nesne("isinlar", 0)).parent = k
    k.location = merkez
    return k


def cakis(t, anlar, son=8.0):
    """Şimşek çakması parlaklığı: titreyerek söner (0-1)."""
    g = 0.0
    for a in anlar:
        u = t - a
        if u >= 0:
            g = max(g, math.exp(-son * u) * (.70 + .30 * math.cos(95 * u)))
    return g


class Ortam:
    """Çakınca aydınlanan ortam ışığı."""

    def __init__(self, renk, guc, sis, yog, encok=.4):
        oda_havasi(renk, guc, sis, yog, encok)
        w = bpy.context.scene.world
        self.b, self.g = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"), guc

    def ayarla(self, c, kat=2.2):
        self.b.inputs["Strength"].default_value = self.g * (1 + kat * c)


def kirp(t, f=0.0, ara=1.7):
    p = (t + f) % ara
    return 1 - max(0, 1 - abs(p - ara / 2) / .07)


class Kiv:
    """İki nokta arasında çıtırdayan küçük şimşekler."""

    def __init__(self, p, q, kalin=.010, adet=5, tohum=0, **kw):
        self.y = Yildirimlar(p, q, adet, tohum, kalin=kalin, dal=kw.pop("dal", 3), sap=kw.pop("sap", .13), **kw)

    def ayarla(self, t, a, b):
        self.y.ayarla(a <= t < b, int(t * 16))


# ---------------------------------------------------------------- açılış
def c_kanca(sure):
    """Şimşek ile güneş karşı karşıya: şimşek çarpınca güneş terliyor."""
    oda_havasi("#FFFFFF", .62, "#FFFFFF", .001, .1)
    Z = [(.18, 4.6), (-.16, 1.95), (.20, 2.05), (-.12, .85), (.16, .95), (-.30, -2.6)]          # kırık sınır
    for k, (r, x) in enumerate((("#3437A8", -4), ("#FF8A24", 4))):
        P = np.array([(x, 4.6)] + Z + [(x, -2.6)]) if x < 0 else np.array([(x, 4.6)] + Z + [(x, -2.6)])[::-1]
        _yalniz_kamera(sekil3([P], m_saf(r, .92), .02, .001)).location = (0, 2.2, 0)
    y = Yapi()
    Q = np.array([(a, 2.17, b) for a, b in Z], float)
    for a, b in zip(Q, Q[1:]):
        y.boru(np.array([a, (a + b) / 2, b]), .034, m_saf("#FFFFFF", 1.3), n=8)
        y.kure(.034, m_saf("#FFFFFF", 1.3), c=b, nu=8, nv=12)
    _yalniz_kamera(y.nesne("sinir", 60))
    s, g = Simsek(1.06), GunesK(.285)
    VUR = .62
    kv = Kiv((-.04, -.30, 1.40), (.26, -.32, 1.30), .012, 5, 3, sap=.16)
    cv = [Kiv((-.86, .35, 1.75 - .5 * i), (-.60, .30, 1.45 - .4 * i), .008, 4, 20 + 5 * i, dal=2) for i in range(2)]
    tr = Terler(g.kok, [(-.20, -.10, .17), (.20, -.10, .17)], .034)
    pt = Patlama([kivilcim_mesh(.012, "#FFF3A0", 2.0)], 34, (.27, -.32, 1.30), (.7, 1.9), (0, -.6, .3), 1.4, 2.4, 1.8, sure=.7)
    ha = hale(.34, "#FFFFFF", 1.2, 1.6)
    ha.location = (.27, -.36, 1.30)
    alan_isigi((-1.5, -2.8, 2.4), (0, 0, 1.2), 74, 1.1, "#FFFFFF")
    alan_isigi((1.9, -1.6, .8), (0, 0, 1.1), 26, .9, "#FFD9A0")
    c = Kamera(35)

    def kare(t):
        k = gecis(t, VUR, VUR + .10)
        z = abs(math.sin(8.5 * t))
        s.kok.location, s.kok.rotation_euler = (-.385, -.12, .62 + .03 * z), (0, .05 * math.sin(4.2 * t) + .10 * k * math.exp(-4 * max(0, t - VUR)), 0)
        s.yuz.ayarla(1.0 * kirp(t, .3), (.62, .0), 1.0, .22 + .45 * k, .1, .55, dis=True)
        s.kollar((-.46, -.10, .28), (.56 - .10 * (1 - k), -.16, .60 + .16 * k), (-.10, 0, .02), (.0, 0, -.05), "yumruk", "isaret")
        tit = .012 * math.sin(70 * t) * k
        g.kok.location = (.46 + .04 * k + tit, 0, 1.22 + .02 * math.sin(6 * t))
        g.kok.rotation_euler = (0, .10 * k, 0)
        g.ayarla(t, .8, 1 - .08 * k)
        g.yuz.ayarla(1.0 + .45 * k, (-.70, .05), .8 - 1.7 * k, .06 + .60 * k, .2 + .8 * k, .35 * (1 - k) - .7 * k)
        q = 1 - k
        g.kol.ayarla([((-.24, -.02, -.10), (-.30 + .06 * k, -.30, -.18 + .22 * k), (-.06, 0, -.04)), ((.24, -.02, -.10), (.36, -.20, -.22 * q + .16 * k), (.08, 0, -.02))])
        tr.ayarla(t, k)
        kv.ayarla(t, VUR, VUR + .42)
        for i, q_ in enumerate(cv):
            q_.y.ayarla(math.sin(11 * t + 2.1 * i) > .1, int(t * 16) + i)
        pt.ayarla(t - VUR)
        u = max(1e-4, cakis(t, (VUR,), 5) * 1.3)
        ha.scale = (u,) * 3
        w = yumusat(t / sure)
        b = math.exp(-7 * (t - VUR)) if t > VUR else 0
        c.bak(np.array([.05 - .06 * w, -3.12 + .20 * w, 1.22]) + el_titremesi(t, .008) + [.02 * b * math.sin(80 * t), 0, .02 * b * math.sin(97 * t)], (.02, 0, 1.06))
    return kare


# ---------------------------------------------------------------- terazi
def c_bes(sure):
    """Terazide bir şimşek, karşısına beş güneş."""
    oda_havasi("#FFFFFF", .60, "#FFFFFF", .001, .1)
    fon = isinli_fon("#7B3FE4", "#6A2FD0", (0, 2.6, 1.3))
    T = Terazi(1.62, .50, .33, .60)
    s = Simsek(.60)
    s.kok.parent, s.kok.location = T.sol, (.02, -.02, -.60)
    G = []
    for i, (x, z) in enumerate(((-.19, .115), (.0, .10), (.19, .115), (-.10, .29), (.10, .29))):
        q = GunesK(.088, kollu=False)
        q.kok.parent = T.sag
        q.yuz.ayarla(1.0, (-.7, .2), .9, .35, .4)
        G.append((q, x, z - .60, .12 + .14 * i))
    kv = Patlama([kivilcim_mesh(.011, "#FFE27A", 2.0)], 30, (0, -.1, 1.45), (.8, 2.0), (0, -.5, .8), 1.5, 2.0, 1.6, sure=.8)
    alan_isigi((-1.5, -2.8, 2.6), (0, 0, 1.2), 84, 1.1, "#FFFFFF")
    alan_isigi((1.9, -1.4, 1.0), (0, 0, 1.1), 28, .9, "#E0C8FF")
    c = Kamera(35)

    def kare(t):
        fon.rotation_euler.y = .25 * t
        a = -.36
        for i, (q, x, z, f) in enumerate(G):
            u = np.clip((t - f) / .11, 0, 1)
            q.kok.location, q.kok.scale = (x, -.02 - .05 * (i > 2), z + 1.5 * (1 - u) ** 2), (1 if t > f else 1e-4,) * 3
            q.ayarla(t + i)
            if t > f + .10:
                v = t - f - .10
                a += .072 * (1 - math.exp(-14 * v) * math.cos(30 * v))
        T.ayarla(a)
        kv.ayarla(t - .80)
        k = gecis(t, .72, .86)
        s.kok.rotation_euler = (0, .06 * math.sin(7 * t), 0)
        s.yuz.ayarla(1.05 * kirp(t, .5), (.75 * (1 - k), .15), 1.0, .2 + .5 * k, .5)
        s.kollar((-.46, -.10, .30 + .55 * k), (.52, -.10, .32 + .53 * k), (-.08, 0, 0), (.08, 0, 0), "yumruk" if k < .5 else "acik", "yumruk" if k < .5 else "acik")
        w = yumusat(t / sure)
        c.bak(np.array([.06 - .12 * w, -3.45 + .25 * w, 1.42]) + el_titremesi(t, .008), (0, 0, 1.20))
    return kare


# ---------------------------------------------------------------- kasaba
def c_hava(sure):
    """Gece kasabasında yıldırım kuledeki paratonere düşüyor."""
    ort = Ortam("#6A78D8", .40, "#2A2F6E", .010, .5)
    gok("firtina_gece", 1.05, 44, 15, 58)
    bozkir(80, -10, 50, .2, 3, "#2E3A6A", 40)
    kasaba()
    gunes((.4, .7, -.6), .9, "#9FB4FF", .03)
    A1, A2 = .22, .98
    y1 = Yildirimlar((-1.6, 7.0, 14.5), (0, 7.0, 6.42), 4, 5, kalin=.075, dal=8)
    y2 = Yildirimlar((2.2, 7.0, 14.5), (0, 7.0, 6.42), 4, 15, kalin=.085, dal=9)
    ha = hale(2.3, "#BFD4FF", 1.2, 1.7)
    ha.location = (0, 6.5, 6.4)
    kv = [Patlama([kivilcim_mesh(.035, "#FFF1B0", 2.4)], 40, (0, 6.6, 6.4), (2.0, 5.5), (0, -.3, .5), 1.4, 5.0, 1.2, sure=1.0, tohum=i) for i in range(2)]
    yg = Yagmur(150, (0, -1, 5.6), (4.6, 4.0, 7.5), 16, .10, .55, .012)
    l = alan_isigi((0, 3.0, 9.0), (0, 7, 3), 1, 2.4, "#CFE0FF")
    c = Kamera(35)

    def kare(t):
        p = cakis(t, (A1, A2), 5.0)
        ort.ayarla(p, 2.6)
        l.data.energy = 1 + 1500 * p
        y1.ayarla(A1 <= t < A1 + .34 or A1 + .40 <= t < A1 + .46, int(t * 15))
        y2.ayarla(A2 <= t < A2 + .40, int(t * 15))
        ha.scale = (max(1e-4, .25 + 1.1 * p) if p > .02 else 1e-4,) * 3
        for q, a in zip(kv, (A1, A2)):
            q.ayarla(t - a)
        yg.ayarla(t)
        w = yumusat(t / sure)
        b = sum(math.exp(-6 * (t - a)) for a in (A1, A2) if t > a)
        c.bak(np.array([.5 - .9 * w, -7.2 + 1.2 * w, 3.0]) + el_titremesi(t, .02) + [.10 * b * math.sin(70 * t), 0, .10 * b * math.sin(83 * t)], (0, 7.0, 5.75))
    return kare


# ---------------------------------------------------------------- 30.000
def c_otuzbin(sure):
    """Termometre dayanamayıp patlıyor."""
    oda_havasi("#FFFFFF", .58, "#FFFFFF", .001, .1)
    fon = isinli_fon("#FF5A36", "#F0442A", (0, 2.6, 1.25))
    TM = Termometre(1.25, "#D9101F")
    TM.kok.location = (.40, 0, .42)
    s = Simsek(.98)
    PAT = .78
    m = [kivilcim_mesh(.030, "#FF2E3E", .9), kivilcim_mesh(.018, "#FF6A4A", .9)]
    fs = [Patlama(m, 60, (.40, .16, 1.62), (1.6, 4.2), (0, .55, 1), .50, 7.0, .4, sure=1.3, tohum=i) for i in range(2)]
    cm = Patlama([kivilcim_mesh(.014, "#FFFFFF", 1.4)], 40, (.40, .10, 1.60), (1.4, 3.4), (0, .5, .7), 1.2, 5, .8, sure=.9)
    kv = Kiv((-.02, -.18, 1.32), (.30, -.10, 1.05), .010, 5, 40, sap=.15)
    ha = hale(.8, "#FFE6B0", 1.1, 1.6)
    ha.location = (.40, .12, 1.62)
    alan_isigi((-1.5, -2.8, 2.6), (0, 0, 1.2), 80, 1.1, "#FFFFFF")
    alan_isigi((1.9, -1.4, 1.0), (0, 0, 1.1), 26, .9, "#FFE0B0")
    c = Kamera(35)

    def kare(t):
        fon.rotation_euler.y = -.3 * t
        q = min(1.0, (t / PAT) ** 1.4)
        TM.ayarla(q if t < PAT else 1.0)
        sars = .010 * q * (1 + 1.6 * (t > PAT) * math.exp(-3 * max(0, t - PAT)))
        TM.kok.location = (.40 + sars * math.sin(75 * t), 0, .42 + sars * math.sin(91 * t))
        TM.kok.rotation_euler = (0, .02 * math.sin(60 * t) * q, 0)
        k = gecis(t, PAT, PAT + .10)
        z = abs(math.sin(9 * t))
        s.kok.location, s.kok.rotation_euler = (-.37, -.10, .56 + (.03 + .07 * k) * z), (0, .06 * math.sin(5 * t), 0)
        s.yuz.ayarla(1.0 if k < .5 else 1.25, (.7, .15 + .4 * k), 1.0, .15 + .65 * k, .2 + .8 * k, .5 * (1 - k), dis=k < .5)
        s.kollar((-.46, -.10, .30 + .62 * k), (.54, -.14, .66 + .28 * k), (-.08, 0, 0), (.04, 0, -.04), "yumruk" if k < .5 else "acik", "isaret" if k < .5 else "acik")
        kv.ayarla(t, .10, PAT)
        for i, f in enumerate(fs):
            f.ayarla(t - PAT - .22 * i)
        cm.ayarla(t - PAT)
        p = cakis(t, (PAT,), 3.0)
        ha.scale = (max(1e-4, 1.3 * p),) * 3
        w = yumusat(t / sure)
        b = math.exp(-5 * (t - PAT)) if t > PAT else 0
        c.bak(np.array([.05 - .08 * w, -3.32 + .20 * w - .06 * b, 1.30]) + el_titremesi(t, .008) + [.025 * b * math.sin(80 * t), 0, .025 * b * math.sin(97 * t)], (0, 0, 1.17))
    return kare


# ---------------------------------------------------------------- güneş
def c_gunes(sure):
    """Uzayda güneş gözlüklü, kendinden emin güneş; Dünya çevresinde dönüyor."""
    uzay()
    g = GunesK(.44)
    ay, dk = gezegen("dunya", .105)
    hl = hale(1.05, "#FFB03A", .75, 1.7)
    hl.location = (0, .30, 1.30)
    kv = Ucusan([kivilcim_mesh(.012, "#FFD27A", 1.8)], 40, (0, 0, 1.3), (.8, .4, .8), (.6, 1.6), .4, 5, .3)
    alan_isigi((-1.6, -3.0, 2.6), (0, 0, 1.2), 70, 1.2, "#FFFFFF")
    c = Kamera(35)

    def kare(t):
        k = gecis(t, .85, 1.05)
        g.ayarla(t, .7)
        g.kok.location, g.kok.rotation_euler = (0, 0, 1.28 + .025 * math.sin(5 * t)), (0, .08 * math.sin(3.6 * t), 0)
        g.yuz.ayarla(1.0, (0, 0), 1.0, .0 if k < .3 else .40 * k, .5 + .3 * k, .2, gozluk="#1A1C28", dis=True)
        g.kol.ayarla([((-.38, -.02, -.12), (-.56, -.18, -.30 + .10 * k), (-.10, 0, .04), "yumruk"), ((.38, -.02, -.12), (.56, -.22, .10 + .06 * math.sin(9 * t)), (.10, 0, -.10), "isaret")])
        a = 2.4 + 2.1 * t
        ay.location = (.86 * math.cos(a), .62 * math.sin(a), 1.25 + .22 * math.sin(a))
        dk.rotation_euler = (0, 0, 2.5 * t)
        hl.scale = (1 + .04 * math.sin(7 * t),) * 3
        kv.ayarla(t)
        w = yumusat(t / sure)
        c.bak(np.array([.10 - .20 * w, -3.05 + .30 * w, 1.24]) + el_titremesi(t, .008), (0, 0, 1.17))
    return kare


def c_besbin(sure):
    """Güneş kendi termometresine bakıp bozuluyor; şimşek yandan gülüyor."""
    uzay()
    g = GunesK(.31)
    TM = Termometre(.80, "#D9101F")
    s = Simsek(.80)
    tr = Terler(g.kok, [(-.22, -.12, .18), (.22, -.12, .18)], .034)
    hl = hale(.9, "#FFB03A", .6, 1.7)
    hl.location = (.34, .30, 1.30)
    alan_isigi((-1.6, -3.0, 2.6), (0, 0, 1.2), 84, 1.2, "#FFFFFF")
    alan_isigi((2.0, -1.4, 1.2), (.2, 0, 1.1), 24, .9, "#FFD9A0")
    c = Kamera(35)

    def kare(t):
        k = gecis(t, .30, .55)
        m = 1 - (1 - gecis(t, .55, .85)) ** 2
        g.ayarla(t, .5, 1 - .09 * k)
        g.kok.location, g.kok.rotation_euler = (.43, 0, 1.30 - .05 * k + .012 * math.sin(5 * t)), (0, .10 * k + .02 * math.sin(4 * t), 0)
        g.yuz.ayarla(1.05 - .15 * k, (-.75, -.45 + .25 * k), .7 - 1.6 * k, .0 if k < .6 else .16, .4, -.75 * k)
        g.kol.ayarla([((-.27, -.02, -.10), (-.34, -.26, -.08), (-.05, 0, -.05), "yumruk"), ((.27, -.02, -.10), (.28, -.24, -.27), (.09, 0, .0))])
        TM.kok.location, TM.kok.rotation_euler = (.045, -.32, .76 - .03 * k), (0, -.05 + .02 * math.sin(6 * t), 0)
        TM.ayarla(.183 * min(1, t / .35) * (1 + .06 * math.sin(20 * t) * math.exp(-3 * t)))
        z = abs(math.sin(12 * t))
        s.kok.location, s.kok.rotation_euler = (-1.30 + .83 * m, -.05, .72 + .03 * z * m), (0, .16 * m + .05 * math.sin(12 * t) * m, 0)
        s.yuz.ayarla(.45 if m > .8 else 1.0, (.8, .1), 1.0, .55 + .25 * z, .5, 0, dis=True)
        s.kollar((-.40, -.14, .30), (.43, -.42, .74 + .04 * z), (-.08, 0, 0), (.04, -.06, -.08), "acik", "isaret")
        tr.ayarla(t, k)
        w = yumusat(t / sure)
        c.bak(np.array([.06 - .08 * w, -3.12 + .20 * w, 1.26]) + el_titremesi(t, .008), (.0, 0, 1.15))
    return kare


# ---------------------------------------------------------------- hava patlıyor
def c_genisle(sure):
    """Sakin hava molekülleri; ortalarından yıldırım geçince kızarıp savruluyorlar."""
    ort = Ortam("#B8D4FF", .60, "#3D63C8", .004, .3)
    fon = isinli_fon("#2C50C4", "#2342AC", (0, 6, 1.15), 14, 9)
    AN = 1.00
    r = np.random.default_rng(7)
    A, B, M = molekul_mesh(.070, "#6FC3FF"), molekul_mesh(.070, "#FF5A3A"), []
    P = []
    while len(P) < 64:                                          # birbirine değmeyen rastgele dizilim
        p = np.array([r.uniform(-.98, .98), r.uniform(-.8, 1.6), r.uniform(-.2, 2.6)])
        if all(np.linalg.norm((p - q) * [1, .8, 1]) > .25 for q in P):
            P.append(p)
    for p in P:
        a, b = (ekle(bpy.data.objects.new("mol", m)) for m in (A, B))
        d = p - [0, .2, p[2] * .55 + .55]
        M.append((a, b, p, d / np.linalg.norm(d), r.uniform(2.2, 4.2), r.uniform(0, TAU), r.uniform(-1, 1, 3)))
    yl = Yildirimlar((-.12, .3, 3.2), (.06, .3, -.9), 5, 60, kalin=.034, dal=7, sap=.07)
    hk = []
    for i in range(5):                                          # şok dalgası halkaları
        y = Yapi()
        halka(y, 1, 1, 0, .022, m_saf("#FFF0C0", 1.2), n=80, m=8)
        o = _yalniz_kamera(y.nesne("dalga", 50))
        o.rotation_euler = (math.pi / 2 - .35, 0, 0)
        hk.append(o)
    ha = hale(1.7, "#FFD9A0", 1.2, 1.4)
    ha.location = (0, .5, 1.15)
    kv = Patlama([kivilcim_mesh(.014, "#FFE9A0", 2.2)], 80, (0, .2, 1.15), (2.0, 6.0), (0, -.6, 0), 2.6, .5, 1.2, sure=1.1)
    alan_isigi((-1.6, -3.0, 2.8), (0, 0, 1.2), 86, 1.3, "#FFFFFF")
    c = Kamera(35)

    def kare(t):
        u = max(0, t - AN)
        for a, b, p, d, h, f, w in M:
            n = p + [.02 * math.sin(3 * t + f), 0, .025 * math.sin(4 * t + 2 * f)]
            if u > 0:
                n = n + d * h * ((1 - math.exp(-6 * u)) * .17 + .13 * u)
            for o, ac in ((a, u <= .03), (b, u > .03)):
                o.location = n
                o.rotation_euler = (w[0] * 3 * u, .35 * math.sin(2 * t + f) + w[1] * 4 * u, w[2] * 2 * u)
                o.scale = ((1 + .35 * min(1, u * 6)) if ac else 1e-4,) * 3
        yl.ayarla(0 < u < .40 or .52 < u < .74 or .86 < u < 1.10 or 1.24 < u, int(t * 16))
        p = cakis(t, (AN, AN + .52, AN + .86, AN + 1.24), 2.6)
        ort.ayarla(p, .8)
        fon.rotation_euler.y = .2 * t
        for i, o in enumerate(hk):
            v = u - (0, .07, .52, .59, .86)[i]
            o.location = (0, .2, 1.15)
            o.scale = (max(1e-4, 3.4 * (1 - math.exp(-3.4 * v))) if 0 < v < .9 else 1e-4,) * 3
        ha.scale = (max(1e-4, 1.25 * p),) * 3
        kv.ayarla(u if u > 0 else -1)
        w = yumusat(t / sure)
        s = math.exp(-4 * u) if u > 0 else 0
        c.bak(np.array([.10 - .15 * w, -2.75 + .25 * gecis(t, 0, AN) - .75 * (1 - math.exp(-4 * u)), 1.25]) + el_titremesi(t, .008) + [.035 * s * math.sin(80 * t), 0, .035 * s * math.sin(97 * t)], (0, 0, 1.15))
    return kare


# ---------------------------------------------------------------- gök gürültüsü
def c_gok(sure):
    """Fırtına bulutu davul çalıyor: güm güm."""
    ort = Ortam("#8C98E8", .55, "#2F3576", .010, .4)
    gok("firtina_gece", 1.05)
    b = BulutK(.66)
    dv = davul(.33, .30)
    dv.parent = b.kok
    b.yuz.o.location.z += .055
    T = [tokmak(.40) for _ in range(2)]
    for o in T:
        o.parent = b.kok
    VUR = [(.30 + .26 * i, i % 2) for i in range(8)]
    hk = []
    for i in range(8):
        y = Yapi()
        halka(y, 1, 1, 0, .013, m_saf(("#FFE27A", "#8FC2FF")[i % 2], 1.1), n=70, m=8)
        o = _yalniz_kamera(y.nesne("ses", 50))
        o.rotation_euler = (math.pi / 2, 0, 0)
        hk.append(o)
    kv = [Yildirimlar((s * .52, .1, 1.05), (s * .78, .0, .10), 4, 80 + 7 * i, kalin=.022, dal=4) for i, s in enumerate((-1, 1))]
    yg = Yagmur(110, (0, .4, 1.2), (1.4, 1.4, 1.9), 6.5, .08)
    alan_isigi((-1.6, -3.0, 2.8), (0, 0, 1.3), 92, 1.2, "#FFFFFF")
    alan_isigi((2.0, -1.0, 1.0), (0, 0, 1.2), 34, .9, "#FFD0E8")
    c = Kamera(35)

    def kare(t):
        v = [max([math.exp(-13 * (t - a)) for a, k in VUR if k == s and t >= a] or [0]) for s in (0, 1)]       # vuruş geri tepmesi
        h = [min([a - t for a, k in VUR if k == s and a >= t] or [.5]) for s in (0, 1)]                      # vuruşa kalan süre
        son = max(v)
        b.kok.location = (0, .1, 1.62 + .02 * math.sin(4 * t) - .03 * son)
        b.kok.scale = (1 + .04 * son, 1, 1 - .05 * son)
        b.yuz.ayarla(1.05 if son < .5 else .35, (0, -.25), 1.0, .30 + .55 * son, .1, .8, dis=True)
        dv.location, dv.rotation_euler, dv.scale = (0, -.60, -.50), (-.62, 0, 0), (1 + .05 * son,) * 3
        E = []
        for i, s in enumerate((-1, 1)):
            q = float(np.clip(h[i] / .13, 0, 1))                # 0: deriye değiyor
            el = np.array([s * (.46 + .06 * q), -.80, -.20 + .20 * q])
            uc = np.array([s * (.11 + .24 * q), -.80 - .16 * q, -.36 + .52 * q])
            d = uc - el
            d /= np.linalg.norm(d)
            T[i].location = el
            T[i].rotation_mode = "QUATERNION"
            from mathutils import Vector
            T[i].rotation_quaternion = Vector(d).to_track_quat("Z", "Y")
            E.append(((s * .44, -.10, -.06), el, (s * .10, -.05, -.08), "yumruk"))
        b.kol.ayarla(E)
        for i, (o, (a, k)) in enumerate(zip(hk, VUR)):
            u = t - a
            o.location = (0, -.85 + .25 * u, 1.14)
            o.scale = (.36 + 1.5 * u,) * 3 if 0 <= u < .55 else (1e-4,) * 3
        for i, y in enumerate(kv):
            y.ayarla(v[i] > .25, int(t * 16))
        ort.ayarla(son, .9)
        yg.ayarla(t)
        w = yumusat(t / sure)
        c.bak(np.array([.08 - .16 * w, -3.35 + .25 * w, 1.42]) + el_titremesi(t, .008) + [.018 * son * math.sin(80 * t), 0, .022 * son * math.sin(97 * t)], (0, 0, 1.28))
    return kare


# ---------------------------------------------------------------- saniyeleri say
def yagmurluklu(yer, olcek, poz, don=ON):
    k = Kisi(yer, don, olcek, poz, giysi=kumas("#FFC21E", .45), sac="#3A2414", etek=False)
    pantolon("#2C3E7A", "#D8352B", .152).parent = k.o
    return k


def c_say(sure):
    """Şemsiyeli çocuk, şimşek çakınca parmağıyla saniyeleri sayıyor."""
    ort = Ortam("#A8A2E8", .55, "#7A66B0", .010, .4)
    gok("firtina_aksam", 1.0)
    bozkir(70, -8, 34, .5, 5, "#5E7A4A", 5, 26)
    CAK = .10
    yl = Yildirimlar((1.6, 14, 12.5), (2.4, 14, 1.2), 4, 90, kalin=.085, dal=8)
    ha = hale(2.6, "#CFE0FF", 1.0, 1.6)
    ha.location = (2.0, 13.8, 5.0)
    SAY = (.58, .90, 1.22)

    def poz(t):
        n = sum(t >= a for a in SAY)
        z = max([math.exp(-9 * (t - a)) for a in SAY if t >= a] or [0])
        return dict(eller=((.34, .16, 1.42), (.38, -.20, 1.36 + .08 * z)), parmak=(False, True), goz=1.35 if t < .40 else 1.05, bak=(-.55 if n else .5, .1 if n else .5), agiz=.62 if t < .40 else .12 + .35 * z, gul=-.2 if t < .4 else .8, kas=.8 if t < .4 else .35, bas=((.25 if t < .4 else -.14), .02))
    a = yagmurluklu((0, 0, 0), 1.0, poz)
    s = semsiye(.66, .72)
    s.parent = a.o
    R = []
    for i, (n, r) in enumerate((("1", "#FF4D5E"), ("2", "#3EC6FF"), ("3", "#FFC22E"))):
        o = yazi3(n, .46, m_plastik("sayi" + r, r, .3, isima=.25), .09, .014, kenar=m_plastik("sayi_k", "#FFFFFF", .4))
        R.append((o, (-.50, -.40, 1.80), SAY[i]))
    yg = Yagmur(110, (0, .6, 1.4), (1.3, 1.6, 1.9), 6.5, .08)
    alan_isigi((-1.5, -2.8, 2.4), (0, 0, 1.4), 88, 1.1, "#FFFFFF")
    alan_isigi((1.8, -1.0, 1.8), (0, 0, 1.4), 30, .9, "#FFC0A0")
    c = Kamera(35)

    def kare(t):
        p = cakis(t, (CAK,), 4.0)
        ort.ayarla(p, 1.4)
        yl.ayarla(CAK <= t < CAK + .30, int(t * 16))
        ha.scale = (max(1e-4, 1.2 * p),) * 3
        a.ayarla(t)
        s.location, s.rotation_euler = (.36, .17, 1.44), (-.06 + .03 * math.sin(4 * t), .10, 0)
        for i, (o, y_, f) in enumerate(R):
            son = i + 1 < len(R) and t >= R[i + 1][2]
            q = zipla(t - f) if t >= f and not son else 0
            o.location, o.scale = y_, (max(1e-4, q),) * 3
            o.rotation_euler = (0, .12 * math.sin(6 * t), 0)
        yg.ayarla(t)
        w = yumusat(t / sure)
        c.bak(np.array([.06 - .12 * w, -2.75 + .22 * w, 1.62]) + el_titremesi(t, .007), (-.02, 0, 1.55))
    return kare


def c_bol(sure):
    """Kronometre 9 saniyede duruyor: 9 ÷ 3."""
    oda_havasi("#FFFFFF", .60, "#FFFFFF", .001, .1)
    fon = isinli_fon("#19B6A2", "#12A392", (0, 2.6, 1.45))
    K = Kronometre(.30)
    S = []
    for i, (m, r, x, f) in enumerate((("9", "#FFC22E", -.40, .10), ("÷", "#FFFFFF", .0, .34), ("3", "#FF5A5F", .40, .52))):
        o = yazi3(m, .50, m_plastik("bol" + r, r, .3, isima=.25), .10, .016, kenar=m_plastik("bol_k", "#0C5F58", .4))
        S.append((o, x, f, 1.5 if m == "÷" else 1))
    kv = Patlama([kivilcim_mesh(.012, "#FFF3A0", 2.0)], 40, (.40, -.3, 1.02), (.8, 2.0), (0, -.5, .6), 1.4, 2.4, 1.6, sure=.8)
    alan_isigi((-1.5, -2.8, 2.6), (0, 0, 1.2), 84, 1.1, "#FFFFFF")
    alan_isigi((1.9, -1.4, 1.0), (0, 0, 1.1), 26, .9, "#D0FFF4")
    c = Kamera(35)

    def kare(t):
        fon.rotation_euler.y = .3 * t
        K.ayarla(9 * min(1, t / .30))
        q = 1 + .06 * math.exp(-8 * max(0, t - .30)) * math.cos(40 * t) * (t > .3)
        K.kok.location, K.kok.scale, K.kok.rotation_euler = (0, 0, 1.66), (q,) * 3, (0, .04 * math.sin(45 * t) * (t < .32), .15 * math.sin(3 * t))
        for o, x, f, b in S:
            q = zipla(t - f) if t >= f else 0
            o.location, o.scale = (x, -.32, 1.06 + .02 * math.sin(6 * t + 5 * x)), (max(1e-4, b * q),) * 3
            o.rotation_euler = (0, .07 * math.sin(5 * t + 4 * x), 0)
        kv.ayarla(t - .56)
        w = yumusat(t / sure)
        c.bak(np.array([.08 - .16 * w, -2.95 + .25 * w, 1.40]) + el_titremesi(t, .007), (0, 0, 1.24))
    return kare


# ---------------------------------------------------------------- fırtına nerede
def yol(en=1.5):
    y = Yapi()
    y.kutu((-en / 2, -8, -.05), (en / 2, 40, .012), malzeme("yol", srgb("#4A4C66"), .9, leke=.12), .002)
    for i in range(24):
        y.kutu((-.045, -6 + 1.6 * i, .010), (.045, -5.2 + 1.6 * i, .018), m_plastik("serit", "#FFE9B0", .7, isima=.10), .002)
    return y.nesne("yol", 20)


def c_uzak(sure):
    """Şemsiyeli çocuk uzaktaki fırtınaya bakıyor; yol kenarında 1, 2, 3 km tabelaları."""
    ort = Ortam("#A8A2E8", .58, "#8A74BC", .008, .4)
    gok("firtina_aksam", 1.0, 40, 12.5, 52)
    bozkir(90, -8, 38, .8, 5, "#6E8E50", 6, 20)
    yol()
    T = []
    for i, (x, y_, b) in enumerate(((.80, 1.6, 1.0), (-1.02, 4.4, 1.85), (1.10, 7.6, 1.6))):
        o = tabela(f"{i + 1} KM", None, .92, .42, ("#2F86D8", "#2F9E6A", "#E8283C")[i], "#FFFFFF")
        T.append((o, x, y_, b, .06 + .17 * i))
    b = BulutK(1.9, kollu=False)
    b.kok.location = (.15, 15.5, 6.6)
    b.yuz.ayarla(1.0, (0, -.5), -.4, 0, .1, .8)
    yl = Yildirimlar((.0, 14.6, 5.6), (.5, 14.6, .3), 5, 110, kalin=.075, dal=6)
    ha = hale(2.4, "#CFE0FF", 1.0, 1.6)
    ha.location = (.3, 14.4, 3.2)

    def poz(t):
        return dict(eller=((.34, .16, 1.42), (.24, -.12, 1.74 + .01 * math.sin(9 * t))), bas=(.08 * math.sin(3 * t), .02))
    a = yagmurluklu((-.34, -.55, -.35), .78, poz, math.pi / 2)
    s = semsiye(.60, .72)
    s.parent = a.o
    gunes((.5, .6, -.5), 1.8, "#FFC0A8", .03)
    alan_isigi((-1.8, -4.2, 3.0), (0, 1, 1.0), 150, 1.4, "#FFE8D8")
    c = Kamera(35)

    def kare(t):
        CAKLAR = (.10, .66, 1.08)
        p = cakis(t, CAKLAR, 6.0)
        ort.ayarla(p, 1.0)
        yl.ayarla(any(q <= t < q + .24 for q in CAKLAR), int(t * 16))
        ha.scale = (max(1e-4, 1.1 * p),) * 3
        b.kok.scale = (1 + .02 * math.sin(5 * t), 1, 1 + .02 * math.cos(5 * t))
        a.ayarla(t)
        s.location, s.rotation_euler = (.36, .17, 1.44), (.06 + .03 * math.sin(4 * t), .06, 0)
        for o, x, y_, k, f in T:
            q = zipla(t - f) if t >= f else 0
            o.location, o.scale = (x, y_, 0), (max(1e-4, k * q),) * 3
        w = yumusat(t / sure)
        c.bak(np.array([.10 - .14 * w, -3.7 + .35 * w, 1.75]) + el_titremesi(t, .009), (.02, 2.0, 1.78))
    return kare


def c_son(sure):
    """3 km tabelası: arkasında bulut, şimşek ve güneş kafa uzatıyor."""
    ort = Ortam("#B8B0F0", .60, "#8A74BC", .008, .3)
    gok("firtina_aksam", 1.0)
    bozkir(70, -8, 34, .5, 5, "#6E8E50", 5, 0)
    tb = tabela("3 KM", None, 1.10, .50, "#E8283C", "#FFFFFF")
    b, s, g = BulutK(.62, kollu=False), Simsek(.72), GunesK(.24)
    kv = Kiv((-.62, -.05, 1.22), (-.80, -.05, .55), .014, 5, 130)
    pt = Patlama([kivilcim_mesh(.012, "#FFF3A0", 2.0)], 36, (0, -.2, 1.45), (.9, 2.4), (0, -.5, .8), 1.4, 2.6, 1.4, sure=.9)
    yg = Yagmur(60, (0, .8, 1.2), (1.3, 1.0, 1.9), 6.0, .08)
    alan_isigi((-1.6, -3.0, 2.8), (0, 0, 1.3), 100, 1.2, "#FFFFFF")
    alan_isigi((2.0, -1.0, 1.2), (0, 0, 1.2), 34, .9, "#FFC8A0")
    c = Kamera(35)

    def kare(t):
        q = zipla(t) if t < .5 else 1 + .012 * math.sin(9 * t)
        tb.location, tb.scale = (0, -.30, .18), (max(1e-3, q),) * 3
        b.kok.location = (0, .30, 1.78 + .03 * math.sin(4 * t))
        b.yuz.ayarla(1.0 * kirp(t, .2), (.4 * math.sin(3 * t), -.3), .9, .25, .4, .1)
        k = 1 - (1 - gecis(t, .30, .55)) ** 2
        m = 1 - (1 - gecis(t, .62, .88)) ** 2
        s.kok.location, s.kok.rotation_euler = (-.47, -.02, .72 + .56 * k + .03 * abs(math.sin(8 * t))), (0, -.14 + .06 * math.sin(6 * t), 0)
        s.yuz.ayarla((1.0, 1.0 if not .95 < t < 1.25 else .02), (.4, .0), 1.0, .35 + .25 * k, .5, dis=True)
        s.kollar((-.42, -.14, .80 + .05 * math.sin(16 * t)), (.44, -.14, .34), (-.08, 0, -.04), (.06, 0, 0), "acik", "yumruk")
        g.kok.location, g.kok.rotation_euler = (.55, .02, 1.02 + .58 * m), (0, .14, 0)
        g.ayarla(t, .8)
        g.yuz.ayarla(1.0 * kirp(t, .7), (-.7, .0), .9, .15 + .2 * m, .5)
        g.kol.ayarla([((-.20, -.02, -.08), (-.30, -.16, -.20), (-.04, 0, 0)), ((.20, -.02, -.08), (.30, -.18, .16 + .03 * math.sin(16 * t)), (.06, 0, -.04))])
        kv.ayarla(t, .30, .75)
        pt.ayarla(t - .06)
        ort.ayarla(cakis(t, (.02, 1.0), 5), .8)
        yg.ayarla(t)
        w = yumusat(t / sure)
        c.bak(np.array([.08 - .14 * w, -3.55 + .25 * w, 1.42]) + el_titremesi(t, .008), (0, 0, 1.30))
    return kare


CEKIM = {k[2:]: v for k, v in list(globals().items()) if k.startswith("c_")}
if __name__ == "__main__":
    main(CEKIM)
