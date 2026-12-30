"""Yüzlü gök cisimleri ve banyo takımı: halkası can simidi olan Satürn, Dünya, Ay; ayaklı küvet, köpük, bone, lastik ördek, atom balonları, cam küreye dökülen Dünyalar."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gezegen import HAVA, kure_uv, m_gezegen, m_halka  # noqa: E402
from karakter import Kollar, Yuz, _Yenilenen  # noqa: E402
from okyanus import _ozel, kok  # noqa: E402
from ortak import _png, m_plastik, yazi3  # noqa: E402
from varlik import _ara, _dag, halka  # noqa: E402
from yapi import TAU, Yapi, _dugum, _mat, ekle, malzeme, srgb, tas  # noqa: E402

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RENK = {"saturn": dict(kapak="#D8A762", iris="#5A3A1E", kas="#6B4316", yanak="#FF9468", kol="#DDAA5C", don=0.0),
        "dunya": dict(kapak="#2E7BD0", iris="#3B2416", kas="#123A66", yanak="#FF9CB0", kol="#3A8DE0", don=-math.radians(118)),
        "ay": dict(kapak="#B9B7B2", iris="#3E5C8A", kas="#66646A", yanak="#FFA8A0", kol="#CFCDC8", don=-math.radians(90))}


class Cisim:
    """Yüzlü gök cismi; merkezi orijinde, -Y'ye bakar. halka: (iç, dış) yarıçap katı; .ic ezilip büzülür, .kure döner, .halka eğilir."""

    def __init__(self, ad, r=.4, kollu=True, goz=.20, yuz_z=.30, halka_=None, dolgu=.16, kol_r=.068, govde=True):
        p = self.p = RENK[ad]
        self.r, self.kok, self.ic = r, kok(ad), kok(ad + "_ic")
        self.ic.parent = self.kok
        self.kure = kure_uv(r, m_gezegen(ad, hava=HAVA.get(ad), dolgu=dolgu), ad=ad) if govde else kok("bos")
        self.kure.parent, self.kure.rotation_euler.z = self.ic, p["don"]
        self.halka = None
        if halka_:
            self.halka = halka_mesh(r * halka_[0], r * halka_[1], mat=m_halka_parlak())
            self.halka.parent = self.ic
        self.yuz = Yuz(self.ic, (0, -r * .945, r * yuz_z), r * goz, kapak=p["kapak"], iris=p["iris"], kas=p["kas"], yanak=p["yanak"], agiz_y=-1.55, agiz_x=.30)
        self.kollar = Kollar(self.ic, r * kol_r, p["kol"], k=1.05) if kollu else None

    def eller(self, sol, sag, ds=(-.06, 0, 0), dg=(.06, 0, 0), ps="acik", pg="acik", z=.10):
        """El yerleri yarıçap katıyla (x, y, z); sol: ekranın solu."""
        r = self.r
        self.kollar.ayarla([((-.95 * r, -.16 * r, z * r), np.array(sol) * r, ds, ps), ((.95 * r, -.16 * r, z * r), np.array(sag) * r, dg, pg)])


def halka_mesh(ic, dis, n=140, mat=None):
    """Satürn halkası: XY düzleminde ince disk."""
    y = Yapi()
    a, q = np.linspace(0, TAU, n + 1), np.linspace(0, 1, 2)
    y.izgara(np.stack([np.stack([(ic + (dis - ic) * s) * np.cos(a), (ic + (dis - ic) * s) * np.sin(a), 0 * a], -1) for s in q]), mat or m_halka())
    return y.nesne("halka", 0)


def m_halka_parlak(guc=.62):
    """Çizgi film halkası: bantları belirgin, neredeyse opak; yalnız Cassini boşluğu saydam."""
    def kur(nt, b, tc):
        sx = _dugum(nt, "ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["UV"], sx.inputs[0])
        r = _dugum(nt, "ShaderNodeValToRGB")
        r.color_ramp.interpolation = "CONSTANT"
        e = r.color_ramp.elements
        dur = [(0, "#B98A52", 1), (.10, "#E3BE84", 1), (.20, "#C99A5E", 1), (.27, "#FFE9BC", 1), (.42, "#F2CF94", 1), (.52, "#FFF1CF", 1), (.63, "#000000", 0), (.70, "#F6DCA8", 1), (.82, "#DDB276", 1), (.90, "#F8E4B8", 1), (.96, "#C99A5E", 1)]
        while len(e) < len(dur):
            e.new(.5)
        for k, (p, c, a) in zip(e, dur):
            k.position = p
            k.color = (*srgb(c)[:3], a)
        nt.links.new(sx.outputs[0], r.inputs[0])
        nt.links.new(r.outputs[0], b.inputs["Base Color"])
        nt.links.new(r.outputs[0], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = guc
        nt.links.new(r.outputs[1], b.inputs["Alpha"])
    return malzeme(f"halka_parlak{guc}", puruz=.7, kur=kur)


# ---------------------------------------------------------------- banyo
def kuvet(L=.95, W=.62, H=.70, ayak=.14, renk="#FBFCFF", altin="#F0AE2E", musluk=True):
    """Aslan ayaklı küvet: içi boş; yere bastığı yer z=0, ağzı z=H."""
    y, m, g = Yapi(), m_plastik("kuvet" + renk, renk, .10), malzeme("kuvet_altin", srgb(altin), .24, metal=.6, isima=.06)
    h = H - ayak
    q = [(0, .001), (0, .50), (.03, .62), (.12, .74), (.30, .85), (.60, .94), (.86, .985), (1, 1)]
    y.donel([(ayak + h * a, L * u, W * u) for a, u in q], m, n=84)
    y.donel([(ayak + h * a, L * u, W * u) for a, u in [(1, .965), (.80, .93), (.45, .85), (.22, .70), (.14, .50), (.13, .001)]], m, n=84)
    halka(y, L * .99, W * .985, H, .036, m, n=96, m=14)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, yy = .60 * L * sx, .52 * W * sy
            P = _ara([(x * .92, yy * .92, ayak + .10), (x * 1.10, yy * 1.10, ayak * .92), (x * 1.08, yy * 1.08, ayak * .42), (x * 1.20, yy * 1.20, .035)], 6)
            y.boru(P, _dag([.050, .062, .032, .036], len(P)), g, n=14)
            y.kure((.058, .058, .040), g, c=(x * 1.22, yy * 1.22, .038), nu=10, nv=16)
            for k in (-1, 0, 1):
                y.kure(.022, g, c=(x * 1.22 + .040 * k, yy * 1.22 - .045, .022), nu=7, nv=10)
    if musluk:
        x = L * .80
        P = _ara([(x, 0, H + .01), (x, 0, H + .26), (x - .06, 0, H + .33), (x - .15, 0, H + .32), (x - .18, 0, H + .25)], 7)
        y.boru(P, .026, g, n=14)
        y.boru(P[-2:], .034, g, n=14)
        for s in (-1, 1):
            y.donel([(0, .030, .030), (.09, .026, .026), (.10, .001, .001)], g, n=16, M=tas(x, .13 * s, H + .02))
            for a in (0, math.pi / 2):
                y.boru(np.array([[-.055 * math.cos(a), -.055 * math.sin(a), .11], [.055 * math.cos(a), .055 * math.sin(a), .11]]), .014, g, n=9, M=tas(x, .13 * s, H + .02))
    return y.nesne("kuvet", 50)


def kopuk(n, L, W, z, tohum=3, r=(.035, .095), delik=None, yig=.10):
    """Küvetin üstündeki köpük yığını; delik: (x, y, yarıçap) boş bırakılan yer."""
    y, g = Yapi(), np.random.default_rng(tohum)
    ms = [m_plastik("kopuk%d" % i, k, .35, isima=.16) for i, k in enumerate(("#FFFFFF", "#EAF6FF", "#F6F0FF"))]
    i = 0
    while i < n:
        a, u = g.uniform(0, TAU), math.sqrt(g.uniform(.02, 1))
        x, yy = L * u * math.cos(a), W * u * math.sin(a)
        if delik and math.hypot(x - delik[0], yy - delik[1]) < delik[2]:
            continue
        b = g.uniform(*r)
        y.kure(b, ms[i % 3], c=(x, yy, z + g.uniform(0, yig) * (.4 + .6 * abs(math.sin(2 * a + tohum))) - .3 * b), nu=8, nv=12)
        i += 1
    return y.nesne("kopuk", 60)


def bone(r, renk="#FF6FA5", nokta="#FFFFFF", lat=36):
    """Puantiyeli duş bonesi: yarıçapı r olan kürenin tepesine oturur (kürenin merkezi orijinde)."""
    y, m, k = Yapi(), m_plastik("bone" + renk, renk, .35, isima=.06), m_plastik("bone_n" + nokta, nokta, .4)
    L = np.radians(np.linspace(lat, 90, 14))
    y.donel([(1.14 * r * math.sin(a), max(.001, 1.075 * r * math.cos(a) * (1 + .05 * math.sin(3 * (a - L[0])))), max(.001, 1.075 * r * math.cos(a))) for a in L], m, n=64)
    a, q = np.linspace(0, TAU, 145), np.linspace(0, TAU, 9)
    R, zz = 1.07 * r * math.cos(L[0]), 1.13 * r * math.sin(L[0])
    dal = 1 + .045 * np.sin(24 * a)
    y.izgara(np.stack([np.stack([(R * dal + .060 * r * math.cos(b)) * np.cos(a), (R * dal + .060 * r * math.cos(b)) * np.sin(a), zz - .02 * r + .055 * r * math.sin(b) + .02 * r * np.cos(24 * a)], -1) for b in q]), m)
    for la, n, f in ((50, 9, .2), (68, 5, .5), (84, 1, 0)):
        for i in range(n):
            b = TAU * i / n + f
            d = np.array([math.cos(math.radians(la)) * math.cos(b), math.cos(math.radians(la)) * math.sin(b), math.sin(math.radians(la))])
            M = np.eye(4)
            x = np.cross([0, 0, 1], d) if la < 80 else np.array([1.0, 0, 0])
            x /= np.linalg.norm(x) + 1e-9
            M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(d, x), d, d * [1.075 * r, 1.075 * r, 1.14 * r]
            y.kure((.085 * r, .085 * r, .022 * r), k, nu=6, nv=16, M=M)
    return y.nesne("bone", 60)


def ordek(b=.10, renk="#FFD21E"):
    """Lastik ördek; +X'e bakar, su çizgisi z=0."""
    y, m, t, k = Yapi(), m_plastik("ordek" + renk, renk, .22, isima=.05), m_plastik("ordek_gaga", "#FF7A1E", .3), malzeme("ordek_goz", srgb("#15100C"), .1, kat=1.0)
    y.kure((1.15 * b, .85 * b, .72 * b), m, c=(0, 0, .28 * b), nu=14, nv=24)
    y.boru(np.array([[-.70 * b, 0, .45 * b], [-1.10 * b, 0, .72 * b], [-1.32 * b, 0, 1.05 * b]]), [.42 * b, .26 * b, .05 * b], m, n=14)
    y.kure(.62 * b, m, c=(.55 * b, 0, 1.20 * b), nu=14, nv=22)
    y.kure((.34 * b, .30 * b, .10 * b), t, c=(1.18 * b, 0, 1.16 * b), nu=9, nv=16)
    y.kure((.26 * b, .22 * b, .08 * b), t, c=(1.12 * b, 0, 1.03 * b), nu=9, nv=16)
    for s in (-1, 1):
        y.kure((.60 * b, .16 * b, .36 * b), m, c=(-.12 * b, .80 * b * s, .42 * b), nu=9, nv=16)
        y.kure((.10 * b, .10 * b, .15 * b), k, c=(1.02 * b, .30 * b * s, 1.42 * b), nu=8, nv=12)
        y.kure(.035 * b, malzeme("ordek_isik", srgb("#FFFFFF"), .3, isima=1.4), c=(1.10 * b, .33 * b * s, 1.48 * b), nu=6, nv=8)
    return y.nesne("ordek", 60)


def dus_basligi(altin="#F0AE2E"):
    """Tepeden sarkan duş başlığı: su delikleri z=0'da, borusu yukarı çıkar."""
    y, g = Yapi(), malzeme("kuvet_altin", srgb(altin), .24, metal=.6, isima=.06)
    y.donel([(0, .001, .001), (0, .17, .17), (.03, .175, .175), (.07, .08, .08), (.14, .030, .030), (.18, .026, .026)], g, n=36)
    y.boru(np.array([[0, 0, .16], [0, 0, 1.2]]), .024, g, n=12)
    k = malzeme("dus_delik", srgb("#7A4E10"), .5)
    for R, n in ((.05, 6), (.10, 10), (.145, 16)):
        for i in range(n):
            y.kure((.009, .009, .004), k, c=(R * math.cos(TAU * i / n), R * math.sin(TAU * i / n), -.001), nu=5, nv=8)
    return y.nesne("dus", 50)


# ---------------------------------------------------------------- atom balonları, fermuar
class AtomBalon:
    """Yüzlü balon atom: göğsünde harfi, altında düğümü ve ipi. Balonun ortası orijinde, -Y'ye bakar."""

    def __init__(self, harf="H", renk="#FF4F5E", r=.24, yuzlu=True, ip=.5):
        self.kok, self.ic, self.r = kok("atom"), kok("atom_ic"), r
        self.ic.parent = self.kok
        self._govde(harf, renk, r, ip).parent = self.ic
        koyu = "#%02X%02X%02X" % tuple(int(int(renk[i:i + 2], 16) * .45) for i in (1, 3, 5))
        o = yazi3(harf, r * (.72 if len(harf) == 1 else .62), m_plastik("atom_harf", "#FFFFFF", .3, isima=.35), .03, .006, kenar=m_plastik("atom_kenar" + koyu, koyu, .5))
        o.parent, o.location = self.ic, (0, -r * 1.0, -r * .42)
        o.rotation_euler.x = .32
        self.yuz = Yuz(self.ic, (0, -r * .90, r * .42), r * .21, kapak=renk, iris="#2A1E3C", kas=koyu, yanak="#FFB6C0", agiz_y=-1.45, agiz_x=.36) if yuzlu else None

    @staticmethod
    def _govde(harf, renk, r, ip):
        y, m = Yapi(), malzeme("balon" + renk, srgb(renk), .14, kat=.9, isima=.12, saydam=.25)
        a = np.linspace(-math.pi / 2, math.pi / 2, 20)
        y.donel([(r * (1.06 * math.sin(b) - (.10 * (1 - math.sin(b)) ** 1.5 if b < 0 else 0)), max(.001, r * math.cos(b)), max(.001, r * math.cos(b))) for b in a], m, n=40)
        y.donel([(-1.46 * r, .13 * r, .13 * r), (-1.32 * r, .04 * r, .04 * r), (-1.26 * r, .06 * r, .06 * r)], m, n=14)
        x = np.linspace(0, 1, 16)
        y.boru(np.stack([.05 * r * np.sin(9 * x), 0 * x, -1.44 * r - ip * x], -1), .010 * r / .24, malzeme("balon_ip", srgb("#F4F0FF"), .6), n=6)
        return y.nesne("balon", 60)


class Fermuar(_Yenilenen):
    """Kürenin karnında açılan fermuar: ayarla(p) 0 kapalı, 1 sonuna kadar açık. a0/a1: üst ve alt ucu (rad, ekvatordan)."""

    def __init__(self, ebeveyn, r, a0=-.30, a1=-1.32, en=.42, ic="#FFB23E"):
        super().__init__("fermuar", ebeveyn)
        self.r, self.a0, self.a1, self.en = r, a0, a1, en
        self.m, self.d, self.isik = malzeme("fermuar", srgb("#C9CED8"), .22, metal=.7, isima=.08), malzeme("fermuar_bant", srgb("#8C5A22"), .8), m_ic_isik(ic)
        self.ayarla(0)

    def _nokta(self, la, lo, k=1.0):
        return self.r * k * np.stack([np.cos(la) * np.sin(lo), -np.cos(la) * np.cos(lo), np.sin(la) + 0 * lo], -1)

    def ayarla(self, p):
        y, r = Yapi(), self.r
        L = np.linspace(self.a0, self.a1, 60)
        u = np.linspace(0, 1, 60)
        q = np.clip(1 - u / max(p, 1e-4), 0, 1)                    # sürgünün üstünde kalan pay
        w = .012 + self.en * np.where(u < p, np.sin(np.pi * np.clip(q, 0, 1) ** .62 * .96) ** .8 * p ** .7, 0)
        w[0] = .012
        c = np.maximum(.25, np.cos(L))
        s = np.linspace(-1, 1, 15)
        y.izgara(np.stack([self._nokta(L[i], s * w[i] / c[i] * .98, 1.004) for i in range(60)]), self.isik)
        for yon in (-1, 1):
            K = np.stack([self._nokta(L[i], np.array([yon * w[i] / c[i]]), 1.012)[0] for i in range(60)])
            y.boru(K, .020 * r, self.d, n=8)
            for i in range(0, 60, 2):
                a = self._nokta(L[i], np.array([yon * max(0, w[i] - .010) / c[i]]), 1.030)[0]
                y.kure((.030 * r, .020 * r, .011 * r), self.m, c=a, nu=5, nv=8)
        i = int(np.clip(p, 0, 1) * 59)
        a = self._nokta(L[i], np.array([0.0]), 1.05)[0]
        n = a / np.linalg.norm(a)
        y.kure((.060 * r, .035 * r, .075 * r), self.m, c=a, nu=9, nv=14)
        ucu = a + n * .05 * r + np.array([0, 0, -.20 * r])
        y.boru(np.stack([a + n * .03 * r, ucu]), .024 * r, self.m, n=9)
        y.kure(.045 * r, self.m, c=ucu, nu=8, nv=12)
        self.surgu = ucu
        self.koy(y, 50)


def m_ic_isik(renk="#FFB23E"):
    """Fermuarın ardındaki parlak gaz: ortası beyaza yakın, dalgalı."""
    def kur(nt, out):
        tc = _dugum(nt, "ShaderNodeTexCoord")
        g = _dugum(nt, "ShaderNodeTexNoise")
        g.inputs["Scale"].default_value, g.inputs["Detail"].default_value = 5.0, 3.0
        nt.links.new(tc.outputs["Object"], g.inputs["Vector"])
        r = _dugum(nt, "ShaderNodeValToRGB")
        r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .35, .68
        r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = srgb("#FF6A3C"), srgb("#FFF0B0")
        nt.links.new(g.outputs["Fac"] if "Fac" in g.outputs else g.outputs[0], r.inputs[0])
        em = _dugum(nt, "ShaderNodeEmission")
        em.inputs["Strength"].default_value = 1.05
        nt.links.new(r.outputs[0], em.inputs["Color"])
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    return _ozel("ic_isik" + renk, kur)


# ---------------------------------------------------------------- cam Satürn ve Dünya bilyeleri
def m_cam_gezegen(ad="saturn", taban=.10, ken=.85, us=2.4, guc=1.0):
    """İçi görünen cam gezegen: kenarı parlak, bantları hafifçe seçiliyor."""
    def kur(nt, out):
        t = _dugum(nt, "ShaderNodeTexImage", image=_png("g_" + ad))
        nt.links.new(_dugum(nt, "ShaderNodeTexCoord").outputs["UV"], t.inputs[0])
        f = _dugum(nt, "ShaderNodeLayerWeight")
        f.inputs[0].default_value = .42
        em, tr, mx = (_dugum(nt, "ShaderNode" + k) for k in ("Emission", "BsdfTransparent", "MixShader"))
        nt.links.new(t.outputs[0], em.inputs["Color"])
        em.inputs["Strength"].default_value = guc
        nt.links.new(_mat(nt, "ADD", taban, _mat(nt, "MULTIPLY", ken, _mat(nt, "POWER", f.outputs["Facing"], us)), clamp=True), mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return _ozel(f"cam_{ad}{taban}{ken}{us}", kur)


def bilye_yolu(N=400, R=.60, b=.066, hiz=190, kare_=90, delik=.26, tohum=5, on=.30):
    """Kürenin tepesindeki delikten dökülen N bilyenin yolu: (kare, N, 3). Bir kez hesaplanıp cache/cizim'e yazılır."""
    ad = os.path.join(KOK, "cache", "cizim", f"bilye_{N}_{R}_{b}_{hiz}_{kare_}_{delik}_{tohum}_{on}.npy")
    if os.path.exists(ad):
        return np.load(ad)
    r = np.random.default_rng(tohum)
    dt, alt = 1 / 24 / 6, 6
    dog = np.arange(N) / hiz - on                                 # bırakılma anı
    x = np.stack([r.uniform(-.62, .62, N) * delik, r.uniform(-.62, .62, N) * delik, R + 1.1 + r.uniform(0, .30, N)], -1)
    v = np.tile([0.0, 0.0, -2.6], (N, 1))
    P = np.zeros((kare_, N, 3), np.float32)
    P[:] = x
    t = -on
    say = 0
    while say < kare_:
        ac = np.where(dog <= t)[0]
        if len(ac):
            q = x[ac] + v[ac] * dt + np.array([0, 0, -7.0 * dt * dt])
            for _ in range(5):
                d = q[:, None] - q[None]
                m = np.sqrt((d ** 2).sum(-1)) + np.eye(len(ac)) * 9
                k = np.clip(2 * b - m, 0, None)
                n = (k > 0).sum(1)
                q += (d / m[..., None] * k[..., None] * .5).sum(1) / np.maximum(1, n)[:, None] * 1.35
                L = np.linalg.norm(q, axis=1)
                ust = q[:, 2] > math.sqrt(R * R - delik * delik) - b * .5
                dis = (L > R - b) & ~ust
                q[dis] *= ((R - b) / L[dis])[:, None]
                h = np.hypot(q[:, 0], q[:, 1])
                bog = ust & (h > delik - b * .4)
                q[bog, :2] *= ((delik - b * .4) / h[bog])[:, None]
            v[ac] = np.clip((q - x[ac]) / dt, -3.5, 3.5) * .985
            x[ac] = q
        t += dt
        if t >= 0 and round(t / dt) % alt == 0:
            P[say] = x
            say += 1
    np.save(ad + ".%d.npy" % os.getpid(), P)
    os.replace(ad + ".%d.npy" % os.getpid(), ad)
    return P


class Bilyeler:
    """bilye_yolu'nu gösteren küçük Dünyalar; ayarla(kare) ondalık kare numarası alır."""

    def __init__(self, ebeveyn, yol, b=.066, dolgu=.20):
        self.P, self.b = yol, b
        o = kure_uv(b, m_gezegen("minidunya", .35, "#9CD4FF", dolgu), nu=26, nv=13, ad="bilye")
        r = np.random.default_rng(3)
        self.o, self.f = [o], r.uniform(-3, 3, (yol.shape[1], 3))
        for _ in range(yol.shape[1] - 1):
            self.o.append(ekle(bpy.data.objects.new("bilye", o.data)))
        for k in self.o:
            k.parent = ebeveyn

    def ayarla(self, k):
        k = float(np.clip(k, 0, len(self.P) - 1.001))
        i, u = int(k), k - int(k)
        Q = self.P[i] * (1 - u) + self.P[i + 1] * u
        for o, p, f in zip(self.o, Q, self.f):
            o.location = p
            o.rotation_euler = (f[0] + p[1] / self.b * .7, f[1] - p[0] / self.b * .7, f[2])


class Sayi3:
    """Üç basamaklı 3D sayı (0-999), arkasında levha; ortası orijinde, -Y'ye bakar."""

    def __init__(self, boy=.30, renk="#FFFFFF", kenar="#1B2C63", isima=.55):
        self.kok, self.boy = kok("sayi3"), boy
        m, k = m_plastik("sayi3" + renk, renk, .3, isima=isima), m_plastik("sayi3_k" + kenar, kenar, .5)
        self.r = []
        for i in range(3):
            L = []
            for d in range(10):
                o = yazi3(str(d), boy, m, boy * .20, boy * .025, kenar=k)
                o.parent, o.location = self.kok, ((i - 1) * boy * .60, 0, 0)
                L.append(o)
            self.r.append(L)
        self.ayarla(0)

    def ayarla(self, n):
        n = int(np.clip(round(n), 0, 999))
        b = (n // 100, n // 10 % 10, n % 10)
        for i, (L, d) in enumerate(zip(self.r, b)):
            gor = i == 2 or n >= 10 ** (2 - i)
            for j, o in enumerate(L):
                o.scale = ((1.0 if j == d and gor else 1e-4),) * 3
