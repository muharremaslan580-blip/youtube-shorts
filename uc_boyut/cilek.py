"""'Çileğin üstündekiler tohum değil' videosunun çekimleri: büyüteçli çilek, pankartlı noktalar, göbeğinde bebek tohum uyuyan minik meyve, 200 kişilik kalabalık, çiçekten şişen çilek, şüpheli fotoğrafı, uzayan burun, gözlüklü muz ve üzüm kuzeni."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cekimler import main  # noqa: E402
from ankara import isinli_fon  # noqa: E402
from emoji import kalp3  # noqa: E402
from ev import Kisi, perde  # noqa: E402
from gokcisim import Sayi3  # noqa: E402
from karakter import _Yenilenen  # noqa: E402
from kutuphane import kumas, oda_havasi, spot, yumusat  # noqa: E402
from londra import pantolon  # noqa: E402
from meyve import Armut, Bebek, Cilek, Elma, Muz, Nokta, Portakal, Uzum, boya, buyutec3, cicek_tacyapragi, cilek_govde, cilek_yapragi, m_cilek, nes, nokta_mesh, pankart, ton, yarim_yuz  # noqa: E402
from okyanus import bulutlar, kok  # noqa: E402
from ortak import Patlama, Ucusan, dusus, gecis, gok_perde, gunes, hale, kirp, kivilcim_mesh, konfeti_mesh, m_plastik, yazi3, yer, zipla  # noqa: E402
from saturn import puf_mesh  # noqa: E402
from sahne import Kamera, alan_isigi, el_titremesi  # noqa: E402
from uzaytakim import bilim_ek  # noqa: E402
from varlik import _ara, _dag, halka  # noqa: E402
from yapi import TAU, Yapi, malzeme, rot, srgb, tas  # noqa: E402

ON = -math.pi / 2
RENKLER = ("#FFD21E", "#FF5C8A", "#FFFFFF", "#5CE07C", "#5AA8F0")


# ---------------------------------------------------------------- ortak
def stud(a, b, z=.9, k=1.0, zemin=None, y=3.0):
    """Işınlı düz fon ve yumuşak stüdyo ışığı; zemin: renkli döşeme."""
    oda_havasi("#FFFFFF", .56, "#FFFFFF", .001, .1)
    isinli_fon(a, b, (0, y, z), R=7.0)
    alan_isigi((-1.5, -2.9, z + 1.7), (0, 0, z), 94 * k, 1.1, "#FFFFFF")
    alan_isigi((2.0, -1.8, z + .5), (0, 0, z), 34 * k, .9, "#FFE0C8")
    if zemin:
        q = Yapi()
        q.kutu((-6, -4, -.2), (6, y - .02, 0), m_plastik("zemin" + zemin, zemin, .6, isima=.05), 0)
        q.nesne("zemin", 0)


def acik(gok="#9ADCFA", cim="#83C04E", k=1.0):
    """Çimenli açık hava."""
    oda_havasi("#EAF6FF", .66, "#FFFFFF", .001, .1)
    gok_perde(gok, .95)
    gunes((-.5, .8, -.8), 2.5 * k, "#FFF2D8", .05)
    alan_isigi((-1.5, -2.9, 2.3), (0, 0, .7), 56 * k, 1.0, "#FFF4E2")
    y = Yapi()
    y.kure((9, 9, 1.0), malzeme("cimen_acik", srgb(cim), .95, leke=.2, leke_olcek=2), c=(0, 4.0, -1.0), nu=24, nv=60)
    y.nesne("cimen", 60)
    bulutlar([(-2.6, 13, 5.4, .9), (2.8, 13, 6.4, 1.1), (.6, 14, 3.9, .7)])


def tut(o, p, hedef=(0, 0, 1)):
    o.location = tuple(p)


def soru3(n=5, renk="#FFFFFF", kenar="#D8232F", boy=.24):
    return [yazi3("?", boy, m_plastik("soru" + renk, renk, .3, isima=.25), .03, .004, kenar=m_plastik("soru_k" + kenar, kenar, .5)) for _ in range(n)]


# ---------------------------------------------------------------- 1. cümle
def c_kanca(sure):
    """Şaşkın çilek kendi yanağındaki noktaya büyüteçle bakıyor; büyüyen nokta 'hayır' diye parmak sallıyor."""
    stud("#19A8A0", "#24B8B0", 1.0)
    c1, n, b = Cilek(.47), Nokta(.150), buyutec3(.285)
    y = Yapi()
    y.donel([(0, .283, .283), (.05, .20, .20), (.07, .001, .001)], malzeme("cilek#EE2236", srgb("#EE2236"), .24, kat=.5, isima=.08), n=50, M=rot("X", -math.pi / 2))
    deri = y.nesne("deri", 60)
    p = pankart("TOHUM", .24)
    p.scale = (.92,) * 3
    S = [Ucusan(puf_mesh(("#FFFFFF",), .012), 1, (0, 0, 0))][:0]
    c = Kamera(35)
    R = np.array([.40, -.42, 1.10])

    def kare(t):
        s, q = math.sin(TAU * 2.4 * t), yumusat(t / sure)
        c1.kok.location = (-.31, 0, .34)
        c1.ayarla(t, sag=(1.02, -1.05, -.62), sol=(-1.02, -.80, .55 + .06 * s), pg="acik", ps="yumruk", egik=.05 * math.sin(3 * t), acik=1.3, bak=(1.0, .1), gul=-.35, agiz=.50 + .12 * s, kas=1.0)
        m = R + np.array([.012 * math.sin(4 * t), 0, .012 * math.sin(5 * t)])
        b.location, b.rotation_euler = tuple(m), (0, .32, 0)
        deri.location = (m[0], m[1] + .10, m[2])
        n.kok.location = tuple(m + [.0, -.02, -.205])
        n.ayarla(t, sag=(1.05 + .35 * math.sin(15 * t), -.80, .95), sol=(-1.10, -.5, -.5), ps="isaret", pg="yumruk", egik=.10 * math.sin(7.5 * t), z=.012 * abs(s), acik=1.05, bak=(-.3, .1), gul=-.4, agiz=.35 + .30 * abs(math.sin(12 * t)), kas=-.6, kizgin=.9)
        p.location, p.hide_viewport = (9, 9, 9), True
        c.bak(np.array([.05 - .10 * q, -3.10 + .22 * q, 1.12]) + el_titremesi(t, .006), (0, 0, .98))
    return kare


def c_protesto(sure):
    """Noktalar yürüyüşte: hepsinin elinde üstü çizili TOHUM pankartı."""
    stud("#F7A51E", "#FFB93A", .9, zemin="#E88F12")
    q, L = np.random.default_rng(4), []
    m = [nokta_mesh(.150, r) for r in ("#F7C33C", "#FFD25A", "#EFB52C")]
    for i in range(4):
        for j in range(5 + i % 2):
            L.append((nes("n", m[(i + j) % 3]), np.array([-.86 + .43 * j - .20 * (i % 2), .55 + .42 * i, .24 + .10 * i]), q.uniform(0, TAU)))
    P = []
    for x, y_, b_ in ((-.50, .62, .50), (.48, .62, .50), (.02, 1.15, .56)):
        o = pankart("TOHUM", b_)
        P.append((o, np.array([x, y_, .62 + .12 * (y_ > 1)]), q.uniform(0, TAU)))
    n = Nokta(.27)
    c = Kamera(35)

    def kare(t):
        for o, p, f in L:
            h = abs(math.sin(TAU * 2.2 * t + f))
            o.location, o.rotation_euler = tuple(p + [0, 0, .09 * h]), (0, .16 * math.sin(TAU * 1.1 * t + f), 0)
        for o, p, f in P:
            o.location, o.rotation_euler = tuple(p + [0, 0, .06 * abs(math.sin(TAU * 2.2 * t + f))]), (0, .12 * math.sin(TAU * 1.1 * t + f), 0)
        s = math.sin(TAU * 2.2 * t)
        n.kok.location = (0, -.35, .0)
        n.ayarla(t, sag=(1.02 + .40 * math.sin(16 * t), -.75, 1.05), sol=(-1.15, -.5, .9 + .2 * s), ps="isaret", pg="yumruk", z=.07 * abs(s), egik=.08 * s, acik=1.1, gul=-.6, agiz=.45 + .35 * abs(math.sin(11 * t)), kas=-.7, kizgin=1.0)
        p = yumusat(t / sure)
        c.bak(np.array([.06 - .12 * p, -3.10 + .22 * p, 1.10]) + el_titremesi(t, .010), (0, 0, .43))
    return kare


# ---------------------------------------------------------------- 2. cümle
def c_biri(sure):
    """Çileğin kocaman derisinden bir nokta kopup kameraya zıplıyor."""
    stud("#19A8A0", "#24B8B0", 1.0)
    alan_isigi((0, -3.0, 1.0), (0, 0, 1.0), 30, .8, "#FFFFFF")
    o = nes("deri", cilek_govde(2.3, False, n=170), (0, 2.75, 1.45))
    o.rotation_euler = (0, 0, .4)
    n = Nokta(.26)
    I = Patlama(puf_mesh(("#FF8A94", "#FFFFFF"), .034), 24, (0, .35, .95), (.8, 2.0), (0, -.6, .3), 1.2, .8, 2.2, sure=.45)
    c = Kamera(35)

    def kare(t):
        g = gecis(t, .02, .28)
        h = math.sin(math.pi * g)
        n.kok.location, n.kok.scale = (0, .50 - .95 * g, .62 + .30 * h), ((.35 + .65 * g),) * 3
        n.ayarla(t, sag=(1.25, -.4, .5 + .8 * h), sol=(-1.25, -.4, .5 + .8 * h), ez=.35 * math.exp(-14 * max(0, t - .28)) * (t > .28), acik=1.2, gul=1.0, agiz=.35 + .4 * h, kas=.7)
        I.ayarla(t - .02)
        p = yumusat(t / sure)
        c.bak(np.array([.04 - .08 * p, -2.95 + .25 * p, 1.05]) + el_titremesi(t, .008), (0, 0, .92))
    return kare


def c_icinde(sure):
    """Noktanın göbek kapakları açılıyor: içinde takkeli tek bir bebek tohum uyuyor."""
    stud("#3A62C8", "#4570D8", 1.0)
    n = Nokta(.50, True)
    n.kok.location = (0, 0, .28)
    h = hale(.62, "#FFE9A0", .9, 1.6)
    I = Patlama([kivilcim_mesh(.012, "#FFE9A0", 1.1), kivilcim_mesh(.010, "#FFFFFF", 1.1)], 34, (0, -.62, .78), (.5, 1.4), (0, -.4, .7), 1.2, .4, 1.8, sure=.8)
    Z = [yazi3("Z", b, m_plastik("zzz", "#FFFFFF", .3, isima=.4), .014, .002, kenar=m_plastik("zzz_k", "#2B4AA8", .5)) for b in (.07, .09, .11)]
    c = Kamera(35)

    def kare(t):
        g = zipla(t - .02, .30) if t > .02 else 0
        n.kapak(min(1.05, g))
        n.ayarla(t, sag=(1.20, -.75, -.55), sol=(-1.20, -.75, -.55), acik=.95, bak=(0, -1.0), gul=1.0, agiz=.14, kas=.5)
        n.bebek.ayarla(t)
        h.location, h.scale = (0, .30, .85), (max(1e-4, g * (1 + .04 * math.sin(9 * t))),) * 3
        I.ayarla(t - .04)
        for i, o in enumerate(Z):
            q = (t * .95 + i / 3) % 1.0
            o.location, o.scale, o.rotation_euler = (.16 + .20 * q + .02 * math.sin(6 * q), -.72, .80 + .34 * q), (max(1e-4, math.sin(math.pi * q)) * g if g > 0 else 1e-4,) * 3, (0, .3 * math.sin(5 * q), 0)
        p = yumusat(t / sure)
        c.bak(np.array([.03 - .06 * p, -3.0 + .36 * p, .96]) + el_titremesi(t, .005), (0, 0, .80))
    return kare


def c_ayri(sure):
    """Nokta, elma ile portakalın arasına kurulmuş kürsüye çıkıp MEYVE kuşağını takıyor."""
    stud("#8E5AE0", "#9C6AEE", 1.0, zemin="#7644C8")
    y = Yapi()
    for x, h, w, r in ((0, .50, .24, "#FFD21E"), (-.52, .22, .27, "#FFFFFF"), (.52, .22, .27, "#FFFFFF")):
        y.kutu((x - w, .0, 0), (x + w, .55, h), m_plastik("kursu" + r, r, .4, isima=.08), .015)
    y.nesne("kursu", 30)
    e, p, n = Elma(.225), Portakal(.215), Nokta(.225)
    e.kok.location, p.kok.location = (-.52, .22, .22), (.52, .22, .22)
    ks = yazi3("MEYVE", .15, m_plastik("meyve_yazi", "#D8232F", .4, isima=.15), .02, .003, kenar=m_plastik("meyve_k", "#FFFFFF", .5, isima=.2))
    K = Patlama(konfeti_mesh(RENKLER, .022), 90, (0, .5, 1.15), (1.2, 2.6), (0, .0, 1), 1.2, 2.0, 1.6, sure=1.2)
    ta = Yapi()
    from meyve import NOKTA
    del NOKTA
    ta.donel([(0, .075, .075), (.02, .078, .078)], m_plastik("tac_altin", "#FFC61E", .25, isima=.18), n=30)
    for i in range(5):
        a = TAU * i / 5
        ta.donel([(0, .026, .026), (.085, .002, .002)], m_plastik("tac_altin", "#FFC61E", .25, isima=.18), n=8, M=tas(.066 * math.cos(a), .066 * math.sin(a), .015))
        ta.kure(.014, m_plastik("tac_tas", "#E2203A", .2, isima=.2), c=(.066 * math.cos(a), .066 * math.sin(a), .10), nu=6, nv=9)
    ta = ta.nesne("tac", 40)
    c = Kamera(35)
    T = .34

    def kare(t):
        g = np.clip(t / T, 0, 1)
        n.kok.location = (.95 * (1 - g) ** 1.2, .10 - .25 * (1 - g), .50 + .52 * math.sin(math.pi * g) - .35 * (1 - g))
        u = max(0, t - T)
        s = math.sin(TAU * 2.3 * t)
        n.ayarla(t, sag=(1.15, -.5, 1.0 + .15 * s), sol=(-1.15, -.5, 1.0 - .15 * s), ps="yumruk", pg="yumruk", ez=.40 * math.exp(-12 * u) * (t > T), z=.03 * abs(s) * (t > T + .3), egik=.05 * s, acik=1.1, gul=1.0, agiz=.45 + .2 * abs(s), kas=.7)
        for o, i, f in ((e, -1, 0), (p, 1, 1.4)):
            w = math.sin(TAU * 2.3 * t + f)
            o.ayarla(t, sag=((.95, -.85, -.55 + .10 * w) if i < 0 else (1.15, -.5, .9 + .2 * w)), sol=((-.95, -.85, -.55 - .10 * w) if i > 0 else (-1.15, -.5, .9 + .2 * w)), z=.03 * abs(w), acik=1.1 * kirp(t, .8 + .2 * i), bak=(-.9 * i, .5), gul=1.0, agiz=.35 + .2 * abs(w), kas=.6)
        bpy.context.view_layer.update()
        d = max(0, .75 - t) ** 2 * 5 if t < .75 else 0
        ta.location, ta.rotation_euler = tuple(np.array(yer(n.ic, (0, 0, .235))) + [0, 0, d]), (0, .06 * s, 0)
        ks.location, ks.scale = (0, -.03, .26), (max(1e-4, zipla(t - .80, .3) if t > .80 else 0),) * 3
        K.ayarla(t - .80)
        q = yumusat(t / sure)
        c.bak(np.array([.08 - .16 * q, -3.05 + .22 * q, 1.10]) + el_titremesi(t, .006), (0, 0, .66))
    return kare


# ---------------------------------------------------------------- 3. cümle
def c_kac(sure):
    """Çilek noktalarını saymaya çalışıyor, başı dönüyor."""
    stud("#2F86E8", "#4094F2", 1.0)
    c1 = Cilek(.50)
    S = soru3(5, "#FFD21E", "#0E3A80", .25)
    P = [(-.62, .30, 1.42), (.64, .30, 1.40), (-.74, .30, .92), (.76, .30, .88), (.05, .30, 1.66)]
    c = Kamera(35)

    def kare(t):
        s = math.sin(TAU * 1.9 * t)
        c1.kok.location = (0, 0, .28)
        c1.ayarla(t, sag=(.92 + .12 * math.cos(18 * t), -.72, -.10 + .30 * math.sin(9 * t)), sol=(-1.02, -.75, .40 + .20 * math.cos(9 * t)), ps="isaret", pg="isaret", egik=.12 * math.sin(6 * t), acik=1.15, bak=(math.cos(13 * t), math.sin(13 * t)), gul=-.1, agiz=.25 + .2 * abs(s), kas=.8)
        for i, (o, p) in enumerate(zip(S, P)):
            q = t - .06 - .14 * i
            o.location, o.scale, o.rotation_euler = (p[0], p[1], p[2] + .03 * math.sin(5 * t + i)), (max(1e-4, zipla(q, .3) if q > 0 else 0),) * 3, (0, .25 * math.sin(4 * t + 2 * i), 0)
        q = yumusat(t / sure)
        c.bak(np.array([.05 - .10 * q, -3.10 + .22 * q, 1.12]) + el_titremesi(t, .006), (0, 0, .92))
    return kare


def c_say(sure):
    """Sayaç 200'e koşuyor; çilekten minik meyveler fışkırıyor."""
    stud("#E8385A", "#F24C6C", 1.0)
    sy = Sayi3(.50, "#FFFFFF", "#6E0E2A", .30)
    c1 = Cilek(.36)
    m = [nokta_mesh(.060, r) for r in ("#F7C33C", "#FFD98A")]
    F = [Patlama(m, 26, (0, .62, .70), (2.0, 3.6), (0, .42, 1), 1.15, 4.6, .8, tohum=3 + i, sure=1.1, golgesiz=False) for i in range(3)]
    c = Kamera(35)

    def kare(t):
        g = np.clip(t / .56, 0, 1)
        sy.ayarla(200 * g ** 1.3)
        u = max(0, t - .56)
        k = 1 + .30 * math.exp(-9 * u) * (t > .56) + .05 * math.sin(40 * t) * (t < .56)
        sy.kok.location, sy.kok.scale, sy.kok.rotation_euler = (0, -.45, 1.20), (.92 * k,) * 3, (0, .05 * math.sin(12 * t), 0)
        s = math.sin(TAU * 3 * t)
        c1.kok.location = (0, .05, -.05)
        c1.ayarla(t, sag=(1.35, -.4, .85 + .2 * s), sol=(-1.35, -.4, .85 - .2 * s), ez=.16 * abs(s), acik=1.35, bak=(0, .9), gul=.8, agiz=.75, kas=1.0)
        for i, f in enumerate(F):
            f.ayarla(t - .02 - .20 * i)
        q = yumusat(t / sure)
        c.bak(np.array([.05 - .10 * q, -3.05 + .16 * q, .95]) + el_titremesi(t, .010), (0, 0, .75))
    return kare


def c_ordu(sure):
    """Tribünde iki yüz minik meyve dalga yapıyor; çilek orkestra şefi gibi önde."""
    acik("#7CCBF5")
    m = [nokta_mesh(.088, r) for r in ("#F7C33C", "#FFD25A", "#EFB52C")]
    y, L = Yapi(), []
    for i in range(12):
        y.kutu((-2.2, .55 + .20 * i, 0), (2.2, .75 + .20 * i, .10 + .115 * i), m_plastik("tribun%d" % (i % 2), ("#F4F6FA", "#DCE4F0")[i % 2], .7, isima=.05), .0)
        for j in range(17):
            if len(L) < 200:
                L.append((nes("n", m[(3 * i + j) % 3]), -1.52 + .19 * j + .05 * (i % 2), .60 + .20 * i, .10 + .115 * i + .125))
    y.nesne("tribun", 0)
    c1 = Cilek(.24)
    y = Yapi()
    y.kutu((-.24, -.54, 0), (.24, -.06, .30), m_plastik("sef_kutu", "#D8232F", .5, isima=.06), .012)
    y.nesne("kutu", 30)
    K = Ucusan(konfeti_mesh(RENKLER, .020), 40, (0, .6, 1.1), (1.0, .5, .5), (.7, 1.3), .5, 5, 3)
    c = Kamera(35)

    def kare(t):
        for o, x, y_, z in L:
            f = (t * 1.35 - (x + 1.6) / 3.4) % 1.0
            h = math.exp(-((f - .25) / .13) ** 2)
            o.location, o.scale = (x, y_, z + .11 * h), (1 - .06 * h, 1, 1 + .16 * h)
        s = math.sin(TAU * 2.0 * t)
        c1.kok.location = (.0, -.30, .30)
        c1.ayarla(t, sag=(1.35, -.4, .8 + .5 * s), sol=(-1.35, -.4, .8 - .5 * s), z=.04 * abs(s), acik=1.2, bak=(.3 * s, .6), gul=1.0, agiz=.55, kas=.8)
        K.ayarla(t)
        q = yumusat(t / sure)
        c.bak(np.array([.16 - .32 * q, -3.15 + .22 * q, 1.62]) + el_titremesi(t, .006), (0, .1, .66))
    return kare


# ---------------------------------------------------------------- 4. cümle
def c_yeriz(sure):
    """Kocaman bir ağız, çatalın ucundaki çileğe yaklaşıyor; çilek panikte."""
    stud("#F7C21E", "#FFD03A", 1.4)
    k = Kisi((-.31, .25, .0), ON + .50, 1.05, lambda t: dict(eller=((.34, .30, 1.32), (.30, -.34, 1.02)), goz=1.15, gul=.9, agiz=.55 + .35 * abs(math.sin(7 * t)), kas=.7, bas=(.05, .02), egim=.05 + .07 * gecis(t, .05, .5)), giysi=kumas("#2FA88E"), sac="#5A3420", etek=False)
    pantolon("#3E5C96", bel=.104).parent = k.o
    c1 = Cilek(.165)
    y, m = Yapi(), m_plastik("catal", "#D5DAE4", .22, isima=.10)
    y.boru(np.array([[0, 0, -.62], [0, 0, -.10]]), [.016, .011], m, n=12)
    y.kutu((-.050, -.008, -.12), (.050, .008, -.07), m, .008)
    for x in (-.042, 0, .042):
        y.boru(np.array([[x, 0, -.09], [x, 0, .10]]), [.009, .005], m, n=8)
    ct = y.nesne("catal", 50)
    from karakter import Terler
    tr = Terler(c1.ic, [(-.18, -.05, .06), (.18, -.05, .07)], .020)
    c = Kamera(35)

    def kare(t):
        k.ayarla(t)
        g = yumusat(t / sure)
        p = np.array([.33 - .13 * g, -.32 + .05 * g, 1.55 + .010 * math.sin(20 * t)])
        c1.kok.location, c1.kok.rotation_euler = tuple(p - [0, 0, .165 * 1.42]), (0, 0, -.12)
        c1.ayarla(t, sag=(1.15, -.5, .95 + .15 * math.sin(30 * t)), sol=(-1.25, -.4, .55 + .15 * math.cos(30 * t)), adim=26 * t, acik=1.4, bak=(-1.0, .3), gul=-.9, agiz=.8, kas=1.0)
        ct.location, ct.rotation_euler = (p[0] + .02, p[1] + .02, p[2] - .26), (0, -.10, 0)
        tr.ayarla(t, 1.0)
        c.bak(np.array([.05 - .06 * g, -2.05 + .16 * g, 1.62]) + el_titremesi(t, .006), (.0, 0, 1.56))
    return kare


def c_kirmizi(sure):
    """Çilek ortadan ikiye ayrılıyor: içi pembe, özü beyaz; kırmızı kısım parlıyor."""
    stud("#12A59A", "#1DB8AC", 1.0)
    r = .50
    A, B = [], []
    for s, L in ((1, A), (-1, B)):
        k = kok("yarim")
        for me in (yarim_yuz(r),):
            nes("yuz", me).parent = k
        nes("arka", cilek_govde(r, False, yarim=True), (0, .004, 0)).parent = k
        L.append(k)
    y1, y2 = cilek_yapragi(r).nesne("tac", 60), cilek_yapragi(r).nesne("tac", 60)
    y1.parent, y2.parent = A[0], B[0]
    b = _Yenilenen("bicak")
    I = Patlama(puf_mesh(("#FF7A86", "#FFFFFF"), .024), 34, (0, -.1, 1.0), (.8, 2.0), (0, -.3, .4), 1.3, 1.6, 1.8, sure=.6)
    h = hale(.95, "#FFE3E6", .7, 1.5)
    c = Kamera(35)

    def kare(t):
        g = zipla(t - .10, .34) if t > .10 else 0
        for o, s in ((A[0], 1), (B[0], -1)):
            o.location, o.rotation_euler = (s * .37 * g, .0 + .02 * s * (g < .02), 1.02 + .02 * math.sin(5 * t + s)), (0, s * .22 * g, (.0 if g > 0 else 0) - s * .12 * g)
        h.location, h.scale = (0, .8, 1.02), (max(1e-4, min(1.1, g) * (1 + .03 * math.sin(10 * t))),) * 3
        I.ayarla(t - .10)
        y = Yapi()
        z = 1.95 - 3.9 * np.clip((t + .10) / .28, 0, 1)
        y.kutu((-.004, -.75, z), (.004, .15, z + .26), malzeme("bicak", srgb("#DDE3EC"), .15, metal=.6, isima=.12), .002)
        b.koy(y, 30)
        p = yumusat(t / sure)
        c.bak(np.array([.03 - .06 * p, -3.62 + .24 * p, 1.08]) + el_titremesi(t, .006 + .012 * math.exp(-12 * max(0, t - .1)) * (t > .1)), (0, 0, .90))
    return kare


def c_cicek(sure):
    """Beyaz çiçeğin ortasındaki taban şişiyor, yapraklar dökülüyor, taban kızarıp çilek oluyor."""
    acik("#A6E0FA")
    y = Yapi()
    y.boru(_ara(np.array([[-.10, 0, -.10], [.05, 0, .30], [.0, 0, .62]]), 9), .030, m_plastik("sap_yesil", "#4FA83A", .6, isima=.05), n=12)
    for s, z, e in ((1, .22, .5), (-1, .34, .35)):
        for j in range(3):
            y.kure((.17, .10, .022), m_plastik("yap_yesil", "#3F9A32", .6, isima=.05), c=(.17, 0, 0), nu=9, nv=18, M=tas(.02, 0, z) @ rot("Z", (0 if s > 0 else math.pi) + (j - 1) * .75) @ rot("Y", -e))
    y.nesne("sap", 50)
    canak = cilek_yapragi(.34, sap=False, n=5).nesne("canak", 60)
    canak.rotation_euler = (math.pi, 0, 0)
    ust = kok("ust")
    canak.parent = ust
    m, mn = malzeme("taban_canli", srgb("#F2F0B8"), .28, kat=.4, isima=.10), m_plastik("taban_nokta", "#FFD36A", .35, isima=.14)
    g_ = nes("taban", cilek_govde(.40, False, m, mn, nu=80, nv=150, n=170))
    T = [nes("tac", cicek_tacyapragi(.46)) for _ in range(5)]
    for o in [g_] + T:
        o.parent = ust
    q, S = np.random.default_rng(2), []
    for i in range(18):
        a = TAU * i / 18
        y = Yapi()
        y.boru(np.array([[0, 0, 0], [.05, 0, .10]]), .006, m_plastik("ercik", "#E8E070", .6), n=6)
        y.kure((.017, .012, .013), m_plastik("ercik_uc", "#F7B51E", .5, isima=.15), c=(.052, 0, .106), nu=6, nv=9)
        o = y.nesne("ercik", 60)
        o.parent = ust
        S.append((o, a))
    I = Patlama([kivilcim_mesh(.012, "#FFE9A0", 1.1), kivilcim_mesh(.010, "#FFFFFF", 1.1)], 40, (0, -.2, 1.05), (.7, 1.8), (0, -.2, 1), 1.2, .8, 1.7, sure=.8)
    ok = Yapi()
    mo = m_plastik("ok_pembe", "#FF2E6E", .35, isima=.3)
    c = Kamera(35)
    del ok, mo
    TON = [(0, "#F2F0B8"), (.35, "#D8E88A"), (.62, "#FFE3D8"), (.80, "#FF8A8A"), (1.0, "#EE2236")]
    from mathutils import Matrix, Vector

    def kare(t):
        a = gecis(t, .0, .20)                                     # çiçek açılır
        g = gecis(t, .24, 1.12)                                   # taban şişer
        k = gecis(t, .62, 1.22)
        r = .26 + .92 * g + .05 * math.sin(26 * t) * (0 < g < 1) * .5
        boya(m, ton(TON, k))
        ust.location, ust.rotation_euler = (0, 0, .78), (.92 * (1 - gecis(t, .30, 1.0)) + .10, 0, 0)
        cs = .75 + .40 * g
        canak.location, canak.scale = (0, 0, .47 * .34 * cs), (cs,) * 3
        g_.location, g_.scale, g_.rotation_euler = (0, 0, .40 * .44 * r), (r, r, r * (.72 + .28 * g)), (math.pi, 0, .4)
        for i, o in enumerate(T):
            b = TAU * i / 5 + .3
            d = max(0, t - .50 - .10 * ((i * 2) % 5))
            ac = -.55 * a + 1.15 * (1 - a) * -1
            M = Matrix.Rotation(b, 4, "Z") @ Matrix.Translation(Vector((.06 + .10 * g + .55 * d, 0, .04 + .30 * d - 2.3 * d * d))) @ Matrix.Rotation(-.35 * a - 1.2 * (1 - a) + 1.6 * d, 4, "Y") @ Matrix.Rotation(2.2 * d * (-1) ** i, 4, "X") @ Matrix.Scale(max(1e-3, .35 + .65 * a), 4)
            o.matrix_basis = M
            del ac
        for i, (o, b) in enumerate(S):
            u = 1 - gecis(t, .45, .75)
            R = .10 + .16 * g
            o.location, o.rotation_euler, o.scale = (R * math.cos(b), R * math.sin(b), .04), (0, .3 + .6 * g, b), (max(1e-4, u * a),) * 3
            o.rotation_mode = "XYZ"
        I.ayarla(t - 1.12)
        p = yumusat(t / sure)
        c.bak(np.array([.08 - .16 * p, -2.25 - .55 * p, 1.30 + .10 * p]) + el_titremesi(t, .005), (0, 0, .74 + .14 * p))
    return kare


# ---------------------------------------------------------------- 5. cümle
def c_supheli(sure):
    """Karakol duvarı: çilek boy çizgilerinin önünde levhasıyla fotoğraf çektiriyor."""
    oda_havasi("#F2F4F8", .60, "#FFFFFF", .001, .1)
    alan_isigi((-1.5, -2.9, 2.5), (0, 0, 1.0), 90, 1.1, "#FFFFFF")
    alan_isigi((2.0, -1.8, 1.4), (0, 0, .9), 30, .9, "#FFE8D0")
    y = Yapi()
    y.kutu((-4, 1.2, -1), (4, 1.3, 5), m_plastik("karakol", "#C9D3DE", .8), 0)
    for i in range(12):
        z = .10 + .22 * i
        y.kutu((-4, 1.185, z - (.012 if i % 2 else .006)), (4, 1.2, z + (.012 if i % 2 else .006)), m_plastik("boy_cizgi", "#4A5568", .7), 0)
    y.nesne("duvar", 0)
    for i in range(1, 6):
        for x in (-.92, .92):
            o = yazi3(str(20 * i), .10, m_plastik("boy_yazi", "#4A5568", .7), .004, .0005)
            o.location = (x, 1.17, .10 + .44 * i - .0 + .07)
    c1 = Cilek(.47)
    lv = kok("levha")
    y = Yapi()
    y.kutu((-.36, -.012, -.15), (.36, .012, .15), m_plastik("lev_kara", "#23262E", .5), .012)
    y.nesne("lev", 30).parent = lv
    for s_, b_, z_ in (("MEYVE Mİ?", .150, 0),):
        o = yazi3(s_, b_, m_plastik("lev_ak", "#FFFFFF", .5, isima=.3), .006, .001, en=.64)
        o.parent, o.location = lv, (0, -.018, z_)
    fl = alan_isigi((0, -3.0, 1.6), (0, 0, 1.0), 1, 1.6, "#FFFFFF")
    c = Kamera(35)

    def kare(t):
        don = .0 if t < .62 else 0
        s = math.sin(TAU * 1.7 * t)
        c1.kok.location = (0, 0, .22)
        c1.ayarla(t, sag=(.80, -1.05, -.66), sol=(-.80, -1.05, -.66), ps="yumruk", pg="yumruk", egik=.03 * s, don=don, acik=1.25, bak=(-.9 if t < .30 else .9 if t < .6 else 0, .1), gul=-.7, agiz=.18, kas=1.0)
        lv.location, lv.rotation_euler = (0, -.56, .22 + .47 * .74 + .01 * s), (0, .03 * s, 0)
        f = math.exp(-22 * abs(t - .66)) if t > .60 else 0
        fl.data.energy = 1 + 520 * f
        p = yumusat(t / sure)
        c.bak(np.array([0, -3.05 + .20 * p, .98]) + el_titremesi(t, .005), (0, 0, .74))
    return kare


def c_bilim(sure):
    """Bilim insanı çileği tartıyor, not defterine bakıp kaşını kaldırıyor."""
    stud("#6A4AC8", "#7858D8", 1.1, zemin="#5638B0")
    y = Yapi()
    y.kutu((-.95, -.42, .0), (.95, .10, .62), m_plastik("lab_masa", "#F4F6FA", .5, isima=.06), .02)
    y.kutu((-1.0, -.46, .60), (1.0, .14, .66), m_plastik("lab_ust", "#3FB6D8", .4, isima=.06), .012)
    y.nesne("masa", 30)
    k = Kisi((-.36, .48, .0), ON + .22, .92, lambda t: dict(eller=((.40, .22, 1.10 + .50 * gecis(t, .30, .42)), (.42, -.20, 1.06)), goz=1.25, gul=.5, agiz=.20 + .45 * abs(math.sin(9 * t)), kas=.4 + .6 * gecis(t, .30, .42), bas=(.35 - .35 * gecis(t, .30, .42), .12), egim=.05), giysi=kumas("#F6F8FC"), sac="#F4F4F8", biyik="#F4F4F8", etek=False, ek=bilim_ek(), parmak=(True, False))
    pantolon("#4A5A78").parent = k.o
    c1 = Cilek(.21)
    y = Yapi()
    for i, (x, r_) in enumerate(((-.72, "#5CE07C"), (.74, "#FF9A3C"))):
        y.donel([(.66, .085, .085), (.68, .095, .095), (.86, .030, .030), (.98, .030, .030), (.99, .038, .038)], malzeme("balon_cam" + r_, srgb(r_), .1, kat=.8, isima=.22), n=30, M=tas(x, -.16, 0))
    y.nesne("cam", 60)
    c = Kamera(35)

    def kare(t):
        k.ayarla(t)
        s = math.sin(TAU * 2.2 * t)
        c1.kok.location = (.34, -.20, .66)
        c1.ayarla(t, sag=(1.05, -.6, .55), sol=(-1.05, -.6, .55), acik=1.25, bak=(-.9, .8), gul=-.5, agiz=.25, kas=1.0, egik=.04 * s)
        p = yumusat(t / sure)
        c.bak(np.array([.05 - .10 * p, -3.0 + .24 * p, 1.34]) + el_titremesi(t, .006), (0, 0, 1.12))
    return kare


def c_burun(sure):
    """'Ben gerçek meyveyim' diyen çileğin burnu uzadıkça uzuyor."""
    stud("#F2623C", "#FA7450", 1.0)
    c1 = Cilek(.47)
    I = Patlama([kivilcim_mesh(.014, "#FFFFFF", 1.1), kivilcim_mesh(.012, "#FFE9A0", 1.2)], 30, (.62, -.5, .98), (.5, 1.4), (1, 0, .4), 1.1, .5, 1.8, sure=.7)
    sa = Yapi()
    sm = m_plastik("damga", "#D8232F", .5, isima=.25)
    del sa, sm
    c = Kamera(35)
    T = (.10, .52, .98)

    def kare(t):
        L = .02 + .14 * zipla(t - T[0], .24) * (t > T[0]) + .20 * zipla(t - T[1], .26) * (t > T[1]) + .30 * zipla(t - T[2], .30) * (t > T[2])
        s = math.sin(TAU * 2.0 * t)
        b = gecis(t, .98, 1.10)
        c1.kok.location = (-.26, 0, .30)
        c1.ayarla(t, sag=(1.15 - .25 * b, -.60 - .35 * b, -.25 + .15 * s + .75 * b), sol=(-1.02, -.75 + .1 * b, -.30 + .85 * b), egik=-.10 * b + .03 * s, acik=(1.0 + .5 * b) * kirp(t, .35), bak=(.75, -.10 - .25 * b), gul=.9 - 1.7 * b, agiz=.18 + .22 * abs(s) * (1 - b) + .40 * b, kas=.2 + .8 * b)
        c1.burun(L)
        I.ayarla(t - T[2] - .04)
        p = yumusat(t / sure)
        c.bak(np.array([.06 + .06 * p, -3.0 + .14 * p, 1.06]) + el_titremesi(t, .006), (.05, 0, .96))
    return kare


# ---------------------------------------------------------------- 6. cümle
def sahne_kur():
    oda_havasi("#FFD9E0", .36, "#FFFFFF", .012, .5)
    y = Yapi()
    y.kutu((-4, -1.2, -.2), (4, 3, 0), m_plastik("sahne_tahta", "#B5743A", .45, isima=.04), 0)
    for i in range(24):
        y.kutu((-4 + .34 * i, -1.2, .0), (-3.985 + .34 * i, 3, .003), m_plastik("sahne_cizgi", "#8A5324", .6), 0)
    y.kutu((-4, 2.2, 0), (4, 2.3, 6), m_plastik("sahne_arka", "#3A1450", .8, isima=.12), 0)
    y.nesne("sahne", 0)
    alan_isigi((-1.3, -2.9, 2.6), (0, 0, 1.0), 74, 1.1, "#FFF4E0")


def c_ilginc(sure):
    """Kapalı perdenin önünde çilek fısıldıyor; perdenin arkasında bir gölge kıpırdıyor."""
    sahne_kur()
    p1, p2 = perde(-1.7, .02, 0, 3.4, "#C81E3C", .75, 0), perde(-.02, 1.7, 0, 3.4, "#C81E3C", .75, 2)
    del p1, p2
    h = hale(.80, "#FFE9B0", .9, 1.3)
    h.location, h.scale = (.30, .62, 1.02), (.85, 1, 1.15)
    y, m = Yapi(), m_plastik("golge_mor", "#4A0A1E", .9)
    P = _ara(np.array([[.16, 0, -1.10], [.05, 0, -.80], [-.02, 0, -.30], [.0, 0, .25], [.12, 0, .75], [.30, 0, 1.12], [.40, 0, 1.52]]) * .50, 7)
    y.boru(P * np.array([1, .02, 1]), _dag([.05, .15, .20, .21, .185, .10, .055], len(P)), m, n=30, M=np.diag([1, .02, 1, 1]))
    g = y.nesne("golge", 60)
    S = soru3(2, "#FFD21E", "#7A0E2A", .28)
    c1 = Cilek(.31)
    y = Yapi()
    y.kutu((-.72, -.70, 0), (-.16, -.20, .36), m_plastik("kutu_mor", "#6A2A8A", .5, isima=.08), .014)
    y.nesne("kutu", 30)
    sp = spot((.3, -2.6, 3.0), (.3, .7, 1.0), 120, 26, .5, "#FFF0C8")
    del sp
    c = Kamera(35)

    def kare(t):
        g.location, g.rotation_euler = (.34 + .05 * math.sin(7 * t), .60, .98), (0, .10 * math.sin(7 * t), 0)
        s = math.sin(TAU * 2 * t)
        c1.kok.location = (-.43, -.45, .36)
        c1.ayarla(t, sag=(1.15, -.6, .85), sol=(-.80, -1.0, -.02), ps="isaret", pg="acik", egik=.10 + .03 * s, acik=1.25, bak=(.8 if t < .4 else 0, .4 if t < .4 else 0), gul=.8, agiz=.25 + .3 * abs(math.sin(12 * t)), kas=.9)
        for i, (o, x, z) in enumerate(zip(S, (-.16, .80), (1.42, 1.40))):
            q = t - .08 - .16 * i
            o.location, o.scale, o.rotation_euler = (x, .45, z + .02 * math.sin(6 * t + i)), (max(1e-4, zipla(q, .3) if q > 0 else 0),) * 3, (0, .22 * math.sin(5 * t + 2 * i), 0)
        p = yumusat(t / sure)
        c.bak(np.array([.05 - .06 * p, -3.0 + .26 * p, 1.16]) + el_titremesi(t, .006), (.02, 0, .90))
    return kare


def c_muz(sure):
    """Perde açılıyor: güneş gözlüklü muz spot ışığında poz verip dans ediyor."""
    sahne_kur()
    L = [(perde(-1.7, .02, 0, 3.4, "#C81E3C", .75, 0), -1), (perde(-.02, 1.7, 0, 3.4, "#C81E3C", .75, 2), 1)]
    SP = [spot((x, -1.9, 3.3), (0, .2, .9), 190, 22, .4, r) for x, r in ((-1.3, "#FFE08A"), (1.3, "#8AD8FF"))]
    y = Yapi()
    for i in range(9):                                            # arkada parlayan ampuller
        for j in range(5):
            y.kure(.040, m_plastik("ampul", "#FFE9A0", .3, isima=1.0), c=(-1.5 + .375 * i, 2.15, .5 + .52 * j), nu=8, nv=12)
    y.nesne("ampul", 60)
    m = Muz(.56, gozluk=True)
    K = Patlama(konfeti_mesh(RENKLER, .024), 80, (0, .9, 1.2), (1.4, 2.8), (0, -.1, 1), 1.2, 2.0, 1.5, sure=1.1)
    I = Patlama([kivilcim_mesh(.014, "#FFFFFF", 1.2)], 14, (.17, -.35, 1.12), (.3, .9), (0, -.4, .4), 1.2, .2, 2, sure=.5)
    c = Kamera(35)

    def kare(t):
        g = gecis(t, .0, .30)
        for o, s in L:
            o.location, o.scale = (s * 1.25 * g, 0, 0), (1 - .45 * g, 1, 1)
        s = math.sin(TAU * 2.3 * t)
        d = gecis(t, .30, .42)
        m.kok.location = (.0, .15, .02)
        m.ayarla(t, sag=(.92, -.45, .55 + .55 * d + .12 * s), sol=(-.62 + .10 * d, -.55, -.05 + .08 * s), ps="isaret", pg="yumruk", egik=.12 * s, z=.05 * abs(s), don=(1 - g) * 1.2, acik=1.0, gul=1.0, agiz=.35 + .3 * abs(math.sin(9 * t)), kas=.6)
        for i, q in enumerate(SP):
            q.location.x = (-1.3, 1.3)[i] + .3 * math.sin(6 * t + 2 * i)
        K.ayarla(t - .22)
        I.ayarla((t - .46) % .60 if t > .46 else -1)
        p = yumusat(t / sure)
        c.bak(np.array([.06 - .12 * p, -3.10 + .26 * p, 1.08]) + el_titremesi(t, .006), (0, 0, .82))
    return kare


def c_uzumsu(sure):
    """Üzüm salkımı muza sarılıyor: kuzenmişler! Yandan çilek şaşkınlıkla giriyor."""
    stud("#7ACB4A", "#8ADA5A", 1.0, zemin="#66B53A")
    m, u, c1 = Muz(.44, gozluk=True), Uzum(.34), Cilek(.27)
    H = [nes("kalp", kalp3(.11, r).data) for r in ("#FF2E5A", "#FF6A9A", "#FF2E5A", "#FFFFFF")]
    for o in list(bpy.data.objects):
        if o.name.startswith("kalp3") or (o.type == "MESH" and o not in H and o.name.startswith("kalp") and o.data in [h.data for h in H]):
            o.location = (0, 0, -9)
    K = Patlama(konfeti_mesh(RENKLER, .022), 90, (.1, .8, 1.35), (1.2, 2.8), (0, 0, 1), 1.2, 2.0, 1.5, sure=1.3)
    c = Kamera(35)
    T = .28

    def kare(t):
        g = gecis(t, .0, T)
        s = math.sin(TAU * 2.2 * t)
        ks = math.exp(-11 * max(0, t - T)) * (t > T)
        m.kok.location = (-.10 + .02 * ks, .10, .02)
        m.ayarla(t, sag=(.95, .42, .30), sol=(-.72, -.40, .72 + .20 * s), ps="acik", pg="acik", egik=.10 + .05 * s, z=.03 * abs(s), acik=1.0, gul=1.0, agiz=.4 + .25 * abs(s), kas=.6)
        u.kok.location = (1.25 - .80 * g, -.02, .02 + .10 * math.sin(math.pi * g))
        u.ayarla(t, sol=(-1.02, -.80, -.42), sag=(1.05, -.4, .8 + .25 * s), ez=.18 * ks, egik=-.12 * g + .05 * s, z=.03 * abs(s), acik=.35 + .75 * (1 - gecis(t, T, T + .1)) + .1, bak=(-.8, .2), gul=1.0, agiz=.55, kas=.7)
        for i, o in enumerate(H):
            q = (t - T - .16 * i)
            v = (q * .85) % 1.0 if q > 0 else 0
            o.location, o.scale, o.rotation_euler = (.20 + (.0, .22, -.20, .12)[i] + .05 * math.sin(7 * v + i), -.10, 1.28 + .42 * v), (max(1e-4, math.sin(math.pi * v) * 1.1 if q > 0 else 0),) * 3, (0, .3 * math.sin(6 * v), 0)
        e = zipla(t - .78, .32) if t > .78 else 0
        c1.kok.location, c1.kok.rotation_euler = (-1.25 + .67 * e, -.42, .02), (0, .14 * e, 0)
        c1.ayarla(t, sag=(1.0, -.75, .15 + .1 * s), sol=(-1.0, -.75, .15 - .1 * s), acik=1.45, bak=(.7, .6), gul=-.8, agiz=.75, kas=1.0)
        K.ayarla(t - T)
        p = yumusat(t / sure)
        c.bak(np.array([.08 - .14 * p, -3.10 + .16 * p, 1.05]) + el_titremesi(t, .006), (.02, 0, .70))
    return kare


CEKIM = {k[2:]: v for k, v in list(globals().items()) if k.startswith("c_")}
if __name__ == "__main__":
    main(CEKIM)
