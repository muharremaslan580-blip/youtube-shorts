"""'600 yıldır okunamayan kitap' (Voynich El Yazması) videosunun çekimleri. Komut düzeni cekimler.py ile aynı.

    ../cache/bpy-venv/bin/python voynich.py kitap /tmp/on --sure 3 --kare 0,36,71 --gen 288
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cekimler import ara_deger, main, nesne  # noqa: E402
from mathutils import Matrix  # noqa: E402  (bpy yüklendikten sonra gelir)
from kutuphane import (Harfler, Kitap, Mum, adam, bitki3, buyutec, duzlem, hokka, huzme, huzme_koni, kalem, kapali_kitap, kesis, kumas, kutuphane, lamba,  # noqa: E402
                       m_huzme, m_isik, m_sayfa, masa, oda_havasi, sifre_makinesi, spot, yumusat)
from sahne import Kamera, alan_isigi, el_titremesi  # noqa: E402
from yapi import Yapi, m_altin, m_deri, m_tahta, malzeme, srgb  # noqa: E402

RNG = np.random.default_rng(1404)
Z = 0.95                     # masa üstü


def gece(guc=1.0, **kw):
    oda_havasi("#46567E", .55, "#15121A", .035, .75)
    kutuphane(guc, **kw)


def rahle(aci, z=1.10, y0=0.0):
    """Eğik kitap sehpası. Dönen: üstüne konacak kitabın (yer, eğim) değeri."""
    y, ah = Yapi(), m_tahta("rahle", "#8A5830", "#3F2210", puruz=.4, yag=.2)
    from yapi import rot, tas
    M = tas(0, y0, z) @ rot("X", aci)
    y.kutu((-.29, -.185, -.030), (.29, .195, -.012), ah, .004, M=M)
    y.kutu((-.29, -.200, -.030), (.29, -.183, .012), ah, .004, M=M)
    for s in (-1, 1):
        y.kutu((s * .20 - .015, y0 + .03, Z), (s * .20 + .015, y0 + .13, z - .03), ah, .004)
    y.nesne("rahle", 30)
    return (0, y0, z), aci


def dagit(liste):
    """Masadaki kapalı kitaplar: (x, y, z, dönüş, en, boy, kalınlık, renk)"""
    for x, y, z, d, e, b, k, r in liste:
        nesne("kitap_kapali", kapali_kitap(e, b, k, r), (x, y, Z + z), d)


def tomar(x, y, d, r=.022, b=.30):
    k = Yapi()
    m = malzeme("tomar", srgb("#DCC998"), .85, leke=.3, leke_olcek=18)
    u = np.linspace(0, 1, 40)
    a, R = u * 5 * math.pi, r * (.35 + .65 * u)
    k.izgara(np.stack([np.stack([np.full(40, q), R * np.cos(a), R * np.sin(a)], -1) for q in (-b / 2, b / 2)]), m)
    k.donel([(-.006, r * 1.03, r * 1.03), (.006, r * 1.03, r * 1.03)], malzeme("kurdele_k", srgb("#A3222B"), .5), n=26, M=__import__("yapi").rot("Y", math.pi / 2))
    o = k.nesne("tomar", 40)
    o.location, o.rotation_euler = (x, y, Z + r), (0, 0, d)


# ---------------------------------------------------------------- çekimler
def c_kitap(sure):
    """Açılış: sehpada açık kitap, sayfalardan parlak harfler yükseliyor."""
    gece(1.0)
    masa()
    yer, eg = rahle(.72, 1.10)
    k = Kitap("yildiz", "can")
    k.o.location, k.o.rotation_euler = yer, (eg, 0, 0)
    k.yaprak("mavi", "gok", .55, 1.25, 1.35)
    mum = [Mum((x, y, Z), b, g, faz=f, samdan=s) for x, y, b, g, f, s in ((-.40, .06, .15, 4.5, .4, .10), (.41, .05, .12, 4.5, 1.7, .13), (-.52, .30, .11, 3.0, 2.9, .20), (.55, .31, .16, 3.0, 4.1, .16))]
    dagit([(-.60, -.12, 0, .4, .20, .27, .05, "#6B2A22"), (.62, -.16, 0, -.5, .19, .26, .06, "#2C3E5C")])
    h = Harfler(54, (0, .02, 1.12), .19, 1.05, .022)
    isik = lamba((0, -.10, 1.36), 2.6, "#FFC860", .05)
    spot((-.7, -1.3, 2.6), (0, 0, 1.1), 70, 26, .8, "#FFE2B8", .12)
    hz = m_huzme("altin_huzme", "#FFC04A", .30, 1.3)
    for a in (-.35, 0, .35):
        huzme((0, .02, 1.11), (a * .7, .22, 2.15), .16, .80, hz, (1, a, 0))
    c = Kamera(27)

    def kare(t):
        k.ayarla(t)
        h.ayarla(t + 1)
        for m in mum:
            m.ayarla(t)
        isik.data.energy = 2.6 * (1 + .18 * math.sin(t * 6))
        p = t / max(sure, .1)
        r = .87 - .13 * float(yumusat(p * .9 + .05))
        a = .16 - .22 * p
        c.bak(np.array([r * math.sin(a), -r * math.cos(a), 1.30 - .03 * p]) + el_titremesi(t, .004), (0, 0, 1.145))
    return kare


def c_bulus(sure):
    """1912: şapkalı, gözlüklü sahaf Voynich kitabı sandıktan çıkarıp gösteriyor."""
    oda_havasi("#8C7B62", .60, "#3A2A18", .05, .75)
    kutuphane(.9, ay="#FFE3A8", cam=2.6, raf_isik="#FFC58A")
    masa()
    # sandık
    y, ah, al = Yapi(), m_tahta("sandik", "#7B4A26", "#311A0B", puruz=.5), m_altin()
    y.kutu((-.24, -.15, 0), (.24, .15, .20), ah, .006)
    y.kutu((-.215, -.125, .19), (.215, .125, .205), malzeme("ic", srgb("#1A0F08"), .9), .001)
    from yapi import rot, tas
    M = tas(0, .15, .20) @ rot("X", -1.75)
    y.kutu((-.24, -.30, 0), (.24, 0, .05), ah, .006, M=M)
    for x in (-.17, .17):
        y.kutu((x - .016, -.154, -.002), (x + .016, .154, .203), al, .002)
        y.kutu((x - .016, -.302, -.002), (x + .016, .002, .053), al, .002, M=M)
    s = y.nesne("sandik", 30)
    s.location, s.rotation_euler = (-.40, -.16, Z), (0, 0, .30)
    dagit([(.42, -.08, 0, .3, .21, .29, .06, "#5B1E2C"), (.41, -.07, .06, -.1, .19, .26, .05, "#2F4A3A"), (.43, -.08, .11, .5, .17, .23, .04, "#7A5426")])
    tomar(.16, -.30, .5)
    kw = dict(egim=.02, bas=(0, .06), govde="#35425F", sapka="#4A3A30", sac="#3A2618", gozluk="#17171A", papyon=True, kravat="#A5202E")
    e0 = np.array(((.38, .20, 1.05), (.38, -.20, 1.05)))
    m, uc = adam(e0, **kw)
    a = nesne("adam", m, (0, .52, 0), -math.pi / 2)
    k = Kitap("yildiz", "mavi", .018, .018)
    spot((-.9, -2.0, 1.75), (0, .3, 1.45), 170, 34, .8, "#FFE9CC", .20)
    alan_isigi((1.1, -1.2, 2.3), (0, .3, 1.4), 28, 1.0, "#FFDDA8")
    isik = lamba((0, -.12, 1.40), 1.2, "#FFD27A", .05)
    hz = m_huzme("gun_huzme", "#FFDFA0", .20, 1.1)
    for x in (-.35, .05, .42):
        huzme((x, 2.7, 2.9), (x * 1.6 - .5, .2, .5), .20, .75, hz)
    c = Kamera(35)

    def kare(t):
        p = float(yumusat((t + .25) / .95))
        e = e0 + np.array([.03 * p, 0, .16 * p + .006 * math.sin(t * 5)])
        V, uc = adam(e, yalniz_v=True, **kw)
        m.vertices.foreach_set("co", V.ravel())
        m.update()
        k.o.location = (0, .52 - e[0][0] - .055, e[0][2] + .085)
        k.o.rotation_euler = (1.32 - .10 * (1 - p), 0, .03 * math.sin(t * 2.2))
        isik.location[2] = e[0][2] + .10
        q = t / max(sure, .1)
        c.bak(np.array([.36 - .28 * q, -1.68 + .18 * q, 1.60]) + el_titremesi(t, .008), (.0, .15, 1.43))
    return kare


def katip_masasi(yazi=True):
    """Kâtibin masası: yükseltilmiş yazı altlığı, hokka, mumlar."""
    masa()
    y = Yapi()
    y.kutu((-.30, -.10, Z), (.30, .26, Z + .14), m_tahta("altlik", "#7A4C29", "#38200F", puruz=.45), .006)
    y.nesne("altlik", 30)
    mum = [Mum((x, yy, Z), b, g, faz=f, samdan=s) for x, yy, b, g, f, s in ((-.46, .10, .17, 6.5, .4, .16), (.47, .08, .13, 6.5, 1.7, .18), (-.62, .28, .13, 3.0, 2.9, .10), (.64, .30, .17, 3.0, 4.1, .10))]
    nesne("hokka", hokka(), (.25, .20, Z + .14))
    dagit([(-.62, -.18, 0, .3, .21, .29, .05, "#5B1E2C"), (-.61, -.17, .05, -.15, .19, .26, .04, "#7A5426"), (.60, -.20, 0, -.4, .20, .27, .06, "#2F4A3A")])
    tomar(.20, -.26, -.35)
    tomar(-.20, -.30, .25, .018, .24)
    return mum


def c_katip(sure):
    """15. yüzyıl: kukuletalı kâtip mum ışığında yazıyor."""
    gece(1.0)
    mum = katip_masasi()
    k = Kitap("yazi", "el", .016, .020)
    k.o.location, k.o.rotation_euler = (0, .085, Z + .142), (0, 0, math.pi)
    tuy = nesne("kalem", kalem())
    kw = dict(egim=.30, bas=(-.10, .20))

    def eller(t):
        s = (t * .9) % 1
        x = .02 + .11 * s                    # satır boyunca, kâtibe göre soldan sağa
        return ((.40, .17, Z + .185), (.40 + .008 * math.sin(t * 31), -.02 - x + .006 * math.sin(t * 23), Z + .200 + .004 * math.sin(t * 37)))
    m, uc = kesis(eller(0), **kw)
    a = nesne("kesis", m, (0, .54, 0), -math.pi / 2)
    spot((-1.0, -1.5, 2.5), (0, .3, 1.35), 55, 34, .8, "#FFD9A6", .15)
    hz = m_huzme("ay_huzme", "#7FA8FF", .16, 1.1)
    for x in (-.3, .15):
        huzme((x, 2.7, 2.6), (x * 1.5 + .5, .3, .5), .22, .8, hz)
    c = Kamera(35)

    def kare(t):
        e = eller(t)
        V, uc = kesis(e, yalniz_v=True, **kw)
        m.vertices.foreach_set("co", V.ravel())
        m.update()
        x, y, z = uc[1]
        tuy.location, tuy.rotation_euler = (y - .010, .54 - x - .040, z - .055), (.50 + .05 * math.sin(t * 31), .42 + .05 * math.sin(t * 23), .4)
        for n in mum:
            n.ayarla(t)
        q = t / max(sure, .1)
        c.bak(np.array([-.55 + .40 * q, -1.42 + .10 * q, 1.70 - .05 * q]) + el_titremesi(t, .006), (.0, .20, 1.37))
    return kare


def c_sayfa(sure):
    """Sayfalar rüzgârla hızla dönüyor."""
    gece(1.0)
    masa()
    yer, eg = rahle(.38, 1.08)
    k = Kitap("yazi", "yildiz", .020, .026)
    k.o.location, k.o.rotation_euler = yer, (eg, 0, 0)
    ad = ("mavi", "yazi", "el", "gok", "yildiz", "can")
    for i in range(16):
        k.yaprak(ad[i % 6], ad[(i * 5 + 1) % 6], -.34 + i * .135, .46, 1.1 + .25 * (i % 3))
    mum = [Mum((x, y, Z), b, g, faz=f, samdan=s) for x, y, b, g, f, s in ((-.42, .10, .15, 5, .4, .12), (.46, .16, .13, 5, 1.7, .10), (-.60, .33, .12, 3, 2.9, .20))]
    spot((.8, -1.3, 2.5), (0, 0, 1.1), 80, 28, .8, "#FFE2B8", .12)
    lamba((0, -.05, 1.42), 1.4, "#FFC860", .05)
    h = Harfler(26, (0, .05, 1.10), .20, .9, .020, 9)
    c = Kamera(30)

    def kare(t):
        k.ayarla(t)
        h.ayarla(t + 2)
        for m in mum:
            m.ayarla(t)
        q = t / max(sure, .1)
        a = .62 - .30 * q
        r = .92 - .06 * q
        c.bak(np.array([r * math.sin(a), -r * math.cos(a), 1.47 + .03 * q]) + el_titremesi(t, .006), (0, .01, 1.155))
    return kare


def c_yazi(sure):
    """Harflere yakın plan: üzerlerinden ışık dalgası geçiyor."""
    gece(1.0)
    masa()
    k = Kitap("iri", "yildiz", .022, .022, parla=("iri_ink", 3.2, -1))
    k.o.location = (0, 0, Z + .008)
    dal = next(m for m in k.o.data.materials if "iri" in m.name).node_tree.nodes["DALGA"].outputs[0]
    mum = [Mum((x, y, Z), b, g, faz=f) for x, y, b, g, f in ((-.30, .22, .13, 1.6, .4), (.30, .24, .15, 1.6, 1.7), (-.06, .36, .10, 1.0, 2.9))]
    spot((-.7, -.5, 1.9), (-.1, 0, .97), 15, 30, .8, "#FFD79C", .06)
    h = Harfler(22, (-.11, .06, Z + .03), .09, .32, .010, 4, hiz=.55)
    c = Kamera(30, diyafram=5.6)

    def kare(t):
        dal.default_value = -.05 + 1.9 * t / max(sure, .1)
        h.ayarla(t + 1)
        for m in mum:
            m.ayarla(t)
        q = float(yumusat(t / max(sure, .1) * .9 + .05))
        yer = np.array([-.150 + .055 * q, -.175 + .035 * q, Z + .150 - .012 * q])
        hd = np.array([-.118 + .02 * q, .005 + .035 * q, Z + .030])
        c.bak(yer + el_titremesi(t, .0008), hd, egik=.06 - .10 * q, net=float(np.linalg.norm(hd - yer)))
    return kare


def c_bitki(sure):
    """Sayfalardan hiçbir bitkiye benzemeyen bitkiler fışkırıyor."""
    gece(1.0)
    masa()
    y = Yapi()
    y.kutu((-.30, -.19, Z), (.30, .19, Z + .10), m_tahta("altlik", "#7A4C29", "#38200F", puruz=.45), .006)
    y.nesne("altlik", 30)
    k = Kitap("can", "el", .022, .022)
    k.o.location = (0, 0, Z + .108)
    z = Z + .108 + .020
    bk = []
    for i, (tur, x, yy, d, o, g) in enumerate(((0, .115, .02, .3, 1.02, .02), (4, -.125, .035, 0, .98, .30), (2, -.045, -.055, 2.7, .92, .62), (3, .185, -.075, 0, .85, .95), (1, .035, .100, .4, 1.05, 1.25), (3, -.195, -.085, 1, .66, 1.55))):
        bk.append((nesne("bitki", bitki3(tur), (x, yy, z), d), o, g, i * 1.7))
    mum = [Mum((x, y, Z), b, g, faz=f, samdan=s) for x, y, b, g, f, s in ((-.46, .06, .15, 5, .4, .10), (.47, .05, .12, 5, 1.7, .13), (-.60, .30, .11, 3, 2.9, .20), (.62, .31, .16, 3, 4.1, .16))]
    spot((-.8, -1.5, 2.6), (0, 0, 1.25), 95, 30, .8, "#FFE6C2", .12)
    yesil = lamba((0, -.12, 1.25), 2.0, "#5CFFD8", .06)
    h = Harfler(26, (0, .02, z), .20, .95, .018, 9)
    c = Kamera(33)

    def kare(t):
        for o, s, g, f in bk:
            p = float(np.clip((t - g) / .62, 0, 1))
            b = 1 + 2.2 * (p - 1) ** 3 + 1.2 * (p - 1) ** 2          # taşarak büyür
            o.scale = (max(1e-4, s * b * min(1, .35 + p)),) * 2 + (max(1e-4, s * b),)
            o.rotation_euler[0], o.rotation_euler[1] = .05 * math.sin(t * 2.6 + f), .06 * math.sin(t * 2.1 + 2 * f)
        h.ayarla(t + 1)
        for m in mum:
            m.ayarla(t)
        yesil.data.energy = 2.0 * float(yumusat(t / .8)) * (1 + .15 * math.sin(t * 5))
        q = t / max(sure, .1)
        a = -.30 + .52 * q
        r = 1.28 - .14 * q
        c.bak(np.array([r * math.sin(a), -r * math.cos(a), 1.50 + .04 * q]) + el_titremesi(t, .006), (0, 0, 1.275))
    return kare


# ---------------------------------------------------------------- 1940'lar: şifre çözücülerin odası
def ofis():
    oda_havasi("#76809A", .50, "#1B1A16", .035, .7)
    duzlem("zemin", (-3, 3), (-3, 2.2), 0, m_tahta("zemin2", "#5E4630", "#2C1D11"))
    duzlem("duvar", (-3, 3), 1.75, (0, 3.6), malzeme("boya_duvar", srgb("#7E8465"), .9, leke=.22, leke_olcek=1.1))
    y, ah = Yapi(), m_tahta("lambri", "#6A452A", "#321E10")
    for i in range(24):
        y.kutu((-3 + i * .25, 1.70, 0), (-3 + i * .25 + .242, 1.74, 1.12), ah, .006)
    y.kutu((-3, 1.68, 1.12), (3, 1.75, 1.17), ah, .006)
    for a, b in (((-1.06, 1.69, 1.29), (1.06, 1.74, 1.35)), ((-1.06, 1.69, 2.45), (1.06, 1.74, 2.51)), ((-1.06, 1.69, 1.29), (-1.0, 1.74, 2.51)), ((1.0, 1.69, 1.29), (1.06, 1.74, 2.51))):
        y.kutu(a, b, ah, .008)
    y.nesne("lambri", 30)
    duzlem("tahta", (-1.0, 1.0), 1.715, (1.35, 2.45), m_sayfa("tahta"))
    masa(-1.05, 1.05, -.40, .40)
    # sarkan lamba
    y = Yapi()
    ye, ic = malzeme("emaye", srgb("#1F5B45"), .25, kat=.6), malzeme("emaye_ic", srgb("#FFF3D8"), .5, isima=1.2)
    y.donel([(.16, .022, .022), (.13, .035, .035), (.10, .06, .06), (.02, .235, .235), (.0, .245, .245)], ye, n=48)
    y.donel([(.092, .058, .058), (.016, .230, .230), (.0, .243, .243)], ic, n=48)
    y.boru(np.array([[0, 0, .15], [0, 0, .8], [0, 0, 1.6]]), .006, malzeme("kablo", srgb("#111111"), .6), n=6)
    y.kure((.045, .045, .055), m_isik("ampul", "#FFE2A0", 14), c=(0, 0, .035), nu=12, nv=18)
    o = y.nesne("lamba_govde", 50)
    o.location = (0, -.02, 2.12)
    sp = spot((0, -.02, 2.10), (0, 0, .9), 150, 118, .5, "#FFDDA2", .07)
    huzme_koni((0, -.02, 2.11), 1.15, .22, .95, m_huzme("lamba_huzme", "#FFDDA0", .11, 1.0))
    alan_isigi((-.7, -2.3, 2.1), (0, .4, 1.4), 42, 1.6, "#D6E0F2")
    alan_isigi((0, .7, 2.9), (0, 1.75, 1.9), 26, 1.2, "#FFE2B4")
    # masa üstü
    k = Kitap("yildiz", "mavi", .016, .016)
    k.o.location, k.o.rotation_euler = (0, .10, Z), (0, 0, math.pi)
    nesne("makine", sifre_makinesi(), (.60, -.14, Z), -.35)
    dagit([(-.72, -.10, 0, .3, .21, .29, .05, "#5B1E2C"), (-.71, -.09, .05, -.1, .19, .26, .06, "#2C3E5C"), (-.73, -.10, .11, .5, .18, .24, .04, "#7A5426")])
    kag = kagit()
    for i, (x, yy, d) in enumerate(((-.36, -.12, .3), (-.20, -.20, -.4), (.22, -.22, .2), (.34, .02, -.5), (-.42, .10, .9), (.02, -.24, .05), (.30, -.06, 1.2))):
        nesne("kagit", kag, (x, yy, Z + .001 + .0012 * i), math.pi + d)
    y = Yapi()
    y.donel([(0, .034, .034), (.004, .038, .038), (.085, .038, .038), (.086, .034, .034), (.070, .033, .033), (.069, .001, .001)], malzeme("fincan", srgb("#E9E4D6"), .25), n=28)
    o = y.nesne("fincan", 50)
    o.location = (-.50, -.28, Z)
    return o, sp


def kagit():
    y = Yapi()
    u, v = np.meshgrid(np.linspace(0, 1, 9), np.linspace(0, 1, 9), indexing="ij")
    y.izgara(np.stack([(u - .5) * .21, (v - .5) * .288, .006 * np.sin(u * 5 + v * 3) ** 2 + .010 * (v - .5) ** 2], -1), m_sayfa("not"))
    return y.mesh("kagit", 0)


ADAMLAR = (  # x, y, dönüş, giysi
    (-.50, .56, .34, dict(govde="#4A3A2C", kol="#E8E3D4", sac="#5A3A20", gozluk=None, kravat="#2E5A46")),
    (0.0, .60, 0.0, dict(govde="#2B3447", kol="#D7E0EA", sac="#1E1713", gozluk="#17171A", kravat="#A5282E")),
    (.50, .56, -.34, dict(govde="#3C4A3A", kol="#EDE6D6", sac="#A8A39A", gozluk="#17171A", kravat="#3A3F7A")))


def c_cozucu(sure):
    """Üç şifre çözücü lambanın altında kitaba eğilmiş çalışıyor."""
    ofis()
    by = buyutec()
    kur = nesne("kalem2", kursun_kalem())
    poz = [lambda t: (((.40, .13, Z + .03), (.41 + .006 * math.sin(t * 27), -.10 + .03 * math.sin(t * 3), Z + .055 + .004 * math.sin(t * 33))), .24, (.10 * math.sin(t * 1.5), .28)),
           lambda t: (((.38, .20, Z + .03), (.40, -.07 + .05 * math.sin(t * 2.2), Z + .16)), .30, (.12 * math.sin(t * 2.2), .30)),
           lambda t: (((.34, .16, Z + .03), (.045 + .010 * math.sin(t * 13), -.128, 1.745 + .014 * math.sin(t * 13 + 1))), .16, (.10 * math.sin(t * 1.8 + 1), .16 + .05 * math.sin(t * 3)))]      # sağdaki başını kaşıyor
    ks = []
    for (x, y, d, kw), f in zip(ADAMLAR, poz):
        e, eg, b = f(0)
        m, _ = adam(e, eg, b, **kw)
        ks.append((nesne("adam", m, (x, y, 0), -math.pi / 2 + d), m, f, kw))
    c = Kamera(31)

    def kare(t):
        for i, (o, m, f, kw) in enumerate(ks):
            e, eg, b = f(t)
            V, uc = adam(e, eg, b, yalniz_v=True, **kw)
            m.vertices.foreach_set("co", V.ravel())
            m.update()
            if i < 2:
                a = o.rotation_euler[2]
                px, py, pz = uc[1]
                w = (o.location[0] + px * math.cos(a) - py * math.sin(a), o.location[1] + px * math.sin(a) + py * math.cos(a), pz)
                if i == 0:
                    kur.location, kur.rotation_euler = (w[0] + .01, w[1] - .03, w[2] - .045), (.5, .35, 0)
                else:
                    h = np.array([.075, -.075, -.050]) / .1173                      # elden merceğe
                    n = np.array([0, -.55, .85]) - h * np.dot([0, -.55, .85], h)
                    n /= np.linalg.norm(n)
                    by.location = np.array(w) + h * .118 + [0, 0, .012]
                    by.rotation_euler = Matrix(np.stack([h, np.cross(n, h), n], 1)).to_euler()
        q = t / max(sure, .1)
        c.bak(np.array([-.30 + .42 * q, -1.62 + .10 * q, 1.72 - .03 * q]) + el_titremesi(t, .008), (.0, .40, 1.45))
    return kare


def kursun_kalem():
    y = Yapi()
    y.boru(np.array([[0, 0, .012], [0, 0, .09], [0, 0, .165]]), .0040, malzeme("kalem_sari", srgb("#E3A21C"), .4), n=6)
    y.donel([(0, .0004, .0004), (.012, .0040, .0040)], malzeme("kalem_uc", srgb("#D9B98A"), .7), n=8)
    y.boru(np.array([[0, 0, .165], [0, 0, .172], [0, 0, .180]]), .0042, malzeme("silgi", srgb("#C75B55"), .7), n=8)
    return y.mesh("kursun", 40)


def c_pes(sure):
    """Pes: kâğıtlar havada, eller başta."""
    ofis()
    s0 = ((.34, .20, Z + .20), (.34, -.20, Z + .20))
    s1 = ((.10, .150, 1.735), (.10, -.150, 1.735))
    ks = [(nesne("adam", adam(s0, 0.1, (0, 0), **kw)[0], (x, y, 0), -math.pi / 2 + d), kw, .02 + .10 * i) for i, (x, y, d, kw) in enumerate(ADAMLAR)]
    r = np.random.default_rng(8)
    kag = kagit()
    uc = []
    for i in range(22):
        o = nesne("ucan", kag, olcek=r.uniform(.62, .85))
        s = 1 if i % 2 else -1
        x, y = s * r.uniform(.14, .72), r.uniform(-.10, .34)
        uc.append((o, np.array([x, y, Z + .05]), np.array([s * r.uniform(.15, .95), r.uniform(-.20, .45), r.uniform(1.9, 3.9)]), r.uniform(-4, 4, 3), r.uniform(0, 6, 3), r.uniform(0, .12)))
    c = Kamera(31)

    def kare(t):
        for i, (o, kw, g) in enumerate(ks):
            p = float(yumusat((t - g) / .30))
            e = [tuple(ara_deger(a, b, p) + np.array([.10 * math.sin(math.pi * p), 0, 0])) for a, b in zip(s0, s1)]
            sal = .16 * math.sin((t - g) * 7.5 + i) * float(yumusat((t - g - .3) / .2))
            V, _ = adam(e, .16 - .24 * p, (sal, .10 - .20 * p), yalniz_v=True, **kw)
            o.data.vertices.foreach_set("co", V.ravel())
            o.data.update()
        for o, p0, v, w, f, g in uc:
            q = max(0.0, t - g + .06)
            s = (1 - math.exp(-1.9 * q)) / 1.9                  # hava direnci
            o.location = p0 + v * s + np.array([.05 * math.sin(3 * q + f[0]), .04 * math.sin(4 * q + f[1]), -1.25 * q * q])
            o.rotation_euler = tuple(f * min(1, q * 6) + w * q)
        k = t / max(sure, .1)
        c.bak(np.array([.10 - .06 * k, -1.66 + .22 * k, 1.66]) + el_titremesi(t, .010 + .03 * math.exp(-t * 7)), (.0, .40, 1.47))
    return kare


def c_sen(sure):
    """Son: kâtip başını kaldırıp parmağıyla seni gösteriyor."""
    gece(1.0)
    mum = katip_masasi()
    k = Kitap("yazi", "gok", .018, .018)
    k.o.location, k.o.rotation_euler = (0, .06, Z + .142), (0, 0, math.pi)
    kw = dict(parmak=(False, True))
    s0 = ((.38, .17, Z + .185), (.36, -.16, Z + .20))
    s1 = ((.36, .19, Z + .185), (.54, -.10, 1.40))
    m, _ = kesis(s0, .26, (0, .26), **kw)
    nesne("kesis", m, (0, .54, 0), -math.pi / 2)
    spot((-.8, -1.6, 2.4), (0, .3, 1.45), 80, 34, .8, "#FFD9A6", .15)
    lamba((0, .02, 1.22), 1.5, "#FFC04A", .05)
    h = Harfler(34, (0, .10, Z + .16), .24, 1.15, .024, 12)
    hz = m_huzme("ay_huzme", "#7FA8FF", .16, 1.1)
    for x in (-.3, .15):
        huzme((x, 2.7, 2.6), (x * 1.5 + .5, .3, .5), .22, .8, hz)
    c = Kamera(33)

    def kare(t):
        p = float(yumusat((t - .10) / .55))
        g = float(yumusat((t - .55) / .40))                       # kol uzanır
        e = [tuple(ara_deger(s0[0], s1[0], p)), tuple(ara_deger(ara_deger(s0[1], (.30, -.20, 1.42), p), s1[1], g) + np.array([.012 * math.sin(t * 9) * g, 0, 0]))]
        V, _ = kesis(e, .26 - .20 * p, (0, .26 - .28 * p), yalniz_v=True, **kw)
        m.vertices.foreach_set("co", V.ravel())
        m.update()
        h.ayarla(t + 1)
        for n in mum:
            n.ayarla(t)
        q = float(yumusat(t / max(sure, .1)))
        c.bak(np.array([.20 + .16 * q, -1.45 + .30 * q, 1.52 + .02 * q]) + el_titremesi(t, .005), (.0, .25, 1.435 + .01 * q))
    return kare


CEKIM = {k[2:]: v for k, v in list(globals().items()) if k.startswith("c_")}

if __name__ == "__main__":
    main(CEKIM)
