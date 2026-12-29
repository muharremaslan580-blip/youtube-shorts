"""İç mekân ve gizem sahneleri için hazır varlıklar: el yazması kitap, mum, kütüphane, kukuletalı kâtip, takım elbiseli adam,
uydurma bitkiler, havada uçan parlak harfler, şifre makinesi."""
import math
import os

import bpy
import numpy as np

from el_yazmasi import KLASOR, kelime_yollari
from varlik import Kumas, _ara, _dag, _kol, halka
from yapi import (TAU, Yapi, ekle, m_altin, m_celik, m_deri, m_halat, m_tahta, m_ten, malzeme, rot, sis, srgb, tas, _dugum, _gurultu,
                  _karisim, _mat, _rampa)

EN, BOY = 0.22, 0.30        # sayfa eni ve boyu


def yumusat(p):
    p = np.clip(p, 0, 1)
    return p * p * (3 - 2 * p)


# ---------------------------------------------------------------- hava ve ışık
def oda_havasi(renk="#4A5878", guc=0.45, sis_renk="#1B1512", yogunluk=0.05, encok=0.8):
    """Pencere dışı yok: her yönden gelen loş ortam ışığı ve uzakları karartan sis."""
    w = bpy.data.worlds.new("oda")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background") or _dugum(w.node_tree, "ShaderNodeBackground")
    if not any(n.type == "OUTPUT_WORLD" for n in w.node_tree.nodes):
        w.node_tree.links.new(bg.outputs[0], _dugum(w.node_tree, "ShaderNodeOutputWorld").inputs[0])
    bg.inputs["Color"].default_value, bg.inputs["Strength"].default_value = srgb(renk), guc
    w.cycles.sampling_method = "NONE"
    sis(srgb(sis_renk), yogunluk, 1.0, encok)


def lamba(yer, guc, renk="#FFB25E", r=0.04):
    l = bpy.data.lights.new("lamba", "POINT")
    l.energy, l.shadow_soft_size, l.color = guc, r, srgb(renk)[:3]
    o = ekle(bpy.data.objects.new("lamba", l))
    o.location = yer
    return o


def spot(yer, hedef, guc, aci=50, yum=0.6, renk="#FFFFFF", r=0.08):
    from mathutils import Vector
    l = bpy.data.lights.new("spot", "SPOT")
    l.energy, l.shadow_soft_size, l.color, l.spot_size, l.spot_blend = guc, r, srgb(renk)[:3], math.radians(aci), yum
    o = ekle(bpy.data.objects.new("spot", l))
    o.location = yer
    o.rotation_euler = (Vector(hedef) - Vector(yer)).to_track_quat("-Z", "Y").to_euler()
    return o


def m_isik(ad, renk, guc):
    return malzeme(ad, srgb(renk), 0.5, isima=guc)


def m_huzme(ad, renk, guc, us=1.5):
    """Işık huzmesi: arkasını örtmeyen, yalnız ışık ekleyen yüzey. UV.x kaynaktan uca, UV.y enine."""
    from yapi import MAT
    if ad in MAT:
        return MAT[ad]
    m = bpy.data.materials.new(ad)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    sx = _dugum(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(_dugum(nt, "ShaderNodeTexCoord").outputs["UV"], sx.inputs[0])
    boyuna = _mat(nt, "POWER", _mat(nt, "SUBTRACT", 1.0, sx.outputs[0], clamp=True), us)
    enine = _mat(nt, "POWER", _mat(nt, "SINE", _mat(nt, "MULTIPLY", sx.outputs[1], math.pi), clamp=True), 1.6)
    em, tr, ad_, out = (_dugum(nt, "ShaderNode" + k) for k in ("Emission", "BsdfTransparent", "AddShader", "OutputMaterial"))
    em.inputs["Color"].default_value = srgb(renk)
    nt.links.new(_mat(nt, "MULTIPLY", _mat(nt, "MULTIPLY", boyuna, enine), guc), em.inputs["Strength"])
    nt.links.new(em.outputs[0], ad_.inputs[0])
    nt.links.new(tr.outputs[0], ad_.inputs[1])
    nt.links.new(ad_.outputs[0], out.inputs["Surface"])
    m.cycles.emission_sampling = "NONE"
    MAT[ad] = m
    return m


def _yalniz_kamera(o):
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    return o


def huzme(p0, p1, w0, w1, mat, yan=(1, 0, 0)):
    """p0'dan p1'e genişleyen ışık şeridi."""
    p0, p1, yan = (np.asarray(k, float) for k in (p0, p1, yan))
    u = np.linspace(0, 1, 8)[:, None, None]
    v = np.linspace(-1, 1, 9)[None, :, None]
    y = Yapi()
    y.izgara(p0 + (p1 - p0) * u + yan * v * (w0 + (w1 - w0) * u) / 2, mat)
    return _yalniz_kamera(y.nesne("huzme", 0))


def huzme_koni(tepe, boy, r0, r1, mat):
    """Lambadan aşağı inen ışık konisi."""
    y = Yapi()
    y.donel([(-boy * q, r0 + (r1 - r0) * q, r0 + (r1 - r0) * q) for q in np.linspace(0, 1, 8)], mat, n=40)
    me = y.mesh("koni", 0)
    uv = me.uv_layers[0].uv
    a = np.zeros(len(uv) * 2, np.float32)
    uv.foreach_get("vector", a)
    a[1::2] = 0.5                 # koni çevresinde koyulaşma olmasın
    uv.foreach_set("vector", a)
    o = _yalniz_kamera(ekle(bpy.data.objects.new("koni", me)))
    o.location = tepe
    return o


# ---------------------------------------------------------------- kitap
def _resim(ad):
    return bpy.data.images.get(ad + ".png") or bpy.data.images.load(os.path.join(KLASOR, ad + ".png"))


def m_sayfa(ad, arka=None, parla=None):
    """Sayfa resmi (ya da hazır malzeme). arka: yaprağın öteki yüzü. parla=(maske, güç): mürekkep üzerinde gezen ışık dalgası (DALGA düğümü)."""
    if not isinstance(ad, str):
        return ad
    def kur(nt, b, tc):
        t = _dugum(nt, "ShaderNodeTexImage", image=_resim(ad))
        nt.links.new(tc.outputs["UV"], t.inputs[0])
        renk = t.outputs[0]
        if arka:
            sx, cb = _dugum(nt, "ShaderNodeSeparateXYZ"), _dugum(nt, "ShaderNodeCombineXYZ")
            nt.links.new(tc.outputs["UV"], sx.inputs[0])
            nt.links.new(_mat(nt, "SUBTRACT", 1.0, sx.outputs[0]), cb.inputs[0])
            nt.links.new(sx.outputs[1], cb.inputs[1])
            t2 = _dugum(nt, "ShaderNodeTexImage", image=_resim(arka))
            nt.links.new(cb.outputs[0], t2.inputs[0])
            renk = _karisim(nt, _dugum(nt, "ShaderNodeNewGeometry").outputs["Backfacing"], renk, t2.outputs[0])
        nt.links.new(renk, b.inputs["Base Color"])
        if parla:
            im = _resim(parla[0])
            im.colorspace_settings.name = "Non-Color"
            m = _dugum(nt, "ShaderNodeTexImage", image=im)
            nt.links.new(tc.outputs["UV"], m.inputs[0])
            sx = _dugum(nt, "ShaderNodeSeparateXYZ")
            nt.links.new(tc.outputs["UV"], sx.inputs[0])
            yer = _mat(nt, "ADD", sx.outputs[0], _mat(nt, "MULTIPLY", _mat(nt, "SUBTRACT", 1.0, sx.outputs[1]), 0.9))
            dal = _dugum(nt, "ShaderNodeValue", name="DALGA")
            f = _mat(nt, "SUBTRACT", 1.0, _mat(nt, "DIVIDE", _mat(nt, "SUBTRACT", yer, dal.outputs[0]), 0.10), clamp=True)     # dalganın geçtiği yer yanık kalır
            b.inputs["Emission Color"].default_value = srgb("#FFB02E")
            nt.links.new(_mat(nt, "MULTIPLY", _mat(nt, "MULTIPLY", m.outputs[0], f), parla[1]), b.inputs["Emission Strength"])
    return malzeme(f"sayfa_{ad}_{arka}_{bool(parla)}", puruz=0.75, saydam=0.12 if arka else 0.0, kur=kur)


def m_yaprak_kenar():
    """Kitabın kenarında üst üste yapraklar (UV.y kalınlık boyunca)."""
    def kur(nt, b, tc):
        sx = _dugum(nt, "ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["UV"], sx.inputs[0])
        g = _gurultu(nt, tc.outputs["Object"], 14)
        s = _mat(nt, "SINE", _mat(nt, "ADD", _mat(nt, "MULTIPLY", sx.outputs[1], 110.0), _mat(nt, "MULTIPLY", g, 5.0)))
        nt.links.new(_rampa(nt, _mat(nt, "ADD", _mat(nt, "MULTIPLY", s, 0.35), 0.5), [(0.12, srgb("#7E6440")), (0.45, srgb("#C9B283")), (0.9, srgb("#EADBB4"))]), b.inputs["Base Color"])
    return malzeme("yaprak_kenar", puruz=0.85, kur=kur)


def m_kapak():
    return malzeme("kapak", srgb("#94683C"), 0.55, leke=0.45, leke_olcek=14, kabart=(60, 0.35))


def profil(s, k):
    """Açık kitabın sayfa eğrisi: sırttan (s=0) dışa."""
    s = np.asarray(s, float)
    return k * (1 - np.exp(-s / 0.06)) * (1 - 0.14 * s ** 2) + 0.008 * np.sin(math.pi * s)


class Kitap:
    """Açık el yazması. Sırt Y ekseninde, sayfa yukarısı +Y, sağ sayfa +X."""

    def __init__(self, sol="yazi", sag="mavi", kl=0.024, kr=0.024, parla=None, olcek=1.0):
        self.kl, self.kr = kl, kr
        y = Yapi()
        kapak, kenar = m_kapak(), m_yaprak_kenar()
        for s in (-1, 1):
            y.kutu((0, -BOY / 2 - .008, -.007), (s * (EN + .012), BOY / 2 + .008, -.001), kapak, .003)
        y.kutu((-.020, -BOY / 2 - .008, -.010), (.020, BOY / 2 + .008, -.002), kapak, .003)
        s, yy, zz = np.linspace(0, 1, 30), np.linspace(-BOY / 2, BOY / 2, 8), np.linspace(0, 1, 5)
        for yon, k, ad in ((1, kr, sag), (-1, kl, sol)):
            S = s if yon > 0 else s[::-1]
            P = np.zeros((30, 8, 3))
            P[..., 0], P[..., 1], P[..., 2] = (yon * EN * S)[:, None], yy[None], profil(S, k)[:, None]
            y.izgara(P, m_sayfa(ad, parla=parla if parla and yon == parla[2] else None))
            Q = np.zeros((8, 5, 3))
            Q[..., 0], Q[..., 1], Q[..., 2] = yon * EN * (1 + .02 * (1 - zz))[None], yy[:, None], profil(1, k) * zz[None]
            y.izgara(Q, kenar)
            for e in (-1, 1):
                Q = np.zeros((30, 5, 3))
                Q[..., 0], Q[..., 1], Q[..., 2] = (yon * EN * s)[:, None], e * BOY / 2, profil(s, k)[:, None] * zz[None]
                y.izgara(Q, kenar)
        self.o = y.nesne("kitap", 40)
        self.o.scale = (olcek,) * 3
        self.yapraklar = []

    def yaprak(self, on, arka, bas, sure, kivrim=1.25):
        """bas saniyesinde kalkıp sure saniyede sağdan sola dönen yaprak. Önce dönecek olanı önce ekle."""
        n, sira = 22, len(self.yapraklar)
        sag, sol = .0010 + .0004 * max(0, 18 - sira), .0010 + .0004 * sira       # sağda ilk dönecek üstte, solda son dönen üstte

        def fn(u, v, t):
            p = float(np.clip((t - bas) / sure, 0, 1))
            e = float(yumusat(p))
            s = np.linspace(0, 1, n)
            egim = lambda k: np.arctan(np.gradient(profil(s, k), s) / EN)
            a = egim(self.kr) * (1 - e) + (math.pi - egim(self.kl)) * e
            a = a[:, None] - math.sin(math.pi * p) * (kivrim * (s[:, None] - .15) + .22 * (v - .5) * s[:, None])
            dx, dz = np.cos(a), np.sin(a)
            x, z = np.zeros_like(a), np.zeros_like(a)
            x[1:], z[1:] = np.cumsum((dx[1:] + dx[:-1]) / 2, 0) * EN / (n - 1), np.cumsum((dz[1:] + dz[:-1]) / 2, 0) * EN / (n - 1)
            taban = np.where(x >= 0, profil(np.clip(x / EN, 0, 1), self.kr) + sag, profil(np.clip(-x / EN, 0, 1), self.kl) + sol)
            return np.stack([x, (v - .5) * BOY * .995, np.maximum(z, taban)], -1)        # duran sayfanın içine girmesin
        k = Kumas("yaprak", fn, n, 8, m_sayfa(on, arka))
        k.o.parent = self.o
        self.yapraklar.append(k)
        return k

    def ayarla(self, t):
        for k in self.yapraklar:
            k.ayarla(t)


def kapali_kitap(en, boy, kalin, renk):
    """Yatay duran kapalı eski kitap; sırtı -X'te."""
    y = Yapi()
    d = m_deri("cilt" + renk, renk)
    y.kutu((-en / 2 + .006, -boy / 2 + .006, .004), (en / 2 - .008, boy / 2 - .006, kalin - .004), malzeme("blok", srgb("#D8C596"), .9, leke=.35, leke_olcek=30), .001)
    for a, b in ((0, .005), (kalin - .005, kalin)):
        y.kutu((-en / 2, -boy / 2, a), (en / 2, boy / 2, b), d, .002)
    th = np.linspace(math.pi / 2, 3 * math.pi / 2, 9)
    P = np.stack([np.stack([-en / 2 + .010 + kalin * .42 * np.cos(th), np.full(9, q), kalin / 2 + kalin / 2 * np.sin(th)], -1) for q in (-boy / 2, boy / 2)])
    y.izgara(P, d)
    for q in (-.30, 0, .30):
        P = np.stack([np.stack([-en / 2 + .010 + (kalin * .42 + .003) * np.cos(th), np.full(9, q * boy + e), kalin / 2 + (kalin / 2 + .002) * np.sin(th)], -1) for e in (-.006, .006)])
        y.izgara(P, m_altin())
    return y.mesh("kapali_kitap", 40)


# ---------------------------------------------------------------- mum, hokka, kalem
class Mum:
    def __init__(self, yer, boy=0.16, guc=6.0, r=0.021, faz=0.0, samdan=0.0):
        """samdan>0: o boyda pirinç şamdan üstünde."""
        self.guc, self.faz = guc, faz

        def kur(nt, b, tc):
            sx = _dugum(nt, "ShaderNodeSeparateXYZ")
            nt.links.new(tc.outputs["UV"], sx.inputs[0])
            b.inputs["Emission Color"].default_value = srgb("#FFA64A")
            nt.links.new(_mat(nt, "MULTIPLY", _mat(nt, "POWER", sx.outputs[0], 3.0), 0.9), b.inputs["Emission Strength"])
        w, al = malzeme("balmumu", srgb("#F2E2BD"), 0.42, kur=kur), m_altin()
        y = Yapi()
        r_ = np.random.default_rng(int(faz * 100) + 3)
        y.donel([(0, r * 1.10, r * 1.10), (boy * .5, r * 1.02, r * 1.02), (boy * .9, r, r), (boy, r * .93, r * .93), (boy - .003, r * .72, r * .72), (boy - .007, .001, .001)], w, n=22, M=tas(0, 0, samdan))
        for _ in range(6):
            a, L = r_.random() * TAU, boy * r_.uniform(.18, .62)
            c, s = math.cos(a) * r * 1.0, math.sin(a) * r * 1.0
            y.boru(np.array([[c * .9, s * .9, boy - .001], [c, s, boy - L * .4], [c * 1.05, s * 1.05, boy - L * .9], [c * 1.05, s * 1.05, boy - L]]), [.0035, .0035, .0050, .0022], w, n=7, M=tas(0, 0, samdan))
        y.boru(np.array([[0, 0, boy - .008], [.0008, 0, boy + .006], [.002, 0, boy + .014]]), .0014, malzeme("fitil", srgb("#1A1310"), .9), n=6, M=tas(0, 0, samdan))
        if samdan:
            y.donel([(0, .062, .062), (.008, .060, .060), (.016, .024, .024), (samdan * .35, .011, .011), (samdan * .5, .021, .021), (samdan * .65, .011, .011),
                     (samdan - .02, .014, .014), (samdan - .008, .040, .040), (samdan, .042, .042), (samdan + .002, .001, .001)], al, n=28)
        else:
            y.donel([(0, .050, .050), (.004, .055, .055), (.010, .060, .060), (.007, .050, .050), (.004, .001, .001)], al, n=28)
        o = y.nesne("mum", 60)
        o.location = yer
        z = yer[2] + samdan + boy + .010
        a = Yapi()
        a.donel([(0, .001, .001), (.004, .0062, .0062), (.013, .0092, .0092), (.024, .0074, .0074), (.036, .0042, .0042), (.050, .0014, .0014), (.056, .0002, .0002)], m_isik("alev", "#FFB84A", 16), n=14)
        self.alev = _yalniz_kamera(a.nesne("alev", 80))
        self.alev.location = (yer[0], yer[1], z)
        self.l = lamba((yer[0], yer[1], z + .035), guc, "#FFB268", .03) if guc else None

    def ayarla(self, t):
        f, q = self.faz, t * 1.0
        d = .10 * math.sin(q * 11.3 + f) + .07 * math.sin(q * 17.9 + 2.3 * f) + .04 * math.sin(q * 29 + f)
        self.alev.scale = (1.15 - .3 * d, 1.15 - .3 * d, 1.25 + 1.1 * d)
        self.alev.rotation_euler = (.07 * math.sin(q * 5.1 + f), .07 * math.sin(q * 6.3 + 1.7 * f), 0)
        if self.l:
            self.l.data.energy = self.guc * (1 + .7 * d)


def hokka():
    y = Yapi()
    c = malzeme("hokka", srgb("#20303C"), .12, kat=1.0)
    y.donel([(0, .030, .030), (.004, .034, .034), (.030, .033, .033), (.042, .020, .020), (.050, .017, .017), (.056, .021, .021), (.058, .015, .015), (.052, .001, .001)], c, n=28)
    return y.mesh("hokka", 50)


def kalem(boy=0.27):
    """Tüy kalem: ucu orijinde, +Z yönünde."""
    y = Yapi()
    t = np.linspace(0, 1, 26)
    orta = np.stack([.035 * t ** 2, 0 * t, boy * t], -1)
    y.boru(orta, _dag([.0012, .0032, .0026, .0010], 26), malzeme("tuy_sap", srgb("#E9DFC4"), .4), n=7)
    g = np.where(t < .28, 0, np.sin(math.pi * np.clip((t - .28) / .72, 0, 1) ** .62) ** .75) * .026
    v = np.linspace(-1, 1, 9)
    P = np.stack([orta[:, None, 0] - .25 * np.abs(v) * g[:, None], v * g[:, None] * np.where(v > 0, 1.0, .62), orta[:, None, 2] - .022 * np.abs(v) * (g[:, None] > 0)], -1)
    y.izgara(P, malzeme("tuy", srgb("#F6F1E6"), .8, saydam=.3))
    return y.mesh("kalem", 60)


def buyutec():
    """Büyüteç nesnesi: camın ortası orijinde, sap -X yönünde."""
    y = Yapi()
    halka(y, .045, .045, 0, .005, m_altin(), n=40, m=8)
    y.boru(np.array([[-.050, 0, 0], [-.09, 0, 0], [-.155, 0, 0]]), [.006, .009, .0075], m_deri("sap_koyu", "#3A1D10"), n=10)
    o = y.nesne("buyutec", 60)
    c = Yapi()
    c.donel([(0, .043, .043), (.002, .001, .001)], m_huzme("mercek", "#DDEBFF", .16, .01), n=30)
    _yalniz_kamera(c.nesne("mercek", 0)).parent = o
    return o


# ---------------------------------------------------------------- oda
RENKLER = ("#6B2A22", "#2F4A3A", "#2C3E5C", "#7A5426", "#4A2C4A", "#8A6A3A", "#3A2A20", "#5B1E2C")


def kitaplik(en=1.9, raf=10, tohum=0, derin=0.28, yuk=0.36):
    """Ön yüzü -Y'ye bakan, kitap dolu raflar."""
    y, r = Yapi(), np.random.default_rng(tohum)
    ah, al = m_tahta("raf", "#7E5230", "#3B2212"), m_altin()
    H = raf * yuk
    y.kutu((-en / 2, derin - .02, 0), (en / 2, derin, H), ah, .004)
    for x in (-en / 2 - .045, en / 2):
        y.kutu((x, -.02, 0), (x + .045, derin, H + .06), ah, .006)
    for i in range(raf + 1):
        y.kutu((-en / 2, 0, i * yuk - .014), (en / 2, derin, i * yuk + .014), ah, .004)
    mat = [malzeme("cilt_" + k, srgb(k), .55, leke=.25, leke_olcek=8) for k in RENKLER]
    for i in range(raf):
        x, z = -en / 2 + .01, i * yuk + .014
        while True:
            w, h = r.uniform(.024, .062), r.uniform(.60, .90) * (yuk - .03)
            if x + w > en / 2 - .01:
                break
            if r.random() < .06:
                x += r.uniform(.04, .10)
                continue
            m, on = mat[r.integers(len(mat))], r.uniform(.02, .06)
            y.kutu((x, on, z), (x + w - .002, on + .20, z + h), m, .005)
            if r.random() < .5:
                for q in (.16, .80):
                    y.kutu((x - .0006, on - .0016, z + h * q), (x + w - .0014, on + .02, z + h * q + .007), al, .001)
            x += w
    return y.mesh("kitaplik", 30)


def m_tas(ad="tas", renk="#847A6B"):
    return malzeme(ad, srgb(renk), .9, leke=.45, leke_olcek=1.6, kabart=(5, .6))


def pencere(en=1.15, duz=1.5, guc=1.6, renk="#8DB4FF"):
    """Sivri kemerli, kurşun çerçeveli pencere. Alt ortası orijinde, -Y'ye bakar."""
    def kur(nt, b, tc):
        sx = _dugum(nt, "ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Object"], sx.inputs[0])
        u, v = _mat(nt, "MULTIPLY", sx.outputs[0], 7.0), _mat(nt, "MULTIPLY", sx.outputs[2], 5.0)
        a = _mat(nt, "ABSOLUTE", _mat(nt, "SUBTRACT", _mat(nt, "FRACT", _mat(nt, "ADD", u, v)), .5))
        c = _mat(nt, "ABSOLUTE", _mat(nt, "SUBTRACT", _mat(nt, "FRACT", _mat(nt, "SUBTRACT", u, v)), .5))
        cam = _mat(nt, "LESS_THAN", _mat(nt, "MAXIMUM", a, c), .44)
        g = _gurultu(nt, tc.outputs["Object"], 1.3)
        nt.links.new(_mat(nt, "MULTIPLY", _mat(nt, "ADD", _mat(nt, "MULTIPLY", cam, .94), .06), _mat(nt, "MULTIPLY", _mat(nt, "ADD", g, .25), guc)), b.inputs["Emission Strength"])
        b.inputs["Emission Color"].default_value = srgb(renk)
    cam, tas_ = malzeme("vitray" + renk, srgb("#0A0E18"), .3, kur=kur), m_tas("pervaz", "#8E8474")
    w = en / 2
    a = np.radians(np.linspace(180, 120, 14))
    sol = np.stack([w + en * np.cos(a), duz + en * np.sin(a)], -1)
    dis = np.vstack([[(-w, 0)], sol, (sol * [-1, 1])[::-1][1:], [(w, 0)]])
    y = Yapi()
    n = len(dis)
    V = np.vstack([[0, 0, duz * .6], np.stack([dis[:, 0], 0 * dis[:, 0], dis[:, 1]], -1)])
    y.ucgen(V, [(0, i + 2, i + 1) for i in range(n - 1)] + [(0, 1, n)], cam)
    for r, d in ((.085, -.02), (.045, -.09)):
        P = np.vstack([dis * [1, 1] + (0, 0)])
        y.boru(np.stack([P[:, 0] * (1 + r / w), np.full(n, d), P[:, 1]], -1), r, tas_, n=10)
    y.kutu((-w - .16, -.16, -.12), (w + .16, .02, .0), tas_, .02)
    y.boru(np.array([[0, -.02, 0], [0, -.02, duz * .7], [0, -.02, duz + en * .84]]), .026, tas_, n=8)
    for z in (duz * .34, duz * .68, duz):
        y.boru(np.array([[-w, -.02, z], [0, -.02, z], [w, -.02, z]]), .016, tas_, n=8)
    return y.mesh("pencere", 50)


def duzlem(ad, x, y_, z, mat, uv=(1, 1)):
    """Eksenlere paralel düzlem; sabit eksen tek sayı verilir."""
    k = [np.atleast_1d(np.asarray(q, float)) for q in (x, y_, z)]
    s = [i for i in range(3) if len(k[i]) == 2]
    P = np.zeros((2, 2, 3))
    for i in range(3):
        P[..., i] = k[i][0]
    P[..., s[0]], P[..., s[1]] = k[s[0]][:, None], k[s[1]][None]
    y = Yapi()
    y.izgara(P, mat, uv=uv)
    return y.nesne(ad, 0)


def kutuphane(guc=1.0, ay="#8DB4FF", cam=1.2, raf_isik="#FFB468"):
    """Gece kütüphanesi: karşıda ay ışıklı kemerli pencere, iki yanında ve kenarlarda raflar."""
    from cekimler import nesne
    duzlem("zemin", (-3.2, 3.2), (-3, 3), 0, m_tahta("zemin", "#80552F", "#3A2111", serit=0, puruz=.5))
    duzlem("duvar", (-3.4, 3.4), 2.9, (0, 5.2), m_tas())
    for i, x in enumerate((-1.78, 1.78)):
        nesne("kitaplik", kitaplik(2.0, 11, 3 + i), (x, 2.55, 0))
    for i, (x, d) in enumerate(((-2.75, math.pi / 2), (2.75, -math.pi / 2))):
        nesne("kitaplik", kitaplik(3.2, 11, 8 + i), (x, .75, 0), d)
    nesne("pencere", pencere(guc=cam, renk=ay), (0, 2.86, 1.05))
    y = Yapi()
    for q in (-1.7, -.2, 1.3):
        y.kutu((-3.2, q, 4.05), (3.2, q + .2, 4.3), m_tahta("kiris", "#5E3C20", "#2A170B"), .02)
    y.nesne("kiris", 30)
    from sahne import alan_isigi
    for x in (-1, 1):
        alan_isigi((x * 1.2, .9, 3.3), (x * 1.8, 2.6, 1.7), 55 * guc, .8, raf_isik)
    alan_isigi((0, 2.5, 2.9), (0, 0, 1.1), 75 * guc, 1.0, ay)


def masa(x0=-.95, x1=.95, y0=-.42, y1=.42, z=.95, on=True):
    y = Yapi()
    ah = m_tahta("masa", "#9C6839", "#4E2C14", puruz=.42, yag=.15)
    n = 5
    b = (y1 - y0) / n
    for i in range(n):
        y.kutu((x0, y0 + i * b + .0015, z - .045), (x1, y0 + (i + 1) * b - .0015, z), ah, .004)
    y.kutu((x0 + .05, y0 + .04, z - .15), (x1 - .05, y0 + .07, z - .045), ah, .004)
    if on:                                   # ön perde: ayaklar görünmesin
        y.kutu((x0 + .08, y0 + .08, .02), (x1 - .08, y0 + .11, z - .1), m_tahta("masa_on", "#6E4524", "#331C0C"), .004)
    return y.nesne("masa", 30)


# ---------------------------------------------------------------- insanlar (yüzleri yok, ileri yön +X)
GV = np.array([(.86, .165, .200), (.95, .155, .195), (1.05, .152, .195), (1.16, .162, .212), (1.28, .168, .232), (1.37, .155, .236), (1.43, .125, .196),
               (1.475, .085, .120), (1.505, .064, .072)])


def kumas(renk, puruz=.85):
    return malzeme("k_" + renk, srgb(renk), puruz, kumas=.12, leke=.18, leke_olcek=5, kabart=(38, .25))


def _bas(y, B, ten):
    ph = np.linspace(.001, math.pi - .001, 20)
    y.donel([(1.665 + .132 * math.cos(p), .102 * math.sin(p) * (1 - .13 * max(0, -math.cos(p))), .086 * math.sin(p) * (1 - .20 * max(0, -math.cos(p)))) for p in ph], ten, n=32, M=B @ tas(.012, 0, 0))


def _eller(y, G, eller, mat, ten, r, manset=None, omuz=(.205, 1.395), parmak=(False, False)):
    """eller: kişinin kendi ekseninde hedefler (gövde eğimi düşülür). Dönen: avuç noktaları."""
    uc, T = [], np.linalg.inv(G)
    for i, yy in enumerate((1, -1)):
        e = (T @ np.array([*eller[i], 1.0]))[:3]
        p = _kol(y, (0, omuz[0] * yy, omuz[1]), e, mat, ten, 18, G, r=r, kutup=(-.3, .6 * yy, -.9), manset=manset)
        y.kure((r[0] * 1.02,) * 3, mat, c=(0, omuz[0] * yy, omuz[1]), nu=10, nv=18, M=G)          # omuz başı yuvarlak olsun
        if parmak[i]:
            S = np.array([0, omuz[0] * yy, omuz[1]])
            f = (e - S) / np.linalg.norm(e - S)
            yan = np.cross(f, [0, 0, 1.0])
            yan /= np.linalg.norm(yan)
            ust = np.cross(yan, f)
            y.kure((.056, .050, .056), ten, c=p - f * .012, nu=10, nv=16, M=G)
            d = f + .22 * ust - .34 * yan * yy        # tam karşıdan değil, hafif yandan: parmak seçilsin
            d /= np.linalg.norm(d)
            b = p + f * .014 + ust * .026
            y.boru(_ara([b, b + d * .060, b + d * .105, b + d * .134], 4), _dag([.0215, .0195, .0180, .0090], 13), ten, n=14, M=G)
            y.kure((.0165, .0165, .0165), ten, c=b + d * .122, nu=8, nv=12, M=G)
            for j in range(3):                    # kıvrılmış öteki parmaklar
                q = p + f * .030 + ust * (-.006 - .025 * j)
                y.boru(np.array([q - yan * .034, q + f * .012, q + yan * .034]), .0160, ten, n=10, M=G)
        uc.append((G @ np.array([*p, 1.0]))[:3])
    return uc


def kesis(eller, egim=.10, bas=(0, .10), parmak=(False, False), renk="#6C4C38", yalniz_v=False):
    """Kukuletalı kâtip: bol kollu cüppe, omuz pelerini, ip kuşak."""
    y, ten, kum = Yapi(), m_ten(), kumas(renk)
    G = tas(0, 0, .9) @ rot("Y", egim) @ tas(0, 0, -.9)
    y.donel([(.03, .30, .30, .16), (.3, .27, .28, .12), (.6, .23, .25, .08), (.9, .185, .215, .03), (1.0, .172, .207, 0)], kum, n=44, kat=1.0, katn=9)
    y.donel([(z, a + .008, b + .010) for z, a, b in GV[1:]], kum, n=44, M=G, kapak=True)
    halka(y, .176, .214, 1.0, .012, m_halat(), n=40, m=8, M=G)
    uc = _eller(y, G, eller, kum, ten, (.098, .098, .092, .098, .112, .128) if not any(parmak) else (.098, .096, .086, .080, .078, .074), parmak=parmak)
    B = G @ tas(0, 0, 1.5) @ rot("Z", bas[0]) @ rot("Y", bas[1]) @ tas(0, 0, -1.5)
    y.boru(np.array([[0, 0, 1.46], [.004, 0, 1.52], [.01, 0, 1.59]]), .055, ten, n=16, M=G)
    _bas(y, B, ten)
    U, A = np.meshgrid(np.linspace(0, 1, 18), np.radians(np.linspace(-58, 238, 44)), indexing="ij")
    k = np.sqrt(np.clip(1 - U ** 2.3 * .985, 0, 1))
    kiv = 1 + .022 * np.sin(5 * A + 2 + 3 * U) * np.clip(U * 3, 0, 1)
    P = np.stack([.150 - .345 * U + .030 * np.sin(A) * (1 - U), .150 * k * kiv * np.cos(A), 1.648 - .045 * U ** 2 + .188 * k * kiv * np.sin(A)], -1)
    y.izgara(P, kum, M=B)
    y.boru(P[0], .014, kum, n=8, M=B)
    y.kure((.055, .135, .165), kumas("#2A1C14"), c=(-.075, 0, 1.625), nu=12, nv=20, M=B)       # içi karanlık, arkadan ışık sızmasın
    y.donel([(1.515, .100, .118), (1.485, .140, .170), (1.42, .188, .250), (1.33, .215, .290), (1.22, .236, .315, .05), (1.165, .242, .325, .08)], kum, n=60, kat=1.0, katn=11, M=G)
    if yalniz_v:
        return np.concatenate(y.V).astype(np.float32), uc
    return y.mesh("kesis", 60), uc


def _sac(y, B, renk, uzun=0.0):
    """Kısa saç; uzun>0: arkada enseye doğru uzar (radyan)."""
    q, A = np.meshgrid(np.linspace(.001, 1, 16), np.linspace(0, TAU, 48, endpoint=False), indexing="ij")
    ph = q * (np.radians(86 - 41 * np.cos(A) + 5 * np.cos(2 * A) + 7 * np.sin(A) * np.maximum(0, np.cos(A))) + uzun * np.clip(-np.cos(A), 0, 1))      # alın açık, yandan ayrık
    g = .017 * (1 - q ** 6) + .0015 + .0030 * np.sin(15 * A + 7 * q + .8 * np.sin(9 * q)) * np.minimum(1, 3 * q)
    P = np.stack([.012 + (.102 + g) * np.sin(ph) * np.cos(A), (.086 + g) * np.sin(ph) * np.sin(A), 1.665 + (.132 + g) * np.cos(ph)], -1)
    y.izgara(P, malzeme("sac" + renk, srgb(renk), .75, leke=.45, leke_olcek=34, kabart=(70, .5)), kv=True, M=B)


def adam(eller, egim=0.0, bas=(0, 0), govde="#2C3242", kol=None, sac="#2B1C12", gozluk="#17171A", sapka=None, kravat="#9E2B2B", papyon=False, parmak=(False, False), yalniz_v=False, fes=None, sakal=None):
    """Takım elbiseli / yelekli adam. kol verilirse kollar o renk gömlek; fes, sakal: renkleri."""
    y, ten = Yapi(), m_ten()
    kum, kk, beyaz = kumas(govde), kumas(kol or govde), kumas("#DDD8CA")
    G = tas(0, 0, .9) @ rot("Y", egim) @ tas(0, 0, -.9)
    y.donel([(.02, .15, .19), (.5, .155, .195), (.93, .16, .20)], kumas("#23242A"), n=30)
    y.donel([tuple(k) for k in GV], kum, n=44, M=G, kapak=True)
    zz = np.linspace(1.10, 1.478, 14)
    rx, ry = np.interp(zz, GV[:, 0], GV[:, 1]) + .005, np.interp(zz, GV[:, 0], GV[:, 2]) + .005
    ac = .05 + .50 * ((zz - 1.10) / .378) ** 1.0
    th = np.linspace(-1, 1, 11)
    P = np.stack([rx[:, None] * np.cos(ac[:, None] * th), ry[:, None] * np.sin(ac[:, None] * th), np.repeat(zz[:, None], 11, 1)], -1)
    y.izgara(P, beyaz, M=G)
    for j in (0, -1):                       # ceket / yelek yakası
        y.boru(P[:, j] * [1.02, 1.04, 1], _dag([.004, .016, .020, .012], 14), kum, n=10, M=G, basik=.6)
    halka(y, .062, .068, 1.497, .013, beyaz, n=30, m=8, M=G, basik=1.5)
    kr = kumas(kravat, .5)
    if papyon:
        for s in (1, -1):
            y.kure((.012, .030, .019), kr, c=(.079, .030 * s, 1.472), nu=8, nv=12, M=G)
        y.kure((.013, .011, .012), kr, c=(.083, 0, 1.472), nu=8, nv=10, M=G)
    else:
        q = np.linspace(0, 1, 12)
        zt = 1.462 - .345 * q
        gx = np.interp(zt, GV[:, 0], GV[:, 1]) + .012
        gw = np.interp(q, [0, .1, .85, 1], [.011, .015, .030, .002])
        y.izgara(np.stack([gx[:, None] - .004 * np.abs([-1, 0, 1]), gw[:, None] * np.array([-1, 0, 1.0]), np.repeat(zt[:, None], 3, 1)], -1), kr, M=G)
        y.kure((.013, .017, .016), kr, c=(.088, 0, 1.468), nu=8, nv=12, M=G)
    uc = _eller(y, G, eller, kk, ten, (.080, .074, .062, .056, .050, .052), manset=beyaz if not kol else None, parmak=parmak)
    y.boru(np.array([[0, 0, 1.46], [.004, 0, 1.52], [.01, 0, 1.59]]), .055, ten, n=16, M=G)
    B = G @ tas(0, 0, 1.5) @ rot("Z", bas[0]) @ rot("Y", bas[1]) @ tas(0, 0, -1.5)
    _bas(y, B, ten)
    if sac:
        _sac(y, B, sac)
    if sakal:
        sk = malzeme("sac" + sakal, srgb(sakal), .8, leke=.3, leke_olcek=34, kabart=(70, .5))
        y.kure((.060, .066, .062), sk, c=(.058, 0, 1.585), nu=12, nv=20, M=B)
        for s in (1, -1):
            y.kure((.016, .030, .012), sk, c=(.108, .024 * s, 1.638), nu=7, nv=12, M=B)
    if gozluk:
        gm = malzeme("gozluk" + gozluk, srgb(gozluk), .25)
        for s in (1, -1):
            halka(y, .029, .029, 0, .0042, gm, n=30, m=8, M=B @ tas(.113, .037 * s, 1.690) @ rot("Z", .22 * s) @ rot("Y", math.pi / 2))
            y.boru(np.array([[.108, .067 * s, 1.694], [.055, .092 * s, 1.697], [-.01, .095 * s, 1.690]]), .003, gm, n=6, M=B)
        y.boru(np.array([[.118, .009, 1.694], [.122, 0, 1.698], [.118, -.009, 1.694]]), .0035, gm, n=6, M=B)
    if sapka:
        sm, kur = kumas(sapka), malzeme("kurdele", srgb("#141416"), .4)
        M = B @ tas(.008, 0, 0) @ rot("Y", .06)
        y.donel([(1.752, .108, .094), (1.750, .150, .135), (1.758, .172, .156), (1.764, .172, .156), (1.760, .150, .135), (1.764, .112, .098), (1.80, .113, .099), (1.84, .110, .096),
                 (1.875, .092, .080), (1.893, .055, .048), (1.897, .001, .001)], sm, n=44, M=M)
        y.donel([(1.766, .1155, .1015), (1.792, .1155, .1015)], kur, n=44, M=M)
    if fes:
        M = B @ tas(.004, 0, 0) @ rot("Y", .05)
        y.donel([(1.742, .110, .096), (1.746, .114, .100), (1.80, .106, .093), (1.862, .097, .085), (1.868, .092, .080), (1.869, .001, .001)], kumas(fes), n=44, M=M)
        ip = malzeme("puskul", srgb("#15151A"), .8)
        y.boru(_ara([(0, 0, 1.868), (-.04, .03, 1.884), (-.092, .062, 1.862), (-.108, .072, 1.815), (-.112, .074, 1.775)], 4), .0055, ip, n=7, M=M)
        y.donel([(1.778, .006, .006), (1.768, .013, .013), (1.720, .017, .017), (1.716, .001, .001)], ip, n=12, M=M @ tas(-.112, .074, 0))
    if yalniz_v:
        return np.concatenate(y.V).astype(np.float32), uc
    return y.mesh("adam", 60), uc


# ---------------------------------------------------------------- uydurma bitkiler
def _yaprak3(y, M, boy, en, mat, bukum=0.35, testere=0, cukur=.25):
    nu, v = (30 if testere else 14), np.linspace(-1, 1, 7)
    u = np.linspace(0, 1, nu)
    g = en * np.sin(math.pi * u ** .75) ** .8
    if testere:
        g = g * (1 + .35 * ((u * testere) % 1 - .5))
    a = -bukum * u * 1.6
    x, z = np.cumsum(np.cos(a)) * boy / nu, np.cumsum(np.sin(a)) * boy / nu
    y.izgara(np.stack([np.repeat(x[:, None], 7, 1), g[:, None] * v, z[:, None] + cukur * g[:, None] * np.abs(v)], -1), mat, M=M)


def _cicek3(y, M, r, mats, n=16, kat=2, bukum=.3):
    for k in range(kat):
        for i in range(n):
            _yaprak3(y, M @ rot("Z", TAU * (i + .5 * k) / n) @ rot("Y", -.20 - .42 * k) @ tas(r * .28, 0, 0), r * (.80 - .2 * k), r * .13, mats[(i + k) % len(mats)], bukum)


def bitki3(tur):
    """Hiçbir gerçek bitkiye benzemeyen beş bitki. Dibi orijinde, boyu ~0.4 m."""
    y = Yapi()
    ye, ko, ma, ki, sa, mo, be = (malzeme("b_" + k, srgb(k), .5, leke=.25, leke_olcek=16, saydam=.18) for k in ("#6FA03A", "#3F7A3E", "#2F74D0", "#D2452F", "#F0B22E", "#8A4FC0", "#EDEBE0"))
    tur_, gun = m_isik("b_turkuaz", "#37F0D0", 3.2), m_isik("b_altin", "#FFC23C", 3.0)
    if tur == 0:            # dev mavi çiçek
        P = _ara([(0, 0, 0), (.02, .0, .11), (-.018, 0, .23), (.004, -.02, .36)], 7)
        y.boru(P, _dag([.013, .010, .008], len(P)), ko, n=12)
        for i, q in enumerate((5, 8, 11, 14)):
            for s in (0, 1):
                _yaprak3(y, tas(*P[q]) @ rot("Z", s * math.pi + .9 * i) @ rot("Y", -.45), .15 - .018 * i, .030, (ye, ko)[i % 2], .5, 9)
        M = tas(*P[-1]) @ rot("X", .95)
        _cicek3(y, M, .125, (ma, be), 16, 2)
        y.kure((.042, .042, .024), sa, c=(0, 0, .010), nu=10, nv=24, M=M)
        for i in range(26):
            r, a = .040 * math.sqrt((i + .5) / 26), i * 2.39996
            y.kure(.0042, gun, c=(r * math.cos(a), r * math.sin(a), .010 + .024 * math.sqrt(max(0, 1 - (r / .043) ** 2))), nu=5, nv=7, M=M)
    elif tur == 1:          # boncuklu sarmal eğreltiler
        for i in range(4):
            t = np.linspace(0, 1, 44)
            a = np.clip((t - .42) / .58, 0, 1) * 9.5
            R = .062 * (1 - .82 * np.clip((t - .42) / .58, 0, 1))
            H = (.30 - .045 * i)
            x = np.where(t < .42, .07 * (t / .42) ** 2, .07 + R * np.sin(a) * 1.0 + .0)
            z = np.where(t < .42, H * t / .42, H + R[21] * 0 + .062 - R * np.cos(a))
            P = np.stack([x, 0 * t, z], -1)
            M = rot("Z", i * TAU / 4 + .5)
            y.boru(P, _dag([.011, .008, .006, .003], 44), (ye, mo)[i % 2], n=9, M=M)
            for j in range(20, 44, 3):
                y.kure(.0078 - .0001 * j, tur_, c=P[j] + [0, .010, 0], nu=6, nv=9, M=M)
            for j in (5, 9, 13):
                _yaprak3(y, M @ tas(*P[j]) @ rot("Z", (-1) ** j * 1.3) @ rot("Y", -.5), .085, .016, ko, .7)
    elif tur == 2:          # kırmızı çanlar
        P = _ara([(0, 0, 0), (-.03, 0, .16), (.0, 0, .33), (.09, 0, .43), (.21, 0, .40)], 8)
        y.boru(P, _dag([.012, .009, .005], len(P)), ko, n=11)
        for i, q in enumerate((17, 21, 25, 29, 32)):
            c, b = P[min(q, len(P) - 1)], 1.15 - .10 * i
            y.boru(np.array([c, c - [0, 0, .012], c - [0, 0, .028]]), .0024, ko, n=6)
            y.donel([(-.026, .003, .003), (-.034, .014 * b, .014 * b), (-.055, .021 * b, .021 * b), (-.074, .026 * b, .026 * b, .08), (-.086, .038 * b, .038 * b, .16)], (ki, sa)[i % 2], n=30, kat=1, katn=6, M=tas(*c))
            y.kure((.006, .006, .011), gun, c=c + [0, 0, -.084], nu=7, nv=9)
        for i, q in enumerate((3, 6, 9, 12)):
            _yaprak3(y, tas(*P[q]) @ rot("Z", i * 2.2) @ rot("Y", -.35), .17, .024, (ye, ko)[i % 2], .8, 11)
    elif tur == 3:          # üst üste dikenli toplar
        z = 0.0
        for i, r in enumerate((.052, .043, .034, .026)):
            z += r * .85
            y.kure((r, r, r * .9), (ye, ko)[i % 2], c=(0, 0, z), nu=14, nv=26)
            for j in range(26):
                a, b = j * 2.39996, math.acos(1 - 2 * (j + .5) / 26)
                d = np.array([math.sin(b) * math.cos(a), math.sin(b) * math.sin(a), math.cos(b)])
                y.boru(np.array([d * r * .95, d * r * 1.2, d * r * 1.5]) + [0, 0, z], [.0028, .0016, .0003], sa, n=5)
            z += r * .75
        _cicek3(y, tas(0, 0, z), .085, (mo, ki), 12, 2, .5)
        y.kure((.018, .018, .014), gun, c=(0, 0, z + .012), nu=8, nv=14)
    else:                   # kat kat şemsiyeler
        P = _ara([(0, 0, 0), (.012, 0, .15), (-.012, 0, .30), (0, 0, .42)], 7)
        y.boru(P, _dag([.011, .007, .004], len(P)), mo, n=11)
        for i, (q, r) in enumerate(((8, .098), (12, .078), (16, .060), (20, .040))):
            y.donel([(.022, .004, .004), (.018, r * .45, r * .45), (.004, r * .85, r * .85, .04), (-.012, r, r, .10), (-.010, r * .9, r * .9, .10), (.010, r * .4, r * .4)], (ma, be)[i % 2], n=48, kat=1, katn=9, M=tas(*P[q]))
            for j in range(9):
                a = TAU * j / 9 + i
                y.kure(.0058, tur_, c=P[q] + [r * .93 * math.cos(a), r * .93 * math.sin(a), -.022], nu=6, nv=8)
    return y.mesh("bitki", 55)


# ---------------------------------------------------------------- uçan harfler ve kâğıtlar
def harf3(k, boy, mat, r=.085):
    """Uydurma harf, boru olarak; -Y'ye bakar, ortası orijinde."""
    L, w = kelime_yollari(k, .08)
    y = Yapi()
    for p in L:
        y.boru(np.stack([(p[:, 0] - w / 2) * boy, 0 * p[:, 0], (p[:, 1] - .7) * boy], -1), r * boy, mat, n=6)
    return y.mesh("harf", 60)


class Harfler:
    """Kitaptan yükselen parlak harfler."""

    def __init__(self, n, merkez, gen=.20, yuk=.9, boy=.022, tohum=5, renk="#FFB52E", guc=2.2, hiz=.42):
        r = np.random.default_rng(tohum)
        mat = m_isik("harf_" + renk, renk, guc)
        me = [harf3(k, boy, mat) for k in ("o", "S", "k", "t", "d", "q", "y", "C", "r", "s", "l", "a")]
        self.m, self.yuk, self.hiz, self.a = np.asarray(merkez, float), yuk, hiz, []
        for i in range(n):
            o = _yalniz_kamera(ekle(bpy.data.objects.new("harf", me[i % len(me)])))
            self.a.append((o, r.uniform(-gen, gen), r.uniform(-.12, .12), (i + r.random()) / n, r.random() * TAU, r.uniform(.7, 1.5)))

    def ayarla(self, t):
        for o, x, y, f, a, b in self.a:
            p = (f + self.hiz * t * (.8 + .3 * math.sin(a))) % 1
            s = float(yumusat(p / .15) * (1 - yumusat((p - .72) / .28)))
            o.location = self.m + [x * (1 + .9 * p) + .035 * math.sin(a + 5 * p), y * (1 - .5 * p) + .03 * math.cos(a + 4 * p), .015 + self.yuk * p ** 1.15]
            o.rotation_euler = (.25 * math.sin(a + 3 * t), .20 * math.sin(a * 2 + 2.2 * t), .5 * math.sin(a * 3 + 1.7 * t))
            o.scale = (max(1e-4, s * b),) * 3


def sifre_makinesi():
    """Daktiloya benzeyen şifre makinesi (ön yüz -Y)."""
    y = Yapi()
    ah, si, cel = m_tahta("makine", "#7A4B28", "#38200F", puruz=.35), malzeme("bakalit", srgb("#17181B"), .3), m_celik()
    y.kutu((-.17, -.17, 0), (.17, .17, .085), ah, .006)
    y.kutu((-.155, -.155, .085), (.155, .155, .092), si, .003)
    for j, n in enumerate((9, 8, 9)):
        for i in range(n):
            x, yy = (i - (n - 1) / 2) * .032, -.125 + j * .034
            y.donel([(.092, .004, .004), (.104, .004, .004), (.105, .0125, .0125), (.110, .0125, .0125), (.111, .001, .001)], cel, n=12, M=tas(x, yy, 0))
            y.donel([(.1105, .0100, .0100), (.1125, .0098, .0098), (.1130, .001, .001)], si, n=12, M=tas(x, yy, 0))
            y.kure((.010, .010, .0035), m_isik("lamba_sari", "#FFC24A", 4.0) if (i * 7 + j * 5) % 11 == 0 else malzeme("lamba_sonuk", srgb("#8E7A4A"), .3), c=(x, .000 + j * .030, .094), nu=6, nv=10)
    for i in range(3):
        y.donel([(-.010, .034, .034), (-.008, .036, .036), (.008, .036, .036), (.010, .034, .034)], cel, n=26, kapak=True, M=tas(-.06 + i * .06, .125, .100) @ rot("Y", math.pi / 2))
    return y.mesh("makine", 40)
