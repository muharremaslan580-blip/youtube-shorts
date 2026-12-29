"""'Üçgen kelimesini Atatürk türetti' videosunun çekimleri. Komut düzeni cekimler.py ile aynı.

Atatürk hep arkadan, sade bir siluet olarak gösterilir. Sınıf, saray ve kapak temsilî çizimlerdir.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cekimler import ara_deger, main, nesne  # noqa: E402
from mathutils import Vector  # noqa: E402
from kutuphane import (Kitap, Mum, adam, buyutec, duzlem, huzme, huzme_koni, hokka, kapali_kitap, kumas, kutuphane, lamba, m_huzme, m_isik, masa,  # noqa: E402
                       oda_havasi, spot, yumusat)
from okul import Oturan, cubuk_mesh, kapakli_kitap, parmak_kaldir, sinif, sira, tebesir_mesh  # noqa: E402
from ortak import (Patlama, Ucusan, arti_sekli, cember_nokta, cubuk, dusus, gecis, kivilcim_mesh, m_altin_isik, m_plastik, m_resim, m_tebesir, resimli,  # noqa: E402
                   sekil3, ucgen_halka, yay_halka, yazi3, zipla)
from sahne import Kamera, alan_isigi, el_titremesi  # noqa: E402
from ucgen_cizim import DEFTER, SIVAS  # noqa: E402
from yapi import TAU, Yapi, m_altin, m_celik, m_deri, m_tahta, malzeme, rot, srgb, tas  # noqa: E402

RNG = np.random.default_rng(1937)
ATATURK = dict(govde="#1B2233", sac="#6B4E2C", gozluk=None, kravat="#2A3350")


def yonelt(o, p, q):
    """+Z ekseni p'den q'ya bakacak şekilde yerleştir."""
    o.location = p
    o.rotation_euler = (Vector(q) - Vector(p)).to_track_quat("Z", "Y").to_euler()


def altin_ucgen(b=.94, k=.085, kal=.10):
    return sekil3(ucgen_halka(b, k, .03), m_altin_isik(), kal, .016)


# ---------------------------------------------------------------- çekimler
def c_ucgen(sure):
    """Açılış: tahtadaki tebeşir üçgen altına dönüşüp sınıfın ortasında dönüyor."""
    oda_havasi("#8C9CC0", .55, "#2A2118", .02, .5)
    sinif("t_acilis", parla=.45)
    si = sira()
    cocuk = []
    for i, (x, y, kiz, sac) in enumerate(((-.66, -1.75, True, "#3A2314"), (-.10, -1.62, False, "#1E1712"), (.46, -1.75, False, "#6A4522"), (.98, -1.62, True, "#23170F"))):
        cocuk.append(Oturan(x, y, kiz=kiz, sac=sac, poz=(lambda t, f=i: (((.40, .17, .98), (.40, -.17, .98)), .08, (.10 * math.sin(t * 1.4 + f * 2), -.12)))))
    for x in (-.38, .72):
        nesne("sira", si, (x, -1.62, 0))
    u = altin_ucgen()
    mat = m_plastik("harf_beyaz", "#FFF6DC", isima=.35)
    h = [yazi3(k, .15, mat, .045, .008, kenar=m_plastik("harf_kirmizi", "#E0342B")) for k in "ABC"]
    R = .94 / math.sqrt(3)
    kose = [np.array([(R + .125) * math.cos(a), 0, (R + .125) * math.sin(a)]) for a in np.radians((90, 210, 330))]
    m0 = np.array([0, -.62, 1.66])
    toz = Ucusan([kivilcim_mesh(.0045, "#FFD98A", 2.0)], 60, (0, -.6, 1.1), (.75, .35, 1.3), (.5, 1.6), .22, 5)
    pat = Patlama([kivilcim_mesh(.0070), kivilcim_mesh(.0055, "#FFF3D0", 1.8)], 70, m0, (1.0, 2.6), (0, -1, .1), 1.3, 1.6, 2.0, sure=1.5)
    isik = lamba(tuple(m0 + [0, -.15, 0]), 16, "#FFCE62", .10)
    spot((-1.2, -3.2, 3.0), (0, -.5, 1.6), 330, 34, .7, "#FFF1D6", .15)
    alan_isigi((1.4, -3.0, 2.8), (0, 0, 1.5), 60, 1.6, "#CFE0FF")
    c = Kamera(35)

    def kare(t):
        p = float(yumusat((t - .22) / 1.75))
        a = TAU * p + .10 * math.sin(t * 2)
        yer = m0 + [0, -.10 * math.sin(math.pi * p), .015 * math.sin(t * 3)]
        s = 1 + .05 * math.sin(math.pi * min(1, t / .3))
        u.location, u.rotation_euler, u.scale = yer, (0, 0, a), (s,) * 3
        for k, (o, q) in enumerate(zip(h, kose)):
            o.location = yer + np.array([q[0] * math.cos(a), q[0] * math.sin(a), q[2]])
            o.rotation_euler = (0, 0, .25 * math.sin(t * 2 + k))                       # harfler hep okunur kalır
        toz.ayarla(t + 2)
        pat.ayarla(t + .34)
        for k in cocuk:
            k.ayarla(t)
        isik.data.energy = 16 * (1 + .15 * math.sin(t * 7))
        q = t / max(sure, .1)
        c.bak(np.array([.10 - .22 * q, -3.42 + .22 * q, 1.70]) + el_titremesi(t, .008), (0, -.5, 1.735))
    return kare


def c_musel(sure):
    """Eski mektep: fesli muallim çubukla 'müselles'i gösteriyor, çocuklar anlamıyor."""
    oda_havasi("#A89C88", .72, "#2C2014", .02, .5)
    il = sinif("t_eski", "eski", il0=0)
    si = sira(("#8A5A32", "#46280F"))
    kas = lambda f: (lambda t: (((.40, .17, .98), (.05 + .012 * math.sin(t * 15 + f), -.135, 1.80 + .018 * math.sin(t * 15 + 1 + f))), .04, (.16 * math.sin(t * 2.0 + f), -.10)))
    cocuk = [Oturan(-.46, -1.60, kas(0), sac="#2A1A10", onluk="#4A3A2C"), Oturan(.18, -1.66, sac="#5A3A1E", kiz=True, onluk="#5A2F34", kurdele="#D9B45A",
                                                                                    poz=lambda t: (((.40, .17, .98), (.40, -.17, .98)), .04, (.22 * math.sin(t * 2.4 + 1), -.08))),
             Oturan(.74, -1.52, kas(2), sac="#1C1410", onluk="#38424A")]
    for x in (-.16, .98):
        nesne("sira", si, (x, -1.55, 0))
    kw = dict(govde="#33303A", sac="#4A4038", gozluk="#17171A", kravat="#1E1E22", fes="#A8192B", sakal="#CFC8BC")
    bx, by, bz, d = .56, -.52, .14, -math.pi / 2 - .30
    cub = nesne("cubuk", cubuk_mesh(.86))
    uc_nok = np.array([-.10, -.05, 1.70])

    def el(t):
        s = .035 * math.sin(max(0, t - .35) * 16) * math.exp(-max(0, t - .35) * 1.6)          # tahtaya tık tık vurur
        return np.array([.36 + s * .4, -.30, 1.50 + s])

    def govde(t, **k):
        return adam([(.13, .24, .98), tuple(el(t))], .03, (-.35 + .25 * math.sin(t * 1.6), .02), **kw, **k)
    m, uc = govde(0)
    nesne("muallim", m, (bx, by, bz), d)
    soru = [yazi3("?", b, m_plastik("soru_" + r, r, isima=.18), .05, .007) for b, r in ((.21, "#FFB400"), (.19, "#FF4A2E"), (.20, "#22A7FF"))]
    spot((-1.0, -3.0, 3.1), (-.05, 0, 1.55), 330, 34, .8, "#FFE3B0", .15)
    alan_isigi((1.2, -2.6, 2.7), (.4, -.4, 1.5), 50, 1.2, "#FFD9A6")
    alan_isigi((0, -4.0, 2.6), (0, -1.6, 1.0), 45, 1.4, "#FFE6C4")
    toz = Ucusan([kivilcim_mesh(.004, "#FFE2B0", 2.2)], 50, (0, -1.0, .8), (1.0, .8, 1.8), (.5, 1.5), .10, 6)
    c = Kamera(35)

    def kare(t):
        il.default_value = min(1.0, .02 + t / 1.35)
        V, uc = govde(t, yalniz_v=True)
        m.vertices.foreach_set("co", V.ravel())
        m.update()
        px, py, pz = uc[1]
        w = np.array([bx + px * math.cos(d) - py * math.sin(d), by + px * math.sin(d) + py * math.cos(d), bz + pz])
        u = uc_nok + [0, 0, .5 * (el(t)[2] - 1.50)] - w
        yonelt(cub, w - .10 * u / np.linalg.norm(u), w + u)
        for k in cocuk:
            k.ayarla(t)
        for i, (o, x, y, z, a) in enumerate(zip(soru, (-.40, .17, .72), (-1.80, -1.86, -1.74), (1.34, 1.32, 1.33), (1.30, 1.62, 1.46))):
            s = zipla(t - a, .34)
            o.location, o.scale = (x, y, z + .02 * math.sin(t * 6 + i * 2)), (s,) * 3
            o.rotation_euler = (0, .16 * math.sin(t * 5 + i * 2), .5 * math.sin(t * 4 + i))
        toz.ayarla(t)
        q = t / max(sure, .1)
        c.bak(np.array([-.26 + .10 * q, -3.62 + .24 * q, 1.62]) + el_titremesi(t, .008, 2), (.0, -.3, 1.48))
    return kare


def kitap_masasi():
    """Kitabın durduğu masa: arkada gündüz kütüphanesi."""
    oda_havasi("#8C7B62", .60, "#3A2A18", .05, .75)
    kutuphane(.9, ay="#FFE3A8", cam=2.6, raf_isik="#FFC58A")
    masa()
    spot((-.9, -1.8, 2.6), (0, .05, 1.2), 120, 30, .8, "#FFE9CC", .15)
    alan_isigi((1.1, -1.4, 2.0), (0, .05, 1.2), 16, 1.0, "#CFE0FF")
    hz = m_huzme("gun_huzme", "#FFDFA0", .18, 1.1)
    for x in (-.35, .05, .42):
        huzme((x, 2.7, 2.9), (x * 1.6 - .5, .2, .5), .20, .75, hz)


SEHPA = dict(aci=1.12, z=1.055, y0=.10)


def sehpa():
    """Kitabı dik tutan ahşap sehpa."""
    y, ah = Yapi(), m_tahta("sehpa", "#8A5830", "#3F2210", puruz=.7)
    M = tas(0, SEHPA["y0"], SEHPA["z"]) @ rot("X", SEHPA["aci"])
    y.kutu((-.17, -.06, -.022), (.17, .30, -.004), ah, .004, M=M)
    y.kutu((-.17, -.085, -.022), (.17, -.062, .040), ah, .004, M=M)
    for s in (-1, 1):
        y.kutu((s * .12 - .014, SEHPA["y0"] + .02, .95), (s * .12 + .014, SEHPA["y0"] + .16, 1.06), ah, .004)
    y.nesne("sehpa", 30)


def sehpadaki(o, h=0.0, don=0.0, yat=0.0):
    """Kitabı sehpaya oturt; h: üstünde kaç metre, don: kendi ekseninde dönme."""
    a = SEHPA["aci"]
    u = np.array([0, math.cos(a), math.sin(a)])
    o.location = np.array([0, SEHPA["y0"], SEHPA["z"]]) + u * (.125 + h)
    o.rotation_euler = (a + yat, 0, don)


def c_kitap(sure):
    """1937: geometri kitapları masaya yağıyor, biri sehpaya konuyor."""
    kitap_masasi()
    sehpa()
    k = nesne("geo", kapakli_kitap("kapak_geometri", .262, .370, .030, "#7E1F1B"))
    renk = ("#2C4F86", "#7E1F1B", "#2F6B4A", "#8A5A1E")
    yan = []
    for i in range(10):
        s = -1 if i % 2 else 1
        o = nesne("yan", kapakli_kitap("kapak_geometri", .20, .28, .026, "#7E1F1B"), olcek=1.0)
        n = i // 2
        yan.append((o, s * (.335 + .012 * ((i * 7) % 3)), .02 + .015 * ((i * 5) % 3), .95 + .0265 * n, .10 + .115 * i, s * (.18 + .16 * ((i * 3) % 4 - 1.5))))
    toz = Patlama([kivilcim_mesh(.0022, "#FFD98A", 2.0), kivilcim_mesh(.0016, "#FFF3D0", 1.8)], 80, (0, .02, 1.02), (.5, 1.5), (0, -.2, .8), 1.6, 1.0, 2.4, sure=1.3)
    isik = lamba((0, -.30, 1.45), 2.2, "#FFE2A8", .06)
    c = Kamera(35)
    AN = .52

    def kare(t):
        h = dusus(t, AN, 1.4) * .9
        p = float(np.clip(t / AN, 0, 1))
        sehpadaki(k, h, 2.6 * (1 - p) ** 1.5 * (1 if t < AN else 0), -.5 * (1 - p))
        for o, x, y, z, an, d in yan:
            z1 = z + dusus(t, an, 1.6)
            o.location = (x, y, z1)
            o.rotation_euler = (.25 * min(1, max(0, an - t) * 4), .2 * min(1, max(0, an - t) * 4), d)
        toz.ayarla(t - AN)
        isik.data.energy = 2.2 + 5 * math.exp(-max(0, t - AN) * 5) * (t > AN)
        q = float(yumusat(t / max(sure, .1)))
        sars = .010 * math.exp(-max(0, t - AN) * 9) * (t > AN)
        c.bak(np.array([.30 - .27 * q, -.98 + .16 * q, 1.43 - .02 * q]) + el_titremesi(t, .004) + [0, 0, sars * math.sin(t * 70)], (0, .08, 1.215))
    return kare


def c_yazarsiz(sure):
    """Büyüteç kapakta yazar adını arıyor: yeri boş."""
    kitap_masasi()
    sehpa()
    sehpadaki(nesne("geo", kapakli_kitap("kapak_geometri", .262, .370, .030, "#7E1F1B")))
    a = SEHPA["aci"]
    n, u = np.array([0, -math.sin(a), math.cos(a)]), np.array([0, math.cos(a), math.sin(a)])
    m0 = np.array([0, SEHPA["y0"], SEHPA["z"]]) + u * .125 + n * .032
    yer = lambda x, y, h=0.0: m0 + np.array([x, 0, 0]) + u * y + n * h          # kapak üstünde (x sağ, y yukarı)
    kut = sekil3([[(-.088, -.026), (.088, -.026), (.088, .026), (-.088, .026)], [(-.081, .019), (.081, .019), (.081, -.019), (-.081, -.019)]], m_plastik("kutu_sari", "#FFA800", isima=.35), .006, .001)
    s = yazi3("?", .080, m_plastik("soru_kirmizi", "#E8261A", isima=.12), .022, .004)
    for o in (kut, s):
        o.rotation_euler = (a - math.pi / 2, 0, 0)
    by = buyutec()
    by.scale = (1.55,) * 3
    isik = lamba((0, -.35, 1.45), 2.4, "#FFE2A8", .06)
    kiv = Patlama([kivilcim_mesh(.0022)], 34, yer(0, -.070, .02), (.25, .8), tuple(n), 1.6, .5, 2.6, sure=.9)
    c = Kamera(35)
    AN = 1.22                                                       # 'yoktu'

    def kare(t):
        p, q = gecis(t, .02, .50), gecis(t, .55, 1.05)
        xy = np.array([.20, .20]) * (1 - p) + np.array([.055, .090]) * p             # önce başlığa bakar, sonra boş yere iner
        xy = xy * (1 - q) + np.array([.015, -.062]) * q + [.012 * math.sin(t * 5), .008 * math.cos(t * 4)]
        kac = gecis(t, AN - .06, AN + .22)                                          # soru çıkarken kenara çekilir
        xy = xy + np.array([.115, -.085]) * kac
        by.location = yer(xy[0], xy[1], .060)
        by.rotation_euler = (a, 0, math.pi - .75)
        z = zipla(t - AN + .30, .30)
        kut.location, kut.scale = yer(0, -.070, .004), (z, 1, z)
        z = zipla(t - AN, .32)
        s.location, s.scale = yer(0, -.068, .020 + .012 * z), (z,) * 3
        s.rotation_euler = (a - math.pi / 2, .12 * math.sin(t * 6), .22 * math.sin(t * 4))
        kiv.ayarla(t - AN)
        k = t / max(sure, .1)
        c.bak(np.array([-.11 + .09 * k, -.69 + .10 * k, 1.38]) + el_titremesi(t, .002), (0, .06, 1.200 - .016 * k))
    return kare


def saray_odasi():
    """Dolmabahçe'de gece: uzun pencere, kadife perde, yeşil abajurlu masa."""
    oda_havasi("#4A5E90", .55, "#14131C", .03, .6)
    duzlem("zemin", (-3, 3), (-3, 2.4), 0, m_tahta("parke", "#6E4526", "#331C0C", puruz=.3, yag=.3))
    duzlem("duvar", (-3, 3), 2.2, (0, 4), malzeme("saray_duvar", srgb("#7D8F80"), .8, leke=.12, leke_olcek=1.5))
    w = resimli("manzara", 2.7, 2.1, m_resim("manzara_bogaz", isima=1.15))
    w.location = (.10, 2.17, 1.95)
    y, bey, al = Yapi(), malzeme("saray_beyaz", srgb("#E8E0CE"), .5), m_altin()
    for x in (-1.12, -.02, 1.08, ):
        y.kutu((x - .035 + .02, 2.08, .9), (x + .035 + .02, 2.17, 3.0), bey, .008)
    for z in (.88, 2.16, 2.98):
        y.kutu((-1.15, 2.08, z), (1.15, 2.17, z + .06), bey, .008)
    y.kutu((-1.25, 1.98, .84), (1.25, 2.18, .90), bey, .01)
    for x0 in (-2.9, 1.95):                                                   # yaldızlı duvar panosu
        for a, b in (((x0, 2.17, .5), (x0 + .95, 2.19, .53)), ((x0, 2.17, 3.0), (x0 + .95, 2.19, 3.03)), ((x0, 2.17, .5), (x0 + .03, 2.19, 3.03)), ((x0 + .92, 2.17, .5), (x0 + .95, 2.19, 3.03))):
            y.kutu(a, b, al, .004)
    y.boru(np.array([[-1.9, 1.95, 3.08], [0, 1.95, 3.08], [1.9, 1.95, 3.08]]), .03, al, n=12)
    y.nesne("oda", 40)
    kad = malzeme("kadife", srgb("#8E1626"), .75, kumas=.8, leke=.12, leke_olcek=3)
    for s in (-1, 1):
        k = Yapi()
        U, V = np.meshgrid(np.linspace(0, 1, 26), np.linspace(0, 1, 60), indexing="ij")
        bel = 1 - .52 * np.exp(-((U - .56) / .20) ** 2)                        # ortası kordonla toplanmış
        k.izgara(np.stack([s * (1.72 - (.86 * bel) * V), 1.93 + .050 * np.sin(V * 46) * (.6 + .4 * bel), 3.06 - 2.98 * U], -1), kad)
        k.boru(np.array([[s * 1.74, 1.86, 1.42], [s * 1.52, 1.82, 1.36], [s * 1.28, 1.86, 1.40]]), .020, al, n=10)
        k.nesne("perde", 60)


def m_cam_yesil():
    return malzeme("abajur", srgb("#1F8A5A"), .18, kat=1.0, isima=.55)


def c_yazan(sure):
    """Kitabı yazan: gece çalışma masasında, arkadan görünen Atatürk; kâğıttan altın şekiller yükseliyor."""
    saray_odasi()
    masa(-1.0, 1.0, .02, .86, .78)
    y = Yapi()                                                                 # bankacı lambası
    al = m_altin()
    y.donel([(0, .085, .085), (.012, .088, .088), (.024, .040, .040), (.05, .014, .014), (.30, .011, .011), (.33, .016, .016)], al, n=28)
    y.boru(np.array([[-.13, 0, .345], [0, 0, .350], [.13, 0, .345]]), .010, al, n=10)
    th = np.radians(np.linspace(8, 172, 18))
    P = np.stack([np.stack([np.full(18, x), .082 * np.cos(th), .325 + .070 * np.sin(th)], -1) for x in np.linspace(-.16, .16, 6)])
    y.izgara(P, m_cam_yesil())
    o = y.nesne("lamba", 50)
    o.location, o.rotation_euler = (-.40, .50, .78), (0, 0, -.25)
    lamba((-.38, .46, 1.075), 7.5, "#FFD58A", .05)
    dag = [(.66, .52, 0, .3, .21, .29, .05, "#5B1E2C"), (.65, .53, .05, -.1, .19, .26, .04, "#2C3E5C"), (.67, .52, .09, .35, .18, .25, .05, "#7A5426"), (-.78, .22, 0, -.4, .20, .27, .05, "#2F4A3A")]
    for x, yy, z, d, e, b, k, r in dag:
        nesne("kitap_kapali", kapali_kitap(e, b, k, r), (x, yy, .78 + z), d)
    nesne("hokka", hokka(), (.10, .62, .78))
    ka = m_resim("geo_sol", .8)
    for i, (x, yy, d) in enumerate(((.36, .50, -.35), (.26, .46, .12), (.13, .30, -.08))):
        p = Yapi()
        p.izgara(np.array([[[-.105, -.143, 0], [-.105, .143, 0]], [[.105, -.143, 0], [.105, .143, 0]]], float), ka)
        q = p.nesne("yaprak", 0)
        q.location, q.rotation_euler = (x, yy, .7812 + .0012 * i), (0, 0, d)
    # koltuk
    y = Yapi()
    y.kutu((-.27, -.55, .42), (.27, -.08, .50), kumas("#7A1420"), .03)
    y.nesne("koltuk", 40)
    bx, by, bz = 0.0, -.28, -.44

    def eller(t):
        return ((.36, .16, .785 - bz + .035), (.44 + .012 * math.sin(t * 3), -.15 - .050 * ((t * .8) % 1) + .006 * math.sin(t * 25), .785 - bz + .055 + .004 * math.sin(t * 31)))
    m, uc = adam(eller(0), .13, (-.12, .20), **ATATURK)
    nesne("ataturk", m, (bx, by, bz), math.pi / 2)
    kal = nesne("dolmakalem", kalem_mesh())
    gm = m_altin_isik("altin_cizgi", "#FFC83A", 2.6)
    sek = [sekil3(ucgen_halka(.30, .018, .006), gm, .014, .003), sekil3([cember_nokta(.115), cember_nokta(.097)[::-1]], gm, .014, .003),
           sekil3([cubuk((-.09, -.07), (.12, -.07), .018)], gm, .014, .003), sekil3([yay_halka(.075, .016, 0, 52)], gm, .014, .003), sekil3([cubuk((-.09, -.07), (.045, .10), .018)], gm, .014, .003)]
    toz = Ucusan([kivilcim_mesh(.0040)], 46, (.06, .32, .80), (.30, .18, .95), (.4, 1.4), .30, 5)
    par = lamba((.10, .30, 1.08), .0, "#FFC95A", .06)
    spot((-1.5, -1.6, 2.6), (0, 0, 1.2), 130, 34, .8, "#A9C4FF", .15)
    alan_isigi((1.3, -1.8, 1.9), (0, -.2, 1.2), 17, 1.2, "#FFDDB0")
    hz = m_huzme("ay_huzme", "#9FC0FF", .13, 1.1)
    for x in (-.4, .5):
        huzme((x, 2.1, 2.9), (x * 1.3 - .3, .3, .5), .35, 1.0, hz)
    c = Kamera(35)

    def kare(t):
        V, uc = adam(eller(t), .13, (-.12 + .05 * math.sin(t * 2), .20), yalniz_v=True, **ATATURK)
        m.vertices.foreach_set("co", V.ravel())
        m.update()
        px, py, pz = uc[1]
        el = np.array([bx - py, by + px, bz + pz])
        yonelt(kal, el + [-.012, .022, -.042], el + [.035, -.03, .10])
        g = gecis(t, .10, .55)
        for i, (o, x, z, a, s0) in enumerate(((sek[0], -.44, 1.40, .16, 1.0), (sek[1], .30, 1.42, .26, 1.0), (sek[2], -.06, 1.60, .36, 1.0), (sek[3], -.06, 1.60, .36, 1.0), (sek[4], -.06, 1.60, .36, 1.0))):
            p = gecis(t, a, a + .75)
            b = np.array([.13, .30, .80]) * (1 - p) + np.array([x, .42, z]) * p
            o.location = b + [0, 0, .018 * math.sin(t * 2.6 + min(i, 2) * 2)] + (np.array([-.075, 0, -.07]) * 0 if i != 3 else np.array([-.09, 0, -.07]) * p)
            o.scale = (max(1e-4, p),) * 3
            o.rotation_euler = (0, 0, .5 * math.sin(t * 1.8 + min(i, 2) * 2) * (0 if i >= 2 else 1))
        toz.ayarla(t + 1, g)
        par.data.energy = 3.2 * g
        q = float(yumusat(t / max(sure, .1)))
        c.bak(np.array([.74 - .12 * q, -1.62 + .20 * q, 1.68 - .02 * q]) + el_titremesi(t, .006), (.0, .20, 1.22))
    return kare


def kalem_mesh():
    """Dolmakalem: ucu orijinde, +Z yönünde."""
    y = Yapi()
    y.donel([(0, .0004, .0004), (.016, .0032, .0032), (.018, .0055, .0055), (.080, .0068, .0068), (.082, .0072, .0072), (.150, .0066, .0066), (.156, .0030, .0030)], malzeme("kalem_siyah", srgb("#121318"), .15, kat=1.0), n=14, kapak=True)
    y.donel([(.078, .0074, .0074), (.080, .0078, .0078), (.086, .0078, .0078), (.088, .0074, .0074)], m_altin(), n=14)
    return y.mesh("dolmakalem", 50)


def c_kelime(sure):
    """Kitaptan sırayla fırlayan beş kelime: açı, çember, yarıçap, artı, eksi."""
    oda_havasi("#7C8FC0", .60, "#101A16", .03, .6)
    sinif("t_kelime", il0=1.0)
    masa(-1.1, 1.1, -1.35, -.70, .56)
    k = Kitap(m_resim("geo_sol"), m_resim("geo_sag"), .024, .024, olcek=1.75)
    k.o.location, k.o.rotation_euler = (0, -1.02, .585), (.34, 0, 0)
    P = dict(t="#FF9A1F", c="#27C4F2", r="#FF3D71", a="#3DDC84", e="#B46CFF")
    mt = {a: m_plastik("kel_" + a, r, isima=.12) for a, r in P.items()}
    bey, kir = m_plastik("kel_beyaz", "#FFFFFF", isima=.40), m_plastik("kel_sari", "#FFC400", isima=.25)

    def grup(parca):
        ana = nesne("grup", Yapi().kure(.0001, bey).mesh("nokta"))
        for o, x, z in parca:
            o.parent, o.location = ana, (x, 0, z)
        return ana
    yz = lambda s: yazi3(s, .118, bey, .030, .003, kenar=m_plastik("kel_koyu", "#16244A"), en=.60, ara=1.04)
    ZY = -.205
    aci = grup([(sekil3([cubuk((-.12, -.09), (.13, -.09), .034)], mt["t"], .05, .008), 0, 0), (sekil3([cubuk((-.12, -.09), (.045, .12), .034)], mt["t"], .05, .008), 0, 0),
                (sekil3([yay_halka(.115, .024, 4, 48)], kir, .04, .006), -.12, -.09), (yz("AÇI"), 0, ZY)])
    cem = grup([(sekil3([cember_nokta(.125), cember_nokta(.092)[::-1]], mt["c"], .05, .008), 0, .015), (yz("ÇEMBER"), 0, ZY)])
    yar = grup([(sekil3([cember_nokta(.125), cember_nokta(.106)[::-1]], bey, .035, .006), 0, .015), (sekil3([cubuk((0, 0), (.088, .062), .030)], mt["r"], .06, .008), 0, .015),
                (sekil3([cember_nokta(.022, 24)], mt["r"], .07, .008), 0, .015), (yz("YARIÇAP"), 0, ZY)])
    art = grup([(sekil3([arti_sekli(.225, .066)], mt["a"], .06, .012), 0, .015), (yz("ARTI"), 0, ZY)])
    eks = grup([(sekil3([cubuk((-.115, 0), (.115, 0), .066)], mt["e"], .06, .012), 0, .015), (yz("EKSİ"), 0, ZY)])
    yer = [(aci, -.38, 2.10, .02), (cem, .36, 2.10, .25), (yar, 0, 1.73, .82), (art, -.38, 1.37, 1.39), (eks, .38, 1.37, 1.85)]
    m0 = np.array([0, -1.02, .72])
    kiv = [Patlama([kivilcim_mesh(.0055), kivilcim_mesh(.0045, "#FFF3D0", 1.8)], 16, (x, -.66, z), (.5, 1.3), (0, -.4, .2), 2.2, 1.2, 2.6, sure=.7, tohum=i) for i, (_, x, z, _) in enumerate(yer)]
    toz = Ucusan([kivilcim_mesh(.0045)], 60, (0, -1.0, .66), (.42, .25, 1.5), (.4, 1.4), .35, 7)
    lamba((0, -1.05, .95), 9, "#FFCF6A", .08)
    hz = m_huzme("altin_huzme", "#FFC04A", .22, 1.2)
    for a in (-.35, 0, .35):
        huzme((0, -.96, .62), (a * 1.6, -.70, 2.35), .30, 1.05, hz, (1, a, 0))
    spot((-1.1, -3.4, 3.0), (0, -.6, 1.65), 300, 34, .8, "#FFF4E0", .2)
    alan_isigi((1.5, -2.9, 2.2), (0, -.6, 1.6), 50, 1.4, "#CFE0FF")
    c = Kamera(35)

    def kare(t):
        for (o, x, z, a), v in zip(yer, kiv):
            p = float(np.clip((t - a) / .30, 0, 1))
            p = 1 - (1 - p) ** 3
            h = np.array([x, -.66, z])
            o.location = m0 + (h - m0) * p + [0, 0, .010 * math.sin(t * 3 + x * 9)]
            s = zipla(t - a, .40, 1.6)
            son = zipla(t - 2.30, .35, 2.4) if t > 2.30 else 1                  # 'onun kelimeleri': hepsi birden zıplar
            o.scale = (s * (1 + .10 * math.sin(math.pi * min(1, max(0, t - 2.30) / .30)) if son else s),) * 3
            o.rotation_euler = (0, 0, (1 - p) * 2.4 + .16 * math.sin(t * 2.4 + x * 7))
            v.ayarla(t - a - .12)
        toz.ayarla(t + 1)
        q = t / max(sure, .1)
        c.bak(np.array([.16 - .30 * q, -3.28 + .16 * q, 1.62]) + el_titremesi(t, .006), (0, -.6, 1.56))
    return kare


# ---------------------------------------------------------------- Sivas Lisesi, 13 Kasım 1937
def _tebesir_ucu(p):
    """Çizim ilerledikçe (0-1) tebeşirin tahtadaki yeri."""
    for i, (P, a, b) in enumerate(SIVAS):
        if p <= b:
            if p < a:                                          # bir çizgiden ötekine geçiş
                o = np.array(SIVAS[i - 1][0][1])
                k = (p - SIVAS[i - 1][2]) / (a - SIVAS[i - 1][2])
                return np.array(P[0]) * k + o * (1 - k), .03 * math.sin(math.pi * k)
            k = (p - a) / (b - a)
            return np.array(P[0]) * (1 - k) + np.array(P[1]) * k, 0.0
    q, o = SIVAS[1][0][1], np.array(SIVAS[-1][0][1])
    if p < .84:
        k = (p - .80) / .04
        w = np.array(q) + .112 * np.array([-1.0, 0])
        return o * (1 - k) + w * k, .04 * math.sin(math.pi * k)
    a = math.radians(180 - 55 * min(1, (p - .84) / .11))
    return np.array(q) + .112 * np.array([math.cos(a), math.sin(a)]), 0.0


class Ders:
    """Tahtada çizen, arkadan görünen Atatürk."""

    def __init__(self):
        self.kw = ATATURK
        self.m, _ = self._ciz(0, -.55, False)
        self.o = nesne("ataturk", self.m, (0, 0, 0), math.pi / 2)
        self.te = nesne("tebesir", tebesir_mesh())

    def _ciz(self, p, bx, v):
        self.b = np.array([bx, -.50, .14])
        (x, z), acik = _tebesir_ucu(p)
        uc = np.array([x, -.034 - acik, z])
        self.uc = uc
        h = uc + [-.030, -.075, -.045] - self.b
        return adam([(.10, .245, .98), (h[1], -h[0], h[2])], .02, (-.42, -.02), yalniz_v=v, **self.kw)

    def ayarla(self, p, bx):
        V, uc = self._ciz(p, bx, True)
        self.m.vertices.foreach_set("co", V.ravel())
        self.m.update()
        self.o.location = self.b
        px, py, pz = uc[1]
        yonelt(self.te, self.uc, self.b + [-py, px, pz + .02])


def sivas_sinifi():
    oda_havasi("#93A6C8", .60, "#2A241E", .02, .5)
    il = sinif("t_sivas", kar=True, pencere_isik=("#D6E6FF", 2.6), sobali=True)
    spot((-1.3, -3.2, 3.2), (0, 0, 1.6), 340, 36, .8, "#FFF1D6", .18)
    alan_isigi((1.5, -3.4, 2.8), (0, -.4, 1.4), 60, 1.6, "#FFE0B4")
    return il


def c_sivas(sure):
    """Sivas Lisesi: karlı bir gün, sınıf dolu, tahtada Atatürk."""
    il = sivas_sinifi()
    lamba((1.72, -1.0, .45), 6, "#FF8A3A", .08)
    si = sira()
    ogr = []
    for i, (x, y, kiz, sac, el) in enumerate(((-.74, -1.55, False, "#2B1C12", None), (-.18, -1.55, True, "#4A2E18", None), (.46, -1.55, False, "#1C1410", .55), (1.02, -1.55, True, "#6A4522", None),
                                              (-.74, -2.55, True, "#23170F", .25), (-.18, -2.55, False, "#5A3A1E", None), (.46, -2.55, True, "#1E1712", None), (1.02, -2.55, False, "#3A2314", .75))):
        poz = (lambda t, f=i, a=el: parmak_kaldir(t, f, a)) if el is not None else (lambda t, f=i: (((.40, .17, .98), (.40, -.17, .98)), .08, (.12 * math.sin(t * 1.5 + f * 2), -.08)))
        ogr.append(Oturan(x, y, poz, kiz=kiz, sac=sac, olcek=.86))
    for x in (-.46, .74):
        for y in (-1.42, -2.42):
            nesne("sira", si, (x, y, 0))
    d = Ders()
    c = Kamera(35)

    def kare(t):
        p = .02 + .52 * t / max(sure, .1)
        il.default_value = p
        d.ayarla(p, -.50 + .26 * gecis(p, .22, .52))
        for o in ogr:
            o.ayarla(t)
        q = float(yumusat(t / max(sure, .1)))
        c.bak(np.array([.62 - .34 * q, -4.55 + .55 * q, 1.86 - .06 * q]) + el_titremesi(t, .010), (.02, -.4, 1.42))
    return kare


def c_ders(sure):
    """Tebeşirin ucuna yakın plan: üçgeni bitirip açısını işaretliyor."""
    il = sivas_sinifi()
    d = Ders()
    toz = Patlama([kivilcim_mesh(.0022, "#FFFFFF", 1.2)], 40, (.20, -.06, 1.60), (.05, .30), (0, -1, -.3), 1.4, .35, 1.2, sure=2.4, kucul=False)
    c = Kamera(35)

    def kare(t):
        p = .53 + .47 * min(1, t / max(.1, sure - .35))
        il.default_value = p
        d.ayarla(p, -.24 + .03 * math.sin(t * 2))
        toz.ayarla(t * .6)
        q = float(yumusat(t / max(sure, .1)))
        c.bak(np.array([.66 - .10 * q, -1.62 + .16 * q, 1.70 - .02 * q]) + el_titremesi(t, .005), (.06, -.05, 1.52 - .01 * q))
    return kare


# ---------------------------------------------------------------- bugün
def boya_kalemi(renk, uz=.16):
    y = Yapi()
    y.boru(np.array([[0, 0, .016], [0, 0, uz * .5], [0, 0, uz]]), .0042, m_plastik("boya" + renk, renk), n=6)
    y.donel([(0, .0004, .0004), (.005, .0013, .0013)], m_plastik("boya" + renk, renk), n=8)
    y.donel([(.0049, .0013, .0013), (.017, .0044, .0044)], malzeme("kalem_ahsap", srgb("#E2BE8C"), .7), n=8)
    return y.mesh("boya", 40)


def c_bugun(sure):
    """Bugün: kareli defterde çizilen üçgen altına dönüşüp havalanıyor (başa bağlanır)."""
    oda_havasi("#BBD2F2", .85, "#CFE0F0", .0, .3)
    y = Yapi()
    y.kutu((-.8, -.5, -.03), (.8, .7, 0), malzeme("masa_mavi", srgb("#1F4E8C"), .55, leke=.10, leke_olcek=6), .004)
    y.nesne("masa", 30)
    m, il = m_tebesir("defter", tebesir="#2350C8", renkli="#E23A2E", zemin_resim="defter_kagit", puruz=.8)
    y = Yapi()
    y.kutu((-.076, -.101, 0), (.076, .101, .008), malzeme("defter_blok", srgb("#F4F1E8"), .9), .0008)
    y.kutu((-.078, -.103, -.0005), (.078, .103, .0012), m_plastik("defter_kapak", "#E0342B"), .0006)
    y.izgara(np.array([[[-.075, -.1, .0084], [-.075, .1, .0084]], [[.075, -.1, .0084], [.075, .1, .0084]]], float), m)
    y.nesne("defter", 30)
    # kırtasiye
    for i, (r, x, yy, d) in enumerate((("#E0342B", .105, .085, .15), ("#27A9F2", .120, .080, .02), ("#3DBB5A", .135, .088, -.10), ("#FF9A1F", .150, .078, .08), ("#8E4FD0", -.112, -.090, 2.9), ("#FFC91F", -.128, -.080, 3.2))):
        o = nesne("boya", boya_kalemi(r), (x, yy, .0045), 0)
        o.rotation_euler = (math.pi / 2, 0, d)
    y, cam = Yapi(), malzeme("iletki", srgb("#FFB43C"), .15, kat=1.0, saydam=.4)
    iletki = sekil3([np.vstack([cember_nokta(.052, 40, 0, 180), [(-.052, -.004), (.052, -.004)]]), np.vstack([cember_nokta(.028, 30, 0, 180), [(-.028, .004), (.028, .004)]])[::-1]], cam, .002, .0004)
    iletki.rotation_euler, iletki.location = (-math.pi / 2, 0, .45), (-.135, .035, .0015)
    cet = Yapi()
    cet.kutu((-.012, -.09, 0), (.012, .09, .002), malzeme("cetvel", srgb("#35C4B0"), .2, kat=1.0), .0005)
    for i in range(18):
        cet.kutu((.012 - (.007 if i % 5 == 0 else .004), -.085 + i * .01, .0019), (.012, -.0846 + i * .01, .0023), malzeme("cetvel_cizgi", srgb("#14302C"), .6), .0001)
    nesne("cetvel", cet.mesh("cetvel", 30), (.112, -.055, 0), -.22)
    sil = Yapi()
    sil.kutu((-.016, -.010, 0), (.004, .010, .011), malzeme("silgi_b", srgb("#F6F6F6"), .7), .002).kutu((.004, -.0102, -.0002), (.022, .0102, .0112), m_plastik("silgi_m", "#2350C8"), .002)
    nesne("silgi", sil.mesh("silgi", 40), (-.108, .098, 0), .5)
    kal = nesne("kalem", boya_kalemi("#FFC21A", .15))
    u = sekil3(ucgen_halka(.094, .0088, .003), m_altin_isik(), .010, .0016)
    bey, kr = m_plastik("harf_beyaz", "#FFF6DC", isima=.35), m_plastik("harf_kirmizi", "#E0342B")
    h = [yazi3(k, .015, bey, .0045, .0008, kenar=kr) for k in "ABC"]
    R = .094 / math.sqrt(3)
    kose = [np.array([(R + .0125) * math.cos(a), 0, (R + .0125) * math.sin(a)]) for a in np.radians((90, 210, 330))]
    kiv = Patlama([kivilcim_mesh(.0009), kivilcim_mesh(.0007, "#FFF3D0", 1.8)], 80, (.002, .038, .012), (.10, .30), (0, -.2, 1), 1.2, .14, 2.2, sure=1.7)
    toz = Ucusan([kivilcim_mesh(.0006)], 46, (0, .03, .01), (.07, .06, .16), (.5, 1.6), .30, 5)
    alan_isigi((-.35, -.25, .55), (0, .02, 0), 1.7, .35, "#FFF3DC")
    alan_isigi((.45, .35, .50), (0, .02, 0), 1.0, .35, "#D6E6FF")
    isik = lamba((0, .03, .06), 0, "#FFCE62", .012)
    c = Kamera(35)
    c.d.clip_start = .005
    CIZ, KALK = 1.25, 1.35                                              # çizim biter, üçgen kalkar
    dh = np.array([.004, -.012, .012])

    def kare(t):
        p = min(1.0, t / CIZ)
        il.default_value = p
        x = None
        for P, a, b in DEFTER:                                          # kalemin ucu
            if p <= b or b == 1.0:
                k = float(np.clip((p - a) / (b - a), 0, 1))
                x = np.array(P[0]) * (1 - k) + np.array(P[1]) * k
                break
        cek = gecis(t, CIZ, CIZ + .30)
        w = np.array([x[0], x[1], .0086 + .03 * cek])
        yonelt(kal, w + np.array([.09, -.02, 0]) * cek, w + np.array([.09, -.02, 0]) * cek + [.35, -.30, .75])
        q = t / max(sure, .1)
        kam = np.array([-.012 + .012 * q, -.205, .262]) + el_titremesi(t, .0006)
        hd = np.array([0, .012, .012])
        c.bak(kam, hd)
        # üçgen: kâğıttan kalkıp kameraya döner
        e = gecis(t, KALK, KALK + .75)
        d = (kam - hd) / np.linalg.norm(kam - hd)
        el = math.atan2(d[2], -d[1])                                     # kameraya bakış eğimi
        son_yer = hd + d * .046 + np.array([0, .0, .001])
        ilk = np.array([.004, .0353, .012])
        yer = ilk * (1 - e) + son_yer * e
        don = TAU * gecis(t, KALK + .10, KALK + 1.25)
        eg = -math.pi / 2 * (1 - e) - el * e
        s = zipla(t - KALK, .30, .6)
        M = rot("X", eg) @ rot("Z", don)
        from mathutils import Matrix
        u.matrix_world = Matrix(tas(*yer) @ M @ np.diag([s, s, s, 1.0]))
        for i, (o, v) in enumerate(zip(h, kose)):
            z = zipla(t - KALK - .45 - .08 * i, .30)
            w = yer + (M[:3, :3] @ v)
            o.matrix_world = Matrix(tas(*w) @ rot("X", -el) @ np.diag([z, z, z, 1.0]))
        kiv.ayarla(t - KALK)
        toz.ayarla(t, gecis(t, KALK, KALK + .5))
        isik.location, isik.data.energy = yer + [0, 0, .02], .16 * gecis(t, KALK, KALK + .4)
    return kare


CEKIM = {k[2:]: v for k, v in list(globals().items()) if k.startswith("c_")}

if __name__ == "__main__":
    main(CEKIM)
