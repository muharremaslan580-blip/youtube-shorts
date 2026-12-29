"""'Angora aslında Ankara demek' videosunun çekimleri: harfleri tosla değiştiren keçi, eski harita, pasaportlu kedi, tüy yumağı tavşan, kazaklı üçlü."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from antik import bozkir  # noqa: E402
from canli import Govde  # noqa: E402
from cekimler import main  # noqa: E402
from emoji import kalp3  # noqa: E402
from ev import Kisi  # noqa: E402
from gezegen import gezegen, uzay  # noqa: E402
from karakter import Kollar, m_saf  # noqa: E402
from kutuphane import _yalniz_kamera, kumas, oda_havasi, spot, yumusat  # noqa: E402
from londra import pantolon  # noqa: E402
from maskot import Maskot, _parca, m_kurkt, tuyler  # noqa: E402
from okyanus import kok  # noqa: E402
from ortak import Patlama, Ucusan, dusus, gecis, gunes, hale, kivilcim_mesh, konfeti_mesh, m_plastik, m_resim, resimli, yazi3, zipla  # noqa: E402
from sahne import Kamera, alan_isigi, el_titremesi  # noqa: E402
from varlik import Kumas, _ara, _dag, evler, halka  # noqa: E402
from yapi import TAU, Yapi, ekle, malzeme, rot, srgb, tas  # noqa: E402

ON = -math.pi / 2


# ---------------------------------------------------------------- ortak
def gok(ad="bozkir_gun", guc=.95, y=30, z=9, en=40):
    g = resimli("gok", en, en * 1400 / 1100, m_resim(ad, 1, isima=guc))
    g.location = (0, y, z)
    return _yalniz_kamera(g)


def isinli_fon(r1, r2, merkez=(0, 2.6, 1.0), n=14, R=6.0):
    k, y = kok("fon"), Yapi()
    for i in range(2 * n):
        a, b = TAU * i / (2 * n), TAU * (i + 1) / (2 * n)
        y.ucgen(np.array([(0, 0, 0), (R * math.cos(a), 0, R * math.sin(a)), (R * math.cos(b), 0, R * math.sin(b))]), np.array([(0, 2, 1)]), m_saf((r1, r2)[i % 2], 1.0))
    _yalniz_kamera(y.nesne("isinlar", 0)).parent = k
    k.location = merkez
    return k


def isiklar(hedef=(0, 0, .8), guc=80, dolgu="#FFD9A0"):
    alan_isigi((-1.6, -3.0, 2.6), hedef, guc, 1.1, "#FFFFFF")
    alan_isigi((2.0, -1.6, 1.6), hedef, guc * .33, .9, dolgu)


def kirp(t, f=0.0, ara=1.7):
    p = (t + f) % ara
    return 1 - max(0, 1 - abs(p - ara / 2) / .07)


def harfler(metin, boy, renkler, ara, kalin=.12, kenar="#FFFFFF", isima=.14):
    """Tek tek 3D harfler; ortaları eşit aralıklı. [(nesne, x)]"""
    n, L = len(metin), []
    for i, h in enumerate(metin):
        if h == " ":
            continue
        r = renkler[i % len(renkler)]
        o = yazi3(h, boy, m_plastik("harf" + r, r, .3, isima=isima), kalin, .026 * boy, kenar=m_plastik("harf_k" + kenar, kenar, .4, isima=.08))
        L.append((o, (i - (n - 1) / 2) * ara if ara else i))
    return L


def yumak_ag(r, nu=14, nv=24, basik=1.0):
    a, b = np.meshgrid(np.linspace(-math.pi / 2, math.pi / 2, nu), np.linspace(0, TAU, nv, endpoint=False), indexing="ij")
    V = np.stack([r * np.cos(a) * np.cos(b), r * np.cos(a) * np.sin(b), r * basik * np.sin(a)], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv), indexing="ij")
    k = lambda x, y: x * nv + y % nv
    return V, np.stack([k(i, j), k(i, j + 1), k(i + 1, j + 1), k(i + 1, j)], -1).reshape(-1, 4)


def pofuduk(r=.07, renk="#FFF6E4", n=700, boy=.055, tohum=1):
    """Tiftik topağı ağı."""
    V, F = yumak_ag(r)
    return tuyler(V, F, n, boy, .0042, m_kurkt(renk), dagil=.7, sark=.1, kivir=.008, tur=1.2, m=7, tohum=tohum, uc=.3)


# ---------------------------------------------------------------- kale
def ankara_kalesi(k=1.0, bayrakli=False, ev=22, tohum=2):
    """Tepede burçlu surlar, eteğinde kiremit çatılı evler. Tepe ortası orijinde; genişliği ≈ 9k. (kök, bayrak)"""
    q, r = kok("kale"), np.random.default_rng(tohum)
    y = Yapi()
    a, s = np.meshgrid(np.linspace(0, TAU, 60, endpoint=False), np.linspace(0, 1, 16), indexing="ij")
    R = 4.6 * s * (1 + .08 * np.sin(3 * a + 1) + .05 * np.sin(5 * a))
    H = 2.5 * np.clip(1 - s ** 2.1, 0, 1) * (1 + .05 * np.sin(4 * a)) - .05
    y.izgara(np.stack([R * np.cos(a), R * np.sin(a) * .75, H], -1).transpose(1, 0, 2)[::-1], malzeme("tepe", srgb("#A98A4E"), .95, leke=.30, leke_olcek=1.4, kabart=(5, .7)), kv=True)
    y.nesne("tepe", 60).parent = q
    y, m, m2 = Yapi(), malzeme("sur", srgb("#D9B98A"), .92, leke=.25, leke_olcek=3, kabart=(14, .5)), malzeme("sur2", srgb("#C49F6E"), .92, leke=.2, leke_olcek=3)

    def duvar(P, z, h, kal, kule, mt):
        n = len(P)
        for i in range(n):
            u, v = np.array(P[i]), np.array(P[(i + 1) % n])
            L, c, ac = np.linalg.norm(v - u), (u + v) / 2, math.atan2(*(v - u)[::-1])
            M = tas(c[0], c[1], z) @ rot("Z", ac)
            y.kutu((-L / 2, -kal / 2, -.6), (L / 2, kal / 2, h), mt, .02, M=M)
            for j in range(int(L / .20)):
                x = -L / 2 + .10 + j * .20
                y.kutu((x - .06, -kal / 2 - .01, h - .01), (x + .06, kal / 2 + .01, h + .10), mt, .01, M=M)
            T = tas(u[0], u[1], z)
            y.kutu((-kule, -kule, -.7), (kule, kule, h + .26), mt, .03, M=T)
            for j in range(4):
                for s_ in (-1, 1):
                    e = -kule + kule * .25 + j * kule * .5
                    y.kutu((e - .05, s_ * kule - .05, h + .25), (e + .05, s_ * kule + .05, h + .38), mt, .01, M=T)
                    y.kutu((s_ * kule - .05, e - .05, h + .25), (s_ * kule + .05, e + .05, h + .38), mt, .01, M=T)
    el = lambda a_, b_, n_, f=0.0: [(a_ * math.cos(TAU * (i + f) / n_), b_ * math.sin(TAU * (i + f) / n_)) for i in range(n_)]
    duvar(el(2.5, 1.7, 9, .25), 1.35, .62, .22, .24, m2)
    duvar(el(1.35, .95, 6, .25), 2.15, .72, .20, .22, m)
    y.kutu((-.34, -.30, 2.1), (.34, .30, 3.75), m, .03)
    for j in range(4):
        for s_ in (-1, 1):
            e = -.28 + j * .187
            y.kutu((e - .055, s_ * .30 - .04, 3.74), (e + .055, s_ * .30 + .04, 3.90), m, .01)
    y.nesne("surlar", 30).parent = q
    y, dv, ct = Yapi(), [malzeme("evd" + c, srgb(c), .9) for c in ("#F7EBD6", "#F3D9B0", "#E9C9A0", "#FFFFFF")], malzeme("kiremit", srgb("#C4513A"), .85)
    for i in range(ev):                                          # etekteki evler
        ac, s_ = r.uniform(math.pi * 1.05, math.pi * 1.95), r.uniform(.66, .99)
        x, yy, z = 4.6 * s_ * math.cos(ac), 4.6 * .75 * s_ * math.sin(ac), 2.5 * (1 - s_ ** 2.1) - .10
        w, d, h = r.uniform(.34, .52), r.uniform(.30, .42), r.uniform(.36, .62)
        M = tas(x, yy, z) @ rot("Z", r.uniform(-.25, .25))
        y.kutu((-w / 2, -d / 2, -.3), (w / 2, d / 2, h), dv[r.integers(4)], .01, M=M)
        a_, b_ = w / 2 + .06, d / 2 + .06
        V = np.array([(-a_, -b_, h), (a_, -b_, h), (a_, b_, h), (-a_, b_, h), (-a_ * .55, 0, h + .20), (a_ * .55, 0, h + .20)])
        y.ucgen(V, np.array([(0, 1, 5), (0, 5, 4), (1, 2, 5), (2, 3, 4), (2, 4, 5), (3, 0, 4)]), ct, M=M)
        for j in (-1, 1):
            y.kutu((j * w * .24 - .045, -d / 2 - .012, h * .45), (j * w * .24 + .045, -d / 2 + .01, h * .80), malzeme("evpen", srgb("#4A3426"), .5), .004, M=M)
    y.nesne("evler", 30).parent = q
    by = None
    if bayrakli:
        y = Yapi()
        y.boru(np.array([[0, 0, 3.7], [0, 0, 4.6], [0, 0, 5.6]]), .035, m_plastik("gonder", "#F4F6FA", .3), n=10)
        y.nesne("gonder", 40).parent = q

        def fn(u, v, t):
            return np.stack([1.55 * u, .16 * u ** .8 * np.sin(6.5 * u - 6 * t + v), 1.02 * (v - .5) - .10 * u ** 1.5 + .04 * np.sin(5 * u - 5 * t) * u], -1)
        by = Kumas("bayrak", fn, 30, 16, m_resim("turk_bayragi", .7, isima=.25))
        by.o.parent, by.o.location = q, (.03, 0, 5.05)
    q.scale = (k,) * 3
    return q, by


def atakule(h=4.6):
    """Ankara'nın kulesi: ince gövde, tepede yuvarlak seyir katı ve sivri uç."""
    y, b, c = Yapi(), m_plastik("atakule", "#F2F4F8", .45), m_plastik("atakule_cam", "#3E7FB8", .15)
    y.donel([(0, .30, .30), (.12 * h, .20, .20), (.62 * h, .15, .15), (.66 * h, .22, .22)], b, n=36)
    y.donel([(.66 * h, .24, .24), (.70 * h, .58, .58), (.74 * h, .66, .66)], b, n=48)
    y.donel([(.74 * h, .63, .63), (.80 * h, .63, .63)], c, n=48)
    y.donel([(.80 * h, .68, .68), (.815 * h, .66, .66), (.86 * h, .50, .50), (.90 * h, .26, .26), (.92 * h, .10, .10)], b, n=48)
    y.boru(np.array([[0, 0, .9 * h], [0, 0, h], [0, 0, 1.12 * h]]), [.05, .03, .008], b, n=10)
    return y.nesne("atakule", 40)


# ---------------------------------------------------------------- açılış
def c_kanca(sure):
    """Keçi ANGORA yazısındaki G ile O'yu tosluyor; yerlerine K ile A düşüyor: ANKARA."""
    oda_havasi("#BFE0FF", .60, "#DDEBFF", .003, .2)
    gok()
    bozkir(60, -6, 34, .5, 5, "#8DB04E", 5, 0)
    gunes((-.5, .8, -.9), 2.6, "#FFF3D8", .03)
    L = harfler("ANGORA", .50, ("#1F6FE0",), .245)
    for i in (2, 3):
        L[i][0].data.materials[0] = m_plastik("harf#FF8A1F", "#FF8A1F", .3, isima=.14)
    Y = [(o, x) for (o, x) in harfler("KA", .50, ("#E8283C",), 0)]
    YER = [L[2][1], L[3][1]]
    k = Maskot("keci")
    VUR, DUS = .62, 1.02
    kf = Patlama(konfeti_mesh(b=.024), 110, (0, 1.1, .7), (1.8, 4.0), (0, .1, 1), .9, 3.0, 1.2, sure=1.4)
    kv = Patlama([kivilcim_mesh(.014, "#FFF3A0", 1.8)], 36, (0, -.1, .45), (1.0, 2.4), (0, -.8, .4), 1.4, 2.4, 1.8, sure=.6)
    isiklar((0, 0, .7), 70)
    c = Kamera(35)

    def kare(t):
        g = gecis(t, .18, .48) * (1 - gecis(t, .50, VUR))          # geri çekilme
        v = gecis(t, .50, VUR) * (1 - gecis(t, VUR + .12, VUR + .42))
        s = gecis(t, DUS, DUS + .2)
        zp = .10 * abs(math.sin(9 * (t - DUS))) * s
        k.ayarla((0, .46 + .16 * g - .30 * v, .10 + zp), 0, 0, .10 * g - .08 * v + .05 * s * math.sin(18 * t), (.10 * math.sin(3 * t), .85 * v - .22 * g, .08 * math.sin(4 * t) * s), .25 * math.sin(11 * t) * (g + v + s))
        k.kok.rotation_euler.x = .50 * v - .20 * g
        k.yuz.ayarla(1.0 * kirp(t, .5) if v < .3 else .5, (0, -.35 if t < DUS else -.1), .9, .05 + .55 * s, .1, .7 * (1 - s), dis=False)
        k.kollar((-.32 - .08 * s, -.10, .34 + .56 * s), (.32 + .08 * s, -.10, .34 + .56 * s), ps="yumruk" if s < .5 else "acik", pg="yumruk" if s < .5 else "acik")
        for i, (o, x) in enumerate(L):
            o.location, o.rotation_euler, o.scale = (x, -.12, .26 + (.05 * abs(math.sin(9 * (t - DUS) - .5 * i)) * s)), (0, 0, 0), (1, 1, 1)
            if i in (2, 3):
                u, w = max(0, t - VUR), 1 if i == 3 else -1
                o.location = (x + w * 1.5 * u, -.12 - 4.6 * u, .26 + 2.6 * u - 4.2 * u * u)
                o.rotation_euler = (-9 * u, w * 5 * u, w * 3 * u)
                if u > .62:
                    o.scale = (1e-4,) * 3
        for i, (o, _) in enumerate(Y):
            f = DUS + .07 * i - .22
            z = 2.4 * (1 - ((t - f) / .22)) ** 1 if t < f + .22 else 0
            e = math.exp(-9 * max(0, t - f - .22)) * math.cos(30 * max(0, t - f - .22)) if t > f + .22 else 0
            o.location, o.scale = (YER[i], -.12, .26 + z + .05 * abs(math.sin(9 * (t - DUS) - .5 * (i + 2))) * s), ((1 + .22 * e), 1, (1 - .22 * e)) if t > f else (1e-4,) * 3
        kv.ayarla(t - VUR)
        kf.ayarla(t - DUS - .10)
        b = sum(math.exp(-9 * (t - a)) for a in (VUR, DUS + .03) if t > a)
        w = yumusat(t / sure)
        c.bak(np.array([.10 - .20 * w, -3.05 + .20 * w, .82]) + el_titremesi(t, .007) + [.02 * b * math.sin(80 * t), 0, .025 * b * math.sin(97 * t)], (0, 0, .74))
    return kare


# ---------------------------------------------------------------- Avrupalılar
def _dantel_yaka(y, G, r=.150, renk="#FFFFFF"):
    a, s = np.linspace(0, TAU, 121)[:-1], np.linspace(0, 1, 5)
    P = np.stack([np.stack([(.070 + (r + .04 - .070) * q) * np.cos(a), (.080 + (r + .06 - .080) * q) * np.sin(a), 1.487 + .024 * q * np.sin(16 * a) + .012 * q], -1) for q in s])
    y.izgara(P, m_plastik("dantel" + renk, renk, .8, isima=.12), kv=True, M=G)


def tuylu_sapka(y, G, B):
    """1600'ler: kırmalı yaka, geniş kenarlı tüylü şapka."""
    _dantel_yaka(y, G)
    k, M = kumas("#5A1F2B"), B @ tas(.004, 0, 0) @ rot("Y", -.10)
    y.donel([(1.738, .100, .090), (1.742, .215, .205), (1.752, .218, .208), (1.756, .110, .098), (1.80, .104, .092), (1.850, .098, .088), (1.866, .060, .054), (1.868, .002, .002)], k, n=48, M=M)
    halka(y, .112, .100, 1.772, .012, m_plastik("sapka_serit", "#F2B53A", .35), n=44, m=8, M=M)
    P = _ara([(.02, -.105, 1.775), (-.01, -.150, 1.87), (-.08, -.165, 1.955), (-.17, -.150, 1.965), (-.24, -.130, 1.915)], 6)
    y.boru(P, _dag([.010, .040, .052, .040, .004], len(P)), m_plastik("sapka_tuy", "#FFF7E6", .8, isima=.12), n=14, M=M, basik=.45)


def uc_kose_sapka(y, G, B):
    """1700'ler: beyaz peruk, üç köşeli şapka, fular."""
    pr, k, M = m_plastik("peruk", "#F4F1EA", .85, isima=.08), kumas("#1F3A6E"), B @ tas(.004, 0, 0) @ rot("Y", -.06)
    for s in (1, -1):
        for z in (1.700, 1.655, 1.610):
            y.kure((.034, .024, .026), pr, c=(-.012, .104 * s, z), nu=9, nv=14, M=B)
    a, q = np.linspace(0, TAU, 73)[:-1], np.linspace(0, 1, 6)
    P = np.stack([np.stack([(.104 + .115 * s * (1 + .20 * np.cos(3 * a))) * np.cos(a), (.094 + .115 * s * (1 + .20 * np.cos(3 * a))) * np.sin(a), 1.745 + .115 * s ** 1.6 * (.62 - .38 * np.cos(3 * a))], -1) for s in q])
    y.izgara(P, k, kv=True, M=M)
    y.izgara(P[::-1] + [0, 0, .006], k, kv=True, M=M)
    y.boru(np.vstack([P[-1], P[-1][:1]]), .007, m_plastik("sapka_serit", "#F2B53A", .35), n=7, M=M)
    y.donel([(1.735, .106, .095), (1.79, .102, .092), (1.835, .080, .072), (1.850, .002, .002)], k, n=40, M=M)
    for i in range(3):
        y.kure((.022, .046 - .006 * i, .026), m_plastik("dantel#FFFFFF", "#FFFFFF", .8, isima=.12), c=(.098 + .010 * i, 0, 1.455 - .046 * i), nu=8, nv=14, M=G)


def silindir_sapka(y, G, B):
    """1800'ler: silindir şapka, papyon, tek gözlük."""
    k, M = malzeme("silindir", srgb("#17181F"), .35, kumas=.3), B @ tas(.004, 0, 0) @ rot("Y", -.05)
    y.donel([(1.738, .100, .090), (1.742, .156, .144), (1.750, .158, .146), (1.756, .110, .098), (1.86, .104, .094), (1.945, .114, .103), (1.950, .108, .097), (1.946, .002, .002)], k, n=48, M=M)
    halka(y, .110, .099, 1.775, .015, m_plastik("sapka_kirmizi", "#B8242E", .5), n=44, m=8, M=M, basik=1.4)
    pp = m_plastik("papyon", "#B8242E", .6)
    for s in (1, -1):
        y.kure((.014, .030, .020), pp, c=(.112, .030 * s, 1.462), nu=8, nv=12, M=G)
    y.kure((.014, .011, .011), pp, c=(.118, 0, 1.462), nu=8, nv=12, M=G)


def c_kale(sure):
    """Üç yüzyıldan üç Avrupalı, arkalarında Ankara Kalesi."""
    oda_havasi("#BFE0FF", .62, "#DDEBFF", .004, .25)
    gok()
    bozkir(70, -6, 40, .5, 5, "#B7A457", 5, 0)
    q, _ = ankara_kalesi(1.0)
    q.location = (.2, 13.5, .95)
    gunes((-.5, .8, -.8), 2.8, "#FFF0D0", .03)
    K = []
    for i, (x, y_, ek, g, s, p, b, f) in enumerate(((-.60, .10, tuylu_sapka, "#7A2A3A", "#5A3A1E", "#3A2A2E", "#5A3A1E", .02), (.0, -.10, uc_kose_sapka, "#2C5AA8", "#F4F1EA", "#F2E6C8", None, .20), (.60, .10, silindir_sapka, "#2A2E38", "#8A4A1E", "#5A606E", "#8A4A1E", .38))):
        def poz(t, i=i, f=f):
            z = math.sin(9 * t + 2 * i)
            return dict(eller=((.30, .17, 1.20 + .02 * z), (.34, -.20, 1.44 + .03 * z)) if i != 1 else ((.33, .24, 1.50 + .03 * z), (.33, -.24, 1.50 - .03 * z)), goz=1.1, bak=(0, .1), agiz=.20 + .45 * max(0, math.sin(15 * (t - f))), gul=.8, kas=.4, bas=((.16, 0, -.16)[i] + .06 * z, .03 * z))
        k = Kisi((x, y_, 0), ON, 1.0, poz, giysi=kumas(g), sac=s, etek=False, ek=ek, biyik=b)
        pantolon(p, "#2A1E18", .145).parent = k.o
        K.append((k, x, y_, f))
    isiklar((0, 0, 1.4), 90)
    c = Kamera(35)

    def kare(t):
        for k, x, y_, f in K:
            k.ayarla(t)
            q_ = 1 - (1 - gecis(t, f, f + .16)) ** 2
            e = math.exp(-8 * max(0, t - f - .16)) * math.cos(28 * max(0, t - f - .16)) if t > f + .16 else 0
            k.o.location, k.o.scale = (x, y_, -1.9 * (1 - q_)), (1 + .05 * e, 1 + .05 * e, 1 - .07 * e)
        w = yumusat(t / sure)
        c.bak(np.array([.10 - .20 * w, -3.45 + .20 * w, 1.52]) + el_titremesi(t, .008), (0, .2, 1.46))
    return kare


# ---------------------------------------------------------------- harita
def c_harita(sure):
    """Eski haritada Ankara'nın yerine ANGORA yazısı çakılıyor."""
    oda_havasi("#FFE6C4", .50, "#2A1A10", .010, .3)
    y = Yapi()
    y.kutu((-3, .10, -1), (3, .2, 4), malzeme("duvar_ahsap", srgb("#5C3218"), .7, leke=.35, leke_olcek=4), .01)
    y.nesne("duvar", 0)
    en, boy = 1.72, 1.72 * 1.403

    def fn(u, v, t):
        x, z = en * (u - .5), boy * (v - .5)
        kiv = .10 * (np.abs(2 * u - 1) ** 6 + .6 * np.abs(2 * v - 1) ** 8)
        return np.stack([x, .06 - kiv, 1.22 + z], -1)
    Kumas("harita", fn, 40, 50, m_resim("harita_ankara", .8, isima=.16)).ayarla(0)
    X, Z = en * .488 - en / 2, 1.22 + boy * (.5 - .467)            # Ankara'nın yeri
    q, _ = ankara_kalesi(.050, ev=14)
    q.rotation_euler = (.42, 0, 0)
    L = harfler("ANGORA", .205, ("#C2202E",), .100, .05, "#FFF3D0")
    kv = Patlama([kivilcim_mesh(.008, "#FFE27A", 1.8)], 40, (X, -.10, Z), (.5, 1.3), (0, -.6, .4), 1.5, 1.4, 2.0, sure=.7)
    tz = Patlama([kivilcim_mesh(.012, "#EBD3A0", .8)], 40, (X, -.05, Z - .22), (.5, 1.2), (0, -.6, .1), 1.4, .6, 3.0, sure=.6, tohum=2)
    isiklar((0, 0, 1.2), 60, "#FFB870")
    c = Kamera(35)

    def kare(t):
        z = zipla(t - .04) if t > .04 else 0
        q.location, q.scale = (X, .02, Z + .02), (max(1e-4, .050 * z),) * 3
        for i, (o, x) in enumerate(L):
            f = .50 + .055 * i
            u = np.clip((t - f) / .09, 0, 1)
            e = math.exp(-10 * max(0, t - f - .09)) * math.cos(32 * max(0, t - f - .09)) if t > f + .09 else 0
            o.location, o.scale = (X + x, -.10 - 1.4 * (1 - u) ** 2, Z - .17), ((1 + .15 * e) * (1 + 1.2 * (1 - u)),) * 3 if t > f else (1e-4,) * 3
            o.rotation_euler = (0, .06 * math.sin(2.2 * i + 5 * t), 0)
        kv.ayarla(t - .06)
        tz.ayarla(t - .80)
        w = yumusat(t / sure)
        b = math.exp(-9 * (t - .85)) if t > .85 else 0
        c.bak(np.array([.10 - .16 * w, -2.55 + .42 * w, 1.24]) + el_titremesi(t, .007) + [.012 * b * math.sin(80 * t), 0, .012 * b * math.sin(97 * t)], (0, 0, 1.18))
    return kare


# ---------------------------------------------------------------- keçi
def c_berber(sure):
    """Keçi taranıyor; tiftik topakları sepete uçuyor."""
    oda_havasi("#FFFFFF", .60, "#FFFFFF", .001, .1)
    fon = isinli_fon("#22B8A8", "#1BA596")
    k = Maskot("keci")
    y, m = Yapi(), m_plastik("tarak", "#E8283C", .3, isima=.08)     # dev tarak
    y.kutu((-.05, -.03, 0), (.05, .03, .74), m, .02)
    for i in range(13):
        z = .20 + i * .042
        y.boru(np.array([[-.04, 0, z], [-.13, 0, z], [-.20, 0, z]]), [.012, .010, .006], m, n=8)
    tr = y.nesne("tarak", 50)
    y, ah = Yapi(), malzeme("sepet", srgb("#B9793A"), .8, leke=.3, leke_olcek=6)
    y.donel([(0, .15, .15), (.02, .17, .17), (.24, .22, .22), (.25, .20, .20), (.04, .15, .15)], ah, n=40)
    for i in range(5):
        halka(y, .172 + .010 * i, .172 + .010 * i, .03 + .050 * i, .014, ah, n=40, m=7)
    sp = y.nesne("sepet", 40)
    sp.location = (.50, -.36, .56)
    y = Yapi()                                                     # tabure
    y.donel([(.50, .20, .20), (.555, .22, .22), (.56, .20, .20), (.56, .001, .001)], m_plastik("tabure", "#FFC22E", .5), n=36)
    for i in range(3):
        a = TAU * i / 3 + .5
        y.boru(np.array([[.13 * math.cos(a), .13 * math.sin(a), .52], [.16 * math.cos(a), .16 * math.sin(a), .25], [.20 * math.cos(a), .20 * math.sin(a), 0]]), .020, m_plastik("tabure", "#FFC22E", .5), n=10)
    y.nesne("tabure", 40).location = (.50, -.36, 0)
    M = [pofuduk(.055 + .012 * (i % 3), "#FFF6E4", 420, .045, i) for i in range(3)]
    P = []
    for i in range(11):
        o = ekle(bpy.data.objects.new("tiftik", M[i % 3]))
        P.append((o, .12 + .145 * i, i))
    dolu = [ekle(bpy.data.objects.new("dolu", M[i % 3])) for i in range(9)]
    yz = yazi3("TİFTİK", .115, m_plastik("harf#FFFFFF", "#FFFFFF", .4, isima=.2), .02, .004)
    yz.location = (.50, -.590, .67)
    yz.rotation_euler = (-.20, 0, 0)
    isiklar((0, 0, .8), 84)
    c = Kamera(35)

    def kare(t):
        fon.rotation_euler.y = .25 * t
        s = math.sin(TAU * 1.5 * t)
        k.ayarla((-.18, 0, .28), .06, .03 * s, .02 * math.sin(12 * t), (.10 * s, -.04, .10 * s), .25 * s)
        k.yuz.ayarla((.05, .05) if .25 < t < 1.55 else 1.1, (.3, -.2), 1.0, .25 + .15 * max(0, s), .7)
        k.kollar((-.34, -.14, .70), (.34, -.14, .52 + .02 * s), ps="acik")
        tr.location, tr.rotation_euler = (.24, -.26, .42 + .16 * s), (0, .18 + .12 * s, 0)
        for o, f, i in P:
            u = (t - f) / .50
            a, b = np.array([.10, -.26, .90]), np.array([.50, -.36, .82])
            p = a + (b - a) * np.clip(u, 0, 1) + [0, -.05, .55 * 4 * np.clip(u, 0, 1) * (1 - np.clip(u, 0, 1)) * .5]
            o.location, o.scale, o.rotation_euler = p, ((.95 if 0 < u < 1 else 1e-4),) * 3, (4 * u + i, 3 * u, i)
        for i, o in enumerate(dolu):
            v = zipla(t - .55 - .145 * i) if t > .55 + .145 * i else 0
            a = 2.4 * i
            o.location, o.scale = (.50 + .11 * math.cos(a) * (i > 0), -.36 + .10 * math.sin(a) * (i > 0), .79 + .05 * (i // 4)), (max(1e-4, 1.1 * v),) * 3
        w = yumusat(t / sure)
        c.bak(np.array([.10 - .14 * w, -3.0 + .22 * w, 1.06]) + el_titremesi(t, .007), (.10, 0, .86))
    return kare


def c_dunya(sure):
    """Keçi dünyanın tepesinde; ANGORA yazısı dünyanın çevresinde dönüyor."""
    uzay()
    d, dk = gezegen("dunya", .62)
    d.location = (0, 0, .42)
    k = Maskot("keci")
    L = harfler("ANGORA   ANGORA   ", .30, ("#FFD23E",), 0, .06, "#C2202E", .55)
    ke = Patlama(konfeti_mesh(b=.020), 70, (0, 0, 1.5), (1.0, 2.6), (0, -.2, 1), 1.2, 2.0, 1.4, sure=1.6)
    isiklar((0, 0, .9), 88)
    c = Kamera(35)

    def kare(t):
        dk.rotation_euler = (0, 0, 1.6 * t + 2.2)
        d.rotation_euler = (.25, .20, 0)
        z = abs(math.sin(7 * t))
        e = zipla(t) if t < .5 else 1
        k.ayarla((0, .04, 1.005 + .07 * z), .22 * math.sin(3.5 * t), 0, .05 * math.cos(14 * t), (.10 * math.sin(4 * t), -.05, .10 * math.sin(7 * t)), .3 * z, olcek=.66 * e)
        k.yuz.ayarla(1.05 * kirp(t, .4), (.3 * math.sin(3 * t), 0), 1.0, .55, .5)
        k.kollar((-.42, -.08, .80 + .05 * z), (.42, -.08, .80 + .05 * z), ps="acik", pg="acik")
        for o, i in L:                                            # iki kez ANGORA; biri çekim ortasında tam önden geçiyor
            a = .62 - .50 * t + TAU * (i - 2.5) / 18
            o.location = (.80 * math.sin(a), -.80 * math.cos(a), .68 + .04 * math.sin(2 * a + 3 * t))
            o.rotation_euler = (0, 0, a)
            o.scale = (max(1e-4, zipla(t - .08 - .03 * (i % 9)) if t > .08 + .03 * (i % 9) else 0),) * 3
        ke.ayarla(t - .15)
        w = yumusat(t / sure)
        c.bak(np.array([.12 - .20 * w, -3.35 + .28 * w, 1.10]) + el_titremesi(t, .008), (0, 0, .88))
    return kare


# ---------------------------------------------------------------- kedi
def c_portre(sure):
    """Pasaport vesikalığı."""
    oda_havasi("#FFFFFF", .75, "#FFFFFF", .001, .1)
    f = resimli("fon", 8, 8, m_saf("#8FD0F0", .95))
    f.location = (0, 1.5, 1)
    _yalniz_kamera(f)
    k = Maskot("kedi")
    isiklar((0, 0, .8), 74, "#FFFFFF")
    c = Kamera(50)

    def kare(t):
        k.ayarla((0, 0, 0))
        k.yuz.ayarla(1.05, (0, 0), .6, 0, .3)
        c.bak((0, -1.75, .86), (0, 0, .80))
    return kare


def c_kedi(sure):
    """Bir gözü mavi, bir gözü kehribar kedi kameraya yaklaşıyor."""
    oda_havasi("#FFFFFF", .62, "#FFFFFF", .001, .1)
    fon = isinli_fon("#F2558A", "#E3407A", (0, 2.6, .9))
    k = Maskot("kedi")
    pr = []
    for s, r in ((-1, "#7FD0FF"), (1, "#FFC860")):
        h = hale(.17, r, 1.1, 1.8)
        pr.append((h, s))
    isiklar((0, 0, .8), 78)
    c = Kamera(35)

    def kare(t):
        fon.rotation_euler.y = .3 * t
        k.ayarla((0, 0, .06), .10 * math.sin(4 * t), 0, .02 * math.sin(10 * t), (.06 * math.sin(5 * t), 0, .10 * math.sin(4 * t)), .10 * math.sin(20 * t) * (t < .3), math.sin(6 * t))
        k.yuz.ayarla((1.0, .06) if .52 < t < .74 else 1.15, (0, 0), 1.0, .12, .5)
        k.kollar((-.27, -.12, .34), (.30, -.18, .62 + .04 * math.sin(14 * t)), pg="acik")
        for h, s in pr:
            u = math.exp(-5 * (t - .10)) if t > .10 else 0
            h.location, h.scale = (.080 * s, -.36, .90), (max(1e-4, 1.2 * u),) * 3
        w = yumusat(t / sure)
        c.bak(np.array([.06 - .10 * w, -2.35 + .35 * w, .90]) + el_titremesi(t, .006), (.02, 0, .80))
    return kare


def c_pasaport(sure):
    """Kedi pasaportunu açıyor; ANGORA damgası basılıyor."""
    oda_havasi("#FFFFFF", .60, "#FFFFFF", .001, .1)
    fon = isinli_fon("#3A7BE8", "#2F6BD6", (0, 2.6, 1.0))
    k = Maskot("kedi")
    en, boy = .90, .90 * 820 / 1200
    pp = kok("pasaport")
    ic = resimli("ic", en, boy, m_resim("pasaport_ic", .5, isima=.20), kalin=0)
    ic.parent = pp
    y = Yapi()
    y.kutu((-en / 2 - .02, .006, -boy / 2 - .02), (en / 2 + .02, .030, boy / 2 + .02), m_plastik("pas_kap", "#7A1F33", .5), .012)
    y.nesne("arka", 30).parent = pp
    kp = kok("kapak")                                             # yukarı açılan kapak: menteşesi üst kenarda
    kp.parent, kp.location = pp, (0, -.004, boy / 2)
    y = Yapi()
    y.kutu((-en / 2 - .02, -.022, -boy - .02), (en / 2 + .02, 0, 0), m_plastik("pas_kap", "#7A1F33", .5), .010)
    y.nesne("kapak", 30).parent = kp
    yk = resimli("kapak_yuz", boy * .74, boy * .98, m_resim("pasaport_kapak", .4, isima=.12), kalin=0)
    yk.parent, yk.location, yk.rotation_euler = kp, (0, -.024, -boy / 2 - .01), (0, 0, 0)
    y = Yapi()                                                     # damga
    ah = malzeme("damga", srgb("#A85C28"), .4, kat=.4)
    y.kutu((-.21, -.075, .012), (.21, .075, .075), ah, .02)
    y.kutu((-.20, -.065, 0), (.20, .065, .02), m_plastik("damga_y", "#D81E34", .6, isima=.2), .004)
    y.donel([(.07, .055, .055), (.10, .034, .034), (.20, .030, .030), (.26, .050, .050), (.32, .056, .056), (.37, .036, .036), (.385, .002, .002)], ah, n=40)
    dg = y.nesne("damga", 40)
    kl = Kollar(None, .060, "#1F2E5A", "#FFFFFF", 1.5)
    yz = yazi3("ANGORA", .118, m_plastik("damga_y", "#D81E34", .6, isima=.2), .004, .001, en=.42)
    yz.parent, yz.location = pp, (.5 * en * (830 / 600 - 1), -.006, boy * (.5 - 625 / 820))
    yz.rotation_euler = (0, -.05, 0)
    BAS = 1.04
    isiklar((0, 0, .9), 84)
    c = Kamera(35)

    def kare(t):
        fon.rotation_euler.y = .2 * t
        a = 1 - (1 - gecis(t, .12, .45)) ** 2
        pp.location, pp.rotation_euler = (0, -.62, .95 + .015 * math.sin(4 * t)), (-.10, .02 * math.sin(3 * t), 0)
        kp.rotation_euler = (-math.pi * .97 * a, 0, 0)
        kp.scale = (1, 1, 1) if a < .98 else (1e-4,) * 3
        k.ayarla((0, 0, .62), 0, 0, .02 * math.sin(9 * t), (.12 * math.sin(2.6 * t), .16, .08 * math.sin(3 * t)), .10 * math.sin(20 * t) * (.4 < t < .7), math.sin(5 * t))
        k.yuz.ayarla(1.1 * kirp(t, .3), (.2 * math.sin(3 * t), -.45 if t < 1.5 else 0), 1.0, .10 + .4 * gecis(t, BAS, BAS + .1), .5)
        k.kollar((-.43, -.52, .40), (.43, -.52, .40), (-.10, 0, .02), (.10, 0, .02))
        u = np.clip((t - BAS + .22) / .22, 0, 1)
        g = gecis(t, BAS + .10, BAS + .34)
        x, z = yz.location.x, .95 + yz.location.z
        dg.location = (x + .5 * (1 - u) ** 2 + .9 * g, -.66 - .70 * (1 - u) ** 2 - .5 * g, z + .5 * (1 - u) + .3 * g)
        eg = .95 * max(1 - u, g)                                   # gelirken ve giderken sapı görünsün diye yatık
        dg.rotation_euler, dg.scale = (math.pi / 2 - .10 - eg, .35 * eg, 0), (1.15,) * 3
        s_ = np.array(dg.matrix_basis.to_3x3() @ dg.location.__class__((0, 0, .22))) + np.array(dg.location)
        kl.ayarla([((1.5, -1.0, .55), tuple(s_), (.10, -.10, -.16), "yumruk")])
        for o in (dg, kl.o):
            o.hide_render = not BAS - .24 < t < BAS + .40
        yz.scale = (1, 1, 1) if t > BAS else (1e-4,) * 3
        w = yumusat(t / sure)
        b = math.exp(-9 * (t - BAS)) if t > BAS else 0
        c.bak(np.array([.08 - .14 * w, -3.0 + .28 * w, 1.10]) + el_titremesi(t, .007) + [.014 * b * math.sin(80 * t), 0, .016 * b * math.sin(97 * t)], (0, 0, 1.0))
    return kare


# ---------------------------------------------------------------- tavşan
def c_tavsan(sure):
    """Zıplayarak gelen tüy yumağı dönünce tavşan çıkıyor."""
    ort = oda_havasi("#E8E0FF", .42, "#5A3FA8", .010, .3)
    del ort
    f = resimli("fon", 30, 30, m_saf("#6A45C8", .85))
    f.location = (0, 6, 1)
    _yalniz_kamera(f)
    y = Yapi()
    y.donel([(-.12, 1.05, 1.05), (0, 1.05, 1.05), (.02, 1.0, 1.0), (.02, .001, .001)], m_plastik("sahne", "#FFC22E", .4), n=70)
    y.donel([(-6, 14, 14), (-.12, 14, 14), (-.12, .01, .01)], malzeme("zemin_mor", srgb("#5636B0"), .8), n=50)
    y.nesne("sahne", 30)
    k = Maskot("tavsan")
    spot((0, -2.2, 4.2), (0, 0, .4), 420, 34, .5, "#FFF6E0", .12)
    DON = .46
    kf = Patlama(konfeti_mesh(b=.020), 80, (0, .1, .8), (1.2, 2.8), (0, -.1, 1), 1.2, 2.6, 1.4, sure=1.5)
    isiklar((0, 0, .7), 58, "#FFC8E8")
    c = Kamera(35)

    def kare(t):
        u = np.clip(t / .42, 0, 1)
        z = abs(math.sin(math.pi * 2 * u)) * .34 * (1 - .4 * u) if t < .42 else 0
        d = gecis(t, DON, DON + .28)
        z += .34 * 4 * d * (1 - d)
        yer = -1.35 * (1 - u) ** 1.3
        e = math.exp(-7 * max(0, t - DON - .28)) * math.cos(26 * max(0, t - DON - .28)) if t > DON + .28 else 0
        so = gecis(t, DON + .20, DON + .34)
        tt = t - DON - .3
        k.ayarla((yer, 0, .02 + z + .05 * abs(math.sin(7 * tt)) * (tt > .3)), math.pi * (1 - d) + .10 * math.sin(3 * t) * so, 0, .16 * e + .03 * math.sin(14 * t) * so, (.10 * math.sin(3 * t) * so, 0, .10 * math.sin(4 * t) * so), .22 * math.sin(10 * t) * so)
        for q, s in k.kulak:
            q.scale = (max(1e-3, zipla(t - DON - .18) if t > DON + .18 else 0),) * 3
        k.yuz.ayarla(1.2 * kirp(t, .1), (0, 0), 1.0, .12 + .35 * max(0, math.sin(6 * tt)), .5)
        k.kol.o.scale = (max(1e-3, so),) * 3
        k.kollar((-.42, -.16, .58 + .22 * so), (.42, -.16, .58 + .22 * so + .05 * math.sin(15 * t) * so), ps="acik", pg="acik")
        kf.ayarla(t - DON - .28)
        w = yumusat(t / sure)
        c.bak(np.array([.10 - .16 * w, -3.0 + .25 * w, .98]) + el_titremesi(t, .007), (0, 0, .78))
    return kare


def c_yun(sure):
    """Keçi ile kedi, tavşanın yumuşacık yününe yaslanıyor; kalpler uçuşuyor."""
    oda_havasi("#FFFFFF", .62, "#FFFFFF", .001, .1)
    fon = isinli_fon("#FF8FB3", "#FF7DA6", (0, 2.6, .9))
    tv, ke, kd = Maskot("tavsan", sik=1.25), Maskot("keci"), Maskot("kedi")
    H = Ucusan([kalp3(.075, r).data for r in ("#FF2E4C", "#FFFFFF", "#E8283C")], 26, (0, .15, 1.5), (.75, .2, .75), (.7, 1.5), .5, 6, .5)
    for o in [q for q in bpy.data.objects if q.name.startswith("kalp")]:
        o.hide_render = o.location.length < 1e-6
    isiklar((0, 0, .8), 84)
    c = Kamera(35)

    def kare(t):
        fon.rotation_euler.y = .2 * t
        m = 1 - (1 - gecis(t, .10, .55)) ** 2
        n = math.sin(4 * t)
        tv.ayarla((0, 0, .18), 0, .02 * n, .02 * math.sin(5 * t), (0, 0, .05 * n), .12 * math.sin(5 * t), olcek=1.08)
        tv.yuz.ayarla(1.1 * kirp(t, .2), (.4 * math.sin(3 * t), .1), 1.0, .15, .6)
        tv.kollar((-.40, -.30, .40), (.40, -.30, .40))
        ke.ayarla((-1.3 + .78 * m, -.10, .14), .35 * m, .16 * m + .02 * n, .02 * math.sin(6 * t), (0, 0, .22 * m), .2 * n, olcek=.98)
        ke.yuz.ayarla(1.0 if m < .8 else .03, (.6, 0), 1.0, .05, .8)
        ke.kollar((-.26, -.12, .30), (.34, -.24, .54))
        kd.ayarla((1.3 - .78 * m, -.10, .16), -.35 * m, -.16 * m - .02 * n, .02 * math.sin(6 * t + 1), (0, 0, -.22 * m), 0, math.sin(4 * t), olcek=1.02)
        kd.yuz.ayarla(1.0 if m < .8 else .03, (-.6, 0), 1.0, .05, .8)
        kd.kollar((-.32, -.24, .52), (.26, -.12, .30))
        H.ayarla(t, m)
        w = yumusat(t / sure)
        c.bak(np.array([.08 - .14 * w, -3.35 + .42 * w, 1.05]) + el_titremesi(t, .007), (0, 0, .90))
    return kare


# ---------------------------------------------------------------- dolap
def kazak_asili(renk="#FF6FA5", sik=1.0, boy=1.0):
    """Askıda tüylü kazak; askının kancası orijinde."""
    q, m = kok("kazak"), m_plastik("kazak" + renk, renk, .9, isima=.14)
    g = Govde(.016)
    g.elips((0, 0, -.42), (.215, .085, .27), renk, k=.06)
    g.kapsul((-.13, 0, -.20), (.13, 0, -.20), .075, .075, renk, .05)
    for s in (1, -1):
        g.yol([(.16 * s, 0, -.22), (.27 * s, -.01, -.36), (.32 * s, -.02, -.60)], (.080, .068, .060), renk, .03)
    V, F, _ = g.ag()
    _parca("kazak_g", g.mesh("kazak", m), q)
    _parca("kazak_t", tuyler(V, F, int(9000 * sik), .050, .0036, m, dagil=.7, sark=.25, tohum=5, m=5), q)
    y = Yapi()
    halka(y, .088, .058, -.125, .030, m, n=44, m=12)
    halka(y, .200, .085, -.665, .032, m, n=50, m=12)
    for s in (1, -1):
        halka(y, .058, .050, 0, .022, m, n=32, m=10, M=tas(.325 * s, -.02, -.625) @ rot("Y", -.18 * s))
    y.nesne("lastik", 60).parent = q
    y, al = Yapi(), malzeme("kanca", srgb("#DDE3EC"), .2, metal=.8)
    t = np.linspace(-.3, 4.2, 18)
    y.boru(np.stack([.030 * np.sin(t), 0 * t, .030 * np.cos(t) - .01], -1), .006, al, n=8)
    y.boru(np.array([[-.026, 0, -.025], [0, 0, -.06], [0, 0, -.12]]), .006, al, n=8)
    y.nesne("kanca", 50).parent = q
    q.scale = (boy,) * 3
    return q


def c_dolap(sure):
    """Dolap açılıyor: içinde parlayan tüylü pembe kazak."""
    oda_havasi("#FFE9D0", .46, "#3A2A5A", .008, .3)
    y = Yapi()
    y.kutu((-3, .42, -1), (3, .5, 4), malzeme("duvar_mor", srgb("#5B4AA0"), .9), .01)
    y.kutu((-3, -4, -.06), (3, .5, 0), malzeme("zemin_ahsap", srgb("#8A5A34"), .7, leke=.3, leke_olcek=5), .01)
    d1, d2, al = m_plastik("dolap", "#2BB5A6", .45), m_plastik("dolap_ic", "#FFE9C9", .7, isima=.10), malzeme("kulp", srgb("#F2B53A"), .25, metal=.7)
    W, H, D = .62, 1.86, .55
    y.kutu((-W - .05, .30, 0), (W + .05, .36, H), d2, .01)
    for s in (-1, 1):
        y.kutu((s * (W + .03) - .03, .36 - D, .06), (s * (W + .03) + .03, .355, H), d1, .01)
    y.kutu((-W - .08, .34 - D, H - .02), (W + .08, .38, H + .08), d1, .02)
    y.kutu((-W - .075, .345 - D, -.02), (W + .075, .30, .12), d1, .01)
    y.boru(np.array([[-W, .10, 1.70], [0, .10, 1.70], [W, .10, 1.70]]), .016, al, n=12)
    for i, r in enumerate(("#3EC6FF", "#FFC22E", "#7A5AE0", "#FF8A3C")):       # iki yandaki öteki giysiler
        x = (-1 if i % 2 == 0 else 1) * (.55 - .075 * (i // 2))
        y.kutu((x - .026, -.06, .62 + .10 * (i % 3)), (x + .026, .26, 1.60), kumas(r), .02)
    y.nesne("dolap", 30)
    kp = []
    for s in (-1, 1):
        q = kok("kapi")
        q.location = (s * (W + .055), .36 - D, 0)
        y = Yapi()
        y.kutu((-s * (W + .05) if s > 0 else 0, -.04, .10), (0 if s > 0 else (W + .05), 0, H - .04), d1, .015)
        for z0, z1 in ((.22, .92), (1.02, H - .16)):
            a, b = sorted((-s * .10, -s * (W - .05)))
            y.kutu((a, -.052, z0), (b, -.036, z1), m_plastik("dolap_ac", "#5FD3C4", .45), .012)
        y.kure(.030, al, c=(-s * (W - .02), -.07, .98), nu=10, nv=16)
        y.nesne("kapi", 30).parent = q
        kp.append((q, s))
    k = kazak_asili(boy=1.18)
    et, y = kok("etiket"), Yapi()                                   # etiket
    y.kutu((-.17, -.006, -.075), (.17, .006, .075), m_plastik("etiket", "#FFFDF2", .6, isima=.12), .008)
    y.nesne("etiket", 30).parent = et
    z = yazi3("ANGORA", .085, m_plastik("harf#E8283C", "#E8283C", .3, isima=.14), .008, .002)
    z.parent, z.location = et, (0, -.012, 0)
    ha = hale(.85, "#FFE3A8", .8, 1.6)
    ha.location = (0, .24, 1.10)
    kv = Ucusan([kivilcim_mesh(.008, "#FFF3C0", 2.0)], 40, (0, -.15, 1.1), (.5, .2, .7), (.5, 1.5), .25, 5, .3)
    ic = alan_isigi((0, -.10, 1.72), (0, .1, .9), 1, .5, "#FFE8B8")
    isiklar((0, 0, 1.0), 64, "#FFC8A0")
    c = Kamera(35)

    def kare(t):
        a = 1 - (1 - gecis(t, .14, .52)) ** 3
        for q, s in kp:
            q.rotation_euler.z = s * 1.95 * a + s * .05 * math.sin(14 * t) * (t > .5) * math.exp(-5 * (t - .5))
        s = math.exp(-2.2 * max(0, t - .4)) * math.sin(9 * (t - .4)) * (t > .4)
        k.location, k.rotation_euler = (0, .04 - .14 * a, 1.73), (0, .16 * s, .10 * s)
        et.location, et.rotation_euler = (.17 + .04 * s, -.26, 1.08), (0, .22 + .30 * s, 0)
        et.scale = (max(1e-4, zipla(t - .72) if t > .72 else 0),) * 3
        ic.data.energy = 1 + 26 * a
        ha.scale = (max(1e-4, a * (1 + .05 * math.sin(8 * t))),) * 3
        kv.ayarla(t, a)
        w = yumusat(t / sure)
        c.bak(np.array([.08 - .14 * w, -3.15 + .62 * w, 1.18]) + el_titremesi(t, .007), (0, 0, 1.04 + .06 * w))
    return kare


# ---------------------------------------------------------------- son
def c_son(sure):
    """Ankara Kalesi'nin önünde kazaklı üçlü; tepede ANKARA yazısı."""
    oda_havasi("#BFE0FF", .62, "#DDEBFF", .004, .25)
    gok()
    bozkir(70, -6, 40, .5, 5, "#9DB457", 5, 0)
    q, by = ankara_kalesi(1.0, True, 30)
    q.location = (-1.4, 15.0, .1)
    a = atakule(5.4)
    a.location = (3.6, 14.0, -.1)
    gunes((-.5, .8, -.8), 2.8, "#FFF0D0", .03)
    M = [Maskot("keci", "#FF6FA5"), Maskot("kedi", "#FFC22E"), Maskot("tavsan", "#3EC6FF")]
    X = (-.60, .02, .60)
    kf = Patlama(konfeti_mesh(b=.026), 130, (0, 1.2, .8), (1.8, 4.2), (0, .1, 1), .9, 2.6, 1.2, sure=2.1)
    isiklar((0, 0, .7), 80)
    c = Kamera(35)

    def kare(t):
        by.ayarla(t)
        for i, m in enumerate(M):
            z = abs(math.sin(6.6 * t + .9 * i))
            m.ayarla((X[i], .10 + .12 * (i == 1), .22 + .16 * z), .12 * (1 - i), 0, .06 * math.cos(13.2 * t + 1.8 * i), (.10 * math.sin(4 * t + i), -.04, .12 * math.sin(6.6 * t + i)), .25 * math.sin(6.6 * t + i), math.sin(6 * t), olcek=(.88, .88, .84)[i])
            m.yuz.ayarla(1.05 * kirp(t, .5 * i), (.3 * math.sin(3 * t + i), 0), 1.0, .30 + .35 * z, .5)
            m.kollar((-.42, -.10, .80 + .10 * z), (.42, -.10, .80 + .10 * z), ps="acik", pg="acik")
        kf.ayarla(t - .45)
        w = yumusat(t / sure)
        c.bak(np.array([.14 - .26 * w, -3.40 + .32 * w, 1.06]) + el_titremesi(t, .008), (0, .4, .92))
    return kare


CEKIM = {k[2:]: v for k, v in list(globals().items()) if k.startswith("c_")}
if __name__ == "__main__":
    main(CEKIM)
