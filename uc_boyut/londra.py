"""1966 Londrası: saat kulesi, parlamento, iki katlı otobüs, telefon kulübesi, sokak lambası, çit, polis ve hırsız kılıkları."""
import math

import bpy
import numpy as np

from kutuphane import _yalniz_kamera, duzlem, kumas, m_huzme, m_isik
from ortak import hale, m_plastik, m_resim, resimli, yazi3
from varlik import _yapraklar, halka, m_yaprak
from yapi import TAU, Yapi, ekle, m_altin, malzeme, rot, srgb, tas


def tas_rengi():
    return malzeme("parlamento", srgb("#C6A878"), .85, leke=.25, leke_olcek=2.2)


def saat_kulesi():
    """Big Ben kulesi; taban 1x1, boy ~8.4, orijinde."""
    y, t, k, al, c = Yapi(), tas_rengi(), malzeme("arduvaz", srgb("#3D4A57"), .6, leke=.2, leke_olcek=4), m_altin(), malzeme("kule_cam", srgb("#2A3646"), .3)
    y.kutu((-.50, -.50, 0), (.50, .50, 5.2), t, .03)
    for a in range(4):                                            # dikey silmeler, pencereler
        M = rot("Z", a * math.pi / 2)
        for i in range(6):
            x = -.42 + i * .168
            y.kutu((x - .022, -.545, 0), (x + .022, -.50, 5.2), t, .006, M=M)
        for j in range(6):
            z = .35 + j * .80
            y.kutu((-.50, -.552, z - .05), (.50, -.50, z), t, .008, M=M)
            for i in range(5):
                x = -.336 + i * .168
                y.kutu((x - .038, -.508, z + .12), (x + .038, -.499, z + .62), c, .004, M=M)
        for s in (-1, 1):
            y.kutu((s * .50 - .06, -.56, 0), (s * .50 + .06, -.44, 5.35), t, .012, M=M)
        y.kutu((-.62, -.64, 5.20), (.62, -.50, 5.34), al, .015, M=M)
    y.kutu((-.60, -.60, 5.30), (.60, .60, 6.62), t, .03)
    for a in range(4):
        M = rot("Z", a * math.pi / 2)
        y.izgara(np.array([[[-.50, -.612, 5.46], [-.50, -.612, 6.46]], [[.50, -.612, 5.46], [.50, -.612, 6.46]]]), m_resim("saat_kadran", .5, isima=.35), M=M)
        for s in (-1, 1):
            y.kutu((s * .58 - .05, -.66, 5.30), (s * .58 + .05, -.56, 6.95), al, .012, M=M)
            y.donel([(6.95, .055, .055), (7.20, .002, .002)], al, n=8, M=M @ tas(s * .58, -.61, 0))
        y.kutu((-.66, -.68, 6.60), (.66, -.56, 6.74), al, .015, M=M)
        for i in range(7):
            x = -.45 + i * .15
            y.kutu((x - .025, -.52, 6.74), (x + .025, -.46, 7.10), t, .006, M=M)
    y.kutu((-.44, -.44, 6.7), (.44, .44, 7.12), malzeme("cankulesi", srgb("#1D232C"), .8), .01)
    K = rot("Z", math.pi / 4)
    q = math.sqrt(2)
    y.donel([(7.10, .60 * q, .60 * q), (7.16, .60 * q, .60 * q), (7.66, .30 * q, .30 * q)], k, n=4, M=K)
    y.donel([(7.66, .31 * q, .31 * q), (7.74, .31 * q, .31 * q), (7.76, .26 * q, .26 * q), (7.96, .26 * q, .26 * q)], al, n=4, M=K)
    y.donel([(7.96, .30 * q, .30 * q), (8.02, .29 * q, .29 * q), (8.80, .03, .03), (9.15, .004, .004)], k, n=4, M=K)
    y.kure(.05, al, c=(0, 0, 8.95), nu=8, nv=12)
    return y.nesne("saat_kulesi", 25)


def parlamento(uz=9.0, yuk=2.6):
    """Kuleye bitişik gotik cephe: +X yönünde uzar."""
    y, t, k, c = Yapi(), tas_rengi(), malzeme("arduvaz", srgb("#3D4A57"), .6, leke=.2, leke_olcek=4), malzeme("pencere_sari", srgb("#F6C56A"), .4, isima=.7)
    y.kutu((0, 0, 0), (uz, 1.6, yuk), t, .02)
    y.kutu((.1, .3, yuk), (uz - .1, 1.3, yuk + .42), k, .20)
    n = int(uz / .52)
    for i in range(n + 1):
        x = i * uz / n
        y.kutu((x - .07, -.14, 0), (x + .07, .04, yuk + .25), t, .015)
        y.donel([(yuk + .25, .085, .085), (yuk + .30, .060, .060), (yuk + .78, .002, .002)], t, n=8, M=tas(x, -.05, 0))
        if i < n:
            for j in range(3):
                z = .30 + j * .80
                for u in (.17, .37):
                    y.kutu((x + u - .055, -.012, z), (x + u + .055, .01, z + .50), c if (i * 7 + j * 3 + int(u * 10)) % 5 < 3 else malzeme("kule_cam", srgb("#2A3646"), .3), .004)
                y.kutu((x, -.05, z + .60), (x + uz / n, .01, z + .66), t, .01)
    return y.nesne("parlamento", 25)


def otobus(yazi="LONDRA"):
    """İki katlı kırmızı otobüs: boyu 2.3 (X), tabanı z=0, burnu -X'e bakar, yan yüzü -Y."""
    y = Yapi()
    kr, cm, bej, si, kr2 = m_plastik("otobus", "#D3141C", .18), malzeme("oto_cam", srgb("#22384F"), .08, kat=1.0, isima=.05), m_plastik("oto_bej", "#F6EBCB", .35), malzeme("lastik", srgb("#15151A"), .7), malzeme("jant", srgb("#C9CDD4"), .3, metal=.8)
    y.kutu((-1.15, -.36, .16), (1.15, .36, 1.42), kr, .09)
    y.kutu((-1.16, -.368, .76), (1.16, .368, .83), bej, .012)
    for z0, z1, x0, x1, n in ((.46, .73, -.62, 1.02, 5), (.93, 1.24, -1.02, 1.02, 6)):
        for i in range(n):
            a = x0 + i * (x1 - x0) / n
            for s in (-1, 1):
                y.kutu((a + .025, s * .372 - .006, z0), (a + (x1 - x0) / n - .025, s * .372 + .006, z1), cm, .02)
    for z0, z1 in ((.46, .73), (.93, 1.24)):
        y.kutu((-1.165, -.29, z0), (-1.145, .29, z1), cm, .02)
        y.kutu((1.145, -.29, z0), (1.165, .29, z1), cm, .02)
    y.kutu((-1.17, -.22, 1.27), (-1.14, .22, 1.37), si, .01)
    y.kutu((-.42, -.382, .775), (.42, -.366, .905), si, .01)
    for x in (-.72, .74):
        for s in (-1, 1):
            M = tas(x, s * .33, .19) @ rot("X", math.pi / 2)
            y.donel([(-.06, .10, .10), (-.05, .185, .185), (.05, .185, .185), (.06, .10, .10)], si, n=26, M=M, kapak=True)
            y.donel([(-.068, .10, .10), (.068, .10, .10)], kr2, n=22, M=M, kapak=True)
    for s in (-1, 1):
        y.kure((.03, .055, .055), m_isik("far", "#FFF1C0", 5), c=(-1.16, .24 * s, .36), nu=8, nv=14)
    o = y.nesne("otobus", 40)
    h = yazi3(yazi, .072, malzeme("oto_yazi", srgb("#FFFFFF"), .4, isima=.6), .008, .001)
    h.parent, h.location = o, (0, -.388, .840)
    return o


def telefon():
    """Kırmızı telefon kulübesi: 0.9x0.9x2.5, camlı yüzü -Y."""
    y = Yapi()
    kr, cm, ak = m_plastik("kulube", "#D3141C", .22), malzeme("kulube_cam", srgb("#9CC2D6"), .08, kat=1.0, isima=.22), malzeme("kulube_yazi", srgb("#FBF6E8"), .5, isima=.4)
    y.kutu((-.45, -.45, 0), (.45, .45, .16), kr, .02)
    y.kutu((-.38, -.38, .16), (.38, .38, 2.02), cm, .01)
    for a in range(4):
        M = rot("Z", a * math.pi / 2)
        for s in (-1, 1):
            y.kutu((s * .41 - .045, -.45, .1), (s * .41 + .045, -.36, 2.12), kr, .012, M=M)
        for x in (-.13, .13):
            y.kutu((x - .012, -.415, .3), (x + .012, -.375, 2.05), kr, .004, M=M)
        for j in range(9):
            y.kutu((-.38, -.412, .28 + j * .215), (.38, -.375, .305 + j * .215), kr, .004, M=M)
        y.kutu((-.45, -.45, 2.05), (.45, -.36, 2.30), kr, .015, M=M)
        y.kutu((-.34, -.462, 2.105), (.34, -.44, 2.235), ak, .008, M=M)
    y.kutu((-.42, -.42, 2.20), (.42, .42, 2.34), kr, .03)
    y.donel([(2.33, .56, .56), (2.42, .50, .50), (2.50, .30, .30), (2.53, .02, .02)], kr, n=4, M=rot("Z", math.pi / 4))
    o = y.nesne("telefon", 40)
    h = yazi3("TELEPHONE", .070, malzeme("kul_yazi", srgb("#17181C"), .5), .006, .001)
    h.parent, h.location = o, (0, -.466, 2.17)
    return o


def sokak_lambasi(boy=2.9, guc=3.2, isik=0.0):
    y, k = Yapi(), malzeme("dokum", srgb("#14171C"), .42, metal=.4)
    y.donel([(0, .13, .13), (.10, .12, .12), (.16, .07, .07), (.55, .055, .055), (.62, .075, .075), (.70, .040, .040), (boy - .1, .028, .028), (boy, .045, .045)], k, n=20, kapak=True)
    y.boru(np.array([[-.20, 0, boy - .30], [0, 0, boy - .28], [.20, 0, boy - .30]]), .016, k, n=8)
    y.donel([(boy, .075, .075), (boy + .28, .125, .125)], m_isik("lamba_cam", "#FFD58A", guc), n=6)
    y.donel([(boy + .28, .150, .150), (boy + .36, .080, .080), (boy + .44, .015, .015)], k, n=6, kapak=True)
    o = y.nesne("sokak_lambasi", 35)
    h = hale(.62, "#FFCF80", .75, 1.6)
    h.parent, h.location = o, (0, -.16, boy + .14)
    if isik:
        l = bpy.data.lights.new("lamba", "POINT")
        l.energy, l.shadow_soft_size, l.color = isik, .10, srgb("#FFC777")[:3]
        q = ekle(bpy.data.objects.new("lamba", l))
        q.parent, q.location = o, (0, -.02, boy + .14)
    return o


def cit(x0, x1, y0, y1, h, tohum=3, sik=900, yaprak=.060, renk=("#2F6B2C", "#5FA544")):
    """Budanmış çalı çiti: içi koyu, üstü yaprak kaplı kutu."""
    r, y = np.random.default_rng(tohum), Yapi()
    y.kutu((x0 + .03, y0 + .03, 0), (x1 - .03, y1 - .03, h - .03), malzeme("cit_ic", srgb("#173A1B"), .95), .05)
    A = [(x1 - x0) * h, (x1 - x0) * (y1 - y0), (y1 - y0) * h * 2]
    P = []
    for i, a in enumerate(A):
        n = int(sik * a)
        u, v = r.random(n), r.random(n)
        X, Y, Z = x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, h * v
        P.append([np.stack([X, np.full(n, y0), Z], -1), np.stack([X, Y, np.full(n, h)], -1), np.stack([np.where(r.random(n) < .5, x0, x1), y0 + (y1 - y0) * u, Z], -1)][i])
    P = np.concatenate(P) + r.normal(0, .022, (sum(len(p) for p in P), 3))
    for i, m in enumerate((m_yaprak("cit_yaprak_a", *renk), m_yaprak("cit_yaprak_b", renk[1], "#8CC75A"))):
        _yapraklar(y, r, P[i::2], yaprak, m)
    return y.nesne("cit", 0)


# ---------------------------------------------------------------- kılıklar (ev.yuzlu'nun ek= seçeneği)
def polis_takimi(y, G, B):
    """Londra polisi: yüksek miğfer, gümüş yıldız, düğmeler, kemer."""
    lc, gu = malzeme("migfer", srgb("#141B30"), .55, kumas=.3), malzeme("gumus", srgb("#DDE3EC"), .18, metal=1.0)
    M = B @ tas(.010, 0, 0) @ rot("Y", -.06)
    y.donel([(1.722, .134, .120), (1.727, .138, .124), (1.736, .124, .110), (1.775, .119, .106), (1.835, .108, .097), (1.885, .084, .076), (1.918, .046, .042), (1.930, .002, .002)], lc, n=44, M=M)
    halka(y, .1215, .1085, 1.752, .0065, malzeme("serit_gumus", srgb("#A9B4C6"), .3, metal=.8), n=44, m=6, M=M)
    y.kure(.014, gu, c=(0, 0, 1.938), nu=8, nv=12, M=M)
    from ortak import yildiz_sekli
    S = yildiz_sekli(.043, .026, 8, .0)
    T = M @ tas(.1185, 0, 1.812) @ rot("Y", -.18)
    P = np.array([[.010, p[0], p[1]] for p in S])
    y.ucgen(np.vstack([P, [[.022, 0, 0]]]), [[len(P), (i + 1) % len(P), i] for i in range(len(P))] + [[len(P), i, (i + 1) % len(P)] for i in range(len(P))], gu, M=T)
    y.kure((.010, .015, .015), malzeme("rozet", srgb("#1E3F8A"), .3, kat=.6), c=(.016, 0, 0), nu=8, nv=12, M=T)
    from varlik import _ara
    y.boru(_ara([(.018, .104, 1.720), (.052, .096, 1.640), (.078, .060, 1.578), (.088, 0, 1.562), (.078, -.060, 1.578), (.052, -.096, 1.640), (.018, -.104, 1.720)], 5), .0040, lc, n=6, M=B)
    for i in range(6):
        z = 1.43 - i * .075
        y.kure((.007, .0105, .0105), gu, c=(.158 + .012 * math.sin((1.43 - z) * 5), 0, z), nu=7, nv=10, M=G)
    halka(y, .170, .210, 1.02, .022, malzeme("kemer", srgb("#101116"), .35, kat=.4), n=40, m=8, M=G)
    y.kutu((.180, -.034, .992), (.200, .034, 1.048), gu, .006, M=G)


def hirsiz_takimi(y, G, B):
    """Siyah bere ve göz bandı."""
    k = malzeme("hirsiz_kara", srgb("#17181D"), .8, kumas=.3, kabart=(60, .5))
    M = B @ tas(.012, 0, 0)
    y.donel([(1.664, .1000, .0850), (1.670, .1068, .0905), (1.690, .1078, .0915), (1.710, .1066, .0905), (1.717, .1000, .0850)], k, n=48, M=M)
    N = B @ tas(.002, 0, 0) @ rot("Y", -.10)
    y.donel([(1.735, .112, .098), (1.775, .108, .095), (1.812, .086, .076), (1.836, .046, .041), (1.842, .002, .002)], k, n=40, M=N)
    halka(y, .108, .094, 1.738, .017, k, n=40, m=10, M=N, basik=1.25)
    del G


def bekci_takimi(y, G, B):
    """Siperlikli şapka ve düğmeler."""
    lc, al = malzeme("bekci", srgb("#23365E"), .7, kumas=.3), m_altin()
    M = B @ tas(.006, 0, 0) @ rot("Y", -.05)
    y.donel([(1.738, .112, .098), (1.775, .114, .100), (1.800, .146, .130), (1.812, .140, .125), (1.826, .070, .062), (1.828, .002, .002)], lc, n=44, M=M)
    halka(y, .114, .100, 1.752, .009, malzeme("kemer", srgb("#101116"), .35, kat=.4), n=44, m=8, M=M)
    a, q = np.linspace(-1.15, 1.15, 17), np.linspace(0, 1, 5)
    P = np.stack([np.stack([(.112 + .062 * s * np.cos(a) ** .6) * np.cos(a), (.098 + .050 * s) * np.sin(a), 1.742 - .030 * s ** 1.5 + 0 * a], -1) for s in q])
    y.izgara(P, malzeme("kemer", srgb("#101116"), .35, kat=.4), M=M)
    y.kure((.010, .017, .017), al, c=(.126, 0, 1.785), nu=8, nv=12, M=M)
    for i in range(5):
        y.kure((.007, .0105, .0105), al, c=(.160 + .010 * math.sin(i * .4), 0, 1.42 - i * .08), nu=7, nv=10, M=G)


def pantolon(renk="#1D2436", ayakkabi="#14151A", bel=.130):
    """Kisi(etek=False) için bacaklar: aynı eksende, +X'e bakar, tabanı z=0."""
    y, k, d = Yapi(), kumas(renk, .8), malzeme("ayakkabi" + ayakkabi, srgb(ayakkabi), .3, kat=.6)
    y.donel([(.80, bel, bel + .045), (.88, bel + .028, bel + .070), (.97, bel + .034, bel + .074)], k, n=34)
    for s in (1, -1):
        y.boru(np.array([[0, .098 * s, .92], [.004, .102 * s, .72], [.014, .106 * s, .46], [0, .106 * s, .07]]), [.112, .110, .092, .086], k, n=20)
        y.kure((.140, .078, .062), d, c=(.045, .108 * s, .045), nu=10, nv=18)
    return y.nesne("pantolon", 60)


def el_feneri(uz=3.2, r=.62):
    """Fener ve ışık huzmesi: ucu orijinde, +X'e bakar."""
    y, k = Yapi(), malzeme("fener", srgb("#2A2D35"), .3, metal=.7)
    X = rot("Y", math.pi / 2)
    y.donel([(-.20, .020, .020), (-.05, .020, .020), (-.02, .036, .036), (0, .038, .038)], k, n=22, M=X, kapak=True)
    y.donel([(.002, .034, .034), (.003, .001, .001)], m_isik("fener_cam", "#FFF3CF", 8), n=20, M=X)
    o = y.nesne("fener", 40)
    b = Yapi()
    b.donel([(uz * q, .034 + (r - .034) * q, .034 + (r - .034) * q) for q in np.linspace(0, 1, 10)], m_huzme("fener_huzme", "#FFEFC0", .15, 1.6), n=36, M=X)
    _yalniz_kamera(b.nesne("huzme", 0)).parent = o
    return o


def tugla_duvar(x, y_, z, kat=(3, 3)):
    return duzlem("tugla", x, y_, z, m_resim("tugla", .9), uv=kat)
