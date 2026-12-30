"""Eski Yunan dünyası: ak sakallı Diyojen, küp evi, altın zırhlı Büyük İskender, yağız atı, askerler, tapınak, serviler, eşyalar ve hediyeler."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from canli import Govde, goz  # noqa: E402
from kutuphane import GV, kumas  # noqa: E402
from okyanus import kok  # noqa: E402
from ortak import m_plastik, m_resim, resimli  # noqa: E402
from varlik import _ara, _dag, halka  # noqa: E402
from yapi import TAU, Yapi, ekle, malzeme, rot, srgb, tas  # noqa: E402

KIL, ALTIN = "#C8743C", "#F0B030"


def m_altin2(k=.55):
    return malzeme(f"hel_altin{k}", srgb(ALTIN), .26, metal=k, isima=.10)


def m_sakal(renk="#F6F2EA"):
    return malzeme("hel_sakal" + renk, srgb(renk), .85, kabart=(46, .5), leke=.10, leke_olcek=30, isima=.06)


# ---------------------------------------------------------------- Diyojen
def diyojen_ek(kusak="#7A4A26", sakal="#F6F2EA"):
    """Kel tepe, gür ak sakal, omuzdan çapraz yamalı örtü."""
    def ek(y, G, B):
        m = m_sakal(sakal)
        for c, r in (((.080, 0, 1.560), (.044, .062, .040)), ((.092, 0, 1.512), (.048, .070, .052)), ((.092, 0, 1.452), (.044, .058, .058)), ((.084, 0, 1.394), (.032, .038, .056)), ((.074, .008, 1.346), (.018, .020, .036))):
            y.kure(r, m, c=c, nu=11, nv=18, M=B)
        for s in (1, -1):
            for c, r in (((.030, .083, 1.640), (.030, .020, .044)), ((.050, .076, 1.594), (.036, .026, .044)), ((.066, .060, 1.552), (.040, .036, .048)), ((.074, .046, 1.492), (.036, .036, .052)), ((.070, .034, 1.432), (.030, .030, .048)),
                         ((-.020, .092, 1.700), (.034, .022, .038)), ((-.055, .082, 1.692), (.036, .028, .044)), ((-.085, .056, 1.690), (.030, .036, .046)), ((-.040, .094, 1.660), (.034, .020, .036))):
                y.kure(r, m, c=(c[0], c[1] * s, c[2]), nu=9, nv=14, M=B)
        y.kure((.026, .050, .044), m, c=(-.098, 0, 1.685), nu=9, nv=14, M=B)
        k = kumas(kusak, .9)                                       # çapraz örtü ve ip kemer
        y.boru(_ara([(-.10, .205, 1.40), (.02, .190, 1.462), (.135, .110, 1.400), (.200, -.010, 1.250), (.185, -.120, 1.100), (.090, -.205, .990), (-.06, -.215, .950)], 7), _dag([.046, .066, .072, .076, .070, .060, .040], 43), k, n=14, basik=.42, M=G)
        y.boru(_ara([(-.10, .205, 1.40), (-.175, .060, 1.300), (-.185, -.090, 1.120), (-.06, -.215, .950)], 7), _dag([.046, .066, .066, .040], 22), k, n=12, basik=.42, M=G)
        halka(y, .168, .205, .985, .016, malzeme("hel_ip", srgb("#E3C48C"), .9), n=44, m=8, M=G)
        y.kutu((.185, -.075, 1.255), (.232, -.015, 1.320), kumas("#5E7F8C"), .008, M=G)            # yama
    return ek


def oturan_bacak(etek="#C29A62", ten="#C98B5E", ac=.0):
    """Yere oturup ayaklarını uzatmış kişinin bacakları (Kisi eksenlerinde: +X ileri, oturduğu yer z=.80). ac: ayakların açılması."""
    y, k, t = Yapi(), kumas(etek), malzeme("hel_ten" + ten, srgb(ten), .5)
    y.kure((.190, .215, .150), k, c=(.02, 0, .930), nu=12, nv=22)
    for s in (1, -1):
        P = _ara([(.02, .088 * s, .920), (.30, (.105 + .02 * ac) * s, 1.030), (.62, (.115 + .06 * ac) * s, .885), (.70, (.115 + .08 * ac) * s, .868)], 6)
        y.boru(P[:9], _dag([.112, .098, .088], 9), k, n=18)
        y.boru(P[7:], _dag([.068, .058, .042, .040], len(P) - 7), t, n=16)
        a = (.74, (.120 + .09 * ac) * s, .905)
        y.kure((.044, .050, .105), t, c=(a[0], a[1], a[2] + .040), nu=11, nv=16)
        for i in range(5):
            y.kure(.019 - .0018 * i, t, c=(a[0] + .010, a[1] + (.034 - .018 * i) * -s, a[2] + .138 - .006 * i), nu=7, nv=10)
    return y.nesne("bacak", 60)


def ayakta_bacak(ten="#C98B5E", sandal="#6B4022", zirh=False):
    """Ayakta duran, çıplak bacaklı ve sandaletli (zirh: altın dizlikli) bacaklar; tabanı z=0."""
    y, t, d = Yapi(), malzeme("hel_ten" + ten, srgb(ten), .5), malzeme("hel_sandal" + sandal, srgb(sandal), .6)
    for s in (1, -1):
        y.boru(np.array([[0, .092 * s, .86], [.006, .100 * s, .60], [.012, .104 * s, .40], [0, .106 * s, .09]]), [.094, .076, .068, .050], t, n=18)
        y.kure((.120, .062, .044), t, c=(.045, .108 * s, .050), nu=10, nv=16)
        y.kutu((-.075, .108 * s - .062, 0), (.170, .108 * s + .062, .024), d, .020)
        for x in (.03, .09):
            y.boru(np.array([[x, .108 * s - .062, .02], [x, .108 * s, .098 - .3 * (x - .03)], [x, .108 * s + .062, .02]]), .010, d, n=7)
        if zirh:
            y.boru(np.array([[.016, .102 * s, .50], [.022, .104 * s, .36], [.008, .106 * s, .15]]), [.080, .078, .062], m_altin2(), n=18)
            y.kure((.040, .056, .056), m_altin2(), c=(.066, .102 * s, .50), nu=9, nv=14)
    return y.nesne("bacak", 60)


# ---------------------------------------------------------------- İskender ve askerler
def pelerin_yuz(y, G, renk, t, ruz=.35, boy=1.30, gen=.25, acil=.28):
    u, v = np.meshgrid(np.linspace(0, 1, 22), np.linspace(-1, 1, 25), indexing="ij")
    kiv = (.018 + .055 * u) * np.sin(v * 8.5 + t * 7 - u * 4) * u ** .6
    P = np.stack([-.150 - .06 * u - ruz * u ** 1.5 * (1 + .10 * np.sin(5 * t)) + .14 * v ** 2 * (1 - .85 * u) + kiv, v * (gen + acil * u ** 1.1) + .03 * u * np.sin(6 * t + 3 * u), 1.462 - boy * (u - .20 * ruz * u ** 2.2) - .05 * v ** 2 * (1 - u)], -1)
    m = kumas(renk, .8)
    y.izgara(P, m, M=G)
    y.izgara((P + [-.014, 0, 0])[::-1], m, M=G)


def iskender_ek(D, pel="#C2202E", sac="#B8722C", zirh=True, tac=True, migfer=False):
    """Kıvırcık saç, altın taç, altın zırh, deri püsküller, savrulan pelerin. D: {"t": zaman, "ruz": rüzgâr}."""
    def ek(y, G, B):
        al, ko = m_altin2(), malzeme("hel_deri", srgb("#8A3B1E"), .6)
        if migfer:
            migfer_ciz(y, B, pel)
        else:
            m = malzeme("hel_sac" + sac, srgb(sac), .7, kabart=(60, .4), leke=.25, leke_olcek=22)
            r = np.random.default_rng(3)
            for i in range(110):                                    # Fibonacci dizilişiyle kıvırcıklar
                z = 1 - 2 * (i + .5) / 110
                a = i * 2.399963
                d = np.array([math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z])
                if d[2] < -.45 or (d[0] > .30 and d[2] < .66) or (d[0] > .0 and d[2] < -.05):
                    continue
                y.kure(r.uniform(.026, .034), m, c=np.array([-.004, 0, 1.690]) + d * [.118, .106, .118], nu=7, nv=10, M=B)
            if tac:
                halka(y, .124, .110, 1.755, .010, al, n=44, m=8, M=B)
                for s in (1, -1):
                    for k in range(5):
                        a = s * (.22 + .24 * k)
                        q = B @ tas(.126 * math.cos(a), .112 * math.sin(a), 1.768 + .004 * k) @ rot("Z", a) @ rot("X", -s * .85)
                        y.kure((.006, .013, .030), al, nu=6, nv=10, M=q)
                y.kure(.016, malzeme("hel_yakut", srgb("#E0203A"), .12, kat=1.0, isima=.25), c=(.134, 0, 1.760), nu=9, nv=14, M=B)
        if zirh:
            y.donel([(k[0], k[1] * 1.075 + .004, k[2] * 1.055 + .004) for k in GV if .94 <= k[0] <= 1.38], al, n=44, M=G)
            for s in (1, -1):
                y.kure((.036, .086, .052), al, c=(.150, .080 * s, 1.330), nu=11, nv=18, M=G)
                y.boru(_ara([(.120, .120 * s, 1.385), (.030, .150 * s, 1.475), (-.110, .130 * s, 1.420)], 6), .034, al, n=12, basik=.45, M=G)
                for i, z in enumerate((1.225, 1.155, 1.090)):
                    y.kure((.022, .044 - .004 * i, .028), al, c=(.168, .046 * s, z), nu=8, nv=12, M=G)
            y.kure((.018, .034, .034), malzeme("hel_yakut", srgb("#E0203A"), .12, kat=1.0, isima=.25), c=(.176, 0, 1.405), nu=9, nv=14, M=G)
            y.donel([(.96, .168, .208), (.72, .205, .245), (.66, .218, .258)], kumas("#B3202A"), n=36, M=G)
            for i in range(18):
                a = TAU * i / 18
                p = lambda R, z: (R * .86 * math.cos(a), R * math.sin(a), z)
                y.boru(np.array([p(.214, .985), p(.240, .87), p(.262, .74)]), [.024, .027, .025], ko, n=8, basik=.35, M=G)
                y.kure((.016, .016, .020), al, c=p(.268, .735), nu=6, nv=9, M=G)
            halka(y, .184, .222, .985, .020, al, n=44, m=8, M=G)
        pelerin_yuz(y, G, pel, D.get("t", 0), D.get("ruz", .35))
        for s in (1, -1):
            y.kure((.022, .030, .030), al, c=(.098, .160 * s, 1.440), nu=8, nv=12, M=G)
    return ek


def migfer_ciz(y, B, sorguc="#C2202E"):
    """Yüzü açık bronz migfer ve kırmızı sorguç."""
    al = malzeme("hel_bronz", srgb("#D08A3A"), .28, metal=.6, isima=.07)
    M = B @ tas(-.006, 0, 0)
    y.donel([(1.700, .124, .112), (1.735, .126, .114), (1.785, .112, .102), (1.825, .080, .074), (1.845, .040, .038), (1.850, .001, .001)], al, n=36, M=M)
    halka(y, .126, .114, 1.706, .010, al, n=40, m=8, M=M)
    for s in (1, -1):
        y.kure((.030, .012, .058), al, c=(.040, .106 * s, 1.640), nu=9, nv=14, M=M)
    a = np.linspace(-.25, 3.0, 26)
    m = malzeme("hel_sorguc" + sorguc, srgb(sorguc), .8, kabart=(60, .5), isima=.05)
    P = np.stack([.132 * np.cos(a), 0 * a, 1.722 + .165 * np.sin(a)], -1)
    y.boru(P, _dag([.022, .046, .052, .050, .034, .012], 26), m, n=12, basik=.42, M=M)


def bacak_binici(ten="#C98B5E"):
    """At üstünde oturan kişinin iki yana sarkan bacakları (Kisi eksenlerinde)."""
    y, t, al = Yapi(), malzeme("hel_ten" + ten, srgb(ten), .5), m_altin2()
    for s in (1, -1):
        y.boru(_ara([(.02, .10 * s, .90), (.14, .235 * s, .80), (.10, .262 * s, .56), (.08, .258 * s, .36)], 6), _dag([.092, .078, .060, .046], 19), t, n=16)
        y.boru(np.array([[.112, .262 * s, .62], [.104, .262 * s, .50], [.088, .258 * s, .38]]), [.070, .068, .054], al, n=16)
        y.kure((.105, .050, .040), malzeme("hel_sandal#6B4022", srgb("#6B4022"), .6), c=(.12, .260 * s, .335), nu=9, nv=14)
    return y.nesne("bacak", 60)


# ---------------------------------------------------------------- at
def at(faz=None, sah=0.0, bas=(0, 0, 0), agiz=0.0, goz_=1.0, bak=(0, 0), kuyruk=0.0, adim=.022, renk="#3A2A26", yele="#171010", alin=True, t=0.0):
    """Yağız at: +X'e bakar, ayak tabanı z=0. sah: şahlanma açısı (rad); bas: (yana, aşağı, eğik)."""
    g, y = Govde(adim), Yapi()
    z0, K = .90 + (.02 * abs(math.sin(faz)) if faz is not None else 0), np.array([-.30, 0, .84])
    R = tas(*K) @ rot("Y", -sah) @ tas(*-K)
    T = lambda p: tuple((R @ np.array([*p, 1.0]))[:3])
    acik = "#%02X%02X%02X" % tuple(min(255, int(int(renk[i:i + 2], 16) * 1.35 + 10)) for i in (1, 3, 5))
    g.elips((0, 0, z0), (.40, .175, .200), renk, R, .06)
    g.elips((-.27, 0, z0 + .02), (.20, .182, .205), renk, R, .06)
    g.elips((.27, 0, z0 + .02), (.19, .170, .215), renk, R, .06)
    for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        yy = .095 * sy
        f = 0 if faz is None else faz + (0 if sx * sy > 0 else math.pi)
        dx, dz = (0, 0) if faz is None else (.16 * math.cos(f), .10 * max(0, math.sin(f)))
        if sx > 0:                                                  # ön bacaklar şahlanınca kıvrılır
            u = min(1, sah / .5)
            P = [(.27, yy, z0 - .10), (.29 + .20 * u + .5 * dx, yy, .48 + .22 * u + .5 * dz), (.29 + .10 * u + dx + .06 * u * sy, yy, .12 + .30 * u + dz)]
            P = [T(p) for p in P]
        else:
            P = [T((-.30, yy, z0 - .06)), (-.36 + .5 * dx - .05 * sah, yy, .46 + .5 * dz), (-.32 + dx, yy, .12 + dz)]
        g.yol(P, (.092, .050, .040), renk, .03)
        e = np.array(P[2]) - np.array(P[1])
        e /= np.linalg.norm(e)
        g.elips(tuple(np.array(P[2]) + e * .055 + [.010, 0, 0]), (.052, .046, .048), "#C9B79A" if sx < 0 else "#171010", k=.012)
    H = np.array([.62, 0, z0 + .52])
    g.kapsul(T((.33, 0, z0 + .08)), T(tuple(H + [-.05, 0, -.02])), .150, .082, renk, .07)
    B = R @ tas(*H) @ rot("Z", bas[0]) @ rot("Y", bas[1] + .55) @ rot("X", bas[2])
    g.elips((0, 0, 0), (.115, .072, .085), renk, B, .03)
    g.elips((.120, 0, -.012), (.100, .054, .058), renk, B, .04)
    g.elips((.195, 0, -.018), (.056, .050, .050), acik, B, .03)
    g.elips((.150, 0, -.060 - .030 * agiz), (.070, .036, .022), acik, B, .012)
    for s in (1, -1):
        E = B @ tas(-.055, .042 * s, .070) @ rot("X", -s * .18) @ rot("Y", -.35)
        g.elips((0, 0, .050), (.018, .022, .062), renk, E, .012)
        goz(y, B @ tas(.030, .060 * s, .020) @ rot("Z", .62 * s), (0, 0, 0), .033, goz_, (bak[0], bak[1]), "#5A2E14", malzeme("hel_at_kapak" + renk, srgb(renk), .7), .15, 0, bebek=.55)
        y.kure((.010, .008, .011), malzeme("hel_burun", srgb("#120C0C"), .6), c=(.238, .024 * s, .002), nu=6, nv=10, M=B)
    if alin:
        y.kure((.012, .020, .030), malzeme("hel_alin", srgb("#F6F0E2"), .7), c=(.030, 0, .083), nu=8, nv=12, M=B @ rot("Y", .1))
    ym, r = malzeme("hel_yele" + yele, srgb(yele), .8, kabart=(40, .5)), np.random.default_rng(4)
    a, b = np.array([.24, 0, z0 + .26]), H + [-.10, 0, .10]
    for i in range(13):                                             # yele
        q = i / 12
        p = a * (1 - q) + b * q + np.array([-.040 * math.sin(math.pi * q) - .02, 0, .03 * math.sin(math.pi * q)])
        dal = .05 * math.sin(6 * t + 5 * q)
        y.boru(np.array([T(p), T(p + [-.060 - .3 * dal, .03 * (-1) ** i, -.02]), T(p + [-.130 - dal, .055 * (-1) ** i, -.10 + r.uniform(-.02, .02)])]), [.046, .040, .008], ym, n=9, basik=.6)
    y.boru(np.array([(B @ [-.050, 0, .080, 1])[:3], (B @ [.020, .004, .110, 1])[:3], (B @ [.075, .012, .060, 1])[:3]]), [.034, .030, .006], ym, n=9)
    P = _ara([T((-.44, 0, z0 + .10)), T((-.58, .02 * kuyruk, z0 + .10)), T((-.70, .08 * kuyruk + .03 * math.sin(5 * t), z0 - .12)), T((-.72, .14 * kuyruk + .06 * math.sin(5 * t + 1), z0 - .42))], 6)
    y.boru(P, _dag([.030, .052, .070, .060, .012], 19), ym, n=12)
    al, kz = m_altin2(), malzeme("hel_dizgin", srgb("#B3202A"), .6)  # başlık ve eyer örtüsü
    halka(y, .060, .058, 0, .008, kz, n=26, m=7, M=B @ tas(.120, 0, -.012) @ rot("Y", math.pi / 2))
    halka(y, .092, .078, 0, .008, kz, n=26, m=7, M=B @ tas(-.040, 0, -.005) @ rot("Y", math.pi / 2))
    y.kure(.013, al, c=(.115, .058, .0), nu=7, nv=10, M=B)
    y.kure(.013, al, c=(.115, -.058, .0), nu=7, nv=10, M=B)
    q = np.linspace(-1.75, 1.75, 21)
    y.izgara(np.stack([np.stack([x + 0 * q, .190 * np.sin(q), z0 + .212 * np.cos(q)], -1) for x in np.linspace(-.17, .17, 6)]), kz, M=R)
    for x in (-.17, .17):
        y.boru(np.stack([x + 0 * q, .192 * np.sin(q), z0 + .214 * np.cos(q)], -1), .010, al, n=7, M=R)
    return g, y, R


# ---------------------------------------------------------------- küp ev
def kup_ev(r=.66, L=1.55, renk=KIL, agiz=.70):
    """Yan yatmış dev küp; ağzı -Y'ye bakar, yere değdiği yer z=0, ağzın düzlemi y=0. agiz: ağız yarıçapı (r katı)."""
    y, m, k = Yapi(), malzeme("hel_kil" + renk, srgb(renk), .8, leke=.28, leke_olcek=2.4, kabart=(12, .35), isima=.05), malzeme("hel_kil_ic", srgb("#7A3E1C"), .9, leke=.2)
    M = tas(0, 0, r) @ rot("X", -math.pi / 2)
    q = [(0, agiz * 1.02), (.035, agiz * 1.10), (.085, agiz * 1.10), (.13, agiz * .97), (.20, agiz * .99), (.34, .92), (.56, 1.0), (.74, .95), (.88, .74), (.96, .42), (1.0, .001)]
    y.donel([(a * L, r * b, r * b) for a, b in q], m, n=64, M=M)
    y.donel([(a * L, r * b, r * b) for a, b in [(0, agiz * 1.02), (.02, agiz * .93), (.13, agiz * .90), (.34, .86), (.60, .90), (.84, .66), (.92, .001)]], k, n=64, M=M)
    b = malzeme("hel_bant", srgb("#6E2F14"), .8)
    for a, R_ in ((.30, .885), (.43, .975), (.70, .972)):
        halka(y, r * R_, r * R_, a * L, .012, b, n=70, m=7, M=M)
    for i in range(30):                                              # zikzak bezek
        t0, t1 = TAU * i / 30, TAU * (i + .5) / 30
        for (ta, za), (tb, zb) in (((t0, .325), (t1, .405)), ((t1, .405), (t0 + TAU / 30, .325))):
            Ra, Rb = (r * np.interp(z, [.20, .34, .56], [agiz * .99, .92, 1.0]) + .004 for z in (za, zb))
            y.boru(np.array([[Ra * math.cos(ta), Ra * math.sin(ta), za * L], [Rb * math.cos(tb), Rb * math.sin(tb), zb * L]]), .009, b, n=6, M=M)
    ks = malzeme("hel_tas", srgb("#A79A86"), .9, leke=.2)
    for s in (1, -1):
        for yy in (.30, 1.05):
            y.kure((.17, .15, .13), ks, c=(.60 * r * s, yy * L / 1.55, .05), nu=9, nv=14)
    return y.nesne("kup_ev", 50)


def gozluk_ciz(y, B, g=0.0, renk="#17181D"):
    """Güneş gözlüğü; g: 0 gözde, 1 alna kaldırılmış."""
    M, m = B @ tas(0, 0, 1.690) @ rot("Y", -.80 * g) @ tas(0, 0, -1.690), m_plastik("hel_gozluk" + renk, renk, .06)
    for s in (1, -1):
        y.kure((.012, .0325, .0255), m, c=(.1185, .0365 * s, 1.690), nu=11, nv=22, M=M)
        y.boru(np.array([[.112, .066 * s, 1.697], [.060, .096 * s, 1.700], [-.010, .100 * s, 1.694]]), .0050, m, n=7, M=M)
    y.boru(np.array([[.122, -.012, 1.698], [.126, 0, 1.701], [.122, .012, 1.698]]), .0055, m, n=7, M=M)


def tut(o, k, a, b, donus=0.0):
    """Nesnenin +Z ekseni, kişinin yerel a noktasından b'ye baksın."""
    from mathutils import Matrix, Vector
    from ortak import yer
    p, q = yer(k.o, a), yer(k.o, b)
    d = Vector(q - p).normalized()
    o.matrix_world = Matrix.Translation(Vector(p)) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(donus, 4, "Z") @ Matrix.Scale(k.o.scale[0], 4)


def saman(n, x, y0, z=0.0, tohum=3, L=.26):
    y, r = Yapi(), np.random.default_rng(tohum)
    ms = [malzeme("hel_saman%d" % i, srgb(c), .8, isima=.06) for i, c in enumerate(("#E8C45A", "#D3A53C", "#F3DB86"))]
    for i in range(n):
        p, a, u = np.array([r.uniform(*x), r.uniform(*y0), z + r.uniform(0, .09)]), r.uniform(0, TAU), r.uniform(.5, 1) * L
        d = np.array([math.cos(a), math.sin(a), r.uniform(-.25, .35)]) * u / 2
        y.boru(np.stack([p - d, p + [0, 0, .015], p + d]), .0055, ms[i % 3], n=5)
    return y.nesne("saman", 0)


# ---------------------------------------------------------------- çevre
def tapinak(n=6, en=5.0, der=3.0, h=2.1, renk="#F4EAD6"):
    """Önü -Y'ye bakan küçük tapınak; tabanı z=0."""
    y, m, c = Yapi(), malzeme("hel_mermer" + renk, srgb(renk), .75, leke=.08, isima=.10), malzeme("hel_cati", srgb("#C75B36"), .8, leke=.15)
    for i in range(3):
        a = .16 * (3 - i)
        y.kutu((-en / 2 - a, -der / 2 - a, .11 * i), (en / 2 + a, der / 2 + a, .11 * (i + 1)), m, .015)
    for j, yy in enumerate((-der / 2 + .18, der / 2 - .18)):
        for i in range(n):
            x = -en / 2 + .24 + (en - .48) * i / (n - 1)
            y.donel([(.33, .20, .20), (.38, .19, .19), (.40, .165, .165), (.33 + h * .5, .155, .155), (.33 + h - .10, .130, .130), (.33 + h - .06, .19, .19), (.33 + h, .20, .20)], m, n=18, M=tas(x, yy, 0))
    z = .33 + h
    y.kutu((-en / 2, -der / 2, z), (en / 2, der / 2, z + .34), m, .012)
    b = malzeme("hel_friz", srgb("#3D6FB0"), .7)
    for i in range(9):
        x = -en / 2 + .32 + (en - .64) * i / 8
        y.kutu((x - .10, -der / 2 - .012, z + .09), (x + .10, -der / 2 + .02, z + .27), b, .004)
    e, t = en / 2 + .16, z + .34
    V = [(-e, -der / 2 - .06, t), (e, -der / 2 - .06, t), (0, -der / 2 - .06, t + .86), (-e, der / 2 + .06, t), (e, der / 2 + .06, t), (0, der / 2 + .06, t + .86)]
    y.ucgen(V, [[0, 1, 2], [3, 5, 4]], m)
    y.ucgen(V, [[0, 2, 5], [0, 5, 3], [1, 4, 5], [1, 5, 2]], c)
    for p, q in ((V[0], V[2]), (V[1], V[2])):
        y.boru(np.array([p, q]), .055, m, n=8)
    y.kure(.10, m_altin2(), c=(0, -der / 2 - .02, t + .30), nu=9, nv=16)
    return y.nesne("tapinak", 30)


def servi(h=2.6, tohum=1):
    """Sade çizgi film servisi."""
    y, r = Yapi(), np.random.default_rng(tohum)
    y.boru(np.array([[0, 0, -.1], [0, 0, .5]]), [.07, .055], malzeme("hel_govde", srgb("#5B3A22"), .9), n=9)
    m = malzeme("hel_servi", srgb("#2F6B3A"), .9, leke=.35, leke_olcek=7, kabart=(14, .9))
    q = np.linspace(0, 1, 16)
    b = .17 * h * np.sin(np.pi * np.clip(q * .93 + .07, 0, 1)) ** .7 * (1.02 - .55 * q)
    y.donel([(.30 + (h - .30) * a, max(.002, c * r.uniform(.95, 1.05)), max(.002, c * r.uniform(.95, 1.05))) for a, c in zip(q, b)], m, n=26)
    return y.nesne("servi", 60)


def zeytin(h=1.5, tohum=1):
    y, r = Yapi(), np.random.default_rng(tohum)
    g = malzeme("hel_zeytin_g", srgb("#7A6350"), .95, leke=.3, leke_olcek=5)
    ms = [malzeme("hel_zeytin%d" % i, srgb(c), .9, leke=.2, leke_olcek=8, kabart=(12, .9)) for i, c in enumerate(("#7F9A5A", "#93AD6B", "#6D8A4E"))]
    for a in (0, 2.1, 4.2):
        y.boru(_ara([(0, 0, -.1), (.06 * math.cos(a), .06 * math.sin(a), .40 * h), (.28 * h * math.cos(a), .28 * h * math.sin(a), .72 * h)], 5), _dag([.11, .08, .03], 11), g, n=9)
    for i in range(11):
        a, R_ = r.uniform(0, TAU), r.uniform(0, .36) * h
        b = r.uniform(.17, .26) * h
        y.kure((b, b, .8 * b), ms[i % 3], c=(R_ * math.cos(a), R_ * math.sin(a), h * r.uniform(.72, 1.02)), nu=9, nv=14)
    return y.nesne("zeytin", 60)


def marti(b=1.0):
    """Süzülen martı: +X'e bakar; .kanat dizisi çırpılır."""
    k, y = kok("marti"), Yapi()
    w, g, t = m_plastik("marti", "#FFFFFF", .6, isima=.15), m_plastik("marti_k", "#9FB2C4", .6, isima=.08), m_plastik("marti_g", "#FF9A2E", .4)
    y.kure((.17 * b, .062 * b, .062 * b), w, nu=10, nv=16)
    y.kure(.052 * b, w, c=(.16 * b, 0, .035 * b), nu=9, nv=14)
    y.kure((.040 * b, .014 * b, .012 * b), t, c=(.222 * b, 0, .026 * b), nu=7, nv=10)
    for s in (1, -1):
        y.kure(.009 * b, malzeme("marti_goz", srgb("#101010"), .1), c=(.196 * b, .034 * b * s, .052 * b), nu=6, nv=8)
    y.ucgen(np.array([[-.14, .03, .01], [-.14, -.03, .01], [-.27, -.055, .015], [-.27, .055, .015]]) * b, [[0, 1, 2], [0, 2, 3]], w)
    y.nesne("marti", 60).parent = k
    k_ = []
    for s in (1, -1):
        y = Yapi()
        P = np.array([[.07, 0, 0], [.10, .22, .05], [.02, .46, .02], [-.05, .44, .015], [-.03, .20, .035], [-.08, 0, 0]]) * b * [1, s, 1]
        y.ucgen(P, [[0, 1, 4], [0, 4, 5]], w)
        y.ucgen(P, [[1, 2, 3], [1, 3, 4]], g)
        o = y.nesne("kanat", 0)
        o.parent, o.location = k, (0, .045 * b * s, .02 * b)
        k_.append(o)

    def cirp(a):
        for o, s in zip(k_, (1, -1)):
            o.rotation_euler.x = s * a
    return k, cirp


# ---------------------------------------------------------------- eşyalar ve hediyeler
def amfora(h=.46, renk=KIL, bant="#2A1A14"):
    y, m, b = Yapi(), malzeme("hel_amf" + renk, srgb(renk), .5, kat=.3, leke=.1), malzeme("hel_amf_b", srgb(bant), .5)
    q = [(0, .001), (0, .20), (.03, .22), (.06, .13), (.22, .30), (.48, .44), (.66, .40), (.78, .20), (.92, .15), (.96, .22), (1.0, .22), (1.0, .15), (.90, .10)]
    y.donel([(a * h, max(.001, c * h), max(.001, c * h)) for a, c in q], m, n=32)
    for a, c in ((.30, .356), (.60, .432)):
        halka(y, c * h, c * h, a * h, .012 * h / .46, b, n=36, m=7)
    for s in (1, -1):
        y.boru(_ara([(s * .15 * h, 0, .90 * h), (s * .36 * h, 0, .88 * h), (s * .37 * h, 0, .70 * h)], 6), .028 * h, m, n=9)
    return y.mesh("amfora", 60)


def tabure():
    y, m = Yapi(), malzeme("hel_ahsap", srgb("#9A6232"), .7, leke=.3, leke_olcek=5)
    y.donel([(.26, .001, .001), (.26, .17, .17), (.30, .18, .18), (.31, .001, .001)], m, n=28)
    for i in range(3):
        a = TAU * i / 3
        y.boru(np.array([[.10 * math.cos(a), .10 * math.sin(a), .27], [.17 * math.cos(a), .17 * math.sin(a), 0]]), .020, m, n=8)
    return y.mesh("tabure", 50)


def kase(renk="#5C8AA8"):
    y, m = Yapi(), malzeme("hel_kase" + renk, srgb(renk), .35, kat=.5)
    y.donel([(0, .001, .001), (0, .055, .055), (.018, .050, .050), (.05, .110, .110), (.10, .140, .140), (.10, .128, .128), (.05, .09, .09), (.028, .001, .001)], m, n=30)
    return y.mesh("kase", 50)


def yastik(renk="#D8503A"):
    y = Yapi()
    a = np.linspace(-math.pi, math.pi, 33)
    s = np.linspace(-math.pi / 2, math.pi / 2, 17)
    ke = lambda q, n: np.sign(q) * np.abs(q) ** n
    y.izgara(np.stack([np.stack([.19 * ke(np.cos(v), .5) * ke(np.cos(a), .5), .14 * ke(np.cos(v), .5) * ke(np.sin(a), .5), .070 * np.sin(v) + 0 * a], -1) for v in s]), kumas(renk))
    for sx in (1, -1):
        for sy in (1, -1):
            y.kure(.020, kumas("#F6DFA0"), c=(.185 * sx, .135 * sy, 0), nu=7, nv=10)
    return y.mesh("yastik", 60)


def kandil():
    y, m = Yapi(), malzeme("hel_amf" + KIL, srgb(KIL), .5, kat=.3, leke=.1)
    y.donel([(0, .001, .001), (0, .05, .05), (.03, .080, .080), (.07, .075, .075), (.085, .03, .03), (.080, .001, .001)], m, n=26)
    y.boru(np.array([[.06, 0, .045], [.12, 0, .055], [.155, 0, .070]]), [.028, .022, .020], m, n=10)
    y.boru(_ara([(-.07, 0, .06), (-.13, 0, .075), (-.13, 0, .03), (-.075, 0, .025)], 5), .010, m, n=7)
    return y.mesh("kandil", 60)


def sandik(acik=1.9):
    """Altın dolu sandık; önü -Y, tabanı z=0."""
    y, m, al = Yapi(), malzeme("hel_ahsap", srgb("#9A6232"), .7, leke=.3, leke_olcek=5), m_altin2()
    y.kutu((-.24, -.15, 0), (.24, .15, .20), m, .015)
    for x in (-.19, 0, .19):
        y.kutu((x - .022, -.158, -.002), (x + .022, .158, .206), al, .006)
    r = np.random.default_rng(2)
    for _ in range(70):
        a, b = r.uniform(-.20, .20), r.uniform(-.11, .11)
        y.donel([(-.006, .001, .001), (-.006, .034, .034), (.006, .034, .034), (.006, .001, .001)], al, n=16, M=tas(a, b, .20 + .075 * (1 - (a / .24) ** 2) * (1 - (b / .16) ** 2) + r.uniform(0, .02)) @ rot("X", r.uniform(-.7, .7)) @ rot("Y", r.uniform(-.7, .7)))
    M = tas(0, .15, .20) @ rot("X", -acik + math.pi / 2)
    a = np.linspace(0, math.pi, 13)
    for x0, x1, mm, R_ in ((-.24, .24, m, .150), (-.212, -.168, al, .156), (-.022, .022, al, .156), (.168, .212, al, .156)):
        y.izgara(np.stack([np.stack([x + 0 * a, -.15 + R_ * np.cos(a), .75 * R_ * np.sin(a)], -1) for x in (x0, x1)]), mm, M=M)
    return y.nesne("sandik", 40)


def tac_mesh(r=.13):
    y, al = Yapi(), m_altin2()
    a, h = np.linspace(0, TAU, 61), lambda q: .075 + .055 * np.abs(np.sin(2.5 * q)) ** .8
    for k in (1, .93):
        y.izgara(np.stack([np.stack([r * k * np.cos(a), r * k * np.sin(a), 0 * a], -1), np.stack([r * k * 1.10 * np.cos(a), r * k * 1.10 * np.sin(a), h(a)], -1)]), al)
    halka(y, r, r, .008, .014, al, n=48, m=8)
    for i in range(5):
        b = TAU * (i + .5) / 5 - .0
        y.kure(.018, malzeme("hel_tas%d" % (i % 3), srgb(("#E0203A", "#2F7BE0", "#2FB56A")[i % 3]), .1, kat=1.0, isima=.25), c=(r * 1.12 * math.cos(b), r * 1.12 * math.sin(b), .140), nu=8, nv=12)
        y.kure(.016, malzeme("hel_tas%d" % ((i + 1) % 3), srgb(("#E0203A", "#2F7BE0", "#2FB56A")[(i + 1) % 3]), .1, kat=1.0, isima=.25), c=(r * 1.03 * math.cos(b + .6), r * 1.03 * math.sin(b + .6), .045), nu=8, nv=12)
    return y.nesne("tac", 60)


def uzum():
    y, r = Yapi(), np.random.default_rng(4)
    m = m_plastik("uzum", "#7A3BB8", .2, isima=.08)
    for i in range(34):
        z = -.30 * (i / 34) ** .8
        w = .085 * (1 - (i / 34) ** 1.6) + .012
        a = i * 2.4
        y.kure(.034, m, c=(w * math.cos(a), w * math.sin(a), z), nu=8, nv=12)
    y.boru(np.array([[0, 0, 0], [.01, 0, .07]]), .010, malzeme("uzum_sap", srgb("#6B4A22"), .8), n=7)
    y.ucgen(np.array([[0, -.02, .04], [.10, -.03, .10], [.12, -.02, .02], [.05, -.03, -.02]]), [[0, 1, 2], [0, 2, 3]], m_plastik("uzum_y", "#4FA83E", .6))
    return y.nesne("uzum", 60)


def mizrak(L=2.1, flama="#C2202E"):
    y, al = Yapi(), m_altin2()
    y.boru(np.array([[0, 0, 0], [0, 0, L]]), .016, malzeme("hel_ahsap", srgb("#9A6232"), .7), n=9)
    y.donel([(L - .02, .022, .022), (L + .04, .045, .014), (L + .24, .001, .001)], al, n=14)
    return y.nesne("mizrak", 40)


def kalkan(r=.34, renk="#C2202E"):
    """Yuvarlak kalkan: önü -Y'ye bakar, ortasında on altı uçlu güneş."""
    y, al, k = Yapi(), m_altin2(), m_plastik("kalkan" + renk, renk, .35, isima=.05)
    M = rot("X", math.pi / 2)
    y.donel([(.09 * (1 - q * q), max(.001, r * .92 * q), max(.001, r * .92 * q)) for q in np.linspace(0, 1, 9)], k, n=48, M=M)
    halka(y, r * .95, r * .95, .0, .024, al, n=52, m=9, M=M)
    for i in range(16):
        a = TAU * i / 16
        R0, R1 = .10 * r / .34, (.24 if i % 2 == 0 else .18) * r / .34
        zf = lambda q: .09 * (1 - (q / (.92 * r)) ** 2) + .006
        P = [(R0 * math.cos(a - .16), R0 * math.sin(a - .16), zf(R0)), (R0 * math.cos(a + .16), R0 * math.sin(a + .16), zf(R0)), (R1 * math.cos(a), R1 * math.sin(a), zf(R1))]
        y.ucgen([tuple((M @ np.array([*p, 1]))[:3]) for p in P], [[0, 1, 2]], al)
    y.kure((.085 * r / .34, .085 * r / .34, .03), al, c=(0, 0, .088), nu=9, nv=20, M=M)
    return y.nesne("kalkan", 40)


def sehir_tabelasi(resim="tabela_sinop", en=1.0, h=1.15):
    """Mavi şehir tabelası: direklerinin dibi z=0, yüzü -Y."""
    k = kok("tabela")
    o = resimli(resim, en, en * .5, m_resim(resim, .45, isima=.30), kalin=.03)
    o.parent, o.location = k, (0, 0, h)
    y, m = Yapi(), malzeme("tabela_direk", srgb("#AEB6BF"), .35, metal=.5, isima=.08)
    for s in (1, -1):
        y.boru(np.array([[s * en * .30, .04, 0], [s * en * .30, .04, h + en * .2]]), .022, m, n=10)
    y.nesne("direk", 40).parent = k
    return k


def kopya(o):
    """Aynı ağı paylaşan yeni nesne."""
    return ekle(bpy.data.objects.new(o.name, o.data))
