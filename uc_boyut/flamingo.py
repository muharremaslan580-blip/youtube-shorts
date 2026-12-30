"""'Flamingolar pembe doğmaz' videosunun çekimleri: yumurta, gri yavru, yavru sürüsü, renk kartları, su altında yemek, boyacı karidesler, boyun boyunca lokma,
yedikçe pembeleşme, lokanta, hayvanat bahçesi, solan renk, yeme takviye, İzmir Saat Kulesi, Gediz Deltası, gün batımında sürü."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cekimler import main  # noqa: E402
from ankara import isinli_fon  # noqa: E402
from emoji import kalp3  # noqa: E402
from ev import Kisi  # noqa: E402
from fabrika import kasket  # noqa: E402
from karakter import m_saf  # noqa: E402
from kus import *  # noqa: E402,F403
from kutuphane import _yalniz_kamera, kumas, oda_havasi, yumusat  # noqa: E402
from londra import pantolon  # noqa: E402
from okyanus import bulutlar, kabarcik_mesh, kok  # noqa: E402
from ortak import Patlama, Ucusan, gecis, gok_perde, gunes, hale, kirp, kivilcim_mesh, konfeti_mesh, m_plastik, yazi3, yer, zipla  # noqa: E402
from sahne import Kamera, alan_isigi, el_titremesi  # noqa: E402
from saturn import puf_mesh  # noqa: E402
from varlik import _ara, _dag, halka  # noqa: E402
from yapi import TAU, Yapi, malzeme, rot, srgb, tas  # noqa: E402

ON = -math.pi / 2


# ---------------------------------------------------------------- ortak
def gunduz(gok="#8FD4F7", k=1.0):
    oda_havasi("#EAF6FF", .68, "#FFFFFF", .001, .1)
    gok_perde(gok, .95)
    gunes((-.5, .8, -.8), 2.5 * k, "#FFF2D8", .05)
    alan_isigi((-1.5, -2.9, 2.3), (0, 0, .8), 44 * k, 1.0, "#FFF4E2")


def tepeler(renk="#8FBF7A", y=14):
    a, m = Yapi(), malzeme("uzak_tepe" + renk, srgb(renk), .95, leke=.12)
    for x, r, h in ((-6, 5, 2.0), (0, 5.5, 1.35), (6.5, 5, 2.3)):
        a.kure((r, 1.6, h), m, c=(x, y, -.1), nu=14, nv=40)
    return a.nesne("tepeler", 60)


def sahil(su_="#5CC8DA", kiyi=1.7):
    """Önü kum, arkası sığ göl."""
    y = Yapi()
    y.kutu((-9, -5, -.4), (9, kiyi, 0), malzeme("kum_", srgb("#DDC493"), .95, leke=.18, leke_olcek=2.5, kabart=(8, .3)), .02)
    y.nesne("kumsal", 0)
    w = su(-.05, su_)
    tepeler()
    bulutlar([(-2.6, 13, 5.2, .9), (2.6, 13, 6.0, 1.1)])
    kamis([(-1.45, 1.5, 0), (1.5, 1.45, 0), (-1.9, 2.3, -.05), (2.0, 2.4, -.05)])
    return w


def gor(o, a):
    for x in [o, *o.children_recursive]:
        x.hide_render = not bool(a)


def konus(t, f=8):
    return .12 + .5 * abs(math.sin(f * t))


def tuy_mesh(renk="#FF8DB0"):
    y = Yapi()
    y.kure((.055, .008, .020), m_plastik("dusen_tuy" + renk, renk, .7, isima=.12), nu=7, nv=12)
    y.boru(np.array([[-.075, 0, 0], [.05, 0, 0]]), .0035, m_plastik("tuy_sapi", "#FFF3F6", .6), n=5)
    return y.mesh("tuy", 60)


# ---------------------------------------------------------------- 1. cümle
def c_kanca(sure):
    """Pembe anne yuvadaki kıpırdayan yumurtaya bakıyor."""
    gunduz()
    w = sahil()
    a = Flamingo((-.36, .30, 0), ON + .78, 1.0)
    yv = yuva(.32, .24)
    yv.location = (.27, .02, 0)
    e = yumurta(.135)
    S = Suru([(-1.7, 4.5, .3, .8), (1.5, 5.0, 2.9, .8), (.5, 6.0, .2, .8)], 2)
    c = Kamera(35)

    def kare(t):
        w.ayarla(t)
        S.ayarla(t)
        h = math.sin(TAU * 5 * t) * (.35 + .65 * gecis(t, .4, .9))
        a.ayarla(t, kafa=(.42 + .02 * math.sin(5 * t), 0, 1.20), bas=(-.30, .34 + .06 * math.sin(6 * t), .10 * math.sin(3 * t)), tek=0, agiz=.10 + .25 * gecis(t, .5, .8), acik=1.15 * kirp(t, .5), gul=.9, kas=.4 + .5 * gecis(t, .5, .8))
        e.location, e.rotation_euler = (.27 + .012 * h, .02, .33 + .012 * abs(h)), (.05 * h, .13 * h, 0)
        p = yumusat(t / sure)
        c.bak(np.array([.08 - .08 * p, -3.0 + .20 * p, 1.12]) + el_titremesi(t, .006), (.0, 0, .72))
    return kare


def c_yumurta(sure):
    """Yumurtanın tepesi fırlıyor: içinden gri yavru çıkıyor, anne şokta."""
    gunduz()
    w = sahil()
    a = Flamingo((-.62, .42, 0), ON + .85, 1.0)
    yv = yuva(.36, .24)
    yv.location = (.12, -.20, 0)
    alt = yumurta(.17, "alt")
    alt.location = (.12, -.20, .30)
    ust = yumurta(.17, "ust")
    v = Yavru((.12, -.20, .16), -.10, .84)
    K = Patlama([kivilcim_mesh(.011, "#FFF3C0", 1.4)] + puf_mesh(("#FFFDF6",), .012), 46, (.12, -.24, .46), (.7, 1.7), (0, -.2, 1), 1.0, 2.2, 1.8, sure=.7)
    c = Kamera(35)

    def kare(t):
        w.ayarla(t)
        z = zipla(t - .03, .34) if t > .03 else 0
        v.kok.location.z = .02 + .27 * min(1.15, z)
        v.ayarla(t, kanat=.9 * gecis(t, .10, .25), cirp=.6 * (t > .2), acik=1.25 * kirp(t, .9), agiz=.75 * gecis(t, .12, .22), gul=1.0, kas=.8, don=.25 * math.sin(8 * t))
        ust.location, ust.rotation_euler = tuple(yer(v.ic, (0, -.01, .575 + .30 * math.exp(-7 * max(0, t - .05)) * (t > .05)))), (0, .16 + .10 * math.sin(9 * t), .3)
        s = gecis(t, .12, .26)
        a.ayarla(t, kafa=(.50, 0, 1.22 + .10 * s), bas=(.10, .55 - .25 * s, .10 * math.sin(20 * t) * s * math.exp(-2.5 * t)), agiz=1.0 * s, acik=1.0 + .45 * s, kas=1.0 * s, gul=.0, kanat=.75 * s, cirp=.5 * s)
        K.ayarla(t - .04)
        p = yumusat(t / sure)
        c.bak(np.array([.05, -2.75 + .22 * p, 1.05]) + el_titremesi(t, .008), (-.06, 0, .82))
    return kare


# ---------------------------------------------------------------- 2. cümle
def c_yavru(sure):
    """Gri yavrular tabur hâlinde badi badi yürüyor, arkada pembe bir büyük."""
    gunduz()
    w = sahil(kiyi=2.6)
    a = Flamingo((.05, 1.9, 0), ON, .86)
    V = [(Yavru((x, y_, 0), 0, b), x, y_, i) for i, (x, y_, b) in enumerate(((0, -.10, .95), (-.36, .32, .88), (.36, .32, .88), (-.68, .80, .84), (.68, .80, .84)))]
    c = Kamera(35)

    def kare(t):
        w.ayarla(t)
        F = 13 * t
        a.kok.location.y = 1.9 - .28 * t
        a.ayarla(t, kafa=(.32, 0, 1.50 + .02 * math.sin(F)), bas=(.25 * math.sin(2.5 * t), .10, 0), adim=.5 * F, gul=.9, agiz=.15)
        for v, x, y_, i in V:
            f = F + .6 * i
            v.kok.location = (x, y_ - .26 * t, 0)
            v.ayarla(t, adim=f, z=.02 * abs(math.sin(f)), egik=.13 * math.sin(f), kanat=.25, cirp=.25, acik=1.1 * kirp(t, .37 * i), agiz=.35 * max(0, math.sin(9 * t + 2 * i)), gul=1.0, don=.10 * math.sin(2 * t + i))
        p = yumusat(t / sure)
        c.bak(np.array([.14 - .28 * p, -2.62 + .06 * p, 1.02]) + el_titremesi(t, .007), (0, 0, .50))
    return kare


def kart(renk, metin, yazi="#2B2230"):
    """Renk kartı: üstü renk örneği, altında adı. Ortası orijinde, yüzü -Y."""
    k, y = kok("kart"), Yapi()
    y.kutu((-.20, -.012, -.26), (.20, .012, .26), m_plastik("kart_ak", "#FFFFFF", .5, isima=.14), .012)
    y.kutu((-.175, -.020, -.10), (.175, .0, .235), m_plastik("kart" + renk, renk, .6, isima=.08), .006)
    y.nesne("kart", 40).parent = k
    o = yazi3(metin, .105, m_plastik("kart_yazi", yazi, .5), .012, .002)
    o.parent, o.location = k, (0, -.020, -.180)
    return k


def c_gri(sure):
    """Yavru, GRİ ve BEYAZ kartlarının arasında: ikisi de onun rengi."""
    oda_havasi("#F2F6FF", .66, "#FFFFFF", .001, .1)
    isinli_fon("#5AB6E8", "#70C6F2", (0, 3.0, .8))
    y = Yapi()
    y.donel([(0, .62, .62), (.10, .62, .62), (.12, .58, .58), (.12, .001, .001)], m_plastik("sahne_ak", "#FFFFFF", .4, isima=.08), n=60)
    halka(y, .62, .62, .06, .016, m_plastik("sahne_serit", "#FF7FA8", .4, isima=.15), n=60, m=8)
    y.nesne("sahne", 40)
    alan_isigi((-1.5, -2.9, 2.6), (0, 0, .8), 92, 1.1, "#FFFFFF")
    alan_isigi((2.0, -1.8, 1.4), (0, 0, .8), 32, .9, "#FFE0C8")
    v = Yavru((0, 0, .12), 0, 1.12)
    A = [(kart("#A9AEBB", "GRİ"), -.45, .04), (kart("#F4F4F6", "BEYAZ"), .45, .50)]
    K = Patlama(konfeti_mesh(("#C9CCD6", "#FFFFFF", "#9AA0B0", "#FFD6E2")), 54, (0, -.1, .95), (1.0, 2.2), (0, -.3, 1), 1.1, 2.2, 1.6, sure=1.1)
    c = Kamera(35)

    def kare(t):
        for o, x, t0 in A:
            z = zipla(t - t0, .34) if t > t0 else 0
            o.location, o.scale, o.rotation_euler = (x, .06, .92 + .02 * math.sin(4 * t + x)), (max(1e-4, z),) * 3, (0, -.10 * np.sign(x) + .03 * math.sin(5 * t), .22 * np.sign(x))
        b = -.45 * gecis(t, .04, .12) + .95 * gecis(t, .48, .58) - .50 * gecis(t, .86, .96)
        j = abs(math.sin(9 * (t - .9))) * (t > .9)
        v.ayarla(t, don=b, bak=(1.2 * b, .1), acik=1.2 * kirp(t, .3), kas=.7, gul=1.0, agiz=.3 + .4 * j, kanat=.30 + .6 * j, cirp=.6 * (t > .9), z=.06 * j)
        K.ayarla(t - .88)
        p = yumusat(t / sure)
        c.bak(np.array([.05 - .10 * p, -2.50 + .20 * p, .90]) + el_titremesi(t, .006), (0, 0, .62))
    return kare


# ---------------------------------------------------------------- 3. cümle
def c_soru(sure):
    """Pembe flamingo poz veriyor, çevresinde soru işaretleri."""
    oda_havasi("#FFF0F4", .64, "#FFFFFF", .001, .1)
    isinli_fon("#2FB6B0", "#45C6C0", (0, 3.0, 1.1))
    y = Yapi()
    y.donel([(0, .55, .55), (.10, .55, .55), (.12, .51, .51), (.12, .001, .001)], m_plastik("sahne_ak", "#FFFFFF", .4, isima=.08), n=60)
    y.nesne("sahne", 40)
    alan_isigi((-1.5, -2.9, 2.6), (0, 0, 1.1), 96, 1.1, "#FFFFFF")
    alan_isigi((2.0, -1.8, 1.6), (0, 0, 1.1), 34, .9, "#FFD0DC")
    a = Flamingo((-.06, 0, .12), ON + .35, 1.0)
    Q = []
    for i, (x, z, b) in enumerate(((-.56, 1.25, .34), (.58, 1.42, .40), (.54, .80, .28))):
        o = yazi3("?", b, m_plastik("soru_sari", "#FFD21E", .3, isima=.3), .06, .006, kenar=m_plastik("soru_kenar", "#FFFFFF", .4, isima=.2))
        Q.append((o, x, z, .02 + .10 * i))
    c = Kamera(35)

    def kare(t):
        g = .5 + .5 * math.sin(6 * t)
        a.ayarla(t, kafa=(.33, .04 * math.sin(3 * t), 1.47), bas=(.25 * math.sin(3 * t), .05, .16 * math.sin(4 * t)), tek=1, kanat=.45 + .20 * g, acik=1.15 * kirp(t, .4), gul=.6, kas=.9, agiz=.25)
        for o, x, z, t0 in Q:
            q = zipla(t - t0, .3) if t > t0 else 0
            o.location, o.scale, o.rotation_euler = (x, -.15, z + .03 * math.sin(6 * t + 3 * x)), (max(1e-4, q),) * 3, (0, .18 * math.sin(5 * t + 4 * x), .25 * math.sin(3 * t))
        p = yumusat(t / sure)
        c.bak(np.array([.05 - .1 * p, -2.95 + .22 * p, 1.20]) + el_titremesi(t, .006), (0, 0, 1.02))
    return kare


def su_alti(z=.62, on=-.6):
    """Önden kesilmiş sığ göl: su çizgisi z'de; altı turkuaz, üstü gök."""
    gunduz()
    y = Yapi()
    y.kutu((-6, 1.7, -1.2), (6, 1.8, z - .01), m_saf("#2FA9BE", 1.0), .001)
    _yalniz_kamera(y.nesne("su_fonu", 0))
    y = Yapi()
    y.kutu((-6, on - 2.5, -.3), (6, 1.8, 0), malzeme("dip_kum", srgb("#C9B07E"), .95, leke=.22, leke_olcek=3, kabart=(7, .5)), .01)
    y.nesne("dip", 0)
    w = su(z, "#7FDCE6", .010, 8, on, 14)
    w.o.visible_shadow = False
    alan_isigi((-.9, -2.7, .30), (.1, 0, .35), 46, .9, "#E8FFFF")
    tepeler()
    a = m_plastik("su_cizgi", "#E9FFFF", .3, isima=.5)
    from varlik import Kumas
    k = Kumas("cizgi", lambda u, v, t: np.stack([8 * (2 * u - 1), on - .004 + 0 * u, z - .010 + .022 * v + .010 * np.sin(14 * 8 * u + 2.6 * t)], -1), 160, 2, a)
    return w, k


def c_yemek(sure):
    """Flamingo başını ters çevirip suya sokmuş; gagasına alg ve karides doluyor."""
    w, k = su_alti(.66)
    a = Flamingo((-.44, .18, 0), -.42, 1.0)
    q = np.random.default_rng(3)
    M = [alg(.045, 1), karides_mesh(.26), alg(.038, 4), karides_mesh(.22, "#FF6F61", "#D9482F")]
    T = [(nes("yem", M[i % 4]), q.uniform(-.40, .75) + (.30 if i % 2 else -.05), q.uniform(-.05, .35), q.uniform(.08, .55), q.uniform(0, TAU)) for i in range(20)]
    B = Ucusan([kabarcik_mesh(.014)], 16, (.18, -.15, .20), (.12, .08, .40), (.6, 1.4), 1.1, 3)
    c = Kamera(35)

    def kare(t):
        w.ayarla(t)
        k.ayarla(t)
        x = .06 * math.sin(7 * t)
        a.ayarla(t, kafa=(.60 + x, -.02, .38), bas=(1.05, 2.30 + .10 * math.sin(14 * t), 0), agiz=.30 + .30 * abs(math.sin(15 * t)), acik=1.1, gul=.9, lokma=(t * 1.5) % 1.0, bukuk=1.0)
        g = a.nokta((.14, 0, -.03))
        for i, (o, X, Y, Z, f) in enumerate(T):
            s = (t * .9 + f / TAU) % 1.0                         # gagaya doğru çekiliyor
            p = np.array([X, Y, Z]) * (1 - s ** 3) + np.array([g[0], g[1] - .02, g[2]]) * s ** 3
            o.location, o.rotation_euler = tuple(p + [.02 * math.sin(3 * t + f), 0, .02 * math.sin(4 * t + f)]), (.5 * math.sin(2 * t + f), .8 * t + f, f)
            o.scale = (1.0 - .85 * gecis(s, .85, 1.0),) * 3
        B.ayarla(t)
        p = yumusat(t / sure)
        c.bak(np.array([.04, -2.45 + .22 * p, .60]) + el_titremesi(t, .006), (.02, 0, .56))
    return kare


def firca(renk="#FF4F86", L=.34):
    """Boya fırçası: sapın ortası orijinde, ucu +Z."""
    y = Yapi()
    y.boru(np.array([[0, 0, -.5 * L], [0, 0, .20 * L]]), [.012, .015], m_plastik("firca_sap", "#F2B84A", .5), n=10)
    y.donel([(.18 * L, .022, .018), (.30 * L, .026, .020)], m_plastik("firca_metal", "#D9DEE6", .25), n=16, kapak=True)
    y.donel([(.30 * L, .026, .020), (.42 * L, .034, .024), (.54 * L, .020, .014), (.60 * L, .002, .002)], m_plastik("firca_uc" + renk, renk, .4, isima=.2), n=16)
    return y.nesne("firca", 40)


def boya_kovasi(r=.12, renk="#FF4F86"):
    k, y = kok("boya"), Yapi()
    y.donel([(0, .001, .001), (0, .84 * r, .84 * r), (1.5 * r, r, r), (1.54 * r, 1.05 * r, 1.05 * r), (1.5 * r, .95 * r, .95 * r), (1.25 * r, .92 * r, .92 * r)], m_plastik("kova_metal", "#E3E8EE", .28, isima=.05), n=36)
    p = m_plastik("boya" + renk, renk, .18, isima=.22)
    y.donel([(1.38 * r, .945 * r, .945 * r), (1.39 * r, .001, .001)], p, n=36)
    for a, l in ((-1.9, .7), (-1.45, 1.05), (-1.1, .5)):          # dışından akan boya
        y.boru(np.array([[1.02 * r * math.cos(a), 1.02 * r * math.sin(a), 1.52 * r], [1.03 * r * math.cos(a), 1.03 * r * math.sin(a), (1.52 - .5 * l) * r], [1.0 * r * math.cos(a), 1.0 * r * math.sin(a), (1.52 - l) * r]]), [.12 * r, .13 * r, .16 * r], p, n=8)
    y.nesne("kova", 40).parent = k
    return k


def c_karides(sure):
    """Suyun altında yüzlü karidesler ellerinde pembe boya fırçasıyla dans ediyor."""
    oda_havasi("#BFF0F4", .70, "#7FD8E0", .006, .3)
    isinli_fon("#25A6BA", "#33B6C8", (0, 2.6, 1.9))
    y = Yapi()
    y.kutu((-6, -4, -.3), (6, 2.6, 0), malzeme("dip_kum", srgb("#C9B07E"), .95, leke=.22, leke_olcek=3, kabart=(7, .5)), .01)
    y.nesne("dip", 0)
    alan_isigi((-1.5, -2.9, 2.8), (0, 0, .8), 92, 1.1, "#F4FFFF")
    alan_isigi((2.0, -1.8, 1.4), (0, 0, .8), 32, .9, "#FFD6C8")
    q = np.random.default_rng(6)
    for i in range(9):
        r = q.uniform(.07, .15)
        nes("alg", alg(r, i), ((-1) ** i * q.uniform(.35, .85), q.uniform(-.1, 1.0), .8 * r))
    K = [(Karides(1.18), 0, -.10, .84), (Karides(.92, "#FF7F8E", "#E0405A"), -.45, .22, 1.02), (Karides(.92, "#FFA04A", "#E8701E"), .45, .22, 1.02)]
    F = [firca("#FF4F86", .40 * b) for b in (1.15, .95, .95)]
    kv = boya_kovasi(.15)
    kv.location = (-.02, -.42, 0)
    B = Ucusan([kabarcik_mesh(.018)], 26, (0, .1, .0), (.9, .5, 1.9), (.6, 1.5), .5, 4)
    D = Patlama([kivilcim_mesh(.012, "#FF5C94", .9)], 40, (0, .55, .9), (.8, 1.7), (0, .1, 1), 1.2, .8, 2.4, sure=.8)
    c = Kamera(35)

    def kare(t):
        for i, ((k, x, y_, z), f) in enumerate(zip(K, F)):
            w = math.sin(TAU * 2.2 * t + (0, math.pi, math.pi)[i])
            k.kok.location = (x + .03 * w, y_, z + .05 * abs(w))
            k.kok.rotation_euler = (0, .12 * w, 0)
            k.ayarla(t, sag=(.21, -.08, .20 + .05 * w), sol=(-.21, -.08, .14 - .05 * w), ps="yumruk", acik=1.1 * kirp(t, .4 * i), agiz=.4 + .3 * abs(w))
            bpy.context.view_layer.update()
            f.location, f.rotation_euler = tuple(yer(k.ic, (.215 * k.b_, -.10 * k.b_, (.22 + .05 * w) * k.b_))), (0, .35 + .35 * w, 0)
        B.ayarla(t)
        D.ayarla(t - .22)
        p = yumusat(t / sure)
        c.bak(np.array([.05 - .1 * p, -2.62 + .24 * p, .98]) + el_titremesi(t, .006), (0, 0, .80))
    return kare


def c_boya(sure):
    """Soluk flamingo karidesi yutuyor; lokma boynundan iniyor ve bütün tüyleri pembeleşiyor."""
    oda_havasi("#F6F4FF", .64, "#FFFFFF", .001, .1)
    isinli_fon("#4C7FD0", "#5C8FE0", (0, 3.0, 1.1))
    y = Yapi()
    y.donel([(0, .60, .60), (.10, .60, .60), (.12, .56, .56), (.12, .001, .001)], m_plastik("sahne_ak", "#FFFFFF", .4, isima=.08), n=60)
    y.nesne("sahne", 40)
    alan_isigi((-1.5, -2.9, 2.6), (0, 0, 1.1), 96, 1.1, "#FFFFFF")
    alan_isigi((2.0, -1.8, 1.6), (0, 0, 1.1), 34, .9, "#FFD0DC")
    a = Flamingo((-.10, 0, .12), -.62, 1.0, .05)
    kr = nes("kr", karides_mesh(.42))
    K = Patlama(konfeti_mesh(("#FF4F86", "#FF9ABB", "#FFFFFF", "#FF2E6E"), .024), 84, (-.05, -.1, 1.05), (1.2, 2.6), (0, -.3, .8), 1.2, 2.0, 1.6, sure=1.1)
    H = Ucusan([kalp3(.07, r).data for r in ("#FF2E6E", "#FFB0C8")], 14, (0, -.1, 1.0), (.75, .15, .9), (.7, 1.4), .6, 6, .4)
    h = hale(1.05, "#FF7FA8", .75, 1.6)
    h.location = (-.05, .45, 1.05)
    c = Kamera(35)
    YUT = .14

    def kare(t):
        q = gecis(t, YUT, YUT + .06)
        l = np.clip((t - YUT - .03) / .50, 0, 1.01)
        k = .05 + 1.15 * gecis(t, .64, .98)
        a.renkle(k)
        s = gecis(t, .64, .80)
        a.ayarla(t, kafa=(.32, 0, 1.46 + .06 * gecis(t, .02, .12) - .05 * s), bas=(-.10 - .12 * s, -.45 * gecis(t, 0, .10) * (1 - gecis(t, .30, .45)), .12 * math.sin(9 * t) * s), agiz=.85 * (1 - q) + .55 * s, acik=(1.25 if t < .20 else .06 if t < .56 else 1.35), gul=.9, kas=.8, lokma=l if .0 < l < 1 else None, kanat=.95 * s, cirp=.6 * s, z=.05 * abs(math.sin(8 * (t - .7))) * (t > .7))
        g = a.nokta((.15, 0, .01))
        u = np.clip(t / YUT, 0, 1)
        kr.location = tuple(np.array([.62, -.35, 1.86]) * (1 - u) + g * u + [0, 0, .06 * math.sin(math.pi * u)])
        kr.rotation_euler, kr.scale = (0, 6 * t, 0), (max(1e-4, 1 - q),) * 3
        K.ayarla(t - .68)
        H.ayarla(t, s)
        h.scale = (max(1e-4, s * (1 + .06 * math.sin(12 * t))),) * 3
        p = yumusat(t / sure)
        c.bak(np.array([.05 - .1 * p, -3.05 + .20 * p, 1.22]) + el_titremesi(t, .006), (.02, 0, 1.09))
    return kare


# ---------------------------------------------------------------- 4. cümle
def tas_kase(n, r=.115, tohum=0):
    """İçinde n karides olan kâse; tabanı z=0."""
    k, y = kok("kase"), Yapi()
    y.donel([(0, .5 * r, .5 * r), (.02, .55 * r, .55 * r), (.55 * r, .95 * r, .95 * r), (.75 * r, r, r), (.75 * r, .92 * r, .92 * r), (.35 * r, .7 * r, .7 * r), (.30 * r, .001, .001)], m_plastik("kase_mavi", "#2E7FC4", .3, isima=.06), n=36)
    halka(y, .99 * r, .99 * r, .74 * r, .010, m_plastik("kase_serit", "#FFFFFF", .4, isima=.1), n=36, m=7)
    y.nesne("kase", 50).parent = k
    q, m = np.random.default_rng(tohum), karides_mesh(.27)
    for i in range(n):
        a, b = q.uniform(0, TAU), r * .62 * math.sqrt(q.random())
        o = nes("kar", m, (b * math.cos(a), b * math.sin(a), (.55 + .035 * i / max(1, n / 12)) * r + .02))
        o.rotation_euler, o.parent = (q.uniform(-1.2, 1.2), q.uniform(0, TAU), q.uniform(0, TAU)), k
    return k


def c_yedikce(sure):
    """Dört flamingo: kâsesinde karides arttıkça rengi beyazdan canlı pembeye dönüyor."""
    gunduz("#9ADBF5")
    w = sahil(kiyi=2.2)
    F = []
    for i, (x, k, n) in enumerate(((-.55, 0, 0), (-.20, .45, 4), (.15, .90, 11), (.49, 1.35, 26))):
        f = Flamingo((x, .10, 0), ON + .42, .66, k)
        b = tas_kase(n, .125, i)
        b.location = (x + .02, -.36, 0)
        F.append((f, b, .02 + .26 * i, i))
    c = Kamera(35)

    def kare(t):
        w.ayarla(t)
        for f, b, t0, i in F:
            z = zipla(t - t0, .34) if t > t0 else 0
            f.kok.scale, b.scale = (max(1e-4, .66 * z),) * 3, (max(1e-4, z),) * 3
            j = abs(math.sin(8 * t + i))
            f.ayarla(t, kafa=(.31, 0, 1.46 + .03 * math.sin(5 * t + i)), bas=(.12 * math.sin(3 * t + 2 * i), .10, .10 * math.sin(4 * t + i)), acik=(.80, 1.0, 1.1, 1.25)[i] * kirp(t, .3 * i), gul=(-.6, .3, .8, 1.0)[i], kas=(-.3, .2, .6, .9)[i], kizgin=(-.8, 0, 0, 0)[i], agiz=(0, .1, .25, .5)[i] * j, kanat=.75 * (i == 3) * gecis(t, t0 + .1, t0 + .3), cirp=.5 * (i == 3))
        p = yumusat(t / sure)
        c.bak(np.array([-.08 + .14 * p, -2.95 + .12 * p, .95]) + el_titremesi(t, .006), (0, 0, .66))
    return kare


def c_sofra(sure):
    """Lokantada peçeteli flamingo: kapak açılınca karides tabağına dalıyor, dalarken pembeleşiyor."""
    oda_havasi("#FFE9D2", .60, "#FFFFFF", .001, .1)
    y = Yapi()
    d, d2 = malzeme("lokanta_duvar", srgb("#F2A65A"), .9, leke=.06), m_plastik("lokanta_alt", "#8E3B2E", .6)
    y.kutu((-3, 1.4, -.2), (3, 1.5, 4), d, .01)
    y.kutu((-3, 1.34, -.2), (3, 1.5, .85), d2, .01)
    y.kutu((-3, 1.31, .85), (3, 1.5, .92), m_plastik("lokanta_cita", "#FFE2B0", .5), .01)
    y.nesne("duvar", 0)
    y = Yapi()
    for x in (-.78, .78):                                        # sarkan lambalar
        y.boru(np.array([[x, .7, 3.2], [x, .7, 2.02]]), .008, m_plastik("lamba_ip", "#3A2A22", .5), n=6)
        y.donel([(1.84, .15, .15), (1.98, .05, .05), (2.03, .03, .03)], m_plastik("lamba_sapka", "#2FA36B", .4, isima=.06), n=26, M=tas(x, .7, 0))
        y.kure(.050, malzeme("lamba_cam", srgb("#FFE9B0"), .4, isima=2.2), c=(x, .7, 1.86), nu=9, nv=14)
    y.nesne("lambalar", 40)
    TZ = .60
    y, k, b = Yapi(), m_plastik("ortu_kirmizi", "#D8232F", .8, isima=.05), m_plastik("ortu_beyaz", "#FFF8EE", .8, isima=.08)
    n = 14
    for i in range(n):                                           # kareli örtü
        for j in range(7):
            a, c_ = -.84 + 1.68 * i / n, -.62 + .72 * j / 7
            y.kutu((a, c_, TZ - .012), (a + 1.68 / n, c_ + .72 / 7, TZ), (k, b)[(i + j) % 2], .0)
        for j in range(3):
            a = -.84 + 1.68 * i / n
            y.kutu((a, -.632, TZ - .12 * (j + 1)), (a + 1.68 / n, -.62, TZ - .12 * j), (k, b)[(i + j + 1) % 2], .0)
    y.nesne("ortu", 0)
    y = Yapi()
    y.donel([(TZ, .001, .001), (TZ + .004, .20, .20), (TZ + .020, .30, .30), (TZ + .026, .30, .30), (TZ + .012, .20, .20), (TZ + .010, .001, .001)], m_plastik("tabak", "#FFFFFF", .15, isima=.08), n=50, M=tas(0, -.30, 0))
    y.nesne("tabak", 50)
    q, m = np.random.default_rng(1), karides_mesh(.40)
    R = []
    for i in range(24):
        a, r = q.uniform(0, TAU), .17 * math.sqrt(q.random())
        o = nes("kar", m, (r * math.cos(a), -.30 + r * math.sin(a), TZ + .035 + .10 * (1 - r / .17) * q.random()))
        o.rotation_euler = (q.uniform(-1.2, 1.2), q.uniform(0, TAU), q.uniform(0, TAU))
        R.append(o)
    for i in range(5):
        a = TAU * i / 5
        nes("alg", alg(.040, i), (.20 * math.cos(a), -.30 + .20 * math.sin(a), TZ + .035))
    y, g = Yapi(), malzeme("gumus", srgb("#E9EEF4"), .16, metal=.55, isima=.10)
    a = np.linspace(0, math.pi / 2, 14)
    y.donel([(-.01, .285, .285), (0, .285, .285)] + [(.24 * math.sin(v), max(.001, .27 * math.cos(v)), max(.001, .27 * math.cos(v))) for v in a], g, n=50)
    y.kure(.030, g, c=(0, 0, .265), nu=9, nv=14)
    kp = y.nesne("kapak", 60)
    f = Flamingo((0, .42, .0), ON, 1.0, .35)
    y = Yapi()
    y.ucgen([(-.15, 0, 0), (.15, 0, 0), (0, -.01, -.26)], [[0, 1, 2]], m_plastik("pecete", "#FFFFFF", .8, isima=.12))
    y.kure((.03, .02, .02), m_plastik("pecete", "#FFFFFF", .8, isima=.12), c=(0, 0, 0), nu=7, nv=10)
    pc = y.nesne("pecete", 0)
    pc.location, pc.rotation_euler = (0, -.035, 1.07), (.10, 0, 0)
    B = Ucusan(puf_mesh(("#FFFFFF", "#FFF3E6"), .022), 12, (0, -.30, TZ + .10), (.14, .10, .45), (.6, 1.3), .8, 4)
    K = [Patlama([kalp3(.065, r).data for r in ("#FF2E6E", "#FFB0C8", "#FFFFFF")], 18, (.36 * s_, .25, 1.05), (.7, 1.6), (.25 * s_, .1, 1), .8, 1.2, 1.6, tohum=3 + s_, sure=1.1) for s_ in (1, -1)]
    alan_isigi((-1.5, -2.9, 2.6), (0, 0, 1.0), 86, 1.1, "#FFF4E0")
    alan_isigi((2.0, -1.8, 1.6), (0, 0, 1.0), 32, .9, "#FFC89A")
    c = Kamera(35)
    AC = .70

    def kare(t):
        u = max(0, t - AC)
        kp.location, kp.rotation_euler = (.9 * u, -.30, TZ + .026 + 4.6 * u - 1.5 * u * u), (0, 2.0 * u, 0)
        gor(kp, t < AC + .6)
        D = [gecis(t, AC + .20 + .34 * i, AC + .28 + .34 * i) * (1 - gecis(t, AC + .37 + .34 * i, AC + .46 + .34 * i)) for i in range(3)]
        d_ = max(D)
        f.renkle(.35 + .90 * gecis(t, 1.05, 1.80))
        s = gecis(t, AC, AC + .10)
        b_ = gecis(t, 1.72, 1.84)
        f.ayarla(t, kafa=(.30 + .42 * d_, 0, 1.46 - .56 * d_ + .02 * math.sin(6 * t)), bas=(.12 * math.sin(5 * t) * (1 - d_), .20 + .75 * d_ - .25 * b_, .10 * math.sin(7 * t) * (1 - s)), agiz=.25 + .5 * s * (1 - d_) + .25 * abs(math.sin(24 * t)) * d_, acik=(1.0 + .35 * s) * (1 - .9 * b_) if d_ < .5 else .5, gul=1.0, kas=.5 + .4 * s, lokma=((t - AC - .40) % .34) / .34 if AC + .40 < t < 1.75 else None)
        for i, o in enumerate(R):
            o.scale = (1.0 if t < AC + .30 + 1.0 * i / 24 or i % 3 == 0 else 1e-4,) * 3
        B.ayarla(t, gecis(t, AC, AC + .1))
        for x in K:
            x.ayarla(t - 1.72)
        p = yumusat(t / sure)
        c.bak(np.array([.08 - .16 * p, -2.62 + .22 * p, 1.32]) + el_titremesi(t, .006), (0, 0, 1.06))
    return kare


# ---------------------------------------------------------------- 5. cümle
def cit(y, x0, x1, yy, renk="#FFFFFF", h=.52):
    m = m_plastik("cit" + renk, renk, .5, isima=.08)
    for z in (.16, .40):
        y.kutu((x0, yy - .012, z - .025), (x1, yy + .012, z + .025), m, .006)
    for x in np.arange(x0 + .06, x1, .15):
        y.kutu((x - .040, yy - .030, .02), (x + .040, yy - .006, h), m, .006)
        y.ucgen([(x - .040, yy - .030, h), (x + .040, yy - .030, h), (x, yy - .030, h + .055), (x - .040, yy - .006, h), (x + .040, yy - .006, h), (x, yy - .006, h + .055)], [[0, 1, 2], [3, 5, 4], [0, 2, 5], [0, 5, 3], [1, 4, 5], [1, 5, 2]], m)


def balon(renk, r=.13):
    k, y = kok("balon"), Yapi()
    y.kure((r, r, 1.16 * r), m_plastik("balon" + renk, renk, .16, isima=.16), nu=18, nv=28)
    y.donel([(-1.30 * r, .16 * r, .16 * r), (-1.14 * r, .05 * r, .05 * r)], m_plastik("balon" + renk, renk, .16, isima=.16), n=12)
    y.boru(np.array([[0, 0, -1.28 * r], [.03, 0, -2.6 * r], [0, 0, -4.4 * r]]), .004, m_plastik("balon_ip", "#FFFFFF", .6, isima=.2), n=5)
    y.nesne("balon", 60).parent = k
    return k


def c_zoo(sure):
    """Hayvanat bahçesinin kapısı: iki flamingo çitin arkasından kanat sallıyor."""
    gunduz()
    y = Yapi()
    y.kutu((-9, -5, -.1), (9, 18, 0), malzeme("zoo_cimen", srgb("#83C04E"), .95, leke=.2, leke_olcek=2), .01)
    y.kutu((-.42, -5, -.02), (.42, 1.2, .006), malzeme("zoo_yol", srgb("#E8D3A6"), .95, leke=.12), .004)
    y.nesne("zemin", 0)
    y, m = Yapi(), malzeme("zoo_direk", srgb("#C8743A"), .8, leke=.2, leke_olcek=6)
    for s in (1, -1):
        y.kutu((s * .86 - .10, .52, 0), (s * .86 + .10, .72, 1.52), m, .02)
        y.kure(.12, m_plastik("zoo_top", "#FFC93A", .4, isima=.1), c=(s * .86, .62, 1.60), nu=12, nv=20)
    y.nesne("direk", 30)
    y = Yapi()
    b = np.linspace(-.92, .92, 30)
    yk = lambda x: 1.40 + .16 * (1 - (x / .92) ** 2)
    m = m_plastik("zoo_levha", "#1F8A5B", .95, isima=.08)
    y.izgara(np.stack([np.stack([b, 0 * b + .50, yk(b) - .15], -1), np.stack([b, 0 * b + .50, yk(b) + .15], -1)]), m)
    for s in (-.16, .16):
        y.boru(np.stack([b, 0 * b + .495, yk(b) + s], -1), .020, m_plastik("zoo_kenar", "#FFE27A", .4, isima=.15), n=8)
    y.nesne("levha", 0)
    o = yazi3("HOŞ GELDİNİZ", .165, m_plastik("zoo_yazi", "#FFFFFF", .4, isima=.25), .03, .004, en=1.30)
    o.location = (0, .47, 1.545)
    y = Yapi()
    cit(y, -2.6, -.42, .30)
    cit(y, .42, 2.6, .30)
    y.nesne("cit", 0)
    from varlik import agac
    q = np.random.default_rng(4)
    for x, yy in ((-1.9, 4.4), (1.9, 4.8), (.1, 6.4)):
        for s in (0,):
            y = Yapi()
            y.boru(np.array([[x, yy, 0], [x, yy, 1.1]]), [.12, .09], malzeme("agac_govde", srgb("#8A5A34"), .9), n=10)
            for i in range(9):
                d = q.normal(size=3) * [.42, .3, .32]
                y.kure(q.uniform(.40, .56), malzeme("agac_yaprak%d" % (i % 2), srgb(("#5FAF45", "#74C457")[i % 2]), .95, isima=.04), c=(x + d[0], yy + d[1], 1.7 + d[2]), nu=9, nv=14)
            y.nesne("agac", 60)
    F = [Flamingo((-.58, .85, 0), ON + .25, .78, 1.1), Flamingo((.58, .85, 0), ON - .25, .78, 1.0, iris="#3D8A3A")]
    B = [(balon(r), x, z) for r, x, z in (("#FF4D5E", -.98, 2.00), ("#FFC93C", .98, 2.05), ("#3EC6FF", -.80, 2.18), ("#B977FF", .80, 2.24))]
    c = Kamera(35)

    def kare(t):
        for i, f in enumerate(F):
            w_ = math.sin(TAU * 2.0 * t + i * math.pi)
            f.ayarla(t, kafa=(.31, 0, 1.46 + .04 * w_), bas=(.22 * w_, .12, .12 * w_), kanat=.62 + .22 * w_, acik=1.1 * kirp(t, .4 * i), gul=1.0, agiz=.35 + .25 * abs(w_), kas=.5)
        for i, (o, x, z) in enumerate(B):
            o.location, o.rotation_euler = (x + .03 * math.sin(2.4 * t + i), .40, z + .02 * math.sin(3 * t + 2 * i)), (0, .08 * math.sin(2.4 * t + i), 0)
        p = yumusat(t / sure)
        c.bak(np.array([.04, -3.05 + .42 * p, 1.10]) + el_titremesi(t, .006), (0, 0, 1.08))
    return kare


def renk_olcer(h=.95):
    """Camdan dolum çubuğu; .ayarla(k) 0-1 doluluk. Tabanı z=0."""
    from kovan import m_saydam
    k, y = kok("olcer"), Yapi()
    m = m_plastik("olcer_ak", "#FFFFFF", .4, isima=.12)
    y.donel([(0, .13, .13), (.05, .13, .13), (.07, .085, .085), (.07, .001, .001)], m, n=30)
    y.donel([(h + .07, .001, .001), (h + .07, .085, .085), (h + .11, .085, .085), (h + .13, .04, .04), (h + .13, .001, .001)], m, n=30)
    for i in range(6):
        z = .10 + (h - .06) * i / 5
        y.kutu((.072, -.075, z - .006), (.12 if i % 5 else .14, -.055, z + .006), m_plastik("olcer_cizgi", "#2B2230", .5), .001)
    y.nesne("govde", 40).parent = k
    y = Yapi()
    y.donel([(.07, .070, .070), (h + .07, .070, .070)], m_saydam("olcer_cam", "#FFFFFF", .10, .55), n=30)
    y.nesne("cam", 60).parent = k
    y = Yapi()
    y.donel([(0, .062, .062), (1.0, .062, .062), (1.0, .001, .001)], m_plastik("olcer_pembe", "#FF3F80", .3, isima=.35), n=28)
    o = y.nesne("dolum", 40)
    o.parent, o.location = k, (0, 0, .072)

    def ayarla(d):
        o.scale = (1, 1, max(.02, d * (h - .01)))
    return k, ayarla


def c_solma(sure):
    """Flamingonun rengi çubukla birlikte iniyor; pembesi kaçınca paniğe kapılıyor."""
    oda_havasi("#FFF4EC", .64, "#FFFFFF", .001, .1)
    isinli_fon("#8A5FC4", "#9A70D4", (0, 3.0, 1.1))
    y = Yapi()
    y.kutu((-4, -4, -.1), (4, 3, 0), m_plastik("solma_zemin", "#6E46A8", .7), .01)
    y.nesne("zemin", 0)
    alan_isigi((-1.5, -2.9, 2.6), (0, 0, 1.0), 92, 1.1, "#FFFFFF")
    alan_isigi((2.0, -1.8, 1.6), (0, 0, 1.0), 32, .9, "#FFD0DC")
    a = Flamingo((-.24, 0, 0), ON + .42, 1.0, 1.1)
    k, doldur = renk_olcer(1.10)
    k.location = (.56, -.05, 0)
    T = Ucusan([tuy_mesh("#FF8DB0"), tuy_mesh("#FFD0DE")], 18, (-.2, -.15, .10), (.50, .25, 1.20), (.7, 1.3), .55, 5, 1.2, True, -1)
    c = Kamera(35)

    def kare(t):
        q = yumusat(np.clip((t - .08) / .52, 0, 1))
        a.renkle(1.10 - 1.05 * q)
        doldur(.98 - .90 * q)
        s = gecis(t, .50, .62)
        a.ayarla(t, kafa=(.32, 0, 1.44 + .05 * s), bas=(.42 * (1 - s) + .30 * math.sin(26 * t) * s, .35 * (1 - s) + .02, 0), agiz=.20 + .75 * s, acik=1.10 + .35 * s, gul=.2 - .8 * s, kas=1.0, kizgin=-1.0 * s, kanat=.80 * s, cirp=1.0 * s, bak=(.6 * (1 - s), -.4 * (1 - s)))
        T.ayarla(t, gecis(t, .15, .35))
        p = yumusat(t / sure)
        c.bak(np.array([.05 - .1 * p, -2.95 + .24 * p, 1.15]) + el_titremesi(t, .006 + .006 * s), (.05, 0, .98))
    return kare


def sise(h=.34):
    """PEMBE yazılı takviye şişesi: tabanı orijinde, ağzı +Z."""
    k, y = kok("sise"), Yapi()
    p = m_plastik("sise_pembe", "#FF4F8E", .18, isima=.28)
    y.donel([(0, .001, .001), (0, .28 * h, .28 * h), (.62 * h, .28 * h, .28 * h), (.76 * h, .13 * h, .13 * h), (.92 * h, .12 * h, .12 * h), (1.0 * h, .14 * h, .14 * h), (1.0 * h, .001, .001)], p, n=30)
    y.donel([(.14 * h, .285 * h, .285 * h), (.54 * h, .285 * h, .285 * h)], m_plastik("sise_etiket", "#FFFFFF", .5, isima=.12), n=30)
    y.nesne("sise", 50).parent = k
    return k


def bakici_ek(renk="#2F8F4E"):
    s = kasket(renk)

    def ek(y, G, B):
        s(y, G, B)
        m = kumas("#C9A15E")
        for z in (.955, .985):
            halka(y, .168, .206, z, .018, m_plastik("bakici_kemer", "#5A3A1E", .5), n=40, m=8, M=G)
        for s_ in (1, -1):
            y.kutu((.125, .065 * s_ - .035, 1.27), (.165, .065 * s_ + .035, 1.35), m, .008, M=G)
    return ek


def c_takviye(sure):
    """Bakıcı yem kovasına pembe takviye döküyor; solgun flamingo dalıp pespembe çıkıyor."""
    gunduz()
    y = Yapi()
    y.kutu((-9, -5, -.1), (9, 18, 0), malzeme("zoo_cimen", srgb("#83C04E"), .95, leke=.2, leke_olcek=2), .01)
    y.nesne("zemin", 0)
    y = Yapi()
    cit(y, -2.8, 2.8, 1.5, h=.62)
    y.nesne("cit", 0)
    q = np.random.default_rng(4)
    y = Yapi()
    for x in np.linspace(-3.2, 3.2, 9):
        y.kure(q.uniform(.42, .60), malzeme("agac_yaprak%d" % int(q.integers(2)), srgb("#5FAF45"), .95, isima=.04), c=(x, 3.0, .35), nu=10, nv=16)
    y.nesne("cali", 60)
    DK = gecis
    kv, y = kok("kova"), Yapi()
    r = .17
    y.donel([(0, .001, .001), (0, .84 * r, .84 * r), (1.5 * r, r, r), (1.54 * r, 1.05 * r, 1.05 * r), (1.5 * r, .95 * r, .95 * r), (1.2 * r, .92 * r, .92 * r)], m_plastik("yem_kova", "#2E7FC4", .35, isima=.06), n=40)
    y.donel([(1.34 * r, .945 * r, .945 * r), (1.42 * r, .5 * r, .5 * r), (1.44 * r, .001, .001)], malzeme("yem", srgb("#D9A866"), .95, kabart=(40, .9)), n=40)
    y.nesne("kova", 40).parent = kv
    kv.location = (.12, -.10, 0)
    o = yazi3("YEM", .15, m_plastik("yem_yazi", "#FFFFFF", .5, isima=.2), .012, .002)
    o.parent, o.location, o.rotation_euler = kv, (0, -.172, .125), (-.09, 0, 0)

    def poz(t):
        d = gecis(t, .02, .22) * (1 - gecis(t, 1.02, 1.18))
        return dict(eller=((.46, .22, 1.02 + .20 * d), (.24, -.30, 1.0)), goz=1.1 * kirp(t, .4), gul=1.0, agiz=.25 + .2 * abs(math.sin(8 * t)), kas=.4, bas=(.10, .06 + .05 * d), egim=.03 + .05 * d)
    b = Kisi((-.58, .16, 0), ON + .70, .88, poz, giysi=kumas("#4FA85E"), sac="#3A2618", biyik="#3A2618", etek=False, ek=bakici_ek())
    pantolon("#B08A4E", "#3A2A1E").parent = b.o
    s = sise(.32)
    D = Ucusan([kivilcim_mesh(.011, "#FF5C94", 1.1), kivilcim_mesh(.008, "#FFC0D6", 1.1)], 44, (.12, -.10, .27), (.045, .045, .66), (.7, 1.3), 1.9, 4, 1.0, True, -1)
    f = Flamingo((.62, .22, 0), ON - .62, .84, .10)
    P = Patlama([kivilcim_mesh(.013, "#FF5C94", 1.1), *konfeti_mesh(("#FF4F86", "#FFB0C8", "#FFFFFF"), .020)], 70, (.60, .75, 1.0), (1.0, 2.2), (0, .1, 1), 1.2, 1.9, 1.6, sure=.9)
    c = Kamera(35)

    def kare(t):
        b.ayarla(t)
        bpy.context.view_layer.update()
        d = gecis(t, .02, .22) * (1 - gecis(t, 1.02, 1.18))
        e = yer(b.o, (.49, .22, 1.03 + .20 * d))
        s.location, s.rotation_euler = tuple(e + [.03 - .06 * d, -.05, -.12 + .16 * d]), (0, 2.05 * d, 0)
        D.ayarla(t, gecis(t, .30, .40) * (1 - gecis(t, .98, 1.08)))
        g = gecis(t, 1.02, 1.12) * (1 - gecis(t, 1.42, 1.52))
        k = gecis(t, 1.24, 1.60)
        f.renkle(.10 + 1.10 * k)
        u = gecis(t, 1.52, 1.62)
        f.ayarla(t, kafa=(.32 + .30 * g, -.28 * g, 1.42 - .97 * g), bas=(.38 - .75 * g, .30 + 1.15 * g - .25 * u, 0), agiz=.15 + .35 * abs(math.sin(20 * t)) * g + .45 * u, acik=(1.15 if u < .5 else 1.35) * (1 if g < .5 else .4), gul=1.0, kas=.6 + .3 * u, lokma=((t * 3.2) % 1) if 1.15 < t < 1.5 else None, kanat=.85 * u, cirp=.6 * u)
        P.ayarla(t - 1.54)
        p = yumusat(t / sure)
        c.bak(np.array([-.05 + .10 * p, -2.95 + .20 * p, 1.12]) + el_titremesi(t, .006), (.02, 0, .98))
    return kare


# ---------------------------------------------------------------- 6. cümle
def c_izmir(sure):
    """Saat Kulesi'nin önünde hasır şapkalı, gözlüklü turist flamingo."""
    gunduz()
    y = Yapi()
    y.kutu((-9, -5, -.1), (9, 3.4, 0), malzeme("konak_tas", srgb("#E4D8C4"), .9, leke=.10, leke_olcek=3), .01)
    for i in range(-7, 8):
        y.kutu((i * .62 - .008, -5, -.02), (i * .62 + .008, 3.4, .002), m_plastik("derz", "#C4B49A", .9), .0)
        y.kutu((-9, i * .62 - .008, -.02), (9, i * .62 + .008, .002), m_plastik("derz", "#C4B49A", .9), .0)
    y.nesne("meydan", 0)
    w = su(-.06, "#2F9BD6", .02)
    saat_kulesi(2.75).location = (.42, 2.05, 0)
    palmiye(1.75, 3).location = (-1.05, 1.9, 0)
    palmiye(1.95, 7).location = (1.75, 2.5, 0)
    tepeler("#9CC4B4")
    bulutlar([(-2.4, 13, 5.6, .9), (2.9, 13, 4.4, .8)])
    f = Flamingo((-.30, .0, 0), ON + .30, .92, 1.1)
    y, h, m = Yapi(), malzeme("hasir", srgb("#F2D489"), .9, kabart=(60, .5), isima=.05), m_plastik("hasir_bant", "#E4202C", .5)
    y.donel([(0, .17, .17), (.008, .175, .175), (.012, .10, .10), (.075, .085, .085), (.095, .05, .05), (.098, .001, .001)], h, n=40)
    halka(y, .097, .097, .025, .010, m, n=36, m=7)
    s = y.nesne("sapka", 50)
    y, g, cm = Yapi(), m_plastik("gz_cerceve", "#FFD21E", .3, isima=.1), m_plastik("gz_cam", "#16161C", .06)
    for q in (1, -1):
        M = rot("Z", .42 * q) @ tas(.108, .036 * q, 0) @ rot("Y", math.pi / 2)
        y.donel([(-.006, .050, .050), (.010, .050, .050), (.010, .040, .040)], g, n=24, M=M)
        y.donel([(.006, .041, .041), (.009, .001, .001)], cm, n=24, M=M)
    y.boru(np.array([[.122, -.014, .010], [.128, 0, .016], [.122, .014, .010]]), .007, g, n=7)
    z_ = y.nesne("gozluk", 40)
    y = Yapi()
    y.kutu((-.075, -.035, -.050), (.075, .035, .050), m_plastik("foto_govde", "#2B2E38", .4), .010)
    y.donel([(0, .036, .036), (.045, .036, .036), (.046, .028, .028), (.030, .001, .001)], m_plastik("foto_mercek", "#8FA0B8", .2), n=26, M=tas(0, -.034, 0) @ rot("X", math.pi / 2))
    y.kutu((-.030, -.020, .048), (.030, .020, .070), m_plastik("foto_ust", "#C9CED8", .3), .004)
    for q in (1, -1):
        y.boru(np.array([[.07 * q, 0, .045], [.085 * q, .05, .15], [.055 * q, .11, .30]]), .006, m_plastik("foto_aski", "#E4202C", .6), n=6)
    ft = y.nesne("foto", 40)
    Fl = hale(.55, "#FFFFFF", 1.6, 1.4)
    from mathutils import Matrix
    c = Kamera(35)

    def kare(t):
        w.ayarla(t)
        v = math.sin(TAU * 1.8 * t)
        f.ayarla(t, kafa=(.31, 0, 1.47), bas=(.10 + .16 * v, .06, .14 * v), kanat=.45 + .10 * v, tek=1, gul=1.0, agiz=.4 + .2 * abs(v), acik=1.0, kas=.6)
        bpy.context.view_layer.update()
        M = f.ic.matrix_world @ Matrix((f.M @ tas(.018, 0, .016) @ np.diag([1.28, 1.28, 1.28, 1.0])).tolist())
        s.matrix_world = M @ Matrix((tas(-.012, 0, .070) @ rot("Y", -.16)).tolist())
        z_.matrix_world = M @ Matrix(tas(-.010, 0, .046).tolist())
        ft.location, ft.rotation_euler = tuple(yer(f.ic, (.34, 0, .97))), (0, .08 * v, .25)
        u = t - .46
        Fl.location, Fl.scale = tuple(yer(f.ic, (.44, 0, .97))), (max(1e-4, (math.exp(-7 * u) if u > 0 else 0)),) * 3
        p = yumusat(t / sure)
        c.bak(np.array([.02, -2.95 + .18 * p, 1.10]) + el_titremesi(t, .006), (.06, 0, 1.08))
    return kare


def delta(batis=False):
    """Gediz Deltası: sığ göl, adacıklar, kamışlar, uzak tepeler."""
    w = su(0, "#F2A08C" if batis else "#6FCFDC", .012)
    ada([(-1.5, 2.2, 1.0, .35, .07), (1.7, 3.1, 1.2, .40, .08), (-.4, 5.6, 1.8, .5, .09), (2.8, 6.4, 1.4, .5, .09)])
    kamis([(-1.7, 2.1, 0), (-1.35, 2.3, 0), (1.9, 3.0, 0), (1.55, 3.2, 0), (-2.6, 5.2, 0), (3.0, 6.2, 0)])
    tepeler("#C9788A" if batis else "#8FB98A")
    return w


def c_gediz(sure):
    """Göl boydan boya flamingo; üstlerinden bir sürü uçuyor."""
    gunduz()
    w = delta()
    bulutlar([(-2.6, 13, 5.6, .9), (2.6, 13, 6.2, 1.0)])
    q = np.random.default_rng(12)
    P = []
    for r, (y_, n) in enumerate(((.55, 4), (1.7, 6), (3.0, 8), (4.6, 10), (6.6, 13), (9.0, 16))):
        g = .52 * (y_ + 2.9)
        for i in range(n):
            P.append((-g + 2 * g * (i + .5) / n + q.uniform(-.12, .12), y_ + q.uniform(-.25, .25), q.choice([0, math.pi]) + q.uniform(-.5, .5), .66 * q.uniform(.92, 1.1)))
    S = Suru(P, 7)
    U = Ucanlar([(-.9 - .40 * abs(i), 6.0 + .3 * abs(i), 2.18 + .13 * i) for i in range(-3, 4)], 0, .58, (1.5, 0, .06), 3)
    a = Flamingo((.02, -.55, 0), ON + .15, .70, 1.15)
    c = Kamera(35)

    def kare(t):
        w.ayarla(t)
        S.ayarla(t)
        U.ayarla(t)
        a.ayarla(t, kafa=(.31, 0, 1.44), bas=(.20 * math.sin(5 * t), .08, .10 * math.sin(6 * t)), tek=1, gul=1.0, agiz=.3 + .2 * math.sin(9 * t), acik=1.1 * kirp(t, .3))
        p = yumusat(t / sure)
        c.bak(np.array([-.15 + .30 * p, -3.0 + .10 * p, 1.50]) + el_titremesi(t, .006), (0, 0, 1.02))
    return kare


def durbun_ek(y, G, B):
    m = m_plastik("durbun", "#2B2E38", .35)
    for s in (1, -1):
        y.donel([(-.030, .024, .024), (.030, .026, .026), (.034, .034, .034), (.085, .037, .037), (.086, .030, .030)], m, n=20, M=B @ tas(.125, .036 * s, 1.690) @ rot("Y", math.pi / 2))
        y.donel([(.0862, .031, .031), (.0866, .001, .001)], m_plastik("durbun_cam", "#7FD0FF", .1, isima=.5), n=20, M=B @ tas(.125, .036 * s, 1.690) @ rot("Y", math.pi / 2))
    h = malzeme("hasir", srgb("#F2D489"), .9, kabart=(60, .5), isima=.05)
    y.donel([(1.752, .19, .18), (1.762, .195, .185), (1.768, .112, .102), (1.850, .095, .086), (1.872, .055, .050), (1.874, .001, .001)], h, n=40, M=B @ rot("Y", -.05))


def c_son(sure):
    """Gün batımında dürbünlü ziyaretçi sürüyü izlerken flamingo kafasını dürbünün önüne uzatıyor."""
    oda_havasi("#FFD6BE", .66, "#FFB08A", .002, .15)
    gok_perde("#FFB07E", .95)
    gunes((-.45, .8, -.55), 2.2, "#FFD0A0", .06)
    alan_isigi((-1.5, -2.9, 2.3), (0, 0, .9), 60, 1.0, "#FFE6CC")
    y = Yapi()
    y.kure(1.5, m_saf("#FFF0B8", 1.0), c=(1.2, 24, 4.2), nu=20, nv=34)
    _yalniz_kamera(y.nesne("gunes", 60))
    w = delta(True)
    y = Yapi()
    y.kutu((-9, -5, -.4), (9, .95, .03), malzeme("kum_", srgb("#DDC493"), .95, leke=.18, leke_olcek=2.5, kabart=(8, .3)), .02)
    y.nesne("kiyi", 0)
    q = np.random.default_rng(3)
    S = Suru([(q.uniform(-.5, .5) * (y_ + 3), y_, q.uniform(0, TAU), .66) for y_ in np.linspace(1.6, 7, 16)], 5, (1.0, 1.2))
    U = Ucanlar([(-1.5 - .40 * abs(i), 6.4 + .3 * abs(i), 2.72 + .12 * i) for i in range(-3, 4)], 0, .60, (1.7, 0, .04), 3, 1.2)
    k = Kisi((-.52, .12, .03), ON + 1.05, .84, lambda t: dict(eller=((.19, .10, 1.62), (.19, -.10, 1.62)), goz=1.0, gul=.9, agiz=.2 + .55 * gecis(t, .62, .72), kas=.3 + .7 * gecis(t, .62, .72), bas=(.05 * math.sin(3 * t), -.10 + .10 * gecis(t, .5, .6)), egim=-.03 - .10 * gecis(t, .64, .74)), giysi=kumas("#2E9BC4"), sac="#5A3420", etek=False, ek=durbun_ek)
    pantolon("#D8B47A", "#7A4A2A").parent = k.o
    f = Flamingo((.60, .10, .03), math.pi + .62, .92, 1.15)
    v = Yavru((.34, -.52, .03), .15, .62)
    yv = yuva(.20, .15)
    yv.location = (-.10, -.62, .03)
    e = yumurta(.085)
    e.location = (-.10, -.62, .225)
    H = Ucusan([kalp3(.06, r).data for r in ("#FF2E6E", "#FFFFFF")], 12, (.25, .55, 1.25), (.55, .1, .6), (.7, 1.3), .6, 6, .4)
    c = Kamera(35)

    def kare(t):
        w.ayarla(t)
        S.ayarla(t)
        U.ayarla(t)
        k.ayarla(t)
        g = gecis(t, .34, .60)
        f.ayarla(t, kafa=(.26 + .30 * g, -.02, 1.40 + .10 * g), bas=(.62 * (1 - g) + .45 * g, .10, .22 * math.sin(7 * t) * g), acik=1.0 + .4 * g, gul=1.0, agiz=.15 + .55 * g, kas=.5 + .4 * g, kanat=.35 * gecis(t, .7, .85), cirp=.5 * (t > .7))
        j = abs(math.sin(8 * t))
        v.ayarla(t, kanat=.4 + .4 * j, z=.05 * j, gul=1.0, agiz=.5 * j, acik=1.1 * kirp(t, .5))
        s = math.sin(TAU * 5 * t) * gecis(t, .5, 1.0)
        e.rotation_euler = (.04 * s, .12 * s, 0)
        H.ayarla(t, gecis(t, .68, .85))
        p = yumusat(t / sure)
        c.bak(np.array([-.04 + .10 * p, -2.90 + .16 * p, 1.22]) + el_titremesi(t, .006), (.03, 0, 1.00))
    return kare


CEKIM = {k[2:]: v for k, v in list(globals().items()) if k.startswith("c_")}
if __name__ == "__main__":
    main(CEKIM)
