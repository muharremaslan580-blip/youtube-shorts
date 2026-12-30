"""'Göbeklitepe piramitlerden eski' videosunun çekimleri: dede dikilitaş ile bebek piramit, doğum günü pastaları, taştan canlanan tilki ve yılanlar. Komut düzeni cekimler.py ile aynı."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from antik import (Ates, TasKol, Yilan, alevleri_oynat, avci_takimi, basak, bozkir, dikilitas, m_kirec, mizrak, pasta, piramit, tas_halka, tas_yuz, tilki, zurafa)  # noqa: E402
from canli import Hayvan  # noqa: E402
from cekimler import main  # noqa: E402
from ev import Kisi  # noqa: E402
from kutuphane import _yalniz_kamera, kumas, lamba, oda_havasi, yumusat  # noqa: E402
from londra import pantolon  # noqa: E402
from okyanus import kok, toz_mesh  # noqa: E402
from ortak import Patlama, Ucusan, gecis, gunes, hale, kivilcim_mesh, konfeti_mesh, m_plastik, m_resim, resimli, yazi3, zipla  # noqa: E402
from sahne import Kamera, alan_isigi, el_titremesi  # noqa: E402
from varlik import _ara, _dag  # noqa: E402
from yapi import TAU, Yapi, ekle, malzeme, rot, srgb, tas  # noqa: E402

ON = -math.pi / 2
YESIL = "#A9AC52"                                               # baharda bozkır
SAPLAR = ("#2B1C12", "#3A2414", "#1C1512")


def gok(ad, guc=.95, y=48, z=12, en=62):
    g = resimli("gok", en, en * 1400 / 1100, m_resim(ad, 1, isima=guc))
    g.location = (0, y, z)
    return _yalniz_kamera(g)


def hava(ne="gun"):
    if ne == "gun":
        oda_havasi("#BFDFFA", .62, "#DDEBF2", .003, .16)
        gok("bozkir_gun", 1.0)
        gunes((.55, .70, -.72), 3.4, "#FFF0D2")
    elif ne == "aksam":
        oda_havasi("#8E78C8", .50, "#FF9D62", .008, .45)
        gok("bozkir_aksam", 1.05)
        gunes((.75, .42, -.36), 3.6, "#FFAE66", .03)
    else:
        oda_havasi("#4C62B8", .34, "#1B2A5E", .008, .4)
        gok("bozkir_gece", 1.15)
        gunes((.45, .75, -.62), .95, "#9DB8FF", .03)


def avci(yer, olcek, poz, don=ON, renk="#8A5A34", sac=SAPLAR[0], bant="#B5452E", biyik=None, kurk="#C9A877"):
    k = Kisi(yer, don, olcek, poz, giysi=kumas(renk, .8), sac=sac, biyik=biyik, ek=avci_takimi(renk, kurk, True, sac, bant), etek=False)
    pantolon("#B87C54", "#5A3A22").parent = k.o
    return k


def kirp(t, f=0.0, ara=1.7):
    p = (t + f) % ara
    return 1 - max(0, 1 - abs(p - ara / 2) / .07)


def bebek_piramit(en=.80, h=.60):
    p = piramit(en, h, 7)
    y = Yapi()                                                   # tepedeki tek tutam saç
    a = np.linspace(0, 1.6 * TAU, 34)
    y.boru(np.stack([.020 * a / 3 * np.cos(a), .010 * np.sin(a), h - .01 + .012 * a + .02 * np.sin(a)], -1), np.linspace(.012, .004, 34), malzeme("tutam", srgb("#7A4A1E"), .7), n=8)
    y.nesne("tutam", 60).parent = p
    yz = tas_yuz(p, .285 * h / .6, -.235 * en / .8, .088 * en / .8, "#E3BE74", egim=.42, emzik="#FF5C8A", yanak="#FF9A7A", kas_renk="#8A5A22")
    return p, yz


def baston(h=.78):
    y = Yapi()
    a = np.linspace(0, math.pi, 12)
    y.boru(np.concatenate([[[0, 0, 0], [0, 0, h * .5], [0, 0, h]], np.stack([-.075 + .075 * np.cos(a), 0 * a, h + .075 * np.sin(a)], -1)[1:]]), .022, malzeme("baston", srgb("#7A4420"), .45, kat=.4, leke=.3), n=12)
    return y.nesne("baston", 50)


def dede(h=1.75, r=.098):
    """Yaşlı dikilitaş: beyaz bıyık ve kaş, altın gözlük, taş kollar."""
    o = dikilitas(h, "#EADCC0")
    s = h / 5.5
    yz = tas_yuz(o, 5.03 * s, -.26 * s - .012, r, kas_renk="#FAF6EC", biyik="#FAF6EC", gozluk="#FFC22E")
    return o, yz, TasKol(o, .042 * h / 1.75), s


# ---------------------------------------------------------------- açılış
def c_kanca(sure):
    """Bastonlu dede dikilitaş, emzikli bebek piramidin başını okşuyor."""
    hava("gun")
    bozkir(ot=40, duz=2.4, renk=YESIL)
    o, yz, kol, s = dede()
    o.location = (-.30, .10, 0)
    b = baston(.80)
    p, py = bebek_piramit(.80, .60)
    p.location = (.42, -.12, .66)
    y = Yapi()
    y.kutu((-.02, -.60, 0), (.90, .34, .66), m_kirec("#C7AC7E"), .05)
    y.nesne("kaide", 30)
    pr = Patlama([kivilcim_mesh(.012, "#FFE27A", 2.0)], 26, (.42, -.25, 1.30), (.6, 1.6), (0, -.4, 1), 1.0, 1.4, 1.8, sure=.7)
    alan_isigi((-1.6, -2.8, 2.4), (0, 0, 1.0), 70, 1.2, "#FFF4E0")
    alan_isigi((1.8, -1.6, 1.0), (.3, 0, .6), 26, .8, "#FFE2B0")
    c = Kamera(35)

    def kare(t):
        w = .5 + .5 * math.sin(9.5 * t)
        o.rotation_euler = (0, .030 * math.sin(4.7 * t), 0)
        yz(1.0 * kirp(t, .35), (.55 + .1 * math.sin(3 * t), -.45), .9, 0, .3 + .5 * gecis(t, .5, .8))
        kol.ayarla([((.17, -.02, 1.22), (.68, -.18, 1.36 + .035 * w), (.02, -.06, .08)), ((-.17, -.02, 1.22), (-.40, -.20, .84), (-.09, -.03, -.05))])
        b.location = (-.30 - .37, -.12, .0)
        q = 1 + .05 * math.sin(19 * t) * math.exp(-1.2 * (t % .66))
        p.scale = (2 - q, 2 - q, q * (1 - .03 * (1 - w)))
        p.rotation_euler = (0, 0, .05 * math.sin(6 * t))
        py(1.15 * kirp(t, 1.2, 1.3), (-.45, .65), 1.0, 0, .8)
        pr.ayarla(t - .45)
        k = yumusat(t / sure)
        c.bak(np.array([.05 - .12 * k, -3.22 + .30 * k, 1.20]) + el_titremesi(t, .008), (.05, 0, 1.14 - .02 * k))
    return kare


# ---------------------------------------------------------------- pastalar
def c_pasta(sure):
    """11.500 yaşındaki dedenin kat kat pastası, 4.500 yaşındaki bebeğin küçük pastası."""
    hava("aksam")
    bozkir(ot=14, duz=3)
    o, yz, kol, s = dede()
    o.location = (-.36, .62, 0)
    p, py = bebek_piramit(.66, .48)
    y = Yapi()
    y.kutu((-.95, -.42, 0), (.18, .22, .40), m_kirec("#C7AC7E"), .03)
    y.kutu((.20, -.36, 0), (.86, .56, .50), m_kirec("#BFA070"), .03)
    y.nesne("masa", 30)
    p.location = (.50, .24, .66)
    y = Yapi()
    y.kutu((.17, -.06, 0), (.84, .58, .66), m_kirec("#C7AC7E"), .03)
    y.nesne("masa2", 30)
    a, al, za = pasta(((.40, .20), (.30, .18), (.20, .15)), (15, 9, 7), mumb=.115)
    a.location = (-.37, -.06, .40)
    b, bl, zb = pasta(((.165, .125),), (4,), ("#A8E6FF",), .085)
    b.location = (.50, -.20, .50)
    for m, e, yer, renk in (("11.500", .185, (-.37, -.50, .640), "#E8283C"), ("4.500", .120, (.50, -.42, .575), "#1668D8")):
        n = yazi3(m, e, m_plastik("yas" + renk, renk, .3, isima=.45), .04, .007, kenar=m_plastik("yas_kenar", "#FFFFFF", .4, isima=.2))
        n.location = yer
    L = [lamba((-.37, -.40, 1.15), 9, "#FFB45E", .10), lamba((.50, -.44, .86), 3, "#FFB45E", .06)]
    kf = Ucusan(konfeti_mesh(b=.022), 60, (0, .1, 1.2), (.95, .7, 1.2), (.7, 1.4), .55, 5, 1.0, True, -1)
    alan_isigi((-1.4, -2.8, 2.6), (0, 0, 1.0), 62, 1.2, "#FFE2C0")
    alan_isigi((1.9, -1.4, 1.6), (.4, 0, .8), 26, .8, "#C9B8FF")
    c = Kamera(35)

    def kare(t):
        o.rotation_euler = (0, .045 * math.sin(6.5 * t), 0)
        yz(1.0 * kirp(t, .2), (.1, -.35), 1.0, .55 + .25 * math.sin(11 * t), .7)
        kol.ayarla([((.17, -.02, 1.22), (.36, -.10, 1.52 + .05 * math.sin(13 * t)), (.12, -.03, -.06)), ((-.17, -.02, 1.22), (-.38, -.10, 1.52 + .05 * math.sin(13 * t + 2)), (-.12, -.03, -.06))])
        p.scale = (1, 1, 1 + .05 * math.sin(14 * t))
        py(1.35, (-.75, .35), 1.0, 0, 1.0)
        alevleri_oynat(al, t)
        alevleri_oynat(bl, t)
        for l, g, f in zip(L, (9, 3), (0, 2)):
            l.data.energy = g * (1 + .16 * math.sin(17 * t + f) + .1 * math.sin(31 * t))
        kf.ayarla(t)
        k = yumusat(t / sure)
        c.bak(np.array([.02 + .06 * k, -3.05 + .22 * k, 1.16]) + el_titremesi(t, .008), (.0, 0, .90))
    return kare


# ---------------------------------------------------------------- yapı
def alan(n=8, R=4.4, b1=3.0, b2=4.7, a0=.2):
    """Taş halka ve içindeki dikilitaşlar."""
    tas_halka(R, 1.35, a0, a0 + TAU * .93, .60, 2)
    tas_halka(R + 1.5, .95, 1.1, 1.1 + TAU * .75, .55, 5)
    P = []
    for i in range(n):
        a = a0 + .32 + TAU * .93 * i / n
        o = dikilitas(b1 * (1 + .10 * math.sin(3 * i)), "#D2B688" if i % 2 else "#DCC49A", kol=False)
        o.location, o.rotation_euler = ((R - .55) * math.cos(a), (R - .55) * math.sin(a), 0), (0, 0, a + math.pi / 2)
        P.append(o)
    for x in (-1.15, 1.15):
        o = dikilitas(b2, "#E2CBA2", kol=True)
        o.location, o.rotation_euler = (x, .1, 0), (0, 0, .35 * (1 if x < 0 else -1))
        P.append(o)
    return P


def c_urfa(sure):
    """Gün batımında tepeden Göbeklitepe."""
    hava("aksam")
    g = next(o for o in bpy.data.objects if o.name.startswith("gok"))      # kamera sağa baktığı için gök de ona dönsün
    g.location, g.rotation_euler.z = (12.5, 45.3, 12), -.27
    bozkir(140, -34, 60, 1.1, 4, "#C99A58", 8.5)
    alan()
    ks = Ucusan([kivilcim_mesh(.030, "#FFD9A0", 1.6)], 40, (0, -2, 2.6), (7, 6, 3.0), (.5, 1.3), .30, 4, 0, True)
    kus = []                                                     # uzakta süzülen kuşlar
    for i in range(5):
        o = ekle(bpy.data.objects.new("kus", bpy.data.meshes.new("kus")))
        kus.append((o, i))
    c = Kamera(35)

    def kare(t):
        ks.ayarla(t)
        for o, i in kus:
            y, q = Yapi(), .45 + .55 * math.sin(11 * t + 1.7 * i)
            for s in (1, -1):
                y.boru(np.array([[0, 0, 0], [.34 * s, 0, .20 * q], [.80 * s, 0, .02 - .10 * (1 - q)]]), [.060, .050, .010], malzeme("kus", srgb("#3A2338"), .9), n=6, basik=.5)
            e, o.data = o.data, y.mesh("kus", 0)
            bpy.data.meshes.remove(e)
            o.location = (-6.5 + 1.25 * i + 2.0 * t, 16 + .6 * (i % 2), 9.0 + .55 * abs(i - 2) - .2 * t)
        k = yumusat(t / sure)
        a = -.42 + .30 * k
        c.bak(np.array([15.0 * math.sin(a), -15.0 * math.cos(a), 6.6 - 1.4 * k]) + el_titremesi(t, .02), (0, .3, 1.55))
    return kare


# ---------------------------------------------------------------- inşa
def c_yil(sure):
    """Yıldızlı gecede dev taş iplerle dikiliyor; yerine oturunca toz kalkıyor."""
    hava("gece")
    bozkir(90, -14, 44, .8, 6, "#8E7A5C", 6)
    DIK = sure * .60
    H = 2.65
    o = dikilitas(H, "#E2CBA2", kol=True)
    o.location = (-.62, .5, 0)
    yan = dikilitas(2.3, "#CDB183")
    yan.location, yan.rotation_euler = (1.75, 4.2, 0), (0, 0, -.5)
    yan2 = dikilitas(2.5, "#CDB183")
    yan2.location, yan2.rotation_euler = (-2.0, 4.8, 0), (0, 0, .6)
    d = tas_halka(6.0, 1.0, .9, 2.4, .6, 3)
    d.location = (0, -.6, 0)
    ates = Ates((.10, -1.15, 0), .72, 120)
    ip = ekle(bpy.data.objects.new("ip", bpy.data.meshes.new("ip")))
    kisi = []
    for i, (x, y_, f) in enumerate(((.62, .30, 0), (1.22, .62, 1.1))):
        def poz(t, f=f):
            c_ = 1 - gecis(t, DIK, DIK + .1)
            z = math.sin(7.5 * t + f) * c_
            s = 1 - c_
            return dict(eller=((.42 - .10 * z * c_, .08, 1.22 + .50 * s), (.36 - .10 * z * c_, -.08, 1.26 + .46 * s)), egim=-.20 * c_ - .08 * z, goz=1.0 + .3 * s, agiz=.25 * c_ + .75 * s, gul=-.4 * c_ + 1.0 * s, kas=.3 + .5 * s, bas=(.35 * s, 0), bak=(0, .3))
        kisi.append(avci((x, y_, 0), .92, poz, math.pi, ("#8A5A34", "#6E4A2E")[i], SAPLAR[i], ("#B5452E", "#2F7F86")[i], [None, "#3A2414"][i]))
    tz = Patlama([toz_mesh(.26, "#FFBE82", .40)], 26, (-.62, .2, .1), (1.0, 3.0), (0, -.35, .25), 1.2, .2, 2.6, sure=1.2)
    ts = Patlama([kivilcim_mesh(.012, "#FFD08A", 1.8)], 40, (-.62, .1, .2), (1.4, 3.4), (0, -.3, 1), 1.1, 5.0, 1.0, sure=.9)
    yl = Ucusan([kivilcim_mesh(.008, "#FF9A3E", 3.0)], 26, (.10, -1.15, .9), (.35, .3, 1.1), (.6, 1.4), .7, 3, .4)
    alan_isigi((-2.2, -3.4, 3.4), (0, .4, 1.2), 120, 1.6, "#FFC58A")
    alan_isigi((2.6, 1.0, 3.6), (0, .4, 1.4), 90, 1.4, "#9DB8FF")
    c = Kamera(35)

    def kare(t):
        q = min(1, t / DIK)
        a = .66 * (1 - q ** 1.25) + .012 * math.sin(16 * t) * (1 - q)
        u = t - DIK
        if u > 0:
            a = -.030 * math.exp(-6 * u) * math.sin(26 * u)
        o.rotation_euler = (0, -a, 0)
        ates.ayarla(t)
        for k in kisi:
            k.ayarla(t)
        M = tas(-.62, .5, 0) @ rot("Y", -a)
        b = (M @ np.array([.40, -.05, H * .93, 1]))[:3]
        y, m = Yapi(), malzeme("halat", srgb("#D8B878"), .9, kabart=(120, .8))
        if u < .05:
            for k, (x, yy) in zip(kisi, ((.62, .30), (1.22, .62))):
                e = np.array([x - .39 * .92, yy, 1.24 * .92])
                P = _ara([b, (b + e) / 2 - [0, 0, .05 + .03 * math.sin(20 * t)], e, e + [.35, .02, -.25], e + [.5, .02, -1.05]], 6)
                y.boru(P, .017, m, n=8)
        else:
            y.boru(_ara([b, b + [.06, 0, -.6], b + [.10, -.02, -1.4], b + [.3, -.05, -2.3]], 6), .017, m, n=8)
        e, ip.data = ip.data, y.mesh("ip", 60)
        bpy.data.meshes.remove(e)
        tz.ayarla(u)
        ts.ayarla(u)
        yl.ayarla(t)
        s = math.exp(-8 * u) if u > 0 else 0
        k = yumusat(t / sure)
        c.bak(np.array([.30 - .25 * k, -4.9 + .45 * k, 1.75]) + el_titremesi(t, .010) + [.03 * s * math.sin(70 * u), 0, .03 * s * math.sin(83 * u)], (.02, .4, 1.72))
    return kare


# ---------------------------------------------------------------- boy ölçüşmesi
def c_boy(sure):
    """Zürafa taşla boy ölçüşüyor; taş kazanıyor."""
    hava("gun")
    bozkir(110, -16, 50, .8, 9, YESIL, 7)
    H = 5.6
    o = dikilitas(H, "#EADCC0")
    o.location = (-.98, .2, 0)
    yz = tas_yuz(o, 5.03 * H / 5.5, -.29, .25, "#EADCC0")

    def poz(t):
        k = gecis(t, .62, .86)
        return dict(kafa=(.30 - .55 * k, .05 - .40 * k, .06 * math.sin(5 * t)), agiz=.05 + .75 * k, goz_=1.0 + .42 * k, bak=(.2 * (1 - k), .1 + .8 * k), kas=.2 + .8 * k, gul=.9 - 1.3 * k, cigne=math.sin(16 * t) * (1 - k), kulak=.3 * math.sin(9 * t))
    z = Hayvan(zurafa, (1.0, -1.1, 0), ON - .62, 1.28, poz, adim=.036)
    y = Yapi()                                                  # metre
    m = m_plastik("metre", "#FFC22E", .5)
    y.kutu((-2.02, -.02, 0), (-1.76, .04, 5.62), m, .012)
    kr = m_plastik("metre_c", "#2A1B12", .6)
    for i in range(57):
        L = .15 if i % 10 == 0 else .10 if i % 5 == 0 else .06
        y.kutu((-1.76 - L, -.035, .1 * i - .008), (-1.762, -.015, .1 * i + .008), kr, .001)
    y.nesne("metre", 30)
    for i in range(1, 6):
        n = yazi3(str(i), .17, kr, .02, .002)
        n.location = (-1.945, -.035, i)
    tr = Patlama([kivilcim_mesh(.030, "#FFE27A", 2.0)], 30, (-.98, -.5, 5.6), (1.0, 2.6), (0, -.4, 1), 1.2, 2.0, 1.4, sure=.9)
    alan_isigi((-2.6, -6.0, 6.5), (0, 0, 4.2), 330, 2.2, "#FFF4E0")
    c = Kamera(35)

    def kare(t):
        k = 1 - (1 - gecis(t, 0, .55)) ** 2
        z.kok.location = (1.08, -1.1, -1.42 - 2.2 * (1 - k) + .03 * math.sin(6 * t))
        z.ayarla(t)
        yz(1.0 * kirp(t, .1), (.75, -.15 + .1 * math.sin(4 * t)), 1.0 if t < .8 else 1.2, .0 if t < .75 else .45, .9)
        o.scale = (1, 1, 1 + .012 * math.sin(16 * (t - .7)) * math.exp(-3 * max(0, t - .7)) * (t > .7))
        tr.ayarla(t - .72)
        w = yumusat(t / sure)
        c.bak(np.array([.15 - .2 * w, -7.7 + .5 * w, 3.7]) + el_titremesi(t, .012), (-.06, 0, 4.02))
    return kare


# ---------------------------------------------------------------- kabartmalar
def _tas_yuzey(renk="#DCC49A", h=5.6):
    o = dikilitas(h, renk)
    o.location = (0, .26 * h / 5.5, 0)                          # ön yüz y=0
    return o


def cakil_mesh(r=.022, renk="#CDB183"):
    y = Yapi()
    y.kutu((-r, -r * .8, -r * .6), (r, r * .8, r * .6), m_kirec(renk, .3), r * .3)
    return y.mesh("cakil", 30)


def c_tilki(sure):
    """Taştaki tilki canlanıp kuyruğunu sallıyor, sıçrıyor."""
    hava("aksam")
    bozkir(90, -8, 44, .8, 2, "#C99A58", 5)
    _tas_yuzey()
    k, ky, gz = tilki(.94, "#EBD3A6", .13)
    k.rotation_euler = (0, 0, 0)
    CAN = .30
    ck = Patlama([cakil_mesh(.020), cakil_mesh(.012, "#EBD3A6")], 40, (0, -.10, 2.95), (.5, 1.6), (0, -1, .3), 1.4, 5.0, .6, sure=.9)
    alan_isigi((-1.7, -1.5, 3.9), (0, 0, 2.9), 84, .5, "#FFC98A")
    alan_isigi((1.6, -2.2, 2.6), (0, 0, 2.9), 14, 1.0, "#B9A2FF")
    c = Kamera(35)

    def kare(t):
        u = max(0, t - CAN)
        g = gecis(t, CAN, CAN + .12)
        z = zipla(u, .40, 1.9) if u > 0 else 0
        h = .13 * abs(math.sin(8.2 * u)) * (u > 0)
        k.location = (-.47 + .03 * g, -.045 - .05 * g, 2.64 + h)
        k.rotation_euler = (0, -.10 * math.sin(16.4 * u) * g, 0)
        ky.rotation_euler = (0, (.16 + .42 * math.sin(21 * u)) * g, 0)
        gz.scale = (1, 1, 1)
        ck.ayarla(t - CAN)
        w = yumusat(t / sure)
        c.bak(np.array([-.12 + .20 * w, -2.35 + .16 * w, 2.86]) + el_titremesi(t, .006), (0, 0, 2.86))
    return kare


def c_yilan(sure):
    """Yılanlar taşın üstünden aşağı süzülüyor."""
    hava("gece")
    bozkir(90, -8, 44, .8, 2, "#8E7A5C", 5)
    _tas_yuzey("#D2B688")
    Y = []
    for i, x in enumerate((-.42, -.14, .14, .42)):
        q = Yilan(x, 4.02 + .05 * (i % 2), 1.22 - .13 * (i % 2), .046, 1.7 * i, "#EBD3A6", 1.0)
        q.o.location = (0, -.030, 0)
        Y.append((q, .02 + .13 * i))
    lm = lamba((-.95, -.95, 3.2), 26, "#FF9A4A", .06)
    alan_isigi((1.5, -2.0, 3.9), (0, 0, 2.9), 26, .8, "#8FB0FF")
    ck = Ucusan([cakil_mesh(.010)], 20, (0, -.10, 2.7), (.5, .1, .8), (.6, 1.3), .9, 5, 1.0, False, -1)
    c = Kamera(35)

    def kare(t):
        for q, f in Y:
            q.ayarla(t, float(yumusat((t - f) / .75)) if t > f else .02)
        lm.data.energy = 26 * (1 + .18 * math.sin(17 * t) + .1 * math.sin(31 * t))
        ck.ayarla(t)
        w = yumusat(t / sure)
        c.bak(np.array([.20 - .30 * w, -2.45 + .30 * w, 2.96]) + el_titremesi(t, .006), (0, 0, 2.98 - .04 * w))
    return kare


# ---------------------------------------------------------------- tarım yok
def soru_isareti(boy, renk="#FFC22E"):
    return yazi3("?", boy, m_plastik("soru" + renk, renk, .3, isima=.35), .06, .010, kenar=m_plastik("soru_k", "#C9660E", .4))


def c_bugday(sure):
    """Avcı buğday başağına şaşkın şaşkın bakıyor."""
    hava("gun")
    bozkir(ot=60, duz=2.6, renk=YESIL)
    r = np.random.default_rng(4)
    ms = basak(.85)
    for i in range(46):                                         # yabani buğdaylar
        o = ms if i == 0 else ekle(bpy.data.objects.new("b", ms.data))
        a = r.uniform(-1, 1)
        o.location, o.rotation_euler, o.scale = (1.9 * a, r.uniform(.8, 3.2), -.05), (r.uniform(-.15, .15), r.uniform(-.15, .15), r.uniform(0, TAU)), (r.uniform(.9, 1.35),) * 3
    el = basak(.42)

    def poz(t):
        k = gecis(t, .55, .75)
        return dict(eller=((.40, .06 + .10 * k, 1.42), (.14 + .06 * (1 - k), -.20 - .02 * k, 1.20 + .62 * k + .03 * math.sin(26 * t) * k)), goz=1.05 + .15 * math.sin(3 * t), bak=(.45, -.10 - .15 * math.sin(4 * t)), agiz=.0 + .22 * k, gul=-.55, kas=.9, bas=(.10 + .16 * math.sin(3.4 * t), .02), egim=.03)
    a = avci((0, 0, 0), 1.0, poz)
    S = [(soru_isareti(b), x, z, f) for b, x, z, f in ((.24, -.40, 1.86, .30), (.18, .42, 1.90, .50), (.15, -.60, 1.62, .68))]
    alan_isigi((-1.5, -2.6, 2.6), (0, 0, 1.5), 72, 1.1, "#FFF4E0")
    c = Kamera(35)

    def kare(t):
        a.ayarla(t)
        k = gecis(t, .55, .75)
        el.location, el.rotation_euler = (.06 + .10 * k, -.44, 1.36), (.12, .10 + .12 * math.sin(5 * t), .25 * math.sin(4 * t))
        for o, x, z, f in S:
            q = zipla(t - f) if t > f else 0
            o.location, o.scale = (x, -.25, z + .02 * math.sin(6 * t + f)), (max(1e-4, q),) * 3
            o.rotation_euler = (0, .18 * math.sin(4 * t + 5 * f), 0)
        w = yumusat(t / sure)
        c.bak(np.array([.08 - .14 * w, -2.25 + .18 * w, 1.52]) + el_titremesi(t, .007), (0, 0, 1.47))
    return kare


# ---------------------------------------------------------------- avcılar dikti
def c_avci(sure):
    """Avcılar diktikleri taşın çevresinde zıplıyor; taş da gülüyor."""
    hava("aksam")
    bozkir(90, -10, 44, .8, 7, "#C99A58", 5, 20)
    H = 2.75
    o = dikilitas(H, "#E2CBA2")
    o.location = (0, .95, 0)
    yz = tas_yuz(o, 5.03 * H / 5.5, -.14, .135, "#E2CBA2", yanak="#FF9A6A")
    d = tas_halka(4.2, 1.0, .8, 2.35, .55, 3)
    d.location = (0, .4, 0)
    for x, f in ((-2.0, .5), (2.0, -.5)):
        q = dikilitas(2.4, "#D2B688")
        q.location, q.rotation_euler = (x, 3.2, 0), (0, 0, f)
    K = []
    for i, (x, y_, s, f) in enumerate(((-.54, .10, .95, 0), (.54, .10, .95, math.pi), (0, -.16, .80, 1.4))):
        sag = i != 1

        def poz(t, f=f, sag=sag, i=i):
            z = abs(math.sin(7.2 * t + f))
            m = (.30, (-.34 if sag else .34), 1.42 + .16 * z)
            u = (.16, (.36 if sag else -.36), 1.72 + .10 * z)
            if i == 2:
                m, u = (.18, -.34, 1.76 + .08 * z), (.18, .34, 1.76 + .08 * z)
            return dict(eller=(u, m) if sag else (m, u), goz=1.1 if z > .2 else .5, agiz=.55 + .35 * z, gul=1.0, kas=.7, bas=(.18 * math.sin(3.6 * t + f), .05), bak=(0, .1))
        k = avci((x, y_, 0), s, poz, ON, ("#8A5A34", "#6E4A2E", "#A06A3A")[i], SAPLAR[i], ("#B5452E", "#2F7F86", "#E0A12E")[i], ["#2B1C12", None, None][i])
        mz = None
        if i < 2:
            mz = mizrak(1.75)
        K.append((k, mz, x, y_, s, f, sag))
    yl = Ucusan([kivilcim_mesh(.010, "#FFC46A", 2.4)], 46, (0, .5, 1.4), (1.5, .9, 1.7), (.6, 1.5), .45, 3, .4)
    pt = Patlama(konfeti_mesh(("#FFC93C", "#FF7A3C", "#FFF1C9", "#D9483B"), .026), 70, (0, .5, 2.95), (1.0, 2.8), (0, -.3, 1), 1.5, 1.6, 1.3, sure=2.2)
    alan_isigi((-1.8, -3.0, 2.8), (0, 0, 1.3), 120, 1.3, "#FFD9A8")
    alan_isigi((2.2, -1.8, 1.6), (0, 0, 1.2), 36, .9, "#C9B0FF")
    c = Kamera(35)

    def kare(t):
        for k, mz, x, y_, s, f, sag in K:
            z = abs(math.sin(7.2 * t + f))
            k.ayarla(t)
            h = .16 * z * s
            k.o.location = (x, y_, h)
            if mz:
                yl_ = -.34 if sag else .34
                mz.location = (x + yl_ * s, y_ - .34 * s, h + (1.42 + .16 * z - 1.05) * s)
                mz.rotation_euler = (0, (.10 + .10 * math.sin(3.6 * t + f)) * (-1 if sag else 1), 0)
        o.scale = (1, 1, 1 + .018 * math.sin(14.4 * t))
        yz(1.05 * kirp(t, .1, 1.5), (.25 * math.sin(3 * t), -.35), 1.0, .30 + .30 * abs(math.sin(7.2 * t)), .8)
        yl.ayarla(t)
        pt.ayarla(t - .52)
        w = yumusat(t / sure)
        c.bak(np.array([.16 - .30 * w, -3.72 + .26 * w, 1.66]) + el_titremesi(t, .009), (0, 0, 1.70))
    return kare


CEKIM = {k[2:]: v for k, v in list(globals().items()) if k.startswith("c_")}
if __name__ == "__main__":
    main(CEKIM)
