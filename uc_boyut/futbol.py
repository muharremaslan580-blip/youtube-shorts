"""Futbol sahnelerinin parçaları: Jules Rimet kupası (temsilî), oyuncular, tribün, çim, 32 parçalı siyah beyaz top, eski deri top."""
import math

import bpy
import numpy as np

from canli import Govde
from cekimler import nesne
from ev import yuzlu
from kutuphane import kumas
from ortak import m_plastik, m_resim, resimli
from varlik import halka
from yapi import TAU, Yapi, ekle, m_altin, malzeme, rot, srgb, tas


def m_kupa_altin():
    return malzeme("kupa_altin", srgb("#F7B52E"), .24, metal=.72, isima=.17)       # tam metal olursa yeşil/mavi çevreyi yansıtıp yeşile kaçıyor


def rimet_mesh(adim=.0075):
    """Kanatlı zafer tanrıçasının taşıdığı çanak; boyu 1, tabanı z=0, -Y'ye bakar."""
    al, g = m_kupa_altin(), Govde(adim)
    X = "#F0AE3A"
    g.kapsul((0, 0, .225), (0, 0, .47), .050, .036, X, .02)
    for i in range(11):                                            # eteğin kıvrımları
        a = TAU * i / 11 + .2
        g.kapsul((.056 * math.cos(a), .050 * math.sin(a), .205), (.026 * math.cos(a), .024 * math.sin(a), .455), .0145, .008, X, .010)
    g.kapsul((0, 0, .46), (0, -.004, .575), .036, .044, X, .02)
    for s in (1, -1):
        g.elips((.022 * s, -.036, .560), (.021, .017, .020), X, k=.015)
        g.elips((.046 * s, 0, .590), (.028, .026, .024), X, k=.02)
        g.yol([(.060 * s, 0, .592), (.108 * s, -.012, .668), (.084 * s, -.012, .768)], (.0165, .0135, .0105), X, .012)
        for j, (tx, tz, b) in enumerate(((.094, .800, .021), (.142, .785, .022), (.176, .735, .022), (.186, .668, .020), (.170, .605, .017))):       # kanat tüyleri
            P = np.array([[.040, .034, .575 - .008 * j], [.6 * tx, .052, .575 + .52 * (tz - .575)], [tx, .046, tz]]) * [s, 1, 1]
            g.yol(P, (.017, b, .006), X, .007)
    g.kapsul((0, 0, .60), (0, -.006, .640), .0165, .0155, X, .012)
    g.elips((0, -.012, .668), (.028, .032, .036), X, k=.010)
    g.elips((0, .012, .690), (.030, .028, .024), X, k=.010)
    y = Yapi()
    V, F, _ = g.ag()
    y.V.append(V)
    y.F4.append(F + y.n)
    y.U4.append(np.zeros((len(F), 4, 2)))
    y.M4.append(np.full(len(F), y.slot(al)))
    y.n += len(V)
    c = [(.758, .022), (.772, .066), (.800, .106), (.858, .136), (.935, .156), (.952, .172), (.966, .172), (.968, .158), (.950, .146), (.860, .122), (.800, .086), (.790, .002)]
    y.donel([(z, r, r) for z, r in c], al, n=10, M=rot("Z", math.pi / 10))
    for z in (.838, .905):
        halka(y, *([.130 if z < .87 else .1505] * 2), z, .0035, al, n=10, m=6, M=rot("Z", math.pi / 10))
    mavi = malzeme("lapis", srgb("#17379A"), .16, kat=1.0, leke=.45, leke_olcek=14)
    K = rot("Z", math.pi / 8)
    y.donel([(0, .142, .142), (.026, .142, .142), (.032, .128, .128)], al, n=8, M=K, kapak=True)
    y.donel([(.030, .126, .126), (.168, .106, .106)], mavi, n=8, M=K)
    y.donel([(.166, .112, .112), (.176, .120, .120), (.196, .116, .116), (.206, .080, .080), (.214, .060, .060)], al, n=8, M=K, kapak=True)
    for i in range(4):
        y.kutu((-.034, -.1165, .055), (.034, -.098, .140), al, .006, M=rot("Z", i * math.pi / 2) @ tas(0, 0, 0) @ rot("X", -.12) @ tas(0, .008, 0))
    return y.mesh("rimet", 32)


_RM = {}


def rimet(boy=.36, yer=(0, 0, 0)):
    """Kupa nesnesi; tabanı yer'de, boyu boy."""
    if "m" not in _RM:
        _RM["m"] = rimet_mesh()
    o = ekle(bpy.data.objects.new("rimet", _RM["m"]))
    o.scale, o.location = (boy,) * 3, yer
    return o


def forma(renk="#C81E2A", yaka="#FFFFFF"):
    return dict(giysi=kumas(renk, .75), yaka=kumas(yaka, .75))


def tribun(uzak=16.0, en=34.0, boy=17.0, z0=1.4, isima=.55):
    o = resimli("tribun", en, boy, m_resim("tribun", 1, isima=isima))
    o.location, o.rotation_euler = (0, uzak, z0 + boy / 2 * math.cos(.30)), (-.30, 0, 0)
    y = Yapi()
    y.kutu((-en / 2, uzak - boy * .15 - .9, 0), (en / 2, uzak - boy * .15 - .5, z0 + .25), malzeme("duvar_tribun", srgb("#E9E6DD"), .7), .02)
    y.nesne("tribun_duvar", 0)
    return o


def cim(x=(-20, 20), y=(-8, 16), serit=1.6):
    """Şeritli saha çimi."""
    a, b = malzeme("cim_a", srgb("#2E8B3A"), .95, leke=.35, leke_olcek=9, kabart=(60, .8)), malzeme("cim_b", srgb("#3FA64B"), .95, leke=.35, leke_olcek=9, kabart=(60, .8))
    p, i = Yapi(), 0
    u = y[0]
    while u < y[1]:
        p.izgara(np.array([[[x[0], u, 0], [x[0], u + serit, 0]], [[x[1], u, 0], [x[1], u + serit, 0]]], float), (a, b)[i % 2])
        u, i = u + serit, i + 1
    return p.nesne("cim", 0)


class Oyuncu:
    """Sevinen futbolcu: poz(t) → yuzlu ayarları; ayaklar kadraj dışında kalır."""

    def __init__(self, yer, don=0.0, olcek=1.0, poz=None, **kw):
        self.poz, self.kw = poz, {**dict(etek=False, gul=1.0, agiz=.7), **kw}
        self.m, _ = yuzlu(**{**self.kw, **poz(0)})
        self.o = nesne("oyuncu", self.m, yer, don - math.pi / 2, olcek=olcek)
        self.z = yer[2]
        y = Yapi()
        so = kumas("#F4F2EC", .8)
        y.donel([(.975, .170, .210), (.93, .183, .216), (.84, .184, .216), (.76, .166, .204), (.70, .120, .160)], so, n=36)
        for s in (1, -1):
            y.boru(np.array([[0, .092 * s, .90], [.004, .104 * s, .74], [.006, .110 * s, .58]]), [.130, .140, .144], so, n=22)
            y.boru(np.array([[0, .10 * s, .72], [.01, .105 * s, .45], [0, .105 * s, .10]]), [.088, .070, .055], malzeme("ten_bacak", srgb("#E0A57C"), .55), n=16)
        nesne("sort", y.mesh("sort", 50), (0, 0, 0)).parent = self.o

    def ayarla(self, t, zip_=0.0):
        V, uc = yuzlu(yalniz_v=True, **{**self.kw, **self.poz(t)})
        self.m.vertices.foreach_set("co", V.ravel())
        self.m.update()
        self.o.location.z = self.z + zip_
        return uc


# ---------------------------------------------------------------- toplar
def _yirmiyuzlu():
    """Kesik yirmiyüzlünün 12 beşgeni ve 20 altıgeni: birim kürede, merkez çevresinde sıralı köşeler."""
    f = (1 + 5 ** .5) / 2
    I = np.array([p for a in (1, -1) for b in (f, -f) for p in ((0, a, b), (a, b, 0), (b, 0, a))], float)
    I /= np.linalg.norm(I[0])
    D = np.linalg.norm(I[:, None] - I[None], axis=-1)
    kom = (D > 1e-6) & (D < D[D > 1e-6].min() * 1.01)

    def sirala(K):
        K = np.array(K) / np.linalg.norm(K, axis=1, keepdims=True)
        c = K.mean(0) / np.linalg.norm(K.mean(0))
        u = K[0] - c * (K[0] @ c)
        u /= np.linalg.norm(u)
        return K[np.argsort(np.arctan2(K @ np.cross(c, u), K @ u))]
    T = lambda i, j: (2 * I[i] + I[j]) / 3
    bes = [sirala([T(i, j) for j in range(12) if kom[i, j]]) for i in range(12)]
    alti = [sirala([T(i, j), T(j, i), T(j, k), T(k, j), T(k, i), T(i, k)]) for i in range(12) for j in range(i + 1, 12) for k in range(j + 1, 12) if kom[i, j] and kom[j, k] and kom[i, k]]
    return bes, alti


def _parca(y, K, R, mat, m=9, oluk=.050, kalin=0.0, kay=None):
    """Topun bir parçası: hafif kabarık, kenarı oluğa inen küresel çokgen. kalin>0: altı da var (tek başına uçabilir)."""
    n = len(K)
    c = K.mean(0) / np.linalg.norm(K.mean(0))
    B = np.concatenate([K[i] * (1 - q)[:, None] + K[(i + 1) % n] * q[:, None] for i in range(n) for q in (np.arange(m) / m,)])
    s = np.array([.001, .28, .52, .70, .82, .89, .94, .975, 1.0])
    P = c * (1 - s[:, None, None]) + B[None] * s[:, None, None]
    P /= np.linalg.norm(P, axis=-1, keepdims=True)
    w = np.clip((s - .84) / .16, 0, 1)
    P = P * (R * (1 + .012 * (1 - s ** 2) - oluk * w * w * (3 - 2 * w)))[:, None, None]
    if kalin:
        a = np.array([1.0, .6, .001])
        A = c * (1 - a[:, None, None]) + B[None] * a[:, None, None]
        P = np.concatenate([P, A / np.linalg.norm(A, axis=-1, keepdims=True) * R * (1 - kalin)])
    y.izgara(P - (0 if kay is None else kay), mat, kv=True)
    return c


def _top_renk(siyah):
    return m_plastik("top_siyah", "#17181D", .34) if siyah else m_plastik("top_beyaz", "#F8F8F4", .36, isima=.04)


def telstar_mesh(adim=9):
    """1970 modeli 32 parçalı top; yarıçapı 1, bir beşgeni kameraya (-Y) yakın."""
    y = Yapi()
    for K, s in [(k, True) for k in _yirmiyuzlu()[0]] + [(k, False) for k in _yirmiyuzlu()[1]]:
        _parca(y, K, 1.0, _top_renk(s), adim)
    return y.mesh("telstar", 60)


_TOP = {}


def telstar(R=.11, yer=(0, 0, 0)):
    if "t" not in _TOP:
        _TOP["t"] = telstar_mesh()
    return nesne("telstar", _TOP["t"], yer, olcek=R)


class Top32:
    """Parçaları ayrı ayrı uçabilen siyah beyaz top (yarıçap R, ortası .kok). ayarla(fn): fn(sıra, siyah mı, yön) → (merkezden ek uzaklık, dönme, ölçek)."""

    def __init__(self, R=.5):
        self.kok, self.R, self.p = ekle(bpy.data.objects.new("top32", None)), R, []
        bes, alti = _yirmiyuzlu()
        for i, (K, s) in enumerate([(k, True) for k in bes] + [(k, False) for k in alti]):
            y = Yapi()
            c = K.mean(0) / np.linalg.norm(K.mean(0))
            _parca(y, K, R, _top_renk(s), kalin=.10, kay=c * R)
            o = y.nesne("parca", 60)
            o.parent = self.kok
            self.p.append((o, i if s else i - 12, s, c))

    def ayarla(self, fn):
        from mathutils import Quaternion
        for o, i, s, c in self.p:
            u, a, k = fn(i, s, c)
            e = np.cross(c, [.3, .5, .8])
            o.location, o.scale = c * (self.R + u), (max(1e-4, k),) * 3
            o.rotation_mode, o.rotation_quaternion = "QUATERNION", Quaternion(tuple(e / np.linalg.norm(e)), a)


def deri_top_mesh():
    """Eski 18 parçalı kahverengi deri top (yarıçap 1), bağcıklı."""
    from yapi import m_deri
    y, a, b = Yapi(), m_deri("top_deri", "#9C5A2B"), m_deri("top_deri2", "#8A4C22")
    kn = lambda p, q, n: p + (q - p) * np.r_[0, .008, .020, .04, .07, np.linspace(.11, .89, n), .93, .96, .98, .992, 1]
    for ax in range(3):
        for s in (1, -1):
            for k in range(3):
                v0, v1 = -1 + 2 * k / 3, -1 + 2 * (k + 1) / 3
                U, W = np.meshgrid(kn(-1, 1, 22), kn(v0, v1, 9), indexing="ij")
                p = np.zeros(U.shape + (3,))
                p[..., ax], p[..., (ax + 1) % 3], p[..., (ax + 2) % 3] = s, np.tan(U * math.pi / 4), np.tan(W * math.pi / 4)
                p /= np.linalg.norm(p, axis=-1, keepdims=True)
                w = np.clip(1 - np.minimum(1 - np.abs(U), np.minimum(W - v0, v1 - W)) / .075, 0, 1)
                y.izgara(p * (1 - .050 * w * w * (3 - 2 * w))[..., None], (a, b)[(k + ax) % 2])
    ip = malzeme("bagcik", srgb("#EFE3C8"), .8)
    for i in range(6):                                             # ön yüzde (-Y) bağcıklar
        x = -.30 + .12 * i
        q = np.linspace(-1, 1, 7)
        P = np.stack([x + 0 * q, 0 * q - 1, .115 * q], -1)
        P = P / np.linalg.norm(P, axis=1, keepdims=True) * (1.0 + .030 * (1 - q ** 2))[:, None]
        y.boru(P, .020, ip, n=8)
    return y.mesh("deri_top", 60)


def deri_top(R=.11, yer=(0, 0, 0)):
    if "d" not in _TOP:
        _TOP["d"] = deri_top_mesh()
    return nesne("deri_top", _TOP["d"], yer, olcek=R)


# ---------------------------------------------------------------- koşan oyuncu
def kosan_bacaklar(faz, sort="#F4F2EC", corap="#F4F2EC", kr="#17181C", ten="#E0A57C"):
    """Koşu döngüsünün faz (0-1) anındaki şort ve bacaklar; Kisi(etek=False) ile aynı eksende."""
    y, so, co, te = Yapi(), kumas(sort, .8), kumas(corap, .8), malzeme("ten_bacak" + ten, srgb(ten), .55)
    y.donel([(.99, .166, .206), (.93, .172, .208), (.86, .168, .206), (.80, .140, .180)], so, n=30)
    for s in (1, -1):
        f = TAU * faz + (0 if s > 0 else math.pi)
        a, b = .18 + .78 * math.sin(f), .25 + 1.30 * max(0, math.cos(f)) ** 1.2
        H = np.array([0, .098 * s, .90])
        D = H + .43 * np.array([math.sin(a), .02 * s, -math.cos(a)])
        A = D + .42 * np.array([math.sin(a - b), 0, -math.cos(a - b)])
        y.boru(np.array([H + [0, 0, .04], H * .7 + D * .3, H * .42 + D * .58]), [.118, .128, .132], so, n=20)
        y.boru(np.array([H * .55 + D * .45, H * .2 + D * .8, D, D * .7 + A * .3]), [.088, .076, .064, .064], te, n=16)
        y.boru(np.array([D * .75 + A * .25, D * .5 + A * .5, A]), [.070, .070, .052], co, n=16)
        q = a - b * .75
        y.kure((.125, .056, .052), malzeme("krampon" + kr, srgb(kr), .35, kat=.5), c=(.050, 0, -.012), nu=9, nv=16, M=tas(*A) @ rot("Y", -q))
    return y.mesh("bacaklar", 60)


class Kosucu:
    """Koşan futbolcu (+X'e bakar, don ile döner). hiz: saniyedeki döngü."""
    N = 16

    def __init__(self, yer, don=0.0, olcek=1.0, hiz=2.0, faz=0.0, forma_=None, poz=None, sort="#F4F2EC", corap="#F4F2EC", **kw):
        self.hiz, self.faz, self.poz, self.yer, self.olcek = hiz, faz, poz or (lambda t: {}), yer, olcek
        self.kw = {**dict(etek=False, gul=.6, agiz=.25, egim=.16), **(forma_ or forma()), **kw}
        self.m, _ = yuzlu(**{**self.kw, "eller": self._el(faz), **self.poz(0)})
        self.o = nesne("kosucu", self.m, yer, don, olcek=olcek)
        self.b = [kosan_bacaklar(i / self.N, sort, corap) for i in range(self.N)]
        self.bo = nesne("bacak", self.b[0])
        self.bo.parent = self.o

    @staticmethod
    def _el(p):
        s = math.sin(TAU * p)
        return ((.20 - .24 * s, .27, 1.14 + .10 * abs(s)), (.20 + .24 * s, -.27, 1.14 + .10 * abs(s)))

    def ayarla(self, t):
        p = (self.faz + self.hiz * t) % 1
        V, _ = yuzlu(yalniz_v=True, **{**self.kw, "eller": self._el(p), **self.poz(t)})
        self.m.vertices.foreach_set("co", V.ravel())
        self.m.update()
        self.bo.data = self.b[int(p * self.N) % self.N]
        self.o.location.z = self.yer[2] + .045 * self.olcek * abs(math.cos(TAU * p))
