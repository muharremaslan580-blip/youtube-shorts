"""Uzay sahneleri: dokulu gezegenler, Güneş, yıldızlı fon, yörünge çizgileri, dönüş okları ve astronot. Yüzey resimleri gezegen_cizim.py'den."""
import math

import bpy
import numpy as np

from cekimler import nesne
from ev import yuzlu
from kutuphane import _yalniz_kamera, kumas, m_huzme, m_isik, oda_havasi
from ortak import _png, hale, m_resim, resimli
from varlik import halka
from yapi import TAU, Yapi, ekle, m_altin, malzeme, rot, srgb, tas, _dugum, _mat, _karisim


def kure_uv(r, mat, nu=96, nv=48, ad="kure"):
    """Düz haritayı saran küre; 0 boylamı +X'e bakar, doğu saat yönünün tersine."""
    a, b = np.linspace(-math.pi, math.pi, nu + 1), np.linspace(-math.pi / 2 + 1e-3, math.pi / 2 - 1e-3, nv + 1)
    P = r * np.stack([np.cos(b)[None] * np.cos(a)[:, None], np.cos(b)[None] * np.sin(a)[:, None], np.sin(b)[None] * np.ones((nu + 1, 1))], -1)
    y = Yapi()
    y.izgara(P, mat)
    o = y.nesne(ad, 0)
    o.data.shade_smooth()
    return o


def m_gezegen(ad, puruz=.8, hava=None, dolgu=.10, kat=0.0):
    """Gezegen yüzeyi. hava: kenarda parlayan atmosfer rengi; dolgu: gece yüzü zifiri kalmasın."""
    def kur(nt, b, tc):
        t = _dugum(nt, "ShaderNodeTexImage", image=_png("g_" + ad))
        nt.links.new(tc.outputs["UV"], t.inputs[0])
        nt.links.new(t.outputs[0], b.inputs["Base Color"])
        if hava:
            f = _dugum(nt, "ShaderNodeLayerWeight")
            f.inputs[0].default_value = .30
            k = _mat(nt, "POWER", f.outputs["Facing"], 2.2)
            nt.links.new(_karisim(nt, k, t.outputs[0], srgb(hava)), b.inputs["Emission Color"])
            nt.links.new(_mat(nt, "ADD", dolgu, _mat(nt, "MULTIPLY", k, .85)), b.inputs["Emission Strength"])
        else:
            nt.links.new(t.outputs[0], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = dolgu
    return malzeme(f"gezegen_{ad}_{hava}_{dolgu}", puruz=puruz, kat=kat, kur=kur)


HAVA = {"venus": "#FFD48A", "dunya": "#7CC8FF", "mars": "#FF9E6B", "jupiter": None, "saturn": None, "uranus": "#C6FBFF", "neptun": "#7FB0FF", "merkur": None, "ay": None}


def gezegen(ad, r, egik=0.0, isilti=0.0, dolgu=.10):
    """(kök, küre): kök yerini ve eğikliğini, küre kendi dönüşünü taşır. isilti: arkasındaki halenin gücü."""
    kok = ekle(bpy.data.objects.new(ad, None))
    k = kure_uv(r, m_gezegen(ad, hava=HAVA.get(ad), dolgu=dolgu), ad=ad)
    k.parent = kok
    kok.rotation_euler = (0, egik, 0)
    if isilti:
        h = hale(r * 1.42, HAVA.get(ad) or "#FFE9C0", isilti, 1.5)
        h.parent, h.location = kok, (0, r * .2, 0)
    if ad == "saturn":
        y = Yapi()
        a, q = np.linspace(0, TAU, 121), np.linspace(0, 1, 2)
        y.izgara(np.stack([np.stack([(1.24 + 1.08 * s) * r * np.cos(a), (1.24 + 1.08 * s) * r * np.sin(a), 0 * a], -1) for s in q]), m_halka())
        y.nesne("halka", 0).parent = kok
    return kok, k


def m_halka():
    """Satürn halkası: siyah bantlar saydam."""
    def kur(nt, b, tc):
        t = _dugum(nt, "ShaderNodeTexImage", image=_png("g_saturn_halka"))
        nt.links.new(tc.outputs["UV"], t.inputs[0])
        nt.links.new(t.outputs[0], b.inputs["Base Color"])
        nt.links.new(t.outputs[0], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = .25
        nt.links.new(_mat(nt, "MULTIPLY", _dugum_parlak(nt, t.outputs[0]), 1.35, clamp=True), b.inputs["Alpha"])
    return malzeme("saturn_halka", puruz=.8, kur=kur)


def _dugum_parlak(nt, renk):
    n = _dugum(nt, "ShaderNodeRGBToBW")
    nt.links.new(renk, n.inputs[0])
    return n.outputs[0]


class Gunes:
    """Yüzeyi kaynayan Güneş ve halesi (-Y'den bakılır)."""

    def __init__(self, r, yer=(0, 0, 0), guc=2.2, isik=0.0, hale_k=2.6, yuz=False):
        def kur(nt, b, tc):
            t = _dugum(nt, "ShaderNodeTexImage", image=_png("g_gunes"))
            nt.links.new(tc.outputs["UV"], t.inputs[0])
            nt.links.new(t.outputs[0], b.inputs["Emission Color"])
            f = _dugum(nt, "ShaderNodeLayerWeight")
            f.inputs[0].default_value = .35
            nt.links.new(_mat(nt, "MULTIPLY", guc, _mat(nt, "SUBTRACT", 1.15, _mat(nt, "MULTIPLY", f.outputs["Facing"], .75))), b.inputs["Emission Strength"])
            b.inputs["Base Color"].default_value = srgb("#000000")
        self.kok = ekle(bpy.data.objects.new("gunes", None))
        self.kok.location = yer
        self.k = _yalniz_kamera(kure_uv(r, malzeme(f"gunes{guc}", puruz=1, kur=kur), ad="gunes"))
        self.k.parent = self.kok
        self.h = [hale(r * hale_k, "#FFB43A", .85, 1.7), hale(r * hale_k * .62, "#FFE6A0", .9, 1.2)]
        for i, h in enumerate(self.h):
            h.parent, h.location = self.kok, (0, r * (.35 + .1 * i), 0)
        self.l = None
        if isik:
            l = bpy.data.lights.new("gunes_isik", "POINT")
            l.energy, l.shadow_soft_size, l.color = isik, r, srgb("#FFE2B0")[:3]
            self.l = ekle(bpy.data.objects.new("gunes_isik", l))
            self.l.parent = self.kok

    def ayarla(self, t):
        self.k.rotation_euler.z = .25 * t
        for i, h in enumerate(self.h):
            s = 1 + .035 * math.sin(t * (2.6 + i) + i)
            h.scale = (s, s, s)


def uzay(renk="#3A3F8C", guc=.30, uzak=40.0, yer=(0, 0), kat=1.0, egik=0.0):
    """Yıldızlı fon; kamera -Y'den bakar. uzak: fonun y'si, yer: (x, z) ortası, egik: kamera bu açıyla yukarıdan bakıyor."""
    oda_havasi(renk, guc, "#0A0D24", .0, .0)
    o = resimli("yildizlar", uzak * .95, uzak * .95 * 2560 / 1440, m_resim("g_yildizlar", 1, isima=kat))
    o.location = (yer[0], uzak * math.cos(egik), yer[1] - uzak * math.sin(egik))
    o.rotation_euler.x = -egik
    return _yalniz_kamera(o)


def m_yol(ad, renk="#FFC94D", guc=2.2, sonuk=.10):
    """Uçtan uca dolan ışıklı şerit: UV.x boyuna; ayarla: m.node_tree.nodes['DOLU'].outputs[0].default_value = 0-1."""
    def kur(nt, b, tc):
        sx = _dugum(nt, "ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["UV"], sx.inputs[0])
        d = _dugum(nt, "ShaderNodeValue", name="DOLU")
        d.outputs[0].default_value = 1
        k = _mat(nt, "LESS_THAN", sx.outputs[0], d.outputs[0])
        nt.links.new(_mat(nt, "ADD", sonuk, _mat(nt, "MULTIPLY", k, guc)), b.inputs["Emission Strength"])
        b.inputs["Emission Color"].default_value = srgb(renk)
    return malzeme(ad, srgb("#30365E"), .5, kur=kur)


def cember_boru(r, k, mat, a0=0.0, a1=TAU, n=140, z=0.0, m=8):
    """XY düzleminde çember ya da yay biçimli boru; UV.x boyunca 0-1."""
    a = np.linspace(a0, a1, n)
    y = Yapi()
    y.boru(np.stack([r * np.cos(a), r * np.sin(a), 0 * a + z], -1), k, mat, n=m)
    return y.nesne("cember", 60)


def donus_oku(r, renk, yon=1, kal=.028, isima=.5):
    """Gezegenin ekvatorunu saran, ucu oklu yay: önden bakınca yon=1 soldan sağa (çoğu gezegen), -1 sağdan sola (Venüs)."""
    m = malzeme(f"ok{renk}{isima}", srgb(renk), .35, kat=.4, isima=isima)
    a = np.linspace(math.radians(-90 - 78 * yon), math.radians(-90 + 52 * yon), 60)
    y = Yapi()
    y.boru(np.stack([r * np.cos(a), r * np.sin(a), 0 * a], -1), np.linspace(.35, 1, 60) * kal * r, m, n=12, basik=1.9)
    e = a[-1]
    p, tg = np.array([r * math.cos(e), r * math.sin(e), 0]), np.array([-math.sin(e), math.cos(e), 0]) * yon
    d = np.array([math.cos(e), math.sin(e), 0])
    b, u = 4.2 * kal * r, 7.5 * kal * r
    V = [p + [0, 0, b], p - [0, 0, b], p + tg * u - d * .10 * u, p + d * kal * r - tg * .25 * u, p - d * kal * r - tg * .25 * u]
    y.ucgen(V, [[0, 3, 2], [3, 1, 2], [1, 4, 2], [4, 0, 2], [0, 4, 3], [1, 3, 4]], m)
    return y.nesne("ok", 0)


# ---------------------------------------------------------------- astronot
def astronot(eller, egim=0.0, bas=(0, 0), renk="#FF7A2E", yalniz_v=False, **kw):
    """Yüzü açık kasklı astronot (ileri yön +X). Ayrıntılar ev.yuzlu'dan: goz, agiz, gul, kas, bak..."""
    giysi, ak, vur = kumas("#E9ECF2", .7), malzeme("kask", srgb("#F6F8FC"), .22, kat=.8), malzeme("astro" + renk, srgb(renk), .35, kat=.5)
    kaf = kw.pop("kafa", 1.30)
    ten = malzeme("ten_kask", srgb("#D2976A"), .5, isima=.22)                       # kaskın içinde yüz karanlıkta kalmasın
    me, uc = yuzlu(eller, egim, bas, giysi=giysi, yaka=ak, kafa=kaf, etek=False, ten=ten, sac=kw.pop("sac", "#5A3A22"), biyik=kw.pop("biyik", "#5A3A22"), yalniz_v=yalniz_v, ek=lambda y, G, B: _uzay_takimi(y, G, B, ak, vur, giysi), **kw)
    return me, uc


def _uzay_takimi(y, G, B, ak, vur, giysi):
    """Kask, sırt çantası, göğüs paneli. G: gövde, B: baş dönüşümü."""
    R, m = .182, B @ tas(-.004, 0, 1.672)
    a = np.linspace(-math.pi, math.pi, 49)
    acik = lambda q: .84 - .04 * np.cos(2 * q)                                   # yüz açıklığı: ön yönden açı
    P = []
    for s in np.linspace(0, 1, 15):                                              # açıklığın kenarından enseye
        f = acik(a) + (math.pi - .02 - acik(a)) * s
        P.append(np.stack([np.cos(f), np.sin(f) * np.sin(a), np.sin(f) * np.cos(a)], -1) * R * [1.02, 1.0, 1.06])
    y.izgara(np.array(P), ak, M=m)
    f = acik(a)
    ken = np.stack([np.cos(f), np.sin(f) * np.sin(a), np.sin(f) * np.cos(a)], -1) * R * [1.02, 1.0, 1.06]
    y.boru(ken, .0125, vur, n=10, M=m)
    for s in (1, -1):
        y.donel([(0, .040, .040), (.016, .044, .044), (.024, .034, .034), (.026, .001, .001)], vur, n=24, M=m @ tas(0, s * (R - .006), 0) @ rot("X", -s * math.pi / 2))
    y.boru(np.array([[0, R + .012, .02], [-.004, R + .016, .10], [-.004, R + .016, .16]]), [.006, .004, .004], ak, n=7, M=m)
    y.kure(.013, vur, c=(-.004, R + .016, .168), nu=8, nv=12, M=m)
    halka(y, .150, .165, 1.478, .024, vur, n=40, m=10, M=G)
    y.kutu((-.30, -.17, 1.04), (-.13, .17, 1.50), ak, .04, M=G)
    y.kutu((-.315, -.12, 1.12), (-.29, .12, 1.36), vur, .015, M=G)
    y.kutu((.150, -.080, 1.175), (.186, .080, 1.300), ak, .012, M=G)
    for i, r in enumerate(("#FF4B4B", "#FFD23C", "#46C6FF")):
        y.kure((.008, .013, .013), malzeme("dugme" + r, srgb(r), .3, isima=.8), c=(.190, -.045 + .045 * i, 1.262), nu=7, nv=10, M=G)
    y.kutu((.184, -.055, 1.195), (.192, .055, 1.230), malzeme("ekran", srgb("#123047"), .2, kat=.6), .003, M=G)
    halka(y, .172, .212, .985, .020, vur, n=40, m=8, M=G)


def bacaklar(uz=.42, ayak=True, renk="#E9ECF2", bot="#FF7A2E"):
    """Ayakta duran figürün kısa bacakları; üstü orijinde (yuzlu'nun belinin altına, z=.95'e oturtulur)."""
    y, g, b = Yapi(), kumas(renk, .7), malzeme("astro" + bot, srgb(bot), .35, kat=.5)
    for s in (1, -1):
        y.boru(np.array([[0, .080 * s, .12], [.006, .098 * s, -uz * .35], [0, .108 * s, -uz + .05]]), [.110, .084, .076], g, n=18)
        if ayak:
            y.kure((.130, .084, .068), b, c=(.040, .110 * s, -uz + .035), nu=10, nv=18)
            y.donel([(-uz + .05, .086, .086), (-uz + .13, .088, .088)], b, n=22, M=tas(0, .108 * s, 0), kapak=True)
    return y.nesne("bacak", 60)
