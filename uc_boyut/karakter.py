"""Her nesneye takılabilen çizgi film yüzü, kolları ve eldivenleri; şimşek, güneş ve bulut karakterleri."""
import math

import bpy
import numpy as np

from canli import Govde, goz
from okyanus import _ozel, kok
from ortak import m_plastik, sekil3, yuvarlak
from varlik import _ara, _dag, halka
from yapi import TAU, Yapi, _dugum, _mat, ekle, malzeme, rot, srgb, tas


def m_parilti(renk="#8FB8FF", guc=.9, us=2.0):
    """Arkasını örtmeyen, ortası parlak ışıma (şimşek çevresi, küre hale)."""
    def kur(nt, out):
        f, em, tr, ad = (_dugum(nt, "ShaderNode" + k) for k in ("LayerWeight", "Emission", "BsdfTransparent", "AddShader"))
        f.inputs[0].default_value = .5
        em.inputs["Color"].default_value = srgb(renk)
        nt.links.new(_mat(nt, "MULTIPLY", guc, _mat(nt, "POWER", _mat(nt, "SUBTRACT", 1.0, f.outputs["Facing"], clamp=True), us)), em.inputs["Strength"])
        nt.links.new(tr.outputs[0], ad.inputs[0])
        nt.links.new(em.outputs[0], ad.inputs[1])
        nt.links.new(ad.outputs[0], out.inputs["Surface"])
    return _ozel(f"parilti{renk}{guc}{us}", kur)


def m_saf(renk, guc=1.0):
    """Yalnız ışıma: çevresindeki lambalardan etkilenmez."""
    def kur(nt, out):
        em = _dugum(nt, "ShaderNodeEmission")
        em.inputs["Color"].default_value, em.inputs["Strength"].default_value = srgb(renk), guc
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    return _ozel(f"saf{renk}{guc}", kur)


class _Yenilenen:
    """Her karede ağı yeniden kurulan nesne."""

    def __init__(self, ad, ebeveyn=None):
        self.o = ekle(bpy.data.objects.new(ad, bpy.data.meshes.new(ad)))
        if ebeveyn is not None:
            self.o.parent = ebeveyn

    def koy(self, y, yumusak=55):
        e, self.o.data = self.o.data, y.mesh("m", yumusak)
        bpy.data.meshes.remove(e)


class Yuz(_Yenilenen):
    """-Y'ye bakan yüz. yer: iki gözün ortası; r: göz yarıçapı; kapak: göz kapağının rengi; egim: yukarı yatıklık (rad); iris: tek renk ya da (sağ göz, sol göz); agiz_x: ağzın öne çıkması (r katı)."""

    def __init__(self, ebeveyn, yer=(0, 0, 0), r=.08, kapak="#FFD21E", egim=0.0, aralik=1.18, iris="#6B4423", kas="#3A2412", yanak=None, dudak="#3A1512", derin=.35, agiz_y=-1.75, agiz_x=0.0, agiz_b=1.0):
        super().__init__("yuz", ebeveyn)
        self.o.location, self.o.rotation_euler = yer, (0, -egim, -math.pi / 2)
        self.r, self.a, self.iris, self.yanak, self.derin, self.az = r, aralik, iris if isinstance(iris, tuple) else (iris, iris), yanak, derin, agiz_y
        self.AM = tas(agiz_x * r, 0, agiz_y * r) @ np.diag([agiz_b, agiz_b, agiz_b, 1.0]) @ tas(0, 0, -agiz_y * r)
        self.kp, self.km, self.dm = malzeme("kapak" + kapak, srgb(kapak), .5), malzeme("yuz_kas" + kas, srgb(kas), .6), malzeme("dudak" + dudak, srgb(dudak), .4, kat=.4)
        self.ayarla()

    def ayarla(self, acik=1.0, bak=(0, 0), gul=.6, agiz=0.0, kas=0.0, kizgin=0.0, gozluk=None, dis=False, dil=True):
        """acik: tek sayı ya da (sağ göz, sol göz); kizgin: kaşların içe eğilmesi (-1..1; eksi üzgün)."""
        r, y, B, A = self.r, Yapi(), np.eye(4), self.a
        ac = acik if isinstance(acik, tuple) else (acik, acik)
        for s, q in ((1, ac[1]), (-1, ac[0])):
            goz(y, B, (-self.derin * r, A * r * s, 0), r, q, bak, self.iris[(s + 1) // 2], self.kp, .35 * max(0, gul), 0, bebek=.48)
            if q < .16 and not gozluk:                           # kapalı göz çizgisi: gülerken yukarı, değilken aşağı kavisli
                b = np.linspace(-1.02, 1.02, 13)
                v = (.22 - .52 * (b / 1.02) ** 2) if gul > .3 else (-.38 + .30 * (b / 1.02) ** 2)
                y.boru(np.stack([-self.derin * r + 1.115 * r * np.cos(b) * np.cos(v), A * r * s + 1.115 * r * np.sin(b), 1.115 * r * np.cos(b) * np.sin(v)], -1), _dag([.050 * r, .085 * r, .050 * r], 13), self.km, n=8)
            i, o = 1.34 + .24 * kas - .46 * kizgin, 1.26 + .24 * kas + .34 * kizgin
            y.boru(_ara([(.66 * r, (A - .74) * r * s, i * r), (.70 * r, A * r * s, ((i + o) / 2 + .16) * r), (.52 * r, (A + .76) * r * s, o * r)], 5), _dag([.13 * r, .17 * r, .07 * r], 11), self.km, n=9)
            if self.yanak:
                y.kure((.09 * r, .40 * r, .27 * r), malzeme("yanak" + self.yanak, srgb(self.yanak), .8), c=(.02 * r, (A + .82) * r * s, -1.10 * r), nu=8, nv=16)
        z, a = self.az * r, np.linspace(-1, 1, 19)
        if gozluk:
            g = m_plastik("gunes_gozluk" + gozluk, gozluk, .08)
            for s in (1, -1):
                t = np.linspace(0, TAU, 30, endpoint=False)
                u = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .7, np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .7
                P = np.stack([np.stack([.98 * r + d * r + 0 * t, A * r * s + k * 1.10 * r * u[0], .02 * r + k * .86 * r * u[1]], -1) for d, k in ((-.10, .001), (-.10, 1), (.06, 1), (.10, .90), (.12, .001))])
                y.izgara(P, g, kv=True)
            y.boru(np.array([[1.0 * r, -.22 * r, .22 * r], [1.08 * r, 0, .30 * r], [1.0 * r, .22 * r, .22 * r]]), .12 * r, g, n=9)
        if agiz > .05:
            w, h = (.80 + .20 * max(0, gul)) * r, (.10 + .78 * agiz) * r            # gülümseyen açık ağız: üstü düz, altı yuvarlak
            t = np.linspace(0, TAU, 36, endpoint=False)
            kx, kz = np.cos(t), np.sin(t)
            kz = np.where(kz > 0, kz * (1 - .72 * max(0, gul)), kz * (1 - .45 * max(0, -gul)))
            H = lambda q, d: np.stack([d * r + 0 * t, w * q * kx, z + h * q * kz], -1)
            M = self.AM
            y.izgara(np.stack([H(1.13, -.12), H(1.13, .03), H(1.0, .07), H(.97, .045)]), self.dm, kv=True, M=M)
            y.izgara(np.stack([H(1.0, .045), H(.5, .035), H(.001, .03)]), malzeme("agiz_ici", srgb("#4A0F14"), .6), kv=True, M=M)
            if dil:
                y.kure((.05 * r, .52 * w, .42 * h), malzeme("yuz_dil", srgb("#FF6F7D"), .45), c=(.045 * r, 0, z - .58 * h * (1 - .45 * max(0, -gul))), nu=8, nv=18, M=M)
            if dis:
                y.kutu((.05 * r, -.62 * w, z + h * (.02 - .10 * (gul <= 0))), (.09 * r, .62 * w, z + h * (.30 - .10 * (gul <= 0))), malzeme("dis", srgb("#FFFFFF"), .25), .03 * r, M=M)
        else:
            y.boru(np.stack([.03 * r + 0 * a, .86 * r * a, z + .52 * gul * (a ** 2 - .45) * r], -1), _dag([.055 * r, .10 * r, .10 * r, .055 * r], 19), self.dm, n=9, M=self.AM)
        self.koy(y)


class Kollar(_Yenilenen):
    """Bükülen boru kollar ve beyaz eldivenler. ayarla([(omuz, el, dirsek kayması, parmak), ...]) ebeveynin eksenlerinde.
    parmak: "acik", "yumruk", "isaret" ya da kaldırılan parmak sayısı (0-4); dördüncü öğe yoksa açık."""

    def __init__(self, ebeveyn, r=.028, renk="#E0A800", el="#FFFFFF", k=1.0):
        super().__init__("kollar", ebeveyn)
        self.r, self.k, self.m, self.e = r, k, m_plastik("kol" + renk, renk, .45), m_plastik("eldiven" + el, el, .5, isima=.10)

    def ayarla(self, kollar):
        y, r = Yapi(), self.r
        for om, el, dk, *p in kollar:
            om, el, dk, p = np.array(om, float), np.array(el, float), np.array(dk, float), (p[0] if p else "acik")
            P = _ara([om, (om + el) / 2 + dk, el], 9)
            y.boru(P, r, self.m, n=14)
            d = P[-1] - P[-3]
            d /= np.linalg.norm(d) + 1e-9
            s = np.cross(d, [0, 1, 0])
            s = s / np.linalg.norm(s) if np.linalg.norm(s) > .15 else np.array([1.0, 0, 0])
            n = np.cross(s, d)
            H = 1.75 * r * self.k
            M = np.eye(4)
            M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = s, n, d, el + d * H * .75
            y.donel([(-1.15 * H, .72 * H, .72 * H), (-1.0 * H, .80 * H, .80 * H), (-.72 * H, .80 * H, .80 * H), (-.60 * H, .70 * H, .70 * H)], self.e, n=20, M=M)
            y.kure((H, .72 * H, 1.02 * H), self.e, nu=12, nv=20, M=M)
            yon = 1 if el[0] >= om[0] else -1
            sayi = {"acik": 3, "yumruk": 0, "isaret": 1}.get(p, p)
            for i in range(3):
                a = (-.52, 0, .52)[i] * (1 if p == "acik" else .62)
                acik = i < sayi if yon > 0 else i >= 3 - sayi
                if p in ("isaret", 1):
                    acik = i == 1
                L = 1.15 * H if acik else .30 * H
                u = np.array([math.sin(a), 0, math.cos(a)])
                b = np.array([.62 * H * (-.9, 0, .9)[i], 0, .55 * H])
                y.boru(np.stack([b, b + u * L * .55 + [0, 0, .1 * H], b + u * L + [0, 0, .1 * H]]) if acik else np.stack([b, b + [0, -.35 * H, .42 * H], b + [0, -.62 * H, .05 * H]]), _dag([.33 * H, .34 * H, .27 * H], 3), self.e, n=11, M=M)
            t = np.array([-yon * 1.0, 0, .28 if (p == "acik" or sayi == 4) else .55])
            b = np.array([-yon * .62 * H, -.10 * H, -.05 * H])
            y.boru(np.stack([b, b + t * .55 * H, b + t * .95 * H]), _dag([.33 * H, .33 * H, .26 * H], 3), self.e, n=11, M=M)
        self.koy(y, 60)


def ter_mesh(r=.03, renk="#7FD6FF"):
    """Ter damlası: sivri ucu yukarıda."""
    y = Yapi()
    y.donel([(-r, .001, .001), (-.80 * r, .60 * r, .60 * r), (-.2 * r, .95 * r, .95 * r), (.45 * r, .62 * r, .62 * r), (1.2 * r, .22 * r, .22 * r), (1.8 * r, .001, .001)], m_plastik("ter" + renk, renk, .12, isima=.30), n=16)
    return y.mesh("ter", 60)


class Terler:
    """Alından akan ter damlaları: noktalar etrafından fırlar. ayarla(t, guc)."""

    def __init__(self, ebeveyn, noktalar, r=.03, hiz=1.7):
        m = ter_mesh(r)
        self.h, self.o = hiz, []
        for i, p in enumerate(noktalar):
            for k in range(2):
                o = ekle(bpy.data.objects.new("ter", m))
                o.parent = ebeveyn
                self.o.append((o, np.array(p, float), (i * .37 + .5 * k) % 1))
        self.L = 7 * r

    def ayarla(self, t, guc=1.0):
        for o, p, f in self.o:
            q = (self.h * t + f) % 1
            s = guc * math.sin(math.pi * min(1, q * 1.15)) ** .6 if q < .87 else 0
            u = np.array([np.sign(p[0]) * .8, -.15, 1.0])
            o.location = p + u * self.L * q * [1, 1, 1 - .9 * q]
            o.rotation_euler = (0, np.sign(p[0]) * (.5 + 1.5 * q), 0)
            o.scale = (max(1e-4, s),) * 3


# ---------------------------------------------------------------- karakterler
class Simsek:
    """Şimşek: ucu orijinde, boyu h, -Y'ye bakar. .kok'u taşı, .yuz ve .kol'u ayarla."""

    def __init__(self, h=1.0, renk="#FFD21E", kol="#F0A800", yanak="#FF9A3C"):
        self.kok, self.h = kok("simsek"), h
        P = np.array([(-.02, 1.0), (-.40, .43), (-.13, .43), (-.26, -.02), (.42, .585), (.13, .585), (.34, 1.0)]) * h
        k = .16 * h
        a = sekil3([yuvarlak(P * 1.0, .035 * h, 5)], m_plastik("simsek" + renk, renk, .25, isima=.32), k, .040 * h, kenar=m_plastik("simsek_k" + renk, "#FF9E0F", .3, isima=.22))
        a.parent = self.kok
        self.yuz = Yuz(self.kok, (-.070 * h, -k / 2 - .004 * h, .600 * h), .088 * h, renk, yanak=yanak)
        self.kol = Kollar(self.kok, .024 * h, kol)
        self.S, self.s = np.array([-.285 * h, 0, .50 * h]), np.array([.300 * h, 0, .52 * h])     # sol ve sağ omuz (ekrandaki)

    def kollar(self, sol, sag, ds=(0, 0, 0), dg=(0, 0, 0), ps="acik", pg="acik"):
        """sol/sag: ellerin yeri, h=1 ölçeğinde."""
        h = self.h
        self.kol.ayarla([(self.S, np.array(sol) * h, np.array(ds) * h, ps), (self.s, np.array(sag) * h, np.array(dg) * h, pg)])


class GunesK:
    """Güneş: ortası orijinde, yarıçapı r; ışınları döner. ayarla(t); .yuz, .kol."""

    def __init__(self, r=.36, renk="#FFC21A", isin="#FF9A12", kollu=True):
        self.kok, self.r = kok("gunes"), r
        y = Yapi()
        y.kure((r, r * .72, r), m_plastik("gunes_g" + renk, renk, .45, isima=.42), nu=26, nv=44)
        y.nesne("gunes_g", 60).parent = self.kok
        y, m = Yapi(), m_plastik("gunes_i" + isin, isin, .5, isima=.40)
        for i in range(12):
            a, u = TAU * i / 12, (1.62 if i % 2 == 0 else 1.40)
            d = np.array([math.cos(a), 0, math.sin(a)])
            y.boru(np.array([d * r * 1.10, d * r * (1.10 + u) / 2, d * r * u]), np.array([.19, .115, .012]) * r, m, n=12)
        self.isin = y.nesne("gunes_i", 60)
        self.isin.parent = self.kok
        self.yuz = Yuz(self.kok, (0, -.66 * r, .12 * r), .25 * r, renk, egim=.06, yanak="#FF7A3C")
        self.kol = Kollar(self.kok, .065 * r, "#F08A00") if kollu else None

    def ayarla(self, t, hiz=.8, soluk=1.0):
        self.isin.rotation_euler.y = hiz * t
        k = soluk * (1 + .05 * math.sin(6 * t))
        self.isin.scale = (k, 1, k)


def bulut_govde(b=1.0, renk="#6C7596", alt="#4C5474", adim=.030):
    """Pofuduk bulut gövdesi (ağ): genişliği ≈ 1.7b, ortası orijinde."""
    g = Govde(adim * b)
    for x, z, r, e in ((0, .16, .44, 1), (-.42, .02, .34, .9), (.42, .00, .36, .9), (-.72, -.10, .22, .8), (.74, -.12, .23, .8), (-.20, .34, .28, .9), (.24, .38, .26, .9), (0, -.12, .36, 1.0), (-.38, -.18, .24, .9), (.38, -.18, .24, .9)):
        g.elips((x * b, 0, z * b), (r * b, r * .78 * e * b, r * b), renk, k=.10 * b)
    g.boya(np.eye(4), lambda p: np.clip((-.02 * b - p[:, 2]) / (.34 * b), 0, 1), alt)
    return g


class BulutK:
    """Fırtına bulutu karakteri: ortası orijinde, eni ≈ 1.7b."""

    def __init__(self, b=.6, renk="#7580A8", alt="#4A5278", kollu=True, kas="#262B45"):
        from canli import m_deri_renkli
        self.kok, self.b = kok("bulut"), b
        o = ekle(bpy.data.objects.new("bulut", bulut_govde(b, renk, alt).mesh("bulut", m_deri_renkli("bulut_deri", .9, .5))))
        o.parent = self.kok
        self.yuz = Yuz(self.kok, (0, -.36 * b, .10 * b), .115 * b, renk, kas=kas, yanak="#C77BB0", agiz_y=-1.85)
        self.kol = Kollar(self.kok, .038 * b, alt) if kollu else None
