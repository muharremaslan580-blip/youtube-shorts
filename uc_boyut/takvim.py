"""'Türkiye bir gecede 585 yıl atladı' (yılbaşı) videosunun çekimleri. Komut düzeni cekimler.py ile aynı.

Hicret sahnesinde insan yok: yalnız çöl, ışıklı yol ve yıllar. Oda, meclis salonu ve takvim temsilî çizimlerdir.
"""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cekimler import arazi, main, nesne  # noqa: E402
from ev import DuvarSaati, GazLambasi, Kisi, Takvim, Yatak, calar_saat, ev_odasi, komodin, m_cizgili  # noqa: E402
from kutuphane import adam, duzlem, huzme_koni, kumas, lamba, m_huzme, m_isik, oda_havasi, spot, yumusat  # noqa: E402
from ortak import (Havai, Patlama, Sayac, Ucusan, cember_nokta, gecis, hale, kivilcim_mesh, konfeti_mesh, m_altin_isik, m_plastik, m_resim, resimli,  # noqa: E402
                   sekil3, yazi3, yuvarlak, zipla)
from sahne import Kamera, alan_isigi, el_titremesi  # noqa: E402
from varlik import Kumas, _ara, _dag, halka  # noqa: E402
from yapi import TAU, Yapi, ekle, m_altin, m_tahta, malzeme, rot, srgb, tas, _dugum, _gurultu, _mat, _rampa  # noqa: E402

RNG = np.random.default_rng(1926)


def gunes(yon, guc, renk="#FFE3B0", yum=.05):
    from mathutils import Vector
    l = bpy.data.lights.new("gunes", "SUN")
    l.energy, l.color, l.angle = guc, srgb(renk)[:3], yum
    o = ekle(bpy.data.objects.new("gunes", l))
    o.rotation_euler = Vector(yon).to_track_quat("-Z", "Y").to_euler()
    return o


# ---------------------------------------------------------------- yıl sayacı, gece şehri
class GeceSehri:
    """Karlı balkondan havai fişekli İstanbul gecesi. fisek: Havai ayarları [(x, z, t0, renk, r)]"""

    def __init__(self, fisek):
        oda_havasi("#4B4A8C", .55, "#1A1540", .0, .2)
        a = resimli("sehir", 20, 24, m_resim("sehir_gece", 1, isima=.85))
        a.location = (0, 15, .1 + 24 * (.5 - 680 / 2400))
        self.f = [Havai((x, 10.5, z), t0, r_, r, 130, 1.8, i) for i, (x, z, t0, r_, r) in enumerate(fisek)]
        self.l = [(lamba((s * 1.7, -1.0, 1.5), 0, "#FFFFFF", .25), s) for s in (-1, 1)]
        y = Yapi()
        tas_ = malzeme("korkuluk", srgb("#6A6C8A"), .85, leke=.3, leke_olcek=4, kabart=(18, .3))
        y.kutu((-2.2, -.50, -1.4), (2.2, 1.6, -.58), tas_, .02)
        y.nesne("korkuluk", 30)
        n = lambda x, q: np.sin(x * 5.1 + 1) * .018 + np.sin(x * 11 + q * 6) * .010
        o = arazi(lambda x, q: -.575 + .055 * np.clip(1 - np.abs((q - .3) / .82) ** 6, 0, 1) + n(x, q), (-2.2, 2.2), (-.54, 1.2), 90, 30, malzeme("kar_ust", srgb("#EAF0FF"), .85, isima=.10), "kar")
        ip = [(x, -.56, -.60 - .085 * (1 - (2 * ((x * 1.25) % 1) - 1) ** 2)) for x in np.linspace(-1.6, 1.6, 90)]
        y = Yapi()
        y.boru(np.array(ip), .004, malzeme("tel", srgb("#1B2A22"), .7), n=6)
        R = ("#FF4B4B", "#FFD23C", "#46C6FF", "#59DB7C", "#FF7BD0")
        for i, p in enumerate(ip[3::5]):
            y.kure((.016, .016, .023), malzeme("ampul" + R[i % 5], srgb(R[i % 5]), .4, isima=2.6), c=np.array(p) - [0, 0, .026], nu=8, nv=10)
        y.nesne("ampuller", 60)
        alan_isigi((-1.3, -2.6, 1.6), (0, 0, 0), 62, 1.0, "#FFD9A6")
        alan_isigi((1.9, -1.2, .8), (0, 0, 0), 34, .9, "#9C7BFF")
        alan_isigi((0, 1.8, 1.6), (0, 0, .2), 26, 1.2, "#FF7FA8")
        self.kar = Ucusan([self._kar_tane()], 90, (0, .6, -1.0), (2.4, 2.2, 3.4), (.6, 1.5), .16, 8, .4, yon=-1)

    @staticmethod
    def _kar_tane():
        y = Yapi()
        y.kure(.008, malzeme("kar_tane", srgb("#F4F7FF"), .9, isima=.5), nu=5, nv=7)
        return y.mesh("kar_tane", 80)

    def ayarla(self, t):
        g = [(f.ayarla(t), f) for f in self.f]
        for l, s in self.l:                                    # en parlak fişek pirinci boyasın
            k = [(p * (1.0 if f.c[0] * s >= -.4 else .35), f) for p, f in g]
            p, f = max(k, key=lambda q: q[0])
            l.data.energy = 95 * p
            l.data.color = f.iz.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value[:3]
        self.kar.ayarla(t)


RENK = ("#FFC93C", "#FF5B6E", "#4CD2FF", "#8CF06A", "#D07BFF", "#FF9A3C")


def c_sayac(sure):
    """Açılış: pirinç sayaç 1341'den 1926'ya fırlıyor."""
    g = GeceSehri([(-2.1, 4.7, -.42, RENK[0], 1.9), (2.1, 5.5, -.30, RENK[1], 1.9), (.1, 6.9, -.16, RENK[2], 1.8), (.2, 5.9, .62, RENK[5], 1.8), (-2.6, 3.4, .95, RENK[4], 1.4), (2.5, 3.8, 1.35, RENK[3], 1.4),
                   (-1.2, 6.2, 1.95, RENK[0], 2.1), (1.7, 5.2, 2.08, RENK[1], 1.9)])
    s = Sayac((0, 0, .02))
    b, dur = .10, 1.93
    pat = Patlama([kivilcim_mesh(.0085), kivilcim_mesh(.006, "#FFF3D0", 1.8)], 110, (0, -.12, .30), (1.0, 2.6), (0, -.35, 1), .9, 2.4, 1.2, sure=1.2)
    yan = [Patlama([kivilcim_mesh(.005)], 34, (x, -.05, 0), (.8, 1.9), (x, -.3, .5), .7, 2.6, 1.4, sure=.8, tohum=8 + i) for i, x in enumerate((-.72, .72))]
    ha = hale(1.25, "#FFC24A", .55)
    ha.location = (0, 1.3, .05)
    c = Kamera(35)

    def yil(t):
        p = float(np.clip((t - b) / (dur - b), 0, 1))
        p = p * p * (3 - 2 * p)
        q = t - dur
        return 1341 + 585 * p + (.30 * math.exp(-7 * q) * math.sin(24 * q) if q > 0 else 0)

    def kare(t):
        v = yil(t)
        hiz = abs(v - yil(t - 1 / 24))
        g.ayarla(t)
        q = t - dur
        s.ayarla(v, hiz, .14 + (.75 * math.exp(-1.6 * q) if q > 0 else 0))
        tit = .010 * min(1, hiz / 12) * (1 if q < 0 else 0)
        s.kok.location = (tit * math.sin(t * 91), 0, .02 + tit * math.sin(t * 77 + 1))
        z = 1 + (.10 * math.exp(-6 * q) * math.cos(16 * q) if q > 0 else 0)
        s.kok.scale = (z, 1, z)
        ha.scale = (max(1e-4, gecis(t, .5, 1.8) * (1 + .5 * math.exp(-3 * max(0, q)))),) * 3
        pat.ayarla(q)
        for i, k in enumerate(yan):
            k.ayarla((t - .35 - .22 * i) % .75 if .35 + .22 * i < t < dur else -1)
        k = yumusat(t / sure)
        c.bak(np.array([.16 - .26 * k, -2.42 + .16 * k + .10 * math.exp(-5 * max(0, q)) * (q > 0), .10]) + el_titremesi(t, .006), (0, 0, .155))
    return kare


def c_mutlu(sure):
    """Kapanış: sayaç 2027'yi gösteriyor, konfeti ve havai fişek."""
    g = GeceSehri([(-2.2, 5.2, -.25, RENK[3], 1.9), (2.1, 6.1, .02, RENK[0], 2.1), (.1, 7.2, .30, RENK[1], 1.9), (-2.5, 3.7, .55, RENK[2], 1.5), (2.6, 4.1, .80, RENK[4], 1.6), (-.9, 6.4, 1.05, RENK[5], 2.1)])
    s = Sayac((0, 0, .02))
    ko = konfeti_mesh()
    pat = [Patlama(ko, 90, (x, -.35, -.55), (3.0, 5.4), (-x * .55, -.10, 1), .55, 2.6, 1.5, (.7, 1.3), 5 + i, 2.6, False) for i, x in enumerate((-.75, .75))]
    ha = hale(1.35, "#FFC24A", .6)
    ha.location = (0, 1.3, .05)
    c = Kamera(35)

    def kare(t):
        p = float(yumusat(t / .30))
        v = 1926 + 101 * p
        hiz = 101 * (p - float(yumusat((t - 1 / 24) / .30)))
        g.ayarla(t)
        q = t - .30
        s.ayarla(v, hiz, .16 + (.8 * math.exp(-1.5 * q) if q > 0 else 0))
        z = 1 + (.10 * math.exp(-6 * q) * math.cos(16 * q) if q > 0 else 0)
        s.kok.scale = (z, 1, z)
        for k in pat:
            k.ayarla(t - .22)
        k = yumusat(t / sure)
        c.bak(np.array([-.10 + .26 * k, -2.26 - .16 * k, .10]) + el_titremesi(t, .006), (0, 0, .155))
    return kare


# ---------------------------------------------------------------- yatak odası
PIJAMA = ("#A9C3E6", "#F3F0E8")


def uykucu():
    """Yatakta yatan / fırlayıp oturan adam. kalk: 0 yatıyor, 1 oturuyor."""
    d = dict(kalk=0.0, saskin=0.0, t=0.0)

    def poz(_):
        k, s, t = d["kalk"], d["saskin"], d["t"]
        eller = ((.30 - .06 * s, .20 + .30 * s, 1.06 + .16 * s), (.30 - .06 * s, -.20 - .30 * s, 1.06 + .16 * s))
        return dict(eller=eller, goz=1.42 * s, agiz=(.10 + .06 * math.sin(t * 3.1)) * (1 - k) + .85 * s, kas=1.1 * s, bas=(.05 * math.sin(t * 34) * s * math.exp(-3 * max(0, t - .5)), .06 - .10 * s), egim=.02 * k)

    def durus(_):
        k, t = d["kalk"], d["t"]
        a = -.80 * (1 - k)
        nefes = .012 * math.sin(t * 2.6) * (1 - k)
        O = .84
        return tas(0, -.96, .60 + nefes + d.get("zip", 0)) @ rot("X", a) @ rot("Z", -math.pi / 2) @ np.diag([O, O, O, 1.0]) @ tas(0, 0, -.90)
    k = Kisi((0, 0, 0), 0, 1, poz, durus, giysi=m_cizgili(*PIJAMA, n=16), sac="#5A3A22", biyik="#5A3A22", takke=m_cizgili("#C62F3B", "#F6F1E4", 5, 0, .0), etek=False)
    return k, d


def oda(sabah, yapraklar):
    ev_odasi(sabah)
    y = Yatak()
    t = Takvim(0, 1.74, yapraklar)
    s = DuvarSaati(.50, 1.90)
    komodin(.88)
    l = GazLambasi((.80, -.33, .58), 11, isikli=not sabah)
    cs = calar_saat()
    cs.location, cs.rotation_euler = (.96, -.42, .58), (0, 0, -.35)
    return y, t, s, l, cs


def kar_disari():
    """Pencerenin önünde yağan kar."""
    return Ucusan([GeceSehri._kar_tane()], 46, (-.86, -.045, 1.28), (.36, .004, 1.20), (.5, 1.1), .30, 5, .4, yon=-1)


def c_gece(sure):
    """31 Aralık gecesi: adam uyuyor, duvarda 1341."""
    oda_havasi("#3B4A7C", .50, "#141830", .02, .4)
    y, tk, sa, la, cs = oda(False, ("yaprak_31",))
    k, d = uykucu()
    kar = kar_disari()
    zz = [yazi3("Z", b, m_plastik("zzz", "#DCE9FF", isima=.45), .022, .004, kenar=m_plastik("zzz_k", "#5E8FE0")) for b in (.12, .15, .19)]
    alan_isigi((-1.0, -.6, 2.2), (0, -.9, .9), 16, .9, "#7FA4FF")
    alan_isigi((.6, -2.6, 2.6), (0, -.1, 1.6), 26, 1.1, "#FFCF98")
    c = Kamera(35)

    def kare(t):
        d.update(kalk=0.0, saskin=0.0, t=t)
        k.ayarla(t)
        y.ayarla(t, 0)
        tk.ayarla(t, -1, .10)
        sa.ayarla(-2 + t / 6, t)
        la.ayarla(t)
        kar.ayarla(t)
        for i, o in enumerate(zz):
            p = (t * .62 + i / 3 + .10) % 1
            o.location = (.17 + .20 * p + .03 * math.sin(6 * p + i), -.62 - .16 * p, 1.20 + .42 * p)
            o.rotation_euler = (0, .25 * math.sin(4 * p + i), 0)
            o.scale = (max(1e-4, math.sin(math.pi * min(1, p * 1.05)) ** .6),) * 3
        q = yumusat(t / sure)
        c.bak(np.array([.20 - .10 * q, -2.80 + .30 * q, 1.76]) + el_titremesi(t, .006), (0, -.1, 1.10 + .06 * q))
    return kare


def c_yaprak(sure):
    """Takvime yaklaşıyoruz: 31 / 1341; saat gece yarısını vuruyor."""
    oda_havasi("#3B4A7C", .50, "#141830", .02, .4)
    y, tk, sa, la, cs = oda(False, ("yaprak_31", "yaprak_1"))
    y.ayarla(0, 0)
    alan_isigi((-.9, -1.5, 2.2), (0, 0, 1.8), 7, .7, "#8FB0FF")
    alan_isigi((.55, -1.6, 2.1), (0, 0, 1.78), 15, .5, "#FFCB8A")
    c = Kamera(35)

    def kare(t):
        son = sure - .42
        sa.ayarla(-1.2 + 1.2 * min(1, t / son) if t < son else 0, t)
        la.ayarla(t)
        tk.ayarla(t, -1, .10 + .75 * gecis(t, son, sure))
        q = yumusat(t / (sure * .8))
        vur = .006 * math.exp(-6 * max(0, t - son)) * (t > son)
        c.bak(np.array([.20 - .19 * q, -1.62 + .37 * q, 1.70 - .02 * q]) + el_titremesi(t, .003) + [vur * math.sin(t * 80), 0, vur * math.sin(t * 95)], (.13 - .13 * q, 0, 1.735 - .030 * q))
    return kare


def c_kopar(sure):
    """Gün doğuyor, yaprak kopuyor: 1 / 1926."""
    oda_havasi("#C9D4EE", .5, "#1C1C2C", .02, .4)
    y, tk, sa, la, cs = oda(True, ("yaprak_31", "yaprak_1"))
    y.ayarla(0, 0)
    w = bpy.context.scene.world.node_tree.nodes["Background"].inputs["Strength"]
    gu = spot((-1.9, -1.9, 2.5), (.05, 0, 1.78), 0, 34, .55, "#FFD08A", .05)
    do = alan_isigi((.7, -1.7, 2.3), (0, 0, 1.8), 0, .9, "#FFF0D8")
    ma = alan_isigi((-.9, -1.5, 2.2), (0, 0, 1.8), 7, .7, "#8FB0FF")
    pat = Patlama([kivilcim_mesh(.0036), kivilcim_mesh(.0028, "#FFF3D0", 1.8)], 90, (0, -.07, 1.68), (.35, 1.1), (0, -.8, .5), 1.0, .8, 1.5, sure=1.3)
    ha = hale(.46, "#FFD27A", .38)
    ha.location = (0, -.030, 1.67)
    c = Kamera(35)
    an = 1.02

    def kare(t):
        g = gecis(t, .0, .95)
        w.default_value = .28 + .50 * g
        gu.data.energy, do.data.energy, ma.data.energy = 170 * g, 26 * g, 8 * (1 - g)
        q = t - an
        tk.ayarla(t, q, .45 * gecis(t, .3, an) if q < 0 else 0)
        sa.ayarla(420 + t * 3, t)
        pat.ayarla(q - .34)
        ha.scale = (max(1e-4, gecis(q, .3, .8)),) * 3
        k = yumusat(max(0, q - .25) / 1.6)
        c.bak(np.array([-.02 - .05 * t / sure, -1.36 + .26 * k, 1.66]) + el_titremesi(t, .003), (0, 0, 1.710))
    return kare


def c_uyan(sure):
    """'...uyandı!': adam yataktan fırlıyor, çalar saat zıplıyor."""
    oda_havasi("#C6D3F0", .85, "#2A2A38", .01, .3)
    y, tk, sa, la, cs = oda(True, ("yaprak_1",))
    k, d = uykucu()
    spot((-2.2, -2.3, 2.7), (.05, -.6, 1.2), 330, 46, .5, "#FFD494", .06)
    alan_isigi((1.0, -2.8, 2.5), (0, -.4, 1.3), 48, 1.1, "#FFF1DC")
    kr = m_plastik("unlem", "#FF3B30", isima=.15)
    un = [yazi3(m, .20, kr, .045, .007, kenar=m_plastik("unlem_k", "#FFFFFF", isima=.2)) for m in ("!", "?")]
    c = Kamera(35)

    def kare(t):
        p = float(np.clip((t - .06) / .26, 0, 1))
        kk = 1 - (1 - p) ** 3
        d.update(kalk=kk + .06 * math.sin(p * math.pi) * (p < 1), saskin=gecis(t, .14, .30), t=t, zip=.12 * math.sin(math.pi * float(np.clip((t - .08) / .34, 0, 1))))
        k.ayarla(t)
        y.ayarla(t, kk)
        tk.ayarla(t)
        sa.ayarla(480 + t, t)
        z = abs(math.sin(t * 21))
        cs.location = (.96 + .006 * math.sin(t * 90), -.42, .58 + .030 * z)
        cs.rotation_euler = (0, .13 * math.sin(t * 63), -.35)
        for i, o in enumerate(un):
            s = zipla(t - .26 - .07 * i, .30)
            o.scale = (s,) * 3
            o.location, o.rotation_euler = (.31 + .13 * i, -1.0, 1.36 + .02 * math.sin(t * 9 + i)), (0, .16 + .10 * math.sin(t * 11 + i), 0)
        q = yumusat(t / sure)
        sar = .012 * math.exp(-7 * max(0, t - .20)) * (t > .20)
        c.bak(np.array([.10, -2.74 + .20 * q, 1.74]) + [sar * math.sin(t * 77), 0, sar * math.sin(t * 91)], (0, -.1, 1.13))
    return kare


# ---------------------------------------------------------------- Hicret: çöl yolu ve yıllar
def dev_rakam(yazi, boy):
    """Kumun üstünde duran dev altın yıl. Altı orijinde, -Y'ye bakar. Dönen: (kök, hale)"""
    kok = ekle(bpy.data.objects.new("yil", None))
    o = yazi3(yazi, boy, malzeme("yil_altin", srgb("#FFB93A"), .25, metal=.75, kat=.4, isima=.42), boy * .22, boy * .022, kenar=malzeme("yil_kenar", srgb("#A8641C"), .35, metal=.7, isima=.10))
    o.parent, o.location = kok, (0, 0, boy * .5 - .04 * boy)
    h = hale(boy * 1.15, "#FFB84A", .40)
    h.parent, h.location = kok, (0, boy * .2, boy * .5)
    return kok, h


def hurma(boy=4.2, tohum=0):
    y, r = Yapi(), np.random.default_rng(tohum)
    gv, yp = malzeme("hurma_govde", srgb("#7A5634"), .9, leke=.4, leke_olcek=9, kabart=(22, .6)), malzeme("hurma_yaprak", srgb("#4E6B33"), .7, leke=.3, leke_olcek=3, saydam=.2)
    e = r.uniform(-.5, .5, 2)
    q = np.linspace(0, 1, 26)
    yol = np.stack([e[0] * q ** 2, e[1] * q ** 2, boy * q], -1)
    y.boru(yol, .13 - .05 * q + .012 * np.sin(q * 26 * 2.4), gv, n=12)
    for i in range(17):
        a, k = TAU * i / 17 + r.uniform(-.1, .1), r.uniform(.1, .9)
        u = np.array([math.cos(a), math.sin(a), 0])
        n = np.array([-math.sin(a), math.cos(a), 0])
        s = np.linspace(0, 1, 13)
        L = r.uniform(1.6, 2.1)
        orta = yol[-1] + s[:, None] * L * u * (.75 + .25 * k) + np.outer(.75 * k * np.sin(s * 2.2) - 1.15 * s ** 2.2, [0, 0, 1])
        w = .24 * np.sin(math.pi * np.clip(s * .94 + .05, 0, 1)) ** .6
        for t_ in (-1, 1):
            P = np.stack([orta, orta + t_ * w[:, None] * n - np.outer(w * .55, [0, 0, 1])], 1)
            P[1::2, 1] = P[1::2, 0] + (P[1::2, 1] - P[1::2, 0]) * .45                # testere kenar
            y.izgara(P, yp)
    return y.mesh("hurma", 0)


def c_hicret(sure):
    """Yıllar Hicret'ten sayılıyor: çölde 1'den 1341'e uzanan ışıklı yol ve dev yıllar."""
    oda_havasi("#5A5C9A", .75, "#7C5A80", .006, .75)
    def h(x, y):
        k = np.clip((np.abs(x) - 1.9) / 4.5, 0, 1)
        return k * k * (1.5 * np.sin(x * .42 + 1.1 * np.sin(y * .16)) ** 2 + .7 * np.sin(y * .31 + x * .2) + .5) + .03 * np.sin(x * 2.1 + y * 1.3)
    def kum(nt, b, tc):
        sx = _dugum(nt, "ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Object"], sx.inputs[0])
        g = _gurultu(nt, tc.outputs["Object"], .7)
        d = _mat(nt, "SINE", _mat(nt, "ADD", _mat(nt, "MULTIPLY", sx.outputs[1], 26.0), _mat(nt, "ADD", _mat(nt, "MULTIPLY", sx.outputs[0], 7.0), _mat(nt, "MULTIPLY", g, 16.0))))
        bp = _dugum(nt, "ShaderNodeBump")
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .55, .035
        nt.links.new(d, bp.inputs["Height"])
        nt.links.new(bp.outputs[0], b.inputs["Normal"])
    arazi(h, (-26, 26), (-8, 74), 150, 220, malzeme("kum", srgb("#D7A06A"), .95, leke=.12, leke_olcek=.4, kur=kum), "kum")
    gk = resimli("gok", 150, 112.5, m_resim("col_gok", 1, isima=1.0))
    yer = [(0, 0, "1", 1.55), (1.25, 5.4, "250", 1.05), (-1.25, 10.4, "500", 1.05), (1.45, 15.6, "1000", 1.05), (0, 22.0, "1341", 1.55)]
    ts = []
    for i, (x, y, m, by) in enumerate(yer):
        son = i == len(yer) - 1
        k, ha = dev_rakam(m, by)
        k.location, k.rotation_euler = (x, y, h(np.array(x), np.array(y))), (0, 0, -.20 * np.sign(x))
        l = lamba((x, y - .9, 1.1 if not son else 1.7), 0, "#FFB24A", .15)
        ts.append((k, ha, l, y, son))
    top = kivilcim_mesh(.030, "#FFC95A", 2.2)                     # yıldan yıla giden ışıklı noktalar
    for j in np.arange(1.2, 20.8, .42):
        x = np.interp(j, [0, 5.4, 10.4, 15.6, 22], [0, .55, -.55, .60, 0])
        nesne("yol", top, (x, j, float(h(np.array(x), np.array(j))) + .03))
    for i, (x, y) in enumerate(((-3.3, 3.5), (3.6, 7.8), (-3.6, 13.5), (4.1, 18), (-3.8, 21.5), (4.4, 25), (-5.4, 8.2), (6.2, 13))):
        nesne("hurma", hurma(3.4 + (i * 37 % 10) * .14, i), (x, y, float(h(np.array(x), np.array(y))) - .1), i * 1.3)
    gunes((.5, .55, -.45), 1.7, "#FFC38E", .10)
    gunes((-.4, .8, -.55), .9, "#A9B4FF", .2)
    toz = Ucusan([kivilcim_mesh(.011, "#FFDFA0", 1.6)], 60, (0, 12, .1), (2.6, 13, 2.6), (.5, 1.2), .10, 3, .5)
    c = Kamera(35)

    def kare(t):
        p = float(np.clip((t - .75) / (sure - .95), 0, 1))
        p = p ** 1.6 * (1 + .6 * (1 - p)) if p < 1 else 1.0
        y = -3.55 + .22 * t + 20.4 * p
        x = .34 * math.cos(p * 5.2) * (1 - p) + .10 * (1 - p)
        z = 1.28 + .45 * math.sin(p * math.pi) + .12 * p
        for k, ha, l, yy, son in ts:
            g = gecis(y, yy - 7.5, yy - 4.0) if not son else gecis(p, .55, .92)
            l.data.energy = (70 if not son else 130) * g
            ha.scale = (max(1e-4, g),) * 3
        toz.ayarla(t)
        gk.location = (0, y + 112, 1.2 + 112.5 * .5 - 6)
        c.bak(np.array([x, y, z]) + el_titremesi(t, .008), (x * .25, y + 4.2, 1.02 + .20 * p + .10 * math.sin(p * math.pi)))
    return kare


# ---------------------------------------------------------------- Meclis
class Vekil:
    """Arkadan görünen milletvekili; an saniyesinde elini kaldırır."""

    def __init__(self, x, y, z, an, olcek=.92, faz=0.0, **kw):
        self.an, self.f, self.kw = an, faz, dict(gozluk=None, **kw)
        self.m, _ = adam(*self._poz(0)[:2], bas=self._poz(0)[2], **self.kw)
        self.o = nesne("vekil", self.m, (x, y, z - .9 * olcek), math.pi / 2, olcek=olcek)

    def _poz(self, t):
        p = float(np.clip((t - self.an) / .30, 0, 1))
        p = 1 - (1 - p) ** 3
        return ((.36, .20, 1.02), (.36 - .26 * p, -.20 - .08 * p, 1.02 + 1.00 * p + .012 * math.sin(t * 8 + self.f) * p)), .04, (.12 * math.sin(self.f * 3) + .05 * math.sin(t * 2 + self.f), .02)

    def ayarla(self, t):
        e, g, b = self._poz(t)
        V, _ = adam(e, g, bas=b, yalniz_v=True, **self.kw)
        self.m.vertices.foreach_set("co", V.ravel())
        self.m.update()


def c_meclis(sure):
    """Meclis bunu değiştirdi: eller kalkıyor, levha 1341'den 1926'ya dönüyor."""
    oda_havasi("#8F85A0", .55, "#1C1410", .03, .5)
    ah, koyu, al = m_tahta("meclis", "#7E4A26", "#36190A", puruz=.35, yag=.3), m_tahta("meclis_koyu", "#5E341A", "#260F06", puruz=.35, yag=.3), m_altin()
    duzlem("duvar", (-4, 4), 0, (0, 7), malzeme("meclis_duvar", srgb("#E4D3AE"), .9, leke=.12, leke_olcek=1.5))
    duzlem("zemin", (-4, 4), (-8, 0), 0, kumas("#7A1A24"))
    y = Yapi()
    for i in range(12):                                         # lambri
        x = -3.9 + i * .66
        y.kutu((x, -.05, 0), (x + .63, 0, 2.05), koyu, .02)
        y.kutu((x + .08, -.075, .25), (x + .55, -.04, 1.85), ah, .02)
    y.kutu((-4, -.10, 2.05), (4, 0, 2.16), ah, .02)
    for i, (b, h0, h1, d) in enumerate(((1.75, 0, .50, 2.25), (1.25, .50, .92, 1.65), (.72, .92, 1.34, 1.05))):      # üç katlı kürsü
        y.kutu((-b, -d, h0), (b, -.1, h1), ah, .02)
        y.kutu((-b - .04, -d - .04, h1 - .05), (b + .04, -.1, h1 + .01), koyu, .012)
        for k in range(int(b * 4)):
            x = -b + .12 + k * (2 * b - .24) / max(1, int(b * 4) - 1)
            y.kutu((x - .05, -d - .018, h0 + .08), (x + .05, -d, h1 - .10), koyu, .008)
    y.nesne("kursu", 30)
    bk, _ = adam(((.34, .22, 1.10), (.34, -.22, 1.10)), .06, govde="#23262F", sac="#6E6E70", gozluk="#17171A", kravat="#1D2B45", sakal="#8A8A8A")
    nesne("baskan", bk, (0, -.52, .72), -math.pi / 2, olcek=.90)
    P = []
    for s in (-1, 1):                                           # bayraklar
        def fn(u, v, t, s=s):
            x = s * (.03 + .60 * u * (1 - .30 * (1 - v)))
            return np.stack([x, -.05 - .07 * np.sin(u * 11 + 1.4 * v) * (.3 + u), .95 * (v - .5) - .35 * u ** 1.5 * (1 - .3 * v)], -1)
        k = Kumas("bayrak", fn, 26, 14, m_resim("turk_bayragi", .7))
        k.o.location = (s * 1.12, -.95, 2.26)
        d = Yapi()
        d.boru(np.array([[0, 0, 0], [0, 0, 1.5], [0, 0, 2.95]]), .022, al, n=12)
        d.kure(.05, al, c=(0, 0, 2.98), nu=8, nv=14)
        d.nesne("gonder", 40).location = (s * 1.12, -.95, 0)
    lv = ekle(bpy.data.objects.new("levha", None))
    lv.location = (0, -.22, 3.06)
    on, ark = resimli("p1", 1.60, .80, m_resim("pano_1341", .4, isima=.25), kalin=0), resimli("p2", 1.60, .80, m_resim("pano_1926", .4, isima=.45), kalin=0)
    on.parent, on.location = lv, (0, -.032, 0)
    ark.parent, ark.location, ark.rotation_euler = lv, (0, .032, 0), (math.pi, 0, 0)
    y = Yapi()
    y.kutu((-.84, -.03, -.44), (.84, .03, .44), al, .02)
    y.nesne("levha_kasa", 30).parent = lv
    y = Yapi()
    for s in (-1, 1):
        y.boru(np.array([[s * .90, 0, 0], [s * .90, 0, .6], [s * .90, 0, 1.4]]), .022, al, n=10)
        y.boru(np.array([[s * .90, 0, 0], [s * .87, 0, 0], [s * .83, 0, 0]]), .026, al, n=10)
    y.nesne("levha_aski", 40).location = (0, -.22, 3.06)
    R = ("#2C3242", "#4A3A30", "#33443E", "#54483A", "#2A2A32", "#3E3350")
    S = ("#2B1C12", "#6E6A66", "#17130F", "#8C8680", "#4A3018")
    vk = []
    for r, (yy, zz, xs) in enumerate(((-3.35, .62, (-1.35, -.48, .44, 1.32)), (-4.55, .92, (-.95, -.02, .92)))):
        m = Yapi()
        m.kutu((-2.6, yy + .30, 0), (2.6, yy + .38, zz + .32), ah, .015)
        m.kutu((-2.6, yy + .18, zz + .30), (2.6, yy + .56, zz + .345), koyu, .012)
        m.nesne("sira", 30)
        for i, x in enumerate(xs):
            j = r * 4 + i
            vk.append(Vekil(x, yy, zz + .16, .08 + .055 * ((j * 5) % 7), .92, j * 1.7, govde=R[j % 6], sac=S[j % 5]))
    alan_isigi((0, -2.4, 4.6), (0, -.6, 1.8), 210, 1.6, "#FFDDA8")
    alan_isigi((-2.6, -5.8, 3.6), (0, -3, 1.6), 120, 1.4, "#FFE7C8")
    spot((0, -3.6, 4.6), (0, -.2, 3.0), 150, 34, .6, "#FFF2D8", .1)
    pat = Patlama([kivilcim_mesh(.012)], 60, (0, -.4, 3.06), (.8, 2.2), (0, -.8, .4), 1.0, 1.6, 1.4, sure=.9)
    c = Kamera(35)

    def kare(t):
        for v in vk:
            v.ayarla(t)
        p = gecis(t, .42, .80)
        q = t - .80
        lv.rotation_euler.x = math.pi * p + (.16 * math.exp(-7 * q) * math.sin(22 * q) if q > 0 else 0)
        pat.ayarla(q + .05)
        k = yumusat(t / sure)
        c.bak(np.array([.24 - .30 * k, -6.75 + .55 * k, 2.50]) + el_titremesi(t, .010), (0, -.8, 2.44))
    return kare


# ---------------------------------------------------------------- altı günlük domino
def c_domino(sure):
    """26 Aralık'tan 1 Ocak'a altı taş: devrile devrile 1926'ya çarpıyor."""
    oda_havasi("#8E9CC4", .75, "#1C1712", .02, .4)
    duzlem("masa", (-2.5, 2.5), (-3, 3), 0, m_tahta("domino_masa", "#B06E3A", "#6A3A1A", serit=0, puruz=.38, yag=.25))
    duzlem("duvar", (-3, 3), 2.6, (-.2, 4), malzeme("domino_duvar", srgb("#24456E"), .9, leke=.25, leke_olcek=1.5))
    H, D, W, A = .30, .042, .20, .180
    kr = malzeme("domino_yan", srgb("#31507F"), .35, kat=.4)

    def blok(ad, w, h, d, yan):
        y = Yapi()
        y.kutu((-w / 2, -d, 0), (w / 2, 0, h), yan, .006)        # dönme ekseni: arka alt kenar
        y.izgara(np.array([[[-w / 2 + .005, -d - .0006, .005], [-w / 2 + .005, -d - .0006, h - .005]], [[w / 2 - .005, -d - .0006, .005], [w / 2 - .005, -d - .0006, h - .005]]], float), m_resim(ad, .45, kat=.3))
        return y.nesne(ad, 20)
    bl = []
    for i in range(6):
        o = blok(f"blok_{26 + i}", W, H, D, kr)
        o.location = (-.17 + .042 * i, -.50 + A * i + D, 0)
        bl.append(o)
    son = blok("blok_1", .40, .60, .075, malzeme("domino_al", srgb("#C8202B"), .3, kat=.6))
    y_son = -.50 + A * 6 + .075
    son.location = (.12, y_son, 0)
    kn = resimli("kanun", .30, .40, m_resim("kanun", .85))
    kn.location = (.15, -.60, .004)
    kn.rotation_euler = (-math.pi / 2, 0, -.22)
    alan_isigi((-1.3, -1.6, 2.0), (0, .1, .1), 78, .7, "#FFE6C4")
    alan_isigi((1.5, .2, 1.6), (0, .3, .1), 34, .8, "#A9C4FF")
    is_ = spot((.1, -.5, 2.1), (.12, y_son, .32), 0, 30, .5, "#FFE9B8", .05)
    ha = hale(.62, "#FFC24A", .55)
    ha.location = (.12, y_son + .06, .32)
    pat = Patlama([kivilcim_mesh(.0045), kivilcim_mesh(.0036, "#FFF3D0", 1.8)] + konfeti_mesh(b=.012), 120, (.12, y_son - .10, .42), (.7, 1.9), (0, -.35, 1), .9, 1.8, 1.5, sure=1.5)
    c = Kamera(35)
    tc = math.asin((A - D) / H)                                  # taşın öndekine değdiği açı
    t0, T = .52, .205

    def acilar(t):
        th = [0.0] * 7
        n = (t - t0) / T
        if n <= 0:
            return th
        k = min(5, int(n))
        th[k] = tc * (min(1.0, n - k) ** (1.8 if k == 0 else 1.35))
        for i in range(k - 1, -1, -1):
            f = th[i + 1]
            th[i] = f + math.asin(float(np.clip((A * math.cos(f) - D) / H, 0, 1)))
        return th

    def kare(t):
        for o, a in zip(bl, acilar(t)):
            o.rotation_euler.x = -a
        q = t - (t0 + 6 * T)
        g = gecis(q, 0, .16)
        son.rotation_euler.x = -(.085 * math.exp(-4.5 * q) * abs(math.sin(13 * q)) if q > 0 else 0)
        z = 1 + (.07 * math.exp(-5 * q) * math.sin(15 * q) if q > 0 else 0)
        son.scale = (z, 1, z)
        is_.data.energy = 60 * g
        ha.scale = (max(1e-4, g),) * 3
        pat.ayarla(q)
        k = float(yumusat((t - .30) / 1.60))                      # kamera devrilen taşlarla birlikte ilerler
        r = .010 * math.exp(-7 * max(0, q)) * (q > 0)
        h = np.array([-.13, -.47, .16]) * (1 - k) + np.array([.10, y_son, .365]) * k
        c.bak(h + np.array([.16, -.84, .80]) * (1 - k) + np.array([-.10, -1.10 - .05 * yumusat((t - 1.8) / 1.2), .60]) * k + el_titremesi(t, .005) + [r * math.sin(t * 83), 0, r * math.sin(t * 97)], h)
    return kare


# ---------------------------------------------------------------- 585 yaş pastası
def pasta(yer, r=.27):
    """İki katlı pasta, üstünde 585 rakam mumları ve bir sürü küçük mum. Dönen: alev nesnesi."""
    kr, pe, al = malzeme("krema", srgb("#FFF6EA"), .45, kat=.2), malzeme("pembe", srgb("#F58CA8"), .45, kat=.3), malzeme("tabak", srgb("#EDEFF5"), .15, kat=.8)
    y, a = Yapi(), Yapi()
    y.donel([(0, r * .5, r * .5), (.012, r * 1.22, r * 1.22), (.022, r * 1.25, r * 1.25), (.020, r * 1.1, r * 1.1)], al, n=48, kapak=True)
    al_ = m_isik("pasta_alev", "#FFB84A", 12)
    for r0, z0, h, m in ((r, .022, .125, pe), (r * .66, .147, .105, kr)):
        y.donel([(z0, r0, r0), (z0 + h * .9, r0, r0), (z0 + h, r0 - .012, r0 - .012), (z0 + h + .001, .001, .001)], m, n=56)
        n = int(26 * r0 / r)
        for i in range(n):
            t = TAU * i / n
            y.kure((.021, .021, .018), kr if m is pe else pe, c=(r0 * math.cos(t), r0 * math.sin(t), z0 + .010), nu=7, nv=10)
            y.kure((.018, .018, .014 + .020 * abs(math.sin(i * 2.4))), kr if m is pe else pe, c=((r0 - .004) * math.cos(t), (r0 - .004) * math.sin(t), z0 + h - .012), nu=7, nv=10)
    R = ("#FF4B4B", "#FFD23C", "#46C6FF", "#59DB7C", "#B77BFF")
    for k, (rr, z, n) in enumerate(((r * .84, .147, 30), (r * .55, .252, 18))):
        for i in range(n):
            t = TAU * (i + .5 * k) / n
            if k == 1 and math.sin(t) < .1:                       # öndeki rakam mumlarına yer
                continue
            p = np.array([rr * math.cos(t), rr * math.sin(t), z])
            y.boru(np.array([p, p + [0, 0, .03], p + [0, 0, .062]]), .0048, malzeme("mum" + R[i % 5], srgb(R[i % 5]), .4), n=8)
            a.donel([(.066, .001, .001), (.072, .0062, .0062), (.080, .0058, .0058), (.098, .0004, .0004)], al_, n=9, M=tas(*p))
    o = y.nesne("pasta", 40)
    o.location = yer
    for i, m in enumerate("585"):
        g = yazi3(m, .190, m_plastik("rakam_mum", "#E8262E", isima=.15), .034, .005, kenar=m_plastik("rakam_mum_k", "#FFE9C4"))
        g.location = np.array(yer) + [(i - 1) * .118, -.115, .252 + .100]
        a.donel([(0, .001, .001), (.009, .011, .011), (.022, .010, .010), (.050, .0006, .0006)], al_, n=12, M=tas((i - 1) * .118, -.115, .252 + .200))
    al2 = a.nesne("alevler", 80)
    al2.location = yer
    al2.visible_shadow = False
    return o, al2


class Sakal:
    """Çeneden masaya inip masa boyunca kameraya uzayan ak sakal. boy: 0-1."""

    def __init__(self, cene, masa_z, on_y):
        self.c, self.z, self.oy, self.b = np.asarray(cene, float), masa_z, on_y, 0.0
        yol = _ara([self.c, self.c + [0, -.070, -.10], self.c + [0, -.10, -.24], [self.c[0], self.c[1] - .16, masa_z + .055], [self.c[0], self.c[1] - .30, masa_z + .035],
                    [self.c[0], (self.c[1] + on_y) / 2, masa_z + .040], [self.c[0], on_y + .03, masa_z + .038], [self.c[0], on_y - .035, masa_z - .03], [self.c[0], on_y - .050, masa_z - .22], [self.c[0], on_y - .045, masa_z - .50]], 8)
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(yol, axis=0), axis=1))]
        self.yol, self.d = yol, d
        def tel(nt, b, tc):                                       # boydan boya tel tel
            sx = _dugum(nt, "ShaderNodeSeparateXYZ")
            nt.links.new(tc.outputs["UV"], sx.inputs[0])
            g = _gurultu(nt, tc.outputs["Object"], 7)
            d = _mat(nt, "SINE", _mat(nt, "ADD", _mat(nt, "MULTIPLY", sx.outputs[1], 120.0), _mat(nt, "ADD", _mat(nt, "MULTIPLY", g, 9.0), _mat(nt, "MULTIPLY", sx.outputs[0], 14.0))))
            nt.links.new(_rampa(nt, _mat(nt, "ADD", .5, _mat(nt, "MULTIPLY", d, .5)), [(0, srgb("#D3D1D6")), (.40, srgb("#EFEDEA")), (1, srgb("#FFFFFF"))]), b.inputs["Base Color"])
        m = malzeme("sakal_tel", puruz=.8, kur=tel)
        self.k = Kumas("sakal", self._fn, 70, 27, m)

    def _fn(self, u, v, t):
        L = .085 + (self.d[-1] - .085) * self.b
        s = u * L
        P = np.stack([np.interp(s, self.d, self.yol[:, i]) for i in range(3)], -1)
        w = 2 * v - 1
        uc = np.clip((u - .35) / .65, 0, 1)                       # ucu sivrilir
        gen = (.092 + .034 * np.clip(s / .3, 0, 1) + .012 * np.sin(s * 9)) * np.clip(1 - uc ** 1.7, 0, 1) ** .8 * (1 + .06 * np.sin(s * 21))
        kal = .034 * np.sqrt(np.clip(1 - w ** 2, 0, 1)) * (1 + .22 * np.sin(w * 13 + 2.2 * np.sin(s * 15))) * np.clip((1 - u) * 8, 0, 1)
        dy = np.gradient(P[:, 0, 1]) if u.shape[0] > 1 else 0
        dz = np.gradient(P[:, 0, 2])
        n = np.stack([np.zeros(len(dy)), dz, -dy], -1)
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        n *= np.sign(n[:, 2:3] - n[:, 1:2] + 1e-6)
        return P + np.stack([w * gen + .022 * np.sin(s * 9 + 1) * np.clip(s / .2, 0, 1), 0 * s, 0 * s], -1) + n[:, None] * kal[..., None]

    def ayarla(self, t, boy):
        self.b = float(boy)
        self.k.o.hide_render = boy < 0
        self.k.ayarla(t)


def c_pasta(sure):
    """'Kimse 585 yaş almadı': sakal uzuyor uzuyor... puf! Adam aynı adam."""
    oda_havasi("#8C94C4", .60, "#1E1A2C", .02, .4)
    ev_odasi(False, -1.9)
    bk = .92                                                      # masa üstü
    y = Yapi()
    ort = kumas("#F1ECE0", .9)
    y.kutu((-1.3, -1.62, bk - .03), (1.3, -.62, bk), ort, .008)
    y.nesne("masa", 30)
    y = Yapi()
    q = np.linspace(0, 1, 90)
    P = np.stack([np.stack([-1.3 + 2.6 * q, -1.62 - .012 * np.sin(q * 60) * i / 5 - .010 * i / 5, np.full(90, bk - .005 - .08 * i)], -1) for i in range(8)])
    y.izgara(P, ort)
    y.nesne("ortu", 0).data.shade_smooth()
    X = -.27
    _, alv = pasta((.31, -1.10, bk))
    pl = lamba((.31, -1.16, bk + .62), 20, "#FFB45A", .12)
    st = dict(p=0.0, g=0.0, t=0.0)

    def poz(_):
        p, g, t = st["p"], st["g"], st["t"]                       # p: yaşlanma, g: rahatlama
        el = ((.24, .30 + .16 * g, 1.10 + .52 * g + .02 * g * math.sin(t * 12)), (.24, -.30 - .16 * g, 1.10 + .52 * g + .02 * g * math.sin(t * 12 + 1)))
        return dict(eller=el, goz=1.0 + .42 * p * (1 - g) + .1 * g, agiz=.55 * p * (1 - g) + .60 * g, gul=.5 - 1.2 * p * (1 - g) + .5 * g, kas=.9 * p * (1 - g) + .4 * g,
                    bak=((-.25 + .5 * p) * (1 - g), -.9 * p * (1 - g)), bas=(.05 * math.sin(t * 2.3), .05 + .13 * p * (1 - g)))
    ad = Kisi((X, -.50, .02), -math.pi / 2, .92, poz, giysi=kumas("#2F6E8E"), yaka=kumas("#F5F1E6"), sac="#5A3A22", biyik=None, kulah=m_cizgili("#FF5A6E", "#FFE27A", 5, 0, .0))
    sk = Sakal((X, -.655, 1.415), bk, -1.62)
    bi = Yapi()                                                   # beyaz bıyık ve kaş yaşlanınca belirir
    m = malzeme("ak_sakal", srgb("#F4F2EE"), .8)
    for s in (1, -1):
        bi.kure((.052, .022, .019), m, c=(0, 0, 0), nu=9, nv=16, M=tas(.040 * s, 0, 0) @ rot("Y", .34 * s))
    bi = bi.nesne("biyik", 60)
    bi.location = (X, -.668, 1.478)
    ko = konfeti_mesh(b=.015)
    puf = Patlama([_puf_mesh()], 46, (X, -.80, 1.30), (.7, 1.9), (0, -.6, .3), 1.2, .0, 3.2, (.7, 1.8), 3, .75)
    kon = [Patlama(ko, 70, (x, -1.5, 1.0), (2.0, 3.6), (-x * .5, .1, 1), .55, 2.4, 1.5, (.7, 1.3), 6 + i, 2.4, False) for i, x in enumerate((-.85, .85))]
    bay = flama()
    alan_isigi((-1.2, -2.7, 2.5), (0, -.8, 1.3), 48, 1.0, "#FFE4C0")
    alan_isigi((1.4, -2.2, 2.0), (0, -.8, 1.2), 18, .9, "#B9A4FF")
    c = Kamera(35)
    an = 2.26                                                     # "almadı" kelimesi

    def kare(t):
        b = gecis(t, .55, 2.05)
        g = gecis(t, an, an + .16)
        st.update(p=gecis(t, .45, .95), g=g, t=t)
        ad.ayarla(t)
        var = t < an
        k = float(np.clip((t - .40) / .25, 0, 1))
        sk.ayarla(t, (b if t > .40 else -1) if var else -1)
        sk.k.o.scale = (1, 1, 1)
        bi.scale = (max(1e-4, k if var else 0),) * 3
        puf.ayarla(t - an)
        for q_ in kon:
            q_.ayarla(t - an - .05)
        f = .07 * math.sin(t * 17) + .05 * math.sin(t * 29)
        alv.scale = (1, 1, 1 + .35 * f)
        pl.data.energy = 20 * (1 + f)
        q = yumusat(t / 2.0)
        r = .012 * math.exp(-7 * max(0, t - an)) * (t > an)
        c.bak(np.array([.10 - .06 * q, -3.10 + .22 * q, 1.62]) + el_titremesi(t, .006) + [r * math.sin(t * 81), 0, r * math.sin(t * 95)], (.03, -.75, 1.36))
    return kare


def _puf_mesh():
    y = Yapi()
    y.kure(.045, malzeme("puf", srgb("#F7F5F0"), .95, isima=.18), nu=8, nv=12)
    return y.mesh("puf", 80)


def flama():
    """Duvarda renkli flamalar."""
    y = Yapi()
    R = ("#FF4B4B", "#FFD23C", "#46C6FF", "#59DB7C", "#B77BFF")
    q = np.linspace(-1.5, 1.5, 60)
    ip = lambda x: 2.42 - .22 * (1 - ((x * .75) % 1 * 2 - 1) ** 2)
    y.boru(np.array([[x, -.07, ip(x)] for x in q]), .005, kumas("#F3EDDD"), n=6)
    for i, x in enumerate(np.linspace(-1.44, 1.44, 19)):
        z = ip(x)
        y.ucgen([[x - .066, -.072, z], [x + .066, -.072, z], [x, -.085, z - .17]], [[0, 1, 2]], kumas(R[i % 5], .8))
    return y.nesne("flama", 0)


CEKIM = {k[2:]: v for k, v in list(globals().items()) if k.startswith("c_")}

if __name__ == "__main__":
    main(CEKIM)
