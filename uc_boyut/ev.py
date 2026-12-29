"""Ev sahneleri: duvar kâğıtlı eski yatak odası, duvar takvimi, sarkaçlı saat, çalar saat, gaz lambası, yatak; bir de yüzü olan, mimik yapan karakter.

Arka duvar y=0'da, oda -Y'ye uzanır; kamera -Y'den +Y'ye bakar. Birim metre.
"""
import math

import numpy as np
from mathutils import Matrix

from cekimler import nesne
from kutuphane import GV, _bas, _eller, _sac, _yalniz_kamera, duzlem, kumas, lamba, m_huzme, m_isik, m_yaprak_kenar, yumusat
from okul import cam_pencere
from ortak import m_resim, resimli
from varlik import Kumas, _ara, _dag, halka
from yapi import TAU, Yapi, m_altin, m_celik, m_ten, m_tahta, malzeme, rot, srgb, tas, _dugum, _karisim, _mat


# ---------------------------------------------------------------- malzeme ve küçük araçlar
def m_cizgili(a, b, n=14, eksen=1, pay=.35):
    """Çizgili kumaş (pijama, külah)."""
    def kur(nt, bs, tc):
        sx = _dugum(nt, "ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["UV"], sx.inputs[0])
        k = _mat(nt, "GREATER_THAN", _mat(nt, "SINE", _mat(nt, "MULTIPLY", sx.outputs[eksen], n * TAU)), pay)
        nt.links.new(_karisim(nt, k, srgb(a), srgb(b)), bs.inputs["Base Color"])
    return malzeme(f"cizgili{a}{b}{n}{eksen}", puruz=.9, kumas=.15, kur=kur)


def duz_uv(me, en, boy):
    """Resmi yüzeye karşıdan (XZ) yansıtır."""
    vi, V = np.zeros(len(me.loops), np.int32), np.zeros(len(me.vertices) * 3, np.float32)
    me.loops.foreach_get("vertex_index", vi)
    me.vertices.foreach_get("co", V)
    V = V.reshape(-1, 3)[vi]
    me.uv_layers[0].uv.foreach_set("vector", np.stack([V[:, 0] / en + .5, V[:, 2] / boy + .5], -1).astype(np.float32).ravel())
    return me


def daire_resim(ad, r, mat):
    """-Y'ye bakan yuvarlak resim."""
    y = Yapi()
    a, q = np.linspace(0, TAU, 49), np.linspace(.001, r, 4)
    y.izgara(np.stack([q[:, None] * np.cos(a), 0 * q[:, None] * a, q[:, None] * np.sin(a)], -1), mat)
    o = y.nesne(ad, 0)
    duz_uv(o.data, 2 * r, 2 * r)
    return o


# ---------------------------------------------------------------- yüzü olan karakter (ileri yön +X)
def _agiz(y, M, c, r, gul, mat):
    """Ağız boşluğu; gul > 0 ise üstü düzleşir, köşeleri kalkar (gülen ağız)."""
    a, b = np.linspace(.02, math.pi - .02, 13), np.linspace(0, TAU, 21)
    X, Y, Z = np.sin(a)[:, None] * np.cos(b), np.cos(a)[:, None] * np.ones(21), np.sin(a)[:, None] * np.sin(b)
    g = max(0.0, gul)
    Z = np.where(Z > 0, Z * (1 - .82 * g), Z) + .55 * g * Y ** 2
    y.izgara(np.stack([c[0] + r[0] * X, c[1] + r[1] * Y, c[2] + r[2] * Z], -1), mat, M=M)


def _kafa(egim, bas, kafa):
    G = tas(0, 0, .9) @ rot("Y", egim) @ tas(0, 0, -.9)
    return G, G @ tas(0, 0, 1.5) @ rot("Z", bas[0]) @ rot("Y", bas[1]) @ np.diag([kafa, kafa, kafa, 1.0]) @ tas(0, 0, -1.515)


def yuzlu(eller, egim=0.0, bas=(0, 0), giysi=None, sac="#3A2618", goz=1.0, bak=(0, 0), agiz=0.0, gul=.4, kas=0.0, biyik=None, takke=None, kulah=None,
          yaka=None, kafa=1.30, etek=True, parmak=(False, False), ten=None, ek=None, yalniz_v=False):
    """Çizgi film yüzlü adam. goz: 0 kapalı, 1 açık, 1.4 fal taşı; bak: göz bebeğinin yönü; agiz: açıklık 0-1; gul: gülümseme (-1..1); kas: kaş kalkması; ek: eklenti çizen fonksiyon."""
    y, ten = Yapi(), ten or m_ten()
    kum = giysi or kumas("#3C5A86")
    G, B = _kafa(egim, bas, kafa)
    if etek:
        y.donel([(.02, .15, .19), (.5, .155, .195), (.93, .16, .20)], kum, n=30)
    y.donel([tuple(k) for k in GV], kum, n=44, M=G, kapak=True)
    ym = yaka or kum
    y.donel([(1.520, .066, .074), (1.512, .080, .090), (1.488, .104, .136), (1.464, .128, .176), (1.458, .122, .168), (1.480, .092, .122)], ym, n=40, M=G)
    uc = _eller(y, G, eller, kum, ten, (.080, .074, .064, .060, .058, .062), parmak=parmak)
    y.boru(np.array([[0, 0, 1.46], [.004, 0, 1.52], [.01, 0, 1.59]]), .055, ten, n=16, M=G)
    _bas(y, B, ten)
    if sac:
        _sac(y, B, sac, .15)
    sm = malzeme("sac" + (sac or "#8A8A8A"), srgb(sac or "#8A8A8A"), .75)
    ak, kara, dil = malzeme("goz_ak", srgb("#FCFBF5"), .15, kat=.6), malzeme("goz_kara", srgb("#17130F"), .12, kat=.8), malzeme("agiz_dil", srgb("#C2453E"), .4)
    acik = float(np.clip((goz - .08) / .22, 0, 1))
    for s in (1, -1):
        y.kure((.017, .011, .026), ten, c=(.004, .089 * s, 1.662), nu=8, nv=12, M=B)
        z = 1.690
        y.kure((.004 + .0165 * acik, .0245, max(.002, .0300 * min(goz, 1.45))), ak, c=(.0935, .0365 * s, z), nu=12, nv=20, M=B)
        y.kure((.001 + .0070 * acik, .0125, max(.001, .0140 * min(goz, 1.0))), kara, c=(.1080 + .0008 * acik, .0345 * s + .009 * bak[0], z + .010 * bak[1]), nu=9, nv=14, M=B)
        d = np.linspace(-.021, .021, 7)                       # uyurken kapalı göz çizgisi
        y.boru(np.stack([.1045 - 6 * d ** 2 - .0006 * 0 * d, .0365 * s + d, z - .004 - .007 * (1 - (d / .021) ** 2)], -1), max(.0002, .0030 * (1 - acik)), kara, n=6, M=B)
        zk = z + .040 + .010 * min(1.45, goz) * acik + .020 * kas
        y.boru(np.array([[.101, .013 * s, zk - .004 + .004 * kas], [.1015, .036 * s, zk + .006], [.086, .064 * s, zk - .002]]), [.0050, .0072, .0035], sm, n=7, M=B)
        if biyik:
            y.kure((.013, .027, .0095), malzeme("sac" + biyik, srgb(biyik), .8), c=(0, 0, 0), nu=8, nv=14, M=B @ tas(.106, .0225 * s, 1.6335) @ rot("X", -.32 * s))
    y.kure((.0195, .0170, .0165), malzeme("burun", srgb("#D98E62"), .55), c=(.1195, 0, 1.662), nu=10, nv=14, M=B)
    zm, w = 1.606 - .006 * agiz, .016 + .016 * agiz
    ag = min(1, agiz * 4)
    _agiz(y, B, (.0935, 0, zm + .012 * max(0, gul) * ag), (.004 + .011 * ag, w * (1 + .45 * max(0, gul) * ag), .003 + .030 * agiz), gul * ag, malzeme("agiz_ic", srgb("#3A0F12"), .5))
    y.kure((.002 + .011 * ag, w * .7, .002 + .013 * agiz), dil, c=(.0950, 0, zm - .015 * agiz), nu=8, nv=14, M=B)
    d = np.linspace(-.032, .032, 9)
    y.boru(np.stack([.0985 - 5.2 * d ** 2, d, 1.603 + gul * .015 * ((d / .032) ** 2 - .4)], -1), .0030 if agiz < .12 else .0002, kara, n=6, M=B)
    if takke:                                                 # ucu yana düşen gece takkesi
        yol = _ara([(0, 0, 1.728), (-.004, 0, 1.775), (-.012, .004, 1.825), (-.034, .024, 1.872), (-.072, .058, 1.900), (-.112, .094, 1.884), (-.138, .120, 1.838), (-.150, .134, 1.782)], 5)
        y.boru(yol, _dag([.109, .111, .098, .076, .054, .036, .022, .012], len(yol)), takke, n=32, M=B, basik=1.12)
        halka(y, .116, .101, 1.742, .017, kumas("#F7F3E8"), n=40, m=8, M=B)
        y.kure(.028, kumas("#F7F3E8"), c=(-.151, .135, 1.762), nu=9, nv=14, M=B)
    if kulah:                                                 # doğum günü külahı
        M = B @ tas(-.010, 0, 0) @ rot("Y", -.10)
        y.donel([(1.772, .074, .066), (1.86, .048, .043), (1.95, .022, .020), (1.995, .004, .004)], kulah, n=30, M=M)
        y.kure(.022, kumas("#FFD23C"), c=(0, 0, 2.005), nu=9, nv=14, M=M)
    if ek:                                                    # ek(y, G, B): kask, çanta gibi eklentiler
        ek(y, G, B)
    if yalniz_v:
        return np.concatenate(y.V).astype(np.float32), uc
    return y.mesh("yuzlu", 60), uc


class Kisi:
    """poz(t) → yuzlu() ayarları (dict; içinde "eller" olmalı). durus(t) verilirse 4x4 matris döndürür (yatma, zıplama)."""

    def __init__(self, yer, don, olcek, poz, durus=None, **sabit):
        self.poz, self.sabit, self.durus = poz, sabit, durus
        self.m, self.uc = yuzlu(**{**sabit, **poz(0)})
        self.o = nesne("kisi", self.m, yer, don, olcek=olcek)

    def ayarla(self, t):
        V, self.uc = yuzlu(yalniz_v=True, **{**self.sabit, **self.poz(t)})
        self.m.vertices.foreach_set("co", V.ravel())
        self.m.update()
        if self.durus:
            self.o.matrix_world = Matrix(self.durus(t))


# ---------------------------------------------------------------- eşyalar
class Takvim:
    """Yaprakları koparılan duvar takvimi; ortası verilen noktada, duvarda asılı. kopma(q): q saniyedir kopan ilk yaprak (eksi: duruyor)."""
    W, H = .330, .429

    def __init__(self, x=0.0, z=1.74, yapraklar=("yaprak_31", "yaprak_1"), y0=0.0):
        self.x, self.y0, self.z = x, y0, z - .085
        o = resimli("kart", .44, .686, m_resim("takvim_kart", .55, kat=.2), kalin=.012)
        o.location = (x, y0 - .014, z)
        y, W, H = Yapi(), self.W, self.H
        ken = m_yaprak_kenar()
        y.kutu((-W / 2, y0 - .044, -H / 2), (W / 2, y0 - .012, H / 2), ken, .001)
        al = m_altin()
        y.kutu((-W / 2 - .012, y0 - .054, H / 2 - .016), (W / 2 + .012, y0 - .010, H / 2 + .012), al, .004)
        for s in (-1, 1):
            y.kure((.009, .005, .009), malzeme("civi", srgb("#5A3A12"), .4, metal=.8), c=(s * W * .38, y0 - .055, H / 2 - .002), nu=7, nv=12)
        b = y.nesne("takvim_blok", 30)
        b.location = (x, 0, self.z)
        self.alt = None
        if len(yapraklar) > 1:
            self.alt = resimli("alt_yaprak", W * .995, H * .995, m_resim(yapraklar[1], .8))
            self.alt.location = (x, y0 - .0450, self.z)
        self.q, self.esinti = -1.0, 0.0
        self.k = Kumas("yaprak", self._fn, 26, 34, m_resim(yapraklar[0], .8, arka="#EFE6CC"))

    def _fn(self, u, v, t):
        W, H, q = self.W, self.H, self.q
        s = 1 - v
        a = 1.75 * float(yumusat(q / .34)) + self.esinti * (.10 + .05 * math.sin(t * 7)) + (.25 * math.sin(q * 13) * float(yumusat((q - .4) / .3)) if q > .4 else 0)
        ang = a * s ** 1.4 * (1 + .55 * (u - .5) * (1 - float(yumusat((q - .4) / .4))))
        n = v.shape[1]
        i = ang[:, ::-1]                                        # üstten aşağı topla
        sy, sz = np.zeros_like(i), np.zeros_like(i)
        sy[:, 1:], sz[:, 1:] = np.cumsum((np.sin(i[:, 1:]) + np.sin(i[:, :-1])) / 2, 1) * H / (n - 1), np.cumsum((np.cos(i[:, 1:]) + np.cos(i[:, :-1])) / 2, 1) * H / (n - 1)
        x, y, z = (u - .5) * W, -sy[:, ::-1], H / 2 - sz[:, ::-1]
        yir = np.clip((q - .26 - .10 * (1 - u)) / .08, 0, 1)      # üst kenar sağdan sola yırtılır
        y, z = y - .02 * yir, z - .015 * yir * np.random.default_rng(4).uniform(.4, 1, u.shape[0])[:, None] * v
        f = float(np.clip((q - .36) / .80, 0, 1))
        P = np.stack([x, y, z], -1)
        if f > 0:
            R = rot("Z", -1.0 * f) @ rot("X", 1.1 * f + .3 * math.sin(7 * f)) @ rot("Y", .9 * f)
            P = P @ R[:3, :3].T + [-.62 * f ** 1.3, -1.15 * f ** 1.2, .30 * f - .62 * f * f]
        return P + [self.x, self.y0 - .0462, self.z]

    def ayarla(self, t, q=-1.0, esinti=0.0):
        """q: koparılmaya başlayalı geçen saniye; esinti: ucu ne kadar uçuşsun (0-1)."""
        self.q, self.esinti = q, esinti
        self.k.ayarla(t)


class DuvarSaati:
    """Ahşap kasalı, sarkaçlı duvar saati; kadranın ortası verilen noktada."""

    def __init__(self, x, z, y0=0.0, r=.125):
        ah, koyu, al = m_tahta("saat_ah", "#8A5228", "#3E1F0E", puruz=.35, yag=.3), malzeme("saat_ic", srgb("#2A150B"), .7), m_altin()
        y = Yapi()
        y.kutu((-.135, -.075, -.50), (.135, 0, .02), ah, .010)
        y.kutu((-.095, -.080, -.46), (.095, -.072, -.15), koyu, .002)
        for a, b in (((-.118, -.105, -.49), (-.092, -.070, -.13)), ((.092, -.105, -.49), (.118, -.070, -.13)), ((-.118, -.105, -.49), (.118, -.070, -.455)), ((-.118, -.105, -.155), (.118, -.070, -.13))):
            y.kutu(a, b, ah, .006)
        for k in ((-.52, -.10), (.02, .0)):
            y.kutu((-.155, -.085, k[0]), (.155, 0, k[0] + .03), ah, .010)
        M = tas(0, 0, 0) @ rot("X", math.pi / 2)
        y.donel([(0, r + .040, r + .040), (.085, r + .036, r + .036), (.105, r + .020, r + .020), (.100, r + .004, r + .004), (.080, r, r)], ah, n=48, M=M, kapak=True)
        halka(y, r + .006, r + .006, .098, .007, al, n=48, m=8, M=M)
        for s in (-1, 0, 1):
            y.kure((.016, .016, .034 if s == 0 else .022), ah, c=(s * .105, -.05, r + .055 - .03 * abs(s)), nu=8, nv=12)
        o = y.nesne("saat", 40)
        o.location = (x, y0, z)
        k = daire_resim("kadran", r, m_resim("kadran", .35, isima=.10, kat=.4))
        k.location = (x, y0 - .086, z)
        kr = malzeme("akrep", srgb("#15161B"), .35)
        self.kol = []
        for boy, en, d in ((r * .56, .0075, .090), (r * .84, .0055, .094)):
            y = Yapi()
            y.kutu((-en, -.0015, -.018), (en, .0015, boy * .72), kr, .001)
            y.ucgen([[-en * 2.0, 0, boy * .70], [en * 2.0, 0, boy * .70], [0, 0, boy]], [[0, 1, 2]], kr)
            y.kure((.011, .004, .011), al, nu=6, nv=12)
            h = y.nesne("kol", 0)
            h.location = (x, y0 - d, z)
            self.kol.append(h)
        y = Yapi()
        y.boru(np.array([[0, 0, 0], [0, 0, -.12], [0, 0, -.235]]), .003, al, n=8)
        y.donel([(-.006, .001, .001), (-.006, .040, .040), (0, .044, .044), (.006, .040, .040), (.008, .001, .001)], al, n=32, M=tas(0, 0, -.250) @ rot("X", math.pi / 2))
        self.s = y.nesne("sarkac", 40)
        self.s.location = (x, y0 - .092, z - .165)

    def ayarla(self, dakika, t):
        """dakika: gece yarısından beri dakika."""
        self.kol[0].rotation_euler.y = TAU * dakika / 720
        self.kol[1].rotation_euler.y = TAU * dakika / 60
        self.s.rotation_euler.y = .17 * math.sin(TAU * t / 1.05)


def calar_saat(renk="#D7263D"):
    """İki çanlı çalar saat; altı orijinde, -Y'ye bakar."""
    y = Yapi()
    g, al, k = malzeme("calar" + renk, srgb(renk), .2, kat=.7), m_celik(), malzeme("calar_ayak", srgb("#2A2C33"), .4)
    M = tas(0, .025, .085) @ rot("X", math.pi / 2)
    y.donel([(-.030, .040, .040), (-.022, .060, .060), (.018, .062, .062), (.030, .058, .058), (.030, .052, .052), (.024, .051, .051)], g, n=36, M=M, kapak=True)
    for s in (-1, 1):
        y.boru(np.array([[.030 * s, 0, .040], [.044 * s, 0, .018], [.052 * s, 0, 0]]), [.008, .007, .010], k, n=9)
        C = tas(.034 * s, 0, .146) @ rot("Y", .50 * s)
        y.donel([(0, .030, .030), (.010, .029, .029), (.022, .021, .021), (.028, .008, .008), (.030, .001, .001)], al, n=24, M=C)
    y.boru(np.array([[0, 0, .145], [0, 0, .160], [0, 0, .172]]), [.004, .004, .010], al, n=9)
    o = y.nesne("calar_saat", 40)
    d = daire_resim("calar_kadran", .052, m_resim("kadran", .35, isima=.15))
    d.parent, d.location = o, (0, -.006, .085)
    for boy, a in ((.028, 3.7), (.040, .0)):
        y = Yapi()
        y.kutu((-.002, -.001, -.004), (.002, .001, boy), k, .0005)
        h = y.nesne("kol", 0)
        h.parent, h.location, h.rotation_euler = o, (0, -.009, .085), (0, a, 0)
    return o


class GazLambasi:
    def __init__(self, yer, guc=9.0, faz=0.0, isikli=True):
        self.guc, self.faz = guc, faz
        y, al = Yapi(), m_altin()
        y.donel([(0, .062, .062), (.010, .064, .064), (.022, .030, .030), (.050, .018, .018), (.070, .040, .040), (.105, .052, .052), (.135, .042, .042), (.150, .022, .022), (.168, .026, .026), (.172, .001, .001)], al, n=32)
        o = y.nesne("gaz_lambasi", 50)
        o.location = yer
        y = Yapi()
        y.donel([(.168, .024, .024), (.205, .040, .040), (.240, .036, .036), (.285, .022, .022), (.360, .020, .020)], m_huzme("lamba_cam", "#FFE2B0", .30, .0), n=32)
        _yalniz_kamera(y.nesne("sise", 60)).location = yer
        y = Yapi()
        y.donel([(0, .001, .001), (.006, .010, .010), (.018, .012, .012), (.034, .007, .007), (.052, .0005, .0005)], m_isik("alev", "#FFB84A", 16), n=14)
        self.al = _yalniz_kamera(y.nesne("alev", 80))
        self.al.location = (yer[0], yer[1], yer[2] + .176)
        self.l = lamba((yer[0], yer[1] - .02, yer[2] + .24), guc, "#FFB268", .05)
        if not isikli:
            self.al.scale = (1e-4,) * 3
            self.l.data.energy = 0

    def ayarla(self, t, k=1.0):
        d = .06 * math.sin(t * 9.3 + self.faz) + .04 * math.sin(t * 15.1 + 2 * self.faz)
        self.al.scale = tuple(max(1e-4, k) * q for q in (1 - d, 1 - d, 1 + 1.5 * d))
        self.l.data.energy = self.guc * k * (1 + d)


class Yatak:
    """Pirinç karyola: başlık y=-.08'de, ayak ucu kameraya doğru. Döşek üstü z=.52."""

    def __init__(self, x=0.0, en=1.12):
        y, al = Yapi(), m_altin()
        e = en / 2 + .03
        for yy, h, hh in ((-.08, 1.16, 1.06), (-2.12, .84, .76)):
            for s in (-1, 1):
                y.boru(np.array([[s * e, yy, 0], [s * e, yy, h / 2], [s * e, yy, h]]), .022, al, n=14)
                y.kure(.036, al, c=(s * e, yy, h + .025), nu=9, nv=16)
            for q in (hh, hh - .42):
                y.boru(np.array([[-e, yy, q], [0, yy, q + (.10 if q == hh else 0)], [e, yy, q]]) if q != hh else _ara([(-e, yy, q), (-e * .5, yy, q + .075), (0, yy, q + .10), (e * .5, yy, q + .075), (e, yy, q)], 5), .015, al, n=12)
            for k in np.linspace(-.8, .8, 7):
                ust = hh + .10 * (1 - k * k)
                y.boru(np.array([[k * e, yy, hh - .42], [k * e, yy, hh - .2], [k * e, yy, ust]]), .009, al, n=10)
        beyaz = kumas("#EFEAE0", .9)
        y.kutu((-en / 2, -2.08, .28), (en / 2, -.12, .52), beyaz, .05)
        y.kutu((-en / 2 - .01, -2.09, .16), (en / 2 + .01, -.11, .30), m_tahta("karyola", "#6B4426", "#2F1A0C"), .01)
        o = y.nesne("yatak", 40)
        o.location.x = x
        y = Yapi()
        u, v = np.meshgrid(np.linspace(-1, 1, 25), np.linspace(-1, 1, 17), indexing="ij")
        kb = (np.clip(1 - np.abs(u) ** 5, 0, 1) * np.clip(1 - np.abs(v) ** 4, 0, 1)) ** .42
        for s in (1, -1):
            y.izgara(np.stack([u * .40 * (1 - .05 * v * v), v * .19 * (1 - .06 * u * u), s * .105 * kb], -1), beyaz, M=tas(0, -.27, .72) @ rot("X", .80))
        o = y.nesne("yastik", 0)
        o.data.shade_smooth()
        o.location.x = x
        self.x, self.en, self.otur = x, en, 0.0
        self.yor = Kumas("yorgan", self._fn, 40, 46, m_resim("yorgan", .38, kat=.25))

    def _fn(self, u, v, t):
        """u: soldan sağa, v: ayak ucundan başa. otur: 0 yatıyor, 1 oturuyor."""
        k = self.otur
        bas = -.62 - .22 * k
        y = -2.14 + (bas + 2.14) * v
        X = (u - .5) * (self.en + .46)
        govde = np.exp(-(X / .23) ** 2) * (.17 + .05 * np.exp(-((y + 1.75) / .16) ** 2) - .03 * k * v) * np.clip((y + 2.12) / .2, 0, 1)
        z = .555 + govde + .012 * np.sin(X * 13 + 3 * y) * np.cos(y * 11) + (.07 * k * np.clip((v - .86) / .14, 0, 1))
        yan = np.clip(np.abs(X) - self.en / 2 - .015, 0, None)
        z = z - np.where(yan > 0, yan * 1.55, 0)
        X = np.sign(X) * (np.minimum(np.abs(X), self.en / 2 + .015) + np.where(yan > 0, .03 + .10 * yan, 0))
        z = np.where(v < .06, z - (.06 - v) * 4.0, z)
        return np.stack([X + self.x, y, z], -1)

    def ayarla(self, t, otur=0.0):
        self.otur = otur
        self.yor.ayarla(t)


def komodin(x, y0=-.30, h=.58):
    y, ah = Yapi(), m_tahta("komodin", "#8A5A30", "#3E2110", puruz=.35, yag=.25)
    y.kutu((-.22, -.20, h - .03), (.22, .18, h), ah, .008)
    y.kutu((-.20, -.18, .10), (.20, .17, h - .03), ah, .006)
    y.kutu((-.17, -.195, h - .20), (.17, -.178, h - .055), ah, .006)
    y.kure(.014, m_altin(), c=(0, -.205, h - .125), nu=8, nv=12)
    for sx in (-.18, .18):
        for sy in (-.16, .15):
            y.boru(np.array([[sx, sy, .12], [sx, sy, .06], [sx, sy, 0]]), [.022, .018, .013], ah, n=8)
    o = y.nesne("komodin", 30)
    o.location = (x, y0, 0)
    return o


def perde(x0, x1, z0, z1, renk="#A8322F", y0=-.07, tohum=0):
    """Büzgülü perde kanadı."""
    n = 60
    q = np.linspace(0, 1, n)
    y = Yapi()
    zz = np.linspace(z1, z0, 12)
    P = np.array([[[x0 + (x1 - x0) * (a if True else a), y0 - .030 * math.sin(a * 34 + tohum) * (1 + .4 * i / 11) - .012 * math.sin(a * 11 + i * .3), z] for a in q] for i, z in enumerate(zz)])
    y.izgara(P, kumas(renk, .8))
    o = y.nesne("perde", 0)
    o.data.shade_smooth()
    return o


def ev_odasi(sabah=False, pencere_x=-.86, cam=None):
    """Duvar kâğıtlı oda: arka duvar, lambri, döşeme, kilim, karlı pencere ve perdeler."""
    dk = m_resim("duvar_yesil", .9)
    duzlem("duvar", (-2.6, 2.6), 0, (.9, 3.3), dk, uv=(5.2 / .62, 2.4 / .62))
    y, ah = Yapi(), m_tahta("lambri", "#7A4E2B", "#371D0D", puruz=.4, yag=.15)
    for i in range(18):
        y.kutu((-2.6 + i * .29, -.020, .10), (-2.6 + i * .29 + .284, 0, .86), ah, .006)
    y.kutu((-2.6, -.045, .86), (2.6, 0, .915), ah, .010)
    y.kutu((-2.6, -.035, 0), (2.6, 0, .12), ah, .008)
    y.nesne("lambri", 30)
    duzlem("zemin", (-2.6, 2.6), (-5, 0), 0, m_tahta("ev_zemin", "#8C5C34", "#472510", serit=0, puruz=.45, yag=.15))
    duzlem("hali", (-1.15, 1.15), (-3.9, -.45), .006, m_resim("hali", .95))
    renk, guc = cam or (("#FFE9BE", 3.2) if sabah else ("#35589C", 1.1))
    nesne("pencere", cam_pencere(.78, 1.22, guc, renk, True), (pencere_x, -.005, 1.28), -math.pi / 2)
    y = Yapi()
    y.boru(np.array([[pencere_x - .66, -.09, 2.62], [pencere_x, -.09, 2.62], [pencere_x + .66, -.09, 2.62]]), .014, m_altin(), n=10)
    for s in (-1, 1):
        y.kure(.028, m_altin(), c=(pencere_x + .67 * s, -.09, 2.62), nu=8, nv=12)
    y.nesne("korniş", 40)
    perde(pencere_x - .62, pencere_x - .33, .94, 2.61, tohum=1)
    perde(pencere_x + .33, pencere_x + .62, .94, 2.61, tohum=4)
