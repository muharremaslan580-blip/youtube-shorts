"""Derinkuyu yeraltı şehri videosunun çekimleri: kesiti görünen şehir, köstebek rehber, kovayla 85 metre, ters gökdelen, köylüler ve hayvanlar, taş kapı, 1963'te duvarı kıran ev sahibi."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cekimler import main  # noqa: E402
from antik import Ates, m_kirec  # noqa: E402
from canli import Hayvan  # noqa: E402
from ev import Kisi  # noqa: E402
from fabrika import isik, kasket  # noqa: E402
from karakter import Yuz  # noqa: E402
from kutuphane import _yalniz_kamera, kumas, lamba, m_isik, oda_havasi  # noqa: E402
from londra import pantolon  # noqa: E402
from okyanus import damla_mesh, kok  # noqa: E402
from ortak import Patlama, Ucusan, dusus, gecis, gunes, hale, kirp, kivilcim_mesh, m_plastik, m_resim, resimli, sarsinti, sekil3, yer, yildiz_sekli, zipla  # noqa: E402
from sahne import Kamera, el_titremesi  # noqa: E402
from varlik import halka  # noqa: E402
from yapi import TAU, Yapi, ekle, malzeme, rot, srgb  # noqa: E402
from yeralti import (Duvar, Kesit, Kostebek, Oda, Rakamlar, balon, balyoz, cetvel, dortayak, dortayak_mesh, gur2, kemer, kopya, kova, koylu, koylu_mesh, mesale,  # noqa: E402
                     migfer, minikler, ot_kumesi, peribacasi, sehir_plani, tas_evi, tas_kapi, tunel)

ON = -math.pi / 2


# ---------------------------------------------------------------- ortak parçalar
def hava(renk="#FFFFFF", guc=.55):
    oda_havasi(renk, guc, "#FFFFFF", .001, .1)


def magara(guc=.34):
    oda_havasi("#FFE0B8", guc, "#FFFFFF", .001, .1)


def gokyuzu(z=1.6, y=11, k=1.0):
    f = resimli("fon", 16 * k, 20 * k, m_resim("kapadokya_gok", 1, isima=.95))
    f.location = (0, y, z)
    return _yalniz_kamera(f)


def vadi(liste):
    for i, (x, y, h) in enumerate(liste):
        o = ekle(bpy.data.objects.new("peri", peribacasi(h, i + 1)))
        o.location = (x, y, 0)


class Balonlar:
    def __init__(self, liste):
        R = (("#E8283C", "#FFC93C", "#FFFFFF"), ("#2E9BFF", "#FFFFFF"), ("#FF8A3C", "#7B3FE4", "#FFD23C"))
        self.o = []
        for i, (x, y, z, r) in enumerate(liste):
            o = ekle(bpy.data.objects.new("balon", balon(R[i % 3], r)))
            self.o.append((o, x, y, z, i))

    def ayarla(self, t):
        for o, x, y, z, i in self.o:
            o.location = (x + .05 * t * (1 if i % 2 else -1), y, z + .05 * t + .015 * math.sin(2 * t + i))


def nufus(O, tohum=3, bos=None):
    """Odalara dağıtılan minik köylülerin yerleri ve sırası."""
    r, P, S = np.random.default_rng(tohum), [], []
    for o in O:
        n = 1 + (o.w > .50) + (o.w > .78)
        for j in range(n):
            P.append((o.x + ((j + .5) / n - .5 + r.uniform(-.08, .08)) * (o.w - .14), .22 + .07 * (j % 2), o.z + .012))
            S.append(o.sira + .25 * j)
    return P, S


ONDEKILER = [(-1.45, 1.0, .92), (-.62, 1.6, 1.10), (.42, 1.1, .84), (1.30, 1.5, 1.05), (.02, 3.0, 1.25), (-2.2, 2.6, 1.35), (2.3, 2.8, 1.35), (-1.2, 4.4, 1.4), (1.3, 4.8, 1.5)]


def ustu():
    """Yeryüzü: gök, peribacaları, balonlar."""
    gokyuzu(1.4)
    vadi(ONDEKILER)
    ot_kumesi(26, (-2.6, 2.6), (.10, 1.2))
    return Balonlar([(.86, 2.6, 1.42, .27), (-.98, 3.4, 1.75, .21), (2.0, 5.0, 2.2, .26)])


def tas_parca(r=.05, renk="#D8B27C", tohum=1):
    g, y = np.random.default_rng(tohum), Yapi()
    y.kutu(-r * g.uniform(.6, 1.1, 3), r * g.uniform(.6, 1.1, 3), m_kirec(renk, .5), r * .25)
    return y.mesh("tas_parca", 30)


def toz_mesh(r=.05, renk="#E9D3AC"):
    y = Yapi()
    y.kure(r, malzeme("toz" + renk, srgb(renk), 1.0, isima=.10), nu=7, nv=12)
    return y.mesh("toz", 60)


def yildizlar(n=5, R=.17, r=.030):
    k = kok("sersem")
    for i in range(n):
        o = sekil3([yildiz_sekli(r, r * .48)], m_plastik("sersem", "#FFD23C", .3, isima=.5), .016, .003)
        o.parent, o.location = k, (R * math.cos(TAU * i / n), R * math.sin(TAU * i / n), 0)
    return k


def tut(o, k, a, b, donus=0.0):
    """Nesnenin +Z ekseni kişinin yerel a noktasından b'ye baksın."""
    from mathutils import Matrix, Vector
    p, q = yer(k.o, a), yer(k.o, b)
    d = Vector(q - p).normalized()
    o.matrix_world = Matrix.Translation(Vector(p)) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(donus, 4, "Z") @ Matrix.Scale(k.o.scale[0], 4)


def isikli_mesale(yer_, k=1.0, guc=22, egim=.0):
    """Duvarda ya da elde duran meşale: (kök, ayarla)."""
    g = kok("mesale")
    o, h = mesale(.55 * k)
    o.parent = g
    from antik import alev_mesh
    al = []
    m = alev_mesh(.20 * k, .055 * k)
    for i in range(4):
        a = ekle(bpy.data.objects.new("alev", m))
        a.parent, a.location = g, (.014 * k * math.cos(2.1 * i), .014 * k * math.sin(2.1 * i), h - .02 * k)
        al.append(a)
    ha = hale(.34 * k, "#FFB64A", .55, 2.0)
    ha.parent, ha.location = g, (0, -.03, h + .08 * k)
    l = lamba((0, 0, 0), guc, "#FFB25E", .05)
    l.parent, l.location = g, (0, -.16 * k, h + .10 * k)
    g.location, g.rotation_euler = yer_, (egim, 0, 0)

    def ayarla(t, f=0.0):
        for i, a in enumerate(al):
            a.scale = (1 + .12 * math.sin(13 * t + i + f), 1 + .12 * math.cos(11 * t + i + f), (.75 + .12 * i) * (1 + .25 * math.sin((11 + i) * t + 2 * i + f)))
            a.rotation_euler = (.15 * math.sin(9 * t + i + f), .15 * math.cos(8 * t + 2 * i + f), 0)
        l.data.energy = guc * (1 + .14 * math.sin(17 * t + f) + .08 * math.sin(29 * t + f))
    return g, ayarla


# ---------------------------------------------------------------- 1. cümle
def c_kanca(sure):
    """Güneşli Kapadokya, altında kat kat ışıklı şehir: kamera dalar, sonra hepsi birden görünür."""
    hava()
    B = ustu()
    O, Y = sehir_plani(11, (-2.75, 2.75))
    K = Kesit(O, Y, (-3.2, 3.2), (-7.6, 0), .022)
    P, S = nufus(O)
    M = minikler(P)
    gunes((.4, .8, -1), 2.2, "#FFF2DC")
    isik((0, 0, -.8), 110)
    alt = isik((0, 0, -4.2), 60)
    c = Kamera(35)

    def kare(t):
        B.ayarla(t)
        K.isikla(lambda o: 1.0 if o.sira < 4 else gecis(t, .50 + .075 * o.sira, .62 + .075 * o.sira))
        M(t + .7)
        q, w = gecis(t, .48, 1.28), gecis(t, 1.26, 2.05)
        z = -.02 - 4.1 * q
        z, d = z + (-2.40 - z) * w, 4.7 + 4.1 * w - .25 * gecis(t, 0, .5) + .10 * (t - 2.05) * (t > 2.05)
        c.bak(np.array([.20 * math.sin(1.4 * t) * (1 - w), -d, z + .20]) + el_titremesi(t, .010), (0, 0, z))
    return kare


# ---------------------------------------------------------------- 2. cümle
def c_giris(sure):
    """Köstebek topraktan fırlar, kahverengi tabelayı gösterir."""
    hava()
    gokyuzu(2.4)
    vadi([(-1.65, 2.6, 1.85), (1.55, 3.0, 2.0), (.15, 4.6, 2.3), (-.9, 5.6, 1.9), (2.9, 4.4, 1.9), (-2.9, 4.6, 2.1)])
    B = Balonlar([(-.72, 3.6, 2.35, .30), (1.0, 5.5, 2.9, .30)])
    U, V = np.meshgrid(np.linspace(-6, 6, 90), np.linspace(-3, 14, 110), indexing="ij")
    y = Yapi()
    y.izgara(np.stack([U, V, .035 * gur2(U * 1.4, V * 1.4)], -1), m_kirec("#E6CF9E", .5))
    y.nesne("zemin", 0).data.shade_smooth()
    ot_kumesi(40, (-1.8, 1.8), (.5, 3.2), 5)
    y = Yapi()                                                    # delik ve taşları
    y.donel([(.030, .001, .001), (.030, .285, .285)], malzeme("cukur", srgb("#2A170B"), 1.0), n=36)
    g = np.random.default_rng(2)
    for i in range(13):
        a = TAU * i / 13
        y.kure(np.array([.085, .070, .060]) * g.uniform(.8, 1.2), m_kirec("#CFA76C", .5), c=(.32 * math.cos(a), .32 * math.sin(a), .035), nu=7, nv=11)
    d = y.nesne("delik", 40)
    d.location = (-.36, -.12, 0)
    tb = resimli("tabela", 1.06, .54, m_resim("tabela_derinkuyu", .55, isima=.12), .03)
    y, dr = Yapi(), malzeme("direk", srgb("#8D949C"), .35, metal=.5)
    for x in (-.38, .38):
        y.boru(np.array([[x, .035, -1.3], [x, .035, 0], [x, .035, .20]]), .022, dr, n=12)
    y.nesne("direkler", 40).parent = tb
    A = Kostebek(fener=False)
    A.kok.scale = (1.22,) * 3
    T = Patlama([toz_mesh(.030), tas_parca(.022)], 30, (-.36, -.14, .08), (.9, 2.0), (0, -.15, 1), .8, 3.6, 1.6, (.6, 1.3), 5, .9)
    gunes((.45, .75, -1), 2.6, "#FFF2DC")
    isik((0, 0, .7), 60)
    c = Kamera(35)

    def kare(t):
        B.ayarla(t)
        q = zipla(t - .04, .42) if t > .04 else 0
        A.kok.location = (-.36, -.12, -.98 + .98 * q)
        A.kok.rotation_euler.z = .10 * math.sin(5 * t)
        T.ayarla(t - .06)
        g_ = gecis(t, .42, .62)
        A.yuz.ayarla(1.15 * kirp(t, .3, 1.9), (.75 * g_, .35 * g_), .9, .45 + .25 * math.sin(15 * t) * (t > .4), .7)
        A.eller((-.25 + .02 * math.sin(9 * t), -.10, .22 + .30 * (1 - g_)), (.24 + .13 * g_, -.10, .25 + .30 * (1 - g_) + .28 * g_ + .02 * math.sin(16 * t), "isaret" if g_ > .3 else "acik"))
        s = zipla(t - .10, .40) if t > .10 else 0
        tb.location = (.30, .38, 1.02 + .55 * (1 - s))
        tb.rotation_euler = (0, .05 * math.sin(7 * t) * math.exp(-2 * t), 0)
        tb.scale = (max(1e-3, s),) * 3
        c.bak(np.array([.05 - .06 * t, -3.05 + .10 * t, .98]) + el_titremesi(t, .008), (0, 0, .80))
    return kare


VARIS = .98


def c_derinlik(sure):
    """Kovadaki köstebek bacadan aşağı düşer; sayaç 85 metreyi gösterir."""
    hava()
    B = ustu()
    O, Y = sehir_plani(12, (-2.4, 2.4), bos=(-.36, .36), tohum=9)
    Y.append(((0, .4), (0, -6.42), .285))
    K = Kesit(O, Y, (-2.5, 2.5), (-9.2, 0), .022)
    M = minikler(nufus(O, 5)[0], 5)
    cetvel(6.2, 10, 85, -.335, -.03)
    kv = kova(.205, .235)
    A = Kostebek()
    A.kok.scale = (.50,) * 3
    R = Rakamlar(.25, ek="m", levha="#A8703C")
    T = Patlama([toz_mesh(.030)], 26, (0, .10, -6.36), (.5, 1.3), (0, -.3, 1), .95, 1.5, 2.2, (.6, 1.5), 7, .8)
    gunes((.4, .8, -1), 2.0, "#FFF2DC")
    isik((0, 0, -.8), 90)
    isik((0, 0, -5.2), 80)
    c = Kamera(35)

    def kare(t):
        q = float(np.clip((t - .06) / (VARIS - .06), 0, 1))
        q = q * q * (3 - 2 * q) * .75 + .25 * q
        z = .10 - 6.42 * q - .07 * math.exp(-7 * max(0, t - VARIS)) * math.sin(20 * max(0, t - VARIS))
        kv.location, kv.rotation_euler = (0, .10, z), (0, .05 * math.sin(11 * t), 0)
        A.kok.location = (0, .10, z + .055)
        dus = 1 - gecis(t, VARIS, VARIS + .12)
        A.yuz.ayarla(1.0 + .40 * dus, (0, -.5 * dus), .8, .35 + .55 * dus, 1.0)
        h = .62 + .10 * dus + .03 * math.sin(31 * t)
        A.eller((-.27, -.06, h), (.27, -.06, h))
        A.ic.location.z = .05 * dus
        R.ayarla(85 * q)
        s = 1 + .35 * math.exp(-8 * max(0, t - VARIS)) * (t > VARIS)
        zk = max(z + .10, -6.10)
        R.kok.location, R.kok.scale = (.44, -.34, zk + .40), (s,) * 3
        T.ayarla(t - VARIS)
        M(t)
        B.ayarla(t)
        c.bak(np.array([0, -3.05, zk + .05 + sarsinti(t, VARIS, .04)]), (0, 0, zk - .02))
    return kare


def gokdelen(h=6.1, w=.92, d=.55, kat=28):
    """28 katlı bina; tabanı z=0, -Y'ye bakar."""
    k, y = kok("bina"), Yapi()
    dv, sr = m_plastik("bina_duvar", "#3E7FC4", .35), m_plastik("bina_serit", "#EAF3FC", .4, isima=.08)
    y.kutu((-w / 2, -d / 2, 0), (w / 2, d / 2, h), dv, .03)
    g = np.random.default_rng(4)
    c1, c2 = m_isik("bina_cam_sari", "#FFE08A", 1.0), malzeme("bina_cam", srgb("#0F2B50"), .15, kat=.6)
    kh = (h - .10) / kat
    for i in range(kat):
        z = .06 + kh * i
        y.kutu((-w / 2 - .008, -d / 2 - .012, z - .012), (w / 2 + .008, d / 2, z + .012), sr, .003)
        for j in range(5):
            x = -w / 2 + .10 + j * (w - .20) / 4
            y.kutu((x - .062, -d / 2 - .010, z + .045), (x + .062, -d / 2 + .02, z + kh - .035), c1 if g.random() < .45 else c2, .003)
    y.kutu((-.20, -.15, h), (.20, .15, h + .12), sr, .012)
    y.boru(np.array([[0, 0, h + .1], [0, 0, h + .3], [0, 0, h + .52]]), [.022, .016, .010], sr, n=10)
    y.kure(.034, m_isik("bina_lamba", "#FF3B30", 2.0), c=(0, 0, h + .53), nu=8, nv=12)
    y.nesne("bina", 30).parent = k
    y = Yapi()
    y.kutu((-.34, -.030, -.30), (.34, .03, .26), dv, .02)
    p = y.nesne("yuzluk", 30)
    p.parent, p.location = k, (0, -d / 2 - .005, h * .60)
    yz = Yuz(k, (0, -d / 2 - .045, h * .60 + .04), .100, "#3E7FC4", 0, 1.22, "#3A2A20", "#0F2B50", "#FF9FB0", "#0F2038", .45, -1.75)
    return k, yz


KONDU = .66


def c_bina(sure):
    """28 katlı bina ters döner ve şehrin yanındaki boşluğa tepetaklak girer: tam sığar."""
    hava()
    Ba = ustu()
    O, Y = sehir_plani(11, (-2.75, .42), tohum=4)
    H = 6.02
    O.append(Oda(1.18, -H - .06, 1.14, H + .60, 0))
    K = Kesit(O, Y, (-3.2, 3.2), (-7.6, 0), .022)
    M = minikler(nufus(O[:-1])[0])
    b, yz = gokdelen(H - .52)
    T = Patlama([toz_mesh(.06), tas_parca(.035)], 34, (1.18, -.10, .02), (.9, 2.2), (0, -.2, 1), .95, 2.6, 1.8, (.6, 1.6), 7, .9)
    gunes((.4, .8, -1), 2.2, "#FFF2DC")
    isik((0, 0, -.8), 110)
    isik((0, 0, -4.2), 60)
    c = Kamera(35)

    def kare(t):
        q = float(np.clip((t - .02) / (KONDU - .02), 0, 1)) ** 1.7
        z = -.06 + 6.6 * (1 - q) + .10 * abs(math.sin(13 * max(0, t - KONDU))) * math.exp(-7 * max(0, t - KONDU))
        b.location, b.rotation_euler = (1.18, .16, z), (0, math.pi, 0)
        p = gecis(t, KONDU, KONDU + .1)
        yz.ayarla(1.35 - .2 * p, (.6 * math.sin(9 * t) * p, -.3), -.2 + .3 * p, .8 - .45 * p, 1.0)
        T.ayarla(t - KONDU)
        M(t)
        Ba.ayarla(t)
        d = 8.7 - .9 * gecis(t, KONDU + .05, sure)
        c.bak(np.array([.10, -d, -2.35 + sarsinti(t, KONDU, .10)]) + el_titremesi(t, .01), (.10 + .10 * gecis(t, KONDU, sure), 0, -2.42))
    return kare


# ---------------------------------------------------------------- 3. cümle
def salon3(isik_guc=26):
    """Üç kemerli büyük mağara salonu; meşaleli."""
    magara(.42)
    D = Duvar(lambda X, Z: (np.minimum.reduce([kemer(X, Z, -1.22, .66, 1.25), kemer(X, Z, 1.22, .66, 1.25), kemer(X, Z, 0, .98, 1.80)]), 1.5), (-3.2, 3.2), (0, 4.2), 2.3, renk=1)
    me = [isikli_mesale((x, 2.12, 1.52), 1.15, isik_guc, .25)[1] for x in (-.76, .76)]
    lamba((0, 3.2, 1.2), 60, "#FFB25E", .2)
    return D, me


def c_kisiler(sure):
    """Salonu dolduran köylüler el sallıyor."""
    D, me = salon3()
    isik((0, .4, .9), 75, "#FFCF9A")
    r = np.random.default_rng(6)
    P = []
    for j, (y, n, s) in enumerate(((.10, 4, .60), (.55, 5, .64))):
        for i in range(n):
            f, h = r.uniform(0, TAU), r.uniform(9, 14)
            kol = r.integers(3)
            P.append((koylu(i * 2 + j, (((i + .5) / n - .5) * (1.55 + .35 * j), y + r.uniform(-.05, .05), 0), ON + r.uniform(-.25, .25), s * r.uniform(.88, 1.08),
                            lambda t, f=f, h=h, kol=kol: dict(eller=(((.10, .40 + .07 * math.sin(h * t + f), 1.86) if kol != 1 else (.12, .30, 1.0)), ((.10, -.40 - .07 * math.sin(h * t + f + 1), 1.86) if kol != 0 else (.12, -.30, 1.0))),
                                                              goz=1.15 * kirp(t, f, 2.1), agiz=.45 + .30 * math.sin(h * .8 * t + f), gul=1.0, kas=.6, bas=(.12 * math.sin(3 * t + f), 0))), f, h, y))
    N = []
    for j, (y, n) in enumerate(((1.0, 6), (1.45, 7), (1.9, 8))):
        for i in range(n):
            m = koylu_mesh(int(r.integers(6)), (1, 3)[int(r.integers(2))])
            o = ekle(bpy.data.objects.new("kalabalik", m))
            N.append((o, (((i + .5) / n - .5) * (2.1 + .35 * j) + r.uniform(-.05, .05), y), r.uniform(.60, .72), r.uniform(0, TAU), r.uniform(8, 13)))
    A = Kostebek()
    A.kok.scale = (.80,) * 3
    y = Yapi()
    y.kure((.42, .34, .50), m_kirec("#C99A5E", .7), c=(0, -.42, 0), nu=12, nv=26)
    y.nesne("kaya", 40)
    c = Kamera(35)

    def kare(t):
        for f in me:
            f(t)
        for k, f, h, y in P:
            k.ayarla(t)
            k.o.location.z = .045 * abs(math.sin(h * .5 * t + f))
        for o, (x, y), s, f, h in N:
            o.location, o.scale, o.rotation_euler = (x, y, .05 * abs(math.sin(h * .5 * t + f))), (s,) * 3, (0, .05 * math.sin(h * t + f), ON + .2 * math.sin(f))
        A.kok.location = (0, -.42, .47 + .05 * abs(math.sin(10 * t)))
        A.yuz.ayarla(1.2 * kirp(t, .5, 2.0), (0, .2), 1, .8, .8)
        A.eller((-.30, -.08, .68 + .04 * math.sin(20 * t)), (.30, -.08, .68 - .04 * math.sin(20 * t)))
        k = t / sure
        c.bak(np.array([0, -2.95 + .35 * k, 1.62 - .10 * k]) + el_titremesi(t, .008), (0, .35, .84))
    return kare


def c_hayvanlar(sure):
    """Koyun, keçi, inek ve eşek kemerden içeri yürür; köstebek eşeğin sırtında."""
    D, me = salon3()
    isik((0, .2, .8), 85, "#FFCF9A")
    L = [("koyun", (-.36, -.16), 1.00, -.38, 13.0, 0), ("keci", (.45, -.12), 1.00, .42, 12.0, 1.4), ("inek", (-.36, .95), 1.12, -.34, 9.0, .8), ("esek", (.44, 1.00), 1.10, .36, 9.5, 2.2)]
    H = []
    for tur, (x, y), s, d, hz, f in L:
        H.append((Hayvan(dortayak, (x, y, 0), ON + d, s, lambda t, hz=hz, f=f: dict(faz=hz * t + f, bas=(-.55 * (1 if f in (1.4, 2.2) else -1) * .55, .10 * math.sin(hz * t + f), .08 * math.sin(.5 * hz * t)),
                                                                                     agiz=max(0, math.sin(7 * t + f)) * .8, goz_=1.0 * kirp(t, f, 2.0), kulak=.4 * math.sin(hz * t + f), kuyruk=math.sin(.7 * hz * t)), tur=tur), x, y, f, hz))
    A = Kostebek()
    A.kok.scale = (.66,) * 3
    can = None
    c = Kamera(35)

    def kare(t):
        for f in me:
            f(t)
        for h, x, y, f, hz in H:
            h.kok.location = (x, y + .55 - .62 * t, 0)
            h.ayarla(t)
        e = H[3][0].kok.location
        A.kok.location = (e[0] + .02, e[1] + .10, .80 + .020 * abs(math.sin(9.5 * t)))
        A.kok.rotation_euler = (0, .06 * math.sin(9.5 * t), .15)
        A.yuz.ayarla(1.15 * kirp(t, .9, 2.2), (0, 0), 1, .7, .7)
        A.eller((-.20, -.12, .22), (.27, -.08, .64 + .05 * math.sin(18 * t)))
        c.bak(np.array([.04 * math.sin(3 * t), -2.75, 1.10]) + el_titremesi(t, .010), (0, .3, .72))
    return kare


def c_sigar(sure):
    """Kesitte herkes odasına yerleşir: insanlar, koyunlar, inekler; oda oda dolar."""
    hava()
    O, Y = sehir_plani(9, (-2.0, 2.0), z0=.55, tohum=12, ara=.56, h=.42)
    K = Kesit(O, Y, (-2.3, 2.3), (-4.9, 1.15), .020, ust=False)
    P, S = nufus(O, 8)
    M = minikler(P, 8, .185)
    r = np.random.default_rng(5)
    kal = {q: dortayak_mesh(q) for q in ("koyun", "inek", "keci", "esek")}
    for k in kal.values():
        k.location = (0, 50, 0)
    V = []
    for i, o in enumerate(O):
        if i % 3 == 1 and o.w > .5:
            q = ("koyun", "inek", "keci", "esek")[(i // 3) % 4]
            for j in range(2 if q in ("koyun", "keci") else 1):
                a = kopya(kal[q])
                V.append((a, (o.x + (-.16 + .30 * j) * o.w, .14, o.z + .012), .30 if q in ("koyun", "keci") else .29, o.sira, r.uniform(0, TAU), 1 if r.random() < .5 else -1))
    gunes((.35, .8, -.8), 1.6, "#FFF2DC")
    isik((0, 0, -.4), 105)
    isik((0, 0, -3), 50)
    c = Kamera(35)
    an = lambda s: .05 + .115 * s                                 # odanın dolma anı

    def kare(t):
        K.isikla(lambda o: .25 + .75 * gecis(t, an(o.sira) - .08, an(o.sira) + .04))
        M(t, lambda i: zipla(t - an(S[i]), .30) if t > an(S[i]) else 0)
        for a, p, s, sr, f, y in V:
            q = zipla(t - an(sr) - .06, .34) if t > an(sr) + .06 else 0
            a.location, a.scale = (p[0], p[1], p[2] + .012 * abs(math.sin(6 * t + f))), (max(1e-4, s * q),) * 3
            a.rotation_euler = (0, .04 * math.sin(6 * t + f), ON + y * (.95 + .12 * math.sin(3 * t + f)))
        k = gecis(t, 0, sure)
        c.bak(np.array([-.10 + .2 * k, -3.3 - 1.75 * k, -.95 - .75 * k]) + el_titremesi(t, .008), (0, 0, -1.05 - .80 * k))
    return kare


# ---------------------------------------------------------------- 4. cümle
def saman_mesh(renk="#F2CB55"):
    y = Yapi()
    y.boru(np.array([[-.075, 0, 0], [0, .008, .012], [.075, 0, 0]]), .0055, m_plastik("saman" + renk, renk, .7, isima=.06), n=6)
    return y.mesh("saman", 50)


def saman_yigini(en=.9, boy=.35, h=.26, n=420, tohum=3):
    r, m = np.random.default_rng(tohum), [saman_mesh(), saman_mesh("#DDAE3C"), saman_mesh("#FFE08A")]
    k, y = kok("saman"), Yapi()
    y.kure((en * .48, boy * .46, h * .9), m_plastik("saman_ic", "#C99A35", .9), nu=12, nv=26)
    y.nesne("ic", 50).parent = k
    for i in range(n):
        a, u = r.uniform(0, TAU), r.uniform(.12, 1)
        o = ekle(bpy.data.objects.new("saman", m[i % 3]))
        o.parent, o.location = k, (en * .5 * math.cos(a) * math.sqrt(1 - u * u * .9), boy * .5 * math.sin(a) * math.sqrt(1 - u * u * .9), h * u)
        o.rotation_euler, o.scale = tuple(r.uniform(-1.2, 1.2, 3) * [.5, .5, 3]), (r.uniform(.8, 1.3),) * 3
    return k


def c_ahir(sure):
    """Kayaya oyulmuş ahır: inek saman geveler, koyun yemliğin arkasından fırlar."""
    magara(.46)
    Duvar(lambda X, Z: (np.minimum(kemer(X, Z, -.95, .85, 1.35), kemer(X, Z, .95, .70, 1.10)), .7), (-2.6, 2.6), (0, 3.2), 1.5, renk=2)
    _, me = isikli_mesale((.20, 1.36, 1.30), 1.1, 30, .25)
    isik((0, 0, .7), 85, "#FFCF9A")
    I = Hayvan(dortayak, (-.50, .62, 0), ON + .50, 1.36, lambda t: dict(bas=(-.40, .12 + .06 * math.sin(8 * t), .10 * math.sin(4 * t)), agiz=.25 + .25 * math.sin(16 * t), cene=math.sin(16 * t), goz_=.95 * kirp(t, .2, 1.6), bak=(-.1, 0), kulak=.5 * math.sin(6 * t), kuyruk=math.sin(5 * t)), tur="inek")
    Ko = Hayvan(dortayak, (.50, .34, 0), ON - .46, 1.14, lambda t: dict(bas=(.36, -.05, .14 * math.sin(6 * t)), agiz=max(0, math.sin(11 * t - 2)) * .9, goz_=1.12 * kirp(t, .8, 1.9), kulak=.6 * math.sin(7 * t)), tur="koyun")
    y = Yapi()                                                    # taş yemlik
    t_ = m_kirec("#D9B47E", .6)
    y.kutu((-1.0, -.40, 0), (1.0, -.32, .34), t_, .02)
    y.kutu((-1.0, -.02, 0), (1.0, .06, .34), t_, .02)
    y.kutu((-1.0, -.36, 0), (1.0, .02, .22), t_, .02)
    y.nesne("yemlik", 30)
    s = saman_yigini(1.75, .34, .24)
    s.location = (0, -.17, .24)
    bs = saman_yigini(.15, .14, .06, 34, 5)                       # koyunun başındaki saman
    sm = Patlama([saman_mesh(), saman_mesh("#FFE08A")], 34, (.40, -.05, .52), (.7, 1.7), (0, -.25, 1), .9, 3.0, 1.6, (.8, 1.3), 6, .95)
    ag = ekle(bpy.data.objects.new("agizda", saman_mesh()))
    c = Kamera(35)

    def kare(t):
        me(t)
        I.ayarla(t)
        q = zipla(t - .22, .36) if t > .22 else 0
        Ko.kok.location.z = -.62 + .62 * q
        Ko.ayarla(t)
        sm.ayarla(t - .24)
        p = yer(Ko.kok, (.30, 0, .640))
        bs.location, bs.scale = p, (max(1e-3, q),) * 3
        a = yer(I.kok, (.62, .02, .655))
        ag.location, ag.scale, ag.rotation_euler = a, (1.6,) * 3, (0, .35 * math.sin(16 * t), .3 + .3 * math.sin(16 * t))
        c.bak(np.array([.05 - .10 * t, -2.75 + .22 * t, 1.12]) + el_titremesi(t, .006), (0, .1, .74))
    return kare


def c_kuyu(sure):
    """Kova kuyunun suyuna düşer: şap!"""
    magara(.50)
    y = Yapi()
    U, V = np.meshgrid(np.linspace(-3, 3, 50), np.linspace(-3, 3, 50), indexing="ij")
    y.izgara(np.stack([U, V, .02 * gur2(U * 3, V * 3)], -1), m_kirec("#C99F68", .6))
    y.nesne("zemin", 0).data.shade_smooth()
    Duvar(lambda X, Z: (np.minimum(kemer(X, Z, -.72, .60, 1.0), kemer(X, Z, .80, .60, 1.1)), .7), (-2.6, 2.6), (0, 2.6), 1.25, renk=1, zemin=False)
    g, y = np.random.default_rng(3), Yapi()
    for k in range(3):                                            # taş bilezik
        for i in range(15):
            a = TAU * (i + .5 * (k % 2)) / 15
            y.kutu((.60, -.128, .02 + .165 * k), (.60 + .20 * g.uniform(.9, 1.1), .128, .175 + .165 * k), m_kirec(("#DDBB86", "#CDA56E", "#E6CB9C")[int(g.integers(3))], .5), .03, M=rot("Z", a))
    y.donel([(-.3, .60, .60), (.5, .60, .60)], m_kirec("#8F6B42", .6), n=50)
    y.nesne("bilezik", 30)
    y = Yapi()
    y.donel([(.30, .60, .60), (.30, .30, .30), (.30, .001, .001)], malzeme("kuyu_su", srgb("#17A7D8"), .06, kat=1.0, isima=.35), n=50)
    y.nesne("su", 50)
    H = [halka_su(i) for i in range(3)]
    kv = kova(.20, .22)
    D = Patlama([damla_mesh(.026), damla_mesh(.017)], 60, (0, 0, .34), (1.4, 3.0), (0, 0, 1), .55, 5.5, 1.0, (.7, 1.7), 4, 1.0, False)
    isik((0, 0, .4), 95, "#FFCF9A")
    l = lamba((0, 0, .9), 12, "#7FDCFF", .1)
    c = Kamera(35)
    S = .15

    def kare(t):
        z = .30 + 1.6 * max(0, 1 - (t / S) ** 2) if t < S else .24 + .05 * math.sin(14 * (t - S)) * math.exp(-3 * (t - S))
        kv.location, kv.rotation_euler = (0, 0, z), (.10 * math.sin(9 * t), .16 * math.cos(8 * t), .4)
        D.ayarla(t - S)
        for i, o in enumerate(H):
            q = float(np.clip((t - S - .07 * i) / .40, 0, 1))
            o.scale = (max(1e-3, .20 + .38 * q),) * 2 + (max(1e-3, 1 - q),)
        c.bak(np.array([.10, -1.95 + .15 * t, 2.05]) + [0, 0, sarsinti(t, S, .03)], (0, .05, .42))
    return kare


def halka_su(i):
    y = Yapi()
    halka(y, 1, 1, .306, .030, m_plastik("su_halka", "#C9F4FF", .1, isima=.3), n=60, m=8)
    return y.nesne("su_halka", 50)


DIP = .74


def firildak(r=.17):
    """Rüzgârgülü: (kök, dönen çark). Sapı aşağıda, çark -Y'ye bakar."""
    k, y = kok("firildak"), Yapi()
    y.boru(np.array([[0, 0, -.38], [0, 0, -.1], [0, 0, 0]]), .010, m_plastik("firildak_sap", "#FFFFFF", .4), n=9)
    y.nesne("sap", 40).parent = k
    c, y = kok("cark"), Yapi()
    c.parent, c.location = k, (0, -.030, 0)
    R = ("#FF3B5C", "#FFC93C", "#2E9BFF", "#3CC46B")
    for i in range(4):
        M = rot("Y", TAU * i / 4)
        P = np.array([[0, -.004, 0], [r * .15, -.022, r * .62], [r * .72, -.004, r * .72], [r * .62, -.034, r * .15]])
        y.ucgen(P, [(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)], m_plastik("kanat" + R[i], R[i], .35, isima=.18), M=M)
    y.kure(.018, m_plastik("firildak_gobek", "#FFFFFF", .3), c=(0, -.030, 0), nu=8, nv=12)
    y.nesne("kanatlar", 0).parent = c
    return k, c


def c_baca(sure):
    """Rüzgâr yeryüzünden bacaya girer, en alttaki köstebeğin rüzgârgülünü döndürür."""
    hava()
    B = ustu()
    O, Y = sehir_plani(8, (-2.4, 2.4), bos=(-.30, .30), tohum=21)
    A0 = Oda(0, -5.55, 1.72, 1.02, 1.1, 0, .55)
    Y.append(((0, .4), (0, -4.7), .20))
    K = Kesit([o for o in O if o.z > -4.4] + [A0], Y, (-2.5, 2.5), (-8.6, 0), .022)
    minikler(nufus([o for o in O if o.z > -4.4], 5)[0], 5)(0)
    r = np.random.default_rng(3)
    m = m_isik("ruzgar", "#CFF1FF", .95)                          # rüzgâr çizgileri
    R = []
    for i in range(26):
        y = Yapi()
        L = r.uniform(.25, .55)
        y.boru(np.array([[0, 0, -L / 2], [.015, 0, 0], [0, 0, L / 2]]), [.002, .012, .002], m, n=7)
        o = _yalniz_kamera(y.nesne("ruzgar", 50))
        R.append((o, r.uniform(-.14, .14), r.uniform(0, 1), r.uniform(.9, 1.4)))
    y = Yapi()
    y.kure((.055, .008, .032), m_plastik("yaprak_y", "#5DBB4B", .5, isima=.12), nu=7, nv=14)
    ym = y.mesh("yaprak", 50)
    YP = [(ekle(bpy.data.objects.new("yaprak", ym)), r.uniform(-.12, .12), r.uniform(0, TAU), i) for i in range(7)]
    A = Kostebek()
    A.kok.scale, A.kok.location = (.86,) * 3, (-.10, .16, -5.545)
    fk, fc = firildak(.20)
    gunes((.4, .8, -1), 2.0, "#FFF2DC")
    isik((0, 0, -.6), 90)
    isik((0, 0, -5.0), 95, "#FFCF9A")
    hz = hale(.62, "#DDF5FF", .55, 1.6)
    hz.location = (0, .30, -4.62)
    c = Kamera(35)

    def kare(t):
        q = gecis(t, .04, DIP)
        zk = .10 - 5.02 * q
        B.ayarla(t)
        for o, x, f, h in R:
            p = (f + 1.7 * h * t) % 1
            z = .9 - 6.0 * p
            o.location = (x * (1 if z > -4.6 else 1 + 3.2 * (-4.6 - z)), .10, z)
            o.scale = (1, 1, 1 if z < .5 else .5)
        for o, x, f, i in YP:
            p = (t * .95 - .05 * i) / DIP
            z = .8 - 5.4 * min(p, 1.0) - .55 * max(0, p - 1.0) * .8
            o.location = (x + .06 * math.sin(9 * t + f) + (.65 * ((i % 3) - 1)) * float(np.clip(p - .95, 0, .6)), .02, max(z, -5.50))
            o.rotation_euler = (4 * t + f, 3 * t + f, 2 * t)
        u = gecis(t, DIP - .10, DIP + .10)                        # rüzgâr köstebeğe vurdu
        A.yuz.ayarla((1.15 - .35 * u) * kirp(t, .1, 2.6), (.6 - .3 * u, .5), .9, .15 + .75 * u, .9)
        A.ic.rotation_euler = (0, .04 * math.sin(16 * t) * u, 0)
        ex = .34 + .015 * math.sin(20 * t) * u
        A.eller((-.27, -.08, .20 + .44 * u), (ex, -.12, .42, "yumruk"))
        fk.location = yer(A.kok, (ex, -.20, .92))
        fc.rotation_euler.y = 3.0 * max(0, t - DIP + .12) ** 1.2 * 9
        c.bak(np.array([.05, -3.15 + .25 * gecis(t, DIP, sure), zk + .16]) + el_titremesi(t, .008), (.05, 0, zk))
    return kare


# ---------------------------------------------------------------- 5. cümle
def asker(yer_, olcek, poz, don=ON, i=0):
    return Kisi(yer_, don, olcek, poz, giysi=kumas(("#5A3550", "#3F5168", "#6B3A34")[i % 3]), sac="#1E1510", ek=migfer(), biyik=(None, "#1E1510", None)[i % 3])


def c_baskin(sure):
    """Askerler tünelden kameraya koşuyor."""
    magara(.46)
    tunel(1.62, 1.86, renk=3)
    lamba((.25, -1.75, 1.40), 105, "#FFC493", .30)
    lamba((-.45, .1, 1.45), 26, "#FFA45A", .12)
    y = Yapi()
    y.kutu((-2, 8.9, 0), (2, 9.0, 3), malzeme("dip", srgb("#1A0C05"), 1.0), .01)
    y.nesne("dip", 0)
    S, r = [], np.random.default_rng(4)
    for i, (x, yy, s) in enumerate(((.02, .55, .82), (-.42, 1.15, .78), (.44, 1.25, .78), (.02, 1.95, .80), (-.36, 2.6, .78), (.38, 2.8, .78))):
        f = r.uniform(0, TAU)
        S.append((asker((x, yy, 0), s, lambda t, f=f, i=i: dict(eller=((.30 + .22 * math.sin(15 * t + f), .24, 1.18 + .10 * math.sin(15 * t + f)), (.22, -.24, 1.72 + .05 * math.sin(15 * t + f))) if i % 2 == 0 else
                                                               ((.30 + .22 * math.sin(15 * t + f), .24, 1.18), (.30 - .22 * math.sin(15 * t + f), -.24, 1.18)), goz=1.2, agiz=.55 + .30 * math.sin(11 * t + f), gul=-.7, kas=-1.0, egim=.16), ON, i), x, yy, f))
    me = [isikli_mesale((0, 0, 0), .8, 40) for _ in range(2)]
    lamba((0, 5.2, 1.3), 130, "#FF7A3A", .2)
    c = Kamera(35)

    def kare(t):
        for k, x, yy, f in S:
            k.o.location = (x + .03 * math.sin(7.5 * t + f), yy + .85 - 1.05 * t, .055 * abs(math.sin(7.5 * t + f)))
            k.o.rotation_euler.y = 0
            k.o.rotation_euler.z = ON + .10 * math.sin(7.5 * t + f)
            k.ayarla(t)
        for (g, a), k in zip(me, (S[0][0], S[4][0])):
            g.location = yer(k.o, np.asarray(k.uc[1], float)[:3])
            g.rotation_euler = (.18, .10 * math.sin(9 * t), 0)
            a(t)
        c.bak(np.array([.05 * math.sin(9 * t), -2.35, 1.02 + .02 * math.sin(15 * t)]), (0, .3, .96))
    return kare


R_TAS, KAPAN = .74, 1.00


def tas_surat(ks, r=.115, kas="#7A4A24"):
    """Taş kapıya göz ve kaş; ağzı ortadaki deliktir."""
    return Yuz(ks, (0, -.125, .300), r, "#D8B27C", 0, 1.35, "#6B4423", kas, None, "#3A1512", .30, -1.75, 0, 1e-3)


def c_yuvarla(sure):
    """Köylüler dev taşı yuvarlayıp kapıyı içeriden kapatır."""
    magara(.40)
    Duvar(lambda X, Z: (kemer(X, Z, -.12, .92, 1.32), 2.6), (-2.8, 2.8), (0, 3.6), 1.25, renk=1)
    ks = tas_kapi(R_TAS, .22, .115)
    yz = tas_surat(ks)
    y = Yapi()                                                    # taşın yuvarlandığı oluk
    y.kutu((-1.2, .86, 0), (2.6, .92, .07), m_kirec("#C2935C", .6), .015)
    y.nesne("oluk", 20)
    K = [koylu(i, (0, 0, 0), math.pi - .30, .80, lambda t, f=f: dict(eller=((.44, .16, 1.32 + .02 * math.sin(20 * t + f)), (.44, -.14, 1.22 + .02 * math.sin(18 * t + f))), goz=(.55 if t < KAPAN - .1 else 1.2), agiz=.30 if t < KAPAN - .1 else .7,
                                                                       gul=-.3 if t < KAPAN - .1 else 1.0, kas=-.5 if t < KAPAN - .1 else .8, egim=.30 - .25 * gecis(t, KAPAN, KAPAN + .15))) for i, f in ((0, 0), (2, 2))]
    A = Kostebek()
    A.kok.scale = (.80,) * 3
    S = [asker((x, 0, 0), .62, lambda t, i=i: dict(eller=((.35, .24, 1.45), (.30, -.24, 1.62)), goz=1.25, agiz=.6, gul=-.6, kas=-.8), ON, i) for i, x in enumerate((-.30, .10))]
    T = Patlama([toz_mesh(.05), tas_parca(.03)], 40, (-.12, .78, .10), (.8, 2.0), (0, -.55, .7), .95, 2.0, 2.0, (.6, 1.6), 7, .9)
    isik((0, .2, .8), 95, "#FFCF9A")
    _, me = isikli_mesale((-1.02, 1.10, 1.50), 1.1, 20, .25)
    lamba((-.12, 1.75, 1.12), 26, "#FF9A5A", .1)
    lamba((-.12, 3.2, 1.0), 34, "#FF7A3A", .1)
    c = Kamera(35)

    def kare(t):
        me(t)
        q = float(np.clip((t + .10) / (KAPAN + .10), 0, 1))
        x = -.12 + 1.30 * (1 - q ** 1.35)
        ks.location, ks.rotation_euler = (x, .98, R_TAS + .02), (0, (x + .12) / R_TAS, 0)
        p = gecis(t, KAPAN, KAPAN + .1)
        yz.ayarla(1.15, (-.6 * (1 - p), 0), .5, 0, .2, .9 * p)
        for i, k in enumerate(K):
            k.o.location = (x + .86 + .40 * i, .72 - .30 * i, .02 * abs(math.sin(13 * t + i)))
            k.ayarla(t)
        A.kok.location = (x + .30, .42, .02 * abs(math.sin(16 * t)))
        A.kok.rotation_euler = (0, 0, .5 * (1 - p))
        A.yuz.ayarla(1.1 if p > .5 else (.45, .45), (-.4 * (1 - p), 0), 1 if p > .5 else -.2, .75 * p, .8 * p, .5 * (1 - p))
        A.eller((-.30, -.10 + .20 * (1 - p), .42 + .26 * p), (.10 + .20 * p, -.10 + .10 * (1 - p), .44 + .24 * p))
        for i, k in enumerate(S):
            k.o.location = (k.o.location[0], 3.4 - 1.75 * t + .3 * i, .05 * abs(math.sin(8 * t + i)))
            k.ayarla(t)
        T.ayarla(t - KAPAN)
        kx = .14 + .42 * (1 - gecis(t, .15, KAPAN))
        c.bak(np.array([kx, -2.80, 1.10 + sarsinti(t, KAPAN, .06)]) + el_titremesi(t, .006), (kx, .5, .92))
    return kare


BAM = .30


def c_kapandi(sure):
    """Askerler kapıya çarpıp yere oturur; taş kapı onlara dil çıkarır."""
    magara(.42)
    Duvar(lambda X, Z: (kemer(X, Z, 0, 1.52, 1.62), .18), (-2.8, 2.8), (0, 3.6), 1.25, renk=3)
    ks = tas_kapi(R_TAS, .22, .125)
    ks.location = (0, 1.22, R_TAS + .02)
    yz = tas_surat(ks)
    y = Yapi()                                                    # delikten çıkan dil
    y.kure((.092, .235, .026), malzeme("tas_dil", srgb("#FF5F80"), .35, kat=.4, isima=.10), c=(0, -.16, 0), nu=12, nv=24)
    dl = y.nesne("dil", 60)
    dl.location = (0, 1.07, R_TAS + .01)
    y = Yapi()
    y.donel([(0, .001, .001), (0, .13, .13)], malzeme("agiz_ici", srgb("#4A0F14"), .6), n=30, M=rot("X", math.pi / 2))
    o = y.nesne("agiz", 0)
    o.location = (0, 1.24, R_TAS + .02)
    S, Y = [], []
    for i, (x, d) in enumerate(((-.40, .50), (.40, -.50))):
        poz = lambda t, i=i: dict(eller=((.36, .18, 1.42), (.36, -.18, 1.42)) if t < BAM else ((.14, .34, 1.02 + .02 * math.sin(9 * t)), (.14, -.34, 1.02)), goz=1.3 if t < BAM else 1.05, bak=(0, 0) if t < BAM else (math.sin(13 * t + i), math.cos(13 * t + i)),
                                  agiz=.6 if t < BAM else .35, gul=-.6, kas=-.8 if t < BAM else .8, bas=(0, 0) if t < BAM else (.25 * math.sin(6 * t + i), .10 * math.cos(6 * t + i)))
        S.append((asker((x, 0, 0), .80, poz, ON, i), x, d))
        Y.append(yildizlar())
    P = Patlama([kivilcim_mesh(.022, "#FFD36B", 1.8), tas_parca(.024)], 34, (0, .92, 1.10), (1.2, 2.6), (0, -1, .3), .9, 2.4, 1.8, (.6, 1.4), 7, .7)
    isik((0, .2, .8), 90, "#FFCF9A")
    me = [isikli_mesale((x, 1.12, 1.56), 1.1, 20, .25)[1] for x in (-1.02, 1.02)]
    c = Kamera(35)

    def kare(t):
        for f in me:
            f(t)
        q = max(0, t - BAM)
        for i, ((k, x, d), y) in enumerate(zip(S, Y)):
            if t < BAM:                                           # sırtı dönük koşar
                k.o.location, k.o.rotation_euler = (x * .8, -.55 + 1.25 * (t / BAM) ** 1.2, .04 * abs(math.sin(20 * t + i))), (0, 0, -ON)
            else:                                                 # geri seker, kameraya dönük oturur
                s = float(np.clip(q / .34, 0, 1))
                k.o.location = (x * (.8 + .32 * s), .70 - .92 * s, -.56 * s + .55 * math.sin(math.pi * s) * (1 - s * .4))
                k.o.rotation_euler = (0, 0, -ON - (math.pi - d * .55) * gecis(s, .0, .9))
            k.ayarla(t)
            y.location = yer(k.o, (0, 0, 2.06))
            y.rotation_euler, y.scale = (.25, 0, 6 * t), (gecis(q, .30, .45) + 1e-4,) * 3
            for c_ in y.children:                                  # yıldızlar hep kameraya baksın
                c_.rotation_euler.z = -6 * t
        g = gecis(t, BAM + .30, BAM + .48)
        yz.ayarla(1.25 - .55 * g, (.5 * math.sin(6 * t) * g, -.5), .9, 0, .3 + .5 * g, .9 - .35 * g)
        dl.scale = (1, max(1e-3, g * (1 + .10 * math.sin(44 * t))), 1)
        dl.rotation_euler = (.85 + .30 * math.sin(44 * t) * g, 0, .10 * math.sin(23 * t))
        ks.location.z = R_TAS + .02 + sarsinti(t, BAM, .02)
        P.ayarla(t - BAM)
        c.bak(np.array([0, -2.70 + .20 * gecis(t, BAM, sure), 1.12 + sarsinti(t, BAM, .08)]) + el_titremesi(t, .006), (0, .5, .86))
    return kare


# ---------------------------------------------------------------- 6. cümle
def adam63(yer_, don, olcek, poz):
    """1963'ün ev sahibi: kasket, bıyık, gömlek, pantolon."""
    k = Kisi(yer_, don, olcek, poz, giysi=kumas("#6FA3C8"), sac="#2B1C12", biyik="#2B1C12", ek=kasket("#6B4A2E"), etek=False)
    pantolon("#4A3B2C", "#241A12", .145).parent = k.o
    return k


class Yapraklar63:
    """Takvimden hızla uçan yapraklar; sonunda 1963 kalır."""

    def __init__(self, en=.62, boy=.78, n=5):
        self.kok = kok("takvim")
        y = Yapi()
        y.kutu((-en / 2 - .03, 0, -boy / 2 - .03), (en / 2 + .03, .05, boy / 2 + .05), malzeme("takvim_tahta", srgb("#7A4A2A"), .6), .014)
        for s in (-1, 1):
            y.donel([(-.04, .016, .016), (.05, .016, .016)], malzeme("tel", srgb("#C9CED6"), .25, metal=.8), n=12, M=rot("X", 0) @ np.block([[np.eye(3), np.array([[s * en * .28], [-.012], [boy / 2 + .01]])], [np.zeros((1, 3)), 1]]))
        y.nesne("tahta", 30).parent = self.kok
        s = resimli("son", en, boy, m_resim("takvim_1963", .8, isima=.12))
        s.parent, s.location = self.kok, (0, -.006, 0)
        self.y = []
        for i in range(n):
            o = resimli("yaprak", en, boy, m_resim("takvim_yaprak", .8, isima=.12))
            o.parent = self.kok
            self.y.append(o)
        self.en, self.boy = en, boy

    def ayarla(self, t, bas=.02, ara=.105):
        for i, o in enumerate(self.y):
            q = max(0, t - bas - ara * i)
            u = min(1, q / .42)
            o.location = (-.55 * u ** 1.3 * (1 if i % 2 else -1), -.010 - .004 * (len(self.y) - i) - .9 * u, .30 * u - .9 * u * u)
            o.rotation_euler = (-2.2 * u, .5 * u * (1 if i % 2 else -1), 1.2 * u * (1 if i % 2 else -1))
            o.scale = (1 - .3 * u if u < 1 else 1e-4,) * 3


VURUS = (.42, .98)


def c_yil(sure):
    """1963: köy evi, tam altında karanlıkta uyuyan şehir. İçeriden çekiç sesleri; her vuruşta ev zıplar."""
    hava()
    gokyuzu(1.4)
    vadi([(-1.75, 1.8, 1.15), (1.55, 1.9, 1.25), (-.75, 3.2, 1.3), (.95, 3.6, 1.4), (2.6, 2.8, 1.4), (-2.7, 3.0, 1.4)])
    ot_kumesi(26, (-2.0, 2.0), (.06, .5))
    O, Y = sehir_plani(7, (-2.1, 2.1), z0=-.34, tohum=15)
    K = Kesit(O, Y, (-2.6, 2.6), (-4.4, 0), .021)
    e = tas_evi(1.12)
    e.location = (.36, .22, 0)
    tk = Yapraklar63()
    tk.kok.location, tk.kok.rotation_euler = (-.44, -.62, .56), (0, -.04, .16)
    T = Patlama([toz_mesh(.024), tas_parca(.016)], 22, (.36, .10, -.36), (.2, .7), (0, -.4, -.6), .9, 1.6, 2.0, (.6, 1.4), 7, .8)
    T2 = Patlama([toz_mesh(.024), tas_parca(.016)], 22, (.36, .10, -.36), (.2, .7), (0, -.4, -.6), .9, 1.6, 2.0, (.6, 1.4), 8, .8)
    gunes((.4, .8, -1), 2.3, "#FFF2DC")
    isik((0, 0, -.3), 90)
    c = Kamera(35)

    def kare(t):
        K.isikla(.0)
        tk.ayarla(t)
        s = sum(math.exp(-9 * (t - v)) * abs(math.sin(16 * (t - v))) for v in VURUS if t > v)
        e.location.z = .10 * s
        e.scale = (1.12 * (1 + .04 * s), 1.12, 1.12 * (1 - .05 * s))
        T.ayarla(t - VURUS[0])
        T2.ayarla(t - VURUS[1])
        c.bak(np.array([.02, -3.45 + .22 * t, .36 + .4 * sum(sarsinti(t, v, .05) for v in VURUS)]) + el_titremesi(t, .006), (0, 0, .12))
    return kare


CEKIC = (.52, 1.10, 1.66)


def c_tadilat(sure):
    """Kesit: solda duvara balyoz vuran ev sahibi, sağda duvarın arkasında uykusundan olan köstebek."""
    hava("#FFF1DC", .50)
    y = Yapi()
    y.kutu((-3, 1.5, 0), (.62, 1.6, 3.2), malzeme("ic_duvar", srgb("#A9CFE0"), .9, leke=.1), .01)
    y.kutu((-3, 1.47, 0), (.62, 1.5, .50), malzeme("ic_duvar2", srgb("#4E8FA8"), .8), .008)
    y.kutu((-3, -3, -.10), (.60, 1.6, 0), malzeme("ic_zemin", srgb("#B98552"), .7, leke=.15), .008)
    y.kutu((-3, -.4, 2.18), (.62, 1.6, 2.7), m_kirec("#D9B47E", .5), .02)
    y.nesne("oda", 20)
    pn = Yapi()                                                   # pencere: gündüz ışığı
    pn.kutu((-1.02, 1.455, .92), (-.42, 1.50, 1.62), malzeme("pen_cer", srgb("#FFFFFF"), .5), .01)
    pn.kutu((-.97, 1.44, .97), (-.47, 1.47, 1.57), m_isik("pen_isik", "#DFF3FF", 1.0), .004)
    pn.kutu((-.735, 1.43, .95), (-.705, 1.46, 1.59), malzeme("pen_cer", srgb("#FFFFFF"), .5), .004)
    pn.nesne("pencere", 20)
    y, t_ = Yapi(), m_kirec("#E2C291", .6)                        # kırılacak duvar: üst üste taşlar (kesiti kameraya bakar)
    g = np.random.default_rng(4)
    B = []
    for i in range(9):
        q = Yapi()
        q.kutu((-.125, -.62, -.115), (.125, 1.6, .115), m_kirec(("#E6C897", "#D9B47E", "#EBD3A8")[i % 3], .6), .022)
        o = q.nesne("tas", 30)
        o.location = (.48, 0, .12 + .240 * i)
        B.append(o)
    U, V = np.meshgrid(np.linspace(.58, 3.2, 34), np.linspace(-3, 1.6, 44), indexing="ij")
    y.izgara(np.stack([U, V, .02 * gur2(U * 4, V * 4) - .02], -1), m_kirec("#A87C4A", .6))
    X, Z = np.meshgrid(np.linspace(.58, 3.2, 34), np.linspace(-.05, 3.0, 40), indexing="ij")
    y.izgara(np.stack([X, .75 + .06 * gur2(X * 3, Z * 3), Z], -1), m_kirec("#9A7044", .7))
    y.nesne("tunel", 0).data.shade_smooth()
    def aci(t):
        """Balyozun açısı: 125° omuz üstü, 2° duvar."""
        a = 125.0
        for v in CEKIC:
            if v - .30 < t <= v:
                a = 125 - 121 * ((t - v + .30) / .30) ** 2.4 if t > v - .30 else a
            elif v < t < v + .26:
                a = 4 + 121 * gecis(t, v + .05, v + .26)
        return math.radians(a)

    def poz(t):
        a = aci(t)
        H = np.array([.30 - .10 * math.sin(a) * (a > 1.2), 0, 1.10 + .22 * math.sin(a)])
        d = np.array([math.cos(a), 0, math.sin(a)])
        kt = 1 - min(1, min(abs(t - v) for v in CEKIC) / .12)
        return dict(eller=(tuple(H + .24 * d + [0, .02, 0]), tuple(H + [0, -.02, 0])), goz=1.15 - .75 * kt, agiz=.15 + .55 * kt, gul=.2 - .6 * kt, kas=-.4 - .4 * kt, egim=.05 + .20 * (1 - a / 2.2), bas=(-.42, .05))

    k = adam63((-.45, .12, 0), -.22, .80, poz)
    bl = balyoz(.62)
    A = Kostebek()
    A.kok.scale, A.kok.location = (.74,) * 3, (.84, -.02, 0)
    P = [Patlama([tas_parca(.026), toz_mesh(.028), tas_parca(.018, "#EBD3A8")], 26, (.33, .02, 1.02), (.8, 2.0), (-.8, -.5, .5), .8, 4.0, 1.6, (.6, 1.4), 5 + i, .8) for i in range(3)]
    T = [Patlama([toz_mesh(.020)], 16, (.72, .05, 1.35), (.2, .6), (.3, -.3, -.4), .9, 1.8, 2.0, (.6, 1.4), 9 + i, .7) for i in range(3)]
    isik((-.5, 0, .9), 80)
    lamba((.90, -.50, 1.1), 7, "#FFB25E", .1)
    c = Kamera(35)

    def kare(t):
        k.ayarla(t)
        a = aci(t)
        H = np.array([.30 - .10 * math.sin(a) * (a > 1.2), 0, 1.10 + .22 * math.sin(a)])
        d = np.array([math.cos(a), 0, math.sin(a)])
        tut(bl, k, H, H + d, math.pi / 2)
        s = sum(math.exp(-8 * (t - v)) * abs(math.sin(20 * (t - v))) for v in CEKIC if t > v)
        n = sum(t > v for v in CEKIC)
        for i, o in enumerate(B):
            y_ = 1 - min(1, abs(i - 4) / 3)
            o.location.x = .48 + .030 * n * y_ + .03 * s * y_
            o.rotation_euler.y = .05 * n * y_ * (1 if i % 2 else -1)
        A.ic.location.z = .16 * s
        u = gecis(t, CEKIC[0], CEKIC[0] + .05)
        A.yuz.ayarla((.02 + 1.38 * u), (-.8 * u, .25), .5 - .9 * u, .10 + .55 * u * min(1, s * 1.5 + .4), .9 * u, -.6 * u)
        A.eller((-.225, -.06, .52 if u > .5 else .22), (.225, -.06, .52 if u > .5 else .22))
        for q, v in zip(P, CEKIC):
            q.ayarla(t - v)
        for q, v in zip(T, CEKIC):
            q.ayarla(t - v)
        c.bak(np.array([.12, -3.15 + .12 * t, 1.12 + sum(sarsinti(t, v, .035) for v in CEKIC)]) + el_titremesi(t, .006), (.17, 0, .84))
    return kare


YIKIL, ONCE = .56, .10


def c_delik(sure):
    """Karanlık tünelin içinden: duvar patlar, gün ışığıyla ev sahibinin şaşkın yüzü görünür."""
    magara(.20)
    g = np.random.default_rng(8)
    T = []
    bx, bz = .30, .215
    for j in range(14):                                           # taş duvar
        for i in range(-5, 6):
            x, z = (i + .5 * (j % 2)) * bx, (j + .5) * bz
            q = Yapi()
            q.kutu((-bx / 2 + .006, -.11, -bz / 2 + .006), (bx / 2 - .006, .11, bz / 2 - .006), m_kirec(("#D9B47E", "#C99F68", "#E2C291")[int(g.integers(3))], .6), .024)
            o = q.nesne("tas", 30)
            r = math.hypot(x / .52, (z - 1.12) / .66) * g.uniform(.90, 1.10)
            v = np.array([x * 1.9 + g.uniform(-.5, .5), -g.uniform(1.6, 3.4), g.uniform(.4, 1.9) + (z - 1.0) * .9])
            T.append((o, np.array([x, .9 + g.uniform(-.012, .012), z]), r < 1.0, v, g.uniform(-9, 9, 3), r))
            o.location = T[-1][1]
    y = Yapi()
    U, V = np.meshgrid(np.linspace(-2, 2, 40), np.linspace(-3, 1.0, 40), indexing="ij")
    y.izgara(np.stack([U, V, .02 * gur2(U * 4, V * 4)], -1), m_kirec("#A87C4A", .6))
    y.nesne("zemin", 0).data.shade_smooth()
    y = Yapi()                                                    # arkadaki aydınlık oda
    y.kutu((-3, 3.4, 0), (3, 3.5, 4), m_isik("oda_isik", "#FFF3D8", 1.05), .01)
    y.kutu((-3, 1.0, -.05), (3, 3.5, 0), malzeme("ic_zemin", srgb("#B98552"), .7), .01)
    y.nesne("oda", 20)
    def poz(t):
        q = gecis(t, YIKIL + .02, YIKIL + .20)
        return dict(eller=((.20, .28 + .06 * q, 1.10 + .60 * q), (.20, -.28 - .06 * q, 1.10 + .60 * q)), goz=1.45, agiz=.25 + .70 * q, gul=.0, kas=1.0, bas=(.10 * math.sin(4 * t), .05), bak=(.4 * math.sin(5 * t), -.1), egim=.05 + .14 * gecis(t, YIKIL + .2, sure))

    k = adam63((0, 1.55, 0), ON, .80, poz)
    bl = balyoz(.62)
    A = Kostebek()
    A.kok.scale = (.80,) * 3
    toz = Patlama([toz_mesh(.06), toz_mesh(.04)], 40, (0, .75, 1.05), (1.0, 2.6), (0, -1, .25), .95, .9, 2.4, (.6, 1.7), 7, .75)
    H = hale(1.15, "#FFF0C4", .70, 1.5)
    H.location = (0, .60, 1.12)
    sz = [hale(.11, "#FFF0C4", .9, 1.8) for _ in range(7)]        # taş aralarından sızan ışık
    for i, h in enumerate(sz):
        h.location = (g.uniform(-.40, .40), .76, 1.12 + g.uniform(-.48, .48))
    ar = lamba((0, 1.9, 1.7), 90, "#FFF0CC", .3)
    on = lamba((0, .1, 1.5), 0, "#FFE9BE", .3)
    lamba((-.5, -1.4, 1.2), 14, "#FFB25E", .2)
    c = Kamera(35)

    def kare(t):
        q, p = max(0, t - YIKIL), max(0, t - ONCE)
        for o, b, ic, v, w, r in T:
            j = .035 * math.exp(-6 * p) * abs(math.sin(22 * p)) * (t > ONCE) * max(0, 1.3 - r)
            if ic and q > 0:
                e = (1 - math.exp(-1.1 * q)) / 1.1
                P = b + v * e + [0, 0, -4.4 * q * q]
                P[2] = max(P[2], .08)
                o.location, o.rotation_euler = P, tuple(w * min(q, .75))
            else:
                o.location = b + [0, -j - .02 * (t > ONCE) * max(0, 1.2 - r), 0]
        toz.ayarla(t - YIKIL)
        u = gecis(t, YIKIL, YIKIL + .10)
        H.scale = (max(1e-3, u * (1.4 - 1.05 * gecis(q, .06, .34))),) * 3
        for i, h in enumerate(sz):
            h.scale = (max(1e-3, gecis(t, ONCE, ONCE + .05) * (1 - u) * (1 + .2 * math.sin(20 * t + i))),) * 3
        on.data.energy = 46 * u
        k.ayarla(t)
        k.o.location.y = 1.62 - .34 * gecis(t, YIKIL + .05, YIKIL + .40)
        tut(bl, k, (.22, -.34, .30), (.22, -.34, 1.3))
        A.kok.location = (-.37, -.52 - .06 * u, 0)
        A.kok.rotation_euler.z = -.9 + .9 * u                     # duvara bakarken kameraya döner
        A.ic.location.z = .10 * math.exp(-6 * q) * abs(math.sin(14 * q)) * (q > 0)
        A.yuz.ayarla(1.3, (.8 * (1 - u), .5 * (1 - u)), .3 - .6 * u, .2 + .65 * u, 1.0, -.5)
        A.eller((-.27, -.08, .24 + .40 * u), (.27, -.08, .24 + .40 * u))
        c.bak(np.array([.05, -2.30 + .10 * t, 1.12 + sarsinti(t, ONCE, .02) + sarsinti(t, YIKIL, .08)]) + el_titremesi(t, .006), (0, .6, 1.00))
    return kare


def c_gecit(sure):
    """Ev sahibi delikten bakar; kamera geri çekildikçe altındaki şehir kat kat aydınlanır."""
    hava()
    B = ustu()
    O, Y = sehir_plani(11, (-2.75, 2.75))
    K = Kesit(O, Y, (-3.2, 3.2), (-7.6, 0), .022)
    e = tas_evi(.98)
    e.location = (-.34, .16, 0)
    ilk = min((o for o in O if o.sira < 1), key=lambda o: abs(o.x + .34))
    y = Yapi()                                                    # evin altından ilk odaya inen delik
    y.donel([(0, .001, .001), (0, .105, .105)], malzeme("cukur", srgb("#2A170B"), 1.0), n=24, M=rot("X", math.pi / 2))
    k = adam63((ilk.x - .12, .16, ilk.z + .012), ON, .158, lambda t: dict(eller=((.10, .34 + .03 * math.sin(14 * t), 1.80), (.10, -.34 - .03 * math.sin(14 * t), 1.80)), goz=1.45, agiz=.85, gul=.7, kas=1.0, bas=(.35 * math.sin(5 * t), 0), bak=(.5 * math.sin(5 * t), 0)))
    A = Kostebek()
    A.kok.scale, A.kok.location = (.33,) * 3, (ilk.x + .20, .12, ilk.z + .012)
    gunes((.4, .8, -1), 2.2, "#FFF2DC")
    isik((0, 0, -.8), 110)
    isik((0, 0, -4.2), 60)
    c = Kamera(35)

    def kare(t):
        B.ayarla(t)
        K.isikla(lambda o: 1.0 if o is ilk else gecis(t, .10 + .075 * o.sira, .24 + .075 * o.sira))
        k.ayarla(t)
        k.o.location.z = ilk.z + .012 + .02 * abs(math.sin(9 * t))
        A.yuz.ayarla(1.1 * kirp(t, .6, 2.2), (0, 0), 1, .7, .8)
        A.eller((-.24, -.10, .22), (.29, -.08, .64 + .06 * math.sin(18 * t)))
        q = gecis(t, .16, 1.15)
        d = 1.75 + 7.0 * q
        c.bak(np.array([(ilk.x + .02) * (1 - q), -d, -.42 - 1.75 * q]) + el_titremesi(t, .006), ((ilk.x + .02) * (1 - q), 0, -.50 - 1.90 * q))
    return kare


CEKIM = {k[2:]: v for k, v in list(globals().items()) if k.startswith("c_")}
if __name__ == "__main__":
    main(CEKIM)
