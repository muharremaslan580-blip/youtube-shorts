"""'Futbol topu neden siyah beyaz' videosunun çekimleri: 70'ler evi, siyah beyaz televizyon, 32 parçalı top, emoji. Komut düzeni cekimler.py ile aynı."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cekimler import main, nesne  # noqa: E402
from emoji import emoji_yuz, kalp3, telefon3  # noqa: E402
from ev import Kisi, m_cizgili  # noqa: E402
from futbol import Kosucu, Top32, cim, deri_top, forma, telstar, tribun  # noqa: E402
from kutuphane import _yalniz_kamera, buyutec, duzlem, kumas, lamba, m_isik, oda_havasi, spot, yumusat  # noqa: E402
from londra import pantolon  # noqa: E402
from ortak import Patlama, Ucusan, gecis, gok_perde, gunes, hale, kivilcim_mesh, konfeti_mesh, m_altin_isik, m_plastik, m_resim, resimli, sekil3, yazi3, yildiz_sekli, zipla  # noqa: E402
from sahne import Kamera, alan_isigi, el_titremesi  # noqa: E402
from varlik import Kumas, halka  # noqa: E402
from yapi import TAU, Yapi, ekle, malzeme, rot, srgb, tas  # noqa: E402
from yetmisler import Seyirci, Televizyon, abajur, koltuk, oda70, sehpa, tablo, uzun_sac  # noqa: E402

ON = -math.pi / 2


def sek(t, T, h, f=0.0):
    """Zıplayan topun yüksekliği ve yere değme anındaki ezilme."""
    p = (t / T + f) % 1
    return 4 * h * p * (1 - p), math.exp(-min(p, 1 - p) * T / .035)


def cam_kirigi():
    y = []
    for r, b in (("#F4F6FA", .020), ("#17181D", .018), ("#AEB6C4", .014), ("#FFFFFF", .012)):
        q = Yapi()
        q.kutu((-b, -b * .3, -b), (b, b * .3, b), m_plastik("piksel" + r, r, .3, isima=.25), .002)
        y.append(q.mesh("piksel", 0))
    return y


def yildiz_mesh(r=.03, renk="#FFD23C"):
    o = sekil3([yildiz_sekli(r)], m_plastik("yildiz" + renk, renk, .25, isima=.7), r * .4, r * .1)
    me = o.data
    bpy.data.objects.remove(o)
    return me


# ---------------------------------------------------------------- televizyonda görünecek maç (siyah beyaza çevrilip ekrana konur)
def mac_sahnesi(eski):
    s = bpy.context.scene
    s.render.resolution_y = s.render.resolution_x * 3 // 4
    oda_havasi("#BFD3EE", .9, "#D7E3F2", .006, .3)
    gok_perde("#A9C6E8", .8)
    tribun(13.0, 40, 9.5, 1.1, .50)
    c1, c2 = malzeme("mc_a", srgb("#3E8A46"), .95), malzeme("mc_b", srgb("#4B9A52"), .95)
    y = Yapi()
    for i in range(-14, 15):
        y.izgara(np.array([[[1.6 * i, -4, 0], [1.6 * i, 12.5, 0]], [[1.6 * i + 1.6, -4, 0], [1.6 * i + 1.6, 12.5, 0]]], float), (c1, c2)[i % 2])
    ci = y.nesne("cim", 0)
    y = Yapi()                                                  # taç çizgisi
    y.kutu((-20, 3.6, .002), (20, 3.72, .006), malzeme("cizgi", srgb("#F4F4EE"), .8), .001)
    y.nesne("cizgi", 0)
    a = Kosucu((-.10, 0, 0), 0, .92, 2, 0, forma("#F4F2EC", "#1C2A55"), sort="#23305A", corap="#F4F2EC", sac="#2B1C12", agiz=.35)
    b = Kosucu((-1.25, .55, 0), 0, .92, 2, .37, forma("#A5232B", "#F4F2EC"), sort="#F4F2EC", corap="#A5232B", sac="#7A4A22", agiz=.5)
    R = .175
    top = (deri_top if eski else telstar)(R)
    gunes((.35, .60, -.70), 3.2)
    alan_isigi((1.5, -4, 3), (0, 0, 1), 120, 1.5, "#DCE8FF")
    c = Kamera(35)

    def kare(t):
        p = t % 1
        ci.location.x = -3.2 * 2 * p % 3.2
        a.ayarla(p)
        b.ayarla(p)
        f = (2 * p + .20) % 1
        top.location = (.78 + .20 * math.sin(TAU * f), -.12, R + .16 * max(0, math.sin(TAU * f)))
        top.rotation_euler = (.25, TAU * 2 * p, .3)
        c.bak(np.array([.02, -2.95, 1.20]), (.02, 0, .84))
    return kare


def c_mac_eski(sure):
    return mac_sahnesi(True)


def c_mac_yeni(sure):
    return mac_sahnesi(False)


# ---------------------------------------------------------------- açılış
def c_patlak(sure):
    """Top televizyonun camından fırlıyor; siyah ve beyaz parçaları sırayla kabarıyor."""
    oda_havasi("#FFD9A6", .75, "#FFD9A6", .002, .2)
    g = resimli("gunes70", 7, 7, m_resim("gunes70", 1, isima=.62))
    g.location = (0, 2.2, -.05)
    tv = Televizyon("karli", 3, 2, 1.0, dantel=False)
    K = 1.16
    tv.kok.scale = (K,) * 3
    TV = np.array([0, .12, -.52])
    EK = TV + np.array(tv.EKRAN) * K
    top = Top32(.225)
    ha = hale(.62, "#FFF3C8", .55, 1.7)
    pr = Patlama(cam_kirigi(), 130, EK + [0, -.05, 0], (1.0, 3.2), (0, -1, .15), 1.0, 1.6, 1.7, (.6, 1.6), 5, 1.5)
    hk = []
    for i in range(3):                                          # camdan yayılan halkalar
        y = Yapi()
        a = np.linspace(0, TAU, 61)
        y.boru(np.stack([.22 * np.cos(a), 0 * a, .19 * np.sin(a)], -1), .007, m_isik("cam_halka", "#FFFFFF", 1.8), n=7)
        hk.append(_yalniz_kamera(y.nesne("halka", 60)))
    alan_isigi((-1.7, -2.7, 2.0), (0, 0, -.1), 120, 1.0, "#FFF3DE")
    alan_isigi((2.0, -1.6, .2), (0, 0, -.1), 42, .8, "#9CC8FF")
    c = Kamera(35)

    def kare(t):
        g.rotation_euler.y = .16 * t
        q = 1 - (1 - min(1, (t + .16) / .52)) ** 3
        yer = EK * (1 - q) + np.array([.02, -.80, -.09]) * q
        s = gecis(t, .60, .72) * (1 - gecis(t, 1.45, 1.7))
        tv.kok.location = TV + [0, 0, .035 * s * abs(math.sin(15 * t))]
        tv.kok.rotation_euler = (0, .050 * s * math.sin(24 * t) + .06 * math.exp(-5 * t) * math.sin(30 * t), 0)
        tv.anten.rotation_euler = (0, .22 * s * math.sin(31 * t) + .25 * math.exp(-3 * t) * math.sin(26 * t), 0)
        tv.kare(int(t * 14))
        top.kok.location = yer + [0, 0, .020 * math.sin(3.4 * t)]
        top.kok.rotation_euler = (.35 + .15 * math.sin(1.7 * t), .3, -.9 + 1.15 * t + 2.4 * q)
        a, b = (t - 1.77), (t - 2.10)
        ps = .085 * math.exp(-5.5 * a) * abs(math.cos(9 * a)) * gecis(a, 0, .05) if a > 0 else 0
        pb = .070 * math.exp(-5.5 * b) * abs(math.cos(9 * b)) * gecis(b, 0, .05) if b > 0 else 0
        top.ayarla(lambda i, siyah, n: ((ps if siyah else pb), 0, 1 + 1.2 * (ps if siyah else pb)))
        ha.location = top.kok.location
        ha.location.y += .30
        pr.ayarla(t + .14)
        for i, o in enumerate(hk):
            p = (t + .10 - .13 * i) / .6
            o.scale = (max(1e-4, .7 + 2.0 * p) if 0 < p < 1 else 1e-4, 1, max(1e-4, .7 + 2.0 * p) if 0 < p < 1 else 1e-4)
            o.location = EK + [0, -.06, 0]
        w = yumusat(t / sure)
        v = .014 * math.exp(-6 * t)
        c.bak(np.array([.05 - .10 * w, -2.72 + .22 * w, .02]) + el_titremesi(t, .008) + [v * math.sin(80 * t), 0, v * math.sin(97 * t)], (0, 0, -.02))
    return kare


# ---------------------------------------------------------------- Meksika 1970
def sombrero(R=.62):
    y, h = Yapi(), malzeme("hasir", srgb("#EFC257"), .85, leke=.18, leke_olcek=14, kabart=(70, .6))
    y.donel([(.02, .001, .001), (-.02, .30 * R, .30 * R), (-.035, .60 * R, .60 * R), (.02, .84 * R, .84 * R), (.12, .97 * R, .97 * R), (.15, R, R), (.135, 1.01 * R, 1.01 * R), (.085, .95 * R, .95 * R), (-.03, .80 * R, .80 * R), (-.075, .58 * R, .58 * R), (-.055, .30 * R, .30 * R)], h, n=64)
    y.donel([(-.02, .40 * R, .40 * R), (.10, .36 * R, .36 * R), (.24, .27 * R, .27 * R), (.33, .15 * R, .15 * R), (.352, .06 * R, .06 * R), (.355, .001, .001)], h, n=48)
    for z, r, c in ((.012, .412, "#E2231A"), (.045, .402, "#FFFFFF"), (.078, .390, "#1F9D55")):
        halka(y, r * R, r * R, z, .015, m_plastik("serit" + c, c, .5), n=48, m=8)
    for i in range(28):
        a = TAU * i / 28
        y.kure(.026, m_plastik("ponpon" + str(i % 3), ("#E2231A", "#FFFFFF", "#1F9D55")[i % 3], .7), c=(1.01 * R * math.cos(a), 1.01 * R * math.sin(a), .145), nu=8, nv=12)
    return y.nesne("sombrero", 55)


def kaktus(h=1.0, kol=True):
    y, m = Yapi(), malzeme("kaktus", srgb("#3FA45B"), .6, leke=.2, leke_olcek=7)
    def govde(P, r):
        P = np.asarray(P, float)
        y.boru(P, r, m, n=22)
        for u in (P[0], P[-1]):
            y.kure(r, m, c=tuple(u), nu=10, nv=22)
    govde([(0, 0, .18), (0, 0, .5 * h), (0, 0, h)], .115)
    if kol:
        govde([(.09, 0, .45 * h), (.24, 0, .46 * h), (.30, 0, .56 * h), (.30, 0, .78 * h)], .070)
        govde([(-.09, 0, .58 * h), (-.22, 0, .59 * h), (-.27, 0, .68 * h), (-.27, 0, .86 * h)], .062)
    r = np.random.default_rng(4)
    ak = malzeme("diken", srgb("#FFF8DC"), .6)
    for i in range(70):
        a, z = r.uniform(0, TAU), r.uniform(.2, h)
        d = np.array([math.cos(a), math.sin(a), .15])
        p = np.array([0, 0, z]) + .113 * d * [1, 1, 0]
        y.boru(np.array([p, p + .016 * d, p + .032 * d]), [.0035, .0025, .0008], ak, n=5)
    for i in range(6):
        a = TAU * i / 6
        y.kure((.036, .036, .024), m_plastik("kaktus_cicek", "#FF4F93", .5), c=(.040 * math.cos(a), .040 * math.sin(a), h + .112), nu=8, nv=12)
    y.kure(.026, m_plastik("kaktus_goz", "#FFD23C", .5), c=(0, 0, h + .128), nu=8, nv=12)
    y.donel([(0, .15, .15), (.02, .16, .16), (.20, .205, .205), (.205, .225, .225), (.255, .225, .225), (.26, .20, .20), (.23, .19, .19), (.225, .001, .001)], malzeme("saksi", srgb("#C8643A"), .8, leke=.15), n=36)
    return y.nesne("kaktus", 55)


def bayraklar(p0, p1, n=9, b=.26, sark=.22, faz=0.0):
    """İpe dizili renkli kâğıt bayraklar (Meksika usulü, kesmeli)."""
    p0, p1, me = np.asarray(p0, float), np.asarray(p1, float), []
    for r in ("#FF4F93", "#FFC93C", "#2FB46A", "#3E9BFF", "#FF7A2F", "#9B5DE5"):
        y, m, u = Yapi(), m_plastik("papel" + r, r, .7, isima=.22), np.linspace(-.5, .5, 9)
        ust = np.array([[x * b, 0, 0] for x in u])
        alt = np.array([[x * b, 0, -b * (.78 + .12 * abs(math.sin(4 * math.pi * x)))] for x in u])
        for (z0, z1) in ((0, .22), (.42, .55), (.72, 1)):
            y.izgara(np.stack([ust * (1 - z0) + alt * z0, ust * (1 - z1) + alt * z1], 1), m)
        for x0, x1 in ((-.5, -.36), (-.20, -.08), (.08, .20), (.36, .5)):
            for z0, z1 in ((.20, .44), (.53, .74)):
                y.izgara(np.array([[[x0 * b, 0, -b * .84 * z0], [x0 * b, 0, -b * .84 * z1]], [[x1 * b, 0, -b * .84 * z0], [x1 * b, 0, -b * .84 * z1]]]), m)
        me.append(y.mesh("papel", 0))
    L = []
    for i in range(n):
        q = (i + .5) / n
        p = p0 + (p1 - p0) * q - np.array([0, 0, 4 * sark * q * (1 - q)])
        L.append((nesne("papel", me[i % len(me)], tuple(p)), i * .9 + faz))
    u = np.linspace(0, 1, 40)
    y = Yapi()
    y.boru(p0 + (p1 - p0) * u[:, None] - np.array([0, 0, 4 * sark]) * (u * (1 - u))[:, None], .005, malzeme("ip", srgb("#F2EFE6"), .9), n=6)
    y.nesne("ip", 50)
    return lambda t: [setattr(o, "rotation_euler", (.28 * math.sin(4.2 * t + f), .05 * math.sin(3 * t + f), 0)) for o, f in L]


def c_meksika(sure):
    """Sombrero takmış siyah beyaz top, statta kaktüslerin arasında zıplıyor."""
    oda_havasi("#BFDDF5", .85, "#D7E8F5", .008, .4)
    gok_perde("#58B5F0", .95)
    cim()
    tribun(13.0, 34, 9.0, 1.1, .60)
    top = telstar(.40)
    so = sombrero(.60)
    kt = [kaktus(1.05), kaktus(.80)]
    kt[0].location, kt[1].location, kt[1].scale = (-.78, .85, 0), (.80, .70, 0), (-1, 1, 1)
    sall = [bayraklar((-1.7, .9, 2.02), (1.7, .9, 1.96), 10, .30, .16), bayraklar((-2.1, 1.9, 2.20), (2.1, 1.9, 2.30), 11, .32, .16, 2)]
    kf = Ucusan(konfeti_mesh(b=.026), 80, (0, .2, .1), (1.1, .9, 2.4), (.6, 1.3), .55, 6, 3.0, True, -1)
    gunes((.45, .70, -.62), 3.9)
    alan_isigi((-1.6, -3.0, 2.0), (0, 0, .6), 70, 1.2, "#E6F2FF")
    c = Kamera(35)

    def kare(t):
        h, e = sek(t, .62, .34, .30)
        k = 1 - .13 * e
        top.location, top.scale = (0, 0, h + .40 * k), (.40 * (1 + .06 * e), .40 * (1 + .06 * e), .40 * k)
        top.rotation_euler = (.35, .12 * math.sin(5 * t), .4 + .8 * t)
        g = .05 * math.exp(-3 * ((t / .62 + .30) % 1)) * abs(math.sin(14 * t))
        so.location = (0, 0, h + .40 * k + .335 * k + g)
        so.rotation_euler = (.10 + .04 * math.sin(6 * t), .07 * math.sin(7 * t), 1.6 * t)
        for i, o in enumerate(kt):
            o.rotation_euler.y = .06 * math.sin(10.1 * t + 1.5 * i) * (1 if i else -1)
        for f in sall:
            f(t)
        kf.ayarla(t)
        w = yumusat(t / sure)
        c.bak(np.array([-.14 + .28 * w, -3.10 + .30 * w, .82]) + el_titremesi(t, .010), (0, 0, .95))
    return kare


# ---------------------------------------------------------------- 70'ler salonu
AILE = (dict(sac="#2B1C12", biyik="#2B1C12", giysi=("#2E6B4F",), yaka="#F3E6C8"), dict(sac="#7A3E1C", giysi=("#D9527A",), yaka="#F3E6C8"), dict(sac="#C98A3A", giysi=("#3E7FD0",), yaka="#FFC93C"))


def _kiyafet(i):
    a = dict(AILE[i])
    a["giysi"], a["yaka"] = kumas(a["giysi"][0], .85), kumas(a["yaka"], .85)
    if i == 1:
        a["ek"] = uzun_sac("#7A3E1C", "#FF8A3C")
    return a


def c_oda(sure):
    """Kanepenin arkasından: aile siyah beyaz televizyonda maç izliyor."""
    oda_havasi("#C98A52", .42, "#3A2012", .012, .3)
    oda70(1.10, 2.6)
    s = sehpa(1.5, .52, .46)
    s.location = (0, .55, 0)
    tv = Televizyon("mac_eski", 6, 4, 1.05)
    tv.kok.location, tv.kok.scale = (0, .55, .46), (1.22,) * 3
    abajur((1.06, .72, 0), 14)
    tablo(-.86, 1.72, .52, .40, "tablo70", 1.10)
    k = koltuk()
    k.location, k.rotation_euler.z = (0, -1.10, 0), math.pi
    KO = .82

    def poz(i):
        def p(t):
            z = .10 * math.sin(9 * t + 2 * i)
            u = gecis(t, .15 + .1 * i, .40 + .1 * i)
            el = ((.24, .24, 1.05 + .55 * u + z), (.24, -.24, 1.05 + .55 * u - z)) if i != 1 else ((.26, .16, 1.02), (.26, -.16, 1.02 + .50 * u + z))
            return dict(eller=el, agiz=.5, bas=(.10 * math.sin(4 * t + i), 0), egim=.05 * math.sin(5 * t + i))
        return p
    A = [Seyirci(-.50, -1.02, 1, KO, poz(0), bacak=False, **_kiyafet(0)), Seyirci(.50, -1.02, 1, KO * .96, poz(1), bacak=False, **_kiyafet(1)), Seyirci(.0, -1.0, 1, KO * .66, poz(2), bacak=False, **_kiyafet(2))]
    spot((-1.2, -2.2, 2.9), (0, .8, .9), 170, 60, .8, "#FFE2BC", .4)
    alan_isigi((1.6, -2.8, 2.4), (0, -1, 1.0), 52, 1.0, "#FFD6A8")
    tvl = lamba((-.13, .02, .95), 7, "#BFD6FF", .20)
    c = Kamera(35)

    def kare(t):
        tv.kare(int(t * 24) % 24)
        tvl.data.energy = 7 + 2.0 * math.sin(23 * t) + 1.2 * math.sin(41 * t)
        for i, a in enumerate(A):
            a.ayarla(t, .02 * abs(math.sin(9 * t + i)))
        w = yumusat(t / sure)
        c.bak(np.array([.10 - .10 * w, -3.25 + .40 * w, 1.62 - .05 * w]) + el_titremesi(t, .008), (0, .55, 1.02 - .04 * w))
    return kare


def c_ekran(sure):
    """Görüntü kayıyor; baba televizyona vurunca düzeliyor."""
    oda_havasi("#C98A52", .46, "#3A2012", .012, .3)
    oda70(1.25, 2.4, None)
    sehpa(1.5, .52, .46)
    tv = Televizyon("mac_eski", 6, 4, 1.10)
    tv.kok.location = (0, 0, .46)
    tv.anten.location = (.02, .05, .74)
    VUR = .46

    def poz(t):
        i = gecis(t, VUR - .26, VUR - .10)
        d = gecis(t, VUR - .10, VUR)
        k = gecis(t, VUR + .22, VUR + .45)
        z = 1.50 + .44 * i * (1 - d)
        return dict(eller=((.10, .30, 1.10), (.46, -.14, z)), goz=1.0 + .15 * k, agiz=.10 + .60 * k, gul=-.6 + 1.6 * k, kas=-.5 + 1.2 * k, bas=(-.18, .16 - .10 * k), bak=(-.6 * (1 - k), -.8 * (1 - k)), egim=.06 * d)
    b = Kisi((.46, .56, -.06), ON, .90, poz, giysi=kumas("#2E6B4F", .85), yaka=kumas("#F3E6C8", .85), sac="#2B1C12", biyik="#2B1C12", etek=False)
    pantolon("#5A3A22").parent = b.o
    tz = Patlama([kivilcim_mesh(.006, "#FFE9B8", 1.6)], 30, (.30, -.02, 1.24), (.4, 1.1), (0, -.3, 1), 1.0, 1.4, 1.8, sure=.8)
    spot((-1.4, -2.4, 2.8), (0, .2, 1.0), 120, 60, .8, "#FFDDB0", .4)
    alan_isigi((1.6, -2.2, 1.8), (.2, .2, 1.1), 26, .9, "#FFC890")
    tvl = lamba((-.13, -.55, .85), 3.5, "#BFD6FF", .20)
    c = Kamera(35)

    def kare(t):
        u = max(0, t - VUR)
        kay = (1.9 * t) % 1 if t < VUR else (((1.9 * VUR) % 1) * math.exp(-14 * u) if u < .5 else 0)
        tv.kare(int(t * 24) % 24 if t > VUR else int(t * 9) % 24, kay)
        s = math.exp(-7 * u) if t > VUR else 0
        tv.kok.rotation_euler = (0, .030 * s * math.sin(60 * u), 0)
        tv.kok.location.z = .46 - .012 * s * math.cos(50 * u)
        tv.anten.rotation_euler = (0, .35 * s * math.sin(38 * u), 0)
        tv.dugme[0].rotation_euler.y = -1.2 * gecis(t, VUR + .5, VUR + .8)
        b.ayarla(t)
        tz.ayarla(t - VUR)
        tvl.data.energy = 3.5 + 1.0 * math.sin(23 * t)
        w = yumusat(t / sure)
        v = .012 * s
        c.bak(np.array([.02, -2.42 + .28 * w, 1.04 - .04 * w]) + el_titremesi(t, .007) + [v * math.sin(80 * t), 0, v * math.sin(97 * t)], (.03, 0, .97 - .04 * w))
    return kare


# ---------------------------------------------------------------- eski deri top
def c_eski(sure):
    """Kahverengi deri top çimlere düşüp sekiyor."""
    oda_havasi("#BFDDF5", .80, "#D7E8F5", .008, .4)
    gok_perde("#8CC9F0", .95)
    cim()
    tribun(13.0, 34, 9.0, 1.1, .50)
    R = .34
    top = deri_top(R)
    tz = Patlama([kivilcim_mesh(.012, "#8FCB6A", .5), kivilcim_mesh(.010, "#C9A06A", .5)], 60, (0, -.1, .03), (.6, 1.6), (0, -.2, .8), 1.0, 3.0, 1.4, sure=.8)
    gunes((.45, .70, -.62), 3.9)
    alan_isigi((-1.5, -2.6, 1.6), (0, 0, .4), 60, 1.0, "#FFF0D8")
    c = Kamera(35)
    AN = .14

    def kare(t):
        if t < AN:
            h, e = 1.6 * (1 - ((t + .22) / (AN + .22)) ** 2), 0
        else:
            u = t - AN
            h, e = (4 * .30 * (u / .50) * (1 - u / .50) if u < .50 else 4 * .06 * min(1, (u - .5) / .24) * (1 - min(1, (u - .5) / .24))), math.exp(-u / .05) + .4 * (math.exp(-(u - .5) / .05) if u > .5 else 0)
        k = 1 - .16 * min(1, e)
        top.location, top.scale = (0, 0, h + R * k), (R * (1 + .08 * e), R * (1 + .08 * e), R * k)
        top.rotation_euler = (-.10 + .5 * math.exp(-3 * t), .15, .55 - 1.1 * t)
        tz.ayarla(t - AN)
        w = yumusat(t / sure)
        v = .016 * math.exp(-8 * max(0, t - AN)) * (t > AN)
        c.bak(np.array([.10, -2.55 + .30 * w, .62]) + el_titremesi(t, .010) + [v * math.sin(80 * t), 0, v * math.sin(97 * t)], (0, 0, .60))
    return kare


def c_kayip(sure):
    """Ekranda büyüteçle top aranıyor; gri top gri çimde seçilmiyor."""
    oda_havasi("#C98A52", .40, "#3A2012", .012, .3)
    oda70(1.25, 2.4, None)
    sehpa(1.5, .52, .46)
    tv = Televizyon("mac_eski", 6, 4, 1.12)
    tv.kok.location = (0, 0, .46)
    by = buyutec()
    B = 3.3
    by.scale = (B,) * 3
    sr = [yazi3("?", .16, m_plastik("soru", "#FF4B3E", .3, isima=.4), .04, .006, kenar=m_plastik("soru_k", "#FFFFFF", .4, isima=.3)) for _ in range(2)]
    spot((-1.4, -2.4, 2.8), (0, .2, 1.0), 110, 60, .8, "#FFDDB0", .4)
    alan_isigi((1.6, -2.2, 1.6), (.2, .2, 1.0), 24, .9, "#FFC890")
    c = Kamera(35)

    def kare(t):
        tv.kare(int(t * 24) % 24)
        a = 6.2 * t + .6
        by.location = (-.12 + .20 * math.cos(a), -.52, .84 + .10 * math.sin(1.7 * a))
        by.rotation_euler = (math.pi / 2, -2.25 + .12 * math.sin(a), 0)
        for i, o in enumerate(sr):
            k = zipla(t - .22 - .20 * i, .30)
            o.scale = (k,) * 3
            o.location = ((-.36, .30)[i], -.45, (1.17, 1.20)[i] + .02 * math.sin(6 * t + i))
            o.rotation_euler = (0, .18 * math.sin(7 * t + 2 * i), 0)
        w = yumusat(t / sure)
        c.bak(np.array([-.04, -2.10 + .22 * w, .98]) + el_titremesi(t, .008), (-.04, 0, .94 - .02 * w))
    return kare


def c_aile(sure):
    """Televizyonun içinden: aile gözlerini kısmış, sağa sola eğilip topu arıyor."""
    oda_havasi("#C98A52", .34, "#3A2012", .012, .3)
    oda70(.95, 2.4)
    k = koltuk()
    k.location = (0, .30, 0)
    abajur((1.12, .62, 0), 10)
    tablo(-.60, 1.78, .52, .40, "tablo70", .95)
    KO = .82

    def poz(i):
        def p(t):
            q = math.sin(5.0 * t - .5)
            z = gecis(t, .78, .92)
            el = {0: ((.40, .10, 1.10), (.24 + .10 * z, -.22, 1.05 + .62 * z)), 1: ((.30, .13, 1.40), (.30, -.13, 1.05)), 2: ((.24, .13, 1.62), (.24, -.13, 1.62))}[i]
            return dict(eller=el, goz=.34 if i != 2 else .9, bak=(.9 * q, 0), agiz=.16 + .10 * z, gul=-.5, kas=-.8, bas=(.30 * q, .05), egim=.24)
        return p

    def durbun(y, G, Bm):                                       # çocuğun dürbünü
        m = m_plastik("durbun", "#22262F", .3)
        for s in (1, -1):
            y.donel([(0, .026, .026), (.05, .030, .030), (.10, .036, .036), (.101, .001, .001)], m, n=20, M=Bm @ tas(.112, .036 * s, 1.690) @ rot("Y", math.pi / 2), kapak=True)
            y.donel([(.1012, .030, .030), (.1016, .001, .001)], m_isik("durbun_cam", "#BFE0FF", 1.1), n=20, M=Bm @ tas(.112, .036 * s, 1.690) @ rot("Y", math.pi / 2))
    A = []
    for i, (x, y_, o) in enumerate(((-.56, .02, KO), (.56, .02, KO * .96), (0, -.02, KO * .74))):
        kw = _kiyafet(i)
        if i == 2:
            kw["ek"] = durbun
        A.append(Seyirci(x, y_, -1, o, poz(i), pantolon_=("#5A3A22", "#2E4A7A", "#7A2A3A")[i], otur=.45 if i != 2 else .47, **kw))
    sr = [yazi3("?", .19, m_plastik("soru", "#FF4B3E", .3, isima=.45), .04, .006, kenar=m_plastik("soru_k", "#FFFFFF", .4, isima=.3)) for _ in range(3)]
    spot((-1.0, -2.0, 3.0), (0, .3, .9), 90, 60, .8, "#FFD9A8", .4)
    tvl = alan_isigi((0, -1.9, .85), (0, 0, 1.0), 74, .8, "#D3E2FF")
    c = Kamera(35)

    def kare(t):
        q = math.sin(5.0 * t - .5)
        for i, a in enumerate(A):
            a.ayarla(t)
            a.o.rotation_euler.x = 0
            a.o.rotation_euler.y = .13 * q
        for i, o in enumerate(sr):
            k = zipla(t - .10 - .14 * i, .30)
            o.scale = (k,) * 3
            o.location = ((-.56, .56, 0)[i] + .10 * q, -.10, (1.50, 1.47, 1.42)[i] + .02 * math.sin(6 * t + i))
            o.rotation_euler = (0, .16 * math.sin(7 * t + 2 * i), 0)
        if tvl is not None and hasattr(tvl, "data"):
            tvl.data.energy = 74 + 13 * math.sin(25 * t) + 7 * math.sin(43 * t)
        w = yumusat(t / sure)
        c.bak(np.array([.0, -2.95 + .26 * w, 1.10]) + el_titremesi(t, .008), (0, 0, 1.03))
    return kare


# ---------------------------------------------------------------- 12 siyah + 20 beyaz
def studyo(renk="#2FA7A0", koyu="#0F5E66"):
    oda_havasi("#DFF5F2", .70, renk, .002, .2)
    y = Yapi()
    b = np.linspace(0, 1, 16)                                   # sonsuz fon: yer kıvrılıp duvara çıkar
    P = np.array([[0, -4.0, 0]] + [[0, 1.2 + 1.4 * math.sin(q * math.pi / 2), 1.4 * (1 - math.cos(q * math.pi / 2))] for q in b] + [[0, 2.6, 7]])
    y.izgara(np.stack([P + [-7, 0, -.86], P + [7, 0, -.86]]), malzeme("studyo" + renk, srgb(renk), .8))
    o = y.nesne("studyo", 60)
    o.data.shade_smooth()
    alan_isigi((-1.7, -2.6, 2.4), (0, 0, 0), 150, 1.1, "#FFF6E6")
    alan_isigi((2.1, -1.2, .8), (0, 0, 0), 46, .9, "#BFE6FF")
    return o


def c_siyah12(sure):
    """On iki siyah beşgen uçup küredeki yerlerine oturuyor."""
    studyo()
    top = Top32(.46)
    top.kok.location = (0, 0, -.02)
    r = np.random.default_rng(5)
    G = r.normal(size=(32, 3))
    G /= np.linalg.norm(G, axis=1, keepdims=True)
    y = Yapi()                                                  # içteki kalıp
    y.kure(.405, m_plastik("kalip", "#FFD23C", .35, isima=.12), nu=30, nv=48)
    kl = y.nesne("kalip", 60)
    kl.parent = top.kok
    kv = [Patlama([kivilcim_mesh(.009, "#FFE07A", 2.6)], 8, (0, 0, 0), (.4, 1.0), (0, -1, 0), 1.4, .5, 2.0, sure=.45, tohum=i) for i in range(12)]
    BAS, ARA = .46, .042
    c = Kamera(35)

    def kare(t):
        top.kok.rotation_euler = (.20, 0, -.5 + 1.1 * t)
        bpy.context.view_layer.update()
        M = np.array(top.kok.matrix_world)

        def fn(i, siyah, n):
            if not siyah:
                return 0, 0, 0
            u = (t - BAS - ARA * i) / .16
            if u >= 1:
                e = t - BAS - ARA * i - .16
                return .05 * math.exp(-14 * e) * abs(math.sin(40 * e)), 0, 1
            q = max(0, u) ** 2
            return (.62 + .16 * math.sin(3 * t + i)) * (1 - q) + .10 * math.exp(-4 * t), (1 - q) * (2.2 * t + i), .82 + .18 * q
        top.ayarla(fn)
        for i, k in enumerate(kv):
            o, _, _, n = top.p[i]
            k.m = (M @ np.array([*(n * .50), 1]))[:3]
            k.ayarla(t - BAS - ARA * i - .16)
        w = yumusat(t / sure)
        c.bak(np.array([.0, -3.05 + .40 * w, .22]) + el_titremesi(t, .007), (0, 0, .0))
    return kare


def c_beyaz20(sure):
    """Yirmi beyaz altıgen de oturuyor: top tamam."""
    studyo("#7A5BD8", "#3B2A86")
    top = Top32(.46)
    top.kok.location = (0, 0, -.02)
    y = Yapi()
    y.kure(.405, m_plastik("kalip", "#FFD23C", .35, isima=.12), nu=30, nv=48)
    y.nesne("kalip", 60).parent = top.kok
    BAS, ARA = -.02, .020
    SON = BAS + 19 * ARA + .15
    pat = Patlama(konfeti_mesh(b=.024) + [yildiz_mesh(.034)], 110, (0, -.1, 0), (1.4, 3.2), (0, -.4, .4), 1.6, 2.0, 1.5, sure=1.4)
    ha = hale(1.0, "#FFF3C8", .8, 1.6)
    ha.location = (0, .5, 0)
    c = Kamera(35)

    def kare(t):
        e = t - SON
        z = .05 * math.exp(-5 * e) * abs(math.sin(16 * e)) if e > 0 else 0
        top.kok.rotation_euler = (.20 + .10 * t, 0, .6 + (1.4 * t if e < 0 else 1.4 * SON + 6.0 * (1 - math.exp(-2.4 * e)) / 2.4))
        top.kok.scale = (1 + 1.6 * z,) * 3

        def fn(i, siyah, n):
            if siyah:
                return 0, 0, 1
            u = (t - BAS - ARA * ((i * 7) % 20)) / .15
            if u >= 1:
                q = (u - 1) * .15
                return .04 * math.exp(-14 * q) * abs(math.sin(40 * q)), 0, 1
            q = max(0, u) ** 2
            return .75 * (1 - q), (1 - q) * 1.6, .8 + .2 * q
        top.ayarla(fn)
        pat.ayarla(e)
        k = gecis(e, 0, .2)
        ha.scale = (max(1e-3, k),) * 3
        ha.rotation_euler = (math.pi / 2, 0, 0)
        w = yumusat(t / sure)
        v = .014 * math.exp(-7 * e) * (e > 0)
        c.bak(np.array([.0, -2.85 + .30 * w, .20]) + el_titremesi(t, .007) + [v * math.sin(80 * t), 0, v * math.sin(97 * t)], (0, 0, 0))
    return kare


def c_yeni(sure):
    """Yeni top televizyonda pırıl pırıl seçiliyor; aile havalara uçuyor."""
    oda_havasi("#C98A52", .46, "#3A2012", .012, .3)
    oda70(1.25, 2.4, None)
    sehpa(1.5, .52, .46)
    tv = Televizyon("mac_yeni", 6, 4, 1.15)
    tv.kok.location = (0, 0, .46)
    KO = .60

    def poz(i):
        def p(t):
            w = .10 * math.sin(15 * t + 2 * i)
            return dict(eller=((.05, .42, 1.78 + w), (.05, -.42, 1.78 - w)), agiz=.8, bas=(.15 * math.sin(7 * t + i), 0))
        return p
    A = [Seyirci(x, -.98, 1, k, poz(i), bacak=False, otur=o, **_kiyafet(i)) for i, (x, k, o) in enumerate(((-.36, KO, -.09), (.36, KO * .96, -.09), (0, KO * .78, -.09)))]
    ys = Patlama([yildiz_mesh(.034), yildiz_mesh(.024, "#FFFFFF"), yildiz_mesh(.028, "#FF8A3C")], 60, (.10, -.35, .80), (.8, 2.2), (0, -.4, .5), 1.6, 1.0, 1.5, sure=1.6)
    kf = Ucusan(konfeti_mesh(b=.018), 60, (0, -.5, .3), (.75, .4, 1.6), (.6, 1.3), .7, 6, 3.0, True, -1)
    spot((-1.4, -2.4, 2.8), (0, .2, 1.0), 130, 60, .8, "#FFDDB0", .4)
    alan_isigi((1.6, -2.4, 1.8), (.2, -.4, .9), 30, .9, "#FFC890")
    lamba((-.13, -.55, .85), 4, "#D6E6FF", .20)
    c = Kamera(35)

    def kare(t):
        tv.kare(int(t * 24) % 24)
        tv.kok.location.z = .46 + .016 * abs(math.sin(9 * t))
        tv.anten.rotation_euler = (0, .12 * math.sin(18 * t), 0)
        for i, a in enumerate(A):
            a.ayarla(t, .06 * abs(math.sin(8.5 * t + i)))
        ys.ayarla(t - .06)
        kf.ayarla(t)
        w = yumusat(t / sure)
        c.bak(np.array([-.02, -2.42 + .26 * w, 1.00]) + el_titremesi(t, .008), (-.02, 0, .90))
    return kare


# ---------------------------------------------------------------- bugün
def c_sevgi(sure):
    """Çocuklar siyah beyaz toplarla zıplıyor, kalpler uçuşuyor."""
    oda_havasi("#BFDDF5", .85, "#D7E8F5", .008, .4)
    gok_perde("#58B5F0", .95)
    cim()
    KO = .62
    A = []

    def poz(i):
        def p(t):
            w = .08 * math.sin(14 * t + 2 * i)
            return dict(eller=((.10, .34, 1.92 + w), (.10, -.34, 1.92 - w)) if i != 1 else ((.24, .12, 1.98), (.24, -.12, 1.98)), agiz=.75 + .2 * math.sin(11 * t + i), goz=1.05, gul=1.0, kas=.6, bas=(.14 * math.sin(6 * t + i), -.12))
        return p
    for i, (x, y_, g, s, pn) in enumerate(((-.52, .25, "#FFC93C", "#2B1C12", "#2E4A7A"), (0, -.02, "#E2453C", "#7A3E1C", "#23305A"), (.52, .25, "#8B5CF0", "#C98A3A", "#2E6B4F"))):
        k = Kisi((x, y_, 0), ON, KO, poz(i), giysi=kumas(g, .8), yaka=kumas("#FFFFFF", .8), sac=s, etek=False)
        pantolon(pn, "#F4F4F0").parent = k.o
        A.append((k, y_))
    ust = telstar(.165)
    T = [(telstar(r), x, y_, h, T_, f, r) for x, y_, r, h, T_, f in ((-.95, .9, .17, .75, .66, .1), (.98, .8, .17, .85, .70, .5), (-.30, 1.5, .16, 1.25, .80, .3), (.40, 1.7, .16, 1.45, .86, .8), (-.80, -.35, .13, .30, .46, .6), (.80, -.35, .13, .34, .48, .2), (-1.2, 2.4, .17, 1.7, .9, .0), (1.25, 2.5, .17, 1.5, .85, .4))]
    kl = [kalp3(.13, r, .045, .35).data for r in ("#FF2E4C", "#FF6FA0", "#FF2E4C")]
    for o in [o for o in bpy.data.objects if o.name.startswith("kalp")]:
        bpy.data.objects.remove(o)
    kp = Ucusan(kl, 26, (0, .1, .55), (.95, .5, 1.5), (.5, 1.2), .55, 5, .12)
    tribun(13.0, 34, 9.0, 1.1, .60)
    gunes((.45, .70, -.62), 3.9)
    alan_isigi((-1.5, -2.8, 1.8), (0, 0, .7), 66, 1.2, "#E6F2FF")
    c = Kamera(35)

    def kare(t):
        for i, (k, y_) in enumerate(A):
            h, _ = sek(t, .46, .15, .33 * i)
            k.ayarla(t)
            k.o.location.z = h
        h, _ = sek(t, .92, .34, .35)
        ust.location, ust.rotation_euler = (0, -.17, 1.42 + h), (3 * t, 1.5 * t, 0)
        for o, x, y_, H, T_, f, r in T:
            h, e = sek(t, T_, H, f)
            o.location, o.scale = (x, y_, h + r * (1 - .15 * e)), (r * (1 + .07 * e), r * (1 + .07 * e), r * (1 - .15 * e))
            o.rotation_euler = (3 * t + f * 6, 2 * t, f)
        kp.ayarla(t)
        for o, *_ in kp.a:
            o.rotation_euler = (0, .25 * math.sin(4 * t + o.location.x * 9), .4 * math.sin(3 * t + o.location.z * 5))
        w = yumusat(t / sure)
        c.bak(np.array([-.12 + .24 * w, -3.15 + .30 * w, .78]) + el_titremesi(t, .010), (0, 0, .95))
    return kare


def c_emoji(sure):
    """Telefonun emoji klavyesinden siyah beyaz top fırlıyor."""
    oda_havasi("#FFE1F0", .75, "#FF8FB8", .002, .2)
    g = resimli("fon", 9, 9, malzeme("emoji_fon", srgb("#FF6F9F"), 1, isima=.50))
    g.location = (0, 2.4, 0)
    te = telefon3("sohbet", 1.16, 2.42, .70)
    # klavyedeki boş göz: resimde (450, 1410) / (900, 1880)
    en, boy = 1.16 * (1 - .08), 2.42 - .08 * 1.16
    gz = np.array([0, 0, (.5 - 1410 / 1880) * boy])
    TZ = .62
    top = telstar(.105)
    y = Yapi()                                                  # dokunan parmak
    ten = malzeme("parmak", srgb("#E0A57C"), .5)
    y.boru(np.array([[0, 0, 0], [.10, -.06, -.16], [.24, -.14, -.42], [.42, -.22, -.80]]), [.052, .060, .068, .076], ten, n=20)
    y.kure((.052, .052, .052), ten, nu=12, nv=20)
    y.kure((.034, .016, .040), malzeme("tirnak", srgb("#F6CDB8"), .3, kat=.5), c=(-.004, -.046, .006), nu=8, nv=14)
    y.boru(np.array([[.36, -.19, -.68], [.44, -.23, -.86], [.62, -.32, -1.3]]), [.100, .125, .130], kumas("#3E7FD0", .85), n=22)
    pr = y.nesne("parmak", 60)
    DOK = .36
    ha = hale(.42, "#FFFFFF", .75, 1.6)
    pat = Patlama([yildiz_mesh(.030), yildiz_mesh(.022, "#FFFFFF"), yildiz_mesh(.026, "#3E9BFF")], 46, (0, -.18, TZ + gz[2]), (.8, 2.0), (0, -.6, .3), 1.4, 1.2, 1.6, sure=1.1)
    hk = []
    for i in range(2):
        q = Yapi()
        a = np.linspace(0, TAU, 49)
        q.boru(np.stack([.12 * np.cos(a), 0 * a, .12 * np.sin(a)], -1), .007, m_isik("dokunus", "#3E9BFF", 1.6), n=7)
        hk.append(_yalniz_kamera(q.nesne("halka", 60)))
    alan_isigi((-1.7, -2.8, 2.2), (0, 0, 0), 84, 1.0, "#FFFFFF")
    alan_isigi((2.1, -1.4, .4), (0, 0, 0), 40, .9, "#CFE0FF")
    c = Kamera(35)

    def kare(t):
        te.location, te.rotation_euler = (0, 0, TZ + .012 * math.sin(3 * t)), (0, .02 * math.sin(2.6 * t), .10 * math.sin(1.9 * t + .4))
        G = np.array([0, 0, te.location.z + gz[2]])
        i_, k = gecis(t, .06, DOK), gecis(t, DOK + .10, DOK + .42)
        pr.location = G + np.array([.05, -.10, -.02]) + np.array([.34, -.40, -.46]) * (1 - i_) + np.array([.55, -.40, -.62]) * k
        q = zipla(t - DOK - .02, .40)
        u = gecis(t, DOK, DOK + .38)
        top.location = G + np.array([0, -.10 - .62 * u, .06 * u + .02 * math.sin(6 * t) * u])
        top.scale = (.082 if t < DOK else .082 + .118 * max(0, q),) * 3
        top.rotation_euler = (.3 + 2.4 * u, .2, .5 + 1.8 * t * u)
        ha.location, ha.scale = top.location + type(top.location)((0, .22, 0)), (max(1e-3, u),) * 3
        pat.ayarla(t - DOK)
        for j, o in enumerate(hk):
            p = (t - DOK - .10 * j) / .45
            o.scale = (max(1e-4, .4 + 1.7 * p) if 0 < p < 1 else 1e-4, 1, max(1e-4, .4 + 1.7 * p) if 0 < p < 1 else 1e-4)
            o.location = G + [0, -.07, 0]
        w = yumusat(t / sure)
        c.bak(np.array([.10 - .10 * w, -3.0 + .32 * w, .06]) + el_titremesi(t, .007), (0, 0, .04))
    return kare


def c_son(sure):
    """Siyah beyaz top, renkli emojilerin ortasında; sonunda kameraya fırlıyor."""
    oda_havasi("#FFF0D0", .80, "#FFB84A", .002, .2)
    g = resimli("gunes70", 8, 8, m_resim("gunes70", 1, isima=.62))
    g.location = (0, 2.4, -.05)
    top = telstar(.34)
    E = [(emoji_yuz("gulen", .21), -.50, .30, .15), (emoji_yuz("kalp", .21), .50, .34, .10), (emoji_yuz("saskin", .19), -.50, -.32, .05), (emoji_yuz("gulen", .20, "#FFC93A"), .50, -.30, .12), (kalp3(.30, "#FF2E4C"), 0, .53, .30)]
    kf = Ucusan(konfeti_mesh(b=.022), 90, (0, .2, -1.2), (1.0, .6, 2.6), (.6, 1.3), .6, 6, 3.0, True, -1)
    ha = hale(.85, "#FFFFFF", .70, 1.7)
    ha.location = (0, .55, -.02)
    alan_isigi((-1.7, -2.8, 2.2), (0, 0, 0), 92, 1.0, "#FFF8EC")
    alan_isigi((2.1, -1.4, .4), (0, 0, 0), 50, .9, "#CFE0FF")
    c = Kamera(35)
    FIR = sure - .34

    def kare(t):
        g.rotation_euler.y = -.16 * t
        u = max(0, t - FIR) / .34
        top.location = (0, -.10 - 1.85 * u ** 2.2, -.02 + .025 * abs(math.sin(7 * t)))
        top.rotation_euler = (.35 + 5 * u ** 2, .25 * math.sin(3 * t), .3 + 1.6 * t)
        z = .34 * (1 + .10 * math.exp(-5 * t) * abs(math.cos(16 * t)))
        top.scale = (z,) * 3
        for i, (o, x, zz, y_) in enumerate(E):
            k = zipla(t + .10 - .07 * i, .36)
            o.scale = (max(1e-4, k),) * 3
            a = math.sin(7 * t + 1.4 * i)
            o.location = (x * (1 + .5 * u), y_, zz + .035 * a - .02)
            o.rotation_euler = (0, .16 * a, .30 * (-1 if x > 0 else 1 if x < 0 else 0))
        kf.ayarla(t)
        w = yumusat(t / sure)
        c.bak(np.array([.04 - .08 * w, -2.75 + .14 * w, .04]) + el_titremesi(t, .007), (0, 0, .02))
    return kare


CEKIM = {k[2:]: v for k, v in list(globals().items()) if k.startswith("c_")}

if __name__ == "__main__":
    main(CEKIM)
