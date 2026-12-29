"""Eski çağlar: T biçimli dikilitaşlar ve taştan kabartma hayvanlar, taş halka duvar, piramit, bozkır, deri giysili avcılar, zürafa, buğday başağı, tabela."""
import math

import bpy
import numpy as np

from canli import Govde, goz
from kutuphane import kumas
from okyanus import _ozel, kok
from ortak import m_plastik, sekil3, yazi3, yuvarlak
from varlik import _ara, _dag, halka
from yapi import TAU, Yapi, _dugum, ekle, malzeme, rot, srgb, tas


def m_kirec(renk="#D9C096", kabart=.55):
    return malzeme(f"kirec{renk}{kabart}", srgb(renk), .93, leke=.24, leke_olcek=2.3, kabart=(8, kabart))


def dikilitas(h=5.5, renk="#D9C096", kalin=.52, kol=False):
    """T biçimli dikilitaş: geniş yüzü -Y'ye bakar, altı z=0."""
    s = h / 5.5
    P = np.array([(-.62, 0), (.62, 0), (.60, 2.2), (.57, 4.10), (1.10, 4.36), (1.12, 5.38), (.30, 5.50), (-1.06, 5.44), (-1.14, 4.42), (-.58, 4.12), (-.60, 2.0)]) * s
    o = sekil3([yuvarlak(P, .10 * s, 5)], m_kirec(renk), kalin * s, .05 * s)
    if kol:                                                      # yan yüzde bükülü kol ve parmaklar, belde kemer
        y, m = Yapi(), m_kirec(renk, .3)
        d = -kalin * s / 2 - .004
        y.boru(_ara([(-.12 * s, d, 3.75 * s), (-.24 * s, d, 3.1 * s), (-.20 * s, d, 2.45 * s), (.22 * s, d, 2.0 * s), (.50 * s, d, 1.82 * s)], 6), _dag([.085 * s, .10 * s, .10 * s, .075 * s], 25), m, n=14, basik=1.0)
        for i in range(4):
            y.boru(np.array([[.46 * s, d, (1.90 - .075 * i) * s], [.54 * s, d, (1.86 - .075 * i) * s], [.605 * s, d + .02 * s, (1.82 - .075 * i) * s]]), .030 * s, m, n=8)
        y.kutu((-.60 * s, d - .02 * s, 1.22 * s), (.605 * s, d + .02 * s, 1.40 * s), m, .015 * s)
        y.nesne("kol", 50).parent = o
    return o


def tilki(b=1.0, renk="#E2CBA2", kalin=.09):
    """Taş kabartma tilki, sağa bakar; boyu b. Kuyruğu ayrı parça (kök, kuyruk, göz)."""
    k, m = kok("tilki"), m_kirec(renk, .25)
    P = np.array([(1.02, .47), (1.00, .53), (.90, .57), (.85, .62), (.845, .76), (.775, .665), (.725, .78), (.68, .65), (.60, .585), (.45, .555), (.28, .56), (.18, .52), (.145, .42), (.185, .31), (.13, .19), (.145, .03), (.235, .02),
                  (.235, .17), (.315, .285), (.45, .315), (.55, .30), (.595, .18), (.63, .03), (.73, .03), (.70, .20), (.735, .34), (.80, .425), (.90, .435)]) * b
    g = sekil3([yuvarlak(P, .022 * b, 4)], m, kalin * b, .030 * b)
    g.parent = k
    for x0, dx in ((.30, .035), (.52, -.02)):                    # öteki bacaklar, biraz geride
        q = sekil3([yuvarlak(np.array([(x0, .32), (x0 + .12, .32), (x0 + .10 + dx, .16), (x0 + .11 + 2 * dx, .03), (x0 + .02 + 2 * dx, .03), (x0 + .01 + dx, .16)]) * b, .02 * b, 3)], m, kalin * .6 * b, .02 * b)
        q.parent, q.location = k, (0, .015 * b, 0)
    y = Yapi()
    Q = _ara([(0, 0, 0), (-.14, 0, .07), (-.30, 0, .11), (-.46, 0, .06), (-.58, 0, -.03)], 6) * b
    y.boru(Q, _dag([.040 * b, .085 * b, .105 * b, .070 * b, .008 * b], len(Q)), m, n=16, basik=1.0)
    ky = y.nesne("kuyruk", 60)
    ky.parent, ky.location, ky.scale = k, (.19 * b, 0, .47 * b), (1, .5, 1)
    y = Yapi()
    y.kure((.028 * b, .014 * b, .028 * b), malzeme("tilki_goz", srgb("#2A1E14"), .3, kat=.8), c=(.860 * b, -kalin * b / 2 - .002 * b, .565 * b), nu=8, nv=14)
    y.boru(_ara([(1.00 * b, -kalin * b / 2, .490 * b), (.93 * b, -kalin * b / 2 - .003 * b, .478 * b), (.86 * b, -kalin * b / 2, .49 * b)], 4), .006 * b, malzeme("tilki_goz", srgb("#2A1E14"), .3), n=6)
    gz = y.nesne("goz", 50)
    gz.parent = k
    return k, ky, gz


class Yilan:
    """Taştan çıkan, kıvrılan yılan kabartması: baş aşağı iner. ayarla(t, uz) uz: 0-1 ne kadarı göründü."""

    def __init__(self, x=0.0, z0=1.0, L=1.4, r=.042, faz=0.0, renk="#E2CBA2", hiz=1.0):
        self.p, self.m, self.g = (x, z0, L, r, faz, hiz), m_kirec(renk, .25), malzeme("tilki_goz", srgb("#2A1E14"), .3, kat=.8)
        self.o = ekle(bpy.data.objects.new("yilan", bpy.data.meshes.new("y")))
        self.ayarla(0, 1)

    def ayarla(self, t, uz=1.0):
        x, z0, L, r, f, h = self.p
        y = Yapi()
        s = np.linspace(0, max(.02, uz), 60)
        P = np.stack([x + .085 * np.sin(11 * s * L / 1.4 - 5 * h * t + f) * np.minimum(1, s * 6), 0 * s, z0 - L * s], -1)
        y.boru(P, r * np.minimum(1, .25 + 5 * s / max(.02, uz)) * np.minimum(1, .7 + 9 * (s[-1] - s)), self.m, n=14)
        d = P[-1] - P[-4]
        a = math.atan2(d[0], -d[2])
        M = tas(*P[-1]) @ rot("Y", -a)
        y.kure((1.9 * r, 1.15 * r, 2.5 * r), self.m, c=(0, 0, -1.2 * r), nu=12, nv=20, M=M)
        for q in (-1, 1):
            y.kure(.30 * r, self.g, c=(.85 * r * q, -.95 * r, -1.2 * r), nu=6, nv=10, M=M)
        for q in (-1, 1):                                        # çatal dil
            y.boru(np.array([[0, -.3 * r, -3.4 * r], [0, -.3 * r, -4.6 * r], [.5 * r * q, -.3 * r, -5.6 * r]]), .16 * r, malzeme("yilan_dil", srgb("#C8452E"), .6), n=6, M=M)
        e, self.o.data = self.o.data, y.mesh("y", 60)
        bpy.data.meshes.remove(e)


def tas_halka(R=5.0, h=1.5, a0=0.0, a1=TAU, kalin=.55, tohum=1, renk=("#CDB183", "#BFA070", "#D9C096")):
    """Yontulmamış taşlardan örülü yuvarlak duvar."""
    r, y, z = np.random.default_rng(tohum), Yapi(), 0.0
    ms = [m_kirec(c, .4) for c in renk]
    while z < h:
        dz, a = r.uniform(.14, .24), a0 + r.uniform(0, .05)
        while a < a1:
            L = r.uniform(.28, .62)
            da = L / R
            y.kutu((-kalin / 2 + r.uniform(-.05, .05), -L * .49, z), (kalin / 2 + r.uniform(-.05, .05), L * .49, z + dz * .96), ms[r.integers(3)], .035, M=rot("Z", a + da / 2) @ tas(R, 0, 0) @ rot("X", r.uniform(-.03, .03)))
            a += da
        z += dz
    return y.nesne("duvar", 30)


def piramit(en=1.0, h=.72, kat=9, renk="#E3BE74"):
    """Basamaklı küçük piramit; tabanı z=0."""
    r, y, m = np.random.default_rng(3), Yapi(), [m_kirec(c, .35) for c in (renk, "#D6AE62", "#EBCB88")]
    for k in range(kat):
        w, z0, z1 = en / 2 * (1 - k / kat), h * k / kat, h * (k + 1) / kat
        y.kutu((-w, -w, z0), (w, w, z1), m[k % 3], .008 * en)
        n = max(2, kat - k)
        for i in range(n):                                       # ön yüzde blok araları
            x = -w + 2 * w * (i + r.uniform(.3, .7)) / n
            y.kutu((x - .004 * en, -w - .002, z0 + .01 * h), (x + .004 * en, -w + .02, z1 - .01 * h), malzeme("derz", srgb("#A47C3C"), .9), .0005)
    return y.nesne("piramit", 30)


def bozkir(en=60, on=-12, arka=40, tumsek=.35, tohum=3, renk="#CFA765", duz=3.0, ot=0):
    """Dalgalı toprak; orijinin çevresi düz. ot: kuru ot öbeği sayısı."""
    r = np.random.default_rng(tohum)
    X, Y = np.meshgrid(np.linspace(-en / 2, en / 2, 110), np.linspace(on, arka, 130), indexing="ij")
    D = [(r.uniform(0, TAU), r.uniform(.12, .8), r.uniform(0, TAU)) for _ in range(22)]
    H = lambda x, y_: tumsek * sum(np.sin(f * (x * math.cos(a) + y_ * math.sin(a)) + b) / (f * 3) ** .8 for a, f, b in D) / 3 * np.clip((np.hypot(x, y_) - duz) / (1.6 * duz), 0, 1)
    y = Yapi()
    y.izgara(np.stack([X, Y, H(X, Y)], -1), malzeme("toprak" + renk, srgb(renk), .95, leke=.22, leke_olcek=.8, kabart=(6, .6)))
    o = y.nesne("toprak", 60)
    o.data.shade_smooth()
    if ot:
        y, ms = Yapi(), [malzeme("ot" + c, srgb(c), .8) for c in ("#B9A24A", "#9C8E3C", "#D2B95C")]
        for i in range(ot):
            x, q = r.uniform(-en / 6, en / 6), r.uniform(on / 3, arka / 3)
            z = float(H(np.array(x), np.array(q)))
            for j in range(7):
                a, L = r.uniform(0, TAU), r.uniform(.14, .34)
                y.boru(np.array([[x, q, z - .02], [x + .25 * L * math.cos(a), q + .25 * L * math.sin(a), z + .6 * L], [x + .7 * L * math.cos(a), q + .7 * L * math.sin(a), z + L]]), [.010, .007, .001], ms[j % 3], n=5)
        y.nesne("ot", 0)
    return o


def avci_takimi(renk="#8A5A34", kurk="#C9A877", kolye=True, sac="#2B1C12", bant="#B5452E"):
    """Kisi(etek=False) için: dize kadar deri giysi, omuzda kürk, kemik kolye, uzun saç ve bant."""
    from yetmisler import uzun_sac
    sc = uzun_sac(sac, bant)

    def ek(y, G, B):
        d, k = kumas(renk, .8), malzeme("omuz_kurk" + kurk, srgb(kurk), .95, kumas=.6, leke=.35, leke_olcek=22, kabart=(46, 1.0))
        a, r = np.linspace(0, TAU, 49), np.random.default_rng(2)
        uc = np.repeat(r.uniform(-.045, .045, 16), 3)
        P = [np.stack([(.168 + .035 * q) * np.cos(a), (.205 + .050 * q) * np.sin(a), 0 * a + .97 - .42 * q + (np.r_[uc, uc[:1]] if q == 1 else 0)], -1) for q in (0, .35, .7, 1)]
        y.izgara(np.array(P), d)
        halka(y, .172, .208, .955, .022, kumas("#5B3A20", .8), n=36, m=8)
        halka(y, .150, .222, 1.405, .062, k, n=44, m=11, M=G, basik=.8)
        halka(y, .118, .180, 1.470, .050, k, n=40, m=10, M=G, basik=.8)
        if kolye:
            for i in range(9):
                f = (i - 4) * .30
                y.boru(np.array([[.135 * math.cos(f) + .055, .150 * math.sin(f), 1.415 - .070 * math.cos(f)], [.140 * math.cos(f) + .066, .152 * math.sin(f), 1.385 - .075 * math.cos(f)], [.138 * math.cos(f) + .070, .152 * math.sin(f), 1.345 - .080 * math.cos(f)]]), [.010, .009, .002],
                       malzeme("kemik", srgb("#F6EBD2"), .5), n=7, M=G)
        sc(y, G, B)
    return ek


def mizrak(L=2.0):
    y = Yapi()
    y.boru(np.array([[0, 0, 0], [.01, 0, L / 2], [0, 0, L]]), .018, malzeme("mizrak_sap", srgb("#7A5230"), .8, leke=.3), n=10)
    y.boru(np.array([[0, 0, L - .03], [0, 0, L + .06], [0, 0, L + .22]]), [.030, .045, .002], malzeme("cakmak", srgb("#4A4F5C"), .35), n=6, basik=.35)
    for i in range(4):
        halka(y, .022, .022, L - .06 + .022 * i, .008, malzeme("ip_bag", srgb("#E3CFA0"), .9), n=12, m=6)
    return y.nesne("mizrak", 40)


def basak(L=.9):
    """Buğday başağı, sapı orijinden +Z'ye."""
    y, s, t = Yapi(), malzeme("basak_sap", srgb("#C9A13F"), .7), malzeme("basak_tane", srgb("#F0C04A"), .55, isima=.08)
    P = _ara([(0, 0, 0), (.01 * L, 0, .5 * L), (.05 * L, 0, L)], 8)
    y.boru(P, .010 * L, s, n=8)
    for i in range(8):
        z = (.62 + .048 * i) * L
        x = .05 * L * (z / L) ** 2
        for q in (-1, 1):
            M = tas(x + .032 * L * q, 0, z + (.02 * L if q > 0 else 0)) @ rot("Y", .45 * q)
            y.kure((.026 * L, .022 * L, .046 * L), t, nu=8, nv=12, M=M)
            y.boru(np.array([[0, 0, .03 * L], [.01 * L * q, 0, .12 * L], [.03 * L * q, 0, .20 * L]]), [.004 * L, .003 * L, .0008 * L], s, n=5, M=M)
    y.kure((.024 * L, .022 * L, .05 * L), t, c=(.05 * L, 0, 1.02 * L), nu=8, nv=12)
    return y.nesne("basak", 50)


def zurafa(kafa=(0, 0, 0), agiz=0.0, goz_=1.0, bak=(0, 0), kas=0.3, gul=.8, cigne=0.0, adim=.030, kulak=0.0):
    """Zürafanın boynu ve başı, +X'e bakar: omuz z≈2.4, baş z≈5.1 m."""
    g, y = Govde(adim), Yapi()
    R, K = "#EDBE66", "#8A4B22"
    g.elips((-.75, 0, 2.05), (.95, .46, .62), R, k=.2)
    N = _ara([(-.30, 0, 2.30), (.05, 0, 3.05), (.22, 0, 3.95), (.30, 0, 4.86)], 5)
    g.yol(N, _dag([.42, .27, .205, .175], len(N)), R, .10)
    B = tas(.36, 0, 5.02) @ rot("Z", kafa[0]) @ rot("Y", kafa[1]) @ rot("X", kafa[2])
    P = lambda *q: (B @ np.array([*q, 1.0]))[:3]
    g.elips((0, 0, .02), (.25, .20, .20), R, B, .06)
    g.kapsul(P(.10, 0, -.03), P(.50, 0, -.16), .155, .110, "#F6DDA6", .08)
    J = B @ tas(.05, 0, -.14) @ rot("Y", .05 + .45 * agiz) @ tas(-.05, 0, .14)
    q = lambda *c: (J @ np.array([*c, 1.0]))[:3]
    g.kapsul(q(.12, .03 * cigne, -.17), q(.45, .05 * cigne, -.26), .09, .070, "#F6DDA6", .03)
    for s in (1, -1):
        g.kapsul(P(-.06, .08 * s, .17), P(-.09, .10 * s, .36), .042, .036, R, .03)
        g.elips(P(-.092, .102 * s, .38), (.052, .052, .050), "#3A2416", k=.01)
        E = B @ tas(-.10, .17 * s, .10) @ rot("X", -s * (.95 + .25 * kulak))
        g.elips((0, 0, .13), (.045, .062, .15), R, E, .04)
    r = np.random.default_rng(8)
    T = np.stack([r.uniform(-1.8, .9, 260), r.uniform(-.6, .6, 260), r.uniform(1.3, 5.2, 260)], -1)

    def benek(p):
        D = np.linalg.norm(p[:, None] - T[None], axis=2)
        D.sort(axis=1)
        yer = (p - B[:3, 3]) @ B[:3, :3]                             # baş ve burun beneksiz
        return np.clip((D[:, 1] - D[:, 0] - .035) / .03, 0, 1) * np.clip((-.20 - yer[:, 2]) / .06, 0, 1)
    g.boya(np.eye(4), benek, K)
    kp = malzeme("zurafa_kapak", srgb("#D9A552"), .8)
    for s in (1, -1):
        goz(y, B, (.115, .150 * s, .085), .098, goz_, bak, "#4A2E1C", kp, .3, .42 * s, bebek=.52)
        y.kure((.022, .018, .014), malzeme("burun_delik", srgb("#4A2A18"), .6), c=(.585, .045 * s, -.115), nu=7, nv=10, M=B)
        y.boru(_ara([(.20, .16 * s, .200 + .03 * kas), (.14, .23 * s, .225 + .05 * kas), (.05, .245 * s, .200 + .03 * kas)], 4), .015, malzeme("zurafa_kas", srgb("#6B3A1A"), .8), n=7, M=B)
    a = np.linspace(-1, 1, 15)
    y.boru(np.stack([.565 - .30 * np.abs(a) ** 1.4, .118 * a, -.205 + .05 * gul * np.abs(a) ** 2], -1), .010, malzeme("burun_delik", srgb("#4A2A18"), .6), n=6, M=B)
    return g, y, B


def koyu(renk, k=.72):
    """#RRGGBB rengin koyusu."""
    return "#" + "".join(f"{int(int(renk[i:i + 2], 16) * k):02X}" for i in (1, 3, 5))


def tabela(metin, alt=None, en=1.0, boy=.42, renk="#8A5A2E", yazi="#FFF3D0"):
    """Direkli ahşap tabela; direğin dibi orijinde, yazısı -Y'ye bakar."""
    from yetmisler import m_tahta
    k, y, m = kok("tabela"), Yapi(), m_tahta("tabela_t" + renk, renk, "#4E2F16" if renk == "#8A5A2E" else koyu(renk), puruz=.7)
    y.kutu((-.045, .02, 0), (.045, .09, 1.05), m, .012)
    y.kutu((-en / 2, -.03, .70), (en / 2, .03, .70 + boy), m, .03)
    y.nesne("tabela", 40).parent = k
    b = boy * (.46 if alt else .58)
    z = yazi3(metin, b, m_plastik("tabela_y" + yazi, yazi, .5, isima=.25), .02, .004, en=en * .88)
    z.parent, z.location = k, (0, -.042, .70 + boy * (.63 if alt else .5))
    if alt:
        z = yazi3(alt, boy * .22, m_plastik("tabela_a", "#FFC93C", .5, isima=.25), .02, .003, en=en * .88)
        z.parent, z.location = k, (0, -.042, .70 + boy * .22)
    return k


def tas_yuz(o, z, y_, r=.16, renk="#D9C096", egim=0.0, kas_renk="#2A1B12", biyik=None, gozluk=None, emzik=None, yanak=None):
    """Bir taşa çizgi film yüzü ekler (o'nun çocuğu); ayarla(acik, bak, gul, agiz, kas). egim: yüzün yukarı yatıklığı (rad); biyik, gozluk, emzik, yanak: renk verilirse çizilir."""
    k = kok("yuz")
    k.parent, k.location, k.rotation_euler = o, (0, y_, z), (0, -egim, -math.pi / 2)

    def ayarla(acik=1.0, bak=(0, 0), gul=.6, agiz=0.0, kas=0.0, aralik=1.25):
        for c in list(k.children):
            m = c.data
            bpy.data.objects.remove(c)
            bpy.data.meshes.remove(m)
        y, B, kr = Yapi(), np.eye(4), malzeme("yuz_kara", srgb("#2A1B12"), .35, kat=.5)
        km = malzeme("yuz_kas" + kas_renk, srgb(kas_renk), .8)
        for s in (1, -1):
            goz(y, B, (-.35 * r, aralik * r * s, 0), r, acik, bak, "#6B4423", m_kirec(renk, .3), .4 * gul, 0, bebek=.46)
            y.boru(_ara([(.62 * r, (aralik - .72) * r * s, (1.30 + .20 * kas) * r), (.64 * r, aralik * r * s, (1.48 + .35 * kas) * r), (.54 * r, (aralik + .72) * r * s, (1.22 + .22 * kas) * r)], 4), (.12 if not biyik else .20) * r, km, n=8)
            if gozluk:
                a = np.linspace(0, TAU, 33)
                y.boru(np.stack([.95 * r + 0 * a, aralik * r * s + 1.16 * r * np.cos(a), 1.10 * r * np.sin(a)], -1), .085 * r, m_plastik("gozluk" + gozluk, gozluk, .2), n=8)
            if yanak:
                y.kure((.10 * r, .42 * r, .28 * r), malzeme("yanak" + yanak, srgb(yanak), .8), c=(-.02 * r, 1.95 * r * s, -1.10 * r), nu=8, nv=16)
            if biyik:
                y.boru(_ara([(.30 * r, .02 * r * s, -1.22 * r), (.36 * r, .62 * r * s, -1.40 * r), (.24 * r, 1.30 * r * s, -1.62 * r), (.14 * r, 1.72 * r * s, -1.34 * r)], 5), _dag([.26 * r, .30 * r, .20 * r, .03 * r], 16), malzeme("biyik" + biyik, srgb(biyik), .9, kabart=(60, .8)), n=12)
        if gozluk:
            y.boru(np.array([[.98 * r, -.12 * r, .10 * r], [1.06 * r, 0, .18 * r], [.98 * r, .12 * r, .10 * r]]), .085 * r, m_plastik("gozluk" + gozluk, gozluk, .2), n=8)
        a = np.linspace(-1, 1, 15)
        if emzik:
            e, X = m_plastik("emzik" + emzik, emzik, .3), tas(.10 * r, 0, -1.62 * r) @ rot("Y", math.pi / 2)
            y.kure((.44 * r, .62 * r, .14 * r), e, nu=9, nv=22, M=X)
            halka(y, .30 * r, .30 * r, .26 * r, .075 * r, m_plastik("emzik_h", "#FFFFFF", .3), n=26, m=8, M=X)
        elif agiz > .05:
            y.kure((.10 * r, .70 * r, (.12 + .62 * agiz) * r), kr, c=(.02 * r, 0, (-1.75 - .10 * bool(biyik)) * r), nu=10, nv=22)
            y.kure((.10 * r, .42 * r, .24 * agiz * r), malzeme("yuz_dil", srgb("#F0707C"), .5), c=(.07 * r, 0, (-1.80 - .10 * bool(biyik) - .36 * agiz) * r), nu=8, nv=16)
        else:
            y.boru(np.stack([.03 * r + 0 * a, .95 * r * a, (-1.72 + .42 * gul * (a ** 2 - .5)) * r], -1), .085 * r, kr, n=8)
        y.nesne("yuz_p", 50).parent = k
    ayarla()
    return ayarla


class TasKol:
    """Taştan, bükülen çizgi film kolları. ayarla([(omuz, el, dirsek kayması), ...]) ebeveynin eksenlerinde."""

    def __init__(self, ebeveyn, r=.045, renk="#D9C096"):
        self.r, self.m = r, m_kirec(renk, .3)
        self.o = ekle(bpy.data.objects.new("taskol", bpy.data.meshes.new("k")))
        self.o.parent = ebeveyn

    def ayarla(self, kollar):
        y, r = Yapi(), self.r
        for om, el, dk in kollar:
            om, el, dk = (np.array(q, float) for q in (om, el, dk))
            P = _ara([om, (om + el) / 2 + dk, el], 8)
            y.boru(P, np.linspace(r * 1.15, r * .85, len(P)), self.m, n=14)
            d = P[-1] - P[-3]
            d /= np.linalg.norm(d) + 1e-9
            y.kure((1.45 * r,) * 3, self.m, c=el + d * r * .8, nu=10, nv=16)
            s = np.cross(d, [0, 1, 0])
            s /= np.linalg.norm(s) + 1e-9
            for a in (-.75, 0, .75):
                u = d * math.cos(a) + s * math.sin(a)
                y.boru(np.array([el + d * r * .8 + u * r * .8, el + d * r * .8 + u * r * 2.0, el + d * r * .8 + u * r * 2.7]), [.50 * r, .48 * r, .38 * r], self.m, n=9)
        e, self.o.data = self.o.data, y.mesh("k", 60)
        bpy.data.meshes.remove(e)


def m_alev(ic="#FFE668", orta="#FFA51E", dis="#FF5410", guc=1.05):
    """Yalnız ışıma: ortası sarı, kenarı kızıl; yanındaki lambadan etkilenip beyazlamaz."""
    def kur(nt, out):
        f, r, em = _dugum(nt, "ShaderNodeLayerWeight"), _dugum(nt, "ShaderNodeValToRGB"), _dugum(nt, "ShaderNodeEmission")
        f.inputs[0].default_value = .5
        e = r.color_ramp.elements
        e[0].position, e[0].color, e[1].position, e[1].color = .02, srgb(ic), .75, srgb(dis)
        q = e.new(.34)
        q.color = srgb(orta)
        em.inputs["Strength"].default_value = guc
        nt.links.new(f.outputs["Facing"], r.inputs[0])
        nt.links.new(r.outputs[0], em.inputs["Color"])
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    return _ozel(f"alev{ic}{dis}{guc}", kur)


def alev_mesh(h=.10, r=None):
    """Mum ya da ateş alevi; dibi orijinde."""
    y, r = Yapi(), r or h * .30
    p = lambda k: [(h * k * z, max(1e-4, r * k * q), max(1e-4, r * k * q)) for z, q in ((0, .30), (.12, .80), (.30, 1.0), (.52, .74), (.76, .32), (1, 0))]
    y.donel(p(1), m_alev(), n=18)
    return y.mesh("alev", 60)


class Ates:
    """Kamp ateşi: odunlar, taşlar, oynayan alevler ve ışığı."""

    def __init__(self, yer=(0, 0, 0), k=1.0, guc=160, tohum=2):
        from kutuphane import lamba
        r, y = np.random.default_rng(tohum), Yapi()
        od, ts = malzeme("odun", srgb("#4A2C18"), .9, leke=.4, kabart=(40, .6)), m_kirec("#8D8378", .4)
        for i in range(6):
            a = TAU * i / 6 + r.uniform(-.2, .2)
            y.boru(np.array([[.30 * math.cos(a), .30 * math.sin(a), .03], [.02 * math.cos(a), .02 * math.sin(a), .22]]) * k, .045 * k, od, n=9)
        for i in range(11):
            a = TAU * i / 11
            y.kure(np.array([.085, .075, .06]) * k * r.uniform(.8, 1.15), ts, c=(.40 * k * math.cos(a), .40 * k * math.sin(a), .03 * k), nu=7, nv=11)
        self.kok = kok("ates")
        self.kok.location = yer
        y.nesne("odun", 40).parent = self.kok
        m = alev_mesh(.55 * k, .15 * k)
        self.a = []
        for i in range(8):
            o = ekle(bpy.data.objects.new("alev", m))
            o.parent, o.location = self.kok, (r.uniform(-.13, .13) * k, r.uniform(-.13, .13) * k, .08 * k)
            self.a.append((o, r.uniform(0, TAU), r.uniform(.55, 1.15), r.uniform(9, 15)))
        self.l, self.g = lamba((yer[0], yer[1] - .1 * k, yer[2] + .55 * k), guc, "#FF9A4A", .12), guc

    def ayarla(self, t):
        for o, f, b, h in self.a:
            o.scale = (b * (1 + .12 * math.sin(h * 1.3 * t + f)), b * (1 + .12 * math.cos(h * 1.1 * t + f)), b * (1 + .26 * math.sin(h * t + f) + .12 * math.sin(2.3 * h * t)))
            o.rotation_euler = (.13 * math.sin(h * .7 * t + f), .13 * math.cos(h * .6 * t + 2 * f), 0)
        self.l.data.energy = self.g * (1 + .16 * math.sin(17 * t) + .10 * math.sin(29 * t + 1))


def pasta(katlar=((.42, .20), (.32, .18), (.22, .16)), mum=(14, 10, 7), renk=("#FFB3C7", "#FFE3EC", "#FFB3C7"), mumb=.10, tohum=1):
    """Doğum günü pastası → (kök, alev nesneleri, toplam boy)."""
    k, y, r, z = kok("pasta"), Yapi(), np.random.default_rng(tohum), 0.0
    kr = malzeme("pasta_krema", srgb("#FFF8F0"), .45, kat=.4)
    al, am = [], alev_mesh(mumb * .62)
    mr = ("#FF5A5F", "#3E9BFF", "#FFC93C", "#2FC29A", "#9B5DE5")
    for i, (R, h) in enumerate(katlar):
        m = malzeme("pasta" + renk[i % len(renk)], srgb(renk[i % len(renk)]), .5, kat=.3)
        y.donel([(z, R, R), (z + h * .94, R, R), (z + h, R * .97, R * .97), (z + h, 1e-3, 1e-3)], m, n=60)
        n = max(10, int(TAU * R / .055))
        for j in range(n):
            a = TAU * j / n
            y.kure((.030, .030, .026), kr, c=((R - .005) * math.cos(a), (R - .005) * math.sin(a), z + .015), nu=7, nv=11)
            u = r.uniform(.25, .60) * h                        # akan krema
            y.boru(np.array([[(R + .004) * math.cos(a), (R + .004) * math.sin(a), z + h - .008], [(R + .008) * math.cos(a), (R + .008) * math.sin(a), z + h - u]]), [.026, .020], kr, n=8)
            y.kure(.021, kr, c=((R + .008) * math.cos(a), (R + .008) * math.sin(a), z + h - u), nu=6, nv=10)
        halka(y, R - .012, R - .012, z + h, .026, kr, n=60, m=8)
        z += h
        ic = katlar[i + 1][0] if i + 1 < len(katlar) else 0
        for j in range(mum[i]):
            a, q = TAU * (j + .5 * (i % 2)) / mum[i], (R + ic) / 2 if ic else R * .55 * (mum[i] > 1)
            x, w = q * math.cos(a), q * math.sin(a)
            y.boru(np.array([[x, w, z], [x, w, z + mumb]]), .0095, m_plastik("mum" + mr[j % 5], mr[j % 5], .5, isima=.1), n=9)
            o = ekle(bpy.data.objects.new("alev", am))
            o.parent, o.location = k, (x, w, z + mumb)
            al.append((o, r.uniform(0, TAU), r.uniform(.85, 1.2)))
    y.nesne("pasta", 40).parent = k
    return k, al, z


def alevleri_oynat(al, t, guc=1.0):
    for o, f, b in al:
        q = b * guc
        o.scale = (max(1e-4, q * (1 + .08 * math.sin(15 * t + f))),) * 2 + (max(1e-4, q * (1 + .22 * math.sin(19 * t + f) + .1 * math.sin(33 * t + 2 * f))),)
        o.rotation_euler = (.16 * math.sin(11 * t + f), .16 * math.cos(9 * t + 2 * f), 0)
