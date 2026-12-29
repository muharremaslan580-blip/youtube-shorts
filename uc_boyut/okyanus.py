"""Okyanus sahneleri için hazır varlıklar: karlı dağ, önden kesilmiş deniz, deniz dibi, balıklar, fener balığı, balina, tekne, dalış aracı,
basınçta ezilen varil, gösterge, dağcı ve dalgıç kılıkları. Canlılar +X'e bakar."""
import math

import bpy
import numpy as np

from canli import Govde, goz, m_deri_renkli
from cekimler import nesne
from kutuphane import _yalniz_kamera, kumas, m_isik, yumusat
from ortak import hale, m_plastik, m_resim, yazi3
from varlik import Kumas, _ara, halka
from yapi import MAT, TAU, Yapi, ekle, m_altin, malzeme, rot, srgb, tas, _dugum, _karisim, _mat


def kok(ad="grup"):
    return ekle(bpy.data.objects.new(ad, None))


def yonelt(p, d):
    """z ekseni d yönüne bakan, p'ye taşınmış 4x4 dönüşüm."""
    d = np.asarray(d, float) / np.linalg.norm(d)
    a = np.cross([0, 0, 1.0] if abs(d[2]) < .9 else [1.0, 0, 0], d)
    a /= np.linalg.norm(a)
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = a, np.cross(d, a), d, p
    return M


def _ozel(ad, kur):
    """Sis katmanı olmayan özel malzeme."""
    if ad in MAT:
        return MAT[ad]
    m = bpy.data.materials.new(ad)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    kur(nt, _dugum(nt, "ShaderNodeOutputMaterial"))
    m.cycles.emission_sampling = "NONE"
    MAT[ad] = m
    return m


def renkli_mesh(ad, V, F, C, mat):
    """Köşe renkli dörtgen ağ."""
    me = bpy.data.meshes.new(ad)
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", np.asarray(V, np.float32).ravel())
    me.loops.add(F.size)
    me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", (np.arange(len(F)) * 4).astype(np.int32))
    me.materials.append(mat)
    me.attributes.new("renk", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.concatenate([C, np.ones((len(C), 1))], 1).astype(np.float32).ravel())
    me.update(calc_edges=True)
    me.shade_smooth()
    return me


# ---------------------------------------------------------------- dağ
def everest(boy=1.0, en=1.0, tohum=5, sivri=1.15, na=430, ns=150):
    """Karlı dağ: tabanı z=0, tepesi (0,0,boy); en: yatay genişlik çarpanı. Altı da kaya, havada asılı durabilir. Kutupsal ağ: kenarı düzgün, tepesi ayrıntılı."""
    from cizim import gurultu
    P3 = ((0, 0, .56, .10, 1.0, sivri), (-.40, .06, .38, .55, .56, 1.1), (.38, .14, .36, -.35, .47, 1.1))

    def taban(X, Y):
        H = 0
        for cx, cy, r, don, h, us in P3:
            m = np.max([((X - cx) * math.cos(don + k) + (Y - cy) * math.sin(don + k)) / r for k in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6)], 0)
            H = np.maximum(H, h * np.clip(1 - m, 0, 1) ** us)
        return H
    a, q = np.linspace(0, TAU, na, endpoint=False), np.linspace(0, 1.5, 400)
    K = taban(q[:, None] * np.cos(a), q[:, None] * np.sin(a)) > 1e-4
    R = q[K.shape[0] - 1 - np.argmax(K[::-1], 0)]                    # her yönde eteğin bittiği yer
    f = np.exp(-.5 * (np.arange(-6, 7) / 2.6) ** 2)
    R = np.convolve(np.r_[R[-6:], R, R[:6]], f / f.sum(), "valid") * 1.01
    s = np.linspace(0, 1, ns) ** 1.15
    S_, A_ = np.meshgrid(s, a, indexing="ij")
    X, Y = S_ * R * np.cos(A_), S_ * R * np.sin(A_)
    N = 512
    ix, iy = np.clip((X + 1.3) / 2.6 * (N - 2), 0, N - 2), np.clip((Y + 1.3) / 2.6 * (N - 2), 0, N - 2)
    i0, j0 = ix.astype(int), iy.astype(int)

    def ornekle(g):
        u, v = ix - i0, iy - j0
        return (g[i0, j0] * (1 - u) + g[i0 + 1, j0] * u) * (1 - v) + (g[i0, j0 + 1] * (1 - u) + g[i0 + 1, j0 + 1] * u) * v
    g1, g2, g3 = (ornekle(gurultu(N, N, o, e, tohum + k)) for k, (o, e) in enumerate(((4, 1.7), (9, 1.6), (26, 1.3))))
    H = taban(X, Y)
    H = np.maximum(0, H + (.20 * (1 - np.abs(g1)) + .075 * (1 - np.abs(g2)) + .016 * g3 - .15) * np.clip(H * 5, 0, 1) * np.maximum(0, 1.02 - H) ** .8)
    H = H * np.clip((1 - S_) / .05, 0, 1) ** .5
    H = H / H[0].max()
    V = np.stack([X * boy * en, Y * boy * en, H * boy], -1)
    ds, da = np.gradient(np.stack([X, Y, H], -1), axis=0), np.gradient(np.stack([X, Y, H], -1), axis=1)
    n_ = np.cross(ds, da)
    nz = np.abs(n_[..., 2]) / (np.linalg.norm(n_, axis=-1) + 1e-12)
    kar = np.clip((nz - (.70 - .52 * H)) / .10 + .30 * g2 + .15 * g3, 0, 1)
    kar[0] = 1
    kar = kar[..., None]
    k = np.clip(.5 + .30 * g2 + .25 * g1, 0, 1)[..., None]
    renk = lambda c: np.array(srgb(c)[:3])
    kaya = (renk("#48506A") * (1 - k) + renk("#828BA2") * k) * (1 - .25 * np.clip(1 - H / .25, 0, 1)[..., None])
    C = kaya * (1 - kar) + renk("#F6FAFF") * kar
    A = np.stack([X * boy * en, Y * boy * en, -.24 * boy * (1 - S_ ** 2) ** .7 * (1 + .18 * g2)], -1)
    i, j = np.meshgrid(np.arange(ns - 1), np.arange(na), indexing="ij")
    b, c = (i * na + j).ravel(), (i * na + (j + 1) % na).ravel()
    F = np.stack([b, b + na, c + na, c], -1)
    return ekle(bpy.data.objects.new("everest", renkli_mesh("everest", np.concatenate([V.reshape(-1, 3), A.reshape(-1, 3)]), np.concatenate([F, F[:, ::-1] + na * ns]),
                                                            np.concatenate([C.reshape(-1, 3), (kaya * .8).reshape(-1, 3)]), m_deri_renkli("kaya", .85, .10))))


def flama(boy=.30, renk="#FF6A1F", direk=.42, k=1.0):
    """Tepeye dikilen turuncu flama: .kok direğin dibi, ayarla(t)."""
    K = kok("flama")
    y = Yapi()
    y.boru(np.array([[0, 0, -.04 * k], [0, 0, direk / 2], [0, 0, direk]]), .0085 * k, malzeme("flama_direk", srgb("#F1F3F8"), .3, metal=.4), n=9)
    y.kure(.016 * k, m_altin(), c=(0, 0, direk), nu=8, nv=12)
    y.nesne("direk", 50).parent = K
    fn = lambda u, v, t: np.stack([boy * u, .05 * boy * np.sin(9 * u - 11 * t + v) * (.2 + u) * 2, direk - .02 * k - .62 * boy * (v * (1 - .55 * u) + .275 * u) - .06 * boy * u], -1)
    b = Kumas("bez", fn, 18, 8, m_plastik("flama" + renk, renk, .6, isima=.12))
    b.o.parent = K
    b.kok = K
    return b


# ---------------------------------------------------------------- su
def m_kabarcik():
    def kur(nt, out):
        f = _dugum(nt, "ShaderNodeLayerWeight")
        f.inputs[0].default_value = .40
        em, tr, mx = (_dugum(nt, "ShaderNode" + k) for k in ("Emission", "BsdfTransparent", "MixShader"))
        em.inputs["Color"].default_value, em.inputs["Strength"].default_value = srgb("#DDF8FF"), 1.0
        nt.links.new(_mat(nt, "ADD", .10, _mat(nt, "POWER", f.outputs["Facing"], 2.2), clamp=True), mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return _ozel("kabarcik", kur)


def m_toz(renk="#A89CA6", guc=.55):
    """Kenarı eriyen yumuşak toz bulutu."""
    def kur(nt, out):
        f = _dugum(nt, "ShaderNodeLayerWeight")
        f.inputs[0].default_value = .5
        em, tr, mx = (_dugum(nt, "ShaderNode" + k) for k in ("Emission", "BsdfTransparent", "MixShader"))
        em.inputs["Color"].default_value, em.inputs["Strength"].default_value = srgb(renk), .55
        nt.links.new(_mat(nt, "MULTIPLY", guc, _mat(nt, "POWER", _mat(nt, "SUBTRACT", 1.0, f.outputs["Facing"], clamp=True), 1.6)), mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return _ozel(f"toz{renk}{guc}", kur)


def toz_mesh(r=.12, renk="#A89CA6", guc=.55):
    y = Yapi()
    y.kure((r, r, r * .8), m_toz(renk, guc), nu=12, nv=18)
    return y.mesh("toz", 0)


def kabarcik_mesh(r=.02):
    y = Yapi()
    y.kure(r, m_kabarcik(), nu=9, nv=14)
    return y.mesh("kabarcik", 0)


def damla_mesh(r=.014, renk="#E4F9FF"):
    y = Yapi()
    y.kure((r, r, r * 1.25), m_plastik("damla" + renk, renk, .15, isima=.45), nu=7, nv=10)
    return y.mesh("damla", 0)


def m_su_kesit(z1, ust, alt, a0, a1):
    """Denizin kesilmiş ön yüzü: derinleştikçe koyulaşan ve arkasını daha az gösteren su."""
    def kur(nt, out):
        s = _dugum(nt, "ShaderNodeSeparateXYZ")
        nt.links.new(_dugum(nt, "ShaderNodeNewGeometry").outputs["Position"], s.inputs[0])
        d = _mat(nt, "DIVIDE", s.outputs[2], z1, clamp=True)
        em, tr, mx = (_dugum(nt, "ShaderNode" + k) for k in ("Emission", "BsdfTransparent", "MixShader"))
        nt.links.new(_karisim(nt, _mat(nt, "POWER", d, .8), srgb(ust), srgb(alt)), em.inputs["Color"])
        tr.inputs["Color"].default_value = (.72, .92, 1, 1)
        nt.links.new(_mat(nt, "ADD", a0, _mat(nt, "MULTIPLY", _mat(nt, "POWER", d, 1.1), a1 - a0), clamp=True), mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return _ozel(f"kesit{z1}{ust}{alt}{a0}{a1}", kur)


class Deniz:
    """Önden kesilmiş deniz, yüzeyi z=0: dalgalı üst yüz, saydam ön yüz, köpük çizgisi. A: dalga boyu (karede değişebilir); taban(x): ön yüzün alt sınırı."""

    def __init__(self, en=2.4, on=-1.0, arka=7.0, dip=-2.6, A=.05, ust="#3CCBE4", alt="#062455", a0=.22, a1=.86, taban=None, sik=1.0):
        self.A, self.on = A, on
        h = self.h = lambda x, y, t: self.A * (np.sin(2.6 * sik * x + 2.1 * t + .6 * y) + .6 * np.sin(4.7 * sik * x - 2.9 * t + 1.7 * y) + .35 * np.sin(9.1 * sik * x + 4.3 * t - 2.2 * y)) / (1 + .10 * np.maximum(0, y - on))

        def yuz(u, v, t):
            Y = on + (arka - on) * v ** 1.8
            X = en * (2 * u - 1) * (1 + 1.2 * v)
            return np.stack([X, Y, h(X, Y, t)], -1)

        def kes(u, v, t):
            X = en * (2 * u - 1)
            return np.stack([X, 0 * X + on, h(X, on, t) * (1 - v) + v * (taban(X) if taban else dip)], -1)

        def kop(u, v, t):
            X = en * (2 * u - 1)
            return np.stack([X, 0 * X + on - .004, h(X, on, t) + .012 * (2 * v - 1) * (1 + .5 * np.sin(23 * X + 5 * t))], -1)
        su = malzeme("su_yuz", srgb("#2BB4D2"), .10, kat=.8, kabart=(5, .5), isima=.12)
        self.p = [Kumas("su_yuz", yuz, 90, 34, su), Kumas("su_kesit", kes, 90, 12, m_su_kesit(dip, ust, alt, a0, a1)), Kumas("kopuk", kop, 90, 3, m_isik("kopuk", "#F2FDFF", .9))]
        self.p[0].o.visible_shadow = False
        for k in self.p[1:]:
            _yalniz_kamera(k.o)

    def ayarla(self, t):
        for k in self.p:
            k.ayarla(t)


def fon(ad, z0, z1, y=6.0, en=9.0, guc=1.0):
    """Arkadaki resimli perde (su_fon, derin_fon)."""
    o = nesne(ad, _resim_duzlem(ad, en, z1 - z0, guc), (0, y, (z0 + z1) / 2))
    return _yalniz_kamera(o)


def _resim_duzlem(ad, en, boy, guc):
    y = Yapi()
    y.izgara(np.array([[[-en / 2, 0, -boy / 2], [-en / 2, 0, boy / 2]], [[en / 2, 0, -boy / 2], [en / 2, 0, boy / 2]]], float), m_resim(ad, 1.0, isima=guc))
    return y.mesh(ad, 0)


def zemin_kesit(fn, en=2.4, on=0.0, arka=2.2, dip=-1.7, ust="#D8B886"):
    """Kesilmiş deniz tabanı: z=fn(x,y) yüzeyi ve katmanlı kaya ön yüzü."""
    y = Yapi()
    X, Y = np.meshgrid(np.linspace(-en, en, 170), np.linspace(on, arka, 60), indexing="ij")
    y.izgara(np.stack([X, Y, fn(X, Y)], -1), malzeme("deniz_kumu", srgb(ust), .95, leke=.35, leke_olcek=5, kabart=(26, .7)))
    x = np.linspace(-en, en, 170)
    v = np.linspace(0, 1, 9)
    u0 = fn(x, 0 * x + on)
    P = np.stack([np.stack([x, 0 * x + on, dip + (u0 - dip) * k], -1) for k in v], 1)
    y.izgara(P, m_resim("katman", .9), uv=(2, 1))
    return y.nesne("zemin", 0)


# ---------------------------------------------------------------- balıklar
def balik_mesh(renk="#FF8A2A", serit="#FFFFFF", b=.10):
    """Küçük çizgi film balığı; burnu +X, boyu yaklaşık 2.6b."""
    y, g, w = Yapi(), m_plastik("balik" + renk, renk, .35, isima=.10), m_plastik("balik" + serit, serit, .35, isima=.10)
    M = rot("Y", math.pi / 2)                                    # döner yüzey ekseni → +X, x → aşağı
    r = lambda q: .52 * math.sqrt(max(0, 1 - q * q)) * (1 + .22 * q)
    y.donel([(b * q, b * r(q) + 1e-4, b * r(q) * .56 + 1e-4) for q in np.linspace(-1, 1, 15)], g, n=20, M=M)
    for a, c in ((-.18, .10), (.38, .56)):
        y.donel([(b * q, b * r(q) * 1.03, b * r(q) * .60) for q in np.linspace(a, c, 5)], w, n=20, M=M)
    f = m_plastik("yuzgec" + renk, renk, .5, isima=.16)
    for P in ([[-.90, 0, 0], [-1.55, 0, .52], [-1.36, 0, 0], [-1.55, 0, -.52]], [[-.45, 0, .42], [.30, 0, .48], [-.10, 0, .78], [-.52, 0, .74]], [[-.30, 0, -.42], [.15, 0, -.48], [-.10, 0, -.72], [-.35, 0, -.66]]):
        y.ucgen(np.array(P) * b, [[0, 1, 2], [0, 2, 3]], f)
    for s in (1, -1):
        y.ucgen(np.array([[.12, .24 * s, -.05], [-.22, .50 * s, .02], [-.20, .46 * s, -.24]]) * b, [[0, 1, 2]], f)
        y.kure(.125 * b, malzeme("goz_ak", srgb("#FCFBF5"), .15, kat=.6), c=(.60 * b, .215 * s * b, .13 * b), nu=8, nv=12)
        y.kure(.070 * b, malzeme("goz_kara", srgb("#17130F"), .12, kat=.8), c=(.655 * b, .285 * s * b, .13 * b), nu=7, nv=10)
    return y.mesh("balik", 50)


class Suru:
    """Aynı yöne yüzen balık sürüsü. yon: +1 sağa, -1 sola."""

    def __init__(self, meshler, n, merkez, kutu, hiz=.5, yon=1, boy=(.7, 1.2), tohum=2):
        r = np.random.default_rng(tohum)
        self.m, self.v, self.yon, self.a = np.asarray(merkez, float), hiz, yon, []
        for i in range(n):
            o = nesne("balik", meshler[i % len(meshler)], olcek=float(r.uniform(*boy)))
            self.a.append((o, r.uniform(-1, 1, 3) * np.asarray(kutu, float), r.uniform(0, 6), r.uniform(.85, 1.15)))

    def ayarla(self, t):
        for o, p, f, h in self.a:
            o.location = self.m + p + [self.yon * self.v * h * t, 0, .02 * math.sin(3 * t + f)]
            o.rotation_euler = (0, 0, (0 if self.yon > 0 else math.pi) + .22 * math.sin(16 * h * t + f))


class FenerBaligi:
    """Koca ağızlı, alnında ışığı olan derin deniz balığı. ayarla(agiz=0-1, goz_=...)."""

    def __init__(self, r=.30, renk="#6A568E", isik="#9CFFE6"):
        self.kok, self.r = kok("fener_baligi"), r
        self.S = S = np.array([1.14, .86, .98]) * r
        self.deri = deri = malzeme("fener_deri", srgb(renk), .60, leke=.28, leke_olcek=7, kabart=(12, .5))
        ic, dis, yz = malzeme("fener_agiz", srgb("#8E2036"), .4), malzeme("fener_dis", srgb("#FFF6DC"), .25, isima=.10), malzeme("fener_yuzgec", srgb("#8C74B8"), .6, isima=.05)
        yuz = lambda a, b: np.stack([np.cos(b) * np.cos(a), np.sin(b) + 0 * a, np.cos(b) * np.sin(a)], -1) * S
        b = np.linspace(-math.pi / 2 + .01, math.pi / 2 - .01, 30)
        r_ = np.random.default_rng(3)

        def parca(ad, a0, a1, agiz, yon, k, n):
            y = Yapi()
            a = np.linspace(a0, a1, n)
            y.izgara(yuz(a[:, None], b[None]) * k, deri)
            q = np.linspace(0, 1, 8)
            y.izgara(yuz(np.full((8, 1), agiz), b[None]) * k * q[:, None, None], ic)
            for i, c in enumerate(np.linspace(-1.12, 1.12, 10)):
                p = yuz(np.array(agiz), np.array(c)) * k * .95
                d = np.array([-math.cos(c) * math.sin(agiz) * yon + .10, 0, math.cos(c) * math.cos(agiz) * yon])
                L = r * r_.uniform(.12, .24)
                y.donel([(-.02 * r, .036 * r, .036 * r), (L * .5, .024 * r, .024 * r), (L, .001, .001)], dis, n=9, M=yonelt(p, d))
            return y
        y = parca("ust", .30, TAU - .95, .30, -1, 1.0, 54)
        for s in (1, -1):
            f = np.linspace(-.5, .9, 7)                          # yan yüzgeçler
            q = np.linspace(0, 1, 4)
            y.izgara(np.stack([np.stack([-.10 * r - .55 * r * k * np.cos(f), s * (S[1] * .92 + .40 * r * k) + 0 * f, -.15 * r + .55 * r * k * np.sin(f)], -1) for k in q]), yz)
        f = np.linspace(-1.0, 1.0, 9)                            # kuyruk
        y.izgara(np.stack([np.stack([-S[0] * .93 - .62 * r * k * (np.cos(f) + .08 * np.cos(f * 14)), 0 * f, .72 * r * k * np.sin(f)], -1) for k in np.linspace(0, 1, 5)]), yz)
        for i, a in enumerate(np.linspace(1.75, 2.75, 5)):       # sırt dikenleri
            p = yuz(np.array(a), np.array(0.0))
            y.donel([(-.03 * r, .05 * r, .03 * r), (.24 * r, .001, .001)], yz, n=8, M=yonelt(p, p / S ** 2))
        self.on = yuz(np.array(1.22), np.array(0.0))
        yol = _ara([tuple(self.on * .97), tuple(self.on + [.02 * r, 0, .36 * r]), tuple(self.on + [.42 * r, 0, .66 * r]), tuple(self.on + [.92 * r, 0, .42 * r])], 8)
        y.boru(yol, np.linspace(.038, .018, len(yol)) * r, deri, n=9)
        self.ucu = np.array(yol[-1])
        y.kure(.105 * r, m_isik("fener_isik" + isik, isik, 2.6), c=tuple(self.ucu + [.05 * r, 0, -.02 * r]), nu=10, nv=16)
        for s in (1, -1):
            goz(y, tas(*(yuz(np.array(.86), np.array(.46 * s)) * .95)) @ rot("Z", .30 * s), (0, 0, 0), .20 * r, 1.15, (0, .05), "#E8B93C", deri, bebek=.40)
        u = y.nesne("fener_ust", 60)
        u.parent = self.kok
        y = parca("alt", -1.0, -.10, -.10, 1, 1.012, 16)
        self.cene = y.nesne("fener_cene", 60)
        self.cene.parent = self.kok
        h = hale(.95 * r, isik, .9, 1.6)
        h.parent, h.location = self.kok, tuple(self.ucu + [.05 * r, 0, 0])
        self.hale = h
        l = bpy.data.lights.new("fener", "POINT")
        l.energy, l.shadow_soft_size, l.color = 9 * r, .10 * r, srgb(isik)[:3]
        self.isik = ekle(bpy.data.objects.new("fener", l))
        self.isik.parent, self.isik.location = self.kok, tuple(self.ucu + [.28 * r, 0, .10 * r])

    def ayarla(self, agiz=0.0):
        self.cene.rotation_euler.y = .62 * agiz


def balina(k=1.0):
    """Mavi balina; boyu yaklaşık 1.7k."""
    g = Govde(.018 * k)
    P = lambda *q: [tuple(k * v for v in p) for p in q]
    M = "#3F6E96"
    g.yol(P((-.78, 0, .05), (-.60, 0, .04), (-.36, 0, .02), (-.08, 0, 0), (.22, 0, 0), (.50, 0, -.01), (.70, 0, -.02)), np.array([.022, .050, .110, .182, .215, .195, .130]) * k, M, .10 * k)
    for s in (1, -1):
        g.elips((0, 0, 0), np.array([.085, .170, .016]) * k, M, tas(-.84 * k, .125 * s * k, .055 * k) @ rot("Z", .42 * s), .05 * k)
        g.elips((0, 0, 0), np.array([.070, .185, .020]) * k, M, tas(.20 * k, .270 * s * k, -.135 * k) @ rot("X", -.40 * s) @ rot("Z", .45 * s), .04 * k)
    g.elips((-.42 * k, 0, .135 * k), np.array([.060, .012, .040]) * k, M, None, .03 * k)
    g.boya(np.eye(4), lambda p: np.clip((-p[:, 2] / k - .050 - .05 * np.abs(p[:, 0] / k - .2)) / .035, 0, 1) * (p[:, 0] / k > -.45) * (np.abs(p[:, 1] / k) < .20), "#E6EEF4")
    o = nesne("balina", g.mesh("balina", m_deri_renkli("balina", .42, .10, .35)))
    y = Yapi()
    for s in (1, -1):
        y.kure((.020 * k, .012 * k, .022 * k), malzeme("goz_ak", srgb("#FCFBF5"), .15, kat=.6), c=(.560 * k, .172 * s * k, .004 * k), nu=8, nv=12)
        y.kure((.012 * k, .010 * k, .014 * k), malzeme("goz_kara", srgb("#17130F"), .12, kat=.8), c=(.566 * k, .180 * s * k, .004 * k), nu=7, nv=10)
        a = np.linspace(0, 1, 9)
        y.boru(np.stack([k * (.815 - .33 * a), s * k * (.030 + .165 * np.sin(a * 1.5)), k * (-.055 - .02 * a + .06 * a ** 3)], -1), .005 * k, malzeme("balina_agiz", srgb("#27435E"), .6), n=6)
    y.nesne("balina_yuz", 50).parent = o
    return o


# ---------------------------------------------------------------- tekne ve dalış aracı
def tekne(L=.90, renk="#D8362B"):
    """Küçük balıkçı teknesi; su çizgisi z=0, burnu +X."""
    y = Yapi()
    u, v = np.linspace(0, 1, 30), np.linspace(0, 1, 17)
    U, W = np.meshgrid(u, v, indexing="ij")
    w = .185 * L * (1 - np.clip((U - .50) / .52, 0, 1) ** 2.4) * (1 - .12 * np.clip((.25 - U) / .25, 0, 1))
    ust = L * (.105 + .10 * np.clip((U - .35) / .65, 0, 1) ** 2 + .02 * np.clip((.2 - U) / .2, 0, 1))
    alt = L * .085 * (1 - np.clip((U - .75) / .25, 0, 1) ** 2)
    s = np.sin(math.pi * W) ** .6
    X = L * (U - .5) + .07 * L * np.clip((U - .7) / .3, 0, 1) * (1 - s)
    y.izgara(np.stack([X, w * np.cos(math.pi * W), ust * (1 - s) - alt * s], -1), m_plastik("tekne" + renk, renk, .35))
    bz = m_plastik("tekne_beyaz", "#FBFAF5", .35)
    for k in (0, -1):
        y.boru(np.stack([X[:, k], w[:, k] * (1 if k == 0 else -1) * 1.0, ust[:, k]], -1), .016 * L, bz, n=8)
    ah = malzeme("guverte", srgb("#C08A52"), .7, leke=.2, leke_olcek=8)
    y.izgara(np.stack([np.stack([X[:, 0], w[:, 0] * q, ust[:, 0] - .035 * L], -1) for q in (1, 0, -1)], 1), ah)
    cm = malzeme("tekne_cam", srgb("#25425E"), .12, kat=.8)
    y.kutu((-.34 * L, -.115 * L, .08 * L), (-.06 * L, .115 * L, .36 * L), bz, .015 * L)
    y.kutu((-.37 * L, -.135 * L, .355 * L), (-.02 * L, .135 * L, .39 * L), m_plastik("tekne" + renk, renk, .35), .012 * L)
    for x in (-.30, -.17):
        y.kutu((x * L, -.121 * L, .20 * L), ((x + .09) * L, -.10 * L, .31 * L), cm, .006 * L)
    y.kutu((-.075 * L, -.08 * L, .20 * L), (-.054 * L, .08 * L, .31 * L), cm, .006 * L)
    y.boru(np.array([[-.22 * L, 0, .38 * L], [-.22 * L, 0, .55 * L], [-.22 * L, 0, .70 * L]]), .010 * L, malzeme("flama_direk", srgb("#F1F3F8"), .3, metal=.4), n=8)
    a = np.linspace(0, TAU, 25)                                  # can simidi
    y.boru(np.stack([-.02 * L + .045 * L * np.cos(a), 0 * a - .150 * L, .105 * L + .045 * L * np.sin(a)], -1), .014 * L, m_plastik("simit", "#FF7A2E", .4), n=8)
    return y.nesne("tekne", 40)


def dalis_araci(k=1.0):
    """1960'ın batiskafı: puro gibi yüzdürücü, altında kalın çelik küre. Burnu +X, boyu yaklaşık 1.5k; .kure: küre merkezi."""
    y, M = Yapi(), rot("Y", math.pi / 2)
    ak, tu, ko = m_plastik("batiskaf", "#F4F2EA", .35), m_plastik("batiskaf_t", "#F0572A", .35), malzeme("batiskaf_c", srgb("#3A4250"), .4, metal=.5)
    x = np.linspace(-.72, .72, 40)
    r = .150 * np.clip(1 - np.abs(x / .745) ** 5.5, 0, 1) ** .5
    for a, b, m, c in ((0, 40, ak, 1.0), (4, 9, tu, 1.012), (31, 36, tu, 1.012)):
        y.donel([(k * x[i], k * r[i] * c + 1e-4, k * r[i] * c + 1e-4) for i in range(a, b)], m, n=36, M=M)
    y.kutu((-.10 * k, -.055 * k, .13 * k), (.10 * k, .055 * k, .235 * k), tu, .015 * k)
    y.kutu((-.62 * k, -.010 * k, .10 * k), (-.44 * k, .010 * k, .27 * k), tu, .008 * k)
    for s in (1, -1):
        y.boru(np.array([[-.12 * k, .06 * s * k, .235 * k], [0, .06 * s * k, .245 * k], [.12 * k, .06 * s * k, .235 * k]]), .006 * k, ko, n=7)
    for a in (-.34, .34):                                        # ağırlık boruları
        y.donel([(-.29 * k, .030 * k, .030 * k), (-.25 * k, .055 * k, .055 * k), (-.10 * k, .055 * k, .055 * k)], ko, n=20, M=tas(a * k, 0, 0), kapak=True)
    c = (.04 * k, 0, -.245 * k)
    y.kure(.108 * k, m_plastik("batiskaf_k", "#DDE3EA", .3), c=c, nu=20, nv=30)
    halka(y, .109 * k, .109 * k, c[2] + .002 * k, .008 * k, ko, n=40, m=8, M=tas(c[0], 0, 0))
    y.donel([(.100 * k, .040 * k, .040 * k), (.120 * k, .040 * k, .040 * k), (.122 * k, .026 * k, .026 * k)], ko, n=22, M=tas(*c) @ rot("X", math.pi / 2))
    y.donel([(.119 * k, .028 * k, .028 * k), (.121 * k, .001, .001)], m_isik("lumboz", "#FFE39A", 2.6), n=20, M=tas(*c) @ rot("X", math.pi / 2))
    for a in (-.20, .26):                                        # projektörler
        y.donel([(0, .020 * k, .020 * k), (.05 * k, .034 * k, .034 * k)], ko, n=18, M=yonelt((a * k, -.05 * k, -.165 * k), (.0, -.35, -1)), kapak=True)
        y.donel([(.052 * k, .031 * k, .031 * k), (.054 * k, .001, .001)], m_isik("projektor", "#FFF6D8", 4.0), n=18, M=yonelt((a * k, -.05 * k, -.165 * k), (.0, -.35, -1)))
    o = y.nesne("dalis_araci", 40)
    w = yazi3("TRIESTE", .075 * k, m_plastik("batiskaf_y", "#22304A", .5), .004 * k, .0008 * k)
    w.parent, w.location = o, (0, -.153 * k, .012 * k)
    o["kure"] = c
    return o


def kabin(R=.62, a0=.66):
    """Küre kabinin yakın planı: -Y'ye bakan yuvarlak pencere (yarıçapı R·sin a0), içi sıcak ışıklı."""
    y, M = Yapi(), rot("X", math.pi / 2)
    ce, ko, ic = malzeme("kabin_celik", srgb("#C9D2DC"), .32, metal=.55, leke=.18, leke_olcek=6), malzeme("batiskaf_c", srgb("#3A4250"), .4, metal=.5), malzeme("kabin_ic", srgb("#C98A4A"), .7, isima=.22, leke=.25, leke_olcek=6)
    a = np.linspace(a0, math.pi - .01, 40)
    y.donel([(R * math.cos(q), R * math.sin(q), R * math.sin(q)) for q in a], ce, n=64, M=M)
    a = np.linspace(a0 + .04, math.pi - .01, 30)
    y.donel([(.93 * R * math.cos(q), .93 * R * math.sin(q), .93 * R * math.sin(q)) for q in a], ic, n=48, M=M)
    rp, zp = R * math.sin(a0), R * math.cos(a0)
    t = np.linspace(0, TAU, 65)
    for rr, k, m in ((rp * 1.03, .048 * R, ko), (rp * .94, .020 * R, m_altin())):
        y.boru(np.stack([rr * np.cos(t), rr * np.sin(t), 0 * t + zp], -1), k, m, n=12, M=M)
    for i in range(14):
        q = TAU * i / 14
        y.kure(.026 * R, m_altin(), c=(rp * 1.10 * math.cos(q), rp * 1.10 * math.sin(q), zp + .030 * R), nu=8, nv=12, M=M)
    r = np.random.default_rng(2)
    for i in range(16):                                          # içerideki gösterge ışıkları
        q, w = r.uniform(.15, .85), r.uniform(0, TAU)
        p = np.array([.88 * R * math.sin(q) * math.cos(w), .88 * R * math.sin(q) * math.sin(w), -.88 * R * math.cos(q)])
        y.kure(.018 * R, m_isik("gosterge" + str(i % 3), ("#FF5A4A", "#FFD23C", "#5AF0A0")[i % 3], 2.2), c=tuple(p), nu=6, nv=9, M=M)
    return y.nesne("kabin", 40)


# ---------------------------------------------------------------- basınç
class Varil:
    """Basınçla buruşan sac varil: ayarla(k) k=0 sağlam, 1 ezik. Merkezi orijinde."""

    def __init__(self, r=.30, h=.86, renk="#F0572A"):
        self.r, self.h = r, h
        r_ = np.random.default_rng(8)
        self.f = r_.uniform(0, TAU, 6)
        self.th, self.z = np.linspace(0, TAU, 72, endpoint=False), np.r_[np.linspace(0, 1, 46)]
        y = Yapi()
        m = malzeme("varil" + renk, srgb(renk), .34, metal=.25, kat=.4, leke=.12, leke_olcek=6)
        y.izgara(self._nokta(0), m, kv=True, kapak=True)
        self.o = y.nesne("varil", 35)

    def _nokta(self, k):
        T, Z = np.meshgrid(self.th, self.z)
        f = self.f
        lob = np.abs(np.sin(2.5 * T + f[0] + 1.8 * np.sin(5 * Z + f[1]))) ** 1.5
        kir = .5 + .5 * np.sin(3 * T + 9 * Z + f[2]) * np.sin(13 * Z + f[3])
        orta = np.sin(math.pi * np.clip(Z, 0, 1)) ** .5
        R = self.r * (1 - k * orta * (.18 + .50 * lob + .14 * kir))
        for c in (0, .333, .667, 1):                             # fıçı çemberleri
            R = R + self.r * .055 * np.exp(-((Z - c) / .016) ** 2)
        H = self.h * (1 - .30 * k)
        x, y_ = R * np.cos(T), R * np.sin(T) * (1 - .22 * k)
        eg = k * .10 * self.r * np.sin(6 * Z + f[4])
        return np.stack([x + eg, y_, H * (Z - .5) + k * .035 * np.sin(3 * T + f[5]) * orta], -1)

    def ayarla(self, k):
        P = self._nokta(k)
        V = np.concatenate([P.reshape(-1, 3), P[0].mean(0)[None], P[-1].mean(0)[None]])
        self.o.data.vertices.foreach_set("co", V.astype(np.float32).ravel())
        self.o.data.update()


class Gosterge:
    """Yuvarlak basınç göstergesi (mariana_cizim.manometre): ayarla(0-1)."""

    def __init__(self, r=.22):
        self.kok = kok("gosterge")
        y = Yapi()
        a, q = np.linspace(0, TAU, 65), np.linspace(1e-4, 1, 3)
        y.izgara(np.stack([np.stack([r * k * np.cos(a), 0 * a, r * k * np.sin(a)], -1) for k in q]), m_resim("manometre", .4, isima=.25, kat=.6))
        me = y.mesh("kadran", 0)
        uv = np.zeros(len(me.uv_layers[0].uv) * 2, np.float32)
        ko = np.zeros(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", ko)
        li = np.zeros(len(me.loops), np.int32)
        me.loops.foreach_get("vertex_index", li)
        ko = ko.reshape(-1, 3)[li]
        uv[0::2], uv[1::2] = .5 + ko[:, 0] / (2 * r), .5 + ko[:, 2] / (2 * r)
        me.uv_layers[0].uv.foreach_set("vector", uv)
        ekle(bpy.data.objects.new("kadran", me)).parent = self.kok
        y = Yapi()
        y.boru(np.stack([1.02 * r * np.cos(a), 0 * a, 1.02 * r * np.sin(a)], -1), .075 * r, m_altin(), n=14)
        y.donel([(-.10 * r, r, r), (-.02 * r, 1.02 * r, 1.02 * r)], malzeme("gosterge_arka", srgb("#3A4250"), .5), n=48, M=rot("X", math.pi / 2), kapak=True)
        y.nesne("cerceve", 50).parent = self.kok
        y = Yapi()
        ib = m_plastik("ibre", "#C2201A", .3, isima=.2)
        y.ucgen(np.array([[-.045, -.05, -.12], [.045, -.05, -.12], [.010, -.05, .70], [-.010, -.05, .70]]) * r, [[0, 1, 2], [0, 2, 3]], ib)
        y.kure((.085 * r, .05 * r, .085 * r), m_altin(), c=(0, -.05 * r, 0), nu=8, nv=16)
        self.ibre = y.nesne("ibre", 50)
        self.ibre.parent = self.kok

    def ayarla(self, q):
        self.ibre.rotation_euler.y = math.radians(-135 + 270 * q)


def ok_mesh(renk="#FF4B3E", L=.26, r=.045):
    """+X'e bakan kalın ok; ucu orijinde."""
    y = Yapi()
    y.donel([(-L, r * .55, r * .55), (-.42 * L, r * .55, r * .55), (-.42 * L, r * 1.25, r * 1.25), (0, .001, .001)], m_plastik("basinc_ok" + renk, renk, .35, isima=.35), n=24, M=rot("Y", math.pi / 2), kapak=True)
    return y.mesh("ok", 30)


# ---------------------------------------------------------------- kılıklar: yuzlu(ek=...)
def dagci_takimi(renk="#E8452C", gozluk=True):
    """Kapüşon, şişme mont boğumları, sırt çantası, alna kaldırılmış kar gözlüğü."""
    def ek(y, G, B):
        mo, ko, sr = kumas(renk, .6), kumas("#FFFFFF", .8), kumas("#2456B8", .7)
        for z, a, b in ((1.40, .188, .222), (1.31, .196, .228), (1.22, .200, .230), (1.13, .198, .228), (1.04, .192, .222)):
            halka(y, a, b, z, .034, mo, n=40, m=9, M=G, basik=1.25)
        y.kutu((-.36, -.17, 1.02), (-.15, .17, 1.52), sr, .05, M=G)
        y.donel([(-.16, .060, .060), (.16, .060, .060)], kumas("#FFC93C", .7), n=20, M=G @ tas(-.25, 0, 1.58) @ rot("X", math.pi / 2), kapak=True)
        for s in (1, -1):
            y.boru(_ara([(-.15, .10 * s, 1.49), (.02, .115 * s, 1.52), (.165, .105 * s, 1.38), (.205, .10 * s, 1.20)], 5), .020, sr, n=9, M=G, basik=.6)
        a = np.linspace(-math.pi, math.pi, 41)                   # kapüşon: yüzü açık bırakır
        P = []
        for q in np.linspace(0, 1, 12):
            f = 1.14 + (math.pi - 1.15) * q
            P.append(np.stack([np.cos(f) + 0 * a, np.sin(f) * np.sin(a), np.sin(f) * np.cos(a)], -1) * [.132, .118, .160])
        y.izgara(np.array(P), mo, M=B @ tas(.004, 0, 1.672))
        f = 1.14
        y.boru(np.stack([np.cos(f) + 0 * a, np.sin(f) * np.sin(a), np.sin(f) * np.cos(a)], -1) * [.132, .118, .160], .020, ko, n=10, M=B @ tas(.004, 0, 1.672))
        if gozluk:
            b = np.linspace(-.80, .80, 15)
            y.izgara(np.stack([np.stack([.128 * np.cos(b) * k, .128 * np.sin(b), 0 * b + z], -1) for z, k in ((1.752, 1.0), (1.772, 1.03), (1.794, .96))]), malzeme("kar_gozlugu", srgb("#FF9A2E"), .08, metal=.4, kat=1.0), M=B @ tas(.004, 0, 0))
            for z in (1.750, 1.796):
                y.boru(np.stack([.130 * np.cos(b) * (1 if z < 1.77 else .95), .130 * np.sin(b), 0 * b + z], -1), .0065, malzeme("gozluk_cerceve", srgb("#22252E"), .4), n=8, M=B @ tas(.004, 0, 0))
    return ek


def dalgic_takimi(renk="#E8452C"):
    """Dağcı takımı + dalış maskesi ve şnorkel (dağın tepesi suyun altında kalınca)."""
    alt = dagci_takimi(renk, False)

    def ek(y, G, B):
        alt(y, G, B)
        la = malzeme("maske", srgb("#1B1F2A"), .4, kat=.5)
        t = np.linspace(0, TAU, 49)
        e = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .55 * .086, np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .62 * .049
        P = np.stack([.128 - 2.6 * e[0] ** 2, e[0], 1.692 + e[1]], -1)
        y.boru(P, .0125, la, n=10, M=B)
        y.boru(np.array([[.121, .086, 1.692], [.02, .128, 1.70], [-.10, .09, 1.71]]), .010, la, n=8, M=B, basik=1.6)
        y.boru(np.array([[.121, -.086, 1.692], [.02, -.128, 1.70], [-.10, -.09, 1.71]]), .010, la, n=8, M=B, basik=1.6)
        sn = m_plastik("snorkel", "#FFC93C", .35, isima=.1)
        y.boru(_ara([(.118, -.030, 1.598), (.128, -.088, 1.590), (.080, -.142, 1.640), (.030, -.150, 1.75), (.010, -.150, 1.90)], 6), .0125, sn, n=12, M=B)
        y.donel([(1.88, .016, .016), (1.93, .016, .016)], m_plastik("snorkel_u", "#E2231A", .35, isima=.1), n=14, M=B @ tas(.010, -.150, 0), kapak=True)
    return ek


def bulutlar(liste, renk="#FFFFFF", isima=.35, tohum=3):
    """liste: [(x, y, z, boy)]"""
    y, r, m = Yapi(), np.random.default_rng(tohum), malzeme("bulut" + renk, srgb(renk), 1.0, isima=isima)
    for x, yy, z, b in liste:
        for i in range(6):
            q = (i - 2.5) / 2.5
            y.kure((b * r.uniform(.42, .62) * (1.1 - .45 * abs(q)), b * .36, b * r.uniform(.28, .40) * (1.15 - .5 * abs(q))), m, c=(x + q * b * .95, yy + r.uniform(-.1, .1) * b, z + r.uniform(-.05, .10) * b), nu=9, nv=16)
    return y.nesne("bulutlar", 60)


def derinlik_cubugu(S=.10, x=-.66, y0=-.05, alt=11, boy=.075):
    """Kesit yanındaki derinlik cetveli: 1 km = S birim, etiketler her 2 km'de."""
    k = kok("cubuk")
    y, ak, kr = Yapi(), m_plastik("cubuk_ak", "#FFFFFF", .4, isima=.35), m_plastik("cubuk_kr", "#E2231A", .4, isima=.35)
    for i in range(alt):
        y.donel([(-S * (i + 1), .016, .016), (-S * i, .016, .016)], kr if i % 2 == 0 else ak, n=16, kapak=True)
    y.nesne("cubuk", 40).parent = k
    for i in range(0, alt, 2):
        o = yazi3(str(i), boy, ak, .010, .0015, kenar=m_plastik("cubuk_kenar", "#10233F", .5))
        o.parent, o.location = k, (.085, 0, -S * i)
        z = Yapi()
        z.kutu((-.004, -.006, -.004), (.040, .006, .004), ak, .001)
        z = z.nesne("cizgi", 0)
        z.parent, z.location = k, (0, 0, -S * i)
    k.location = (x, y0, 0)
    return k
