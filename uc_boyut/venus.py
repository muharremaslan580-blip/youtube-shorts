"""'Venüs'te bir gün bir yıldan uzun' videosunun çekimleri. Komut düzeni cekimler.py ile aynı. Boylar ve uzaklıklar ölçekli değil, anlatım için."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cekimler import arazi, main, nesne  # noqa: E402
from gezegen import Gunes, astronot, bacaklar, cember_boru, donus_oku, gezegen, m_yol, uzay  # noqa: E402
from kutuphane import _yalniz_kamera, kumas, lamba, m_huzme, m_isik, oda_havasi, spot, yumusat  # noqa: E402
from ortak import Patlama, Ucusan, gecis, hale, kivilcim_mesh, konfeti_mesh, m_altin_isik, m_plastik, m_resim, resimli, yazi3, zipla  # noqa: E402
from sahne import Kamera, alan_isigi, el_titremesi  # noqa: E402
from varlik import Kumas, _ara, halka  # noqa: E402
from yapi import TAU, Yapi, ekle, m_altin, m_tahta, malzeme, rot, srgb, tas  # noqa: E402


class Astro:
    """Ayakta duran astronot; ayak tabanı orijinde, varsayılan yön -Y. poz(t) → astronot() ayarları."""
    BOY = 1.42

    def __init__(self, poz, olcek=1.0, **sabit):
        self.poz, self.sabit = poz, sabit
        self.kok = ekle(bpy.data.objects.new("astro", None))
        ic = ekle(bpy.data.objects.new("astro_ic", None))
        ic.parent, ic.scale, ic.rotation_euler = self.kok, (olcek,) * 3, (0, 0, -math.pi / 2)
        self.ic = ic
        self.m, _ = astronot(**{**sabit, **poz(0)})
        o = ekle(bpy.data.objects.new("astro_govde", self.m))
        o.parent, o.location = ic, (0, 0, -.50)
        b = bacaklar(.42)
        b.parent, b.location = ic, (0, 0, .42)

    def ayarla(self, t):
        V, _ = astronot(yalniz_v=True, **{**self.sabit, **self.poz(t)})
        self.m.vertices.foreach_set("co", V.ravel())
        self.m.update()


class Sayi:
    """Ortada akan gün sayacı: gösterilecek değerler önceden 3D yazıya dökülür."""

    def __init__(self, degerler, boy, yer, renk="#FFFFFF", kenar="#B4471A", isima=.55):
        m, k = m_plastik("sayi" + renk, renk, isima=isima), m_plastik("sayi_k" + kenar, kenar)
        self.d = list(degerler)
        self.o = []
        for v in self.d:
            o = yazi3(str(v), boy, m, boy * .16, boy * .03, kenar=k)
            o.location = yer
            self.o.append(o)

    def ayarla(self, deger, olcek=1.0):
        i = max(k for k, v in enumerate(self.d) if v <= deger + 1e-6)
        for k, o in enumerate(self.o):
            o.hide_render = k != i
        self.o[i].scale = (max(1e-4, olcek),) * 3


# ---------------------------------------------------------------- açılış: terazi
def c_terazi(sure):
    """Uzayda altın terazi: '1 GÜN' kefesi '1 YIL'dan ağır basıyor."""
    uzay("#4A4FA8", .45, 40, (0, 0))
    al = malzeme("terazi_altin", srgb("#E8A93A"), .24, metal=1.0, leke=.12, leke_olcek=8)
    A, zp = .42, .52                                              # kol boyu, dönme noktası
    y = Yapi()
    y.boru(np.array([[0, 0, zp + .02], [0, 0, 1.0], [0, 0, 2.6]]), .012, al, n=10)
    halka_z = [(0, 0, zp + .05 + .055 * math.cos(a)) for a in np.linspace(0, TAU, 25)]
    y.boru(np.array([[.055 * math.sin(a), 0, zp + .085 + .055 * math.cos(a)] for a in np.linspace(0, TAU, 25)]), .012, al, n=9)
    y.kure(.050, al, c=(0, 0, zp), nu=12, nv=20)
    del halka_z
    y.nesne("aski", 50)
    y = Yapi()
    yol = _ara([(-A, 0, 0), (-A * .55, 0, .030), (0, 0, .050), (A * .55, 0, .030), (A, 0, 0)], 9)
    y.boru(yol, .020 + .010 * np.cos(np.linspace(-1.5, 1.5, len(yol))), al, n=14)
    for s in (-1, 1):
        y.kure(.030, al, c=(s * A, 0, 0), nu=10, nv=16)
    y.ucgen([[-.022, -.012, .03], [.022, -.012, .03], [0, -.012, .17]], [[0, 1, 2]], al)
    kol = y.nesne("kol", 50)
    kol.location = (0, 0, zp)
    ke = []
    for s in (-1, 1):
        y = Yapi()
        for a in (90, 210, 330):
            p = np.array([.262 * math.cos(math.radians(a)), .262 * math.sin(math.radians(a)), -.50])
            y.boru(np.array([[0, 0, 0], p / 2, p]), .0055, al, n=7)
        y.donel([(-.500, .285, .285), (-.512, .278, .278), (-.565, .180, .180), (-.585, .02, .02)], al, n=48)
        y.donel([(-.502, .272, .272), (-.545, .170, .170), (-.560, .001, .001)], al, n=48)
        halka(y, .282, .282, -.502, .013, al, n=52, m=8)
        ke.append(y.nesne("kefe", 50))
    gk, gz = gezegen("venus", .245, .12, .55)
    gu = Gunes(.185, guc=1.5, hale_k=2.2)
    e1 = [yazi3(m, .205, m_plastik("et", "#FFFFFF", isima=.5), .040, .007, kenar=m_plastik(k, r)) for m, k, r in (("1 GÜN", "et_k1", "#C8371E"), ("1 YIL", "et_k2", "#2452B8"))]
    ok = donus_oku(.300, "#FFFFFF", -1, .034)
    yb = cember_boru(.272, .0050, malzeme("yor", srgb("#FFE9B0"), .4, isima=1.4), n=70)
    top = kivilcim_mesh(.026, "#FFD98A", 1.5)
    ge = nesne("mini", top)
    alan_isigi((-1.6, -2.4, 1.8), (0, 0, .1), 110, 1.0, "#FFE6C0")
    alan_isigi((1.9, -1.4, .3), (0, 0, 0), 60, 1.0, "#8EA2FF")
    alan_isigi((0, 1.6, 1.4), (0, 0, .2), 60, 1.0, "#FF9ED0")
    pat = Patlama([kivilcim_mesh(.0085), kivilcim_mesh(.006, "#FFF3D0", 1.8)], 70, (-A, -.10, -.14), (.6, 1.7), (0, -.5, .7), 1.0, 1.6, 1.6, sure=.9)
    c = Kamera(35)

    def kare(t):
        p = float(np.clip((t - .74) / .42, 0, 1))
        q = t - 1.16
        a = -.36 * p * p + (.085 * math.exp(-4.2 * q) * math.sin(15 * q) if q > 0 else 0) + .030 * math.sin(t * 2.6) * (1 - p)
        kol.rotation_euler.y = a
        for s, k in zip((-1, 1), ke):
            u = np.array([s * A * math.cos(a), 0, zp - s * A * math.sin(a)])
            k.location = u
            sal = .05 * math.sin(t * 3.1 + s) * math.exp(-.4 * max(0, q))
            k.rotation_euler.y = sal
            m = u + [-.34 * math.sin(sal), 0, -.34]
            if s < 0:
                gk.location, ok.location, e1[0].location = m + [0, 0, .045], m + [0, 0, .045], m + [0, -.33, -.255]
            else:
                gu.kok.location, yb.location, e1[1].location = m + [0, 0, .010], m + [0, 0, .010], m + [0, -.33, -.255]
                f = t * 2.6
                ge.location = m + np.array([.272 * math.cos(f), .272 * math.sin(f) * math.cos(.45), .010 + .272 * math.sin(f) * math.sin(.45)])
        yb.rotation_euler.x = .45
        gz.rotation_euler.z = -.55 * t
        ok.rotation_euler = (.42, 0, -.35 * math.sin(t * 1.6))
        gu.ayarla(t)
        z = 1 + (.22 * math.exp(-5 * q) * math.sin(14 * q) if q > 0 else 0)
        e1[0].scale = (z, z, z)
        pat.ayarla(q)
        k = yumusat(t / sure)
        r = .010 * math.exp(-7 * max(0, q)) * (q > 0)
        c.bak(np.array([.10 - .16 * k, -2.74 + .16 * k, .10]) + el_titremesi(t, .006) + [r * math.sin(83 * t), 0, r * math.sin(97 * t)], (0, 0, .045))
    return kare


# ---------------------------------------------------------------- Venüs, roket
def roket():
    """Burnu +Z'ye bakan çizgi film roketi; boyu yaklaşık 1."""
    ak, kr, mv = malzeme("roket_ak", srgb("#F4F6FB"), .25, kat=.7), malzeme("roket_kirmizi", srgb("#E8343B"), .28, kat=.7), malzeme("roket_cam", srgb("#4CC2F2"), .12, kat=1, isima=.35)
    y = Yapi()
    y.donel([(.02, .10, .10), (.06, .135, .135), (.20, .175, .175), (.42, .180, .180), (.62, .140, .140)], ak, n=36, kapak=True)
    y.donel([(.62, .141, .141), (.76, .092, .092), (.88, .036, .036), (.93, .002, .002)], kr, n=36)
    halka(y, .142, .142, .62, .012, kr, n=40, m=8)
    for a in (0, 120, 240):
        M = rot("Z", math.radians(a + 90))
        P = np.array([[[.13, -.016, .30], [.13, .016, .30]], [[.25, -.012, .16], [.25, .012, .16]], [[.30, -.010, -.04], [.30, .010, -.04]], [[.14, -.016, .08], [.14, .016, .08]]])
        y.izgara(np.concatenate([P[:, :1], P[:, 1:], P[:, 1:2] * 0 + P[:, :1]], 1)[:, :2], kr, M=M)
        for s in (0, 1):
            y.izgara(np.array([[P[0, s], P[3, s]], [P[1, s], P[2, s]]]), kr, M=M)
    y.kure((.062, .030, .062), mv, c=(0, -.165, .44), nu=10, nv=18)
    halka(y, .066, .066, 0, .014, kr, n=32, m=8, M=tas(0, -.168, .44) @ rot("X", math.pi / 2))
    y.donel([(-.03, .085, .085), (.02, .070, .070), (.05, .060, .060)], malzeme("roket_lule", srgb("#5B6170"), .4, metal=.8), n=26)
    o = y.nesne("roket", 40)
    y = Yapi()
    y.donel([(0, .062, .062), (-.08, .085, .085), (-.20, .060, .060), (-.36, .001, .001)], m_isik("roket_alev", "#FF8A1E", 6), n=20)
    y.donel([(-.01, .040, .040), (-.07, .052, .052), (-.20, .001, .001)], m_isik("roket_alev2", "#FFF0B0", 9), n=16, M=tas(0, -.05, 0))
    al = _yalniz_kamera(y.nesne("alev", 60))
    al.parent = o
    return o, al


def c_venus(sure):
    """'Bu gezegen Venüs': altın renkli gezegen, çevresinden geçen roket."""
    uzay("#3A3F8C", .20, 40, (0, 0))
    kok, k = gezegen("venus", .80, .10, .85, .12)
    kok.location = (0, 0, -.02)
    alan_isigi((-3.4, -2.6, 2.2), (0, 0, 0), 520, 1.2, "#FFF0D4")
    alan_isigi((2.6, 1.4, -.6), (0, 0, 0), 160, 1.0, "#FF8A5A")
    r, al = roket()
    r.scale = (.34,) * 3
    iz = Ucusan([kivilcim_mesh(.014, "#FFC97A", 1.6)], 1, (0, -90, 0), (.1, .1, .1), (1, 1), .1)
    kuy = [nesne("duman", kivilcim_mesh(.030, "#FFE3B8", 1.1)) for _ in range(26)]
    c = Kamera(35)

    def yol(q):
        a = -2.75 + 3.4 * q
        return np.array([1.16 * math.cos(a), -1.16 * abs(math.sin(a)) * .86 - .10, .10 + .40 * math.sin(a * 1.2 + .7)])

    def kare(t):
        k.rotation_euler.z = 1.0 - .34 * t
        q = -.05 + t / 1.55
        p, p2 = yol(q), yol(q + .01)
        from mathutils import Vector
        r.location = p
        r.rotation_euler = Vector(p2 - p).to_track_quat("Z", "Y").to_euler()
        al.scale = (1, 1, 1 + .30 * math.sin(t * 61))
        for i, o in enumerate(kuy):
            d = .012 + i * .011
            o.location = yol(q - d) + .012 * np.array([math.sin(i * 7.1), 0, math.cos(i * 5.3)])
            o.scale = (max(1e-4, (1 - i / 26) ** 1.2 * (.35 + .08 * i)),) * 3
        iz.ayarla(t)
        s = yumusat(t / sure)
        c.bak(np.array([.30 - .5 * s, -3.90 + .72 * s, .20]) + el_titremesi(t, .008), (0, 0, .04))
    return kare


# ---------------------------------------------------------------- 1 gün: kendi etrafında
def c_tur(sure):
    """Kutuptan bakış: gezegen döner, üstündeki astronot akrep gibi bir tur atar; halka dolar, sayaç 243'e çıkar."""
    uzay("#4A4FA8", .45, 40, (0, 0))
    R = .47
    kok, k = gezegen("venus", R, 0, 0, .30)
    kok.rotation_euler = (math.pi / 2, 0, 0)
    ha = hale(R * 1.5, "#FFD48A", .55, 1.4)
    ha.location = (0, .3, 0)
    m = m_yol("gun_yolu", "#FFC94D", 1.9, .12)
    ha_ = cember_boru(.955, .018, m, math.pi / 2, math.pi / 2 - TAU, 180)
    ha_.rotation_euler.x = math.pi / 2
    ha_.location.y = .05
    y = Yapi()
    ck = malzeme("cizik", srgb("#DDE2FF"), .5, isima=.9)
    for i in range(60):
        a = TAU * i / 60
        b, e = (1.000, .010) if i % 5 else (1.030, .016)
        y.kutu((-.005 if i % 5 else -.008, -.004, .982), (.005 if i % 5 else .008, .004, b), ck, .001, M=rot("Y", a))
    y.nesne("cizikler", 0)
    st = dict(p=0.0, t=0.0)

    def poz(_):
        p, t = st["p"], st["t"]
        uy = float(yumusat((p - .22) / .16) * (1 - yumusat((p - .74) / .10)))            # ortada uyuyakalır
        so = float(yumusat((p - .88) / .08))                                             # bitince sevinç
        el = np.array([.24, .30, 1.10]) * (1 - so) + np.array([.10, .34, 1.98]) * so
        e2 = np.array([.24, -.30, 1.10]) * (1 - so) + np.array([.10, -.34, 1.98]) * so
        s = .05 * math.sin(t * 16) * so
        return dict(eller=(tuple(el + [0, s, 0]), tuple(e2 - [0, s, 0])), goz=1.0 - uy + .3 * so, agiz=.10 * uy + .60 * so, gul=.45 * (1 - uy) + .5 * so, kas=.5 * so,
                    bas=(.08 * math.sin(t * 2) * (1 - uy), .05 + .26 * uy), bak=(0, 0))
    tut = ekle(bpy.data.objects.new("tutucu", None))
    a_ = Astro(poz, .275)
    a_.kok.parent, a_.kok.location = tut, (0, -.02, R - .012)
    y = Yapi()                                                    # bayrak
    y.boru(np.array([[0, 0, 0], [0, 0, .20], [0, 0, .40]]), .006, malzeme("direk", srgb("#E9ECF2"), .3, metal=.6), n=8)
    d = y.nesne("direk", 40)
    d.parent, d.location, d.rotation_euler = tut, (R * math.sin(-.36), 0, R * math.cos(.36) - .01), (0, -.36, 0)
    fl = Kumas("flama", lambda u, v, t: np.stack([.20 * u, -.010 * np.sin(u * 9 - 7 * t) * (.2 + u), .275 + .12 * v], -1), 12, 6, m_plastik("flama", "#E8343B", .5))
    fl.o.parent = d
    zz = [yazi3("Z", b, m_plastik("zzz", "#DCE9FF", isima=.45), .014, .003, kenar=m_plastik("zzz_k", "#5E8FE0")) for b in (.055, .075, .095)]
    for z in zz:
        z.parent = tut
    sy = Sayi([0, 1] + list(range(9, 243, 9)) + [243], .30, (0, -R - .06, 0))
    alan_isigi((-2.2, -3.2, 2.4), (0, 0, 0), 210, 1.2, "#FFF0D4")
    alan_isigi((2.4, -2.0, -1.2), (0, 0, 0), 70, 1.0, "#9FB0FF")
    ko = [Patlama(konfeti_mesh(b=.016), 60, (x, -.2, .55), (1.2, 2.6), (-x * .6, -.1, 1), .6, 2.2, 1.6, (.6, 1.2), 4 + i, 1.8, False) for i, x in enumerate((-.75, .75))]
    c = Kamera(35)
    son = sure - .62

    def kare(t):
        p = float(np.clip((t - .10) / (son - .10), 0, 1))
        p = p + .10 * math.sin(TAU * p) / TAU * -1                                  # yumuşak kalkış ve duruş
        st.update(p=p, t=t)
        k.rotation_euler.z = -TAU * p
        tut.rotation_euler.y = TAU * p
        a_.ayarla(t)
        a_.kok.location.z = R - .012 + (.035 * abs(math.sin((t - son) * 11)) if t > son else 0)
        fl.ayarla(t)
        m.node_tree.nodes["DOLU"].outputs[0].default_value = p
        q = t - son
        sy.ayarla(243 * p if p < 1 else 243, 1 + (.25 * math.exp(-5 * q) * math.sin(15 * q) if q > 0 else 0))
        uy = float(yumusat((p - .30) / .1) * (1 - yumusat((p - .72) / .08)))
        for i, z in enumerate(zz):
            g = (t * .8 + i / 3) % 1
            z.location = (.10 + .13 * g, -.10, R + .40 + .22 * g)
            z.scale = (max(1e-4, uy * math.sin(math.pi * min(1, g * 1.05))),) * 3
        for b in ko:
            b.ayarla(q)
        s = yumusat(t / sure)
        c.bak(np.array([.10 - .2 * s, -3.56 + .10 * s, .08]) + el_titremesi(t, .006), (0, 0, .03))
    return kare


# ---------------------------------------------------------------- 1 yıl: Güneş'in etrafında
def c_yorunge(sure):
    """Astronot Venüs'e binmiş, Güneş'in çevresinde tur atıyor; bitiş çizgisinde sayaç 225'te kalıyor."""
    E = math.radians(27)                                          # yörüngeye yukarıdan bakış
    uzay("#4A3F8C", .40, 40, (0, 0), egik=E)
    R = .82
    kok = ekle(bpy.data.objects.new("duzlem", None))
    gu = Gunes(.40, (0, 0, 0), 1.6, 0, 2.3)
    l = lamba((0, 0, 0), 95, "#FFDFA0", .4)
    m = m_yol("yil_yolu", "#6FD0FF", 2.0, .12)
    a0 = -math.pi / 2 - .62                                       # bitiş çizgisi önde solda
    yl = cember_boru(R, .014, m, a0, a0 + TAU, 200)
    y = Yapi()                                                    # damalı bitiş kemeri
    b0 = np.array([math.cos(a0), math.sin(a0), 0])
    tg = np.array([-math.sin(a0), math.cos(a0), 0])
    ak, ka = m_plastik("dama_a", "#FFFFFF", isima=.25), m_plastik("dama_s", "#15161B")
    di = malzeme("direk", srgb("#E9ECF2"), .3, metal=.6)
    for s in (-1, 1):
        p = b0 * (R + s * .22)
        y.boru(np.array([p, p + [0, 0, .25], p + [0, 0, .50]]), .010, di, n=9)
    for i in range(10):
        for j in range(3):
            u0, u1 = R - .22 + .044 * i, R - .22 + .044 * (i + 1)
            z0 = .37 + .044 * j
            y.izgara(np.array([[b0 * u0 - tg * .004 + [0, 0, z0], b0 * u0 - tg * .004 + [0, 0, z0 + .044]], [b0 * u1 - tg * .004 + [0, 0, z0], b0 * u1 - tg * .004 + [0, 0, z0 + .044]]]), ak if (i + j) % 2 else ka)
    y.nesne("bitis", 30)
    vk, v = gezegen("venus", .165, .10, 0, .22)
    st = dict(t=0.0, g=0.0)

    def poz(_):
        t, g = st["t"], st["g"]
        s = .04 * math.sin(t * 15)
        return dict(eller=((.10, .34, 1.70 + .28 * g + s), (.10, -.34, 1.70 + .28 * g - s)), goz=1.1 + .2 * g, agiz=.45 + .15 * g, gul=1.0, kas=.4, bas=(.12 * math.sin(t * 3), .02))
    a_ = Astro(poz, .235)
    a_.kok.parent = vk
    a_.kok.location = (0, 0, .155)
    sy = Sayi([0, 1] + list(range(9, 225, 9)) + [225], .34, (0, -.47 * math.cos(E), .47 * math.sin(E)), "#FFFFFF", "#B4330A")
    iz = [nesne("iz", kivilcim_mesh(.030, "#9FE0FF", 1.6)) for _ in range(22)]
    alan_isigi((-2.0, -3.4, 2.6), (0, 0, 0), 110, 1.2, "#FFF0D4")
    alan_isigi((2.2, -2.6, .4), (0, 0, 0), 50, 1.0, "#9FB0FF")
    ko = [Patlama(konfeti_mesh(b=.016), 60, tuple(b0 * (R + s * .22) + [0, 0, .5]), (1.0, 2.3), (0, -.3, 1), .7, 2.0, 1.6, (.6, 1.2), 4 + i, 1.8, False) for i, s in enumerate((-1, 1))]
    c = Kamera(35)
    son = sure - .66

    def kare(t):
        p = float(np.clip((t - .10) / (son - .10), 0, 1))
        p = p - .10 * math.sin(TAU * p) / TAU
        q = t - son
        asir = .05 * (1 - math.exp(-4 * q)) if q > 0 else 0       # çizgiyi biraz geçer
        a = a0 + TAU * p + asir + .10 * (1 - min(1, p * 30)) * 0
        yer = lambda f: np.array([R * math.cos(f), R * math.sin(f), 0])
        st.update(t=t, g=gecis(q, 0, .2))
        vk.location = yer(a)
        v.rotation_euler.z = -1.2 * t
        a_.ayarla(t)
        m.node_tree.nodes["DOLU"].outputs[0].default_value = p
        for i, o in enumerate(iz):
            f = a - .16 - i * .030
            o.location = yer(f) + .02 * np.array([math.sin(i * 5.1 + 9 * t), math.cos(i * 3.7), math.sin(i * 2.3 + 7 * t)])
            o.scale = (max(1e-4, (1 - i / 22) * (.9 if p < 1 else math.exp(-5 * q)) * min(1, t * 3)),) * 3
        gu.ayarla(t)
        sy.ayarla(225 * p if p < 1 else 225, 1 + (.25 * math.exp(-5 * q) * math.sin(15 * q) if q > 0 else 0))
        for b in ko:
            b.ayarla(q)
        s = yumusat(t / sure)
        d = 3.62 - .10 * s
        w = .10 * math.sin(.6 * t)
        c.bak(np.array([d * math.cos(E) * math.sin(w), -d * math.cos(E) * math.cos(w), d * math.sin(E) + .06]) + el_titremesi(t, .006), (0, 0, .06))
        for o in sy.o:
            o.rotation_euler = (-E, 0, 0)
        gu.kok.rotation_euler = (0, 0, 0)
        for h in gu.h:
            h.rotation_euler = (math.pi / 2 - E, 0, 0)
    del kok, l
    return kare


# ---------------------------------------------------------------- ters yön
def c_ters(sure):
    """Ortada Venüs; sonra Jüpiter, Dünya ve Mars gelip bir yöne döner, en son Venüs'ün oku ters yönü gösterir."""
    uzay("#4A4FA8", .40, 40, (0, 0))
    d = [("jupiter", .335, (0, .35, .84), .05, .78), ("dunya", .235, (-.68, 0, .78), .35, .92), ("mars", .205, (.68, 0, .77), .35, 1.06)]
    G = []
    for ad, r, yer, eg, an in d:
        kok, k = gezegen(ad, r, eg, .45, .14)
        o = donus_oku(r * 1.24, "#FFFFFF", 1, .030)
        kok.location = o.location = yer
        G.append((kok, k, o, an, 1, r))
    kok, k = gezegen("venus", .47, .06, .65, .14)
    o = donus_oku(.47 * 1.20, "#FF3B30", -1, .036, .55)
    yer_v = np.array([0, -.35, -.05])
    G.append((kok, k, o, 1.60, -1, .47))
    alan_isigi((-2.8, -3.2, 2.6), (0, 0, 0), 420, 1.2, "#FFF0D4")
    alan_isigi((2.6, -1.6, -1.4), (0, 0, 0), 110, 1.0, "#9FB0FF")
    pat = Patlama([kivilcim_mesh(.010), kivilcim_mesh(.007, "#FFF3D0", 1.8)], 60, tuple(yer_v + [0, -.45, 0]), (.8, 2.0), (0, -.4, .2), 1.2, 1.0, 1.6, sure=.8)
    c = Kamera(35)

    def kare(t):
        for i, (kk, ku, ok, an, yon, r) in enumerate(G):
            s = zipla(t - an, .40) if i < 3 else 1 + .09 * math.exp(-5 * max(0, t - .38)) * math.sin(15 * max(0, t - .38))
            kk.scale = (max(1e-4, s),) * 3
            ku.rotation_euler.z = (1.6 if i < 3 else 1.9) * yon * t + (0, -1.9, .4, .5)[i]
            so = zipla(t - an - (.12 if i < 3 else 0), .35)
            ok.scale = (so, so, so)
            kk.rotation_euler.x = .30                              # hepsine hafif yukarıdan bakılsın, oklar yay görünsün
            ok.rotation_euler = (.34, kk.rotation_euler.y * .4, yon * (.55 * ((t * .9 + i * .3) % 1) - .30))
            if i == 3:
                kk.location = ok.location = yer_v
        pat.ayarla(t - 1.64)
        s = yumusat(t / sure)
        q = max(0, t - 1.64)
        r_ = .010 * math.exp(-7 * q) * (q > 0)
        c.bak(np.array([-.12 + .24 * s, -3.96 + .20 * s, .10]) + el_titremesi(t, .008) + [r_ * math.sin(83 * t), 0, r_ * math.sin(97 * t)], (0, 0, .02))
    return kare


# ---------------------------------------------------------------- batıdan doğan Güneş
def tabela(yazi, yon, renk):
    """Ok biçimli tahta tabela; direğin dibi orijinde, -Y'ye bakar. yon: -1 sola, 1 sağa."""
    y, ah = Yapi(), m_tahta("tabela", "#B98149", "#6E431F", puruz=.6, yag=.1)
    y.boru(np.array([[0, .03, -.1], [0, .03, .5], [.01, .03, 1.18]]), [.038, .034, .030], ah, n=12)
    P = np.array([(-.36, -.13), (.24, -.13), (.42, 0), (.24, .13), (-.36, .13)]) * [yon, 1]
    P = P[::-1] if yon < 0 else P
    from ortak import sekil3
    o = y.nesne("tabela", 40)
    s = sekil3([P], m_plastik("tabela" + renk, renk, .5), .045, .008)
    s.parent, s.location = o, (.05 * yon, -.02, .94)
    h = yazi3(yazi, .185, m_plastik("tabela_yazi", "#FFFFFF", isima=.35), .018, .003)
    h.parent, h.location = o, (.02 * yon, -.055, .94)
    return o


def c_batidan(sure):
    """Venüs yüzeyi: astronot doğuya bakıp bekliyor, Güneş arkasından, batıdan doğuyor."""
    oda_havasi("#C8702C", .50, "#D9772A", .010, .80)
    g = resimli("ufuk", 60, 60, m_resim("venus_ufuk", 1, isima=.42))
    g.location = (0, 34, 60 * .5 - 3.2)
    def h(x, y):
        k = np.clip((y - 3.2) / 9, 0, 1)
        t = np.clip(np.hypot(x + 1.9, (y - 8.5) * .8) / 3.0, 0, 1)
        v = np.clip(np.hypot(x - 4.4, (y - 15) * .7) / 4.4, 0, 1)
        return .05 * np.sin(x * 2.3 + 1.2 * np.sin(y * 1.1)) + .035 * np.sin(y * 3.1 + x * 1.7) + k * (.30 * np.sin(x * .9 + 2) + .25 * np.sin(x * 2.1 + y * .4)) + 1.0 * (1 - t) ** 1.4 + 3.1 * (1 - v) ** 1.25 - .5 * np.exp(-((1 - v) / .02 - 50) ** 2 / 60)
    z0 = lambda x, y: float(h(np.array(float(x)), np.array(float(y))))
    arazi(h, (-14, 14), (-3.5, 26), 220, 190, malzeme("venus_kaya", srgb("#A8562A"), .92, leke=.45, leke_olcek=1.6, kabart=(6, .8)), "yer")
    r = np.random.default_rng(4)
    ky = malzeme("venus_tas", srgb("#8A4220"), .92, leke=.4, leke_olcek=3, kabart=(8, .8))
    y = Yapi()
    for i in range(34):
        x, yy = r.uniform(-4.5, 4.5), r.uniform(-.9, 9)
        if abs(x) < 1.0 and yy < 1.2:
            continue
        b = r.uniform(.05, .20) * (1 + .12 * yy)
        a = np.linspace(0, TAU, 9)
        y.kure((b, b * r.uniform(.7, 1.2), b * r.uniform(.45, .8)), ky, c=(x, yy, z0(x, yy)), nu=6, nv=8)
    y.nesne("taslar", 25)
    gu = Gunes(1.75, (-3.6, 24, 0), 7.0, 0, 3.6)
    isik = bpy.data.lights.new("dogan", "SUN")
    isik.angle, isik.color = .10, srgb("#FFD08A")[:3]
    io = ekle(bpy.data.objects.new("dogan", isik))
    ta = [tabela("BATI", -1, "#C8371E"), tabela("DOĞU", 1, "#2452B8")]
    for o, x in zip(ta, (-.70, .70)):
        o.location, o.rotation_euler, o.scale = (x, .75, z0(x, .75) + .08), (0, 0, -.10 * np.sign(x)), (.88,) * 3
    st = dict(t=0.0, s=0.0, d=0.0)

    def poz(_):
        t, s = st["t"], st["s"]
        ex = np.array([.27, .10, 1.80]) * (1 - s) + np.array([.22, .40, 1.40]) * s                  # el gözün üstünde → iki yana
        gx = np.array([.10, -.28, 1.04]) * (1 - s) + np.array([.22, -.40, 1.40]) * s
        return dict(eller=(tuple(ex), tuple(gx)), goz=.72 * (1 - s) + 1.42 * s, agiz=.02 + .85 * s, gul=.1 * (1 - s) - .2 * s, kas=1.1 * s, bas=(st["d"], .02), egim=.10 * (1 - s) - .06 * s)
    a_ = Astro(poz, .80)
    a_.kok.location = (0, .10, z0(0, .10) - .01)
    un = [yazi3(m, .32, m_plastik("unlem", "#E3170A", isima=.22), .070, .010, kenar=m_plastik("unlem_k", "#FFFFFF", isima=.45)) for m in ("!", "?")]
    alan_isigi((1.6, -3.4, 2.6), (0, 0, .8), 90, 1.4, "#FFE0B8")
    toz = Ucusan([kivilcim_mesh(.008, "#FFE0A8", 1.2)], 50, (0, 1.0, .9), (2.2, 2.4, 1.8), (.4, 1.2), .12, 3, .5)
    from mathutils import Vector
    c = Kamera(35)

    def kare(t):
        d = float(yumusat((t - .45) / 1.55))
        gu.kok.location.z = .35 + 3.45 * d
        gu.ayarla(t)
        isik.energy = 3.6 * d
        io.rotation_euler = Vector((.62, -.55, -.10 - .22 * d)).to_track_quat("-Z", "Y").to_euler()
        s = gecis(t, 1.22, 1.44)
        dn = float(yumusat((t - 1.02) / .30))
        st.update(t=t, s=s, d=0.0)
        a_.ic.rotation_euler.z = -math.pi / 2 + .95 * (1 - dn) - .62 * dn * (1 - .55 * gecis(t, 1.5, 1.9))        # sağa (doğuya) bakarken sola döner
        a_.kok.location.z = z0(0, .10) - .01 + .10 * math.sin(math.pi * float(np.clip((t - 1.18) / .30, 0, 1)))
        a_.ayarla(t)
        for i, o in enumerate(un):
            k = zipla(t - 1.34 - .07 * i, .30)
            o.scale = (k,) * 3
            o.location, o.rotation_euler = (.30 + .19 * i, -.25, 1.38 + .02 * math.sin(9 * t + i)), (0, .14 + .10 * math.sin(11 * t + i), 0)
        toz.ayarla(t)
        q = yumusat(t / sure)
        c.bak(np.array([.05, -3.05 + .26 * q, 1.02 + .04 * q]) + el_titremesi(t, .008), (0, .3, .98))
    return kare


CEKIM = {k[2:]: v for k, v in list(globals().items()) if k.startswith("c_")}

if __name__ == "__main__":
    main(CEKIM)
