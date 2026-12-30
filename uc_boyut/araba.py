"""'Bir araba nasıl yapılır' videosunun çekimleri: dağılan araba, dev pres, kaynakçı robotlar, boya havuzu, motorla gövdenin düğünü, 1913 bandı."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cekimler import main  # noqa: E402
from emoji import kalp3  # noqa: E402
from ev import Kisi  # noqa: E402
from fabrika import Bant, EskiAraba, Havuz, Pres, Robot, Siperlik, cicek_kemeri, dugun_cani, isik, kasket, m_koyu, papyon, salon, silindir_sapka, yuzuk  # noqa: E402
from firtina import Kronometre  # noqa: E402
from kutuphane import _yalniz_kamera, kumas, lamba, oda_havasi, yumusat  # noqa: E402
from londra import pantolon  # noqa: E402
from ortak import Patlama, Ucusan, gecis, hale, kivilcim_mesh, konfeti_mesh, m_plastik, m_resim, resimli, yazi3, zipla  # noqa: E402
from otomobil import Araba, Motor, Saman, m_celikk, m_krom, yuzey  # noqa: E402
from sahne import Kamera, el_titremesi  # noqa: E402
from yapi import TAU, Yapi, ekle, malzeme, rot, srgb  # noqa: E402

KIRMIZI, ASTAR = "#DB1524", "#1FB6C9"
CIPLAK = dict(metal=True, yuz=False, camli=False, tekerli=False, icli=False, motorlu=False, far=False)


def hava(renk="#FFFFFF", guc=.55):
    oda_havasi(renk, guc, "#FFFFFF", .001, .1)


def kirp(t, f=0.0, ara=1.7):
    p = (t + f) % ara
    return 1 - max(0, 1 - abs(p - ara / 2) / .07)


def yer(o, p):
    """Nesnenin yerel noktasının sahnedeki yeri."""
    from mathutils import Vector
    bpy.context.view_layer.update()
    return np.array(o.matrix_world @ Vector(tuple(p)))


def sarsinti(t, an, g=.03, f=26):
    q = t - an
    return g * math.exp(-9 * q) * math.sin(f * TAU / 6 * q) if q > 0 else 0.0


# ---------------------------------------------------------------- 1. cümle
def c_kanca(sure):
    """Araba 30 bin parçasına ayrılmış, havada dönüyor; gözleri fal taşı."""
    hava()
    salon()
    a, s = Araba(KIRMIZI), Saman(74, (0, .05, .72), (1.10, .95, 1.0), 3, .46)
    isik((0, 0, .7), 100)
    c = Kamera(35)

    def kare(t):
        k = 1 + .16 * math.exp(-5 * max(0, t - .70)) * math.sin(17 * max(0, t - .70)) + .10 * gecis(t, .70, .82)
        p = (.80 + .20 * gecis(t, 0, .35)) * k
        a.ayarla((-.10, 0, .26 + .02 * math.sin(3 * t)), .66 - .30 * t / sure, patla=p, t=t + .6, olcek=.90)
        a.yuz.ayarla(1.35 * kirp(t, .35, 2.4), (.5 * math.sin(4 * t), .1), .2, .55, .9)
        s.ayarla(t, .80 * k + .05 * t)
        c.bak(np.array([.10 - .10 * t / sure, -4.30 + .32 * yumusat(t / sure), 1.66]) + el_titremesi(t, .006), (0, 0, .96))
    return kare


# ---------------------------------------------------------------- 2. cümle
def sac_mesh():
    y = Yapi()
    y.kutu((-.46, -.30, 0), (.46, .30, .016), malzeme("sac_levha", srgb("#D5DEE8"), .16, metal=.60, isima=.10), .004)
    return y.mesh("sac", 40)


YATIR = np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]])   # kapıyı dış yüzü yukarı gelecek biçimde yatırır


def parca(ad, k=1.0, mat=None):
    """Arabadan tek parça; ortası orijinde. kapi: dış yüzü +Z, tavan: olduğu gibi."""
    from otomobil import KUTULAR, _ag, _mesh
    V, F = _ag(ad)
    V = V - np.mean(KUTULAR[ad], 0)
    if ad.startswith("kapi"):
        V = V @ YATIR[:3, :3].T
    return ekle(bpy.data.objects.new(ad, _mesh(ad, V * k, F, mat or m_celikk())))


def c_pres(sure):
    """Dev pres kaşlarını çatıp güm diye iniyor."""
    hava()
    salon()
    p = Pres()
    s = ekle(bpy.data.objects.new("sac", sac_mesh()))
    an = .74
    K = [Patlama([kivilcim_mesh(.010), kivilcim_mesh(.007, "#FFF2B8")], 34, (.60 * q, -.36, .66), (.8, 2.4), (q * .9, -.8, .8), .9, 5.0, 1.2, tohum=3 + q, sure=.7) for q in (1, -1)]
    isik((0, 0, 1.1), 115)
    c = Kamera(35)

    def kare(t):
        g = -.10 * gecis(t, .30, an - .12) * (t < an - .12) + max(0, min(1, (t - an + .12) / .12)) ** 2
        if t > an + .30:
            g = 1 - gecis(t, an + .30, an + .62)
        w = sarsinti(t, an, .045)
        p.ayarla(max(-.10, g), w)
        p.yuz.ayarla(1.1 if t < an - .1 else (.55 if t < an + .25 else 1.15), (0, -.6), .5, .12 if t < an - .1 else .45, -.2, .85)
        s.location = (-1.6 * (1 - gecis(t, 0, .34)) ** 2, 0, .605 + .006 * (t < an))
        for q in K:
            q.ayarla(t - an)
        k = yumusat(t / sure)
        c.bak(np.array([.62 - .50 * k, -3.62 + .22 * k, .92 + .25 * k]) + [0, 0, .5 * w] + el_titremesi(t, .006), (0, 0, 1.10 + .3 * w))
    return kare


def c_kapi(sure):
    """Düz sac iki vuruşta önce kapı, sonra tavan oluyor; parçalar tost gibi fırlıyor."""
    hava()
    salon()
    p = Pres(yuz=False)
    S = [ekle(bpy.data.objects.new("sac", sac_mesh())) for _ in range(2)]
    kp, tv = parca("kapi_sol", .98), parca("tavan", .72)
    A = (.50, 1.12)
    K = [Patlama([kivilcim_mesh(.008), kivilcim_mesh(.006, "#FFF2B8")], 26, (.52 * q, -.32, .64), (.7, 2.0), (q * .8, -.7, .9), .9, 5.0, 1.2, tohum=9 + i * 2 + q, sure=.55) for i in range(2) for q in (1, -1)]
    Y = [yazi3(m, .150, m_plastik("harf#FFFFFF", "#FFFFFF", .4, isima=.25), .03, .006, kenar=malzeme("harf_kenar", srgb("#1D2A44"), .5)) for m in ("KAPI", "TAVAN")]
    P1 = Patlama([kivilcim_mesh(.010, "#FFFFFF", 2.6), kivilcim_mesh(.007, "#FFE08A", 2.6)], 26, (-.33, -.75, 1.12), (.6, 1.7), (0, -.3, .2), 1.5, .8, 1.8, tohum=14, sure=.8)
    P2 = Patlama([kivilcim_mesh(.010, "#FFFFFF", 2.6), kivilcim_mesh(.007, "#FFE08A", 2.6)], 26, (.36, -.75, 1.12), (.6, 1.7), (0, -.3, .2), 1.5, .8, 1.8, tohum=15, sure=.8)
    isik((0, -.1, .8), 100)
    c = Kamera(35)
    k0, kr, k2 = np.array([0, 0, .650]), np.array([.05, -.62, 1.06]), np.array([-.34, -.62, 1.10])
    t0, t2 = np.array([0, 0, .765]), np.array([.36, -.55, 1.14])

    def ram(t):
        g = 0.0
        for a in A:
            if a - .11 < t < a + .16:
                g = max(0, min(1, (t - a + .11) / .11)) ** 2 if t < a + .04 else 1 - gecis(t, a + .04, a + .16)
        return g

    def kare(t):
        w = sum(sarsinti(t, a, .030) for a in A)
        p.ayarla(ram(t) * .92, w)
        S[0].location = (0, 0, .612 if t < A[0] else -5)
        S[1].location = (-1.35 + 1.35 * gecis(t, .74, .94), 0, .612 if .74 < t < A[1] else -5)
        f, g = gecis(t, A[0] + .12, A[0] + .34), gecis(t, .90, 1.20)     # kapı: fırla, sonra yana çekil
        kp.hide_render = t < A[0]
        kp.location = (k0 * (1 - f) + kr * f) * (1 - g) + k2 * g + np.array([0, 0, .10 * math.sin(math.pi * f) * (1 - g) + .015 * math.sin(4 * t)])
        kp.rotation_euler = (1.36 * f, .35 * math.sin(math.pi * f) + .06 * math.sin(3 * t), -.10 * g)
        f2 = gecis(t, A[1] + .12, A[1] + .36)
        tv.hide_render = t < A[1]
        tv.location = t0 * (1 - f2) + t2 * f2 + np.array([0, 0, .12 * math.sin(math.pi * f2) + .015 * math.sin(4 * t + 1)])
        tv.rotation_euler = (.10 * f2, 0, .55 + 1.2 * (1 - f2) + .30 * f2 * (t - 1.5))
        for o, an, x in ((Y[0], .72, .05), (Y[1], 1.34, .36)):
            q = gecis(t, .90, 1.20) if o is Y[0] else 1
            o.location = (x * (1 - q) - .34 * q if o is Y[0] else x, -.85, 1.565)
            o.scale = (max(1e-4, zipla(t - an)),) * 3
            o.rotation_euler = (0, .05 * math.sin(5 * t + x), 0)
        for i, q in enumerate(K):
            q.ayarla(t - A[i // 2])
        P1.ayarla(t - .74)
        P2.ayarla(t - 1.36)
        k, z = yumusat(t / sure), gecis(t, 1.0, 1.8)
        c.bak(np.array([-.30 + .30 * k, -3.10 - .10 * z, 1.62]) + [0, 0, .5 * w] + el_titremesi(t, .006), (0, 0, .95 + .05 * z))
    return kare


# ---------------------------------------------------------------- 3. cümle
def c_robot(sure):
    """İki robot kapıyı ve tavanı getirip gövdeye takıyor."""
    hava()
    salon()
    a = Araba(**CIPLAK)
    R1, R2 = Robot((-.92, -.42, 0), "#FF7A1A"), Robot((.92, -.42, 0), "#2E9BFF")
    isik((0, 0, .8), 96)
    c = Kamera(35)
    tut = {"kapi_sag": R1, "tavan": R2}

    def kare(t):
        m = gecis(t, .10, 1.10)
        a.ayarla((.04, .20, .40), .28 - .10 * t / sure, olcek=.80, patla=1.15 * (1 - m) ** 1.2, t=t)
        for ad, r, dy, d in (("kapi_sag", R1, (-.02, -.06, .10), (1, .25, -.35)), ("tavan", R2, (.12, -.06, .12), (-.75, .25, -.75))):
            o, k, _, _ = a.p[ad]
            h = yer(o, np.array([-.46, -.10, .62]) if ad == "kapi_sag" else np.array([.32, -.12, 1.0])) + np.array(dy) * .35
            r.ayarla(h, d, kavra=.6, bas=(.05 * math.sin(6 * t), 0, .10 * math.sin(4 * t)))
        R1.yuz.ayarla(1.15 * kirp(t, .2), (.7, -.4), 1.0, .35 + .1 * math.sin(9 * t), .6)
        R2.yuz.ayarla(1.15 * kirp(t, .9), (-.7, -.4), 1.0, .35 + .1 * math.sin(8 * t + 1), .6)
        k = yumusat(t / sure)
        c.bak(np.array([-.25 + .3 * k, -4.05 + .25 * k, 1.60]) + el_titremesi(t, .006), (0, 0, .92))
    return kare


def dikis(n=8):
    """Kapının çevresindeki kaynak noktaları (x artı yüzü)."""
    P = [(-.345 + .002, z) for z in np.linspace(.30, .62, 4)] + [(y, .215) for y in np.linspace(-.25, .10, 3)] + [(.198, z) for z in np.linspace(.30, .90, 5)]
    return [np.array([yuzey(y, z) + .004, y, z]) for y, z in P][:n]


def c_kaynak(sure):
    """Maskeler iniyor; kaynak uçları noktadan noktaya zıplıyor, kıvılcım yağıyor."""
    hava("#BFD6FF", .34)
    salon(isima=.42)
    a = Araba(**CIPLAK)
    DON = -.95
    a.ayarla((-.05, .30, .30), DON, olcek=1.06)
    P = [yer(a.kok, p) for p in dikis(12)]
    N = np.array([math.cos(DON), math.sin(DON), 0])
    R1, R2 = Robot((-.86, -.62, 0), "#FF7A1A", "kaynak"), Robot((.94, -.50, 0), "#2E9BFF", "kaynak")
    M1, M2 = Siperlik(R1), Siperlik(R2)
    I1, I2 = [0, 2, 4, 1, 5, 3], [11, 8, 9, 7, 10, 6]
    D = .235
    K, nokta = [], []
    for j, I in enumerate((I1, I2)):
        for i, q in enumerate(I):
            an = .10 + D * i + .11 * j
            K.append((an, Patlama([kivilcim_mesh(.0085, "#FFB43A", 3.2), kivilcim_mesh(.006, "#FFF6D0", 3.6)], 24, P[q] + N * .02, (.5, 2.1), N * .9 + [0, 0, .5], 1.0, 4.4, 1.3, tohum=i * 7 + j, sure=.62)))
            y = Yapi()
            y.kure(.020, malzeme("nokta_sicak", srgb("#FFD27A"), .4, isima=3.2), nu=7, nv=12)
            o = y.nesne("nokta", 60)
            o.location = P[q]
            nokta.append((an, o))
    cv = [(-.343, z) for z in np.linspace(.62, .26, 11)] + [(yy, .213) for yy in np.linspace(-.30, .16, 13)] + [(.200, z) for z in np.linspace(.26, .93, 19)]
    y = Yapi()
    y.kure(.0125, malzeme("nokta_kor", srgb("#FF9A2E"), .4, isima=2.6), nu=6, nv=10)
    kor = y.mesh("kor", 60)
    for i, (yy, zz) in enumerate(cv):
        o = ekle(bpy.data.objects.new("nokta", kor))
        o.location = yer(a.kok, (yuzey(yy, zz) + .003, yy, zz))
        nokta.append((.12 + 1.22 * (i * 7 % len(cv)) / len(cv), o))
    L = [lamba(P[i] + N * .22, 1, "#CFE4FF", .05) for i in (2, 9)]
    h = [hale(.26, "#DDF0FF", 1.5, 2.2) for _ in range(2)]
    isik((0, 0, .7), 46, "#7FB2FF")
    c = Kamera(35)

    def uc(t, I, j):
        q = (t - .10 - .11 * j) / D
        i = int(np.clip(math.floor(q), -1, len(I) - 1))
        f = q - math.floor(q) if q > 0 else 0
        p0, p1 = P[I[max(i, 0)]], P[I[min(i + 1, len(I) - 1)]]
        g = gecis(f, .45, .95)
        acik = max(0, math.exp(-7 * f)) if 0 <= q < len(I) else 0
        return p0 * (1 - g) + p1 * g + N * (.02 + .10 * math.sin(math.pi * g)), acik

    def kare(t):
        for r, I, j, d in ((R1, I1, 0, (.8, .55, -.25)), (R2, I2, 1, (-.75, .62, -.20))):
            u, ac = uc(t, I, j)
            r.ayarla(u, d, bas=(.10, 0, .35 if j == 0 else -.35))
            L[j].data.energy = 46 * ac * (.7 + .3 * math.sin(150 * t))
            L[j].location = u + N * .22
            h[j].location = u + N * .05
            h[j].scale = (max(1e-4, ac * 1.2),) * 3
        for q, s in ((M1, .02), (M2, .10)):
            q.ayarla(gecis(t, s, s + .10) if t < .3 else 1)
        for r in (R1, R2):
            r.yuz.ayarla(1.0, (0, -.3), .8, .1, 0)
        for an, k in K:
            k.ayarla(t - an)
        for an, o in nokta:
            o.scale = (max(1e-4, gecis(t, an, an + .04) * (1 - .25 * gecis(t, an + .2, an + .9))),) * 3
        k = yumusat(t / sure)
        c.bak(np.array([-.20 + .15 * k, -3.05 + .30 * k, 1.15]) + el_titremesi(t, .010), (0, 0, .82))
    return kare


def c_govde(sure):
    """Gövde hazır: dönen tabla, sevinen robotlar, parıltılar."""
    hava()
    salon()
    a = Araba(**CIPLAK)
    y = Yapi()
    y.donel([(0, .98, .98), (.10, .98, .98), (.13, .93, .93), (.13, .001, .001)], m_plastik("tabla", "#FFC22E", .3, isima=.06), n=70)
    y.donel([(.025, .985, .985), (.075, .985, .985)], m_koyu(), n=70)
    y.nesne("tabla", 40)
    R1, R2 = Robot((-.96, .10, 0), "#FF7A1A"), Robot((.96, .10, 0), "#2E9BFF")
    K = Patlama(konfeti_mesh(b=.026), 80, (0, -.1, 1.15), (1.2, 2.8), (0, -.3, 1), 1.1, 3.0, 1.2, tohum=6, sure=2.4, kucul=False)
    U = Ucusan([kivilcim_mesh(.012, "#FFFFFF", 2.4)], 18, (0, -.2, .85), (.85, .5, .5), (.6, 1.4), .2, 4)
    isik((0, 0, .8), 100)
    c = Kamera(35)

    def kare(t):
        z = .05 * abs(math.sin(math.pi * 1.4 * t)) * (t < 1.4)
        a.ayarla((0, 0, .13 + z), .75 - 1.35 * t / sure, olcek=.92, ez=.05 * math.exp(-6 * t) * math.cos(18 * t))
        for r, q in ((R1, -1), (R2, 1)):
            u = .5 + .5 * math.sin(11 * t + (q > 0))
            r.ayarla((q * (.52 + .06 * u), -.10, 1.62 + .12 * u), (-q * .35, -.1, .95), kavra=.2 + .8 * (1 - u), bas=(0, .18 * math.sin(11 * t), 0))
            r.yuz.ayarla(.03 if math.sin(5.5 * t + q) > .3 else 1.1, (-q * .3, -.1), 1.0, .55, .8)
        K.ayarla(t - .30)
        U.ayarla(t, gecis(t, .1, .5))
        k = yumusat(t / sure)
        c.bak(np.array([0, -4.10 + .30 * k, 1.55]) + el_titremesi(t, .006), (0, 0, .92))
    return kare


# ---------------------------------------------------------------- 4. cümle
def c_boya(sure):
    """Askıdaki gövde burnunun üstüne havuza dalıyor, boyanmış çıkıyor."""
    hava()
    salon()
    h = Havuz(ASTAR, 2.1, 1.5, .60)
    a = Araba(**CIPLAK)
    m1, m2 = m_celikk(), malzeme("astar", srgb(ASTAR), .14, kat=1.0, isima=.12)
    y, sr = Yapi(), m_plastik("vinc", "#FFC22E", .35, isima=.07)     # askı
    y.kutu((-.50, -.05, 1.24), (.50, .05, 1.34), sr, .02)
    y.kutu((-.05, -.55, 1.24), (.05, .55, 1.34), sr, .02)
    for x, yy in ((.46, 0), (-.46, 0), (0, .50), (0, -.50)):
        y.boru(np.array([[x, yy, 1.24], [x * .92, yy * .9, 1.10], [x * .80, yy * .8, .98]]), .018, m_koyu(), n=9)
    y.boru(np.array([[0, 0, 1.34], [0, 0, 2.4], [0, 0, 3.6]]), .022, m_koyu(), n=9)
    v = y.nesne("vinc", 40)
    DAL, CIK = 1.30, 1.78
    h.dalga = [(-.1, -.35, .98, .07), (.0, .0, DAL - .05, .13), (.0, .1, CIK + .05, .10)]
    dm = malzeme("astar_damla", srgb(ASTAR), .10, kat=1.0, isima=.18)
    yd = []
    for b in (.018, .028, .040):
        q = Yapi()
        q.kure(b, dm, nu=9, nv=14)
        yd.append(q.mesh("damla", 60))
    K = [Patlama(yd, 60, (0, -.30, .66), (1.0, 3.0), (0, -.25, 1), .95, 7.0, .5, tohum=5, sure=1.1), Patlama(yd, 40, (0, .1, .66), (.8, 2.2), (0, -.1, 1), 1.0, 7.0, .5, tohum=8, sure=1.0)]
    r = np.random.default_rng(3)
    dml = [(ekle(bpy.data.objects.new("dml", yd[i % 2])), r.uniform(-.44, .44), r.uniform(-.80, .80), r.uniform(0, .5)) for i in range(34)]
    isik((0, 0, .9), 100)
    c = Kamera(35)

    def yol(t):
        if t < .30:
            return 1.10 + .02 * math.sin(6 * t)
        if t < DAL:
            return 1.10 - 1.42 * gecis(t, .30, DAL)
        if t < CIK - .25:
            return -.32
        return -.32 + 1.62 * gecis(t, CIK - .25, 2.56)

    def kare(t):
        z = yol(t)
        ya = .20 * gecis(t, .30, .7) * (1 - gecis(t, DAL, CIK)) - .10 * gecis(t, CIK, 2.1)
        a.ayarla((0, 0, z), .62 + .10 * math.sin(1.3 * t), yat=-ya, olcek=.86)
        a.malzeme(m1 if t < DAL + .05 else m2)
        v.location, v.rotation_euler = (0, 0, z - .26), (-ya * .5, 0, .62 + .10 * math.sin(1.3 * t))
        h.ayarla(t)
        K[0].ayarla(t - .98)
        K[1].ayarla(t - CIK - .02)
        for o, x, yy, f in dml:                                    # süzülen damlalar
            q = (t - CIK - .10 - f)
            p = q % .55 if q > 0 else -1
            zz = z + .22 - 4.9 * p * p if p >= 0 else -5
            o.location = (.8 * (x * math.cos(.62) - yy * math.sin(.62)), .8 * (x * math.sin(.62) + yy * math.cos(.62)), zz if zz > .60 else -5)
            o.scale = (.62, .62, 1.0)
        k = yumusat(t / sure)
        c.bak(np.array([.15 - .25 * k, -4.10 + .25 * k, 2.10]) + el_titremesi(t, .007), (0, 0, 1.02))
    return kare


# ---------------------------------------------------------------- 5. cümle
def dugun_fonu(z=1.3):
    f = resimli("fon", 6.4, 10.24, m_resim("dugun_fon", 1, isima=.95))
    f.location = (0, 3.0, z)
    _yalniz_kamera(f)
    y = Yapi()
    y.kutu((-3, -3, -.06), (3, 2.9, 0), m_plastik("dugun_zemin", "#FFE3EC", .25, isima=.06), .01)
    y.kutu((-.42, -3, 0), (.42, 2.8, .012), m_plastik("dugun_hali", "#F2356F", .8, isima=.05), .004)
    y.nesne("dugun_zemin", 40)


def damat(a):
    """Arabaya papyon ve silindir şapka."""
    p, s = papyon(1.25), silindir_sapka(1.15)
    p.parent, p.location = a.p["on"][0], (0, -1.030, .300)
    s.parent, s.location, s.rotation_euler = a.p["tavan"][0], (.12, .02, 1.058), (0, .16, 0)
    return p, s


def c_motor(sure):
    """Duvaklı motor alttan yükseliyor, damat gövde üstten iniyor; buluşuyorlar."""
    hava("#FFFFFF", .60)
    dugun_fonu()
    cicek_kemeri(1.02, 2.62, 5).location = (0, .95, 0)
    a = Araba(KIRMIZI, motorlu=False, icli=False)
    damat(a)
    m = Motor(1.05, duvak=True)
    y, sr = Yapi(), m_plastik("lift", "#FFC22E", .35, isima=.07)     # makaslı lift tablası
    y.kutu((-.34, -.24, -.05), (.34, .24, 0), sr, .012)
    tb = y.nesne("tabla", 40)
    y = Yapi()
    y.boru(np.array([[0, 0, -1.4], [0, 0, -.7], [0, 0, -.04]]), .055, m_krom(), n=20)
    dr = y.nesne("direk", 40)
    AN = 1.24
    KL = Patlama([kalp3(.085, r).data for r in ("#FF2E5C", "#FFFFFF", "#FF7FB0")], 40, (0, -.85, .95), (1.0, 2.6), (0, -.6, .7), 1.1, 1.0, 1.2, tohum=5, sure=1.6)
    for o in bpy.data.objects:
        if o.name.startswith("kalp"):
            o.hide_render = o.location.length < 1e-6
    H = Ucusan([kalp3(.05, r).data for r in ("#FFFFFF", "#FF5C8E")], 16, (0, .2, 1.4), (.95, .3, 1.1), (.7, 1.4), .25, 6, .4)
    for o in bpy.data.objects:
        if o.name.startswith("kalp") and o.location.length < 1e-6:
            o.hide_render = True
    B = [dugun_cani(.72) for _ in range(2)]
    isik((0, -.3, 1.0), 100, "#FFC9D8")
    c = Kamera(35)

    def kare(t):
        g = gecis(t, .15, AN)
        s = math.exp(-6 * max(0, t - AN)) * math.sin(20 * max(0, t - AN))
        zc = 1.37 - .49 * g + .05 * s
        a.ayarla((0, .10, zc), .18 * math.sin(2.2 * t) * (1 - g), olcek=.86, ez=.10 * s, donus=0)
        a.yuz.ayarla((1.15 if t < AN else (.03 if t < AN + .55 else 1.2)) * (kirp(t, .3) if t < AN else 1), (0, -.75 * (1 - g) - .2), 1.0, .25 + .35 * (t > AN), .7)
        zm = .20 + .64 * g
        m.kok.location = (0, -.62 + .10 * g, zm + .28)
        m.kok.scale = (1.05 * (1 - .55 * gecis(t, AN - .16, AN)),) * 3
        for o in [m.kok] + list(m.kok.children_recursive):
            o.hide_render = t > AN - .01
        m.yuz.ayarla(1.15 * kirp(t, .7), (0, .8), 1.0, .22, .8)
        tb.location, dr.location = (0, -.62 + .10 * g, zm - .02 - .5 * gecis(t, AN, AN + .4)), (0, -.62 + .10 * g, zm - .02 - .5 * gecis(t, AN, AN + .4))
        KL.ayarla(t - AN)
        H.ayarla(t, 1)
        for i, b in enumerate(B):
            q = 1 if i else -1
            b.location, b.rotation_euler = (.74 * q, .55, 2.30), (0, .38 * math.sin(9 * t + i) * gecis(t, AN - .1, AN + .1) + .08 * math.sin(3 * t + i), 0)
        k = yumusat(t / sure)
        c.bak(np.array([.22 - .22 * k, -4.00 + .30 * k, 1.20]) + el_titremesi(t, .006), (0, 0, 1.16))
    return kare


def c_evlilik(sure):
    """Mutlu son: kalp gözlü araba, dev yüzük, pirinç yağmuru, el çırpan robotlar."""
    hava("#FFFFFF", .60)
    dugun_fonu()
    cicek_kemeri(1.02, 2.62, 5).location = (0, .95, 0)
    a = Araba(KIRMIZI, motorlu=False, icli=False)
    damat(a)
    AN = 1.02
    yz = yuzuk(.235)
    G = [kalp3(.175, "#FF2050") for _ in range(2)]
    for i, o in enumerate(G):
        o.parent = a.p["on"][0]
        o.location = (.300 * (1 if i else -1), -1.045, .475)
    R1, R2 = Robot((-1.06, .10, 0), "#FF7A1A", k=.86), Robot((1.06, .10, 0), "#2E9BFF", k=.86)
    PR = Ucusan(konfeti_mesh(("#FFFFFF", "#FFF3D6", "#FF8FB8", "#FFC93C"), .024), 90, (0, -.3, 1.35), (1.05, .6, 1.25), (.7, 1.3), -1.1, 8, 3.0)
    K = Patlama([kivilcim_mesh(.012, "#FFFFFF", 2.6), kivilcim_mesh(.009, "#FFE08A", 2.6)], 40, (0, -.75, 1.62), (.5, 1.6), (0, -.2, .3), 1.6, .8, 1.6, tohum=4, sure=1.0)
    isla = hale(.55, "#FFF3C4", 1.0, 1.8)
    B = [dugun_cani(.72) for _ in range(2)]
    isik((0, -.3, 1.0), 100, "#FFC9D8")
    c = Kamera(35)

    def kare(t):
        z = .045 * abs(math.sin(math.pi * 2.1 * t))
        a.ayarla((0, 0, .30 + z), .16 * math.sin(2.1 * math.pi * t), olcek=.86, ez=.05 * math.cos(4.2 * math.pi * t))
        a.yuz.ayarla(1.2, (0, 0), 1.0, .60, .9)
        for i, o in enumerate(G):
            k = zipla(t - .10 - .06 * i) * (1 + .13 * math.sin(4.2 * math.pi * t))
            o.scale = (max(1e-4, k),) * 3
        k = zipla(t - AN, .5, 2.2)
        yz.location, yz.rotation_euler, yz.scale = (0, -.72, 1.50 + .02 * math.sin(4 * t)), (0, .10 * math.sin(3 * t), .55 * math.sin(2.4 * (t - AN))), (max(1e-4, k),) * 3
        isla.location, isla.scale = (0, -.40, 1.62), (max(1e-4, k * (1 + .08 * math.sin(9 * t))),) * 3
        K.ayarla(t - AN)
        for r, q in ((R1, -1), (R2, 1)):
            u = .5 + .5 * math.sin(4.2 * math.pi * t)
            r.ayarla((q * (.58 - .05 * u), -.02, 1.36 + .10 * u), (-q * .5, -.2, .85), kavra=u, bas=(0, .15 * math.sin(2.1 * math.pi * t), 0))
            r.yuz.ayarla(.03 if (t * 1.05 + (q > 0) * .5) % 1 < .55 else 1.1, (-q * .5, 0), 1.0, .5, .9)
        PR.ayarla(t, 1)
        for i, b in enumerate(B):
            b.location, b.rotation_euler = (.74 * (1 if i else -1), .55, 2.30), (0, .42 * math.sin(9 * t + i), 0)
        k = yumusat(t / sure)
        c.bak(np.array([-.12 + .24 * k, -4.05 + .30 * k, 1.28]) + el_titremesi(t, .006), (0, 0, .96))
    return kare


# ---------------------------------------------------------------- 6. cümle
def isci(yer_, don, poz, renk="#6E8BA6", sac="#4A2A16", olcek=.72, sapka="#6B5138", biyik=True):
    k = Kisi(yer_, don, olcek, poz, giysi=kumas(renk), sac=sac, biyik=sac if biyik else None, ek=kasket(sapka), etek=False)
    p = pantolon("#4A5568", "#3A2416", .152)
    p.location, p.rotation_euler, p.scale = yer_, (0, 0, don), (olcek,) * 3
    return k


def anahtar(renk="#C3CEDB"):
    """İngiliz anahtarı; tutulan ucu orijinde, +Z'ye uzanır."""
    y, m = Yapi(), malzeme("anahtar", srgb(renk), .25, metal=.55, isima=.06)
    y.kutu((-.022, -.010, -.05), (.022, .010, .26), m, .006)
    a = np.linspace(math.radians(-40), math.radians(220), 20)
    y.boru(np.stack([.060 * np.cos(a), 0 * a, .33 - .060 * np.sin(a) * -1], -1), .022, m, n=10)
    return y.nesne("anahtar", 45)


def tabela_1913():
    """Zincirle asılı tahta tabela; asıldığı yer orijin."""
    y = Yapi()
    y.kutu((-.40, -.025, -.52), (.40, .025, -.22), malzeme("tabela", srgb("#3A1E10"), .55, isima=.02), .02)
    y.kutu((-.375, -.030, -.497), (.375, -.022, -.243), malzeme("tabela_ic", srgb("#5B2E18"), .6), .012)
    for s in (1, -1):
        y.boru(np.array([[.30 * s, 0, -.22], [.30 * s, 0, .4], [.30 * s, 0, 1.4]]), .010, m_koyu(), n=7)
    o = y.nesne("tabela", 40)
    h = yazi3("1913", .215, m_plastik("yil", "#FFD23E", .3, isima=.45), .03, .005)
    h.parent, h.location = o, (0, -.050, -.37)
    return o


def eski_salon(isima=.72, g=88):
    hava("#FFE9C8", .50)
    salon("fab_1913", zemin="fab_1913_zemin", isima=isima)
    isik((0, 0, .8), g, "#FFC27A")


def c_bant(sure):
    """1913: arabalar bandın üstünde ilerliyor; her usta kendi işini yapıyor."""
    eski_salon()
    b = Bant(9.0, 1.15, .34, "#8A5A32", y0=.25, koyu="#3A2C22")
    E = [EskiAraba() for _ in range(3)]
    E[1].goster("sasi", "teker", "govde", "biyik")
    E[2].goster("sasi", "teker")
    HIZ, DN = .62, .42
    I = [isci((-.70, -.72, 0), .95, lambda t: dict(eller=((.34, .20, 1.10 + .16 * abs(math.sin(9 * t))), (.36, -.10, 1.16)), goz=1.1, gul=.8, agiz=.25, bas=(.1, .15), kas=.3)),
         isci((.74, -.72, 0), 2.15, lambda t: dict(eller=((.36, .16, 1.18), (.34, -.20, 1.12 + .14 * abs(math.sin(9 * t + 1.2)))), goz=1.1 if (t * .9) % 1 < .88 else .05, gul=.9, agiz=.4, bas=(-.1, .12), kas=.5), "#B5533C", "#1E1712", sapka="#3D4656")]
    AN = [anahtar(), anahtar("#F0B63A")]
    y = tabela_1913()
    c = Kamera(35)

    def kare(t):
        s = HIZ * t
        b.ayarla(s)
        for i, e in enumerate(E):
            e.ayarla((.42 - 1.72 * i + s, .25, .34), DN, 0, olcek=.98)
            e.yuz.ayarla(1.1 * kirp(t, .3 * i), (.3 * math.sin(3 * t), -.1), 1.0, .3 + .15 * math.sin(8 * t + i), .5)
        for i, k in enumerate(I):
            k.ayarla(t)
            h = k.uc[i]
            p = yer(k.o, np.asarray(h, float)[:3])
            AN[i].location, AN[i].rotation_euler = p, (-.5, (.5 if i == 0 else -.5), 0)
        d = 1 - zipla(t + .05, .45, 1.6)
        y.location, y.rotation_euler = (0, .9, 2.42 + 1.2 * d), (.10 * math.sin(5 * t) * math.exp(-1.2 * t), .06 * math.sin(4 * t), 0)
        q = yumusat(t / sure)
        c.bak(np.array([-.35 + .55 * q, -4.25, 1.55]) + el_titremesi(t, .006), (0, 0, 1.02))
    return kare


def c_saat(sure):
    """Eskiden: tek usta, tek araba, fırıl fırıl dönen saat."""
    eski_salon(.55, 74)
    e = EskiAraba()
    e.goster("sasi", "teker", "govde", "biyik")
    y = Yapi()
    for q in (1, -1):
        y.kutu((-.55, .56 * q - .06, 0), (.55, .56 * q + .06, .20), m_plastik("takoz", "#9A6A3C", .8), .02)
    y.nesne("takoz", 40)
    k = isci((-.60, -.55, 0), .62, lambda t: dict(eller=((.32, .16, 1.02 + .04 * math.sin(4 * t)), (.10, -.10, 1.60 + .02 * math.sin(4 * t))), goz=.45, gul=-.5, agiz=.12, bas=(.1, .22), kas=.2, egim=.10), "#6E8BA6")
    y, kr = Yapi(), m_plastik("saat_yuz", "#FFF8E8", .5, isima=.22)
    X = rot("X", math.pi / 2)
    y.donel([(-.05, .60, .60), (.0, .64, .64), (.05, .60, .60), (.05, .53, .53), (.02, .52, .52)], m_plastik("saat_kasa", "#C98B2E", .3, isima=.06), n=70, M=X)
    y.donel([(.015, .53, .53), (.016, .001, .001)], kr, n=70, M=X)
    kc = malzeme("saat_cizgi", srgb("#2A1A10"), .5)
    for i in range(12):
        y.kutu((-.014 - .008 * (i % 3 == 0), -.030, .40), (.014 + .008 * (i % 3 == 0), -.018, .49), kc, .002, M=rot("Y", TAU * i / 12))
    st = y.nesne("saat", 40)
    st.location = (.34, 1.1, 1.72)
    ib = []
    for L, w, z in ((.27, .024, -.040), (.41, .016, -.052)):
        y = Yapi()
        y.boru(np.array([[0, 0, -.06], [0, 0, L * .5], [0, 0, L]]), [w, w, w * .3], malzeme("saat_ibre", srgb("#B8242E"), .4, isima=.1), n=9)
        y.kure(w * 1.6, malzeme("saat_ibre", srgb("#B8242E"), .4, isima=.1), nu=7, nv=12)
        o = y.nesne("ibre", 50)
        o.parent, o.location = st, (0, z, 0)
        ib.append(o)
    c = Kamera(35)

    def kare(t):
        e.ayarla((.30, .10, .20), .52, 0, olcek=.92, egim=0)
        e.yuz.ayarla(.42, (0, -.4), -.6, .10, -.1, -.5)
        k.ayarla(t)
        q = 12.5 * gecis(t, .0, sure * .98) + 2
        ib[0].rotation_euler.y, ib[1].rotation_euler.y = TAU * q / 12, TAU * q
        s = .02 * math.sin(28 * t)
        st.rotation_euler.y = s
        w = yumusat(t / sure)
        c.bak(np.array([.10, -4.10 + .25 * w, 1.60]) + el_titremesi(t, .006), (0, 0, 1.14))
    return kare


def c_hizli(sure):
    """Şimdi bant: arabalar peş peşe çıkıyor, kronometre 93'te; sonunda kırmızı araba geliyor."""
    eski_salon(.80, 96)
    b = Bant(9.0, 1.15, .34, "#8A5A32", y0=.25, koyu="#3A2C22")
    E = [EskiAraba() for _ in range(3)]
    a = Araba(KIRMIZI, motorlu=False)
    kr = Kronometre(.36)
    K = Patlama(konfeti_mesh(b=.028), 110, (0, -.2, 1.5), (1.4, 3.2), (0, -.35, 1), 1.1, 3.0, 1.2, tohum=4, sure=2.6, kucul=False)
    y93 = yazi3("93", .27, m_plastik("doksanuc", "#E8283C", .3, isima=.15), .03, .006, kenar=malzeme("y93_kenar", srgb("#FFFFFF"), .5, isima=.2))
    y93.parent, y93.location = kr.kok, (0, -.085, -.02)
    c = Kamera(35)

    def kare(t):
        s = 5.2 * gecis(t, -.35, 1.75) - .35
        b.ayarla(s)
        for i, e in enumerate(E):
            e.ayarla((-.6 - 1.55 * i + s * 1.06, .25, .34 + .03 * abs(math.sin(9 * t + i))), .42, 0, olcek=.96)
            e.yuz.ayarla(1.2, (.4, 0), 1.0, .55, .8)
        x = -5.65 + 1.06 * 5.2 * gecis(t, -.35, 1.75) + .20
        h = .10 * math.sin(math.pi * gecis(t, 1.70, 1.98))
        a.ayarla((x, .15, .34 + h), .42 + .24 * gecis(t, 1.6, 2.0), donus=-t * 6, olcek=.86, ez=.10 * math.exp(-7 * max(0, t - 1.98)) * math.sin(18 * max(0, t - 1.98)))
        a.yuz.ayarla((1.1, 1.1) if t < 2.02 else ((.04, 1.2) if t < 2.24 else (1.2, 1.2)), (0, 0), 1.0, .5, .7)
        k = zipla(t - .02)
        kr.kok.location, kr.kok.scale = (0, .75, 1.93), (max(1e-4, k * (1 + .05 * math.exp(-8 * (t % .3)))),) * 3
        kr.kok.rotation_euler = (0, .10 * math.sin(20 * t) * (t < 1.1), 0)
        kr.ayarla(60 * (1 - (1 - min(1, t / 1.05)) ** 1.5) * 1.55)
        K.ayarla(t - 1.10)
        q = yumusat(t / sure)
        c.bak(np.array([.15 - .15 * q, -4.25 + .20 * q, 1.56]) + el_titremesi(t, .006), (0, 0, 1.05))
    return kare


CEKIM = {k[2:]: v for k, v in list(globals().items()) if k.startswith("c_")}

if __name__ == "__main__":
    main(CEKIM)
