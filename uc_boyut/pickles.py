"""'Çalınan Dünya Kupası'nı köpek buldu' videosunun çekimleri. Komut düzeni cekimler.py ile aynı. Kişiler uydurma çizgi film tipleridir."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from canli import Hayvan, goz, kopek  # noqa: E402
from cekimler import main, nesne  # noqa: E402
from ev import Kisi, m_cizgili  # noqa: E402
from futbol import Oyuncu, cim, forma, rimet, tribun  # noqa: E402
from kutuphane import _yalniz_kamera, buyutec, duzlem, huzme, kumas, lamba, m_huzme, m_isik, oda_havasi, spot, yumusat  # noqa: E402
from londra import (bekci_takimi, cit, el_feneri, hirsiz_takimi, otobus, pantolon, parlamento, polis_takimi, saat_kulesi, sokak_lambasi, telefon, tugla_duvar)  # noqa: E402
from ortak import Patlama, Ucusan, gecis, hale, kivilcim_mesh, konfeti_mesh, m_altin_isik, m_plastik, m_resim, resimli, sekil3, cubuk, yazi3, zipla  # noqa: E402
from sahne import Kamera, alan_isigi, el_titremesi  # noqa: E402
from varlik import Kumas, _ara, _dag, halka  # noqa: E402
from yapi import TAU, Yapi, ekle, m_altin, m_tahta, malzeme, rot, srgb, tas  # noqa: E402

ON = -math.pi / 2                                       # kameraya (-Y) dönük


def sallan(t, hiz=17):
    return math.sin(hiz * t)


def cam_vitrin(en=.52, der=.46, z0=.80, z1=1.50, acik=0.0):
    """Cam sergi dolabı: altın çıtalar, hafif parıltı; acik: ön kapağın açılma açısı (rad)."""
    y, al = Yapi(), m_altin()
    a, b = en / 2, der / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            y.kutu((sx * a - .010, sy * b - .010, z0), (sx * a + .010, sy * b + .010, z1), al, .003)
    for z in (z0, z1):
        for s in (-1, 1):
            y.kutu((-a, s * b - .010, z - .012), (a, s * b + .010, z + .012), al, .003)
            y.kutu((s * a - .010, -b, z - .012), (s * a + .010, b, z + .012), al, .003)
    o = y.nesne("vitrin", 30)
    y = Yapi()
    pr = m_huzme("cam_parilti", "#DDEBFF", .16, .01)
    y.izgara(np.array([[[-a, b, z0], [-a, b, z1]], [[a, b, z0], [a, b, z1]]]), pr)
    y.izgara(np.array([[[a, -b, z0], [a, -b, z1]], [[a, b, z0], [a, b, z1]]]), pr)
    _yalniz_kamera(y.nesne("camlar", 0)).parent = o
    y = Yapi()                                          # açılan ön kapak: menteşe solda
    for q in ((0, .012), (en - .012, en)):
        y.kutu((q[0], -.008, z0), (q[1], .008, z1), al, .003)
    for z in (z0, z1 - .012):
        y.kutu((0, -.008, z), (en, .008, z + .012), al, .003)
    k = y.nesne("kapak", 30)
    k.parent, k.location, k.rotation_euler.z = o, (-a, -b, 0), -acik
    return o


def kaide(en=.60, der=.54, h=.78, renk="#6E3A1E"):
    y, ah = Yapi(), m_tahta("kaide", renk, "#3A1B0C", puruz=.35, yag=.3)
    y.kutu((-en / 2 - .03, -der / 2 - .03, 0), (en / 2 + .03, der / 2 + .03, .08), ah, .012)
    y.kutu((-en / 2, -der / 2, .06), (en / 2, der / 2, h - .05), ah, .012)
    y.kutu((-en / 2 - .03, -der / 2 - .03, h - .06), (en / 2 + .03, der / 2 + .03, h), ah, .012)
    y.kutu((-en / 2 + .07, -der / 2 - .012, .16), (en / 2 - .07, -der / 2 + .01, h - .14), m_tahta("kaide2", "#8C5128", "#4A2511", puruz=.35, yag=.3), .010)
    return y.nesne("kaide", 30)


# ---------------------------------------------------------------- açılış: hırsız
def c_hirsiz(sure):
    """Maskeli hırsız kupaya sarılmış sırıtıyor; alarm çalınca tüyüyor."""
    oda_havasi("#4C5E92", .42, "#141826", .03, .5)
    duzlem("duvar", (-4, 4), 1.9, (0, 5), malzeme("muze_duvar", srgb("#2E4A6E"), .9, leke=.15, leke_olcek=1.4))
    duzlem("yer", (-4, 4), (-4, 1.9), 0, m_tahta("muze_yer", "#7A4826", "#3E2110", puruz=.3, yag=.3))
    y, ah, al = Yapi(), m_tahta("muze_lambri", "#5E341A", "#2A1208", puruz=.35, yag=.3), m_altin()
    y.kutu((-4, 1.82, 0), (4, 1.9, 1.05), ah, .01)
    y.kutu((-4, 1.79, 1.02), (4, 1.9, 1.10), ah, .01)
    for i, x in enumerate((-.86, .86)):                         # tablolar
        y.kutu((x - .36, 1.84, 1.42), (x + .36, 1.9, 2.42), al, .02)
    y.nesne("lambri", 30)
    for x in (-.86, .86):
        p = resimli("pullar", .62, .90, m_resim("pullar", .7, isima=.10))
        p.location = (x, 1.835, 1.92)
    k = kaide()
    v = cam_vitrin(z0=.80, z1=1.44, acik=2.0)
    for o in (k, v):
        o.location = (.62, 1.25, 0)
    y = Yapi()                                                  # tepe lambası
    y.donel([(0, .075, .075), (.03, .075, .075), (.035, .060, .060)], malzeme("alarm_alt", srgb("#22252E"), .4), n=24, kapak=True)
    y.donel([(.035, .056, .056), (.10, .054, .054), (.135, .035, .035), (.145, .002, .002)], m_isik("alarm", "#FF2A1E", 3.0), n=24)
    y.nesne("alarm", 50).location = (.62, 1.25, 1.46)
    kr = lamba((.62, 1.0, 1.75), 0, "#FF2A1E", .10)
    kr2 = lamba((-.9, -1.0, 2.2), 0, "#FF3A2A", .30)
    ha = hale(.85, "#FF3020", .9, 1.5)
    ha.location = (.62, 1.05, 1.54)
    g = ekle(bpy.data.objects.new("grup", None))

    def poz(t):
        s = gecis(t, .60, .72)                                  # alarm: şaşkınlık
        b = .55 * math.sin(t * 8.5) * (1 - s)
        n = .012 * math.sin(t * 15)
        return dict(eller=((.275, .115, 1.20 + n), (.265, -.120, 1.13 + n)), goz=.80 + .60 * s, bak=(b * 1.3, .1), agiz=.10 * (1 - s) + .75 * s, gul=1.0 * (1 - s) - .1 * s, kas=.2 + .8 * s,
                    bas=(b * .22 + .25 * s, .02), egim=.03 + .10 * gecis(t, .84, .96))
    a = Kisi((0, 0, 0), ON, 1.0, poz, giysi=m_cizgili("#F3EFE4", "#23252E", 13, 0), sac="#2A1C14", ek=hirsiz_takimi, etek=False)
    a.o.parent = g
    pantolon("#23252E").parent = a.o
    ku = rimet(.44)
    ku.parent = g
    alan_isigi((-1.6, -2.6, 2.6), (0, 0, 1.4), 90, 1.0, "#FFE9C8")
    alan_isigi((1.8, .9, 2.4), (0, 0, 1.5), 46, .8, "#8FB4FF")
    spot((0, -1.2, 3.6), (0, 0, 1.2), 120, 40, .7, "#FFF2D8", .1)
    pr = Ucusan([kivilcim_mesh(.0045, "#FFE9A8", 3)], 16, (0, -.32, 1.30), (.20, .05, .26), (.5, 1.4), .06, 3, .4)
    c = Kamera(35)

    def kare(t):
        a.ayarla(t)
        q = max(0, t - .84)
        x = 5.2 * q * q
        g.location = (x, 0, .030 * abs(math.sin(t * 7.5)) + .05 * abs(math.sin(q * 24)))
        ku.location, ku.rotation_euler = (0, -.30, .985 + .012 * math.sin(t * 15)), (0, .05 * math.sin(t * 9), .15 * math.sin(t * 4))
        f = max(0, math.sin((t - .60) * 22)) if t > .60 else 0.0
        kr.data.energy, kr2.data.energy = 70 * f, 46 * f
        ha.scale = (.02 + f,) * 3
        pr.ayarla(t)
        s = yumusat(t / sure)
        c.bak(np.array([-.12 + .10 * s, -2.42 + .12 * s, 1.50]) + el_titremesi(t, .010 + .02 * (t > .6)), (.02, 0, 1.46))
    return kare


# ---------------------------------------------------------------- köpek ve kupa
def bahce(z=0.0, guc=1.0, uzak=5.2):
    """Kaldırım, çit ve tuğla evler: köpeğin mahallesi."""
    oda_havasi("#A9C6E8", .62 * guc, "#D9E2EC", .012, .5)
    duzlem("cim", (-6, 6), (-.62, .75), z, malzeme("bahce_cim", srgb("#4E9A3C"), .95, leke=.35, leke_olcek=7, kabart=(50, .9)))
    y, k, t = Yapi(), malzeme("kaldirim", srgb("#A7A39A"), .85, leke=.18, leke_olcek=3, kabart=(30, .25)), malzeme("bordur", srgb("#C9C5BA"), .8)
    for i in range(16):
        y.kutu((-6 + i * .75 + .008, -1.72, z - .05), (-6 + i * .75 + .742, -.70, z + .012), k, .008)
    y.kutu((-6, -.70, z - .05), (6, -.62, z + .035), t, .01)
    y.kutu((-6, -1.84, z - .10), (6, -1.73, z + .012), t, .01)
    y.nesne("kaldirim", 30)
    duzlem("yol", (-6, 6), (-6, -1.84), z - .07, malzeme("asfalt", srgb("#3E4148"), .8, leke=.2, leke_olcek=5))
    e = resimli("cephe", 13.0, 6.5, m_resim("cephe", .9, isima=.10))
    e.location = (0, uzak, z + 3.0)
    g = resimli("gokyuzu", 40, 24, malzeme("gok_duz", srgb("#BFD7F0"), 1, isima=.75))
    g.location = (0, uzak + 3, 8)


def c_kopek(sure):
    """Köpek kupanın yanında oturuyor, patisi üstünde, dili dışarıda."""
    bahce()
    cit(-3, 3, .75, 1.35, .72, 3, 520)
    ku = rimet(.54, (.215, -1.02, .012))
    o = Hayvan(kopek, (-.20, -.92, .012), ON + .30, 1.0, lambda t: dict(
        otur=1.0, pati=(.205 + .008 * math.sin(9 * t), .262, .365), agiz=.45 + .20 * abs(math.sin(13 * t)) + .30 * gecis(t, .46, .54) * (1 - gecis(t, .74, .84)), dil=1.0, kuyruk=sallan(t), kulak=.15 + .7 * gecis(t, .44, .56),
        goz_=1.05 + .25 * gecis(t, .44, .56), gul=1.0, bas=(-.10 + .08 * math.sin(3 * t), -.02 - .06 * abs(math.sin(13 * t)), .10 * math.sin(4.5 * t)), kas=.5))
    alan_isigi((-1.8, -3.4, 2.4), (0, -.9, .4), 150, 1.2, "#FFE8C4")
    alan_isigi((2.0, .4, 1.8), (0, -.9, .5), 80, .9, "#FFD08A")
    spot((.22, -2.6, 2.2), (.22, -1.0, .30), 60, 26, .7, "#FFF4D8", .08)
    ha = hale(.55, "#FFC24A", .55)
    ha.location = (.22, -.76, .34)
    pr = Ucusan([kivilcim_mesh(.0055, "#FFE9A8", 3)], 26, (.22, -1.10, .34), (.24, .10, .34), (.5, 1.4), .08, 5, .4)
    pat = Patlama([kivilcim_mesh(.008), kivilcim_mesh(.006, "#FFF3D0", 2)] + konfeti_mesh(b=.013), 90, (.05, -.95, .55), (1.0, 2.4), (0, -.2, 1), .9, 2.0, 1.5, sure=1.3)
    c = Kamera(35)

    def kare(t):
        o.ayarla(t)
        q = t - .48
        ku.rotation_euler.z = .25 * math.sin(2.2 * t)
        pr.ayarla(t)
        pat.ayarla(q)
        s = yumusat(t / sure)
        z = .012 * math.exp(-6 * max(0, q)) * (q > 0) * math.sin(80 * q)
        c.bak(np.array([.10 - .10 * s, -2.98 + .20 * s, .52 + z]) + el_titremesi(t, .008), (.02, -.92, .38))
    return kare


# ---------------------------------------------------------------- Londra
def c_londra(sure):
    """Londra: saat kulesi, parlamento, geçen kırmızı otobüs."""
    oda_havasi("#A2BEE0", .78, "#BFD3EA", .013, .50)
    g = resimli("gok", 90, 60, malzeme("londra_gok", srgb("#8DB9EA"), 1, isima=.90))
    g.location = (0, 40, 18)
    ka = malzeme("bulut", srgb("#F6F8FB"), 1, isima=.75)
    y, r = Yapi(), np.random.default_rng(7)
    for x, z, b in ((-7.5, 13.5, 1.5), (6.5, 15.5, 1.9), (3.0, 11.0, 1.0)):
        for i in range(7):
            y.kure((b * r.uniform(.6, 1.0), .5, b * r.uniform(.32, .5)), ka, c=(x + (i - 3) * b * .55, 32 + r.uniform(-.5, .5), z + r.uniform(-.2, .3) * b), nu=9, nv=16)
    bu = _yalniz_kamera(y.nesne("bulutlar", 60))
    ku = saat_kulesi()
    ku.location, ku.scale = (-1.9, 13.6, 0), (1.18, 1.18, 1.0)
    pa = parlamento(12.0, 2.9)
    pa.location = (-1.3, 14.0, 0)
    pb = parlamento(6.0, 2.3)
    pb.location = (-8.6, 14.8, 0)
    duzlem("yol", (-12, 12), (-6, 9), 0, malzeme("islak_yol", srgb("#4A4F58"), .22, leke=.3, leke_olcek=1.2, kat=.5))
    duzlem("meydan", (-12, 12), (3.2, 13.5), .012, malzeme("meydan", srgb("#8FA468"), .95, leke=.3, leke_olcek=3))
    y = Yapi()
    for i in range(9):
        y.kutu((-6.6 + i * 1.6, .62, .001), (-5.8 + i * 1.6, .74, .006), malzeme("serit", srgb("#EDEBE2"), .7), .002)
    y.kutu((-12, 1.75, 0), (12, 3.2, .10), malzeme("kaldirim2", srgb("#ABA79D"), .85, leke=.15, leke_olcek=3), .02)
    y.nesne("yer_cizgi", 30)
    cit(-12, -.2, 3.3, 3.9, .55, 3, 90, .16)
    cit(1.2, 12, 3.3, 3.9, .55, 4, 90, .16)
    tl = telefon()
    tl.location, tl.scale, tl.rotation_euler.z = (1.02, 2.15, .10), (.62,) * 3, -.16
    for x in (-1.42, 2.9):
        sokak_lambasi(2.6, 1.2).location = (x, 2.0, .10)
    ot = otobus()
    l = bpy.data.lights.new("gunes", "SUN")
    l.energy, l.angle, l.color = 3.4, .06, srgb("#FFE4BC")[:3]
    from mathutils import Vector
    s_ = ekle(bpy.data.objects.new("gunes", l))
    s_.rotation_euler = Vector((.62, .60, -.52)).to_track_quat("-Z", "Y").to_euler()
    ks = []
    y = Yapi()                                                  # güvercin: iki kanat
    y.ucgen([[-.10, 0, .02], [0, 0, 0], [0, .05, 0], [.10, 0, .02]], [[0, 1, 2], [2, 1, 3]], malzeme("kus", srgb("#FFFFFF"), .8, isima=.4))
    me = y.mesh("kus", 0)
    for i in range(7):
        ks.append(nesne("kus", me, olcek=1.4))
    c = Kamera(35)

    def kare(t):
        s = float(yumusat(min(1, t / sure)))
        x = 3.3 - 3.75 * (1 - (1 - min(1, t / 2.6)) ** 1.7)
        ot.location = (x, .05, .006 * math.sin(38 * t))
        ot.rotation_euler.y = .006 * math.sin(21 * t)
        bu.location.x = .25 * t
        for i, k in enumerate(ks):
            k.location = (-3.4 + 1.5 * t + .5 * i + .3 * math.sin(i * 2.1), 9.0, 5.4 + .32 * math.sin(i * 1.7) + .30 * t)
            k.scale = (1.5, 1.5, 1.5 * (1 + 1.6 * math.sin(17 * t + i)))
        c.bak(np.array([.35 - .35 * s, -4.55 + .55 * s, 1.02 + .12 * s]) + el_titremesi(t, .012), (.05, 6, 2.62))
    return kare


# ---------------------------------------------------------------- sergi: vitrin boş
def kupa_izi(olcek, yer):
    """Kupanın olduğu yerde yanıp sönen kesik çizgili siluet."""
    P = [(0, 1), (.165, .97), (.135, .86), (.07, .77), (.13, .80), (.185, .73), (.185, .64), (.10, .58), (.045, .55), (.04, .46), (.065, .21), (.115, .17), (.135, 0), (0, 0)]
    P = P + [(-a, b) for a, b in P[::-1]]
    d = np.array(P, float)
    u = np.r_[0, np.cumsum(np.hypot(*np.diff(d, axis=0).T))]
    n = 58
    s = np.linspace(0, u[-1], n, endpoint=False)
    y, m = Yapi(), m_isik("iz", "#FFE08A", 3.0)
    for i in range(0, n):
        if i % 2:
            continue
        a, b = (np.array([np.interp(q, u, d[:, 0]), 0, np.interp(q, u, d[:, 1])]) * olcek for q in (s[i], s[i] + .75 * u[-1] / n))
        y.boru(np.array([a, (a + b) / 2, b]), .0045, m, n=6)
    o = _yalniz_kamera(y.nesne("iz", 0))
    o.location = yer
    return o


def c_sergi(sure):
    """Pul sergisinde vitrin bomboş; bekçi şaşkın."""
    oda_havasi("#8C94B4", .55, "#1A1814", .02, .4)
    duzlem("duvar", (-4, 4), 1.7, (0, 5), malzeme("sergi_duvar", srgb("#8E2B33"), .9, leke=.12, leke_olcek=1.4))
    duzlem("yer", (-4, 4), (-4, 1.7), 0, m_tahta("sergi_yer", "#9A6236", "#54301A", puruz=.3, yag=.3))
    y, ah = Yapi(), m_tahta("muze_lambri", "#5E341A", "#2A1208", puruz=.35, yag=.3)
    y.kutu((-4, 1.62, 0), (4, 1.7, .95), ah, .01)
    y.kutu((-4, 1.58, .92), (4, 1.7, 1.0), ah, .01)
    y.nesne("lambri", 30)
    al = m_altin()
    for i, x in enumerate((-1.02, 0, 1.02)):
        y = Yapi()
        y.kutu((-.45, 0, -.60), (.45, .05, .60), al, .02)
        y.nesne("cerceve", 30).location = (x, 1.64, 1.88)
        p = resimli("pullar", .80, 1.09, m_resim("pullar", .7, isima=.15))
        p.location = (x, 1.632, 1.88)
    kaide().location = (-.20, 0, 0)
    v = cam_vitrin(z0=.80, z1=1.46, acik=1.75)
    v.location = (-.20, 0, 0)
    y = Yapi()
    y.kure((.17, .15, .045), kumas("#7A1024"), c=(-.20, 0, .83), nu=12, nv=24)
    y.nesne("yastik", 60)
    iz = kupa_izi(.50, (-.20, -.02, .865))
    y, kd = Yapi(), malzeme("ip_kadife", srgb("#B3142B"), .8, kumas=.5)      # kırmızı halat
    for x in (-.92, .52):
        y.donel([(0, .085, .085), (.02, .085, .085), (.03, .020, .020), (.78, .018, .018), (.80, .034, .034), (.85, .030, .030), (.87, .002, .002)], al, n=20, M=tas(x, -.62, 0), kapak=True)
    a = np.linspace(0, 1, 21)
    y.boru(np.stack([-.92 + 1.44 * a, -.62 + 0 * a, .77 - .72 * a * (1 - a)], -1), .021, kd, n=10)
    y.nesne("halat", 50)

    def poz(t):
        s = gecis(t, .14, .30)
        w = .020 * math.sin(26 * t)
        el = np.array([.16, .20, 1.10]) * (1 - s) + np.array([.055, .175, 1.86]) * s
        e2 = np.array([.16, -.20, 1.10]) * (1 - s) + np.array([.055, -.175, 1.86]) * s
        return dict(eller=(tuple(el + [0, w, 0]), tuple(e2 + [0, w, 0])), goz=.9 + .55 * s, agiz=.05 + .85 * s, gul=-.2 * s, kas=1.0 * s, bas=(.34 * math.sin(7.5 * t) * s * (t > .6) - .30 * (1 - s) - .25 * s * (t <= .6), .10 - .08 * s), bak=(-.6, -.3 * (1 - s)))
    b = Kisi((.40, .36, 0), ON, .98, poz, giysi=kumas("#2A4272"), yaka=kumas("#F2EFE6"), sac="#8C8680", biyik="#8C8680", ek=bekci_takimi, etek=False)
    pantolon("#23365E").parent = b.o
    alan_isigi((-1.8, -2.8, 2.9), (0, 0, 1.2), 150, 1.2, "#FFE9C8")
    alan_isigi((2.0, -.6, 2.4), (0, 0, 1.4), 50, .8, "#A9C4FF")
    sp = spot((-.20, -1.0, 3.2), (-.20, 0, .95), 110, 24, .6, "#FFF4DC", .06)
    del sp
    un = yazi3("?", .34, m_plastik("soru_k", "#FF3B30", isima=.25), .07, .010, kenar=m_plastik("soru_b", "#FFFFFF", isima=.4))
    c = Kamera(35)

    def kare(t):
        b.ayarla(t)
        f = .5 + .5 * math.sin(t * 15)
        iz.scale = (1, 1, 1) if f > .28 else (1e-4,) * 3
        k = zipla(t - .55, .32)
        un.scale, un.location, un.rotation_euler = (k,) * 3, (.70, -.14, 1.78 + .02 * math.sin(8 * t)), (0, .16 + .12 * math.sin(10 * t), 0)
        s = yumusat(t / sure)
        c.bak(np.array([-.30 + .16 * s, -3.38 + .34 * s, 1.34]) + el_titremesi(t, .010), (.08, 0, 1.10))
    return kare


# ---------------------------------------------------------------- polis: yedi gün
def gun_karti(i):
    y = Yapi()
    y.kutu((-.076, 0, -.088), (.076, .018, .088), m_plastik("kart", "#FBF6E8", .5, isima=.18), .010)
    y.kutu((-.077, -.004, .046), (.077, .016, .089), m_plastik("kart_ust", "#D7263D", .4, isima=.1), .010)
    o = y.nesne("kart", 30)
    n = yazi3(str(i), .088, m_plastik("kart_sayi", "#23262E", .5), .008, .001)
    n.parent, n.location = o, (0, -.004, -.022)
    kr = m_plastik("carpi", "#E3170A", .3, isima=.35)
    x = sekil3([cubuk((-.058, -.066), (.058, .066), .024)], kr, .022, .004)
    x2 = sekil3([cubuk((-.058, .066), (.058, -.066), .024)], kr, .022, .004)
    x2.parent = x
    x.parent, x.location = o, (0, -.026, -.012)
    return o, x


def c_polis(sure):
    """Polis bir hafta boyunca büyüteçle, fenerle arıyor; her gün bir çarpı, sonunda omuz silkiyor."""
    oda_havasi("#4A5C96", .62, "#5A6A94", .030, .60)
    tugla_duvar((-4, 4), 1.7, (0, 5), (3.2, 2.0))
    duzlem("yer", (-4, 4), (-4, 1.7), 0, malzeme("islak_tas", srgb("#3A3F4A"), .22, leke=.3, leke_olcek=3, kat=.5, kabart=(9, .5)))
    for x in (-.92,):
        sokak_lambasi(2.35, 3.4, 46).location = (x, 1.05, 0)
    y = Yapi()                                                  # çöp kutusu
    te = malzeme("teneke", srgb("#7C8794"), .4, metal=.7)
    y.donel([(0, .20, .20), (.62, .24, .24), (.64, .26, .26), (.67, .26, .26), (.70, .22, .22), (.80, .05, .05), (.81, .001, .001)], te, n=30)
    y.nesne("cop", 40).location = (.98, 1.15, 0)
    KO = .95
    st = {}

    def poz(t):
        s = gecis(t, 1.72, 1.98)
        x = .16 * math.sin(t * 3.4)
        sag = np.array([.245, -.060, 1.455]) * (1 - s) + np.array([.17, -.47, 1.33]) * s               # büyüteç eli
        sol = np.array([.32, .27 + x, 1.20]) * (1 - s) + np.array([.17, .47, 1.33]) * s
        st["s"], st["x"] = s, x
        return dict(eller=(tuple(sol), tuple(sag)), goz=1.05 + .15 * s, agiz=.04 + .10 * s, gul=-.1 - .7 * s, kas=.3 + .8 * s, bas=(.22 * math.sin(t * 3.4) * (1 - s) + .16 * math.sin(t * 9) * s, .06 - .04 * s), bak=(.7 * math.sin(t * 3.4) * (1 - s), 0), egim=.05 * (1 - s))
    p = Kisi((0, 0, 0), ON, KO, poz, giysi=kumas("#1B2744"), yaka=kumas("#1B2744"), sac="#7A3E1C", biyik="#9A5224", ek=polis_takimi, etek=False)
    pantolon("#1B2744").parent = p.o
    by = buyutec()
    by.scale = (1.85,) * 3
    y = Yapi()                                                  # mercekte büyüyen göz
    goz(y, np.eye(4), (0, 0, 0), .058, 1.0, (0, 0), "#4F86B8", None, bebek=.36)
    gz = y.nesne("buyuk_goz", 60)
    gz.rotation_euler.z = ON
    fe = el_feneri(3.0, .46)
    fi = spot((0, 0, 0), (0, -1, 0), 26, 26, .8, "#FFF0C8", .04)
    kr = [gun_karti(i + 1) for i in range(7)]
    y = Yapi()
    a = np.linspace(-1.1, 1.1, 40)
    y.boru(np.stack([a, 0 * a - .30, 2.335 + .045 * a ** 2], -1), .0055, malzeme("ip", srgb("#D9C9A0"), .9), n=6)
    y.nesne("ip", 50)
    alan_isigi((-1.2, -2.6, 2.6), (0, 0, 1.6), 175, 1.0, "#FFE6C0")
    alan_isigi((1.7, -.2, 2.5), (0, 0, 1.6), 110, .8, "#8FAEFF")
    c = Kamera(35)

    def kare(t):
        p.ayarla(t)
        R = lambda q: np.array([q[1] * KO, -q[0] * KO, q[2] * KO])      # kişi ekseni → dünya
        s = st["s"]
        el = R(p.uc[1])
        gb = .22 * math.sin(t * 3.4)
        e = np.array([-.050 * KO + .11 * math.sin(gb), -.235 - .03 * math.cos(gb), 1.640])
        m1 = e
        m2 = el + np.array([-.035, -.03, .27])
        by.location = m1 * (1 - s) + m2 * s
        by.rotation_euler = (math.pi / 2, -math.pi / 2 + .12 - .22 * s, 0)
        gz.location = m1 + [.004, .045, 0]
        gz.scale = (.55 * (1 - s) + 1e-4, 1 - s + 1e-4, 1 - s + 1e-4)
        gz.rotation_euler.z = ON + .35 * math.sin(t * 3.4)
        f = R(p.uc[0]) + np.array([0, -.10, .01])
        fe.location = f
        ac = ON + .55 * math.sin(t * 3.4) + .75 * s
        fe.rotation_euler = (0, .16 - .5 * s, ac)
        fi.location = f
        from mathutils import Vector
        fi.rotation_euler = Vector((math.cos(ac), math.sin(ac), -.16)).to_track_quat("-Z", "Y").to_euler()
        for i, (o, x) in enumerate(kr):
            u = -.486 + .162 * i
            k = zipla(t - .16 - .215 * i, .24, 2.4)
            o.location, o.rotation_euler = (u, -.305, 2.235 + .045 * u * u), (.10 * math.sin(6 * t + i), 0, .05 * math.sin(4 * t + 2 * i))
            x.scale, o.scale = (k,) * 3, (.92,) * 3
            x.rotation_euler.y = .12 * math.sin(i * 2.7)
        q = yumusat(t / sure)
        c.bak(np.array([.10 - .20 * q, -2.62 + .14 * q, 1.86]) + el_titremesi(t, .010), (0, 0, 1.775))
    return kare


# ---------------------------------------------------------------- Pickles koku alıyor
def c_kokla(sure):
    """Köpek kaldırımda koklaya koklaya gidiyor."""
    bahce()
    cit(-6, 6, .72, 1.40, .78, 3, 330)
    V = .95
    sx = lambda t: -.62 + V * t

    def poz(t):
        k = .5 + .5 * math.sin(20 * t)
        u = gecis(t, 1.06, 1.24)
        return dict(faz=-V * math.pi / .26 * t, adimlik=.13, egil=.80 * (1 - .75 * u), kafa=(.02, 0, .015 * k), bas=(.10 * math.sin(6 * t), (.42 + .10 * k) * (1 - u) - .05 * u, 0), kulak=.05 + .85 * u, kuyruk=sallan(t, 15), goz_=.85 + .5 * u, gul=.6, bak=(0, -.4 * (1 - u)), kas=.8 * u)
    o = Hayvan(kopek, (0, -1.16, .012), 0.0, 1.0, poz)
    kk = m_isik("koku", "#FFD75A", 1.5)                         # koku izi: dalgalı altın şerit
    izler = []
    for j in range(3):
        y = Yapi()
        a = np.linspace(0, 1, 70)
        y.boru(np.stack([1.9 * a, .02 * j + 0 * a, .10 + .06 * j + .028 * np.sin(a * 24 + 2 * j)], -1), .0075 * np.sin(np.pi * np.clip(a, .02, .98)) ** .5, kk, n=6)
        izler.append(_yalniz_kamera(y.nesne("koku", 60)))
    alan_isigi((-1.6, -3.8, 2.6), (0, -1.1, .4), 170, 1.3, "#FFEBCB")
    alan_isigi((2.2, .3, 2.0), (0, -1.1, .4), 70, .9, "#FFD9A0")
    c = Kamera(35)

    def kare(t):
        x = sx(t)
        o.kok.location.x = x
        o.ayarla(t)
        for j, i in enumerate(izler):
            i.location = (x + .72 - .10 * ((t * 1.6 + j / 3) % 1), -1.20, .015 * math.sin(9 * t + j))
        s = yumusat(t / sure)
        c.bak(np.array([x * .82 + .16, -3.70 + .22 * s, .66]) + el_titremesi(t, .010), (x * .82 + .16, -1.1, .50))
    return kare


# ---------------------------------------------------------------- gazeteye sarılı paket
def paket_noktalari(uz=.46, tohum=2):
    r = np.random.default_rng(tohum)
    u, v = np.linspace(0, 1, 40), np.linspace(0, TAU, 48, endpoint=False)
    pr = np.interp(u, [0, .03, .10, .24, .42, .60, .78, .90, .97, 1], [.004, .046, .076, .088, .070, .070, .098, .104, .075, .004])
    U, V = np.meshgrid(u, v, indexing="ij")
    k = 0
    for i in range(7):
        a, b, f = r.uniform(3, 9), r.integers(2, 7), r.uniform(0, 6)
        k = k + np.abs(np.sin(a * 2 * U + b * V + f)) * r.uniform(.4, 1)
    R = pr[:, None] * (1 + .055 * (k - 2.6))
    return np.stack([uz * (U - .5), R * np.cos(V), R * np.sin(V) + .095], -1)


def paket(uz=.46):
    y = Yapi()
    y.izgara(paket_noktalari(uz), m_resim("gazete", .85), kv=True, uv=(-1.3, -1.5))
    ip = malzeme("sicim", srgb("#B58A4A"), .9)
    P = paket_noktalari(uz)
    for i in (11, 27):
        q = np.vstack([P[i], P[i][:1]])
        c = q.mean(0)
        y.boru(c + (q - c) * 1.05, .0050, ip, n=7)
    for j in (3, 27):
        y.boru(P[2:38, j] + (P[2:38, j] - [0, 0, .095]) * [0, .06, .06], .0050, ip, n=7)
    return y.nesne("paket", 26)


def c_paket(sure):
    """Çalının dibinde gazeteye sarılı bir paket; köpek kokluyor, içinden altın bir ışık sızıyor."""
    oda_havasi("#9FBF9A", .50, "#C9D8B8", .02, .5)
    duzlem("toprak", (-4, 4), (-4, 4), 0, malzeme("cali_dibi", srgb("#4B7A33"), .95, leke=.45, leke_olcek=6, kabart=(40, 1.0)))
    c1 = cit(-2.4, 2.4, .34, 1.1, 1.7, 5, 620, .075)
    c1.location.z = .24
    y, r = Yapi(), np.random.default_rng(3)
    for i in range(16):                                         # çalı gövdeleri
        x = -2.2 + .29 * i + r.uniform(-.06, .06)
        y.boru(np.array([[x, .55, 0], [x + r.uniform(-.04, .04), .52, .16], [x + r.uniform(-.08, .08), .56, .36]]), r.uniform(.014, .026), malzeme("govde_cali", srgb("#5A3E26"), .9), n=8)
    y.nesne("govdeler", 50)
    from varlik import _yapraklar, m_yaprak
    y = Yapi()
    n = 160
    _yapraklar(y, r, np.stack([r.uniform(-1.4, 1.4, n), r.uniform(-1.3, .5, n), np.full(n, .010)], -1), .030, m_yaprak("dokulen", "#B9772A", "#D9A441"))
    y.nesne("dokulen", 0)
    pk = paket()

    def poz(t):
        k = .5 + .5 * math.sin(19 * t)
        v = gecis(t, 1.16, 1.34)
        return dict(egil=1.0 - .30 * v, kafa=(.02 * k, 0, -.01 + .02 * k + .05 * v), bas=(.10 * math.sin(5 * t), .46 + .08 * k - .24 * v, .10 * v), kuyruk=sallan(t, 16), kulak=.1 + .8 * v, goz_=.95 + .45 * v, bak=(0, -.5 + .2 * v), agiz=.45 * v, gul=.6, kas=1.0 * v,
                    faz=None if t > .50 else -9 * t)
    o = Hayvan(kopek, (-.9, -.30, 0), -.18, 1.0, poz)
    alan_isigi((-1.4, -2.8, 2.2), (0, 0, .2), 110, 1.1, "#FFF0D0")
    alan_isigi((1.8, -1.6, 1.4), (0, 0, .2), 40, .9, "#D8F0C0")
    li = lamba((.12, -.42, .20), 0, "#FFC040", .05)
    ha = hale(.46, "#FFC24A", .9, 1.5)
    pat = Patlama([kivilcim_mesh(.006), kivilcim_mesh(.0045, "#FFF3D0", 2)], 60, (.14, -.32, .16), (.5, 1.4), (0, -.4, 1), .9, 1.4, 1.6, sure=1.0)
    c = Kamera(35)

    def kare(t):
        g = 1 - (1 - min(1, t / .50)) ** 2
        o.kok.location.x = -1.62 + .84 * g
        o.ayarla(t)
        q = t - 1.18
        s_ = max(0, math.sin(19 * t)) * .010
        pk.location, pk.scale = (.10 + s_, -.36, 0), (1.14,) * 3
        pk.rotation_euler = (.05 * math.sin(19 * t) * (t > .5), 0, .28 + .02 * math.sin(19 * t))
        k = gecis(t, 1.12, 1.40)
        li.data.energy = 5 * k * (1 + .2 * math.sin(20 * t))
        ha.location, ha.scale = (.15, -.22, .13), (k + 1e-4,) * 3
        pat.ayarla(q)
        s = yumusat(t / sure)
        c.bak(np.array([.20 - .14 * s, -2.02 + .22 * s, .46 - .06 * s]) + el_titremesi(t, .008), (-.03, -.3, .235))
    return kare


# ---------------------------------------------------------------- içinden kupa çıkıyor
def isin_carki(r, n, renk, guc):
    k = ekle(bpy.data.objects.new("cark", None))
    m = m_huzme("isin" + renk, renk, guc, 1.2)
    for i in range(n):
        a = TAU * i / n
        p = np.array([math.cos(a), 0, math.sin(a)])
        o = huzme(tuple(p * .10), tuple(p * r), .02, .30 * r, m, (-p[2], 0, p[0]))
        o.parent = k
    return k


def c_kupa(sure):
    """Gazete parçalanıyor, kupa ışıklar içinde yükseliyor; köpeğin gözleri faltaşı."""
    oda_havasi("#3A4A8C", .42, "#10142A", .02, .4)
    duzlem("fon", (-6, 6), 2.6, (-3, 6), malzeme("kupa_fon", srgb("#1E2E6E"), .95, isima=.10))
    duzlem("yer", (-6, 6), (-5, 2.6), -.12, malzeme("kupa_yer", srgb("#2F6A35"), .95, leke=.4, leke_olcek=6, kabart=(40, 1.0)))
    ck = isin_carki(3.2, 14, "#FFD268", .85)
    ck.location = (.20, 1.9, .84)
    X, Z0, AN = .20, .34, .42
    y = Yapi()
    y.donel([(-.12, .30, .30), (.24, .25, .25), (.33, .26, .26)], m_tahta("kutuk_yan", "#7A5230", "#3E2814", puruz=.85), n=30)
    y.donel([(.33, .26, .26), (.335, .001, .001)], m_tahta("kutuk_ust", "#C99B62", "#8A5E34", puruz=.8), n=30)
    y.nesne("kutuk", 40).location = (X, 0, 0)
    ku = rimet(.80)
    pk = paket(.95)
    r = np.random.default_rng(6)
    ka = []
    for i in range(7):                                          # yırtılan gazete parçaları
        y = Yapi()
        a, b = np.meshgrid(np.linspace(-.5, .5, 6), np.linspace(-.5, .5, 6), indexing="ij")
        P = np.stack([a * r.uniform(.10, .20), .02 * np.sin(4 * a + i) + .015 * np.sin(6 * b + 2 * i), b * r.uniform(.10, .20)], -1) + r.normal(0, .004, (6, 6, 3))
        y.izgara(P, m_resim("gazete", .85), uv=(.35, .3))
        ka.append(y.mesh("parca", 60))
    kp = Patlama(ka, 34, (X + .04, .02, .80), (1.4, 3.2), (.55, .10, .75), .95, 2.6, 1.5, (.7, 1.3), 5, 1.3, False)
    pat = Patlama([kivilcim_mesh(.010), kivilcim_mesh(.007, "#FFF3D0", 2.4)], 120, (X, -.05, .80), (.8, 2.6), (0, -.2, .5), 1.1, .8, 1.5, sure=1.4)
    pr = Ucusan([kivilcim_mesh(.006, "#FFE9A8", 3)], 34, (X, -.20, .80), (.42, .10, .60), (.5, 1.4), .10, 5, .4)

    def poz(t):
        s = gecis(t, AN, AN + .14)
        return dict(otur=1.0, goz_=1.0 + .45 * s, kulak=.05 + .9 * s, agiz=.08 + .55 * s, dil=.0, kas=1.0 * s, gul=.6, bas=(.42, .10 - .26 * s, .08 * math.sin(5 * t)), kuyruk=sallan(t), bak=(.25, .2 * s))
    o = Hayvan(kopek, (-.36, -.16, -.12), ON + .10, 1.0, poz)
    alan_isigi((-1.8, -3.0, 2.2), (0, 0, .6), 130, 1.0, "#FFE9C8")
    alan_isigi((2.0, -.8, 1.4), (0, 0, .7), 60, .8, "#8EA8FF")
    sp = spot((X, -1.6, 2.8), (X, 0, .75), 0, 32, .7, "#FFF0C8", .08)
    li = lamba((X, -.45, .70), 0, "#FFC860", .15)
    ha = hale(1.0, "#FFC24A", .95, 1.5)
    ha.location = (X, .35, .80)
    c = Kamera(35)

    def kare(t):
        q = t - AN
        s = gecis(t, AN, AN + .30)
        o.ayarla(t)
        ck.rotation_euler.y = .55 * t
        ck.scale = (max(1e-3, s),) * 3
        tr = .02 * math.sin(60 * t) * min(1, t / AN)
        pk.rotation_euler = (0, -math.pi / 2, tr * 2)
        pk.location = (X + .10 + tr, 0, Z0 + .475)
        pk.scale = (1, 1.35, 1.35) if q < 0 else (1e-4,) * 3
        z = zipla(q, .45, 1.6)
        ku.scale = (.80 * max(1e-3, z),) * 3
        ku.location = (X, 0, Z0 + .10 * float(yumusat(q / .8)) + .012 * math.sin(4 * t))
        ku.rotation_euler.z = 2.6 * (1 - math.exp(-2.2 * max(0, q))) - 2.4
        kp.ayarla(q)
        pat.ayarla(q)
        pr.ayarla(t, s)
        sp.data.energy, li.data.energy = 170 * s, 9 * s
        ha.scale = (max(1e-3, s) * (1 + .03 * math.sin(8 * t)),) * 3
        w = yumusat(t / sure)
        v = .012 * math.exp(-6 * max(0, q)) * (q > 0)
        c.bak(np.array([.10 - .12 * w, -2.50 + .14 * w, .74]) + el_titremesi(t, .008) + [v * math.sin(80 * t), 0, v * math.sin(95 * t)], (0, 0, .64))
    return kare


# ---------------------------------------------------------------- şampiyonluk
def c_sampiyon(sure):
    """1966 yazı: kırmızı formalılar kupayı kaldırıyor."""
    oda_havasi("#9FC0EE", .75, "#D7E3F2", .010, .5)
    g = resimli("gok", 80, 50, malzeme("stat_gok", srgb("#8FBBEE"), 1, isima=.85))
    g.location = (0, 30, 20)
    cim()
    tribun(15.0, 34, 9.5, 1.3, .55)
    S = ("#C99A4A", "#3A2618", "#8A4B22")
    adam_ = []

    def orta(t):
        s = gecis(t, .22, .50)
        w = .02 * math.sin(16 * t)
        z = 1.84 + .12 * s
        return dict(eller=((.13 - .03 * s, .115 + w, z), (.13 - .03 * s, -.115 + w, z)), agiz=.65 + .25 * math.sin(11 * t) ** 2, goz=1.05, gul=1.0, bas=(.10 * math.sin(5 * t), -.10 * s), kas=.6)

    def yan(y_, f):
        def p(t):
            w = .06 * math.sin(13 * t + f)
            a, b = (.12, .30, 1.95 + w), (.20, -.34, 1.60 - w)
            return dict(eller=(a, b) if y_ > 0 else ((.20, .34, 1.60 - w), (.12, -.30, 1.95 + w)), agiz=.60 + .3 * math.sin(10 * t + f) ** 2, goz=1.0, gul=1.0, bas=(-.25 * y_ + .10 * math.sin(6 * t + f), -.05), kas=.5)
        return p
    for i, (x, y_, p) in enumerate(((0, -.10, orta), (-.46, .34, yan(1, 0)), (.46, .34, yan(-1, 1.7)))):
        adam_.append(Oyuncu((x, y_, 0), 0, .90, p, sac=S[i], **forma()))
    ku = rimet(.40)
    B = []
    for s in (-1, 1):                                           # İngiltere bayrakları
        fn = lambda u, v, t, s=s: np.stack([s * 1.05 * u, -.10 * np.sin(u * 8 - 8 * t + v) * (.25 + u), .70 * (v - .5) - .10 * u], -1)
        k = Kumas("ing", fn, 22, 12, m_resim("ingiltere", .7))
        k.o.location = (s * .86, 1.6, 2.36)
        B.append(k)
        y = Yapi()
        y.boru(np.array([[0, 0, 0], [0, 0, 1.4], [0, 0, 2.78]]), .018, malzeme("direk", srgb("#E9ECF2"), .3, metal=.6), n=9)
        y.nesne("direk", 40).location = (s * .85, 1.6, 0)
    l = bpy.data.lights.new("gunes", "SUN")
    l.energy, l.angle, l.color = 3.6, .05, srgb("#FFEBCB")[:3]
    from mathutils import Vector
    o = ekle(bpy.data.objects.new("gunes", l))
    o.rotation_euler = Vector((.50, .75, -.62)).to_track_quat("-Z", "Y").to_euler()
    alan_isigi((1.6, -2.8, 2.4), (0, 0, 1.6), 70, 1.0, "#CFE0FF")
    kf = Ucusan(konfeti_mesh(b=.030), 90, (0, .2, 2.0), (1.1, 1.0, 1.4), (.6, 1.3), .9, 6, 3.0, True, -1)
    pat = Patlama(konfeti_mesh(b=.026), 90, (0, -.3, 2.1), (1.4, 3.2), (0, -.2, 1), .9, 2.4, 1.5, (.7, 1.3), 4, 1.9, False)
    ha = hale(.52, "#FFD25A", .8, 1.5)
    c = Kamera(35)

    def kare(t):
        for i, a in enumerate(adam_):
            uc = a.ayarla(t, .05 * abs(math.sin(8.5 * t + i * .8)))
            if i == 0:
                m = (np.array(uc[0]) + np.array(uc[1])) / 2 * .90
                ku.location = (m[1] + 0, -.10 - m[0], m[2] + a.o.location.z + .02)
        ku.rotation_euler = (0, .06 * math.sin(7 * t), .5 * math.sin(3 * t))
        ha.location = (ku.location.x, .12, ku.location.z + .22)
        for b in B:
            b.ayarla(t)
        kf.ayarla(t)
        pat.ayarla(t - .42)
        s = yumusat(t / sure)
        c.bak(np.array([.18 - .26 * s, -2.62 + .20 * s, 1.60]) + el_titremesi(t, .012), (0, 0, 1.725))
    return kare


# ---------------------------------------------------------------- madalya
def kemik_mesh(b=.05):
    y, m = Yapi(), malzeme("kemik", srgb("#F2DDB0"), .55, leke=.12, leke_olcek=20)
    y.boru(np.array([[-b, 0, 0], [0, 0, 0], [b, 0, 0]]), b * .26, m, n=12)
    for s in (-1, 1):
        for t in (-1, 1):
            y.kure((b * .36, b * .30, b * .36), m, c=(s * b, 0, t * b * .27), nu=8, nv=12)
    return y.mesh("kemik", 60)


def madalya_tak(dus):
    """kopek(ek=): göğse inen kurdeleli gümüş madalya. dus: ne kadar yukarıda (0: yerinde)."""
    def ek(y, g, B, boyun):
        kr, mv, gu = kumas("#D7263D"), kumas("#2452B8"), malzeme("madalya", srgb("#EEF1F6"), .22, metal=.55, isima=.16)
        o = np.array([0, 0, dus])
        d = boyun + np.array([.150, 0, -.180])
        for s in (1, -1):
            yol = _ara([tuple(o + boyun + [-.060, .070 * s, .075]), tuple(o + boyun + [.045, .118 * s, .020]), tuple(o + boyun + [.120, .072 * s, -.075]), tuple(o + d + [0, .010 * s, .055])], 5)
            y.boru(yol, .024, mv, n=10, basik=.18)
            y.boru(np.array(yol) + [.004, 0, .001], .009, kr, n=8, basik=.55)
        M = tas(*(o + d + [.018, 0, -.012])) @ rot("Y", math.pi / 2 - .18) @ np.diag([1.45, 1.45, 1.45, 1.0])
        y.donel([(-.010, .050, .050), (-.012, .060, .060), (.006, .064, .064), (.012, .060, .060), (.010, .050, .050), (.004, .048, .048), (.004, .001, .001)], gu, n=34, M=M)
        a = np.linspace(0, TAU, 5, endpoint=False)
        y.kure((.012, .017, .020), gu, c=(0, 0, 0), nu=8, nv=12, M=M @ tas(-.008, 0, .008) @ rot("Y", math.pi / 2))     # kabartma pati
        for i in range(4):
            q = math.radians(-54 + 36 * i)
            y.kure((.007, .0075, .009), gu, c=(-.022 * math.cos(q) - .006, .024 * math.sin(q), .010), nu=6, nv=9, M=M)
        del a, g, B
    return ek


def c_madalya(sure):
    """Köpek kürsünün birinci basamağında: madalya boynuna iniyor, flaşlar patlıyor, kemik yağıyor."""
    oda_havasi("#6E86C8", .55, "#141A30", .02, .4)
    y, pr = Yapi(), malzeme("perde_mavi", srgb("#1F3F94"), .8, kumas=.6)
    a = np.linspace(-3.4, 3.4, 220)
    d = 1.5 + .10 * np.sin(a * 13) + .04 * np.sin(a * 29 + 1)
    y.izgara(np.stack([np.stack([a, d, 0 * a - .2], -1), np.stack([a, d, 0 * a + 4.2], -1)], 1), pr)
    y.nesne("perde", 60)
    duzlem("yer", (-4, 4), (-4, 1.6), 0, kumas("#A3122A"))
    y, ak, al = Yapi(), m_plastik("kursu", "#F7F4EC", .3), m_altin()
    for x, h in ((0, .46), (-.92, .28), (.92, .20)):
        y.kutu((x - .45, -.40, 0), (x + .45, .40, h), ak, .02)
        y.kutu((x - .455, -.405, h - .035), (x + .455, .405, h + .004), al, .01)
    y.nesne("kursu", 30)
    for m, x, h in (("1", 0, .20), ("2", -.92, .13), ("3", .92, .09)):
        yazi3(m, h * 1.15, m_plastik("kursu_no", "#C8202B", isima=.1), .02, .003).location = (x, -.412, h)
    AN = .46

    def poz(t):
        q = t - AN
        dus = .95 * max(0, 1 - max(0, t) / AN) ** 1.4 if q < 0 else .035 * abs(math.sin(14 * q)) * math.exp(-5 * q)
        s = gecis(t, AN, AN + .14)
        return dict(otur=1.0, ek=madalya_tak(dus), agiz=.30 + .45 * s * (.6 + .4 * abs(math.sin(12 * t))), dil=s, goz_=1.0 + .25 * s * (t < AN + .5), kulak=.1 + .7 * s, kuyruk=sallan(t, 19), gul=1.0, bas=(.08 * math.sin(3 * t), -.05 - .06 * s, .10 * math.sin(5 * t)), kas=.6)
    o = Hayvan(kopek, (0, .04, .465), ON + .16, 1.0, poz, tasma=None)
    alan_isigi((-1.8, -3.0, 2.6), (0, 0, .9), 130, 1.1, "#FFF0D8")
    alan_isigi((2.1, -.6, 2.0), (0, 0, .9), 60, .8, "#A8BEFF")
    spot((0, -1.4, 3.6), (0, 0, .8), 150, 34, .5, "#FFF6E0", .08)
    fl = [(lamba(p, 0, "#FFFFFF", .10), hale(.55, "#FFFFFF", 2.0, 1.6), t0) for p, t0 in (((-.95, -1.1, 1.05), .52), ((.98, -1.0, 1.30), .78), ((-.70, -1.2, .55), 1.08), ((.85, -1.1, .62), 1.34), ((-1.0, -.9, 1.45), 1.52))]
    for l, h, _ in fl:
        h.location = l.location
    ke = Ucusan([kemik_mesh()], 30, (0, .30, 1.5), (.95, .45, 1.5), (.7, 1.4), 1.35, 8, 2.4, False, -1)
    pat = Patlama([kivilcim_mesh(.009), kivilcim_mesh(.007, "#FFFFFF", 2.4)] + konfeti_mesh(b=.016), 80, (0, -.32, .95), (.9, 2.2), (0, -.3, .8), 1.0, 1.8, 1.5, sure=1.2)
    c = Kamera(35)

    def kare(t):
        o.ayarla(t)
        for l, h, t0 in fl:
            q = t - t0
            f = math.exp(-14 * q) if q >= 0 else 0
            l.data.energy, h.scale = 90 * f, (max(1e-4, f),) * 3
        ke.ayarla(t, float(yumusat((t - .50) / .25)))
        pat.ayarla(t - AN)
        s = yumusat(t / sure)
        c.bak(np.array([.16 - .22 * s, -2.55 + .20 * s, .98]) + el_titremesi(t, .010), (0, 0, .80))
    return kare


# ---------------------------------------------------------------- 1983: yeniden çalındı
def c_yeniden(sure):
    """Rio'da gece: vitrinin önü cam ama arkası tahta; hırsız arkadan kırıp kupayı çekiyor."""
    oda_havasi("#3C4A86", .42, "#0E1222", .02, .5)
    dv = malzeme("rio_duvar", srgb("#2F6F6A"), .9, leke=.15, leke_olcek=1.6)
    y, ah, koyu, al = Yapi(), m_tahta("vitrin_ahsap", "#8A5028", "#43210E", puruz=.35, yag=.3), malzeme("karanlik", srgb("#0B0C14"), .9), m_altin()
    G, Z0, Z1, D = .43, .84, 1.93, .42                          # açıklık: yarı en, alt, üst, derinlik
    Y0 = .0
    for a, b in (((-4, 1.10, -.2), (-1.22, 1.16, 4)), ((-.62, 1.10, -.2), (-G, 1.16, 4)), ((G, 1.10, -.2), (4, 1.16, 4)), ((-1.22, 1.10, -.2), (-.62, 1.16, 1.05)), ((-1.22, 1.10, 1.95), (-.62, 1.16, 4)), ((-G, 1.10, -.2), (G, 1.16, Z0)), ((-G, 1.10, Z1), (G, 1.16, 4))):
        y.kutu(a, b, dv, .001)
    for s in (-1, 1):                                           # vitrin dolabı
        y.kutu((s * G - .06 * (s < 0), Y0, Z0 - .08), (s * G + .06 * (s > 0), Y0 + 1.14, Z1 + .08), ah, .01)
        y.kutu((s * (G + .03) - .045, Y0 - .03, Z0 - .10), (s * (G + .03) + .045, Y0 + .02, Z1 + .10), al, .012)
    y.kutu((-G - .06, Y0, Z1), (G + .06, Y0 + 1.14, Z1 + .10), ah, .01)
    y.kutu((-G - .06, Y0, Z0 - .10), (G + .06, Y0 + 1.14, Z0), ah, .01)
    y.kutu((-G - .075, Y0 - .03, Z1), (G + .075, Y0 + .02, Z1 + .10), al, .012)
    y.kutu((-G - .075, Y0 - .03, Z0 - .10), (G + .075, Y0 + .02, Z0), al, .012)
    y.kutu((-G - .10, Y0 - .02, 0), (G + .10, Y0 + 1.1, Z0 - .10), ah, .02)
    y.kutu((-.60, Y0 + 2.2, -.2), (.60, Y0 + 2.3, 3), koyu, .01)
    y.kutu((-.24, Y0 - .045, Z0 - .30), (.24, Y0 - .015, Z0 - .17), al, .01)
    y.nesne("dolap", 30)
    yazi3("RIO 1983", .062, malzeme("plaka_yazi", srgb("#3A2410"), .5), .006, .001).location = (0, Y0 - .049, Z0 - .235)
    duzlem("yer", (-4, 4), (-4, 1.2), 0, m_tahta("rio_yer", "#7A4826", "#3E2110", puruz=.25, yag=.3))
    m = resimli("rio", 3.2, 2.4, m_resim("rio", 1, isima=1.0))
    m.location = (-.86, 2.9, 1.55)
    y = Yapi()                                                  # pencere çerçevesi
    for a, b in (((-1.26, 1.06, 1.02), (-1.20, 1.12, 1.98)), ((-.64, 1.06, 1.02), (-.58, 1.12, 1.98)), ((-1.26, 1.06, 1.93), (-.58, 1.12, 1.99)), ((-1.28, 1.04, 1.00), (-.56, 1.12, 1.06)), ((-.94, 1.07, 1.02), (-.90, 1.11, 1.98))):
        y.kutu(a, b, malzeme("cerceve", srgb("#EFE9DA"), .5), .01)
    y.nesne("cerceve", 30)
    T1, T2 = 1.42, 2.42                                         # tahta kırılır, kupa çekilir
    P = []
    for i in range(5):                                          # arka tahtalar
        y = Yapi()
        w = 2 * G / 5
        y.kutu((-w / 2 + .003, -.012, 0), (w / 2 - .003, .012, Z1 - Z0), m_tahta("arka_tahta", "#A8733E", "#5E3A1C", puruz=.6), .004)
        o = y.nesne("arka", 30)
        o.location = (-G + w * (i + .5), Y0 + D, Z0)
        P.append(o)
    y = Yapi()
    y.kutu((-.16, -.13, 0), (.16, .13, .035), kumas("#1F3F94"), .012)
    y.nesne("ortu", 40).location = (0, Y0 + .20, Z0)
    ku = rimet(.62)
    lv = Yapi()                                                 # levye
    cl = malzeme("levye", srgb("#D93A2B"), .35, metal=.4)
    lv.boru(_ara([(-.60, 0, 0), (-.10, 0, 0), (-.03, .02, 0), (.02, -.04, 0)], 5), .014, cl, n=10)
    lv = lv.nesne("levye", 50)
    st = {}

    def poz(t):
        a, b = gecis(t, 1.62, 1.92), gecis(t, T2, T2 + .16)
        e = np.array([.20, .16, 1.16]) * (1 - a) + np.array([.50, .085, 1.12]) * a
        e = e * (1 - b) + np.array([.24, .085, 1.17]) * b
        st["a"], st["b"] = a, b
        return dict(eller=(tuple(e), tuple(e * [1, -1, 1])), goz=.85 + .25 * b, gul=1.0, agiz=.10 + .45 * b, bak=(.6 * math.sin(6 * t) * (1 - a), -.4 * a * (1 - b)), kas=.4 + .4 * b, bas=(.22 * math.sin(6 * t) * (1 - a), .12 * a * (1 - b)), egim=.10 * a * (1 - b))
    KO = .92
    YH = Y0 + D + .30
    h = Kisi((0, YH, 0), ON, KO, poz, giysi=m_cizgili("#F3EFE4", "#23252E", 13, 0), sac="#2A1C14", ek=hirsiz_takimi, etek=False)
    lamba((0, Y0 + .10, Z1 - .08), 13.0, "#FFD79A", .06)
    lamba((.22, Y0 - .55, 1.55), 7.0, "#FFE9C8", .20)
    alan_isigi((-1.6, -2.8, 2.6), (0, 0, 1.3), 62, 1.0, "#FFE3BC")
    alan_isigi((1.9, -1.4, 2.4), (0, 0, 1.3), 32, .9, "#7F9CFF")
    fh = lamba((.10, YH - .30, 1.75), 0, "#BFD0FF", .10)
    ta = []
    for i in range(3):
        y = Yapi()
        y.kutu((-.035 - .02 * i, -.006, -.008), (.035 + .02 * i, .006, .008), m_tahta("arka_tahta", "#A8733E", "#5E3A1C", puruz=.6), .002)
        ta.append(y.mesh("kiymik", 30))
    pat = Patlama(ta, 34, (0, Y0 + D - .06, 1.38), (.8, 2.2), (0, -1, .5), .8, 3.4, 1.4, (.6, 1.3), 5, 1.2, False)
    y = Yapi()
    y.izgara(np.array([[[-G, Y0 - .02, Z0], [-G, Y0 - .02, Z1]], [[G, Y0 - .02, Z0], [G, Y0 - .02, Z1]]]), m_huzme("cam_parilti2", "#DDEBFF", .022, .01))
    _yalniz_kamera(y.nesne("on_cam", 0))
    c = Kamera(35)

    def kare(t):
        h.ayarla(t)
        v = max(0, t - .72)
        sr = .010 * math.sin(75 * t) * (.72 < t < T1)
        for i, o in enumerate(P):
            q = t - T1 - .03 * abs(i - 2)
            w = 2 * G / 5
            if q < 0:
                o.location = (-G + w * (i + .5) + sr * (1 + .3 * i % 2), Y0 + D + (.03 * min(1, v / .7) if i == 4 else 0), Z0)
                o.rotation_euler = (0, 0, 0)
            else:
                s = -1 if i < 2 else 1 if i > 2 else 0
                o.location = (-G + w * (i + .5) + s * 1.0 * q, Y0 + D + .10 * q, Z0 - 2.6 * q * q - (1.2 * q if i == 2 else .3 * q))
                o.rotation_euler = (.6 * q, s * 2.2 * q, 0)
                if q > .8:
                    o.scale = (1e-4,) * 3
        g = float(yumusat((t - .62) / .25)) * (t < T1 + .10)
        lv.location = (G + .10 - .11 * g, Y0 + D - .06, 1.42)
        lv.rotation_euler = (0, .25, .5 + .35 * math.sin(26 * t) * g * (t > .85))
        lv.rotation_euler.z += math.pi
        lv.scale = (1, 1, 1) if g > .02 else (1e-4,) * 3
        a, b = st["a"], st["b"]
        el = (np.array(h.uc[0]) + np.array(h.uc[1])) / 2 * KO
        tut = np.array([el[1], YH - el[0], el[2] - .34])
        yr = np.array([0, Y0 + .20, Z0 + .035])
        k = float(t > T2)
        ku.location = yr * (1 - k) + (tut if k else yr) * k
        ku.rotation_euler = (0, .015 * math.sin(75 * t) * (.72 < t < T1), .20 * math.sin(2 * t))
        fh.data.energy = 20 * gecis(t, T1, T1 + .2)
        pat.ayarla(t - T1)
        s = yumusat(t / sure)
        q = max(0, t - T1)
        r_ = .016 * math.exp(-7 * q) * (t > T1)
        c.bak(np.array([-.16 + .20 * s, -2.86 + .34 * s, 1.42]) + el_titremesi(t, .008) + [r_ * math.sin(83 * t), 0, r_ * math.sin(97 * t)], (-.10, 0, 1.36))
        del a, b
    return kare


# ---------------------------------------------------------------- hâlâ kayıp
def sapka(y, g, B, boyun):
    """Dedektif şapkası: kulakların arasına oturur."""
    e = m_resim("ekose", .9)
    M = B @ tas(-.012, 0, .070) @ rot("Y", -.10)
    y.donel([(.020, .108, .094), (.055, .104, .092), (.090, .082, .074), (.112, .046, .042), (.119, .002, .002)], e, n=40, M=M, uv=(1, 2))
    for s in (1, -1):                                           # ön ve arka siper
        a, q = np.linspace(-1.05, 1.05, 17), np.linspace(0, 1, 6)
        P = np.stack([np.stack([s * (.104 + .070 * r * np.cos(a) ** .5) * np.cos(a), (.092 + .030 * r) * np.sin(a), .024 - .022 * r ** 1.4 + 0 * a], -1) for r in q])
        y.izgara(P, e, M=M)
        y.izgara(P - [0, 0, .006], e, M=M)
    halka(y, .106, .094, .024, .0065, kumas("#5E3A1C"), n=40, m=7, M=M)
    for s in (1, -1):
        y.boru(_ara([(0, .004 * s, .118), (0, .030 * s, .132), (0, .052 * s, .120), (0, .030 * s, .112), (0, .004 * s, .118)], 5), .007, kumas("#5E3A1C"), n=7, M=M)
    y.kure(.012, kumas("#5E3A1C"), c=(0, 0, .120), nu=8, nv=12, M=M)
    del g, boyun


def c_kayip(sure):
    """Dedektif Pickles, kayıp ilanının önünde büyüteçle bakıyor: kupa hâlâ yok."""
    oda_havasi("#4A5C98", .45, "#1A2036", .04, .5)
    tugla_duvar((-4, 4), 1.1, (-.2, 5), (3.2, 2.0))
    duzlem("yer", (-4, 4), (-4, 1.1), 0, malzeme("islak_tas", srgb("#3A3F4A"), .25, leke=.3, leke_olcek=3, kat=.4, kabart=(9, .5)))
    il = resimli("ilan", .80, 1.10, m_resim("ilan", .9, isima=.10), .006)
    il.location, il.rotation_euler = (-.30, 1.06, 1.20), (0, -.05, 0)
    y = Yapi()
    for x, z in ((-.36, .51), (.36, .51), (-.36, -.51), (.36, -.51)):
        y.kure((.014, .010, .014), malzeme("raptiye", srgb("#D7263D"), .3, kat=.8), c=(x, -.004, z), nu=8, nv=12)
    y.nesne("raptiye", 60).parent = il

    def poz(t):
        s = gecis(t, .52, .74)                                  # ilandan kameraya döner
        k = gecis(t, 1.10, 1.24)
        return dict(otur=1.0, ek=sapka, pati=(.300, -.095, .560 + .012 * math.sin(6 * t)), bas=(-.95 * (1 - s) - .08 * s, -.18 * (1 - s) + .02, .20 * k), goz_=1.0 + .25 * s, kulak=.1 + .3 * s, kuyruk=.5 * sallan(t, 9), agiz=.06, gul=-.4 * s, kas=.3 + .9 * s, bak=(.10 * math.sin(4 * t), 0))
    DON = ON - .16
    o = Hayvan(kopek, (.13, -.62, 0), DON, 1.0, poz)
    by = buyutec()
    by.scale = (2.3,) * 3
    y = Yapi()
    goz(y, np.eye(4), (0, 0, 0), .080, 1.0, (0, 0), "#8A5522", None, bebek=.46)
    gz = y.nesne("buyuk_goz", 60)
    alan_isigi((-1.5, -3.0, 2.2), (.1, -.6, .7), 125, 1.0, "#FFE9C8")
    alan_isigi((1.7, -1.0, 1.8), (.1, -.6, .6), 75, .8, "#9DB4FF")
    spot((-.24, -1.0, 2.9), (-.24, 1.06, 1.18), 90, 30, .6, "#FFE9BF", .06)
    so = [yazi3("?", b, m_plastik("soru_s", "#FFC93C", isima=.3), b * .22, b * .03, kenar=m_plastik("soru_b", "#FFFFFF", isima=.4)) for b in (.20, .29, .20)]
    c = Kamera(35)

    def kare(t):
        o.ayarla(t)
        s = gecis(t, .52, .74)
        C, S = math.cos(DON), math.sin(DON)
        D = lambda q: np.array([.13 + C * q[0] - S * q[1], -.62 + S * q[0] + C * q[1], q[2]])
        w = D((.475, -.075, .745 + .012 * math.sin(6 * t)))
        by.location = w
        by.rotation_euler = (math.pi / 2, -math.pi / 2 - .28, .0)
        gz.location = w + [0, .035, 0]
        gz.scale = (.45 * s + 1e-4, s + 1e-4, s + 1e-4)
        gz.rotation_euler.z = ON + .15 * math.sin(4 * t)
        for i, q in enumerate(so):
            k = zipla(t - 1.02 - .08 * i, .32)
            q.scale = (k,) * 3
            q.location, q.rotation_euler = (.10 + .165 * i, -.55, 1.18 + (.05 if i == 1 else 0) + .015 * math.sin(7 * t + i)), (0, -.25 + .25 * i + .08 * math.sin(9 * t + i), 0)
        q = yumusat(t / sure)
        c.bak(np.array([.10 - .10 * q, -2.86 + .22 * q, .80]) + el_titremesi(t, .008), (.0, 0, .66))
    return kare


CEKIM = {k[2:]: v for k, v in list(globals().items()) if k.startswith("c_")}

if __name__ == "__main__":
    main(CEKIM)
