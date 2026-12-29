"""'Kutup ayısı beyaz değil' videosunun çekimleri: fermuarlı kürk, saydam tüyler, güneşlenen siyah ayı, termal kamerada kaybolan ayı. Komut düzeni cekimler.py ile aynı."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from canli import Hayvan  # noqa: E402
from cekimler import main, nesne  # noqa: E402
from ev import Kisi  # noqa: E402
from kutuphane import _yalniz_kamera, kumas, lamba, m_isik, oda_havasi, spot, yumusat  # noqa: E402
from kutup import (DERI, Fotonlar, Gunes, Termometre, askida_kurk, askilik, ayi, bardak, buz_adasi, buz_dagi, cimbiz, eldivenli_el, fermuar_yeri, isi, kar_tanesi, kar_zemin, m_tuy,  # noqa: E402
                   sezlong, su_yuzu, termal_kamera, tuy)
from londra import pantolon  # noqa: E402
from okyanus import dagci_takimi, kok, toz_mesh  # noqa: E402
from ortak import Patlama, Ucusan, gecis, gunes, hale, kivilcim_mesh, m_plastik, m_resim, resimli, sekil3, yazi3, yildiz_sekli, yuvarlak, zipla  # noqa: E402
from sahne import Kamera, alan_isigi, el_titremesi  # noqa: E402
from yapi import TAU, Yapi, ekle, malzeme, rot, srgb, tas  # noqa: E402
from yetmisler import m_alfa_resim  # noqa: E402

ON = -math.pi / 2


def gok(ad="kutup_gunduz", guc=.95, y=26, z=8.5):
    g = resimli("gok", 34, 43, m_resim(ad, 1, isima=guc))
    g.location = (0, y, z)
    return _yalniz_kamera(g)


def kutup_sahnesi(gece=False, dag=True):
    """Kar, buz dağları, gök ve ışık."""
    if gece:
        oda_havasi("#6E8FE0", .42, "#1B3566", .006, .35)
        gok("kutup_gece", 1.0)
        kar_zemin(renk="#C9DAFF")
    else:
        oda_havasi("#BFE0FA", .72, "#DDF0FC", .007, .4)
        gok()
        kar_zemin()
        gunes((.50, .72, -.60), 3.3, "#FFF1DA")
    if dag:
        for i, (x, y, h, w) in enumerate(((-3.4, 7.5, 3.0, 2.0), (3.2, 8.5, 3.6, 2.3), (.2, 13, 4.2, 3.2), (-6.5, 12, 4.0, 2.8), (6.8, 13, 3.4, 2.6))):
            buz_dagi((x, y, 0), h, w, i, "#7FA6E0" if gece else "#BFE6F8")


def kar_yagisi(n=60, hiz=.35, merkez=(0, .3, -.2), kutu=(1.5, 1.4, 3.0), boy=(.5, 1.3), tohum=3):
    return Ucusan([kar_tanesi()], n, merkez, kutu, boy, hiz, tohum, 0, True, -1)


def kirp(t, f=0.0):
    """Göz kırpma: 1 açık."""
    p = (t + f) % 1.9
    return 1 - max(0, 1 - abs(p - .95) / .07)


# ---------------------------------------------------------------- açılış
def c_kanca(sure):
    """Ayı 'BEYAZ' tabelasını tutuyor; üstüne kırmızı çarpı iniyor."""
    kutup_sahnesi()
    VUR = 1.10
    g = kok("tabela")
    d = lambda e, b, r: yuvarlak([(-e / 2, -b / 2), (e / 2, -b / 2), (e / 2, b / 2), (-e / 2, b / 2)], r, 8)
    for o, y_ in ((sekil3([d(.80, .34, .05)], m_plastik("tabela", "#2E7FD6", .45), .045, .010), 0), (sekil3([d(.745, .285, .035)], m_plastik("tabela_ic", "#5FB4F2", .5, isima=.1), .012, .004), -.028)):
        o.parent, o.location = g, (0, y_, 0)
    y = yazi3("BEYAZ", .215, m_plastik("tabela_yazi", "#FFFFFF", .35, isima=.35), .035, .006, kenar=m_plastik("tabela_kenar", "#1B3F78", .4))
    y.parent, y.location = g, (0, -.045, 0)
    X = kok("carpi")
    q = Yapi()
    for s in (1, -1):
        q.kutu((-.36, -.030, -.050), (.36, .030, .050), m_plastik("carpi", "#D50F22", .35, isima=.04), .018, M=rot("Y", .62 * s))
    q.nesne("carpi", 40).parent = X

    def poz(t):
        s = math.exp(-7 * max(0, t - VUR)) if t > VUR else 0
        k = gecis(t, VUR - .02, VUR + .12)
        w = .015 * math.sin(7 * t)
        return dict(eller=((.38, .36, .80 + w - .05 * s), (.38, -.36, .80 + w - .05 * s)), kafa=(.10 * math.sin(3.1 * t) * (1 - k), .02 + .10 * s + .03 * k, .10 * math.sin(2.3 * t) * (1 - k)), agiz=.10 + .75 * k * (.8 + .2 * math.sin(20 * t)), goz_=(1.0 if k < .5 else 1.42),
                    bak=(0, -.10 - .5 * k * (t < VUR + .28)), kas=.2 + .9 * k, gul=.6 - 1.2 * k, kutup=((-.2, .9, -.6), (-.2, -.9, -.6)))
    a = Hayvan(ayi, (0, 0, 0), ON, 1.0, poz)
    kr = Patlama([kar_tanesi(.020), kar_tanesi(.012), kivilcim_mesh(.010, "#FF5A5A", 1.2)], 50, (0, -.50, .84), (.7, 1.9), (0, -.6, .5), 1.4, 1.6, 2.0, sure=.8)
    yg = kar_yagisi(46)
    alan_isigi((-1.5, -2.8, 2.2), (0, 0, .9), 60, 1.2, "#FFFFFF")
    c = Kamera(35)

    def kare(t):
        a.ayarla(t)
        s = math.exp(-7 * max(0, t - VUR)) if t > VUR else 0
        g.location = (0, -.475 + .03 * s, .815 + .015 * math.sin(7 * t) - .05 * s)
        g.rotation_euler = (-.10 + .22 * s, .03 * math.sin(4 * t), 0)
        u = np.clip((t - (VUR - .16)) / .16, 0, 1)
        X.location, X.scale = (.0, -.56 - .9 * (1 - u) ** 2, .82 - .05 * s), ((1 + 2.4 * (1 - u) ** 2) if u > 0 else 1e-4,) * 3
        X.rotation_euler = (-.10 + .22 * s, .9 * (1 - u) + .05 * s * math.sin(50 * (t - VUR)), 0)
        kr.ayarla(t - VUR)
        yg.ayarla(t)
        w = yumusat(t / sure)
        c.bak(np.array([.06 - .10 * w, -2.22 + .16 * w, 1.10]) + el_titremesi(t, .008) + [.018 * s * math.sin(80 * t), 0, .018 * s * math.sin(97 * t)], (0, 0, 1.00))
    return kare


# ---------------------------------------------------------------- tüy
def seritler(renkler=("#FF5A5F", "#FFC93C", "#2FC29A", "#3E9BFF", "#9B5DE5"), y=1.6, en=.34, z=1.4):
    q = Yapi()
    for i in range(-9, 10):
        q.kutu((en * i - en / 2, y, z - 3), (en * i + en / 2, y + .05, z + 3), m_plastik("serit" + renkler[i % len(renkler)], renkler[i % len(renkler)], .8, isima=.42), .001)
    return q.nesne("seritler", 0)


def c_tuy(sure):
    """Cımbız ayının başından bir tüy çekiyor; tüyün arkasındaki renkler görünüyor."""
    oda_havasi("#FFFFFF", .55, "#FFFFFF", .001, .1)
    seritler()
    cb = cimbiz(.62)
    CEK = .46

    def poz(t):
        k = gecis(t, CEK, CEK + .10)
        return dict(eller=((.30, .30, .70), (.30, -.30, .70)), kafa=(.0, -.22 + .10 * k, .05 * math.sin(30 * t) * (t < CEK)), agiz=.12 + .7 * k, goz_=1.0 if t < CEK else 1.35, bak=(0, .95), kas=.7, gul=-.3)
    a = Hayvan(ayi, (0, .10, -.12), ON, 1.0, poz)
    P0 = np.array([.02, -.02, 1.30])
    k = kok("tuy_k")
    s = np.linspace(0, 1, 26)
    T = tuy(np.stack([.10 * np.sin(2.6 * s) * s, 0 * s, .56 * s], -1), np.interp(s, [0, .08, .8, 1], [.018, .042, .042, .030]))
    T.parent = k
    q = Yapi()                                                  # kökteki soğancık
    q.kure((.036, .036, .046), malzeme("tuy_koku", srgb("#FFE9DC"), .5), c=(0, 0, 0), nu=9, nv=14)
    kb = q.nesne("kok", 50)
    kb.parent = k
    yl = Patlama([kivilcim_mesh(.010, "#FFFFFF", 1.4)], 24, P0, (.4, 1.2), (0, -.4, 1), 1.0, 1.4, 2.0, sure=.6)
    alan_isigi((-1.5, -2.6, 2.4), (0, 0, 1.0), 95, 1.1, "#FFFFFF")
    alan_isigi((1.9, -1.2, 1.0), (0, 0, 1.0), 34, .9, "#DCEBFF")
    c = Kamera(35)

    def kare(t):
        a.ayarla(t)
        u = 1 - (1 - gecis(t, CEK, CEK + .22)) ** 2 if t > CEK else 0
        tit = .010 * math.sin(60 * t) * (t < CEK)
        k.location = P0 + [tit, 0, -.03 + .12 * u]
        k.scale = (1, 1, 1 + .10 * gecis(t, .10, CEK) * (t < CEK))
        k.rotation_euler = (0, .12 * u + .08 * math.sin(9 * t) * u, 0)
        kb.scale = (1 if t > CEK else 1e-4,) * 3
        uc = np.array([.10 * math.sin(2.6) * 1.0, 0, .56 * (1 + .10 * gecis(t, .10, CEK) * (t < CEK))])
        cb.location = np.array(k.location) + uc + [.02 * u, -.01, -.05]
        cb.rotation_euler = (0, .35 + .10 * u, 0)
        yl.ayarla(t - CEK)
        w = yumusat(t / sure)
        c.bak(np.array([.02, -2.62 + .20 * w, 1.24]) + el_titremesi(t, .007), (.02, 0, 1.24))
    return kare


def c_bos(sure):
    """Ayı içeceğini tüyünden pipet yapıp içiyor: tüyün içi bomboş."""
    oda_havasi("#FFFFFF", .55, "#FFFFFF", .001, .1)
    seritler(("#2FC29A", "#3EC6FF", "#2F8FE0", "#7C6BF0"), en=.46)
    b = bardak()
    A_, U = np.array([.0, -.42, .62]), np.array([.0, -.395, 1.075])

    def poz(t):
        e = gecis(t, .30, .48)
        return dict(eller=((.38, .125, .69), (.36, -.34, .60)), kafa=(0, .10, .06 * math.sin(5 * t)), goz_=1.0 - .25 * e + .5 * gecis(t, .62, .72), bak=(0, -.85 + 1.0 * gecis(t, .62, .72)), kas=.3 + .5 * e, gul=.2, agiz=0, sis=.012 * math.sin(9 * t))
    a = Hayvan(ayi, (0, 0, 0), ON, 1.0, poz)
    s = np.linspace(0, 1, 18)[:, None]
    yol = A_ + (U - A_) * s + np.array([.035, 0, 0]) * np.sin(math.pi * s)
    tuy(yol, .034, agiz=False)
    q = Yapi()
    m = m_isik("pipet_sivi", "#FF6A2B", .75)
    q.boru(yol, .0215, m, n=16)
    sv = q.nesne("pipet_sivi", 60)
    V0 = np.zeros(len(sv.data.vertices) * 3, np.float32)
    sv.data.vertices.foreach_get("co", V0)
    V0 = V0.reshape(-1, 3)
    alan_isigi((-1.5, -2.6, 2.4), (0, 0, 1.0), 95, 1.1, "#FFFFFF")
    alan_isigi((1.9, -1.2, 1.0), (0, 0, 1.0), 34, .9, "#DCEBFF")
    c = Kamera(35)

    def kare(t):
        a.ayarla(t)
        b.location = (0, -.43, .565)
        b.rotation_euler = (0, 0, .4)
        z = .60 + .50 * gecis(t, .08, .46)
        V = V0.copy()
        V[:, 2] = np.minimum(V[:, 2], z)
        ust = V0[:, 2] > z
        V[ust] = V[ust] * [0, 0, 1] + np.array([np.interp(z, yol[:, 2], yol[:, 0]), np.interp(z, yol[:, 2], yol[:, 1]), 0])
        sv.data.vertices.foreach_set("co", V.astype(np.float32).ravel())
        sv.data.update()
        w = yumusat(t / sure)
        c.bak(np.array([.10, -2.20 + .24 * w, 1.02]) + el_titremesi(t, .007), (0, 0, .95))
    return kare


def c_isik(sure):
    """Işık taneleri saydam tüylere çarpıp dört yana saçılıyor."""
    oda_havasi("#8FB4FF", .30, "#0B2A66", .002, .2)
    g = resimli("fon", 9, 9, malzeme("isik_fon", srgb("#1746A8"), 1, isima=.55))
    g.location = (0, 2.0, 0)
    r = np.random.default_rng(11)
    X = [(-.62, .25), (-.37, -.05), (-.12, .20), (.13, -.08), (.38, .18), (.63, .02)]
    for i, (x, y_) in enumerate(X):
        s = np.linspace(0, 1, 24)
        tuy(np.stack([x + .05 * np.sin(3 * s + i), y_ + 0 * s, -1.25 + (2.0 + .22 * math.sin(2.1 * i)) * s], -1), .070, m_tuy(1.05, .16))
    yl, t0 = [], []
    for i in range(64):
        x, y_ = X[r.integers(len(X))]
        p = np.array([x + r.uniform(-.05, .05), y_ - .06, r.uniform(-.75, .52)])
        P = [p + np.array([-1.3, -.3, 1.25]) * 1.2, p]
        for _ in range(r.integers(1, 3)):
            x2, y2 = X[r.integers(len(X))]
            P.append(np.array([x2, y2 - .06, np.clip(P[-1][2] + r.uniform(-.35, .35), -.85, .62)]))
        a = r.uniform(0, TAU)
        P.append(P[-1] + 1.7 * np.array([math.cos(a), -.9, math.sin(a)]))
        yl.append(np.array(P))
        t0.append(-.55 + 1.25 * i / 64)
    giren = Fotonlar([p[:2] for p in yl], t0, 5.6, 1.1, .0135, m_isik("foton_gelen", "#FFC21F", 1.5))      # sarı gelir, beyaz saçılır
    f = Fotonlar([p[1:] for p in yl], [a + np.linalg.norm(p[1] - p[0]) / 5.6 for a, p in zip(t0, yl)], 5.6, .70, .0100, m_isik("foton_ak", "#FFFFFF", 1.7))
    h = [hale(.50, "#EAF3FF", .5, 1.7) for _ in X]
    for o, (x, y_) in zip(h, X):
        o.location = (x, y_ + .12, -.15)
    c = Kamera(35)

    def kare(t):
        giren.ayarla(t)
        f.ayarla(t)
        k = .35 + .65 * gecis(t, .0, .75)
        for i, o in enumerate(h):
            z = k * (1 + .08 * math.sin(17 * t + 2 * i))
            o.scale = (z * .75, z * 1.55, z)
        w = yumusat(t / sure)
        c.bak(np.array([.16 - .32 * w, -2.45 + .20 * w, -.05]) + el_titremesi(t, .006), (0, 0, -.12))
    return kare


def c_bize(sure):
    """Fotoğrafçı flaş patlatıyor, bembeyaz ayı manken gibi poz veriyor."""
    kutup_sahnesi()
    F = (.28, 1.02)
    POZ = [dict(eller=((.10, .40, .60), (.06, -.44, 1.36)), kafa=(-.25, -.06, -.16), kutup=((-.2, 1, 0), (-.3, -1, .2))),
           dict(eller=((.06, .44, 1.36), (.10, -.40, .60)), kafa=(.28, -.06, .16), kutup=((-.3, 1, .2), (-.2, -1, 0))),
           dict(eller=((.22, .46, 1.42), (.22, -.46, 1.42)), kafa=(0, -.12, 0), kutup=((-.2, 1, -.3), (-.2, -1, -.3)))]

    def poz(t):
        i = sum(t > q + .05 for q in F)
        k = gecis(t, (F[i - 1] + .05) if i else -1, (F[i - 1] + .20) if i else 0)
        A, B = POZ[max(0, i - 1)], POZ[i]
        kar = lambda u, v: tuple(np.asarray(u, float) * (1 - k) + np.asarray(v, float) * k)
        return dict(eller=(kar(A["eller"][0], B["eller"][0]), kar(A["eller"][1], B["eller"][1])), kafa=kar(A["kafa"], B["kafa"]), kutup=(kar(A["kutup"][0], B["kutup"][0]), kar(A["kutup"][1], B["kutup"][1])),
                    agiz=(.0, .0, .55)[i], gul=1.0, kas=.7, goz_=(.62, .62, 1.05)[i], bak=((.5, 0), (-.5, 0), (0, 0))[i], ayak=((.10 * (i == 1), 0), (.10 * (i == 0), 0)))
    a = Hayvan(ayi, (.10, .55, 0), ON, 1.12, poz)
    K = Kisi((-.36, -1.28, -.62), -ON - .22, .86, lambda t: dict(eller=((.27, .07, 1.62), (.27, -.07, 1.62)), egim=.03 + .02 * math.sin(4 * t), bas=(-.05, 0)), giysi=kumas("#E8452C", .6), sac=None, ek=dagci_takimi("#E8452C", False), etek=False)
    pantolon("#24304A").parent = K.o
    y, m = Yapi(), m_plastik("foto", "#20242E", .35)             # fotoğraf makinesi
    y.kutu((.225, -.085, 1.615), (.305, .085, 1.725), m, .015)
    y.kutu((.235, -.030, 1.725), (.300, .030, 1.760), m, .010)
    y.donel([(.30, .045, .045), (.40, .050, .050), (.405, .040, .040)], malzeme("objektif", srgb("#0F1218"), .1, kat=1.0), n=24, M=tas(0, 0, 1.665) @ rot("Y", math.pi / 2))
    o = y.nesne("foto", 40)
    o.parent = K.o
    fl = [hale(1.0, "#FFFFFF", 1.6, 1.3), hale(.45, "#FFFFFF", 2.0, .9)]
    yz = sekil3([yildiz_sekli(.055, .014, 4, .004)], m_plastik("parlti", "#FFFFFF", .2, isima=1.0), .010, .003).data
    pr = Ucusan([yz], 16, (.10, .10, .25), (.55, .2, 1.45), (.5, 1.2), .55, 9, .2)
    is_ = lamba((-.25, -1.1, 1.30), 1, "#FFFFFF", .15)
    alan_isigi((-1.6, -2.8, 2.4), (0, .4, .8), 58, 1.2, "#FFFFFF")
    yg = kar_yagisi(40, merkez=(0, .6, -.2))
    c = Kamera(35)

    def kare(t):
        a.ayarla(t)
        K.ayarla(t)
        q = max([math.exp(-(t - z) / .07) if t >= z else 0 for z in F])
        for o in fl:
            o.location, o.scale = (-.30, -.98, .92), (max(1e-4, q),) * 3
        is_.data.energy = 1 + 120 * q
        pr.ayarla(t, gecis(t, F[0], F[0] + .2))
        yg.ayarla(t)
        w = yumusat(t / sure)
        c.bak(np.array([.10, -3.10 + .22 * w, .98]) + el_titremesi(t, .009), (.02, .4, .84))
    return kare


# ---------------------------------------------------------------- fermuar ve siyah deri
def c_fermuar(sure):
    """Ayı göğsündeki fermuarı çekiyor: kürkün altından simsiyah deri çıkıyor."""
    kutup_sahnesi(True)
    A0, A1 = .36, 1.22

    def q_(t):
        return .04 + .90 * gecis(t, A0, A1)

    def poz(t):
        q = q_(t)
        F = fermuar_yeri(q)
        k = gecis(t, .02, .26)
        el = np.array([.34, -.34, .72]) * (1 - k) + (F + [.02, -.035, .02]) * k
        return dict(eller=((.22, .40, .60 + .02 * math.sin(6 * t)), tuple(el)), kafa=(0, .30 * k, .05 * math.sin(4 * t)), bak=(0, -.8 * k + 1.0 * gecis(t, 1.10, 1.25)), goz_=1.05 + .35 * gecis(t, .7, .9), kas=.5, gul=.8, agiz=0, acik=q, kutup=((0, .5, -1), (-.1, -1, -.1)))
    a = Hayvan(ayi, (0, 0, 0), ON, 1.0, poz)
    yg = kar_yagisi(46)
    spot((-1.5, -2.6, 2.8), (0, 0, .8), 190, 46, .6, "#FFF2DC", .4)
    alan_isigi((1.8, -1.6, 1.4), (0, 0, .8), 46, .9, "#8FC0FF")
    alan_isigi((0, 1.6, 2.2), (0, 0, 1.0), 40, .9, "#5BFFC0")
    c = Kamera(35)

    def kare(t):
        a.ayarla(t)
        yg.ayarla(t)
        w = yumusat(t / sure)
        c.bak(np.array([.16 - .16 * w, -2.55 + .42 * w, .98]) + el_titremesi(t, .007), (0, 0, .92 - .04 * w))
    return kare


def c_siyah(sure):
    """Kürk askıda, kapkara ayı utanıp elleriyle örtünüyor."""
    kutup_sahnesi(True)
    ku = askida_kurk()
    ku.location, ku.scale = (-.50, .42, .10), (.80,) * 3
    ak = askilik(1.10, 1.61)
    ak.location, ak.scale = (-.50, .42, .10), (.80, .8, .80)

    def poz(t):
        k = gecis(t, .06, .26)
        w = .02 * math.sin(26 * t)
        return dict(eller=((.33, .06 + .30 * (1 - k), .82 + w), (.33, -.06 - .30 * (1 - k), .50 - w)), kafa=(.45 * math.sin(6.5 * t) * k, .04, .04 * math.sin(20 * t)), goz_=1.0 + .45 * k, bak=(.5 * math.sin(6.5 * t), 0), agiz=.25 + .35 * k, gul=-.6, kas=.9,
                    egim=.05, ayak=((.03, 0), (-.03, 0)), kutup=((0, 1, -.5), (0, -1, -.5)))
    a = Hayvan(ayi, (.32, -.02, 0), ON + .05, .94, poz, kurk=DERI, parlak=True)
    yg = kar_yagisi(46)
    spot((-1.5, -2.6, 2.8), (.2, 0, .8), 230, 48, .6, "#FFF2DC", .4)
    alan_isigi((1.9, -1.5, 1.3), (.2, 0, .8), 80, .9, "#8FC0FF")
    alan_isigi((.9, 1.6, 2.0), (.3, 0, .9), 95, .9, "#5BFFC0")
    c = Kamera(35)

    def kare(t):
        a.ayarla(t)
        ku.rotation_euler.y = .05 * math.sin(6 * t)
        yg.ayarla(t)
        w = yumusat(t / sure)
        c.bak(np.array([.06, -2.95 + .24 * w, .98]) + el_titremesi(t, .008), (.02, 0, .84))
    return kare


# ---------------------------------------------------------------- güneş ve ısı
def c_gunes(sure):
    """Kürksüz siyah ayı buz üstünde şezlongda güneşleniyor."""
    oda_havasi("#BFE0FA", .72, "#DDF0FC", .006, .4)
    gok(z=6.0)
    su_yuzu(-.20)
    buz_adasi(1.55, .34)
    for i, (x, y, h, w) in enumerate(((-3.6, 9, 2.2, 1.7), (3.8, 10, 2.8, 2.0), (-7.5, 14, 3.2, 2.6), (8, 16, 3.0, 2.8))):
        buz_dagi((x, y, -.2), h, w, i + 3)
    g = kok("grup")
    g.rotation_euler.z, g.location = ON + .42, (-.02, .22, 0)
    sezlong().parent = g

    def poz(t):
        return dict(eller=((.33, .42, .72 + .015 * math.sin(5 * t)), (-.34, -.34, 1.18)), kafa=(.0, .28 + .02 * math.sin(4 * t), .08 * math.sin(6 * t)), gul=1.0, kas=.4, agiz=0, egim=-.52, otur=1.0, ayak=((.02, .10 + .03 * max(0, math.sin(9 * t))), (.02, .10 + .03 * max(0, -math.sin(9 * t)))),
                    sis=.012 * math.sin(4 * t), kutup=((-.2, 1, -.4), (-.6, -1, .2)))
    a = Hayvan(ayi, (.02, 0, .12), 0, .90, poz, kurk=DERI, parlak=True, gozluk=True)
    a.kok.parent = g
    b = bardak("#FF5A3C")
    b.parent, b.scale = g, (.95,) * 3
    G = Gunes(.36)
    G.kok.location = (.62, 1.9, 1.72)
    h = hale(1.5, "#FFE9A8", .55, 1.6)
    h.location = (.62, 2.1, 1.72)
    gunes((-.28, .62, -.70), 4.0, "#FFEBC2")
    alan_isigi((-1.6, -2.8, 1.8), (0, 0, .5), 78, 1.2, "#FFF0D8")
    alan_isigi((1.9, .8, 1.6), (0, .2, .6), 60, .9, "#FFD9A0")
    c = Kamera(35)

    def kare(t):
        a.ayarla(t)
        b.location, b.rotation_euler = (.33, .44, .665 + .015 * math.sin(5 * t)), (0, 0, .3)
        G.ayarla(t)
        G.kok.location.z = 1.72 + .02 * math.sin(5 * t)
        w = yumusat(t / sure)
        c.bak(np.array([.10 - .10 * w, -3.10 + .26 * w, 1.22]) + el_titremesi(t, .009), (.03, 0, .84))
    return kare


def c_emme(sure):
    """Kesit: güneş ışınları tüylerin arasından siyah deriye iniyor, deri ısınıp kızarıyor."""
    oda_havasi("#BFE0FA", .62, "#BFE0FA", .002, .2)
    g = resimli("gok", 12, 15, m_resim("kutup_gunduz", 1, isima=.9))
    g.location = (0, 3.2, .8)
    Z = .0                                                       # derinin üstü
    y = Yapi()
    q = np.linspace(-1.5, 1.5, 60)
    yuz = lambda x: Z + .025 * np.sin(5 * x) + .02 * np.sin(9 * x + 1)
    m = malzeme("deri_kesit", srgb("#131318"), .85)
    y.izgara(np.stack([np.stack([q, 0 * q + yy, yuz(q) + .015 * math.sin(6 * yy)], -1) for yy in np.linspace(-.35, 1.6, 14)], 1), m)
    y.izgara(np.stack([np.stack([q, 0 * q - .35, yuz(q) + .015 * math.sin(-2.1)], -1), np.stack([q, 0 * q - .35, 0 * q - .34], -1)], 1), m)
    d = y.nesne("deri", 60)
    d.data.shade_smooth()
    y = Yapi()
    y.kutu((-1.5, -.34, -1.40), (1.5, 1.6, -.335), malzeme("yag", srgb("#F6C9A0"), .7, leke=.20, leke_olcek=7, isima=.12), .004)
    y.nesne("yag", 20)
    kz = _isi_katmani(q, yuz)
    r = np.random.default_rng(4)
    for i in range(34):
        x, yy = -1.25 + 2.5 * (i + r.uniform(-.3, .3)) / 33, r.uniform(-.28, .9)
        s, e = np.linspace(0, 1, 16), r.uniform(-.10, .16)
        tuy(np.stack([x + e * s ** 1.6, yy + 0 * s, yuz(x) - .02 + r.uniform(.82, 1.12) * s], -1), .024)
    yl, t0 = [], []
    for i in range(60):
        x, yy = r.uniform(-.95, .95), r.uniform(-.30, .2)
        p = np.array([x, yy, float(yuz(x))])
        P = [p + np.array([.95, .5, 1.9]) * 1.15, p + np.array([.30, .1, .60])]
        P += [p + np.array([.10 * (-1) ** i, 0, .32]), p]
        yl.append(np.array(P))
        t0.append(-.70 + (sure + .5) * i / 60)
    f = Fotonlar(yl, t0, 2.9, .30, .0135, m_isik("foton_sari", "#FFC21F", 1.7))
    T = Termometre(.92)
    T.kok.location, T.kok.rotation_euler = (.40, -.46, -.40), (0, .06, 0)
    G = Gunes(.24)
    G.kok.location = (.36, .8, .98)
    dl = [_dalga() for _ in range(6)]
    alan_isigi((1.2, -1.8, 2.4), (0, 0, .2), 85, 1.0, "#FFF0D0")
    alan_isigi((-1.8, -1.6, .8), (0, 0, .1), 40, .9, "#CFE4FF")
    c = Kamera(35)

    def kare(t):
        f.ayarla(t)
        k = gecis(t, .05, sure * .85)
        T.ayarla(.18 + .72 * k + .015 * math.sin(20 * t) * k)
        kz(.10 + .90 * k * (.93 + .07 * math.sin(11 * t)))
        G.ayarla(t)
        for i, o in enumerate(dl):
            p = (1.1 * t + i / 6) % 1
            o.location = (-.80 + .22 * i, -.40, .03 + .34 * p)
            z = k * math.sin(math.pi * p)
            o.scale = (max(1e-4, z),) * 3
        w = yumusat(t / sure)
        c.bak(np.array([.14 - .16 * w, -2.70 + .28 * w, .42]) + el_titremesi(t, .007), (0, 0, .22))
    return kare


def _isi_katmani(q, yuz):
    """Derinin ön kesitinde yükselen kızıllık; dönen fonksiyon şiddeti ayarlar."""
    from yapi import _dugum, _mat
    def kur(nt, b, tc):
        sx = _dugum(nt, "ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["UV"], sx.inputs[0])
        g = _dugum(nt, "ShaderNodeValue", name="ISI")
        g.outputs[0].default_value = 0
        nt.links.new(_mat(nt, "MULTIPLY", g.outputs[0], _mat(nt, "POWER", _mat(nt, "SUBTRACT", 1.0, sx.outputs[1], clamp=True), 1.3)), b.inputs["Emission Strength"])
        b.inputs["Emission Color"].default_value = srgb("#FF4A12")
    m = malzeme("isi_kesit", srgb("#1B1B22"), .5, kur=kur)
    y = Yapi()
    y.izgara(np.stack([np.stack([q, 0 * q - .353, yuz(q) + .015 * math.sin(-2.1) - .001], -1), np.stack([q, 0 * q - .353, 0 * q - .335], -1)], 1), m)
    y.nesne("isi", 0)
    v = m.node_tree.nodes["ISI"].outputs[0]

    def ayarla(k):
        v.default_value = 1.5 * k
    return ayarla


def _dalga():
    """Yukarı kıvrılan ısı dalgası."""
    y, s = Yapi(), np.linspace(0, 1, 18)
    y.boru(np.stack([.032 * np.sin(TAU * s), 0 * s, .20 * s], -1), .013 * np.sin(math.pi * np.linspace(.06, .94, 18)), m_isik("isi_dalga", "#FF7A2B", 1.2), n=8)
    return _yalniz_kamera(y.nesne("dalga", 60))


# ---------------------------------------------------------------- soğuk ve termal kamera
def dondurma():
    y = Yapi()
    y.donel([(0, .004, .004), (.20, .062, .062), (.205, .066, .066)], malzeme("kulah_dond", srgb("#D9964A"), .8, kabart=(60, .8)), n=24, kapak=True)
    for z, r, c in ((.235, .072, "#FF7FB0"), (.315, .062, "#FFF3D6"), (.385, .050, "#8E5A2E")):
        y.kure((r, r, r * .86), malzeme("dondurma" + c, srgb(c), .6, kabart=(26, .5)), c=(0, 0, z), nu=14, nv=24)
    return y.nesne("dondurma", 60)


def c_soguk(sure):
    """Kar fırtınasında kâşif tir tir titriyor, ayı dondurma yiyor."""
    oda_havasi("#B7CEE8", .62, "#C4D8EC", .055, .75)
    gok(guc=.75)
    kar_zemin(renk="#E2EEFC")
    for i, (x, y, h, w) in enumerate(((-2.6, 6, 2.6, 1.8), (2.8, 6.5, 3.0, 2.0))):
        buz_dagi((x, y, 0), h, w, i)
    d = dondurma()

    def poz(t):
        y_ = max(0, math.sin(6.4 * t - .4))
        return dict(eller=((.40, .20, .86 + .10 * y_), (.16, -.42, .58)), kafa=(.22 - .05 * y_, .08 + .05 * y_, .05 * math.sin(6.4 * t)), agiz=.10 + .45 * y_, goz_=.9 - .45 * y_, bak=(.4, -.5), gul=1.0, kas=.5, sis=.01 * math.sin(6 * t), kutup=((-.1, 1, -.5), (0, -.6, -1)))
    a = Hayvan(ayi, (.36, .10, 0), ON, .98, poz)

    def tit(t):
        q = .012 * math.sin(75 * t)
        return dict(eller=((.20 + q, -.16, 1.24 + q), (.20 - q, .16, 1.20 - q)), goz=.9 + .3 * math.sin(31 * t) ** 2, agiz=.22 + .16 * abs(math.sin(40 * t)), gul=-.9, kas=.9, bas=(.10 + 2 * q, .10 + q), bak=(.8, 0), egim=.10 + q)
    K = Kisi((-.44, -.10, 0), ON + .12, .72, tit, giysi=kumas("#E8452C", .6), sac=None, ek=dagci_takimi("#E8452C", False), etek=False)
    pantolon("#24304A").parent = K.o
    y, bz = Yapi(), malzeme("sarkit", srgb("#CFF1FF"), .1, kat=1.0, isima=.25)       # burnundan, kaşından sarkan buz
    for (x, yy, z, L) in ((.135, 0, 1.655, .075), (.118, .034, 1.735, .045), (.118, -.040, 1.735, .055), (.150, .070, 1.55, .06), (.150, -.075, 1.55, .07)):
        y.boru(np.array([[x, yy, z], [x, yy, z - L * .5], [x, yy, z - L]]), [.011, .007, .001], bz, n=8)
    y.nesne("sarkit", 50).parent = K.o
    r = np.random.default_rng(3)
    ts = [(nesne("kar", kar_tanesi(.013)), *r.uniform(0, 1, 3), r.uniform(.6, 1.5), r.uniform(1.6, 3.2)) for _ in range(150)]
    for o, *_ in ts:
        _yalniz_kamera(o)
    bl = [nesne("bulut", toz_mesh(.42, "#FFFFFF", .22)) for _ in range(9)]
    for o in bl:
        _yalniz_kamera(o)
    alan_isigi((-1.6, -2.8, 2.4), (0, 0, .8), 120, 1.4, "#FFFFFF")
    alan_isigi((1.9, -1.0, 1.6), (0, 0, .8), 46, .9, "#BFD8FF")
    c = Kamera(35)

    def kare(t):
        a.ayarla(t)
        K.ayarla(t)
        K.o.location.x = -.44 + .006 * math.sin(68 * t)
        u = np.array(a.ek[2][0])[:3, 3]                        # ayının sol patisi
        M = np.array(a.kok.matrix_basis)
        w0 = (M @ np.array([*(u + [.06, 0, -.05]), 1]))[:3]
        d.location, d.rotation_euler = w0, (.32, -.20, 0)
        d.scale = (1.05,) * 3
        for i, (o, x, yy, z, b, h) in enumerate(ts):
            p = (x + h * t) % 1
            o.location = (-1.9 + 3.8 * p, -1.7 + 3.0 * yy, 2.25 * ((z - .30 * h * t) % 1) + .04 * math.sin(9 * t + i))
            o.scale = (3.2 * b, b, b)
            o.rotation_euler = (0, .20, 0)
        for i, o in enumerate(bl):
            p = (i / 9 + 1.3 * t) % 1
            o.location, o.scale = (-2.3 + 4.6 * p, -.6 + .5 * (i % 3), .25 + .65 * ((i * .37) % 1) * 2), (2.2, 1, .7)
        w = yumusat(t / sure)
        c.bak(np.array([.02, -3.05 + .25 * w, 1.02]) + el_titremesi(t, .016), (.02, 0, .84))
    return kare


def termal_sahne(kasif=True, bx=.42, ol=.95, poz=None):
    """Isı görüntüsü: her şey sıcaklığının renginde; ayı karla neredeyse aynı."""
    oda_havasi("#FFFFFF", 1.0, isi(.11), .02, .5)
    g = resimli("gok", 60, 60, malzeme("termal_gok", srgb(isi(.095)), 1, isima=1.0))
    g.location = (0, 24, 8)
    kar_zemin(renk=isi(.150), tumsek=.12)
    for i, (x, y, h, w) in enumerate(((-3.0, 7, 2.6, 1.9), (3.1, 8, 3.2, 2.2), (.2, 12, 3.6, 3.0))):
        o = buz_dagi((x, y, 0), h, w, i)
        o.data.materials.clear()
        o.data.materials.append(malzeme("termal_dag", srgb(isi(.115)), 1))
    a = Hayvan(ayi, (bx, 0, 0), ON, ol, poz or (lambda t: {}), kurk=isi(.132), termal=True)
    K = None
    if kasif:
        k = lambda T: malzeme("termal%.2f" % T, srgb(isi(T)), 1)
        K = Kisi((-.46, -.05, 0), ON, .74, lambda t: dict(eller=((.10, .40, 1.55 + .22 * math.sin(12 * t)), (.14, -.30, 1.05)), agiz=.5, gul=1, bas=(.1 * math.sin(6 * t), 0)), giysi=k(.62), yaka=k(.80), sac="#7A1696", ten=k(.96), etek=False)
        p = pantolon("#010101")
        p.data.materials.clear()
        p.data.materials.append(k(.50))
        p.parent = K.o
    return a, K


def c_termal_ekran(sure):
    """Elde tutulan kameranın ekranındaki görüntü (kare en-boy, döngülü)."""
    s = bpy.context.scene
    s.render.resolution_y = s.render.resolution_x * 7 // 6

    def poz(t):
        return dict(eller=((.30, .34, .60), (.20, -.50, 1.25 + .16 * math.sin(TAU * 2 * t))), kafa=(.15 * math.sin(TAU * t), 0, 0), goz_=1 - max(0, 1 - abs(t - .55) / .06), kutup=((0, .5, -1), (-.2, -1, 0)))
    a, K = termal_sahne(True, .40, .92, poz)
    c = Kamera(35)

    def kare(t):
        a.ayarla(t)
        K.ayarla(t)
        c.bak((0, -1.95, .92), (0, 0, .84))
    return kare


def c_termal(sure):
    """Termal kameranın ekranında kâşif parlıyor, el sallayan ayı görünmüyor."""
    kutup_sahnesi()

    def poz(t):
        return dict(eller=((.30, .34, .60), (.20, -.50, 1.25 + .16 * math.sin(TAU * 2 * t))), kafa=(.15 * math.sin(TAU * t), -.06, .1 * math.sin(6 * t)), agiz=.35, gul=1, kas=.5, kutup=((0, .5, -1), (-.2, -1, 0)))
    a = Hayvan(ayi, (.42, 1.9, .22), ON, 1.0, poz)
    K = Kisi((-.50, 1.8, .22), ON, .80, lambda t: dict(eller=((.10, .40, 1.55 + .22 * math.sin(12 * t)), (.14, -.30, 1.05)), agiz=.5, gul=1, bas=(.1 * math.sin(6 * t), 0)), giysi=kumas("#E8452C", .6), sac=None, ek=dagci_takimi("#E8452C", False), etek=False)
    pantolon("#24304A").parent = K.o
    k, s = termal_kamera("termal_ekran")
    g = kok("elde")
    k.parent = g
    for q in (1, -1):
        e = eldivenli_el(q)
        e.parent, e.location = g, (.375 * q, -.02, -.06)
    yg = kar_yagisi(36, merkez=(0, 1.0, 0))
    alan_isigi((-1.4, -2.9, 2.2), (0, 0, .8), 56, 1.1, "#FFFFFF")
    c = Kamera(35)

    def kare(t):
        a.ayarla(t)
        K.ayarla(t)
        s.kare(int(t * 24))
        yg.ayarla(t)
        q = 1 - (1 - min(1, (t + .12) / .34)) ** 3
        g.location = (.0 + .010 * math.sin(3 * t), -.55, .70 - .55 * (1 - q) + .012 * math.sin(4 * t))
        g.rotation_euler = (-.10, .03 * math.sin(2.7 * t), 0)
        w = yumusat(t / sure)
        c.bak(np.array([.0, -2.25 + .16 * w, 1.08]) + el_titremesi(t, .007), (0, 0, .96))
    return kare


def c_son(sure):
    """Tam ekran termal: ayının yalnız gözleri ve burnu dolaşıyor; sonunda ayı kameraya atlıyor."""
    AT = sure - .42

    def poz(t):
        u = gecis(t, AT, AT + .30)
        k = 1 - max(max(0, 1 - abs(t - q) / .07) for q in (.42, .98, 1.12))
        x = math.sin(2.9 * t)
        return dict(eller=((.36, .40 + .06 * u, .70 + .80 * u), (.36, -.40 - .06 * u, .70 + .80 * u)), kafa=(.35 * x * (1 - u), .02 - .15 * u, .12 * x), goz_=k * (1 + .4 * u), agiz=.06 + .9 * u, kutup=((-.2, 1, -.3), (-.2, -1, -.3)), ayak=((.05 * math.sin(9 * t), .04 * max(0, math.sin(9 * t))), (-.05 * math.sin(9 * t), .04 * max(0, -math.sin(9 * t)))))
    a, _ = termal_sahne(False, 0, 1.0, poz)
    h = resimli("hud", 36 / 35 * 1080 / 1920, 36 / 35, m_alfa_resim("termal_hud", 1, 1.0))
    c = Kamera(35)
    h.parent, h.location, h.rotation_euler = c.o, (0, 0, -1), (-math.pi / 2, 0, 0)
    _yalniz_kamera(h)
    sr = [yazi3("?", .15, m_isik("termal_soru", "#FFFFFF", 1.0), .03, .005) for _ in range(3)]

    def kare(t):
        a.ayarla(t)
        u = gecis(t, AT, AT + .36)
        a.kok.location = (.16 * math.sin(2.9 * t) * (1 - u), -.75 * u, .06 * abs(math.sin(9 * t)) * (1 - u) + .10 * math.sin(math.pi * u))
        for i, o in enumerate(sr):
            k = zipla(t - .10 - .16 * i, .34) * (1 - gecis(t, AT - .1, AT))
            o.scale = (max(1e-4, k),) * 3
            o.location = ((-.24, 0, .24)[i], -.2, (1.55, 1.62, 1.55)[i] + .02 * math.sin(6 * t + i))
            o.rotation_euler = (0, .18 * math.sin(7 * t + 2 * i), 0)
        w = yumusat(t / sure)
        c.bak(np.array([.0, -2.60 + .15 * w, 1.10]) + el_titremesi(t, .008), (0, 0, 1.00))
    return kare


CEKIM = {k[2:]: v for k, v in list(globals().items()) if k.startswith("c_")}

if __name__ == "__main__":
    main(CEKIM)
