"""'Denizatlarında yavruları erkekler doğurur' videosunun çekimleri: bıyıklı baba, kesesi, yumurtalar, haftalar, fışkıran yavrular."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cekimler import main  # noqa: E402
from emoji import kalp3  # noqa: E402
from ev import calar_saat  # noqa: E402
from karakter import Terler  # noqa: E402
from kutuphane import _yalniz_kamera, lamba, oda_havasi, yumusat  # noqa: E402
from okyanus import kabarcik_mesh, kok, ok_mesh  # noqa: E402
from ortak import Patlama, Ucusan, gecis, gunes, hale, kivilcim_mesh, konfeti_mesh, m_plastik, m_resim, resimli, yazi3, zipla  # noqa: E402
from resif import DenizAti, Yavrular, kabarciklar, resif, simge, yavru_mesh, yumurta_mesh  # noqa: E402
from sahne import Kamera, alan_isigi, el_titremesi  # noqa: E402
from yapi import TAU, Yapi, ekle, malzeme, rot, srgb, tas  # noqa: E402

BABA = dict(biyik=True)
ANNE = dict(renk="#C26BF0", karin="#F6D8FF", koyu="#7A35B8", anne=True, iris="#2E8B57")


# ---------------------------------------------------------------- ortak
def deniz(tohum=1, acik=.62, yakin=True, hedef=(0, 0, .95), kab=26):
    """Resif, fon, ışık, kabarcık; her karede çağrılacak işlev döner."""
    oda_havasi("#BFF3FF", .62, "#4FC3DC", .035, .55)
    g = resimli("fon", 12, 19.2, m_resim("resif_fon", 1, isima=.95))
    g.location = (0, 7.5, 2.6)
    _yalniz_kamera(g)
    Y, K = resif(tohum, acik, yakin=yakin), kabarciklar(kab)
    gunes((-.3, .6, -1), 2.4, "#F2FFFA", .05)
    alan_isigi((-1.6, -3, 2.4), hedef, 80, 1.1, "#FFFFFF")
    alan_isigi((2, -1.6, 1.2), hedef, 26, .9, "#FFD9A0")

    def kare(t):
        for y in Y:
            y.ayarla(t)
        K.ayarla(t)
    return kare


def kirp(t, f=0.0, ara=1.7):
    p = (t + f) % ara
    return 1 - max(0, 1 - abs(p - ara / 2) / .07)


def cevre(n, tohum, orta=(0, 0, 1.05), rx=(.42, .80), rz=(.30, .78), y=(-.45, .55), kacin=None, k_r=.30):
    """Sahnenin çevresine dağılmış yavru yerleri; kacin: boş kalacak nokta."""
    r, P = np.random.default_rng(tohum), []
    while len(P) < n:
        a, u = r.uniform(0, TAU), r.uniform(0, 1)
        p = np.array([orta[0] + (rx[0] + (rx[1] - rx[0]) * u) * math.cos(a), orta[1] + r.uniform(*y), orta[2] + (rz[0] + (rz[1] - rz[0]) * u) * math.sin(a)])
        if kacin is None or math.hypot(p[0] - kacin[0], p[2] - kacin[1]) > k_r:
            P.append(p)
    return P


def kabarcik_patla(n, p, yon=(0, -.4, 1), tohum=4, hiz=(.6, 1.8)):
    return Patlama([kabarcik_mesh(b) for b in (.012, .020, .030)], n, p, hiz, yon, .8, -.7, 1.6, tohum=tohum, sure=1.4, kucul=False)


# ---------------------------------------------------------------- 1. cümle
def c_kanca(sure):
    """Koca karınlı baba; keseden bir yavru bakıyor, sonra hepsi fışkırıyor."""
    dz = deniz(1)
    b = DenizAti(**BABA)
    YR, DN = (.12, 0, .93), -.55
    b.ayarla(0, YR, DN, karin=1.25, kese=1)
    p, u = b.kese_yeri()
    v = Yavrular(18, .185, 3)
    H = [h for h in cevre(60, 5, (0, -.1, 1.08), (.46, .82), (.34, .66), (-.55, .35), (YR[0] - .10, 1.37), .34) if math.hypot(h[0] + .42, h[2] - 1.38) > .30][:18]
    bk = ekle(bpy.data.objects.new("bakan", yavru_mesh("#FFE04A", "#E09A12", ince=True)))
    s = simge(True, .105)
    kb = kabarcik_patla(46, p, (u[0], u[1], .7))
    DOG = 1.95
    c = Kamera(35)

    def kare(t):
        dz(t)
        m = gecis(t, DOG - .30, DOG - .05)
        w_ = math.sin(TAU * 1.6 * t)
        g = math.exp(-5 * (t - DOG)) if t > DOG else 0
        b.ayarla(t, (YR[0], YR[1], YR[2] + .025 * math.sin(3 * t) + .05 * g), DN, .04 * w_ + .10 * g, .10 * g, 1.25 + .07 * w_ + .12 * m * math.sin(40 * t) * (t < DOG) - .30 * gecis(t, DOG, DOG + .6), 1, .15 * math.sin(2.6 * t), (.12 * math.sin(2 * t) - .10, .16 * (1 - m), .05 * w_), .95 if t > .15 else .3)
        b.yuz.ayarla((1.05 + .25 * gecis(t, DOG, DOG + .1)) * kirp(t, .3) if not .0 < DOG - t < .28 else .05, (0, -.35 if t < 1.3 else 0), -.3 if t < DOG else .9, .22 + .55 * gecis(t, DOG, DOG + .1), .5, -.5 if t < DOG else 0)
        q = gecis(t, .30, .50) * (1 - gecis(t, DOG - .55, DOG - .40))          # keseden bakan minik
        bk.location = p + u * (.02 + .02 * q) + [0, 0, -.10 + .155 * q]
        bk.rotation_euler, bk.scale = (0, .10 * math.sin(7 * t), .25 + .5 * math.sin(3.2 * t)), (.235 if q > .02 else 1e-4,) * 3
        v.fiskir(t, [DOG + .028 * i for i in range(18)], p, H, .75)
        kb.ayarla(t - DOG)
        s.location, s.scale = (-.46, -.10, 1.33 + .02 * math.sin(4 * t)), (max(1e-4, zipla(t - 1.30) if t > 1.30 else 0),) * 3
        s.rotation_euler = (0, 0, .5 * math.sin(3 * t))
        w = yumusat(t / sure)
        c.bak(np.array([.08 - .14 * w, -2.75 + .16 * w - .10 * g, 1.10]) + el_titremesi(t, .007) + [.012 * g * math.sin(80 * t), 0, .012 * g * math.sin(97 * t)], (0, 0, 1.24))
    return kare


# ---------------------------------------------------------------- 2. cümle
def c_dans(sure):
    """Dişi denizatı süzülüp göz kırpıyor; arkada hayran baba."""
    dz = deniz(2)
    a, b = DenizAti(**ANNE), DenizAti(**BABA)
    s = simge(False, .11)
    H = Ucusan([kalp3(.075, "#FF2E4C").data], 9, (.60, .55, 1.42), (.12, .05, .26), (.6, 1.1), .6, 5, .3)
    for o in [q for q in bpy.data.objects if q.name.startswith("kalp")]:
        o.hide_render = o.location.length < 1e-6
    c = Kamera(35)

    def kare(t):
        dz(t)
        m = 1 - (1 - gecis(t, 0, .42)) ** 2
        a.ayarla(t, (-.18 - .5 * (1 - m), -.15, .96 + .03 * math.sin(5 * t)), .42 + (1 - m) * 5.2, .10 * math.sin(4 * t), 0, 0, .8 + .2 * math.sin(4 * t), .25 * math.sin(4 * t), (-.20, 0, .14 * math.sin(4 * t)))
        a.yuz.ayarla((1.1, .05) if .50 < t < .72 else 1.1, (0, 0), 1.0, .10, .6)
        b.ayarla(t, (.60, .62, .78 + .03 * math.sin(6 * t)), -.6, .08 * math.sin(8 * t), 0, 0, 1, 0, (-.10, 0, .10 * math.sin(8 * t)))
        b.yuz.ayarla(1.35, (-.5, 0), 1.0, .35, .9)
        H.ayarla(t, 1)
        s.location, s.scale = (.24, -.30, 1.50), (max(1e-4, zipla(t - .22) if t > .22 else 0),) * 3
        s.rotation_euler = (0, 0, .5 * math.sin(5 * t))
        w = yumusat(t / sure)
        c.bak(np.array([.06 - .10 * w, -2.75 + .25 * w, 1.10]) + el_titremesi(t, .007), (.05, 0, 1.0))
    return kare


def c_yumurta(sure):
    """Yumurtalar annenin karnından babanın kesesine akıyor."""
    dz = deniz(1)
    a, b = DenizAti(**ANNE), DenizAti(**BABA)
    B0 = (.34, 0, .94)
    b.ayarla(0, B0, -.85, karin=.5, kese=1)
    p, u = b.kese_yeri()
    M = [yumurta_mesh(.040, r) for r in ("#FF9A5A", "#FFB04A", "#FF7F6A")]
    E = [ekle(bpy.data.objects.new("yumurta", M[i % 3])) for i in range(26)]
    r = np.random.default_rng(3)
    F = r.normal(0, .035, (26, 3))
    c = Kamera(35)

    def kare(t):
        dz(t)
        yer = (-.36, 0, 1.12 + .02 * math.sin(4 * t))
        a.ayarla(t, yer, .80, .05 * math.sin(6 * t), 0, .35 * (1 - .8 * t / sure), .75, .2 * math.sin(3 * t), (.10, .22, 0))
        a.yuz.ayarla(1.0 * kirp(t, .4), (.3, -.5), .9, .12, .4)
        k = np.clip((t - .30) / (sure - .3), 0, 1)
        dl = .05 * abs(math.sin(12 * t)) * (t > .4)
        b.ayarla(t, (B0[0], B0[1], B0[2] + .015 * math.sin(4 * t)), -.85, .03 * math.sin(6 * t + 1), 0, .5 + .45 * k + dl, 1, 0, (.10, .30, 0), 1)
        b.yuz.ayarla(1.25, (0, -.6), .8, .30 + .10 * math.sin(12 * t), .8)
        kay = np.array([yer[0] + .16, -.14, yer[2] - .14])
        for i, o in enumerate(E):
            z = (t - .06 - .058 * i) / .50
            if not 0 < z < 1:
                o.scale = (1e-4,) * 3
                continue
            q = kay + (p + u * .02 - kay) * z + np.array([0, -.05, .30]) * 4 * z * (1 - z) * .55 + F[i] * math.sin(math.pi * z)
            o.location, o.rotation_euler, o.scale = q, (5 * z, 3 * z + i, 0), (min(1, z * 6),) * 3
        w = yumusat(t / sure)
        c.bak(np.array([.08 - .14 * w, -2.75 + .26 * w, 1.20]) + el_titremesi(t, .007), (0, 0, 1.11))
    return kare


def c_kese(sure):
    """Yakın plan: son yumurtalar keseye düşüyor, kese kapanıyor."""
    dz = deniz(3, .70, False, (0, 0, .95))
    b = DenizAti(**BABA)
    YR = (.10, 0, .92)
    b.ayarla(0, YR, -.42, karin=.95, kese=1)
    p, u = b.kese_yeri()
    M = [yumurta_mesh(.046, r) for r in ("#FF9A5A", "#FFB04A", "#FF7F6A")]
    E = [ekle(bpy.data.objects.new("yumurta", M[i % 3])) for i in range(9)]
    ok = ekle(bpy.data.objects.new("ok", ok_mesh("#FF3B4E", .30, .050)))
    KAP = 1.12
    kv = Patlama([kivilcim_mesh(.008, "#FFF3A0", 1.8)], 34, p, (.4, 1.2), (0, -.7, .4), 1.5, .2, 2.0, sure=.8)
    c = Kamera(35)

    def kare(t):
        dz(t)
        kp = gecis(t, KAP, KAP + .16)
        e = math.exp(-6 * (t - KAP - .1)) * math.sin(24 * (t - KAP - .1)) if t > KAP + .1 else 0
        dl = sum(math.exp(-14 * (t - .12 * i - .30)) for i in range(7) if t > .12 * i + .30)
        b.ayarla(t, (YR[0], YR[1], YR[2] + .012 * math.sin(3 * t)), -.42, .03 * math.sin(5 * t), 0, .92 + .05 * min(dl, 1.4) + .10 * e, 1, .1 * math.sin(3 * t), (.16, .34 - .30 * kp, 0), 1 - .97 * kp)
        b.yuz.ayarla(1.15 * kirp(t, .2) if t < 1.35 else .05, (0, -.8 if t < KAP else 0), 1.0, .15 + .35 * (t < .9) * abs(math.sin(9 * t)), .5)
        for i, o in enumerate(E):
            z = (t - .12 * i) / .30
            q = p + u * .03 + np.array([-.06 + .05 * (i % 3), -.05, .62 * (1 - z) - .06])
            o.location, o.rotation_euler, o.scale = q, (4 * z, 2 * z, 0), (1.0 if 0 < z < 1 and t < KAP - .02 else 1e-4,) * 3
        o_ = .03 * math.sin(10 * t)
        ok.location, ok.scale = p + u * .03 + [-.09 - abs(o_), -.02, .02], (1.35 * max(1e-4, zipla(t - .16) if t > .16 else 0),) * 3
        ok.rotation_euler = (0, .18, .25)
        kv.ayarla(t - KAP - .10)
        w = yumusat(t / sure)
        c.bak(np.array([.02 - .10 * w, -1.98 + .22 * w, 1.20]) + el_titremesi(t, .006), (.0, 0, 1.12 + .01 * w))
    return kare


# ---------------------------------------------------------------- 3. cümle
def yuzlu_yumurta():
    """Uyuyan ve uyanan yüzlü yumurtalar."""
    R = []
    for acik in (False, True):
        y = Yapi()
        r = .13
        y.kure((r, r, r * 1.10), m_plastik("yumurtaY%d" % acik, "#FFB45E" if acik else "#FF9A62", .2, isima=.36 if acik else .16), nu=20, nv=32)
        k = malzeme("yumurta_goz", srgb("#3A1410"), .3, kat=.5)
        for q in (1, -1):
            if acik:
                y.kure((.026, .014, .032), k, c=(.046 * q, -.120, .022), nu=10, nv=14)
                y.kure(.009, m_plastik("goz_isik", "#FFFFFF", .3, isima=1.2), c=(.040 * q, -.134, .034), nu=6, nv=8)
            else:
                a = np.linspace(-1, 1, 9)
                y.boru(np.stack([.046 * q + .024 * a, -.128 + .006 * a ** 2, .018 + .014 * a ** 2], -1), .0050, k, n=7)
            y.kure((.018, .008, .012), m_plastik("yumurta_yanak", "#FF5A5A", .6, isima=.1), c=(.080 * q, -.102, -.018), nu=7, nv=10)
        a = np.linspace(-1, 1, 11)
        y.boru(np.stack([.026 * a, -.130 + .004 * a ** 2, -.020 + .012 * a ** 2], -1), .0055, k, n=7)
        y.kure(r * .15, m_plastik("goz_isik", "#FFFFFF", .3, isima=1.2), c=(-r * .46, -r * .66, r * .62), nu=6, nv=9)
        R.append(y.mesh("yuzlu", 60))
    return R


def c_icerisi(sure):
    """Kesenin içi: sıcacık bir yuva; yumurtalar parlayıp uyanıyor."""
    oda_havasi("#FFC49A", .50, "#FF8A5A", .05, .35)
    y = Yapi()
    a, q = np.meshgrid(np.linspace(0.02, math.pi - .02, 80), np.linspace(0, TAU, 140, endpoint=False), indexing="ij")
    R = 1 + .07 * np.sin(9 * q + 3 * np.sin(4 * a)) + .05 * np.sin(14 * a + 2 * np.sin(5 * q))
    y.izgara(np.stack([1.75 * R * np.sin(a) * np.cos(q), .9 + np.where(np.sin(q) > 0, 1.7, 4.4) * R * np.sin(a) * np.sin(q), 1.0 + 2.5 * R * np.cos(a)], -1), malzeme("kese_duvar", srgb("#FFB49C"), .50, leke=.22, leke_olcek=2.2, isima=.16, kabart=(3.0, .8)), kv=True)
    y.nesne("kese_duvar", 60)
    U, A = yuzlu_yumurta()
    r = np.random.default_rng(6)
    P = [(0, .10, 1.02, 1.55), (-.44, .30, 1.34, 1.15), (.46, .25, 1.36, 1.15), (-.46, .15, .70, 1.10), (.45, .20, .68, 1.15), (.02, .60, 1.62, 1.1), (0, .45, .44, 1.0), (-.80, .9, 1.02, 1.1), (.82, .9, 1.02, 1.1), (-.65, 1.2, 1.78, 1.1), (.68, 1.2, 1.80, 1.1), (-.70, 1.1, .30, 1.1), (.72, 1.1, .28, 1.1)]
    E = [(ekle(bpy.data.objects.new("uyuyan", U)), ekle(bpy.data.objects.new("uyanan", A)), p, r.uniform(0, 6)) for p in P]
    UY = 1.10
    H = Patlama([kalp3(.060, k).data for k in ("#FF2E4C", "#FFFFFF")], 34, (0, -.1, 1.05), (.8, 2.0), (0, -.2, .8), 1.5, .2, 2.0, sure=1.2)
    for o in [z for z in bpy.data.objects if z.name.startswith("kalp")]:
        o.hide_render = o.location.length < 1e-6
    T = Ucusan([kivilcim_mesh(.007, "#FFF0B0", 1.8)], 60, (0, .3, 1.0), (.8, .5, 1.0), (.5, 1.5), .22, 7, .3)
    ha = hale(1.0, "#FFE0A0", .9, 1.7)
    ha.location = (0, 1.4, 1.02)
    lamba((0, .9, 1.0), 26, "#FFC080", .3)
    alan_isigi((-1.2, -1.8, 2.2), (0, 0, 1.0), 34, .9, "#FFF0E0")
    alan_isigi((1.2, -1.6, .4), (0, 0, 1.0), 14, .7, "#FF9AB0")
    c = Kamera(35)

    def kare(t):
        for i, (o, u, p, f) in enumerate(E):
            an = UY + .035 * i
            z = zipla(t - an) if t > an else 0
            yer = (p[0] + .015 * math.sin(2 * t + f), p[1], p[2] + .025 * math.sin(2.6 * t + f))
            for n, v in ((o, t <= an), (u, t > an)):
                k = p[3] * ((1 + .02 * math.sin(3 * t + f)) if n is o else (.75 + .30 * z))
                n.location, n.scale = yer, (k if v else 1e-4,) * 3
                n.rotation_euler = (0, .10 * math.sin(2.2 * t + f) + (.16 * math.sin(14 * t + f) if n is u else 0), .3 * math.sin(1.3 * t + f))
        H.ayarla(t - UY)
        T.ayarla(t, 1)
        ha.scale = (.55 + .55 * gecis(t, UY - .1, UY + .25) + .05 * math.sin(6 * t),) * 3
        w = yumusat(t / sure)
        c.bak(np.array([.10 - .20 * w, -2.35 + .35 * w, 1.06]) + el_titremesi(t, .008), (0, .2, 1.0))
    return kare


def c_hafta(sure):
    """Takvim haftaları çeviriyor, karın her hafta büyüyor."""
    dz = deniz(2)
    b = DenizAti(**BABA)
    AN = (.04, .52, 1.00)
    S = []
    for i in range(3):
        k = kok("sayfa")
        o = resimli("sayfa", .56, .56 * 760 / 700, m_resim("hafta_%d" % (i + 1), .6, isima=.18), kalin=.012)
        o.parent, o.location = k, (0, 0, -.304)
        k.location = (-.40, -.16 + .016 * i, 1.70)
        S.append(k)
    y, m = Yapi(), m_plastik("takvim_ark", "#22384F", .5)
    y.kutu((-.30, .0, -.63), (.30, .03, .03), m, .015)
    for q in (-.16, .16):
        halka_ = np.linspace(0, TAU, 17)
        y.boru(np.stack([q + 0 * halka_, -.02 + .035 * np.cos(halka_), .01 + .035 * np.sin(halka_)], -1), .009, malzeme("halka", srgb("#DDE3EC"), .2, metal=.8), n=8)
    y.nesne("takvim_ark", 40).location = (-.40, -.12, 1.70)
    c = Kamera(35)

    def kare(t):
        dz(t)
        n = sum(t > a for a in AN)
        son = t - AN[n - 1] if n else 0
        e = math.exp(-6 * son) * math.sin(22 * son)
        kr = (.35, .70, 1.02, 1.38)
        g = kr[max(0, n - 1)] + (kr[n] - kr[max(0, n - 1)]) * (1 - math.exp(-16 * son)) if n else kr[0]
        b.ayarla(t, (.36, .05, .94 + .02 * math.sin(3 * t)), -.62, .05 * math.sin(3 * t), 0, g + .16 * e, 1, .12 * math.sin(2.4 * t), (.12, .22, .05 * math.sin(4 * t)), .0, ez=.05 * e)
        b.yuz.ayarla((1.0, 1.15, 1.35)[max(0, n - 1)] * kirp(t, .5), (0, -.7), (.8, .3, -.4)[max(0, n - 1)], .12 + .14 * n, .3 * n, -.25 * (n - 1))
        for i, k in enumerate(S):                                    # yaprak yukarı savrulup düşüyor
            u = np.clip((t - AN[i + 1]) / .40, 0, 1) if i < 2 else 0
            k.rotation_euler = (-2.6 * u, .5 * u, .3 * u)
            k.location = (-.40 + .30 * u, -.16 + .016 * i - .5 * u, 1.70 + .9 * u)
            k.scale = (1 if u < 1 else 1e-4,) * 3
        w = yumusat(t / sure)
        c.bak(np.array([.08 - .14 * w, -2.75 + .22 * w, 1.14]) + el_titremesi(t, .007), (0, 0, 1.03))
    return kare


# ---------------------------------------------------------------- 4. cümle
def c_zaman(sure):
    """Çalar saat çalıyor; babanın karnı kasılıyor."""
    dz = deniz(3)
    b = DenizAti(**BABA)
    s, sk = calar_saat("#E8283C"), kok("saat")
    s.parent, s.location = sk, (0, 0, -.085)
    ter = Terler(b.bas, [(-.13, -.06, .11), (.13, -.06, .11), (.06, -.05, .17)], .034, 1.8)
    KAS = .78
    X = []
    for i in range(10):                                             # sarsıntı çizgileri
        y, a = Yapi(), TAU * i / 10
        d = np.array([math.cos(a), 0, math.sin(a)])
        y.boru(np.stack([d * .33, d * .40, d * .47]), [.006, .014, .004], m_plastik("cizgi", "#FFE04A", .4, isima=.6), n=8)
        o = y.nesne("cizgi", 50)
        X.append(o)
    c = Kamera(35)

    def kare(t):
        dz(t)
        z = gecis(t, 0, .10)
        sk.location = (-.42 + .012 * math.sin(90 * t), -.25, 1.38 + .05 * abs(math.sin(16 * t)))
        sk.rotation_euler, sk.scale = (0, .16 * math.sin(70 * t) * z, .35), (2.75,) * 3
        k = gecis(t, KAS - .05, KAS + .08)
        n = math.sin(TAU * 3.4 * (t - KAS)) * k
        b.ayarla(t, (.30 + .010 * math.sin(75 * t) * k, 0, .96 + .02 * math.sin(3 * t)), -.60, .04 * math.sin(20 * t) * k, .05 * k, 1.32 - .26 * max(0, n) * k, 1 - .35 * k, .35 * k * max(0, n), (.10, .10 + .15 * k, .05 * n), .25 * k * max(0, n), ez=.03 * n)
        b.yuz.ayarla(1.45 if t < KAS else .05, (-.4, .1), -.6, .55 if t < KAS else .42, .9 * (1 - k), .8 * k - .4, dis=t >= KAS)
        ter.ayarla(t, .4 + .6 * k)
        for i, o in enumerate(X):
            u = (t * 3.4 + .1 * (i % 2)) % 1
            o.location, o.scale = (.24, -.35, .88), ((.92 + .30 * u) * k * (1 - .8 * u) + 1e-4,) * 3
        w = yumusat(t / sure)
        c.bak(np.array([.08 - .14 * w, -2.70 + .28 * w, 1.14]) + el_titremesi(t, .007 + .008 * k), (0, 0, 1.03))
    return kare


def c_dogum(sure):
    """Her kasılmada keseden bir küme yavru fışkırıyor."""
    dz = deniz(1, .72)
    b = DenizAti(**BABA)
    YR, DN = (.30, 0, .98), -.80
    b.ayarla(0, YR, DN, karin=1.1, kese=1)
    p, u = b.kese_yeri()
    AN = (.05, .46, .87, 1.28)
    v = Yavrular(84, .165, 8)
    H = cevre(84, 9, (-.10, -.1, 1.12), (.20, .98), (.16, .92), (-.75, .9), (YR[0] - .06, 1.42), .30)
    kb = [kabarcik_patla(26, p, (u[0], u[1], .5), 4 + i) for i in range(4)]
    Z = [AN[i % 4] + .016 * (i // 4) for i in range(84)]
    c = Kamera(35)

    def kare(t):
        dz(t)
        g = sum(math.exp(-7 * (t - a)) for a in AN if t > a)
        once = max(0, max((1 - (a - t) / .16 for a in AN if 0 < a - t < .16), default=0))
        b.ayarla(t, (YR[0] + .10 * g, YR[1] + .05 * g, YR[2] + .03 * g + .02 * math.sin(3 * t)), DN, .14 * g, -.10 * g, 1.30 - .20 * t / sure + .16 * once - .25 * min(g, 1), 1 - .5 * min(g, 1), -.25 * g, (.05, .05 - .20 * g, .10 * g), 1)
        b.yuz.ayarla(.05 if once > .1 else 1.45, (-.4, 0), .3, .35 + .55 * min(1, g), .9, -.2)
        v.fiskir(t, Z, p, H, .80)
        for k, a in zip(kb, AN):
            k.ayarla(t - a)
        w = yumusat(t / sure)
        c.bak(np.array([.08 - .14 * w, -2.80 + .10 * w, 1.12]) + el_titremesi(t, .007) + [.012 * g * math.sin(80 * t), 0, .012 * g * math.sin(97 * t)], (0, 0, 1.02))
    return kare


# ---------------------------------------------------------------- 5. cümle
def c_tur(sure):
    """Türüne göre: boy boy, renk renk babalar."""
    dz = deniz(2, .80)
    T = [(DenizAti("#34C8B0", "#D6FFF2", "#138A7A", biyik=True), (-.56, .10, .66), .50, .22, .55), (DenizAti("#FF5F8A", "#FFE0E8", "#B8254E", biyik=True), (-.14, .30, .92), .78, .10, .95), (DenizAti("#FFB62A", "#FFF3C8", "#C9720E", biyik=True), (.44, .15, 1.10), 1.12, -.35, 1.35)]
    c = Kamera(35)

    def kare(t):
        dz(t)
        for i, (b, p, k, d, kr) in enumerate(T):
            f = .04 + .20 * i
            z = zipla(t - f) if t > f else 0
            e = math.exp(-5 * max(0, t - f - .2)) * math.sin(20 * max(0, t - f - .2))
            b.ayarla(t, (p[0], p[1], p[2] + .02 * math.sin(4 * t + i) - .5 * (1 - z)), d, .07 * math.sin(5 * t + 2 * i), 0, kr + .10 * e, 1, .1 * math.sin(3 * t + i), (.05 * math.sin(3 * t + i) - .3 * d, .08, .08 * math.sin(5 * t + 2 * i)), 0, max(1e-3, k * z))
            b.yuz.ayarla(1.05 * kirp(t, .5 * i), (0, 0), 1.0, .10 + .15 * (i == 1), .4)
        w = yumusat(t / sure)
        c.bak(np.array([.08 - .14 * w, -3.0 + .22 * w, 1.14]) + el_titremesi(t, .007), (0, .1, 1.08))
    return kare


def c_bin(sure):
    """1000+ yazısının çevresinde dönen yüzlerce yavru."""
    dz = deniz(3, .9, False, kab=14)
    n = 330
    v = Yavrular(n, .115, 12)
    r = np.random.default_rng(13)
    A, R, Z, Y = r.uniform(0, TAU, n), r.uniform(.62, 1.75, n) ** 1.0, r.uniform(-.95, 1.10, n), None
    o = yazi3("1000+", .66, m_plastik("bin", "#FFD21E", .3, isima=.32), .16, .022, kenar=m_plastik("bin_k", "#D8283C", .4, isima=.12), en=1.12)
    kf = Patlama(konfeti_mesh(b=.020), 70, (0, .2, 1.1), (1.2, 3.0), (0, -.1, 1), 1.2, 1.6, 1.5, sure=1.4)
    c = Kamera(35)

    def kare(t):
        dz(t)
        m = 1 - (1 - gecis(t, 0, .40)) ** 2
        for i in range(n):
            a = A[i] + (1.5 / R[i]) * t + 2.0 * (1 - m)
            q = R[i] * (.35 + .65 * m)
            x, y = q * math.cos(a), max(-.12 + .3 * (i % 5) / 5, .75 + q * math.sin(a))
            v.koy(i, (x, y, 1.05 + Z[i] + .04 * math.sin(4 * t + v.f[i])), a + math.pi, .2 * math.sin(6 * t + v.f[i]), m)
        z = zipla(t - .04) if t > .04 else 0
        o.location, o.scale = (0, -.42, .92 + .02 * math.sin(9 * t)), (max(1e-4, z),) * 3
        o.rotation_euler = (0, .02 * math.sin(6 * t), .06 * math.sin(5 * t))
        kf.ayarla(t - .10)
        w = yumusat(t / sure)
        c.bak(np.array([.08 - .14 * w, -2.75 + .25 * w, 1.12]) + el_titremesi(t, .007), (0, 0, 1.05))
    return kare


def c_son(sure):
    """Aile fotoğrafı: bitkin baba, gururlu anne, kalabalık yavrular."""
    dz = deniz(1, .72)
    a, b = DenizAti(**ANNE), DenizAti(**BABA)
    v = Yavrular(64, .165, 21)
    H = cevre(64, 22, (0, 0, 1.12), (.30, 1.0), (.50, .92), (-.4, 1.0), (.0, 1.30), .52)
    OP = .62
    K = Ucusan([kalp3(.070, "#FF2E4C").data], 12, (-.02, -.05, 1.62), (.30, .05, .22), (.6, 1.1), .5, 5, .3)
    for o in [z for z in bpy.data.objects if z.name.startswith("kalp")]:
        o.hide_render = o.location.length < 1e-6
    c = Kamera(35)

    def kare(t):
        dz(t)
        m = gecis(t, OP - .20, OP)
        b.ayarla(t, (.24, 0, .92 + .02 * math.sin(2.4 * t)), -.38, .12 + .05 * math.sin(2.4 * t), 0, .12, .8, .1 * math.sin(2 * t), (-.16, .10, .16 * math.sin(2.6 * t)))
        b.yuz.ayarla((.55 + .05 * math.sin(3 * t), .42) if t < OP else 1.3, (.25 * math.sin(5 * t), .15), .4 if t < OP else 1.0, .30, .2, -.6 if t < OP else 0)
        a.ayarla(t, (-.34 + .06 * m, -.02, 1.0 + .02 * math.sin(2.4 * t + 1)), .45 + .55 * m, .06 + .10 * m, 0, 0, .9, .1, (.12 + .10 * m, .04, .05))
        a.yuz.ayarla(1.05 if t < OP else .05, (.4, 0), 1.0, .05 if t > OP else .18, .4)
        for i, h in enumerate(H):
            f = v.f[i]
            v.koy(i, (h[0], h[1], h[2] + .035 * abs(math.sin(5 * t + f))), .5 * math.sin(1.7 * t + f) * .5, .16 * math.sin(5 * t + f), 1)
        K.ayarla(t, m)
        w = yumusat(t / sure)
        c.bak(np.array([.08 - .14 * w, -2.85 + .22 * w, 1.10]) + el_titremesi(t, .007), (0, 0, 1.02))
    return kare


CEKIM = {k[2:]: v for k, v in list(globals().items()) if k.startswith("c_")}
if __name__ == "__main__":
    main(CEKIM)
