"""Her konuda işe yarayan 3D parçalar: kabartma yazı, düz şekilden kabartma, tebeşir yüzeyi, resimli yüzey, uçuşan küçük parçalar, zıplayarak gelme.

Yazı ve şekiller -Y'ye (kameraya) bakar, ortaları orijindedir.
"""
import math
import os

import bpy
import numpy as np

from cizim import KLASOR, tip_yolu
from kutuphane import _yalniz_kamera, m_huzme, yumusat
from yapi import TAU, Yapi, ekle, malzeme, rot, srgb, tas, _dugum, _gurultu, _karisim, _mat


# ---------------------------------------------------------------- zamanlama
def zipla(t, sure=.42, tas=1.9):
    """0'dan 1'e taşarak gelen büyüklük (pat diye belirir, hafif yaylanır)."""
    p = float(np.clip(t / sure, 0, 1))
    return max(1e-4, 1 + (tas + 1) * (p - 1) ** 3 + tas * (p - 1) ** 2)


def gecis(t, a, b):
    """a anında 0, b anında 1 olan yumuşak geçiş."""
    return float(yumusat((t - a) / max(1e-6, b - a)))


def dusus(t, an, h, g=9.8, sek=.30):
    """an saniyesinde yere değen, bir kez sekip duran cismin yüksekliği."""
    d = t - an
    if d <= 0:
        return min(h, .5 * g * d * d * 1.6)
    v = sek * math.sqrt(2 * g * .25)
    return max(0.0, v * d - .5 * g * 1.6 * d * d)


# ---------------------------------------------------------------- malzemeler
def m_plastik(ad, renk, puruz=.28, isima=0.0):
    """Parlak oyuncak yüzeyi: canlı renkler için."""
    return malzeme("p_" + ad, srgb(renk), puruz, kat=.5, isima=isima)


def m_altin_isik(ad="altin_isik", renk="#FFB422", guc=.48):
    """Kendinden de hafif ışıyan altın."""
    return malzeme(f"{ad}_{renk}_{guc}", srgb(renk), .20, metal=.80, kat=.6, isima=guc)


def _png(ad, veri=False):
    im = bpy.data.images.get(ad + ".png") or bpy.data.images.load(os.path.join(KLASOR, ad + ".png"))
    if veri:
        im.colorspace_settings.name = "Non-Color"
    return im


def m_resim(ad, puruz=.75, isima=0.0, kat=0.0, arka=None):
    """cache/cizim/<ad>.png basılı yüzey. arka: öteki yüzünün düz rengi (kâğıt)."""
    def kur(nt, b, tc):
        t = _dugum(nt, "ShaderNodeTexImage", image=_png(ad))
        nt.links.new(tc.outputs["UV"], t.inputs[0])
        renk = t.outputs[0]
        if arka:
            renk = _karisim(nt, _dugum(nt, "ShaderNodeNewGeometry").outputs["Backfacing"], renk, srgb(arka))
        nt.links.new(renk, b.inputs["Base Color"])
        if isima:
            nt.links.new(renk, b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = isima
    return malzeme(f"resim_{ad}_{isima}_{arka}", puruz=puruz, kat=kat, kur=kur)


def m_tebesir(ad, zemin="#1D3B31", tebesir="#F3F1E6", renkli="#FFD75A", parla=0.0, puruz=.85, zemin_resim=None):
    """Tebeşirle yazılmış tahta (zemin_resim: tahta yerine kâğıt resmi). Dönen: (malzeme, ILERLE düğümü çıkışı): 0 → boş tahta, 1 → hepsi yazılmış."""
    def kur(nt, b, tc):
        t = _dugum(nt, "ShaderNodeTexImage", image=_png(ad, True))
        nt.links.new(tc.outputs["UV"], t.inputs[0])
        r = _dugum(nt, "ShaderNodeSeparateColor")
        nt.links.new(t.outputs[0], r.inputs[0])
        il = _dugum(nt, "ShaderNodeValue", name="ILERLE")
        il.outputs[0].default_value = 1.0
        ac = _mat(nt, "SUBTRACT", 1.0, _mat(nt, "MULTIPLY", _mat(nt, "SUBTRACT", r.outputs[1], il.outputs[0]), 60.0), clamp=True)
        m = _mat(nt, "MULTIPLY", r.outputs[0], ac)
        sari = _mat(nt, "GREATER_THAN", r.outputs[2], .55)
        tb = _karisim(nt, sari, srgb(tebesir), srgb(renkli))
        ton = _mat(nt, "ADD", .62, _mat(nt, "MULTIPLY", r.outputs[2], 1.5))
        z = _dugum(nt, "ShaderNodeCombineColor")
        for i in range(3):
            nt.links.new(_mat(nt, "MINIMUM", ton, 1.45), z.inputs[i])
        zem = _karisim(nt, 1.0, srgb(zemin), z.outputs[0], "MULTIPLY")
        zem = _karisim(nt, sari, zem, srgb(zemin))
        if zemin_resim:
            k = _dugum(nt, "ShaderNodeTexImage", image=_png(zemin_resim))
            nt.links.new(tc.outputs["UV"], k.inputs[0])
            zem = k.outputs[0]
        nt.links.new(_karisim(nt, m, zem, tb), b.inputs["Base Color"])
        if parla:
            nt.links.new(tb, b.inputs["Emission Color"])
            nt.links.new(_mat(nt, "MULTIPLY", m, parla), b.inputs["Emission Strength"])
    m = malzeme("tebesir_" + ad, puruz=puruz, kur=kur)
    return m, m.node_tree.nodes["ILERLE"].outputs[0]


# ---------------------------------------------------------------- kabartma yazı ve şekiller
_TIP = {}


def _font(ad):
    f = _TIP.get(ad)
    try:
        f and f.name
    except ReferenceError:
        f = None
    if f is None:
        f = _TIP[ad] = bpy.data.fonts.load(tip_yolu(ad))
    return f


def _egri(ad, c, mat, kenar, kalin, pah):
    c.extrude, c.bevel_depth, c.bevel_resolution, c.offset = max(1e-5, kalin / 2 - pah), pah, 2, -pah      # pah dışa taşıp harf içlerini kapatmasın
    for m in (mat, kenar or mat):
        c.materials.append(m)
    o = ekle(bpy.data.objects.new(ad, c))
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    N = np.zeros(len(me.polygons) * 3, np.float32)         # yan yüzleri ayırmak için, döndürmeden önce
    me.polygons.foreach_get("normal", N)
    n = len(me.vertices)                                   # XY düzleminden dik duruma: (x, y, z) → (x, -z, y)
    V = np.zeros(n * 3, np.float32)
    me.vertices.foreach_get("co", V)
    V = V.reshape(-1, 3)
    V = np.stack([V[:, 0], -V[:, 2], V[:, 1]], -1)
    me.vertices.foreach_set("co", V.ravel())
    if kenar:                                              # yan yüzler ayrı renk
        me.polygons.foreach_set("material_index", (np.abs(N.reshape(-1, 3)[:, 2]) < .5).astype(np.int32))
    me.update()
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(40))
    return ekle(bpy.data.objects.new(ad, me)), V


def yazi3(metin, boy, mat, kalin=.02, pah=.003, tip="anton", kenar=None, ara=1.0, en=None):
    """Kabartma yazı. boy: büyük harf boyu; en: sığacağı en çok genişlik. Dönen nesnenin ortası orijinde."""
    c = bpy.data.curves.new("yazi", "FONT")
    c.body, c.font, c.size, c.align_x, c.space_character, c.resolution_u = metin, _font(tip), 1.0, "CENTER", ara, 5
    k = boy / {"anton": .73, "ince": .70, "kitap": .708, "el": .62}.get(tip, .7)
    c.size = k
    o, V = _egri("yazi3", c, mat, kenar, kalin, pah)
    a, b = V.min(0), V.max(0)
    s = min(1.0, en / (b[0] - a[0])) if en else 1.0
    V = (V - [(a[0] + b[0]) / 2, 0, (a[2] + b[2]) / 2]) * [s, 1, s]
    o.data.vertices.foreach_set("co", V.astype(np.float32).ravel())
    o.data.update()
    return o


def yuvarlak(P, r, n=6):
    """Çokgenin köşelerini yuvarlatır."""
    P, out = np.asarray(P, float), []
    for i in range(len(P)):
        a, b, c = P[i - 1], P[i], P[(i + 1) % len(P)]
        u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
        ac = math.acos(np.clip(u @ v, -1, 1)) / 2
        d = min(r / math.tan(ac), .45 * np.linalg.norm(a - b), .45 * np.linalg.norm(c - b))
        for t in np.linspace(0, 1, n):
            out.append((1 - t) ** 2 * (b + u * d) + 2 * t * (1 - t) * b + t * t * (b + v * d))
    return np.array(out)


def sekil3(halkalar, mat, kalin=.04, pah=.006, kenar=None):
    """Düz çokgenlerden kabartma (ikinci ve sonraki halkalar delik)."""
    c = bpy.data.curves.new("sekil", "CURVE")
    c.dimensions, c.fill_mode = "2D", "BOTH"
    for P in halkalar:
        s = c.splines.new("POLY")
        s.points.add(len(P) - 1)
        s.points.foreach_set("co", np.c_[P, np.zeros(len(P)), np.ones(len(P))].astype(np.float32).ravel())
        s.use_cyclic_u = True
    return _egri("sekil3", c, mat, kenar, kalin, pah)[0]


def ucgen_halka(b, k, r=.03):
    """Eşkenar üçgen çerçeve: b kenar, k çubuk kalınlığı; ağırlık merkezi orijinde."""
    R = b / math.sqrt(3)
    d = lambda q: yuvarlak([(q * math.cos(a), q * math.sin(a)) for a in np.radians((90, 210, 330))], r)
    return [d(R), d(R - 2 * k)[::-1]]


def cember_nokta(r, n=72, a0=0, a1=360):
    a = np.radians(np.linspace(a0, a1, n, endpoint=a1 - a0 < 360))
    return np.stack([r * np.cos(a), r * np.sin(a)], -1)


def yay_halka(r, k, a0, a1, n=40):
    """Kalın yay (iki ucu düz)."""
    return np.vstack([cember_nokta(r + k / 2, n, a0, a1), cember_nokta(r - k / 2, n, a0, a1)[::-1]])


def cubuk(p, q, k):
    p, q = np.asarray(p, float), np.asarray(q, float)
    u = (q - p) / np.linalg.norm(q - p)
    v = np.array([-u[1], u[0]]) * k / 2
    return yuvarlak([p - v, q - v, q + v, p + v], k * .3, 4)


def arti_sekli(b, k):
    a, h = b / 2, k / 2
    return yuvarlak([(-h, -a), (h, -a), (h, -h), (a, -h), (a, h), (h, h), (h, a), (-h, a), (-h, h), (-a, h), (-a, -h), (-h, -h)], k * .16, 4)


def yildiz_sekli(R, r=None, n=5, yu=.02):
    r = r or R * .42
    return yuvarlak([((R if i % 2 == 0 else r) * math.sin(math.pi * i / n), (R if i % 2 == 0 else r) * math.cos(math.pi * i / n)) for i in range(2 * n)][::-1], yu, 4)


# ---------------------------------------------------------------- uçuşan küçük parçalar
class Ucusan:
    """Bir noktadan yükselen ya da odada süzülen küçük parçalar. meshler: sırayla kullanılacak mesh'ler."""

    def __init__(self, meshler, n, merkez, kutu=(.4, .2, .9), boy=(.7, 1.4), hiz=.3, tohum=3, don=1.0, golgesiz=True, yon=1):
        r = np.random.default_rng(tohum)
        self.m, self.k, self.hiz, self.don, self.yon, self.a = np.asarray(merkez, float), kutu, hiz, don, yon, []
        for i in range(n):
            o = ekle(bpy.data.objects.new("ucusan", meshler[i % len(meshler)]))
            if golgesiz:
                _yalniz_kamera(o)
            self.a.append((o, r.uniform(-1, 1), r.uniform(-1, 1), (i + r.random()) / n, r.random() * TAU, r.uniform(*boy), r.uniform(-1, 1, 3)))

    def ayarla(self, t, guc=1.0):
        for o, x, y, f, a, b, w in self.a:
            p = (f + self.hiz * t * (.8 + .3 * math.sin(a))) % 1
            s = float(yumusat(p / .15) * (1 - yumusat((p - .75) / .25)))
            z = p if self.yon > 0 else 1 - p
            o.location = self.m + [self.k[0] * x + .05 * math.sin(a + 5 * p), self.k[1] * y + .05 * math.cos(a + 4 * p), self.k[2] * z]
            o.rotation_euler = tuple(self.don * (a * w + w * 2.4 * t))
            o.scale = (max(1e-4, s * b * guc),) * 3


class Patlama:
    """Bir anda dört yana saçılıp yerçekimiyle düşen parçalar (konfeti, kıvılcım, tebeşir tozu)."""

    def __init__(self, meshler, n, merkez, hiz=(1.2, 2.6), yon=(0, 0, 1), ac=.7, g=2.2, surtme=1.6, boy=(.7, 1.3), tohum=4, sure=1.2, kucul=True, golgesiz=True):
        r = np.random.default_rng(tohum)
        self.m, self.g, self.s, self.sure, self.kucul, self.a = np.asarray(merkez, float), g, surtme, sure, kucul, []
        y = np.asarray(yon, float) / np.linalg.norm(yon)
        for i in range(n):
            o = ekle(bpy.data.objects.new("parca", meshler[i % len(meshler)]))
            if golgesiz:
                _yalniz_kamera(o)
            d = r.normal(size=3)
            d = y + ac * d / np.linalg.norm(d) * r.uniform(.3, 1.4)
            self.a.append((o, d / np.linalg.norm(d) * r.uniform(*hiz), r.uniform(-7, 7, 3), r.uniform(0, 6, 3), r.uniform(*boy)))

    def ayarla(self, t):
        """t: patlamadan beri geçen süre (eksi ise görünmez)."""
        for o, v, w, f, b in self.a:
            if t < 0 or t > self.sure:
                o.scale = (1e-4,) * 3
                continue
            q = (1 - math.exp(-self.s * t)) / self.s
            o.location = self.m + v * q + np.array([.03 * math.sin(4 * t + f[0]), .03 * math.sin(5 * t + f[1]), -.5 * self.g * t * t])
            o.rotation_euler = tuple(f + w * t)
            o.scale = (b * (float(1 - yumusat((t / self.sure - .6) / .4)) if self.kucul else 1.0) + 1e-4,) * 3


def m_kivilcim(renk="#FFD36B", guc=2.4):
    return malzeme(f"kivilcim{renk}_{guc}", srgb(renk), .5, isima=guc)


def kivilcim_mesh(r=.006, renk="#FFC24A", guc=2.4):
    y = Yapi()
    y.kure(r, m_kivilcim(renk, guc), nu=5, nv=7)
    return y.mesh("kivilcim", 80)


def konfeti_mesh(renkler=("#FF4D5E", "#FFC93C", "#3EC6FF", "#4BD37B", "#B977FF", "#FF8A3C"), b=.022):
    out = []
    for i, r in enumerate(renkler):
        y = Yapi()
        u, v = np.meshgrid(np.linspace(-1, 1, 5), np.linspace(-1, 1, 3), indexing="ij")
        y.izgara(np.stack([u * b, v * b * .55, .35 * b * np.sin(u * 2.4 + i)], -1), malzeme("konfeti" + r, srgb(r), .45, isima=.25))
        out.append(y.mesh("konfeti", 0))
    return out


def resimli(ad, en, boy, mat, kalin=.0):
    """-Y'ye bakan düz resimli yüzey (ortası orijinde). kalin>0: arkasında o kalınlıkta levha."""
    y = Yapi()
    P = np.array([[[-en / 2, 0, -boy / 2], [-en / 2, 0, boy / 2]], [[en / 2, 0, -boy / 2], [en / 2, 0, boy / 2]]], float)
    y.izgara(P, mat)
    if kalin:
        y.kutu((-en / 2, .0006, -boy / 2), (en / 2, kalin, boy / 2), malzeme("levha", srgb("#E9E2D0"), .8), .001)
    return y.nesne(ad, 0)


# ---------------------------------------------------------------- ışık halesi, havai fişek, dişli, yıl sayacı
def hale(r, renk="#FFD98A", guc=.8, us=1.8):
    """-Y'ye bakan, ortasından dışa sönen ışık halesi."""
    y = Yapi()
    y.donel([(0, max(1e-4, r * q), max(1e-4, r * q)) for q in np.linspace(0, 1, 12)], m_huzme(f"hale_{renk}_{guc}_{us}", renk, guc, us), n=40)
    me = y.mesh("hale", 0)
    a = np.zeros(len(me.uv_layers[0].uv) * 2, np.float32)
    me.uv_layers[0].uv.foreach_get("vector", a)
    a[1::2] = .5
    me.uv_layers[0].uv.foreach_set("vector", a)
    o = _yalniz_kamera(ekle(bpy.data.objects.new("hale", me)))
    o.rotation_euler = (math.pi / 2, 0, 0)
    return o


class Havai:
    """Havai fişek: t0 anında merkezde patlar, izleri dört yana açılıp düşer (XZ düzleminde, -Y'den bakılır)."""

    def __init__(self, merkez, t0, renk="#FFC93C", r=2.0, n=120, sure=1.7, tohum=0, guc=4.5, yuksel=3.0, kalin=.030):
        g = np.random.default_rng(tohum)
        d = g.normal(size=(n, 3))
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        self.v = d * (r * 1.9 * g.uniform(.72, 1.05, n) * np.where(np.arange(n) % 4 == 0, .55, 1))[:, None]
        self.c, self.t0, self.sure, self.r, self.yuk, self.kal, self.f = np.asarray(merkez, float), t0, sure, r, yuksel, kalin * r, g.random(n) * TAU
        y = Yapi()
        m1, m2 = malzeme(f"havai{renk}{guc}", srgb(renk), .5, isima=guc), malzeme("havai_ak", srgb("#FFF6E0"), .5, isima=guc)
        for i in range(n):
            y.izgara(np.zeros((5, 2, 3)) + self.c, m2 if i % 4 == 0 else m1)
        self.iz = _yalniz_kamera(y.nesne("havai", 0))
        self.h = hale(r * 1.25, renk, .75, 2.2)
        self.h.location = self.c + [0, .15, 0]
        y = Yapi()
        y.izgara(np.array([[[-.5, 0, 0], [.5, 0, 0]], [[-.5, 0, 1], [.5, 0, 1]]], float), m2)
        self.fis = _yalniz_kamera(y.nesne("fisek", 0))

    def _yer(self, q):
        k = 1.9
        return self.c + self.v[:, None] * ((1 - np.exp(-k * q)) / k)[..., None] - np.array([0, 0, .16 * self.r]) * (q ** 2)[..., None]

    def ayarla(self, t):
        """Dönen: o anki parlaklık (0-1), sahne ışığını oynatmak için."""
        q = t - self.t0
        k = float(np.clip((q + .55) / .55, 0, 1))
        self.fis.scale = (.018 * self.r, 1, .30 * self.r) if 0 < k < 1 else (1e-5,) * 3
        self.fis.location = self.c - [0, 0, self.yuk * (1 - k) ** 1.6 + .3 * self.r]
        acik = 0 < q < self.sure
        self.iz.hide_render = self.h.hide_render = not acik
        if not acik:
            return 0.0
        s = np.maximum(0, q - .20 * (1 + .5 * q) * np.linspace(1, 0, 5))[None] * np.ones((len(self.v), 1))
        P = self._yer(s)
        u = P[:, -1] - P[:, 0]
        yan = np.stack([-u[:, 2], 0 * u[:, 0], u[:, 0]], -1)
        yan /= np.linalg.norm(yan, axis=1, keepdims=True) + 1e-9
        son = float(1 - yumusat((q / self.sure - .55) / .45))
        w = self.kal * son * (np.linspace(.12, 1, 5)[None] * (np.where(np.sin(self.f * 9 + 23 * q) > -.2, 1, .25) if q > .55 * self.sure else np.ones(len(self.v)))[:, None])
        V = np.stack([P - yan[:, None] * w[..., None] / 2, P + yan[:, None] * w[..., None] / 2], 2)
        self.iz.data.vertices.foreach_set("co", V.astype(np.float32).ravel())
        self.iz.data.update()
        g = math.exp(-q / .28)
        self.h.scale = (.35 + .65 * min(1, q / .25),) * 3 if g > .03 else (1e-5,) * 3
        self.h.scale = tuple(k_ * g ** .35 for k_ in self.h.scale)
        return g


def disli(r, n, mat, kalin=.04, delik=.35):
    """Dişli çark, -Y'ye bakar."""
    P = []
    for i in range(n):
        for a, q in ((-.30, .86), (-.18, 1), (.18, 1), (.30, .86)):
            t = TAU * (i + a) / n
            P.append((r * q * math.cos(t), r * q * math.sin(t)))
    h = [np.array(P), cember_nokta(r * delik * .6, 24)[::-1]]
    for i in range(5):                                      # kollar arası boşluk
        a = np.radians(np.linspace(72 * i + 12, 72 * i + 60, 10))
        h.append(np.vstack([np.stack([r * .70 * np.cos(a), r * .70 * np.sin(a)], -1), np.stack([r * delik * np.cos(a[::-1]), r * delik * np.sin(a[::-1])], -1)])[::-1])
    return sekil3(h, mat, kalin, .005)


class Sayac:
    """Dört tamburlu pirinç yıl sayacı; ortası orijinde, -Y'ye bakar, eni yaklaşık 1.3 m. Rakam şeridi takvim_cizim.serit'ten."""
    R = 10 * .352 / TAU

    def __init__(self, yer=(0, 0, 0), govde="#8E1B26", ayak=True):
        self.kok = ekle(bpy.data.objects.new("sayac", None))
        self.kok.location = yer
        al, em = malzeme("sayac_altin", srgb("#D9A13A"), .22, metal=1.0, leke=.18, leke_olcek=9), malzeme("sayac_mine" + govde, srgb(govde), .22, kat=.8, leke=.10, leke_olcek=5)
        self.t, self.h, R, w = [], [], self.R, .232
        for i in range(4):
            def kur(nt, b, tc):
                a, c = (_dugum(nt, "ShaderNodeTexImage", image=_png(k)) for k in ("sayac_serit", "sayac_bulanik"))
                for q in (a, c):
                    nt.links.new(tc.outputs["UV"], q.inputs[0])
                v = _dugum(nt, "ShaderNodeValue", name="HIZ")
                v.outputs[0].default_value = 0
                k = _karisim(nt, v.outputs[0], a.outputs[0], c.outputs[0])
                nt.links.new(k, b.inputs["Base Color"])
                nt.links.new(k, b.inputs["Emission Color"])
                g = _dugum(nt, "ShaderNodeValue", name="PARLA")
                g.outputs[0].default_value = .12
                nt.links.new(g.outputs[0], b.inputs["Emission Strength"])
            m = malzeme(f"tambur_{i}", puruz=.35, kat=.3, kur=kur)
            f = np.linspace(0, TAU, 73)
            P = np.stack([np.stack([np.full(73, x), -R * np.cos(f), R * np.sin(f)], -1) for x in (-w / 2 + .004, w / 2 - .004)])
            y = Yapi()
            y.izgara(P, m)
            o = y.nesne("tambur", 0)
            o.data.shade_smooth()
            o.parent, o.location = self.kok, ((i - 1.5) * (w + .012), R + .045, 0)
            self.t.append(o)
            self.h.append((m.node_tree.nodes["HIZ"].outputs[0], m.node_tree.nodes["PARLA"].outputs[0]))
        d = lambda a, b, r: yuvarlak([(-a, -b), (a, -b), (a, b), (-a, b)], r, 8)
        ic = (2 * (w + .012) - .004, .205)
        for hal, mat, kal, pah, y0 in (([d(.60, .335, .09), d(ic[0] + .02, ic[1] + .02, .03)[::-1]], em, .07, .012, 0), ([d(ic[0] + .035, ic[1] + .035, .035), d(*ic, .02)[::-1]], al, .09, .010, -.008),
                                       ([d(.625, .36, .11), d(.585, .32, .08)[::-1]], al, .10, .014, 0)):
            o = sekil3(hal, mat, kal, pah)
            o.parent, o.location = self.kok, (0, y0, 0)
        y = Yapi()
        for x in (-(w + .012), 0, w + .012):
            y.kutu((x - .009, -.035, -ic[1]), (x + .009, .03, ic[1]), al, .004)
        for x in (-.54, .54):
            for z in (-.275, .275):
                y.kure((.020, .014, .020), al, c=(x, -.045, z), nu=8, nv=14)
        a = np.linspace(math.asin(.25 / (R + .03)), TAU - math.asin(.25 / (R + .03)), 60)          # tamburların üstünü örten kapak
        for x0, x1, r, m in ((-.555, .555, R + .028, em), (-.575, -.535, R + .040, al), (.535, .575, R + .040, al), (-.012, .012, R + .036, al)):
            y.izgara(np.stack([np.stack([np.full(60, x), R + .045 - r * np.cos(a), r * np.sin(a)], -1) for x in (x0, x0 + .004, x1 - .004, x1)]) * [1, 1, 1], m)
        for x in (-.555, .555):
            y.donel([(0, .001, .001), (0, R + .026, R + .026)], em, n=60, M=tas(x, R + .045, 0) @ rot("Y", math.pi / 2))
        if ayak:
            for x in (-.42, .42):
                y.donel([(-.52, .10, .10), (-.50, .11, .11), (-.47, .06, .06), (-.40, .045, .045), (-.34, .08, .08)], al, n=24, M=tas(x, .05, 0), kapak=True)
        o = y.nesne("sayac_govde", 40)
        o.parent = self.kok
        self.d = []
        for s in (-1, 1):
            for r, x, z, n in ((.17, .70, .10, 12), (.115, .735, -.165, 9)):
                g = disli(r, n, al if n == 12 else malzeme("sayac_celik", srgb("#B9C2CC"), .25, metal=1.0), .05)
                g.parent, g.location = self.kok, (s * x, .02 + (.02 if n == 9 else 0), z)
                self.d.append((g, s * (1 if n == 12 else -12 / 9)))

    def ayarla(self, deger, hiz=0.0, parla=.12):
        """deger: gösterilen yıl; hiz: karede değişen yıl (bulanıklık için)."""
        bas = [deger / 1000, deger / 100, deger / 10, deger]
        for i, (o, (hz, pr)) in enumerate(zip(self.t, self.h)):
            b = 10 ** (3 - i)
            x = math.floor(deger / b + 1e-6)
            if i < 3:                                       # soldaki rakam, sağdaki 9'dan 0'a geçerken döner
                alt = deger - x * b
                x = x + max(0.0, alt - (b - 1)) if hiz * 1.0 / b < .3 else bas[i]
            else:
                x = deger
            o.rotation_euler.x = TAU * (1 - ((x % 10) + .5) / 10)
            hz.default_value = float(np.clip((hiz / b - .22) / .5, 0, 1))
            pr.default_value = parla
        for g, k in self.d:
            g.rotation_euler.y = k * deger * .06


# ---------------------------------------------------------------- güneş ve düz gökyüzü
def gunes(yon, guc, renk="#FFF0D0", aci=.05):
    """Güneş ışığı; yon: ışığın gittiği yön."""
    from mathutils import Vector
    l = bpy.data.lights.new("gunes", "SUN")
    l.energy, l.angle, l.color = guc, aci, srgb(renk)[:3]
    o = ekle(bpy.data.objects.new("gunes", l))
    o.rotation_euler = Vector(yon).to_track_quat("-Z", "Y").to_euler()
    return o


def gok_perde(renk="#8FD0F7", guc=.9, y=30, z=14):
    """Uzakta tek renk gökyüzü; gölge ve ışık vermez."""
    g = resimli("gok", 80, 60, malzeme("gok" + renk, srgb(renk), 1, isima=guc))
    g.location = (0, y, z)
    return _yalniz_kamera(g)


# ---------------------------------------------------------------- çekimlerde sık kullanılanlar
def kirp(t, f=0.0, ara=1.7):
    """Göz kırpma: 1 açık, 0 kapalı."""
    p = (t + f) % ara
    return 1 - max(0, 1 - abs(p - ara / 2) / .07)


def yer(o, p=(0, 0, 0)):
    """Nesnenin yerel noktasının sahnedeki yeri."""
    from mathutils import Vector
    bpy.context.view_layer.update()
    return np.array(o.matrix_world @ Vector(tuple(p)))


def sarsinti(t, an, g=.03, f=26):
    """an anındaki vuruştan sonra sönen titreme."""
    q = t - an
    return g * math.exp(-9 * q) * math.sin(f * TAU / 6 * q) if q > 0 else 0.0
