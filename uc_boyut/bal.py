"""'Bal neden bozulmaz?' videosunun çekimleri: küflenen yiyecekler, yaşlanan arı, piramit, mezar, tozlu küp, mumya, dedektif arı, %17 su, mikrop baskını, şeker, çöl,
çoğalamayan mikrop, turnusol, damlalık, boksör molekül, dönen kapak, nem bulutu, köpüren bal."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cekimler import main  # noqa: E402
from ankara import isinli_fon  # noqa: E402
from antik import Ates, alev_mesh, bozkir, piramit  # noqa: E402
from ev import Kisi  # noqa: E402
from firtina import Yagmur  # noqa: E402
from gokcisim import Sayi3  # noqa: E402
from hellen import m_sakal, tut  # noqa: E402
from karakter import BulutK, GunesK, Terler, Yuz, m_saf  # noqa: E402
from kovan import *  # noqa: E402,F403
from kutuphane import _yalniz_kamera, kumas, lamba, oda_havasi, yumusat  # noqa: E402
from londra import pantolon  # noqa: E402
from okyanus import bulutlar, damla_mesh, kabarcik_mesh, kok  # noqa: E402
from ortak import Patlama, Ucusan, gecis, gok_perde, gunes, hale, kirp, kivilcim_mesh, konfeti_mesh, m_plastik, m_resim, resimli, sarsinti, yazi3, zipla  # noqa: E402
from sahne import Kamera, alan_isigi, el_titremesi  # noqa: E402
from saturn import puf_mesh  # noqa: E402
from varlik import _ara, _dag, halka  # noqa: E402
from yapi import TAU, Yapi, ekle, malzeme, rot, srgb, tas  # noqa: E402
from yeralti import mesale  # noqa: E402

ON = -math.pi / 2
TAHTA = "#C98242"


# ---------------------------------------------------------------- ortak
def isiklar(hedef=(0, 0, .8), k=1.0, dolgu="#FFD9A0"):
    h = np.asarray(hedef, float)
    a = alan_isigi(tuple(h + [-1.6, -2.9, 2.0]), hedef, 86 * k, 1.1, "#FFF6E6")
    b = alan_isigi(tuple(h + [2.1, -1.7, .9]), hedef, 30 * k, .9, dolgu)
    return a, b


def mutfak(duvar="#2FB4AC", k=1.0, masa=TAHTA):
    oda_havasi("#FFF0DC", .62, "#FFFFFF", .001, .1)
    fayans(duvar)
    masa_ustu(masa, 1.33)
    return isiklar((0, 0, .8), k)


def nes(ad, me, p=(0, 0, 0)):
    o = ekle(bpy.data.objects.new(ad, me))
    o.location = p
    return o


def gor(o, a):
    """Nesneyi ve çocuklarını göster/gizle."""
    for x in [o, *o.children_recursive]:
        x.hide_render = not bool(a)


def konus(t, f=8):
    return .12 + .5 * abs(math.sin(f * t))


# ---------------------------------------------------------------- 1: her şey bozuluyor, bal hariç
def c_kanca(sure):
    """Elma ve ekmek saniyeler içinde küfleniyor; kapağın üstündeki arı ile bal aynı."""
    mutfak()
    k = Kavanoz()
    a = Ari(.25)
    for s in (1, -1):
        o = kasa()
        o.location = (.70 * s, .10, 0)
    E = [nes("elma", elma(i, .20), (-.70, .04, .44)) for i in range(3)]
    B = []
    for i in range(3):
        o = ekmek(i, .44)
        o.location, o.rotation_euler = (.70, .06, .44), (-.10, 0, 0)
        B.append(o)
    kr = nes("kurt", kurtcuk(), (-.60, -.10, .56))
    sn = [nes("sinek", sinek(.026)) for _ in range(5)]
    P = [Patlama(puf_mesh(("#B9D8B0", "#8FB59A", "#E8F2DC"), .05), 14, (x, -.12, .66), (.5, 1.2), (0, -.4, .5), 1.2, 0, 3.0, sure=.45, tohum=3 + i) for i, x in enumerate((-.70, .70))]
    kv = Ucusan([kivilcim_mesh(.008, "#FFF2B8", 1.6), kivilcim_mesh(.006, "#FFFFFF", 1.8)], 16, (0, -.25, .10), (.46, .15, .95), (.6, 1.4), .5, 7, .4)
    c = Kamera(35)
    T1, T2 = .20, .58

    def kare(t):
        i = int(t >= T1) + int(t >= T2)
        z = 1.0 if i == 0 else 1 + .16 * math.exp(-9 * (t - (T1, T2)[i - 1])) * math.cos(26 * (t - (T1, T2)[i - 1]))
        for j in range(3):
            for o in (E[j], B[j]):
                gor(o, i == j)
                o.scale = (2 - z, 1, z)
        for p in P:
            p.ayarla(t - T2 if t >= T2 else t - T1)
        kr.scale = (max(1e-3, zipla(t - .72, .3)) * 1.25,) * 3
        kr.location.z = .60 + .02 * math.sin(16 * t)
        for j, o in enumerate(sn):
            m = (-.70 if j < 3 else .70, -.12, .78)
            q = 7 * t + 2.1 * j
            o.location = (m[0] + .22 * math.cos(q), m[1] + .14 * math.sin(q), m[2] + .10 * math.sin(1.7 * q + j))
            o.rotation_euler = (0, 0, q + math.pi / 2)
            o.scale = (1 if t > T2 - .1 else 1e-3,) * 3
        b = -1 if t < .62 else 1
        a.kok.location = (0, -.02, .94 + .235)
        kot = gecis(t, T1, T1 + .15)
        a.ayarla(t, ucus=.35, sag=(1.35, -.50, .55 + .10 * math.sin(14 * t)), sol=(-1.35, -.50, .55 + .10 * math.sin(14 * t + 2)), acik=1.15 * kirp(t, .3), bak=(.75 * b * kot, -.25 * kot), gul=1.0, agiz=konus(t), kas=.3)
        kv.ayarla(t + 1)
        w = yumusat(t / sure)
        c.bak(np.array([.10 - .20 * w, -3.46 + .20 * w, 1.16]) + el_titremesi(t, .006), (0, 0, .89))
    return kare


# ---------------------------------------------------------------- 2: arı yaşlandı, bal aynı
def c_yaslandi(sure):
    """Pencerede gün ve gece dönüyor; arının ak sakalı çıkıyor, bal hâlâ aynı."""
    L = mutfak("#3F9FD0")
    y = Yapi()                                                   # yuvarlak pencere
    halka(y, .47, .47, 0, .045, malzeme("cerceve", srgb("#FFF6E4"), .5, isima=.10), n=56, m=10, M=tas(.0, 1.30, 1.62) @ rot("X", math.pi / 2))
    y.nesne("cerceve", 40)
    G = []
    for ad, r in (("gun", "#8FDBFF"), ("gece", "#1B2359")):
        q = Yapi()
        q.donel([(0, .46, .46), (0, .001, .001)], m_saf(r, 1.0), n=56, M=tas(0, 1.305, 1.62) @ rot("X", math.pi / 2))
        G.append(_yalniz_kamera(q.nesne(ad, 0)))
    gn, ay_ = kok("gn"), kok("ay")
    q = Yapi()
    q.donel([(0, .12, .12), (0, .001, .001)], m_saf("#FFD42A", 1.1), n=30, M=rot("X", math.pi / 2))
    for i in range(10):
        b = TAU * i / 10
        q.ucgen([(.14 * math.cos(b - .16), 0, .14 * math.sin(b - .16)), (.14 * math.cos(b + .16), 0, .14 * math.sin(b + .16)), (.20 * math.cos(b), 0, .20 * math.sin(b))], [[0, 1, 2]], m_saf("#FFD42A", 1.1))
    _yalniz_kamera(q.nesne("gn", 0)).parent = gn
    q = Yapi()
    q.donel([(0, .11, .11), (0, .001, .001)], m_saf("#F3F1DC", 1.0), n=30, M=rot("X", math.pi / 2))
    q.donel([(0, .095, .095), (0, .001, .001)], m_saf("#1B2359", 1.0), n=30, M=tas(.05, -.002, .03) @ rot("X", math.pi / 2))
    _yalniz_kamera(q.nesne("ay", 0)).parent = ay_
    k = Kavanoz(r=.36, h=.78)
    a = Ari(.27)
    b_ = Ari(.27, kas="#F4F1E8")
    r = .27
    sk = kok("sakal")
    y, m = Yapi(), m_sakal()
    q = np.random.default_rng(4)
    for i in range(46):
        u, v = q.uniform(-1, 1), q.uniform(0, 1)
        gen = .62 * (1 - .55 * v)
        y.kure(r * q.uniform(.13, .20) * (1 - .25 * v), m, c=(u * gen * r, -(.95 + .10 * math.sin(3 * u)) * r + .22 * abs(u) * r, -(.36 + .95 * v) * r + .16 * u * u * r), nu=8, nv=12)
    for s in (1, -1):
        y.kure((.24 * r, .12 * r, .10 * r), m, c=(s * .20 * r, -1.08 * r, -.10 * r), nu=8, nv=14, M=np.eye(4))
    y.nesne("sakal", 60).parent = sk
    sk.parent = b_.ic
    y = Yapi()
    y.boru(_ara([(0, 0, -.42), (0, 0, .10), (0, 0, .22), (.05, 0, .28), (.11, 0, .24)], 6), .018, malzeme("baston", srgb("#7A4A22"), .5), n=10)
    bs = y.nesne("baston", 60)
    s3 = Sayi3(.21, "#FFFFFF", "#C2361F")
    s3.kok.location, s3.kok.rotation_euler = (-.60, -.36, 1.10), (0, -.06, 0)
    yl = yazi3("YIL", .13, m_plastik("yil", "#FFD21E", .3, isima=.4), .035, .004, kenar=m_plastik("yil_k", "#8E2413", .5))
    yl.location = (-.60, -.36, .88)
    A = [ag(.34), ag(.30)]
    A[0].location, A[1].location, A[1].rotation_euler = (-.36, -.40, .66), (.33, -.38, .69), (0, 0, math.pi)
    pf = Patlama(puf_mesh(("#FFFFFF", "#F1EDE2", "#E3DCCB"), .06), 22, (0, -.30, 1.20), (.7, 1.7), (0, -.5, .3), 1.3, 0, 3.0, sure=.5)
    c = Kamera(35)
    TD = .40

    def kare(t):
        f = 3.1 * t + .15                                        # gün sayısı
        g = f % 1
        gun = g < .5
        G[0].hide_render, G[1].hide_render = not gun, gun
        for o, p, v in ((gn, g / .5, gun), (ay_, (g - .5) / .5, not gun)):
            u = -1 + 2 * p
            o.location = (.36 * u, 1.29, 1.62 + .20 - .34 * u * u)
            o.scale = (1.0 if v else 1e-3,) * 3
        e = .5 + .5 * math.cos(TAU * (g - .25))
        L[0].data.energy, L[1].data.energy = 34 + 62 * e, 14 + 20 * e
        L[0].data.color = tuple(np.array([.62, .72, 1.0]) * (1 - e) + np.array([1, .95, .86]) * e)
        yas = t >= TD
        gor(a.kok, not yas)
        gor(b_.kok, yas)
        gor(bs, yas)
        for x, h in ((a, 0), (b_, 0)):
            x.kok.location = (.02, -.02, .92 + .24)
            x.kok.rotation_euler = (.10 * yas, .05 * math.sin(20 * t) * yas, 0)
        a.ayarla(t, ucus=.3, acik=1.1, agiz=.2)
        b_.ayarla(t, ucus=.08, sag=(1.35, -.75, .15 + .05 * math.sin(20 * t)), sol=(-1.2, -.5, -.45), ps="yumruk", acik=.62 * kirp(t, .35), gul=.7, agiz=.16, kas=.25)
        sk.scale = (max(1e-3, zipla(t - TD, .35)),) * 3
        bs.location = (.02 + 1.38 * r, -.24, 1.16 + .04 + .013 * math.sin(20 * t))
        for o in A:
            o.scale = (max(1e-3, gecis(t, TD, TD + .4)),) * 3
        pf.ayarla(t - TD + .04)
        s3.ayarla(int(min(999, 1 + 998 * gecis(t, .05, 1.05))))
        w = yumusat(t / sure)
        c.bak(np.array([-.10 + .12 * w, -3.20 + .20 * w, 1.24]) + el_titremesi(t, .006), (-.06, 0, .92))
    return kare


# ---------------------------------------------------------------- 3: kâşif piramitlerde
def kasif(yer_, poz, olcek=.92, don=ON):
    k = Kisi(yer_, don, olcek, poz, giysi=kumas("#CDAA6E"), sac="#5A3A22", biyik="#5A3A22", etek=False, ek=kasif_ek())
    pantolon("#8A6A3E", "#5A3A22").parent = k.o
    return k


def c_arkeolog(sure):
    """Kâşif büyütecini gözüne kaldırıyor: camda kocaman bir göz."""
    oda_havasi("#FFF2D8", .75, "#FFFFFF", .001, .1)
    gok_perde("#69C7F2", .95)
    gunes((-.5, .8, -.8), 3.0, "#FFF0D0", .06)
    bozkir(renk="#EBC47A")
    for x, y_, b in ((-3.4, 9.0, 5.2), (3.6, 11, 6.4), (-.4, 17, 5.0)):
        p = piramit(b, .68 * b, 12)
        p.location = (x, y_, 0)
    bulutlar([(-3, 26, 13, 1.6), (5, 27, 15.5, 1.9)])
    alan_isigi((-1.3, -2.4, 2.4), (0, 0, 1.4), 40, .9, "#FFF1DA")

    def poz(t):
        u = gecis(t, .04, .20)
        return dict(eller=((.20 + .14 * u, .20 - .10 * u, 1.02 + .56 * u), (.16, -.30, 1.02)), goz=1.25, bak=(0, 0), agiz=.20 + .3 * u, gul=.9, kas=.35, bas=(.06 * math.sin(9 * t), .04), egim=.06 * u)
    k = kasif((0, 0, 0), poz)
    bt = kok("buyutec")
    y = Yapi()
    halka(y, .118, .118, 0, .014, malzeme("hel_altin0.55", srgb("#F0B030"), .26, metal=.55, isima=.10), n=44, m=10, M=rot("X", math.pi / 2))
    y.boru(np.array([[.02, 0, -.13], [.06, 0, -.23], [.09, 0, -.33]]), [.014, .020, .018], malzeme("sap", srgb("#5A2C14"), .5), n=11)
    y.nesne("buyutec", 60).parent = bt
    y = Yapi()
    y.kure((.104, .050, .104), malzeme("goz_ak", srgb("#FCFBF5"), .15, kat=.6), nu=20, nv=32)
    y.kure((.056, .020, .056), malzeme("bg_iris", srgb("#7A4A1E"), .2, kat=.8), c=(0, -.040, 0), nu=14, nv=24)
    y.kure((.032, .012, .032), malzeme("goz_kara", srgb("#17130F"), .12, kat=.8), c=(0, -.054, 0), nu=12, nv=20)
    y.kure((.012, .006, .012), malzeme("goz_parlak", srgb("#FFFFFF"), .1, isima=1.0), c=(-.018, -.066, .020), nu=8, nv=12)
    gz = y.nesne("goz", 60)
    gz.parent = bt
    c = Kamera(35)

    def kare(t):
        k.ayarla(t)
        u = gecis(t, .04, .20)
        bt.location = (.10, -.30 - .04 * u, 1.10 + .50 * u)
        s = 1 + .10 * math.sin(16 * t) * math.exp(-4 * t)
        bt.scale = (s,) * 3
        gz.scale = (max(1e-3, zipla(t - .14, .25)),) * 3
        w = yumusat(t / sure)
        c.bak(np.array([-.16 + .12 * w, -2.35 + .30 * w, 1.36]) + el_titremesi(t, .006), (.02, 0, 1.40))
    return kare


# ---------------------------------------------------------------- 4: mezar
def mezar(isik=1.0, duvar_y=1.30):
    """Hiyeroglifli mezar odası."""
    oda_havasi("#E9A95C", .20 * isik, "#2A1A0C", .010, .3)
    o = resimli("d", 3.6, 3.6, m_resim("misir_duvar", .9, isima=.10))
    o.location = (0, duvar_y, 1.55)
    y = Yapi()
    y.kutu((-4, -4, -.12), (4, duvar_y + .1, 0), malzeme("mezar_yer", srgb("#C2914F"), .95, leke=.3, leke_olcek=3), .01)
    for s in (1, -1):
        y.kutu((s * 1.60 - .22, duvar_y - .46, 0), (s * 1.60 + .22, duvar_y + .05, 3.4), malzeme("mezar_sutun", srgb("#D9A862"), .9, leke=.25, leke_olcek=4), .03)
    y.nesne("mezar", 20)


def mesale_yak(guc=30):
    ms, h = mesale(.62)
    A = [nes("alev", alev_mesh(.26, .072)), nes("alev", alev_mesh(.18, .05))]
    for o in A:
        o.parent = ms
        o.visible_shadow = False
    l = lamba((0, 0, h + .16), guc, "#FFB45A", .10)
    l.parent = ms

    def oyna(t):
        for i, o in enumerate(A):
            o.location = (.012 * math.sin(17 * t + i), 0, h - .05)
            o.scale = (1 + .12 * math.sin(23 * t + 2 * i), 1, 1 + .20 * math.sin(19 * t + 1.3 * i))
        l.data.energy = guc * (1 + .16 * math.sin(21 * t) + .08 * math.sin(37 * t))
    return ms, oyna


def c_mezar(sure):
    """Kâşif meşaleyle odaya giriyor; lahitlerin gözleri onu izliyor."""
    mezar()
    LH = []
    for x in (-.72, .72):
        l, yz = lahit()
        l.location, l.scale = (x, .72, 0), (.92,) * 3
        LH.append((l, yz, x))
    alan_isigi((0, -3.0, 2.4), (0, .4, 1.1), 62, 1.4, "#FFE2B8")

    def adim(t):
        return -1.75 + 1.75 * gecis(t, -.12, .62)

    def poz(t):
        k = 1 - gecis(t, .45, .62)
        return dict(eller=((.34, .30, 1.36 + .02 * math.sin(9 * t)), (.18 + .06 * math.sin(11 * t) * k, -.28, 1.04)), goz=1.35, bak=(.6 * math.sin(6 * t) * (t > .5), .2), agiz=.35, gul=.6, kas=.5, bas=(-.35 * k + .30 * math.sin(7 * (t - .5)) * (t > .5), .04))
    k = kasif((0, -.10, 0), poz, .90)
    ms, oyna = mesale_yak(26)
    c = Kamera(35)

    def kare(t):
        q = 1 - gecis(t, .45, .62)
        k.o.location = (adim(t), -.10, .035 * abs(math.sin(13 * t)) * q)
        k.o.rotation_euler = (0, 0, ON + .55 * q)
        k.ayarla(t)
        tut(ms, k, (.36, .30, 1.34), (.52, .34, 1.90))
        oyna(t)
        for l, yz, x in LH:
            d = np.clip((adim(t) - x) * 1.1, -.9, .9)
            yz.ayarla(acik=1.35, bak=(d, 0), gul=.2, agiz=0, kas=.4 * math.sin(12 * t))
        w = yumusat(t / sure)
        c.bak(np.array([.14 - .10 * w, -3.35 + .25 * w, 1.20]) + el_titremesi(t, .007), (0, .2, 1.12))
    return kare


# ---------------------------------------------------------------- 5: binlerce yıllık toz
def c_toz(sure):
    """Nişteki gri küp; kâşif üfleyince tozu kalkıyor, altından renkli küp çıkıyor."""
    mezar(1.3, 1.0)
    alan_isigi((-1.2, -2.6, 2.2), (0, 0, .9), 104, 1.0, "#FFE9C8")
    y = Yapi()
    y.kutu((-.62, -.42, 0), (.95, .60, .56), malzeme("mezar_sutun", srgb("#D9A862"), .9, leke=.25, leke_olcek=4), .03)
    y.nesne("kaide", 30)
    k1, _ = misir_kupu(.66)
    k2, _ = misir_kupu(.66)
    toz = malzeme("toz_kup", srgb("#A79D8E"), 1.0, leke=.35, leke_olcek=6, kabart=(30, .8))
    for o in [k2, *k2.children_recursive]:
        if o.type == "MESH":
            for i in range(len(o.data.materials)):
                o.data.materials[i] = toz
    A = [ag(.42), ag(.36)]
    for o in (k1, k2):
        o.location = (.30, 0, .56)
    A[0].location = (.04, -.24, 1.24)
    A[1].location, A[1].rotation_euler = (.62, -.24, 1.20), (0, 0, math.pi)

    def poz(t):
        u, p = gecis(t, .0, .20), gecis(t, .22, .32) * (1 - gecis(t, .62, .74))
        return dict(eller=((.22, .26, 1.02), (.22, -.26, 1.02)), goz=1.2 - .9 * p, bak=(0, -.2), agiz=.25 + .20 * p - .15 * u * (1 - p), gul=-.9 * p + .5 * (1 - p), kas=.4, egim=-.12 * u * (1 - p) + .24 * p, bas=(0, -.02))
    k = kasif((-.44, -.06, .02), poz, .84, .05 - .50)
    pf = Patlama(puf_mesh(("#D8CDBB", "#BFB29E", "#EDE4D4"), .062), 44, (.30, -.20, .92), (1.4, 4.2), (.9, -.25, .55), 1.0, -.5, 2.4, (.6, 1.5), 5, .46)
    pr = Ucusan([kivilcim_mesh(.008, "#FFE9A0", 1.8)], 24, (.30, -.10, .55), (.42, .3, .95), (.7, 1.4), .6, 4, .4)
    c = Kamera(35)
    T = .30

    def kare(t):
        k.ayarla(t)
        gor(k2, t < T + .05)
        gor(k1, t >= T + .05)
        for o in A:
            o.scale = (max(1e-3, 1 - gecis(t, T, T + .14)),) * 3
        pf.ayarla(t - T)
        pr.ayarla(t + 1, gecis(t, T + .1, T + .3))
        z = 1 + .10 * math.exp(-8 * max(0, t - T)) * math.sin(28 * (t - T)) * (t > T)
        k1.scale = (2 - z, 2 - z, z)
        w = yumusat(t / sure)
        c.bak(np.array([.02, -2.95 + .30 * w, 1.20]) + el_titremesi(t, .007), (.0, 0, 1.06))
    return kare


# ---------------------------------------------------------------- 6: bal küpü ve mumya
def c_mumya(sure):
    """Bez kapak fırlıyor, altın ışık çıkıyor; arkadan kaşıklı bir mumya yanaşıyor."""
    mezar(1.2, 1.55)
    alan_isigi((-1.4, -2.8, 2.2), (0, 0, 1.0), 92, 1.1, "#FFE9C8")
    y = Yapi()
    y.kutu((-.60, -.62, 0), (.60, -.02, .42), malzeme("mezar_sutun", srgb("#D9A862"), .9, leke=.25, leke_olcek=4), .03)
    y.nesne("kaide", 30)
    kp, bz = misir_kupu(.52)
    kp.location = (0, -.34, .42)
    y = Yapi()
    y.kure((.105, .105, .045), m_bal(), nu=12, nv=26)
    b = y.nesne("bal", 60)
    b.parent, b.location = kp, (0, 0, .50)
    ik = kok("yan_kup")
    for x, q, c1, c2 in ((-.40, .36, "#C9733C", "#B5361F"), (.40, .40, "#E0A764", "#2E7F6E")):
        o, _ = misir_kupu(q, c1, c2)
        o.location = (x, -.30, .42)
        o.parent = ik

    def poz(t):
        a, d = gecis(t, .30, .55), gecis(t, .98, 1.16)
        return dict(eller=((.26 + .02 * a, .26 - .08 * a, 1.16 + .30 * a * (1 - d) + .10 * d), (.26 + .02 * a, -.26 + .08 * a, 1.16 + .30 * a * (1 - d) + .10 * d)), goz=1.1 + .3 * a, bak=(.9 * d, -.3 * (1 - d)), agiz=.15 + .65 * a * (1 - .5 * d) + .1 * math.sin(20 * t) * a, gul=.9 - .9 * d, kas=.4 + .4 * a, bas=(.62 * d, .12 * (1 - a)), egim=.05)
    k = kasif((-.30, .34, 0), poz, .92)

    def poz2(t):
        d = gecis(t, .86, 1.10)
        s = gecis(t, 1.30, 1.45)
        return dict(eller=((.34, .16 - .02 * s, 1.30 + .26 * d + .04 * math.sin(16 * t) * s), (.34, -.14, 1.36 + .12 * d)), goz=1.35 * kirp(t, .1), bak=(-.6 * (1 - s), -.4 * (1 - s)), agiz=.15 + .5 * s * abs(math.sin(9 * t)), gul=1.0, kas=.4, bas=(-.25 * (1 - s), .05), egim=.05)
    m = Kisi((.95, .62, 0), ON, .92, poz2, giysi=malzeme("sargi", srgb("#E9DDBF"), .95, leke=.12, leke_olcek=9, kabart=(50, .4)), ten=malzeme("mumya_ten", srgb("#D9CBA2"), .9), sac=None, ek=mumya_ek())
    y = Yapi()                                                    # tahta kaşık
    y.boru(np.array([[0, 0, -.12], [0, 0, .20], [0, 0, .42]]), [.014, .012, .016], malzeme("kasik_ahsap", srgb("#C98A4A"), .6, leke=.3, leke_olcek=8), n=10)
    y.kure((.056, .024, .078), malzeme("kasik_ahsap", srgb("#C98A4A"), .6), c=(0, 0, .48), nu=12, nv=20)
    ks = y.nesne("kasik", 60)
    h = hale(.55, "#FFC94A", 1.0)
    h.location = (0, -.20, 1.02)
    l = lamba((0, -.40, 1.10), 0, "#FFB83A", .08)
    kv = Ucusan([kivilcim_mesh(.009, "#FFE48A", 1.8), kivilcim_mesh(.006, "#FFFFFF", 2.0)], 34, (0, -.40, .90), (.34, .16, .95), (.7, 1.5), .75, 6, .4)
    pf = Patlama(puf_mesh(("#E7D8B8", "#D2BE94"), .05), 18, (0, -.42, .95), (.8, 1.9), (0, -.4, 1), .9, .5, 2.4, sure=.55)
    c = Kamera(35)
    T = .22

    def kare(t):
        k.ayarla(t)
        g = gecis(t, .80, 1.12)
        m.o.location = (1.35 - .73 * g, .56, 0)
        m.o.rotation_euler = (0, -.16 * g, ON - .20 * g)
        m.ayarla(t)
        tut(ks, m, (.36, .17, 1.52), (.40, .20, 1.95))
        q = max(0, t - T)
        bz.location = (.75 * q, -.55 * q, 1.9 * q - 3.2 * q * q)
        bz.rotation_euler = (2.2 * q, 5.0 * q, 0)
        a = gecis(t, T, T + .22)
        h.scale = (max(1e-3, a * (1 + .05 * math.sin(9 * t))),) * 3
        l.data.energy = 15 * a
        kv.ayarla(t + .6, a)
        pf.ayarla(t - T)
        w = yumusat(t / sure)
        c.bak(np.array([.05 + .08 * w, -3.35 + .25 * w, 1.28]) + el_titremesi(t, .007), (.12 * w, 0, 1.14))
    return kare


# ---------------------------------------------------------------- 7: dedektif arı
def c_sir(sure):
    """Spot ışığı altında kavanoz; dedektif arı büyüteciyle dolanıp 'şşş' yapıyor."""
    from kutuphane import spot
    oda_havasi("#5A3FA8", .30, "#1C1038", .02, .4)
    y = Yapi()
    y.kutu((-6, 3.0, -1), (6, 3.1, 6), malzeme("sir_duvar", srgb("#4A2E96"), .9, isima=.10), 0)
    y.donel([(-.12, .95, .95), (-.02, .95, .95), (0, .92, .92), (0, .001, .001)], m_plastik("podyum", "#FF5D8A", .35, isima=.08), n=64)
    y.kutu((-6, -4, -.3), (6, 3.1, -.12), malzeme("sir_yer", srgb("#3A2280"), .6), 0)
    y.nesne("podyum", 40)
    k = Kavanoz(r=.36, h=.82, etiket=None)
    spot((0, -1.6, 4.2), (0, 0, .4), 420, 36, .5, "#FFF0C8")
    alan_isigi((-1.7, -2.6, 2.2), (0, 0, .8), 44, .9, "#FFE9C8")
    alan_isigi((1.9, .9, 1.7), (0, 0, .8), 46, .7, "#B48CFF")
    lamba((0, .55, .5), 8, "#FFB020", .2)
    a = Ari(.23)
    dedektif(a.ic, .23)
    bt = kok("buyutec")
    y = Yapi()
    halka(y, .125, .125, 0, .015, malzeme("hel_altin0.55", srgb("#F0B030"), .26, metal=.55, isima=.10), n=44, m=10, M=rot("X", math.pi / 2))
    y.boru(np.array([[.03, 0, -.13], [.07, 0, -.23], [.10, 0, -.32]]), [.015, .021, .019], malzeme("sap", srgb("#5A2C14"), .5), n=11)
    y.donel([(0, .118, .118), (.012, .001, .001)], m_saydam("mercek", "#CFF3FF", .16, .10, 1.6), n=40, M=rot("X", math.pi / 2))
    y.nesne("buyutec", 60).parent = bt
    S = []                                                       # soru işaretleri
    for i, (x, z, b) in enumerate(((-.60, 1.30, .30), (.62, 1.42, .34), (.66, .92, .24))):
        o = yazi3("?", b, m_plastik("soru", "#FFE04A", .3, isima=.45), b * .22, b * .03, kenar=m_plastik("soru_k", "#C2361F", .5))
        o.location = (x, .15, z)
        S.append((o, z, i))
    c = Kamera(35)

    def kare(t):
        u = gecis(t, 0, .62)
        s = gecis(t, .78, .92)
        a.kok.location = (-.62 + .62 * u, -.52, .74 + .30 * math.sin(math.pi * u) + .33 * u)
        a.kok.rotation_euler = (0, .22 * (1 - u) - .10 * s, .55 * (1 - u) - .2 * s)
        a.ayarla(t, sag=(.95 - .74 * s, -1.05 - .30 * s, .10 - .10 * s), sol=(-1.05, -.95, -.10 - .3 * s), ps="isaret" if t > .78 else "yumruk", pg="yumruk", acik=1.1 if t < .8 else (1.1, .12), bak=(.4 * math.sin(7 * t) * (1 - s), -.3 * (1 - s)), gul=.7, agiz=.25 * (1 - s), kas=.3)
        bt.location = np.array(a.kok.location) + [-.23 * 1.22, -.30, .07 + .02 * math.sin(7 * t) - .07 * s]
        for o, z, i in S:
            o.location.z = z + .04 * math.sin(5 * t + 2 * i)
            o.rotation_euler = (0, .16 * math.sin(4 * t + i), .3 * math.sin(3 * t + i))
            o.scale = (max(1e-3, zipla(t - .06 - .12 * i, .3)),) * 3
        w = yumusat(t / sure)
        c.bak(np.array([0, -3.35 + .40 * w, 1.06]) + el_titremesi(t, .005), (0, 0, .88))
    return kare


# ---------------------------------------------------------------- 8: yalnız %17 su
def c_su(sure):
    """Kavanoz biçiminde yüz petek gözü: on yedisi maviye dönüyor; yalnız kalan damla."""
    oda_havasi("#FFF0DC", .75, "#FFFFFF", .001, .1)
    y = Yapi()
    y.kutu((-6, 2.0, -3), (6, 2.1, 6), malzeme("su_duvar", srgb("#1F8FC4"), .9, isima=.16), 0)
    y.nesne("duvar", 0)
    isiklar((0, 0, .9), 1.05, "#C8E9FF")
    r = .088
    dx, dz = 1.5 * r, math.sqrt(3) * r
    G = []                                                       # kavanoz biçimi: sütun sütun toplam 100 göz
    for i in range(10):
        for j in range(10):
            G.append(((i - 4.5) * dx, dz * (j + .5 * (i % 2))))
    G = np.array(G)
    G[:, 1] -= G[:, 1].min()
    assert len(G) == 100
    sr = np.lexsort((np.abs(G[:, 0]), np.round(G[:, 1] / dz * 1.0)))
    H = {}
    for ad, c_ in (("bal", "#FFB01E"), ("su", "#2FA8F5")):
        y = Yapi()
        y.donel([(-.05, .93 * r, .93 * r), (.02, .93 * r, .93 * r), (.034, .84 * r, .84 * r), (.030, .001, .001)], m_plastik("goz_" + ad, c_, .16, isima=.26), n=6, M=rot("X", math.pi / 2))
        H[ad] = y.mesh("goz_" + ad, 20)
    kk = kok("kavanoz")
    kk.location = (0, 0, .30)
    O = []
    for n, i in enumerate(sr):
        x, z = G[i]
        L = [nes("g", H["bal"], (x, 0, z)), nes("s", H["su"], (x, -.004, z))]
        for o in L:
            o.parent = kk
        O.append((L, n, z))
    ust = G[:, 1].max()
    y, m = Yapi(), m_saydam("kav_cizgi", "#FFFFFF", .75, .2, 1.0)
    w0 = 5.55 * dx
    P = [(-w0 + .06, 0, -.15), (-w0, 0, -.07), (-w0, 0, ust - .06), (-w0 + .16, 0, ust + .13), (-w0 + .16, 0, ust + .20)]
    for s in (1, -1):
        y.boru(_ara([(s * a, b, c_) for a, b, c_ in P], 5), .022, m, n=10)
    y.boru(np.array([[-w0 + .06, 0, -.15], [w0 - .06, 0, -.15]]), .022, m, n=10)
    y.nesne("cizgi", 60).parent = kk
    y = Yapi()
    y.kutu((-w0 + .11, -.06, ust + .20), (w0 - .11, .06, ust + .33), m_plastik("kapak#E8283C", "#E8283C", .3, isima=.08), .03)
    y.nesne("kapak", 40).parent = kk
    d = SuDamlasi(.135)
    pf = Patlama([damla_mesh(.018), damla_mesh(.012, "#FFFFFF")], 26, (.0, -.45, .54), (.8, 1.9), (0, -.2, 1), .9, 3.4, 1.4, sure=.7)
    c = Kamera(35)

    def kare(t):
        for L, n, z in O:
            su = n < 17
            an = .10 + .022 * n
            L[0].scale = (max(1e-3, zipla(t + .45 - .0035 * n, .3, 1.2)) * (1 if not su or t < an else 1e-3),) * 3
            L[1].scale = (max(1e-3, zipla(t - an, .22, 2.6)) if su else 1e-3,) * 3
            L[1].location.y = -.004 - .05 * su * math.exp(-7 * max(0, t - an))
        q = t - .72
        d.kok.location = (0, -.50, .22 + (.60 * math.sin(math.pi * min(1, q / .30)) * .4 if 0 < q < .30 else 0) - (.6 if q < 0 else 0))
        d.kok.scale = (max(1e-3, zipla(q, .3)) * 1.25,) * 3
        d.ayarla(t, sag=(1.45, -.4, 1.0 + .25 * math.sin(9 * t)), sol=(-1.45, -.4, 1.0 - .25 * math.sin(9 * t)), bak=(.7 * math.sin(5.5 * (t - .8)), .1), agiz=.2 + .2 * abs(math.sin(7 * t)), acik=1.2 * kirp(t, .4))
        pf.ayarla(q)
        w = yumusat(t / sure)
        c.bak(np.array([.10 - .20 * w, -4.85 + .30 * w, 1.0]) + el_titremesi(t, .006), (0, 0, .84))
    return kare


# ---------------------------------------------------------------- 9: mikrop baskını
def havuz(r=1.15, z=.0, dip=.13):
    """Kocaman kavanozun ağzı: camın halkası ve içindeki bal."""
    y = Yapi()
    b = np.linspace(0, 1, 26)
    y.donel([(z - dip + .012 * math.sin(9 * q), max(.001, .97 * r * q), max(.001, .97 * r * q)) for q in b][::-1], m_bal("bal_yuz", "#FFC02A", "#FFA21A", .50, .12), n=90)
    y.nesne("bal", 60)
    y = Yapi()
    halka(y, r, r, z, .055, m_saydam("agiz", "#EAF7FF", .42, .55, 1.4), n=90, m=14)
    y.donel([(z, 1.03 * r, 1.03 * r), (z - .8, 1.10 * r, 1.10 * r)], m_saydam("yan", "#EAF7FF", .22, .5, 1.6), n=90)
    golgesiz(y.nesne("cam", 60))


def mor_hava():
    oda_havasi("#C9B4FF", .55, "#FFFFFF", .001, .1)
    f = isinli_fon("#5B35B5", "#6B45CC", (0, 3.4, .9), 13, 7.5)
    return f


def c_mikrop(sure):
    """Bakteriler ve mantar, çatal bıçakla kavanozun ağzına konuyor."""
    f = mor_hava()
    isiklar((0, 0, .5), 1.0, "#C9FFB0")
    havuz(1.05, .02)
    M = [Mikrop("kok", "#A45BF0", .225), Mikrop("basil", "#6CCB3A", .205), Mikrop("mantar", "#F0483C", .215)]
    Y = [(-.56, -.46, -.02), (.57, -.44, -.03), (.0, -.56, .05)]
    AN = [.12, .26, .70]
    cat = []
    for i in range(2):                                          # çatal
        y, m = Yapi(), malzeme("catal", srgb("#DDE3EE"), .25, metal=.5, isima=.10)
        y.boru(np.array([[0, 0, -.16], [0, 0, .10]]), [.014, .011], m, n=9)
        y.kutu((-.034, -.008, .10), (.034, .008, .13), m, .004)
        for x in (-.028, 0, .028):
            y.boru(np.array([[x, 0, .12], [x, 0, .22]]), [.008, .005], m, n=7)
        cat.append(y.nesne("catal", 50))
    P = [Patlama([damla(.022), damla(.014)], 16, (p[0], p[1] - .1, .02), (.8, 1.9), (0, -.3, 1), .8, 5.0, .8, sure=.6, tohum=3 + i) for i, p in enumerate(Y)]
    c = Kamera(35)

    def kare(t):
        f.rotation_euler = (0, .5 * t, 0)
        for i, (m, p, an) in enumerate(zip(M, Y, AN)):
            q = t - an
            z = 3.2 * max(0, -q) ** 1 * 2.2 if q < 0 else 0
            sq = .30 * math.exp(-9 * q) * math.cos(24 * q) if q > 0 else 0
            m.kok.location = (p[0], p[1], p[2] + z)
            m.kok.scale = (1 + sq, 1 + sq, 1 - sq)
            h = .12 * math.sin(14 * t + i)
            sag, sol = (1.45, -.55, 1.25 + h), (-1.45, -.55, 1.25 - h)
            m.ayarla(t + i, sag=sag, sol=sol, ps="yumruk", pg="yumruk" if i < 2 else "acik", agiz=.35 + .55 * abs(math.sin(11 * t + i)), gul=1.0, kizgin=.95, acik=1.0, bak=(0, -.1))
            P[i].ayarla(q)
        for i, o in enumerate(cat):
            r = M[i].r
            o.location = np.array(M[i].kok.location) + [(1 if i else -1) * 1.50 * r, -.62 * r, (1.42 + (.6 if i else -.6) * math.sin(14 * t + i)) * r]
            o.rotation_euler = (0, .16 * math.sin(14 * t), 0)
        w = yumusat(t / sure)
        s = sum(sarsinti(t, an, .03) for an in AN)
        c.bak(np.array([.16 - .24 * w, -3.45 + .20 * w, 1.42 + s]), (0, -.3, .42 + s))
    return kare


# ---------------------------------------------------------------- 10: aşırı şekerli
def c_seker(sure):
    """Balın içine saplanan mikropların üstüne küp şeker yağıyor."""
    f = mor_hava()
    isiklar((0, 0, .5), 1.05, "#FFD9A0")
    havuz(1.05, .22, .05)
    M = [(Mikrop("kok", "#A45BF0", .26), (-.44, -.30, .05)), (Mikrop("basil", "#6CCB3A", .24), (.46, -.30, -.02))]
    T = [Terler(m.ic, [(-.9 * m.r, -.4 * m.r, 1.9 * m.r), (.9 * m.r, -.4 * m.r, 1.9 * m.r)], .018) for m, _ in M]
    r = np.random.default_rng(5)
    K = []
    for i in range(46):
        o = nes("seker", seker(.105))
        K.append((o, r.uniform(-.98, .98), r.uniform(-.95, .35), r.uniform(-.35, .78), r.uniform(0, 6, 3), r.uniform(.8, 1.15)))
    y = Yapi()
    halkalar = []
    for m, p in M:                                              # gövdeyi saran bal yakası
        q = Yapi()
        q.donel([(-.02, .42, .40), (.0, .34, .32), (.035, .275, .26), (.030, .22, .21), (.0, .16, .15)], m_bal(), n=44)
        o = q.nesne("yaka", 60)
        o.location = (p[0], p[1], .172)
        halkalar.append(o)
    c = Kamera(35)

    def kare(t):
        f.rotation_euler = (0, .4 * t, 0)
        for i, (m, p) in enumerate(M):
            b = .05 * math.sin(13 * t + 2 * i)
            m.kok.location = (p[0], p[1], p[2] - .05 * gecis(t, 0, .9) + .5 * b * .5)
            h = .22 * math.sin(15 * t + i)
            m.ayarla(t + i, sag=(1.35, -.6, 1.75 + h), sol=(-1.35, -.6, 1.75 - h), egik=.12 * math.sin(11 * t + i), agiz=.55 + .3 * abs(math.sin(10 * t)), gul=-.7, kizgin=-.9, acik=1.35, kas=.6, bak=(0, .5), dis=False)
            T[i].ayarla(t, 1)
        for o, x, y_, an, w, b in K:
            q = t - an
            if q < 0:
                o.location, o.rotation_euler = (x, y_, .22 + 4.2 * -q), tuple(w + 3 * q)
            else:
                bat = .055 * gecis(q, 0, .5)
                sek = .10 * math.exp(-7 * q) * abs(math.sin(11 * q))
                o.location, o.rotation_euler = (x, y_, .205 - bat + sek), tuple(w)
            o.scale = (b if o.location.z < 2.7 else 1e-3,) * 3
        w = yumusat(t / sure)
        c.bak(np.array([-.12 + .22 * w, -3.10 + .20 * w, 1.62]) + el_titremesi(t, .006), (0, -.2, .50))
    return kare


# ---------------------------------------------------------------- 11: susuz çöl
def c_susuz(sure):
    """Bal rengi çölde sürünen, suyu çekilmiş mikroplar ve kızgın Güneş."""
    oda_havasi("#FFE2B0", .72, "#FFFFFF", .001, .1)
    gok_perde("#FFB94A", 1.0)
    gunes((-.35, .8, -.7), 2.8, "#FFE6B0", .05)
    bozkir(renk="#F2A93A", tumsek=.55, duz=2.2)
    alan_isigi((-1.4, -2.6, 2.0), (0, 0, .5), 40, 1.0, "#FFF1DA")
    gs = GunesK(.34)
    gs.kok.location = (.0, 2.4, 1.36)
    for o in gs.kok.children_recursive:
        o.visible_shadow = False
    M = [(Mikrop("kok", "#A45BF0", .28), (-.38, .10, 0), .0), (Mikrop("basil", "#6CCB3A", .26), (.36, .34, 0), .5)]
    y = Yapi()                                                   # tabela
    ah = malzeme("kasa", srgb("#D9A05A"), .7, leke=.3, leke_olcek=6)
    y.boru(np.array([[0, 0, -.1], [.01, 0, .74]]), [.028, .024], ah, n=9)
    y.kutu((-.27, -.045, .50), (.27, -.010, .76), ah, .012)
    tb = kok("tabela")
    y.nesne("tabela", 40).parent = tb
    yz = yazi3("SU YOK", .125, m_plastik("su_yok", "#C2281E", .5, isima=.10), .016, .002, en=.46)
    yz.parent, yz.location = tb, (0, -.050, .63)
    tb.location, tb.rotation_euler = (.74, 1.15, 0), (0, .07, -.10)
    kf = kok("kafatasi")                                         # kurumuş çalı
    q, r = Yapi(), np.random.default_rng(6)
    for i in range(16):
        d = r.normal(size=(4, 3))
        P = np.cumsum(np.vstack([[0, 0, 0], .07 * d]), 0)
        q.boru(_ara([tuple(p / max(1, np.linalg.norm(p) / .15)) for p in P], 4), .006, malzeme("cali", srgb("#8A5A2A"), .9), n=5)
    q.nesne("cali", 40).parent = kf
    dm = Ucusan([damla(.020, m_plastik("ter#7FD6FF", "#7FD6FF", .12, isima=.30))], 22, (-.05, -.45, .40), (.62, .15, .85), (.7, 1.3), 1.1, 5, 0)
    c = Kamera(35)

    def kare(t):
        gs.ayarla(t)
        gs.yuz.ayarla(acik=1.1, gul=1.0, agiz=.35 + .3 * abs(math.sin(9 * t)), kizgin=.7, bak=(-.1, -.7))
        for i, (m, p, f) in enumerate(M):
            s = math.sin(9 * t + 3 * f)
            m.kok.location = (p[0] - .10 * t + .02 * s, p[1] - .14 * t, 0)
            m.kok.rotation_euler = (.30, .10 * s, 0)
            m.ayarla(t + f, kuru=.55 + .45 * gecis(t, 0, .8), sag=(1.15, -1.15, .55 + .35 * s), sol=(-1.15, -1.15, .55 - .35 * s), agiz=.75, gul=-.8, kizgin=-1.0, kas=.2, acik=.62, bak=(.2, .5), dis=False)
        kf.location = (1.3 - 2.6 * t, .15, .14 + .10 * abs(math.sin(9 * t)))
        kf.rotation_euler = (0, -11 * t, 0)
        dm.ayarla(t + 1, 1 - .5 * gecis(t, .5, 1.0))
        w = yumusat(t / sure)
        c.bak(np.array([.10 - .16 * w, -3.25 + .25 * w, .80]) + el_titremesi(t, .007), (0, 0, .50))
    return kare


# ---------------------------------------------------------------- 12: çoğalamıyor
def c_cogalma(sure):
    """Mikrop ikiye bölünmeye çalışıyor; olmuyor, sönüp büzülüyor."""
    f = mor_hava()
    isiklar((0, 0, .6), 1.05, "#C9FFB0")
    y = Yapi()
    y.donel([(-.5, 1.0, 1.0), (-.03, 1.0, 1.0), (0, .96, .96), (0, .001, .001)], m_bal(), n=70)
    y.nesne("podyum", 50)
    A = [Mikrop("kok", "#A45BF0", .30), Mikrop("kok", "#A45BF0", .30)]
    pf = Patlama(puf_mesh(("#E9D8FF", "#C9A8F5", "#FFFFFF"), .06), 22, (0, -.25, .45), (.8, 1.9), (0, -.3, .5), 1.3, 0, 2.8, sure=.5)
    Z = []
    for i, (s, x) in enumerate((("1", -.60), ("2", .60))):
        o = yazi3(s, .32, m_plastik("sayi%d" % i, ("#FFFFFF", "#FFE04A")[i], .3, isima=.4), .07, .008, kenar=m_plastik("sayi_k", "#2B1766", .5))
        Z.append(o)
    ok = Yapi()
    ok.boru(np.array([[-.20, 0, 0], [.10, 0, 0]]), .030, m_plastik("ok", "#FFFFFF", .4, isima=.35), n=12)
    ok.ucgen([(.09, 0, .085), (.09, 0, -.085), (.23, 0, 0), (.09, .03, .085), (.09, .03, -.085), (.23, .03, 0)], [[0, 1, 2], [3, 5, 4], [0, 2, 5], [0, 5, 3], [1, 4, 5], [1, 5, 2]], m_plastik("ok", "#FFFFFF", .4, isima=.35))
    ok = ok.nesne("ok", 30)
    cr = Yapi()                                                  # kırmızı çarpı
    for s in (1, -1):
        cr.boru(np.array([[-.19, 0, -.19 * s], [.19, 0, .19 * s]]), .044, m_plastik("carpi", "#F0202E", .35, isima=.35), n=12)
    cr = cr.nesne("carpi", 60)
    c = Kamera(35)
    T = .52

    def kare(t):
        f.rotation_euler = (0, .4 * t, 0)
        g = gecis(t, 0, T) * (t < T)
        d = .17 * g + .012 * math.sin(48 * t) * (t < T)
        q = max(0, t - T)
        kr = gecis(t, T, T + .22)
        for i, (m, s) in enumerate(zip(A, (-1, 1))):
            m.kok.location = (s * d, 0, 0)
            m.kok.scale = (1 + .12 * g, 1, 1 - .06 * g)
            h = .08 * math.sin(30 * t)
            if t < T:
                m.ayarla(t, sag=(1.30 if s > 0 else .5, -.5 if s > 0 else .6, 1.0 + h), sol=(-1.30 if s < 0 else -.5, -.5 if s < 0 else .6, 1.0 - h), ps="yumruk", pg="yumruk", agiz=.55, gul=-.3, kizgin=1.0, acik=.75 - .4 * g, bak=(.4 * s, 0))
            else:
                m.ayarla(t, kuru=kr, sag=(1.15, -.35, .35), sol=(-1.15, -.35, .35), agiz=.4 + .15 * math.sin(9 * t), gul=-1.0, kizgin=-1.0, acik=(.55, .70), bak=(.5 * math.sin(11 * t), .5 * math.cos(11 * t)), dis=False, egik=.12 * math.sin(7 * t) * kr)
        gor(A[1].kok, t < T)
        pf.ayarla(t - T)
        for i, o in enumerate(Z):
            o.location = ((-.44, .44)[i], .25, 1.20 + .02 * math.sin(6 * t + i))
            o.scale = (max(1e-3, zipla(t - .02 - .10 * i, .25)),) * 3
        ok.location = (0, .25, 1.20)
        ok.scale = (max(1e-3, zipla(t - .06, .25)),) * 3
        cr.location = (.44, .16, 1.20)
        cr.scale = (max(1e-3, zipla(t - T - .04, .28)) * 1.1,) * 3
        w = yumusat(t / sure)
        c.bak(np.array([.06, -3.10 + .20 * w, 1.0 + sarsinti(t, T, .03)]) + el_titremesi(t, .005), (0, 0, .64))
    return kare


# ---------------------------------------------------------------- 13: asidik
def c_asidik(sure):
    """Turnusol kâğıdı bala batıp kırmızıya dönüyor; limon bile yüzünü buruşturuyor."""
    oda_havasi("#F2F8FF", .72, "#FFFFFF", .001, .1)
    fayans("#8FD3C0", 1.35)
    masa_ustu("#F2F4F8", 1.33)
    isiklar((0, 0, .8), 1.0)
    b = resimli("olcek", 1.62, .486, m_resim("asit_olcegi", .5, isima=.35), .03)
    b.location = (0, 1.10, 1.44)
    k = Kavanoz(r=.33, h=.62, kapak=False)
    k.kok.location = (.0, -.10, 0)
    a = Ari(.215)
    y = Yapi()                                                   # laboratuvar gözlüğü bandı
    halka(y, .985 * .215, .965 * .215, 0, .012, m_plastik("bant", "#2B2F3A", .5), n=44, m=8, M=tas(0, 0, .36 * .215) @ rot("X", .0))
    y.nesne("bant", 60).parent = a.ic
    st = kok("serit")
    y = Yapi()
    y.kutu((-.050, -.004, .20), (.050, .004, .62), malzeme("serit", srgb("#FFF3C4"), .8, isima=.10), .002)
    y.nesne("serit", 0).parent = st
    U = []
    for ad, c_ in (("sari", "#F4D94A"), ("kirmizi", "#EE3A2A")):
        y = Yapi()
        y.kutu((-.052, -.005, 0), (.052, .005, .21), m_plastik("uc" + ad, c_, .5, isima=.30), .002)
        o = y.nesne("uc", 0)
        o.parent = st
        U.append(o)
    lm = kok("limon")
    limon(.165).parent = lm
    ly = Yuz(lm, (0, -.145, .04), .040, "#FFE02E", iris="#4A7A1E", agiz_x=.2)
    from karakter import Kollar
    lk = Kollar(lm, .013, "#E3BE1C", "#FFFFFF", 1.2)
    lm.location = (.54, -.32, .20)
    gs = kok("ok")                                               # ölçeğin imleci
    y = Yapi()
    y.ucgen([(-.055, 0, .10), (.055, 0, .10), (0, 0, 0), (-.055, .03, .10), (.055, .03, .10), (0, .03, 0)], [[0, 2, 1], [3, 4, 5], [0, 3, 5], [0, 5, 2], [1, 2, 5], [1, 5, 4], [0, 1, 4], [0, 4, 3]], m_plastik("imlec", "#1E2430", .4, isima=.05))
    y.nesne("imlec", 30).parent = gs
    c = Kamera(35)

    def kare(t):
        d = gecis(t, .02, .18) * (1 - gecis(t, .30, .48))
        z = .72 - .36 * d
        st.location = (0, -.12, z)
        kir = t > .40
        U[0].hide_render, U[1].hide_render = kir, not kir
        p = zipla(t - .40, .3) if kir else 1
        U[1].scale = (.8 + .2 * p, 1, 1)
        a.kok.location = (.0, .06, z + .62 + .16)
        a.ayarla(t, ucus=.25, sag=(.62, -.95, -.74), sol=(-.62, -.95, -.74), ps="yumruk", pg="yumruk", acik=1.2, bak=(0, -.9 * (1 - gecis(t, .45, .6))), gul=.9, agiz=konus(t), kas=.4)
        x0, x1 = .10, -.40                                      # sarıdan kırmızı-turuncuya
        gs.location = (x0 + (x1 - x0) * gecis(t, .40, .62), 1.03, 1.665)
        e = gecis(t, .42, .56)
        tt = .012 * math.sin(44 * t) * e
        lm.rotation_euler = (0, .10 * math.sin(30 * t) * e, 0)
        lm.location.x = .54 + tt
        ly.ayarla(acik=1.1 - .98 * e, gul=.9 - 1.6 * e, agiz=.12 + .25 * e, kas=.2, kizgin=.9 * e, bak=(-.6, .4))
        lk.ayarla([((.14, -.03, .0), (.24, -.10, -.06 + .17 * e), (.03, 0, -.03)), ((-.14, -.03, .0), (-.24, -.10, -.06 + .17 * e), (-.03, 0, -.03))])
        w = yumusat(t / sure)
        c.bak(np.array([.10 - .10 * w, -3.22 + .20 * w, 1.10]) + el_titremesi(t, .005), (.04, 0, .97))
    return kare


# ---------------------------------------------------------------- 14: azıcık
def c_azicik(sure):
    """Damlalıktan bala minicik bir damla düşüyor."""
    oda_havasi("#DCEBFF", .66, "#FFFFFF", .001, .1)
    y = Yapi()
    y.kutu((-6, 2.4, -3), (6, 2.5, 6), malzeme("az_duvar", srgb("#2C6FD6"), .9, isima=.14), 0)
    y.nesne("duvar", 0)
    isiklar((0, 0, .6), 1.05, "#C8E9FF")
    havuz(.95, .10)
    dl = damlalik()
    a = Ari(.25)
    dm = nes("damla", damla(.040, m_plastik("peroksit_su", "#7CC8FF", .1, isima=.35)))
    H = []
    for i in range(3):
        y = Yapi()
        halka(y, 1, 1, 0, .05, m_bal("bal2", "#FFD25A", "#F09A1A", .5), n=54, m=8)
        H.append(y.nesne("halka", 60))
    pf = Patlama([damla(.018), damla(.012)], 18, (-.22, -.30, .0), (.7, 1.5), (0, -.1, 1), .6, 4.6, .8, sure=.6)
    kv = Patlama([kivilcim_mesh(.010, "#DFF3FF", 2.0)], 24, (-.22, -.30, .06), (.6, 1.7), (0, 0, 1), 1.0, 1.4, 1.8, sure=.7, tohum=8)
    c = Kamera(35)
    T0, T1 = .16, .40

    def kare(t):
        s = .012 * math.sin(20 * t)
        dl.location, dl.rotation_euler = (-.22, -.30, .56 + s), (0, .16, 0)
        a.kok.location = (.24, -.16, 1.12 + s)
        si = 1 + .18 * math.exp(-((t - T0) / .06) ** 2)
        a.ayarla(t, ucus=.3, sag=(1.25, -.55, .35), sol=(-1.36 * si, -.62, -.10), pg="yumruk", ps=1 if t > .45 else "acik", acik=(.35, 1.2) if t < T1 else 1.15, bak=(-.6, -.8) if t < T1 + .1 else (0, 0), gul=.9, agiz=.12 + .3 * gecis(t, T1, T1 + .1), kas=.3)
        q = np.clip((t - T0) / (T1 - T0), 0, 1)
        b = gecis(t, 0, T0)
        dm.location = (-.22, -.30, .54 - .045 * b - .52 * q * q)
        dm.scale = (max(1e-3, b) if t < T1 else 1e-3,) * 3
        for i, o in enumerate(H):
            u = np.clip((t - T1 - .08 * i) / .55, 0, 1)
            R = .04 + .46 * u ** .7
            o.location, o.scale = (-.22, -.30, -.022), (R, R, .30 * (1 - u) + 1e-3) if u > 0 else (1e-3,) * 3
        pf.ayarla(t - T1)
        kv.ayarla(t - T1)
        w = yumusat(t / sure)
        c.bak(np.array([-.04, -2.75 + .25 * w, 1.10]) + el_titremesi(t, .005), (.02, 0, .82))
    return kare


# ---------------------------------------------------------------- 15: hidrojen peroksit boks yapıyor
def c_peroksit(sure):
    """İki yüzlü H2O2 molekülü bal ringinde mikropları yumrukluyor."""
    f = isinli_fon("#E8451E", "#F2662E", (0, 3.2, .9), 13, 7.5)
    oda_havasi("#FFE8D0", .62, "#FFFFFF", .001, .1)
    isiklar((0, 0, .8), 1.1, "#FFE0A0")
    y = Yapi()
    y.kutu((-1.25, -.95, -.5), (1.25, 1.1, 0), m_bal(), .05)
    for x in (-1.12, 1.12):                                      # ring direkleri ve ipler
        for y_ in (-.0, .95):
            y.boru(np.array([[x, y_, 0], [x, y_, .92]]), .036, m_plastik("direk", "#FFFFFF", .4, isima=.1), n=14)
            y.kure(.055, m_plastik("direk_t", "#FFD21E", .3, isima=.15), c=(x, y_, .95), nu=10, nv=16)
    for z, c_ in ((.34, "#2E6BE0"), (.58, "#FFFFFF"), (.82, "#E8283C")):
        for a_, b_ in (((-1.12, .95), (1.12, .95)), ((-1.12, 0), (-1.12, .95)), ((1.12, 0), (1.12, .95))):
            y.boru(np.array([[*a_, z], [*b_, z]]), .013, m_plastik("ip" + c_, c_, .5, isima=.1), n=8)
    y.nesne("ring", 40)
    p = Peroksit(.185)
    M = [Mikrop("kok", "#A45BF0", .235), Mikrop("basil", "#6CCB3A", .21)]
    T = [.50, .98]
    PT = [Patlama([kivilcim_mesh(.016, "#FFE04A", 1.8), kivilcim_mesh(.012, "#FFFFFF", 2.0)], 26, (s * .56, -.42, .66), (1.3, 3.0), (s * .4, -.4, .4), 1.2, 1.0, 2.6, sure=.5, tohum=5 + i) for i, s in enumerate((-1, 1))]
    Y = []
    for i, s in enumerate((-1, 1)):                             # çarpma yıldızı
        q, m = Yapi(), m_plastik("carpma", "#FFE04A", .4, isima=.6)
        V, n = [(0, -.02, 0)], 11
        for j in range(2 * n):
            R = (.24, .125)[j % 2]
            V.append((R * math.cos(TAU * j / (2 * n)), 0, R * math.sin(TAU * j / (2 * n))))
        q.ucgen(V, [[0, j + 1, (j + 1) % (2 * n) + 1] for j in range(2 * n)] + [[0, (j + 1) % (2 * n) + 1, j + 1] for j in range(2 * n)], m)
        o = _yalniz_kamera(q.nesne("carpma", 0))
        o.location = (s * .56, -.62, .64)
        Y.append(o)
    kf = Patlama(konfeti_mesh(), 60, (0, -.3, 1.5), (.8, 2.2), (0, -.3, 1), 1.2, 2.2, 1.6, sure=1.2, tohum=9)
    for x, s, b, dz_ in ((-.215, "H", .28, 0), (-.075, "2", .15, -.08), (.075, "O", .28, 0), (.215, "2", .15, -.08)):  # ringin önündeki formül
        o = yazi3(s, b, m_plastik("h2o2", "#FFFFFF", .3, isima=.35), .03, .004, kenar=m_plastik("h2o2_k", "#7A1420", .5))
        o.location = (x, -.975, -.25 + dz_)
    for s in (1, -1):                                            # H harfleri
        o = yazi3("H", .115, m_plastik("h_harf", "#2B3A67", .4), .02, .003)
        o.parent, o.location = p.kok, (s * 1.55 * .185, -.66 * .185, 1.12 * .185)
    c = Kamera(35)

    def kare(t):
        f.rotation_euler = (0, .5 * t, 0)
        g = zipla(t, .32)
        zf = gecis(t, 1.30, 1.45)
        dans = .05 * math.sin(17 * t) * (1 - zf)
        p.kok.location = (dans, -.10, .60 + .04 * abs(math.sin(17 * t)) + .08 * zf * abs(math.sin(9 * t)))
        p.kok.rotation_euler = (0, .10 * math.sin(8.5 * t), 0)
        p.kok.scale = (max(1e-3, g),) * 3
        v = [math.exp(-((t - an) / .055) ** 2) if t < an else math.exp(-((t - an) / .13) ** 2) for an in T]
        h = .16 * math.sin(17 * t)
        sol = np.array([-1.75, -1.25, -.10 + h]) * (1 - zf) + np.array([-1.55, -.5, 2.35 + .2 * math.sin(14 * t)]) * zf
        sag = np.array([1.75, -1.25, -.10 - h]) * (1 - zf) + np.array([1.55, -.5, 2.35 - .2 * math.sin(14 * t)]) * zf
        sol = sol * (1 - v[0]) + np.array([-3.05, -1.7, .25]) * v[0]
        sag = sag * (1 - v[1]) + np.array([3.05, -1.7, .25]) * v[1]
        p.ayarla(t, sol=tuple(sol), sag=tuple(sag), acik=1.1, gul=.9 * zf + .1, agiz=.25 + .5 * zf, kizgin=.95 - 1.1 * zf, bak=((-.7 if t < .74 else .7) * (1 - zf), 0))
        for i, (m, s, an) in enumerate(zip(M, (-1, 1), T)):
            q = t - an
            gir = gecis(t, an - .42, an - .08)
            if q < 0:
                m.kok.location, m.kok.rotation_euler = (s * (1.75 - 1.02 * gir), -.22, .04 * abs(math.sin(14 * t))), (0, 0, 0)
                m.ayarla(t, sag=(1.25, -.7, 1.3 + .1 * math.sin(15 * t)), sol=(-1.25, -.7, 1.3), ps="yumruk", pg="yumruk", kizgin=1.0, gul=.8, agiz=.4, bak=(-.6 * s, 0))
            else:
                m.kok.location = (s * (.73 + 2.3 * q), -.22 + .3 * q, 2.7 * q - 1.8 * q * q)
                m.kok.rotation_euler = (0, s * 7.0 * q, 0)
                m.ayarla(t, sag=(1.4, -.4, 1.7), sol=(-1.4, -.4, 1.7), kizgin=-1.0, gul=-.8, agiz=.9, acik=1.4, bak=(.6 * math.sin(20 * t), .6 * math.cos(20 * t)), dis=False)
            PT[i].ayarla(q)
            Y[i].scale = (max(1e-3, zipla(q, .10, 1.2) * (1 - gecis(q, .10, .20))) if q > 0 else 1e-3,) * 3
        kf.ayarla(t - 1.32)
        w = yumusat(t / sure)
        s = sarsinti(t, T[0], .05) + sarsinti(t, T[1], .05)
        c.bak(np.array([.04, -3.70 + .20 * w, 1.05 + s]) + el_titremesi(t, .005), (0, 0, .70 + s))
    return kare


# ---------------------------------------------------------------- 16: kapağı sıkı kapat
def c_kapak(sure):
    """Arı kapağın üstünde döne döne kapağı sıkıyor."""
    mutfak("#F2708A")
    k = Kavanoz(r=.38, h=.84)
    a = Ari(.26)
    kv = Patlama([kivilcim_mesh(.012, "#FFF2B8", 2.0), kivilcim_mesh(.009, "#FFFFFF", 2.0)], 40, (0, -.2, .80), (1.0, 2.4), (0, -.3, .5), 1.4, 1.0, 2.0, sure=.6)
    c = Kamera(35)
    T = .80

    def kare(t):
        p = gecis(t, .02, T)
        aci = -TAU * 2.0 * (1 - (1 - min(1, t / T)) ** 1.6)
        sik = .07 * math.exp(-9 * max(0, t - T)) * math.sin(30 * (t - T)) * (t > T)
        z = .885 * .84 + .16 * (1 - p)
        k.kapak.location, k.kapak.rotation_euler = (0, 0, z), (0, 0, aci)
        k.kok.scale = (1 + sik, 1 + sik, 1 - sik)
        a.kok.location = (0, 0, (z + .132 * .84) * (1 - sik) + .25)
        a.kok.rotation_euler = (0, 0, aci)
        son = t > T
        a.ayarla(t, ucus=.15, sag=(1.25, -.4, .75 if son else -.55), sol=(-1.25, -.4, .75 if son else -.55), ps=1 if son else "yumruk", pg="acik" if son else "yumruk", acik=1.15 if son else .5, gul=1.0 if son else .2, agiz=.45 if son else .25, kizgin=0 if son else .8, kas=.3)
        kv.ayarla(t - T)
        w = yumusat(t / sure)
        c.bak(np.array([.0, -3.35 + .30 * w, 1.24 + sarsinti(t, T, .025)]) + el_titremesi(t, .005), (0, 0, .86))
    return kare


# ---------------------------------------------------------------- 17: nem
def c_nem(sure):
    """Kapağı açık kalmış kavanoz: nem bulutu geliyor, damlalar içine atlıyor."""
    L = mutfak("#5E7FA8", .85)
    k = Kavanoz(r=.36, h=.66)
    k.kapak.location, k.kapak.rotation_euler = (.62, -.30, .30), (.0, 1.12, .35)
    b = BulutK(.62, "#C8D4EA", "#8FA3C8", kas="#33415F")
    D = [SuDamlasi(.085) for _ in range(3)]
    yg = [(nes("d", damla(.020, m_plastik("ter#7FD6FF", "#7FD6FF", .12, isima=.30))), i) for i in range(34)]
    r = np.random.default_rng(3)
    X = r.uniform(-1, 1, (34, 2))
    P = [Patlama([damla(.018), damla_mesh(.014)], 14, (x, -.05, .58), (.8, 1.7), (0, -.2, 1), .8, 4.6, .8, sure=.6, tohum=3 + i) for i, x in enumerate((-.12, .12, .0))]
    kb = Ucusan([kabarcik_mesh(.022), kabarcik_mesh(.034), kabarcik_mesh(.015)], 26, (0, -.10, .06), (.24, .16, .48), (.6, 1.3), 1.2, 4, .3)
    c = Kamera(35)
    AN = [.42, .62, .80]

    def kare(t):
        g = gecis(t, -.10, .30)
        b.kok.location = (-1.5 + 1.5 * g, .12, 1.34 + .02 * math.sin(6 * t))
        b.yuz.ayarla(acik=1.0, gul=1.0, agiz=.25 + .35 * abs(math.sin(9 * t)), kizgin=.75, bak=(0, -.8), dis=True)
        b.kol.ayarla([((.40, -.10, -.10), (.62, -.26, .10 + .05 * math.sin(12 * t)), (.05, -.03, -.08)), ((-.40, -.10, -.10), (-.62, -.26, .10 - .05 * math.sin(12 * t)), (-.05, -.03, -.08))])
        for o, i in yg:
            u = (1.7 * t + i / 34.0) % 1
            x = b.kok.location.x + .40 * X[i, 0]
            z = 1.12 - 1.12 * u ** 1.4
            ic = abs(x) < .27 and abs(X[i, 1]) < .7
            gz = z > (.56 if ic else .02)
            o.location, o.scale = (x, -.05 + .18 * X[i, 1], z), (1 if gz and t > .12 else 1e-3,) * 3
        for i, (d, an) in enumerate(zip(D, AN)):
            q = (t - an + .30) / .30
            x = (-.12, .12, 0)[i]
            d.kok.location = (x, -.06, 1.05 + .20 * math.sin(math.pi * min(1, max(0, q)) * .5) - .75 * max(0, q) ** 2)
            d.kok.scale = (1 if 0 < q < 1.02 else 1e-3,) * 3
            d.kok.rotation_euler = (0, .4 * math.sin(9 * t + i), 0)
            d.ayarla(t, sag=(1.2, -.3, 2.0), sol=(-1.2, -.3, 2.0), gul=1.0, agiz=.7, kizgin=0, kas=.4)
            P[i].ayarla(t - an)
        k.bal.scale = (1, 1, 1 + .13 * gecis(t, .4, 1.1))
        kb.ayarla(t, gecis(t, .45, .8))
        w = yumusat(t / sure)
        c.bak(np.array([.12 - .16 * w, -3.35 + .20 * w, 1.10]) + el_titremesi(t, .006), (.02, 0, .84))
    return kare


# ---------------------------------------------------------------- 18: bozulabilir
def c_bozul(sure):
    """Sulanan bal köpürüp taşıyor, mikroplar parti yapıyor; arı kapağı kapıp geliyor."""
    mutfak("#8A6BC8")
    k = Kavanoz(r=.36, h=.66, dolu=.84)
    k.kapak.scale = (1e-3,) * 3
    M = [(Mikrop("kok", "#A45BF0", .165), (-.17, -.05)), (Mikrop("basil", "#6CCB3A", .145), (.17, -.05))]
    H = []
    for (m, _), rn, z in zip(M, (("#FF4D9D", "#FFE04A"), ("#3EC6FF", "#FFFFFF")), (2.02, 2.40)):
        o = parti_sapkasi(.15, rn)
        o.parent, o.location = m.ic, (0, 0, z * m.r)
        H.append(o)
    r = np.random.default_rng(8)
    KP = []                                                      # taşan köpük
    y = Yapi()
    y.kure(1, m_plastik("kopuk_bal", "#FFE3A0", .35, isima=.20), nu=12, nv=20)
    me = y.mesh("kopuk", 60)
    for i in range(70):
        a = r.uniform(0, TAU)
        KP.append((nes("k", me), a, r.uniform(0, 1), r.uniform(.030, .075), r.uniform(0, 1)))
    a_ = Ari(.23)
    kp = Kavanoz(r=.36, h=.66, etiket=None)                      # yalnız kapağını kullanacağız
    for o in (kp.bal,):
        o.hide_render = True
    for o in kp.kok.children_recursive:
        o.hide_render = o not in [kp.kapak, *kp.kapak.children_recursive]
    kf = Ucusan(konfeti_mesh(b=.020), 40, (0, -.10, .55), (.75, .3, 1.0), (.7, 1.3), .9, 5, 1.0, yon=-1)
    pf = Patlama([damla(.020), damla(.014)], 30, (0, -.2, .62), (1.0, 2.4), (0, -.4, .6), 1.2, 4.0, 1.0, sure=.6)
    c = Kamera(35)
    T = sure - .26

    def kare(t):
        kap = t >= T
        g = gecis(t, 0, .8)
        for i, (m, p) in enumerate(M):
            z = .50 + .10 * abs(math.sin(9 * t + 1.5 * i))
            m.kok.location = (p[0] + .02 * math.sin(9 * t), p[1], z - 1.2 * gecis(t, T - .08, T + .02))
            h = .3 * math.sin(18 * t + i)
            m.ayarla(t + i, sag=(1.25, -.5, 1.9 + h), sol=(-1.25, -.5, 1.9 - h), agiz=.6 + .3 * abs(math.sin(12 * t)), gul=1.0, kizgin=.3, egik=.18 * math.sin(9 * t + i))
            m.kok.scale = (1e-3 if kap else 1,) * 3
        for o, a, u, b, f in KP:
            q = np.clip(1.5 * g - .5 * u, 0, 1)
            R = .06 + .27 * min(1, q * 1.6)
            z = .60 + .06 * math.sin(3 * f) - .46 * max(0, q - .55) * (1.2 + f)
            R = R + .06 * (q > .55)
            o.location = (R * math.cos(a), R * math.sin(a) - .02, z)
            s = b * (.4 + .9 * q) * (1 + .12 * math.sin(11 * t + 6 * f)) * (1 - .75 * gecis(t, T, T + .12))
            o.scale = (s,) * 3
        kf.ayarla(t + .5, 1 - gecis(t, T - .05, T + .05))
        v = gecis(t, T - .22, T)
        x, z = .62 * (1 - v), 1.18 + .30 * (1 - v) - .10 * v
        kp.kapak.location = (x if v > 0 else .62, -.02, (.885 * .66 if kap else z - .30))
        kp.kapak.rotation_euler = (0, .5 * (1 - v), 0)
        sq = .10 * math.exp(-9 * max(0, t - T)) * math.cos(26 * (t - T)) * kap
        a_.kok.location = (x if v > 0 else .62, -.02, (.885 * .66 + .087 + .225 - .25 * sq if kap else z + .02))
        a_.kok.rotation_euler = (0, .25 * (1 - v), 0)
        if v > 0:
            a_.ayarla(t, ucus=1 - kap * .8, sag=(1.0, -.5, -.9 if not kap else .7), sol=(-1.0, -.5, -.9 if not kap else .7), ps="yumruk" if not kap else 1, pg="yumruk" if not kap else "acik", kizgin=.9 if not kap else 0, gul=.2 if not kap else 1.0, agiz=.5, acik=1.1)
        else:
            a_.ayarla(t, sag=(.95, -.55, .35 + .06 * math.sin(20 * t)), sol=(-.95, -.55, .35 - .06 * math.sin(20 * t)), acik=1.4, gul=-.8, agiz=.7, kizgin=-.9, kas=.6, bak=(-.8, -.7))
        kp.kapak.scale = (1 if v > 0 else 1e-3,) * 3
        k.kok.scale = (1 + sq, 1 + sq, 1 - sq)
        pf.ayarla(t - T)
        w = yumusat(t / sure)
        c.bak(np.array([-.06 + .06 * w, -3.35 + .10 * w, 1.10 + sarsinti(t, T, .035)]) + el_titremesi(t, .006), (.06 * (1 - w), 0, .82))
    return kare


CEKIM = {k[2:]: v for k, v in list(globals().items()) if k.startswith("c_")}
if __name__ == "__main__":
    main(CEKIM)
