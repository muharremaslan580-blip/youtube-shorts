"""'Satürn suda yüzebilirdi' videosunun çekimleri: halkası can simidi olan Satürn, dar küvet, dev küvet, terazi, batan Dünya, fermuar, atom balonları, bulutlara gömülen astronot, içine dolan Dünyalar.
Boylar ve uzaklıklar ölçekli değil, anlatım için."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cekimler import main  # noqa: E402
from firtina import Terazi  # noqa: E402
from gezegen import uzay  # noqa: E402
from gokcisim import AtomBalon, Bilyeler, Cisim, Fermuar, Sayi3, bilye_yolu, bone, dus_basligi, halka_mesh, kopuk, kuvet, m_cam_gezegen, ordek  # noqa: E402
from karakter import Terler, Yuz  # noqa: E402
from kutuphane import _yalniz_kamera, lamba, yumusat  # noqa: E402
from okyanus import Deniz, balik_mesh, damla_mesh, fon, kabarcik_mesh, kok, toz_mesh  # noqa: E402
from ortak import Patlama, Ucusan, gecis, gunes, hale, kirp, kivilcim_mesh, konfeti_mesh, m_plastik, sarsinti, yazi3, yer, zipla  # noqa: E402
from sahne import Kamera, alan_isigi, el_titremesi  # noqa: E402
from varlik import halka  # noqa: E402
from venus import Astro  # noqa: E402
from yapi import TAU, Yapi, ekle, malzeme, srgb  # noqa: E402

HALKA = (1.26, 1.95)


# ---------------------------------------------------------------- ortak
def isiklar(hedef=(0, 0, 0), k=1.0):
    """Uzay sahnelerinin üç ışığı: önden sıcak, yandan mavi, arkadan pembe."""
    h = np.asarray(hedef, float)
    alan_isigi(tuple(h + [-1.7, -3.0, 2.2]), hedef, 120 * k, 1.2, "#FFF0D8")
    alan_isigi(tuple(h + [2.2, -1.8, .4]), hedef, 55 * k, 1.1, "#9DB0FF")
    alan_isigi(tuple(h + [.4, 2.4, 1.8]), hedef, 85 * k, 1.1, "#FF9AD8")


def yaylan(q, a=.36, w=8.2, s=2.3):
    """Suya düşen cismin inip çıkışı: q çarpmadan beri geçen süre."""
    return -a * math.exp(-s * q) * math.sin(w * q) if q > 0 else 0.0


def puf_mesh(renkler=("#F5DDB0", "#E6BE84", "#FFF1D6"), r=.05):
    """Gaz bulutu topakları."""
    L = []
    for i, k in enumerate(renkler):
        y, m = Yapi(), malzeme("puf" + k, srgb(k), 1.0, isima=.30)
        for d, b in (((0, 0, 0), 1.0), ((.8, .1, .1), .70), ((-.75, 0, .15), .74), ((.1, 0, .72), .66), ((.2, .1, -.6), .6)):
            y.kure(r * b, m, c=np.array(d) * r, nu=8, nv=12)
        L.append(y.mesh("puf%d" % i, 60))
    return L


# ---------------------------------------------------------------- açılış: cup!
CUP = .20


def c_kanca(sure):
    """Satürn uzaydan denize düşüyor, batıp çıkıyor; halkası can simidi gibi suyun üstünde kalıyor."""
    uzay("#7F8CF2", .62, 40, (0, 6), 1.1)
    fon("su_fon", -8.5, 0.30, 5.5, 14, .9)
    d = Deniz(2.6, -1.30, 6.0, -2.6, .045, ust="#37C6EE", alt="#0A2C86", a0=.16, a1=.80)
    s = Cisim("saturn", .52, halka_=HALKA, goz=.205)
    s.halka.scale.z = 1
    dr = ordek(.105)
    isiklar((0, 0, .2), 1.15)
    gunes((.4, .7, -.8), 1.6, "#DCE4FF")
    dm = [damla_mesh(.020), damla_mesh(.028), damla_mesh(.013, "#FFFFFF")]
    P = [Patlama(dm, 80, (x, -.55 + .25 * abs(x), .02), (1.6, 3.7), (.55 * x, -.12, 1), .55, 5.2, .9, (.5, 1.4), 5 + i, 1.15) for i, x in enumerate((-.75, 0, .75))]
    kb = Ucusan([kabarcik_mesh(.030), kabarcik_mesh(.018), kabarcik_mesh(.045)], 46, (0, -.70, -1.35), (.75, .20, 1.25), (.5, 1.4), .75, 5, .3)
    c = Kamera(35)

    def kare(t):
        q = t - CUP
        z = .10 + (.62 * (1 - max(0, t + .12) / (CUP + .12)) ** .8 if q < 0 else yaylan(q, .42, 7.6, 2.0))
        d.A = .040 + .10 * math.exp(-2.2 * max(0, q)) * (q > 0)
        d.ayarla(1.3 * t)
        s.kok.location = (0, .05, z)
        s.kok.rotation_euler = (.06 * math.sin(3 * t), .16 * math.exp(-1.2 * max(0, q)) * math.sin(6 * t + .6) + .035 * math.sin(2.4 * t), 0)
        s.ic.scale = (1 + (.10 if q > 0 else -.06) * math.exp(-5 * abs(q)),) * 2 + (1 - (.14 if q > 0 else -.10) * math.exp(-5 * abs(q)),)
        s.kure.rotation_euler.z = .35 * t
        mut = yumusat((q - .42) / .22)
        if q < .02:
            s.yuz.ayarla(1.45, (0, -.35), -.3, .85, 1.0, -.5)
        elif q < .42:
            s.yuz.ayarla(.05, (0, 0), .1, .0, .5, .3)
        else:
            s.yuz.ayarla((kirp(t, .2) * (1 - .95 * gecis(t, 1.40, 1.48) * (1 - gecis(t, 1.72, 1.80))), kirp(t, .2)), (.0, .05), .95 * mut, .55 * mut, .5)
        el = .10 * math.sin(14 * t)
        ha = 1 - mut
        s.eller((-1.45 - .1 * ha, -.30, .42 + .75 * ha + (.1 + el) * ha), (1.45 + .1 * ha, -.30, .42 + .55 * mut * (1 + .6 * el) + .75 * ha - el * ha))
        for i, p in enumerate(P):
            p.ayarla(q - .02 * i)
        kb.ayarla(t)
        s.halka.rotation_euler.x = .10
        dx, dy = -.72 + .05 * math.sin(1.2 * t), -1.06
        dr.location = (dx, dy, d.h(dx, dy, 1.3 * t) + .02 + .55 * max(0, math.sin(math.pi * np.clip((q - .05) / .6, 0, 1))) * (q > 0))
        dr.rotation_euler = (.16 * math.sin(5 * t), .12 * math.sin(4 * t + 1), -.9 + 7 * gecis(q, .05, .65))
        k = yumusat(t / sure)
        c.bak(np.array([.12 - .20 * k, -4.00 + .35 * k, 1.22 - .12 * k]) + el_titremesi(t, .008) + [0, 0, sarsinti(t, CUP, .030)], (0, 0, .20))
    return kare


# ---------------------------------------------------------------- dar küvet
SIKIS = .30


def zemin_dama(nx=9, ny=7, b=.26, renk=("#EDEFF8", "#6F7BE0")):
    """Uzayda yüzen banyo zemini: dama fayanslar, altında kalın levha; üstü z=0."""
    y = Yapi()
    ms = [malzeme("fayans" + k, srgb(k), .22, kat=.6) for k in renk]
    for i in range(nx):
        for j in range(ny):
            x, yy = (i - nx / 2) * b, (j - ny / 2) * b
            y.kutu((x + .004, yy + .004, -.05), (x + b - .004, yy + b - .004, 0), ms[(i + j) % 2], .010)
    y.kutu((-nx * b / 2 - .03, -ny * b / 2 - .03, -.16), (nx * b / 2 + .03, ny * b / 2 + .03, -.045), malzeme("fayans_alt", srgb("#3B418F"), .5), .03)
    return y.nesne("dama", 30)


def c_sigmaz(sure):
    """Küçücük küvete oturmaya çalışan koca Satürn: küvet eziliyor, su fışkırıyor, astronot zıplıyor."""
    uzay("#6A62E0", .62, 40, (0, 0), 1.1, .24)
    zemin_dama().location = (0, .10, 0)
    kv = kuvet(.46, .30, .36, .075, musluk=False)
    s = Cisim("saturn", .56, halka_=(1.24, 1.62), goz=.20)
    bn = bone(.56)
    bn.parent = s.ic
    a = Astro(lambda t: dict(eller=((.24, .30, 1.62 + .1 * math.sin(14 * t)), (.24, -.30, 1.62 - .1 * math.sin(14 * t))), goz=1.45, agiz=.8, gul=-.3, kas=1.0, bas=(-.5, .35)), .30)
    a.kok.location, a.kok.rotation_euler = (.74, -.50, 0), (0, 0, -.25)
    isiklar((0, 0, .7), 1.1)
    dm = [damla_mesh(.020), damla_mesh(.028), damla_mesh(.013, "#FFFFFF")]
    P = [Patlama(dm, 70, (x, -.10, .36), (1.5, 3.2), (x * 1.8, -.25, .8), .40, 5.0, .9, (.5, 1.3), 7 + i, .95) for i, x in enumerate((-.42, .42))]
    P.append(Patlama(dm, 50, (0, -.32, .34), (1.2, 2.4), (0, -.9, .8), .6, 5.0, .9, (.5, 1.2), 9, .8))
    tr = Terler(s.ic, [(-.46, -.34, .44), (.46, -.34, .44)], .040)
    c = Kamera(35)

    def kare(t):
        q = t - SIKIS
        z = .98 + 1.25 * (1 - min(1, max(0, t + .05) / (SIKIS + .05)) ** 1.9)
        e = math.exp(-6 * max(0, q)) * math.cos(17 * max(0, q)) if q > 0 else 0
        wr = .020 * math.sin(22 * t) * gecis(q, .30, .45) * (1 - gecis(q, .85, .95))          # sığmak için kıpırdanıyor
        s.kok.location = (wr, .02, z - .10 * (q > 0) - .05 * e)
        s.kok.rotation_euler = (0, 2.2 * wr, 0)
        s.ic.scale = (1 + .10 * e, 1 + .10 * e, 1 - .15 * e)
        kv.scale = (1 + .16 * (q > 0) + .10 * e, 1 + .10 * (q > 0), 1 - .26 * (q > 0) - .10 * e)
        if q < 0:
            s.yuz.ayarla(.9, (0, -.9), .9, .35, .6)
        else:
            u = gecis(q, .28, .42)
            s.yuz.ayarla(.12 + 1.15 * u, (.35 * math.sin(5 * t) * u, -.75 * u), .35 - .8 * u, .10 + .38 * u, .5 * u, -.55 * u)
        s.eller((-1.32, -.42, .30 + .5 * (q < 0) - .25 * e), (1.32, -.42, .30 + .5 * (q < 0) - .25 * e))
        tr.ayarla(t, gecis(q, .3, .45))
        a.ayarla(t)
        a.kok.location.z = .30 * max(0, math.sin(math.pi * np.clip(q / .42, 0, 1))) * (q > 0)
        for p in P:
            p.ayarla(q)
        k = yumusat(t / sure)
        c.bak(np.array([-.16 + .22 * k, -3.72 + .22 * k, 1.42 - .10 * k]) + el_titremesi(t, .007) + [0, 0, sarsinti(t, SIKIS, .040)], (.04, 0, .58))
        s.halka.rotation_euler.x = .10
    return kare


# ---------------------------------------------------------------- dev küvet
def c_kuvet(sure):
    """Uzayda yüzen altın ayaklı dev küvet: Satürn köpükler içinde, tepesinde duş, köpüğün üstünde ördek."""
    uzay("#6A62E0", .66, 40, (0, 0), 1.15, .30)
    H = .74
    G = kok("banyo")
    kv = kuvet(1.02, .70, H, .15, musluk=False)
    kv.parent = G
    s = Cisim("saturn", .42, halka_=(1.22, 1.60), goz=.205)
    s.kok.parent = G
    bn = bone(.42)
    bn.parent = s.ic
    k1, k2 = kopuk(150, .93, .60, H - .02, 3, delik=(0, .10, .30), yig=.12), kopuk(46, .62, .16, H + .02, 8, (.05, .105), yig=.12)
    k2.location = (0, -.47, 0)
    k1.parent = k2.parent = G
    dr = ordek(.115)
    dr.parent = G
    du = dus_basligi()
    du.parent, du.location, du.rotation_euler = G, (0, .10, H + 1.12), (.10, 0, 0)
    isiklar((0, 0, .8), 1.15)
    su = Ucusan([damla_mesh(.012, "#CFF2FF"), damla_mesh(.009, "#FFFFFF")], 60, (0, .05, H + .55), (.15, .12, .56), (.7, 1.3), 2.6, 5, 0, yon=-1)
    kb = Ucusan([kabarcik_mesh(.040), kabarcik_mesh(.026), kabarcik_mesh(.060)], 26, (0, .45, H - .05), (1.1, .25, 1.6), (.5, 1.3), .42, 6, .3)
    kb2 = [Patlama([kabarcik_mesh(.030), kabarcik_mesh(.045)], 16, (x, -.45, H + .1), (.8, 2.0), (1.2 * x, -.2, 1), .5, .2, 1.8, (.5, 1.3), 4, 1.4) for x in (-.6, .6)]
    c = Kamera(35)

    def kare(t):
        G.rotation_euler = (.03 * math.sin(1.6 * t), .035 * math.sin(2.1 * t), -.10 + .16 * t)
        G.location = (0, 0, .03 * math.sin(2.4 * t))
        s.halka.rotation_euler.x = .10
        s.kok.location = (0, .10, H + .22 + .018 * math.sin(7 * t))
        s.kok.rotation_euler = (0, .05 * math.sin(7 * t), 0)
        keyif = gecis(t, .30, .5)
        s.yuz.ayarla(1.1 - 1.0 * keyif * (1 - gecis(t, 1.02, 1.12)), (.0, .1), 1.0, .30 + .30 * abs(math.sin(9 * t)), .5)
        x = .16 * math.sin(13 * t)
        s.eller((-.78 + .1 * x, -.62, 1.02 + x), (1.42, -.55, .16), (-.12, -.05, .02), (.04, -.04, .06), z=.06)
        dr.location = (.62, -.36, H + .10 + .02 * math.sin(6 * t))
        dr.rotation_euler = (0, .10 * math.sin(6 * t + 1), -1.0 + .15 * math.sin(4 * t))
        su.ayarla(t)
        kb.ayarla(t)
        for p in kb2:
            p.ayarla(t + .05)
        k = yumusat(min(1, t / .55))
        w = t / sure
        c.bak(np.array([.0, -2.15 - 1.65 * k - .10 * w, 1.42 + .24 * k]) + el_titremesi(t, .006), (0, 0, H + .10 - .30 * k))
    return kare


# ---------------------------------------------------------------- terazi: iki küp
TART = (.10, .26, .86)                                  # Satürn küpü, su küpü konuyor; terazi yatıyor


def kup(b, tur):
    """Yüzlü küp: 'saturn' bantlı dilim, 'su' yarı saydam mavi; tabanı z=0."""
    G, y = kok("kup"), Yapi()
    if tur == "saturn":
        rk = ("#C08E50", "#E6C285", "#F6E2B2", "#D9AE6C", "#F0D49A", "#C99B5C", "#EBCB90")
        for i, k in enumerate(rk):
            y.kutu((-b / 2, -b / 2, b * i / 7), (b / 2, b / 2, b * (i + 1) / 7), malzeme("kup" + k, srgb(k), .6, isima=.12), .010)
        yz = Yuz(G, (0, -b * .50, b * .62), b * .168, kapak="#D9AE6C", iris="#5A3A1E", kas="#6B4316", yanak="#FF9468", agiz_y=-1.6)
    else:
        y.kutu((-b / 2, -b / 2, 0), (b / 2, b / 2, b), malzeme("kup_su", srgb("#2FA8F0"), .05, kat=1.0, isima=.22, saydam=.35), .045)
        r = np.random.default_rng(4)
        for _ in range(16):
            y.kure(b * r.uniform(.015, .035), malzeme("kup_kab", srgb("#D8F4FF"), .2, isima=.6), c=(b * r.uniform(-.42, .42), -b * .502, b * r.uniform(.08, .95)), nu=6, nv=9)
        yz = Yuz(G, (0, -b * .50, b * .62), b * .168, kapak="#2C9AE0", iris="#173A6E", kas="#0E3F73", yanak="#8FD8FF", agiz_y=-1.6)
    y.nesne("kup", 30).parent = G
    return G, yz


def c_kup(sure):
    """Aynı boyda iki küp terazide: su ağır basıyor, Satürn havaya kalkıyor."""
    uzay("#5A55D8", .60, 40, (0, 0), 1.1)
    T, b = Terazi(1.62, .47, .31, .66), .42
    ks = []
    for q in (T.sol, T.sag):                                      # ipler küplerin yüzüne gelmesin
        q.rotation_euler.z = math.pi / 3
        ks.append(kok("duz"))
        ks[-1].parent, ks[-1].rotation_euler.z = q, -math.pi / 3
    T.kok.location = (0, .10, -.90)
    (gs, ys), (gu, yu) = kup(b, "saturn"), kup(b, "su")
    gs.parent, gu.parent = ks
    e = []
    for q, m, r in ((ks[0], "0,69", "#C8641E"), (ks[1], "1", "#1C5FC8")):
        o = yazi3(m, .27, m_plastik("tart_yazi", "#FFFFFF", .3, isima=.5), .05, .008, kenar=m_plastik("tart_k" + r, r))
        o.parent = q
        e.append(o)
    isiklar((0, 0, .1), 1.1)
    kv = Patlama([kivilcim_mesh(.010), kivilcim_mesh(.007, "#FFF3D0", 1.8)], 60, (-.47, -.20, .15), (.6, 1.8), (0, -.4, .9), 1.0, 1.8, 1.4, sure=.8)
    dm = Patlama([damla_mesh(.014), damla_mesh(.010, "#FFFFFF")], 40, (.47, -.24, .02), (.5, 1.4), (0, -.5, .8), 1.0, 4.0, 1.0, sure=.7)
    c = Kamera(35)

    def kare(t):
        p = yumusat((t - TART[2]) / .26)
        q = t - TART[2] - .26
        a = .30 * p + (.075 * math.exp(-4 * q) * math.sin(15 * q) if q > 0 else 0)
        for x, s in ((TART[0], -1), (TART[1], 1)):
            if t > x:
                a += s * .11 * math.exp(-5 * (t - x)) * math.sin(12 * (t - x)) * (1 - p)
        T.ayarla(a)
        for g, x in ((gs, TART[0]), (gu, TART[1])):
            h = max(0, 1 - max(0, t + .10) / (x + .10)) * 1.0
            v = math.exp(-9 * max(0, t - x)) * (t > x)
            g.location = (0, 0, -.665 + h)
            g.scale = (1 + .16 * v, 1 + .16 * v, 1 - .22 * v)
        z = .16 * math.exp(-4 * max(0, q)) * math.sin(13 * max(0, q))
        gs.location.z += max(0, z)
        ys.ayarla(1.25 if t < TART[2] else kirp(t, .1) * 1.05, (.55, 0) if t < TART[2] else (.35, -.45), .2 + .8 * p, .15 + .45 * p, .4 + .5 * p)
        yu.ayarla(1.1 - .35 * p, (-.55, .15 + .5 * p), .3 - .8 * p, .12 + .30 * p, .2, -.5 * p)
        for o, an in zip(e, (1.02, 1.16)):
            o.location, o.scale = (0, -.33, -.665 - .19), (max(1e-4, zipla(t - an, .30)),) * 3
        kv.m = np.array(yer(gs, (0, -.2, .2)))
        kv.ayarla(t - 1.05)
        dm.ayarla(t - TART[2] - .24)
        k = yumusat(t / sure)
        c.bak(np.array([.10 - .20 * k, -3.22 + .22 * k, .10]) + el_titremesi(t, .005) + [0, 0, sarsinti(t, TART[2] + .26, .016)], (0, 0, -.07))
    return kare


# ---------------------------------------------------------------- Dünya batar, Satürn yüzer
BAT, DIP = .12, .92


def c_batar(sure):
    """Kesit deniz: Dünya taş gibi dibe iniyor, güneş gözlüklü Satürn üstte keyif yapıyor."""
    uzay("#7F8CF2", .62, 40, (0, 6), 1.1)
    fon("su_fon", -8.5, 0.30, 5.5, 14, .9)
    d = Deniz(2.6, -1.10, 6.0, -1.24, .030, ust="#35C2EC", alt="#0F46A8", a0=.14, a1=.46)
    y = Yapi()
    x, yy = np.linspace(-2.8, 2.8, 70), np.linspace(-1.3, 1.5, 34)
    X, Y = np.meshgrid(x, yy, indexing="ij")
    ks = malzeme("kum", srgb("#F0D08A"), .95, leke=.12, isima=.22)
    kz = lambda a, b: -1.17 + .035 * np.sin(3.1 * a + b) + .025 * np.sin(5.3 * b - 2 * a)
    y.izgara(np.stack([X, Y, kz(X, Y)], -1), ks)
    y.izgara(np.stack([np.stack([x, 0 * x - 1.3, kz(x, 0 * x - 1.3) * (1 - v) - 3.4 * v], -1) for v in np.linspace(0, 1, 5)]), ks)
    r = np.random.default_rng(6)
    for _ in range(26):
        b = r.uniform(.03, .10)
        y.kure((b, b, .6 * b), malzeme("cakil%d" % (_ % 3), srgb(("#8D86A8", "#B7A58C", "#6F7FA8")[_ % 3]), .8), c=(r.uniform(-1.3, 1.3), r.uniform(-1.0, .8), -1.16), nu=8, nv=12)
    for i, (px, py, h) in enumerate(((-1.02, .25, .62), (-.90, .40, .80), (.95, -.35, .50), (1.06, -.10, .74), (.30, .85, .55), (.12, .95, .72), (-.30, 1.1, .5))):   # yosun
        q = np.linspace(0, 1, 14)
        y.boru(np.stack([px + .05 * np.sin(6 * q + i), py + 0 * q, -1.20 + h * q], -1), .030 * (1 - .75 * q), m_plastik("yosun%d" % (i % 2), ("#2FAE6A", "#5CC24A")[i % 2], .5), n=10, basik=.45)
    y.nesne("kum", 40)
    bl = [ekle(bpy.data.objects.new("balik", balik_mesh(k, b=.075))) for k in ("#FF8A2A", "#FFD21E", "#FF5D8F")]
    s = Cisim("saturn", .37, halka_=(1.24, 1.72), goz=.205)
    w = Cisim("dunya", .215, goz=.225, kol_r=.09)
    isiklar((0, 0, .2), 1.1)
    alan_isigi((-.4, -3.4, -.6), (-.4, 0, -.9), 46, 1.2, "#BFE9FF")
    dm = [damla_mesh(.018), damla_mesh(.026), damla_mesh(.012, "#FFFFFF")]
    P = Patlama(dm, 80, (-.44, -.55, .02), (1.2, 2.9), (0, -.12, 1), .55, 5.2, .9, (.5, 1.3), 5, 1.0)
    kb = Ucusan([kabarcik_mesh(.028), kabarcik_mesh(.018), kabarcik_mesh(.040)], 30, (-.44, -.62, -.98), (.16, .12, .95), (.5, 1.3), 1.1, 5, .3)
    tz = Patlama([toz_mesh(.10, "#F2DCA6", .6), toz_mesh(.07, "#E3C688", .6)], 26, (-.44, -.55, -1.12), (.5, 1.2), (0, -.2, .45), 1.1, .3, 2.4, (.6, 1.5), 6, 1.0, False)
    c = Kamera(35)

    def kare(t):
        q = t - BAT
        d.A = .026 + .06 * math.exp(-3 * max(0, q)) * (q > 0)
        d.ayarla(1.3 * t)
        u = np.clip(q / (DIP - BAT), 0, 1)
        z = .02 - .965 * u ** 1.25 if q > 0 else .02 + .85 * (1 - (t + .1) / (BAT + .1))
        dv = t - DIP
        se = math.exp(-9 * max(0, dv)) * (dv > 0)
        w.kok.location = (-.44 + .05 * math.sin(7 * t) * (0 < q < DIP - BAT), -.55, z + .05 * abs(math.sin(9 * max(0, dv))) * math.exp(-5 * max(0, dv)))
        w.kok.rotation_euler = (0, .35 * math.sin(6 * t) * (1 - gecis(t, DIP, DIP + .1)) - .22 * gecis(t, DIP, DIP + .15), 0)
        w.ic.scale = (1 + .16 * se, 1 + .16 * se, 1 - .20 * se)
        if t < DIP:
            w.yuz.ayarla(1.45, (.3, .7), -.4, .8, 1.0, -.6)
            w.eller((-1.35, -.4, 1.15 + .25 * math.sin(20 * t)), (1.35, -.4, 1.15 - .25 * math.sin(20 * t)), z=.0)
        else:
            w.yuz.ayarla(.55, (.55, .75), -.45, .0, .1, -.4)
            w.eller((-1.25, -.5, -.55), (1.25, -.5, -.55), z=.0)
        s.halka.rotation_euler.x = .12
        sx, sy = .38, -.10
        s.kok.location = (sx, sy, .07 + d.h(sx, sy, 1.3 * t) * .8 + yaylan(q - .05, .06, 9, 2))
        s.kok.rotation_euler = (0, .05 * math.sin(2.6 * t), .0)
        s.yuz.ayarla(1.0, (0, 0), .9, .0 if t < 1.0 else .45, .6, gozluk="#15131C")
        s.eller((-1.05, .10, .92), (1.05, .10, .92), (-.16, 0, .02), (.16, 0, .02), "yumruk", "yumruk", z=.20)
        P.ayarla(q)
        kb.ayarla(t, gecis(q, .05, .2) * (1 - .6 * gecis(t, DIP, DIP + .3)))
        for i, o in enumerate(bl):
            o.location = (.95 - .75 * t - .30 * i, .15 + .3 * i, -.62 - .16 * i + .03 * math.sin(7 * t + i))
            o.rotation_euler = (0, 0, math.pi + .25 * math.sin(16 * t + i))
        tz.ayarla(dv)
        k = yumusat(t / sure)
        c.bak(np.array([.04 - .08 * k, -4.00 + .12 * k, .46]) + el_titremesi(t, .006) + [0, 0, sarsinti(t, DIP, .024)], (.0, 0, -.12))
    return kare


# ---------------------------------------------------------------- fermuar
def c_fermuar(sure):
    """Satürn karnındaki fermuarı açıyor: içeriden ışık ve gaz fışkırıyor."""
    uzay("#6A62E0", .60, 40, (0, 0), 1.1)
    s = Cisim("saturn", .66, halka_=(1.24, 1.66), goz=.185, yuz_z=.40)
    s.halka.rotation_euler = (.015, .09, 0)
    f = Fermuar(s.ic, .66, -.14, -1.25, .40)
    h = hale(.60, "#FFB34A", .38, 1.6)
    l = lamba((0, -1.1, -.35), 0.0, "#FFB04A", .15)
    isiklar((0, 0, .1), 1.05)
    r = np.random.default_rng(4)
    hr = []                                                       # fermuardan fırlayan H ve He harfleri, hep bize dönük
    for i in range(14):
        k, rk, kn = ("He", "#8E5BFF", "#3A2280") if i in (4, 11) else ("H", "#FF4A5C", "#7A1A28")
        o = yazi3(k, .20, m_plastik("fh" + rk, rk, .3, isima=.45), .035, .006, kenar=m_plastik("fhk" + kn, kn, .5))
        x = (-1, 1)[i % 2]
        hr.append((o, .30 + .038 * i, x * r.uniform(.35, .95), r.uniform(.55, 1.45), r.uniform(-.5, .5), r.uniform(.8, 1.15), o.rotation_euler.copy()))
    pf = [Ucusan(puf_mesh(r=.045), 12, (x * .62, -.62, -.62), (.20, .15, .9), (.4, 1.2), .95, 5 + i, .6) for i, x in enumerate((-1, 1))]
    kv = Ucusan([kivilcim_mesh(.008), kivilcim_mesh(.006, "#FFF3D0", 1.8)], 40, (0, -.85, -.40), (.40, .2, 1.0), (.6, 1.4), 1.0, 8, .5)
    c = Kamera(35)

    def kare(t):
        p = yumusat((t - .10) / .50)
        f.ayarla(p)
        ti = .012 * math.sin(40 * t) * p
        s.kok.location = (ti, 0, .02 * math.sin(4 * t))
        s.ic.scale = (1 + .04 * p + .02 * math.sin(18 * t) * p,) * 2 + (1 - .02 * p,)
        s.yuz.ayarla(1.0 + .4 * gecis(t, .45, .6), (0, -.85), .45 + .3 * p, .10 + .50 * gecis(t, .42, .58), .3 + .6 * p)
        g = np.array(f.surgu) / s.r
        s.eller((-1.02, -.95, -.20 - .35 * p), (g[0] + .02, g[1] - .10, g[2] - .02), (-.10, -.10, -.05), (.30, -.20, .0), "acik", "yumruk", z=.0)
        h.location, h.scale = (0, -.78, -.35), (max(1e-4, p * (1 + .05 * math.sin(20 * t))),) * 3
        l.data.energy = 26 * p
        for p_ in pf:
            p_.ayarla(t, gecis(t, .30, .55))
        kv.ayarla(t, gecis(t, .30, .5))
        for o, an, vx, vz, don, b, e0 in hr:
            q = t - an
            o.location = (vx * min(1, max(0, q) * 2.2) ** .8 * .82, -.92 - .30 * max(0, q), -.38 + vz * max(0, q) - .45 * max(0, q) ** 2)
            o.rotation_euler = (e0.x, don + .5 * math.sin(5 * t + an * 30), e0.z)
            o.scale = (max(1e-4, b * min(1, max(0, q) / .14)),) * 3
        k = yumusat(t / sure)
        c.bak(np.array([.06 - .12 * k, -3.62 + .42 * k, .10]) + el_titremesi(t, .006), (0, 0, -.20 - .03 * k))
    return kare


# ---------------------------------------------------------------- hidrojen + helyum
HE = .66


def c_atom(sure):
    """Satürn'ün içi: her yer H balonu dolu, aralarında tek tük He."""
    uzay("#FF9A4A", .95, 40, (0, 0), .25)
    y = Yapi()
    P = np.array([[[-9, 9, -15], [-9, 9, 15]], [[9, 9, -15], [9, 9, 15]]], float)
    y.izgara(P, malzeme("ic_fon", srgb("#E8873A"), 1.0, isima=.80))
    _yalniz_kamera(y.nesne("ic_fon", 0))
    r = np.random.default_rng(12)
    gaz = Ucusan(puf_mesh(("#FFD79A", "#F7B565", "#FFE9C4"), .20), 34, (0, 3.6, -3.4), (2.6, 1.2, 6.4), (.9, 2.4), .07, 5, .15)
    H = AtomBalon("H", "#FF4A5C", .40, ip=.7)
    E = AtomBalon("He", "#8E5BFF", .33, ip=.6)
    kal = AtomBalon._govde("H", "#FF4A5C", .22, .4)
    hf = yazi3("H", .17, m_plastik("atom_harf", "#FFFFFF", .3, isima=.35), .03, .006, kenar=m_plastik("atom_kenar#722129", "#722129", .5))
    ark = []
    while len(ark) < 26:
        p = np.array([r.uniform(-1.5, 1.5), r.uniform(.7, 3.0), r.uniform(-2.3, 2.4)])
        if all(np.linalg.norm((p - q[0])[[0, 2]]) > .42 for q in ark):
            ark.append((p, r.uniform(.75, 1.15), r.uniform(0, TAU)))
    kop = []
    for i in range(len(ark)):
        g = ekle(bpy.data.objects.new("bal", kal.data)) if i else kal
        t_ = ekle(bpy.data.objects.new("hf", hf.data)) if i else hf
        k0 = kok("kucuk")
        g.parent = t_.parent = k0
        t_.location, t_.rotation_euler = (0, -.225, -.01), (math.pi / 2, 0, 0) if abs(hf.rotation_euler.x) > 1 else hf.rotation_euler
        kop.append(k0)
    alan_isigi((-1.8, -3.0, 2.2), (0, 0, 0), 130, 1.4, "#FFF3DC")
    alan_isigi((2.2, -1.8, -.6), (0, 0, 0), 60, 1.2, "#FFC890")
    kf = Patlama(konfeti_mesh(b=.030), 46, (.40, .1, .28), (1.2, 2.6), (0, .2, .9), .9, 2.0, 1.5, sure=.8)
    c = Kamera(35)

    def kare(t):
        z1 = zipla(t + .10, .34)
        H.kok.location = (-.30 - .10 * gecis(t, HE - .1, HE + .1), -.05, .30 + .03 * math.sin(5 * t))
        H.kok.scale = (max(1e-4, z1),) * 3
        H.kok.rotation_euler = (0, .10 * math.sin(4 * t), .08 * math.sin(3 * t))
        bk = gecis(t, HE, HE + .1)
        H.yuz.ayarla(1.1 + .25 * bk, (.7 * bk, -.35 * bk), .9, .55 if t < HE else .25, .5)
        z2 = zipla(t - HE, .34, 2.4)
        E.kok.location = (.40, -.35, .02 + .05 * math.sin(6 * t + 1))
        E.kok.scale = (max(1e-4, z2),) * 3
        E.kok.rotation_euler = (0, .14 * math.sin(7 * t), -.10)
        E.yuz.ayarla(1.25, (-.15, .1), 1.0, .35 + .35 * abs(math.sin(16 * t)), .8)
        for g, (p, b, f) in zip(kop, ark):
            g.location = p + [.05 * math.sin(2 * t + f), 0, .06 * math.sin(3 * t + f)]
            g.rotation_euler = (0, .14 * math.sin(2.6 * t + f), 0)
            g.scale = (b,) * 3
        gaz.ayarla(t)
        kf.ayarla(t - HE)
        k = yumusat(t / sure)
        c.bak(np.array([-.10 + .18 * k, -3.05 + .15 * k, .10]) + el_titremesi(t, .006), (.02, 0, .02))
    return kare


# ---------------------------------------------------------------- basacak zemin yok
BAS, DUS, EL = .42, .62, 1.24


def c_gaz(sure):
    """Astronot Satürn'ün bulutlarına ayak basmaya çalışıyor, pufff diye gömülüyor; bulutlardan yalnız eli çıkıyor."""
    uzay("#D9A35E", .62, 40, (0, 9), 1.0)
    y = Yapi()
    x, yy = np.linspace(-9, 9, 120), np.concatenate([np.linspace(-2.6, 3, 70), np.linspace(3.1, 24, 50)])
    X, Y = np.meshgrid(x, yy, indexing="ij")
    Z = .055 * np.sin(2.3 * X + .8 * Y) + .045 * np.sin(4.1 * Y - 1.2 * X + 1) + .030 * np.sin(6.3 * X + 3 * Y) - .010 * Y
    y.izgara(np.stack([X, Y, Z], -1), malzeme("bulut_deniz", srgb("#E9C489"), 1.0, isima=.26, leke=.18, leke_olcek=1.1))
    r = np.random.default_rng(8)
    ms = [malzeme("bulut_top%d" % i, srgb(k), 1.0, isima=.40) for i, k in enumerate(("#FBE6BC", "#F0CC92", "#FFF4DC"))]
    for _ in range(170):                                          # pamuk gibi topaklar
        py = r.uniform(-1.5, 9) if _ < 110 else r.uniform(-1.6, 1.4)
        px = r.uniform(-1.0 - .42 * abs(py + 2), 1.0 + .42 * abs(py + 2))
        b = r.uniform(.11, .20) * (1 + .13 * max(0, py))
        yk = .30 if math.hypot(px, py + .1) < .55 else 1.0
        for k in range(5):
            q = np.array([r.uniform(-1.3, 1.3), r.uniform(-.8, .8), r.uniform(-.1, .55) * yk]) * b
            y.kure(b * r.uniform(.55, .95) * (.7 if yk < 1 else 1), ms[(_ + k) % 3], c=(px + q[0], py + q[1], q[2] - .35 * b - .010 * py), nu=11, nv=17)
    y.nesne("bulut_deniz", 60)
    hl = halka_mesh(9.5, 15.0, 160)                                # gökyüzünü saran halka
    hl.location, hl.rotation_euler = (3.0, 26, -5.5), (math.pi / 2 - .16, .42, 0)
    _yalniz_kamera(hl)
    ay = Cisim("ay", .42, kollu=False, goz=1e-3)
    ay.yuz.o.hide_render = True
    ay.kok.location = (-2.6, 14, 6.6)
    dal = lambda t: .16 * math.sin(16 * t)
    a = Astro(lambda t: dict(eller=((.10, .44 + dal(t) * (t > DUS), 1.40 + .42 * gecis(t, DUS, DUS + .12)), (.10, -.44 + dal(t) * (t > DUS), 1.40 + .42 * gecis(t, DUS, DUS + .12))),
                             goz=1.0 if t < BAS + .05 else 1.45, agiz=.35 if t < BAS + .05 else .9, gul=.9 if t < BAS + .05 else -.4, kas=.4 if t < BAS else 1.0, bas=(0, -.25 if t < DUS else .15)), .52)
    a.kok.rotation_euler.z = -.12
    fl = kok("el")
    bz = Yapi()
    bz.boru(np.array([[0, 0, -.40], [0, 0, 0]]), .055, malzeme("el_kol", srgb("#E9ECF2"), .7), n=16)
    e_m = malzeme("astro#FF7A2E", srgb("#FF7A2E"), .35, kat=.5)
    bz.kure((.075, .055, .080), e_m, c=(0, 0, .05), nu=12, nv=18)
    for i, b in enumerate((-.50, -.17, .17, .50)):
        bz.boru(np.array([[.055 * math.sin(b), 0, .07], [.13 * math.sin(b), 0, .07 + .11 * math.cos(b)]]), [.021, .019], e_m, n=10)
        bz.kure(.019, e_m, c=(.13 * math.sin(b), 0, .07 + .11 * math.cos(b)), nu=7, nv=10)
    bz.boru(np.array([[-.05, 0, .03], [-.13, 0, .075]]), [.022, .019], e_m, n=10)
    bz.kure(.019, e_m, c=(-.13, 0, .075), nu=7, nv=10)
    bz.nesne("el", 60).parent = fl
    alan_isigi((-2.4, -3.0, 3.2), (0, 0, .5), 170, 1.4, "#FFF0D0")
    alan_isigi((2.4, -1.6, 1.2), (0, 0, .5), 60, 1.2, "#C8B0FF")
    alan_isigi((.5, 3.0, 2.4), (0, 0, .5), 110, 1.2, "#FFD08A")
    pf = puf_mesh(("#F6DFB2", "#E9C388", "#FFF3DA"), .075)
    P1 = Patlama(pf, 60, (0, -.05, .04), (.8, 2.1), (0, -.1, .55), 1.1, 1.2, 2.2, (.5, 1.5), 5, 1.2)
    P2 = Patlama(pf, 26, (0, -.05, .04), (.5, 1.3), (0, -.1, .8), 1.0, 1.0, 2.2, (.4, 1.0), 6, .9)
    c = Kamera(35)

    def kare(t):
        z = .045 * math.exp(-6 * max(0, t - BAS)) * -1 * (t > BAS) + (1.25 * (1 - min(1, max(0, t + .12) / (BAS + .12))) ** 1.5 if t < BAS else 0)
        q = max(0, t - DUS)
        z -= 4.2 * q * q
        a.kok.location = (.0, -.05, max(-3, z + .02))
        a.ayarla(t)
        a.kok.rotation_euler.y = .10 * math.sin(20 * t) * gecis(t, BAS + .05, DUS)
        h = zipla(t - EL, .34, 1.7)
        fl.scale = (1.7,) * 3
        fl.location = (0, -.16, -.62 + .86 * h)
        fl.rotation_euler = (0, .42 * math.sin(13 * t) * gecis(t, EL + .1, EL + .25), 0)
        P1.ayarla(t - DUS - .10)
        P2.ayarla(t - EL)
        k = yumusat(t / sure)
        c.bak(np.array([.16 - .26 * k, -3.45 + .50 * k, .86 - .02 * k]) + el_titremesi(t, .006) + [0, 0, sarsinti(t, BAS, .012)], (0, 0, .40 - .10 * gecis(t, DUS, DUS + .5)))
    return kare


# ---------------------------------------------------------------- 760 Dünya
CAM_R, BIL = .62, .068


class CamSaturn(Cisim):
    """Cam karınlı Satürn: tepesindeki kapak açılır, içine Dünyalar dolar."""
    AGIZ = math.radians(62)

    def __init__(self, kapak=True, halka_=(1.22, 1.60)):
        super().__init__("saturn", CAM_R, halka_=halka_, goz=.185, yuz_z=.30, govde=False)
        y = Yapi()
        a, b = np.linspace(-math.pi, math.pi, 97), np.linspace(-math.pi / 2 + 1e-3, self.AGIZ, 40)
        y.izgara(CAM_R * np.stack([np.cos(b)[None] * np.cos(a)[:, None], np.cos(b)[None] * np.sin(a)[:, None], np.sin(b)[None] * np.ones((97, 1))], -1), m_cam_gezegen())
        o = y.nesne("cam", 0)
        o.data.shade_smooth()
        o.parent = self.ic
        o.visible_shadow = False
        k = Yapi()
        halka(k, CAM_R * math.cos(self.AGIZ), CAM_R * math.cos(self.AGIZ), CAM_R * math.sin(self.AGIZ), .018, malzeme("kavanoz", srgb("#F0AE2E"), .25, metal=.55, isima=.08), n=48, m=10)
        k.nesne("agiz", 60).parent = self.ic
        self.kapak = kok("kapak")
        k = Yapi()
        L = np.linspace(self.AGIZ, math.pi / 2, 9)
        k.donel([(1.01 * CAM_R * math.sin(q) - CAM_R * math.sin(L[0]), max(.001, 1.03 * CAM_R * math.cos(q)), max(.001, 1.03 * CAM_R * math.cos(q))) for q in L], malzeme("kapak_ust", srgb("#D8A762"), .4, kat=.5, isima=.10), n=48)
        k.kure(.040, malzeme("kavanoz", srgb("#F0AE2E"), .25), c=(0, 0, .105), nu=10, nv=16)
        k.nesne("kapak", 60).parent = self.kapak
        self.kapak.parent = self.ic
        self.bil = Bilyeler(self.ic, bilye_yolu(400, CAM_R - .015, BIL, 185, 76, .27, 5, .55), BIL)

    def kapat(self, p):
        """p: 0 açık (yana devrik), 1 kapalı."""
        u = np.array([(1 - p) * .47, 0, CAM_R * math.sin(self.AGIZ) + (1 - p) * .10])
        self.kapak.location, self.kapak.rotation_euler = u, (0, 1.25 * (1 - p), 0)


def c_doldur(sure):
    """Satürn'ün kapağı açık: küçük Dünyalar yağmur gibi içine doluyor."""
    uzay("#5F58DC", .62, 40, (0, 0), 1.1)
    s = CamSaturn()
    isiklar((0, 0, .1), 1.15)
    lamba((0, -1.4, .9), 14, "#FFFFFF", .3)
    kv = Ucusan([kivilcim_mesh(.007), kivilcim_mesh(.005, "#FFF3D0", 1.8)], 26, (0, -.2, -.9), (.95, .4, 2.1), (.6, 1.4), .3, 8, .5)
    c = Kamera(35)

    def kare(t):
        k = t * 24
        s.bil.ayarla(k)
        ti = .010 * math.sin(34 * t)
        s.kok.location = (0, 0, .02 * math.sin(4 * t) + .4 * ti)
        s.kok.rotation_euler = (0, .03 * math.sin(3 * t), 0)
        s.halka.rotation_euler = (.24 + .03 * math.sin(2 * t), .10, 0)
        s.kapat(0)
        s.yuz.ayarla(1.25, (0, .85 - .5 * gecis(t, .5, .7)), .9, .40 + .25 * abs(math.sin(9 * t)), .9)
        s.eller((-1.28, -.35, .62 + .06 * math.sin(9 * t)), (.86, -.30, 1.22), (-.08, 0, -.05), (.14, 0, 0), "acik", "yumruk", z=.02)
        kv.ayarla(t)
        w = yumusat(t / sure)
        c.bak(np.array([.10 - .18 * w, -3.70 + .30 * w, .42 - .08 * w]) + el_titremesi(t, .006), (0, 0, .14))
    return kare


def c_say(sure):
    """Yakından: bilyeler yükseliyor, sayaç 760'a koşuyor."""
    uzay("#5F58DC", .62, 40, (0, 0), 1.1)
    s = CamSaturn()
    n = Sayi3(.38)
    isiklar((0, 0, .1), 1.15)
    lamba((0, -1.4, .9), 14, "#FFFFFF", .3)
    kf = Patlama(konfeti_mesh(b=.026), 80, (0, .30, .75), (1.0, 2.9), (0, -.2, .9), 1.0, 2.2, 1.5, sure=1.0)
    c = Kamera(35)
    SON = .82

    def kare(t):
        k = 24 * 1.10 + t * 24 * 1.45
        s.bil.ayarla(k)
        s.kok.location = (0, 0, .02 * math.sin(4 * t) + .004 * math.sin(40 * t))
        s.halka.rotation_euler = (.24 + .03 * math.sin(2 * t + 1), .10, 0)
        p = min(1, t / SON)
        s.ic.scale = (1 + .05 * p, 1 + .05 * p, 1)
        s.kapat(0)
        s.yuz.ayarla(1.2 + .2 * p, (.35 * math.sin(7 * t), -.3), .6 - .5 * p, .45 * (1 - p) + .10, .5 + .5 * p)
        s.eller((-1.26, -.40, .38), (1.26, -.40, .38), z=.02)
        n.ayarla(180 + 580 * (1 - (1 - p) ** 1.6))
        z = 1 + .30 * math.exp(-6 * max(0, t - SON)) * math.cos(16 * max(0, t - SON)) * (t > SON)
        n.kok.location, n.kok.scale = (0, -.98, -.21), (z,) * 3
        kf.ayarla(t - SON)
        w = yumusat(t / sure)
        c.bak(np.array([-.08 + .14 * w, -3.15 + .25 * w, .34]) + el_titremesi(t, .006) + [0, 0, sarsinti(t, SON, .020)], (0, 0, -.20))
    return kare


ZIP = (.44, .92)


def c_tok(sure):
    """Tıka basa dolu Satürn tramplende: hıçkırıyor, zıplayıp suya atlıyor (video başa, 'cup' anına döner)."""
    uzay("#7F8CF2", .62, 40, (0, 0), 1.1)
    s = CamSaturn(halka_=(1.22, 1.60))
    y, m = Yapi(), m_plastik("tramplen", "#36C2D8", .4)
    y.kutu((-1.7, -.26, -.035), (.46, .26, .035), m, .02)
    for i in range(9):
        y.kutu((-1.55 + .22 * i, -.262, .034), (-1.47 + .22 * i, .262, .042), m_plastik("tramplen_s", "#FFFFFF", .5), .004)
    tp = y.nesne("tramplen", 30)
    y = Yapi()
    y.boru(np.array([[-1.05, -.22, -.05], [-1.05, -.22, -2.6]]), .045, malzeme("direk_m", srgb("#C9CED8"), .3, metal=.6, isima=.06), n=14)
    y.boru(np.array([[-1.05, .22, -.05], [-1.05, .22, -2.6]]), .045, malzeme("direk_m", srgb("#C9CED8"), .3), n=14)
    y.nesne("direk", 40).location = (0, 0, -.72)
    isiklar((0, 0, .1), 1.15)
    lamba((0, -1.4, .9), 14, "#FFFFFF", .3)
    tek = Cisim("dunya", .085, kollu=False, goz=.26)               # hıçkırıkla fırlayan Dünya
    kf = Patlama(konfeti_mesh(b=.024), 40, (0, -.3, .95), (.8, 2.0), (0, -.1, 1), .8, 2.2, 1.5, sure=.9)
    c = Kamera(35)

    def kare(t):
        s.bil.ayarla(75)
        h, eg = 0.0, .03
        for i, an in enumerate(ZIP):
            q = t - an
            if q > 0:
                u = (1.15, 3.6)[i]
                h = max(0, u * q - 3.4 * q * q) if i == 0 or q < 1 else h
        if t < ZIP[0]:
            eg = .03 + .10 * yumusat((t - .18) / .20) * (1 - gecis(t, ZIP[0] - .05, ZIP[0]))
        elif t < ZIP[1]:
            eg = .03 + .16 * yumusat((t - ZIP[1] + .20) / .14) * (1 - gecis(t, ZIP[1] - .05, ZIP[1]))
        else:
            eg = -.05 * math.exp(-4 * (t - ZIP[1])) * math.cos(26 * (t - ZIP[1]))
        tp.location, tp.rotation_euler = (0, 0, -.72), (0, eg, 0)
        uc = -.72 + .035 - .30 * eg
        s.kok.location = (.16 + .30 * max(0, t - ZIP[1]), 0, uc + CAM_R + h)
        ez = .10 * max(0, eg - .03) / .10
        s.ic.scale = (1.05 + .5 * ez, 1.05 + .5 * ez, 1 - .8 * ez + .05 * gecis(t, ZIP[1], ZIP[1] + .1))
        s.halka.rotation_euler = (.24, .10 + .08 * math.sin(9 * t), 0)
        hk = t - .10
        s.kapat(1 - .55 * math.exp(-7 * max(0, hk)) * (hk > 0) * abs(math.cos(9 * hk)))
        if t < .30:
            s.yuz.ayarla(1.35, (0, .5), -.1, .35, 1.0)
        elif t < ZIP[1]:
            s.yuz.ayarla(kirp(t, .4), (.1, -.1), .9, .25, .4)
        else:
            s.yuz.ayarla(.05, (0, 0), 1.0, .75, .8)
        yk = gecis(t, ZIP[1] - .06, ZIP[1] + .08)
        s.eller((-1.22, -.40, .15 + 1.05 * yk), (1.22, -.40, .15 + 1.05 * yk), z=.02)
        q = max(0, hk)
        tek.kok.location = (.02 + .55 * q, -.1, .75 + 1.9 * q - 1.6 * q * q) if hk > 0 else (0, 0, -9)
        tek.kok.rotation_euler = (0, 5 * q, 0)
        tek.yuz.ayarla(1.4, (0, .3), .8, .7, 1.0)
        kf.ayarla(hk)
        w = yumusat(t / sure)
        c.bak(np.array([-.12 + .16 * w, -3.75 + .10 * w, .10]) + el_titremesi(t, .006) + [0, 0, sarsinti(t, ZIP[1], .016)], (.02, 0, .12 + .10 * gecis(t, ZIP[1], sure)))
    return kare


CEKIM = {k[2:]: v for k, v in list(globals().items()) if k.startswith("c_")}

if __name__ == "__main__":
    main(CEKIM)
