"""Kutuplar: ayakta duran tombul kutup ayısı (göğsündeki fermuar açılınca siyah derisi çıkar), askıdaki kürk, saydam tüyler, saçılan ışık taneleri, kar, buz, güneş, termometre, termal kamera."""
import math

import bpy
import numpy as np

from canli import Govde, goz
from emoji import emoji_yuz
from ev import m_cizgili
from kutuphane import _yalniz_kamera, duzlem, m_isik
from okyanus import _ozel, kok
from ortak import m_plastik, m_resim, resimli, sekil3, yuvarlak
from varlik import _ara, _dag, halka
from yapi import TAU, Yapi, ekle, malzeme, rot, srgb, tas, _dugum, _mat

KURK, DERI = "#F7F3EA", "#22222A"


def isi(T):
    """Termal kamera rengi: 0 buz gibi, 1 sıcacık."""
    K = ((0, "0A0438"), (.18, "2B0B7A"), (.38, "7A1696"), (.55, "D1365A"), (.72, "F98A1D"), (.88, "FFD84A"), (1, "FFFDE0"))
    return "#" + "".join("%02X" % round(np.interp(T, [k for k, _ in K], [int(r[i:i + 2], 16) for _, r in K])) for i in (0, 2, 4))


def m_kurk_deri(parlak=False, termal=False):
    def kur(nt, b, tc):
        a = _dugum(nt, "ShaderNodeAttribute", attribute_name="renk")
        nt.links.new(a.outputs["Color"], b.inputs["Base Color"])
    if termal:
        return malzeme("ayi_termal", puruz=1.0, kur=kur)
    if parlak:
        return malzeme("ayi_deri", puruz=.50, kat=.12, kur=kur)
    return malzeme("ayi_kurk", puruz=.9, kumas=.45, kabart=(34, .55), kur=kur)


def dirsek(S, T, a=.26, b=.25, kutup=(0, 0, -1)):
    """İki parçalı kolun ara eklemi; hedef uzaksa ucu geri çeker."""
    S, T = np.asarray(S, float), np.asarray(T, float)
    v = T - S
    u = max(1e-6, np.linalg.norm(v))
    n = v / u
    if u > (a + b) * .995:
        u = (a + b) * .995
        T = S + n * u
    x = (a * a - b * b + u * u) / (2 * u)
    k = np.asarray(kutup, float)
    k = k - n * (k @ n)
    k /= np.linalg.norm(k) + 1e-9
    return S + n * x + k * math.sqrt(max(0, a * a - x * x)), T


def yuzeyde(g, P, d, L=.6, n=48):
    """İçerideki P noktalarından d yönünde gidince yüzeyin olduğu yer."""
    P, d = np.atleast_2d(np.asarray(P, float)), np.broadcast_to(np.asarray(d, float), np.atleast_2d(P).shape)
    s = np.linspace(0, L, n)
    Q = P[:, None] + d[:, None] * s[None, :, None]
    D = g.alan(Q[..., 0], Q[..., 1], Q[..., 2])
    out = []
    for i in range(len(P)):
        k = np.argmax(D[i] > 0) if (D[i] > 0).any() else n - 1
        if k == 0:
            out.append(P[i])
            continue
        q = D[i, k - 1] / (D[i, k - 1] - D[i, k] - 1e-12)
        out.append(P[i] + d[i] * (s[k - 1] + q * (s[k] - s[k - 1])))
    return np.array(out)


def ayi(eller=((.24, .36, .62), (.24, -.36, .62)), kafa=(0, 0, 0), agiz=0.0, goz_=1.0, bak=(0, 0), kas=0.0, gul=.4, acik=None, otur=0.0, egim=0.0, ayak=((0, 0), (0, 0)), kurk=KURK, ten=DERI,
        adim=.0145, gozluk=False, bos=False, termal=False, parlak=False, sis=0.0, ek=None, kutup=((0, .5, -1), (0, -.5, -1))):
    """Ayakta duran ayı, boyu 1.42 m, +X'e bakar, tabanı z=0. eller: patilerin yeri; kafa: (sağ-sol, aşağı, eğik); acik: göğüs fermuarı (None yok, 0 kapalı, 1 açık); otur 0-1 (ayaklar öne);
    egim: öne/arkaya yatma; ayak: ayakların (ileri, yukarı) kayması; bos: içi boş kürk; termal: ısı görüntüsü (yalnız göz, burun, ağız sıcak); sis: göbek nefesi."""
    g, y = Govde(adim), Yapi()
    g.mat = m_kurk_deri(parlak, termal)
    o = float(otur)
    G = tas(0, 0, .34 - .19 * o) @ rot("Y", egim) @ tas(0, 0, -.34)
    P = lambda *q: (G @ np.array([*q, 1.0]))[:3]
    n = 1 + sis
    g.elips((.03, 0, .57), (.285 * n, .315 * n, .325), kurk, G, .06)
    g.elips((-.01, 0, .37), (.245, .285, .200), kurk, G, .06)
    g.elips((0, 0, .885), (.215, .250, .215), kurk, G, .07)
    g.elips((-.265, 0, .37), (.075, .058, .055), kurk, G, .03)
    B = G @ tas(.05, 0, 1.225) @ rot("Z", kafa[0]) @ rot("Y", kafa[1]) @ rot("X", kafa[2])
    Q = lambda *q: (B @ np.array([*q, 1.0]))[:3]
    g.kapsul(P(0, 0, .98), Q(-.02, 0, -.06), .165, .150, kurk, .06)
    g.elips((0, 0, 0), (.195, .202, .185), kurk, B, .04)
    g.kapsul(Q(.10, 0, -.045), Q(.262, 0, -.062), .108, .076, kurk, .045)
    for s in (1, -1):
        g.elips((.06, .105 * s, -.075), (.095, .085, .080), kurk, B, .045)
        g.elips((-.035, .150 * s, .150), (.036, .058, .058), kurk, B, .025)
    J = B @ tas(.06, 0, -.10) @ rot("Y", .04 + .55 * agiz) @ tas(-.06, 0, .10)
    PJ = lambda *q: (J @ np.array([*q, 1.0]))[:3]
    g.kapsul(PJ(.075, 0, -.108), PJ(.222, 0, -.122), .062, .046, kurk, .012 if agiz > .12 else .024)
    pen = malzeme("ayi_pence_t", srgb(isi(.10)), 1) if termal else malzeme("ayi_pence", srgb("#2A2624"), .3, kat=.5)
    uclar = []
    for i, s in enumerate((1, -1)):                              # kollar
        S = np.array(P(.015, .205 * s, .925))
        E, T = dirsek(S, eller[i], kutup=kutup[i])
        g.yol(np.array([S, E, T]), (.100, .086, .078), kurk, .045)
        d = (T - E) / (np.linalg.norm(T - E) + 1e-9)
        W = np.eye(4)
        yan = np.cross(d, [0, 0, 1.0]) if abs(d[2]) < .9 else np.cross(d, [1.0, 0, 0])
        yan /= np.linalg.norm(yan)
        W[:3, 0], W[:3, 1], W[:3, 2], W[:3, 3] = d, yan, np.cross(d, yan), T
        g.elips((.022, 0, 0), (.092, .090, .074), kurk, W, .03)
        for k in (-1.5, -.5, .5, 1.5):
            y.boru(np.array([[.085, .034 * k, .012], [.112, .036 * k, .004], [.128, .036 * k, -.016]]), [.0125, .0095, .002], pen, n=8, M=W)
        uclar.append(W)
    for i, s in enumerate((1, -1)):                              # bacaklar
        dx, dz = ayak[i]
        H = np.array(P(0, .145 * s, .33))
        F = np.array([.070 + dx, .165 * s, .066 + dz]) * (1 - o) + np.array([.46 + dx, .235 * s, .125 + dz]) * o
        D = (H + F) / 2 + np.array([.05, .012 * s, 0]) * (1 - o) + np.array([0, .035 * s, .05]) * o
        g.yol(np.array([H, D, F]), (.150, .128, .104), kurk, .06)
        r = np.array([.150, .108, .072]) * (1 - o) + np.array([.080, .108, .140]) * o
        M = tas(*F) @ rot("X", -.12 * s * o)
        g.elips((.045 * (1 - o), 0, 0), r, kurk, M, .035)
        for k in (-1.5, -.5, .5, 1.5):
            a = np.array([.045 + .138, .042 * k, .000]) * (1 - o) + np.array([.030, .044 * k, .128]) * o
            y.boru(np.array([a, a + np.array([.022, 0, -.006]) * (1 - o) + np.array([.030, 0, .012]) * o, a + np.array([.036, 0, -.030]) * (1 - o) + np.array([.052, 0, .004]) * o]), [.0125, .0095, .002], pen, n=8, M=M)
        if o > .5:                                               # taban yastıkları
            pd = malzeme("ayi_yastik", srgb("#3A3338"), .6)
            y.kure((.020, .058, .050), pd, c=(.070, 0, -.030), nu=9, nv=18, M=M)
            for k in (-1.5, -.5, .5, 1.5):
                y.kure((.018, .020, .022), pd, c=(.066, .040 * k, .058 - .010 * abs(k)), nu=8, nv=12, M=M)
    # yüz
    for s in () if termal else (1, -1):
        g.boya(B, lambda q, s=s: np.clip(1.6 - np.linalg.norm((q - [.0, .150 * s, .152]) / [.05, .034, .034], axis=1), 0, 1) * (q[:, 0] > -.03) / .6, "#8E8893" if kurk != DERI else "#4A4552")
    kr = malzeme("ayi_burun", srgb("#141216"), .16, kat=1.0)
    if bos:                                                      # boş kürk: göz yerinde delik
        for s in (1, -1):
            y.kure((.012, .030, .034), malzeme("delik", srgb("#2A2730"), .9), c=(.170, .078 * s, .046), nu=8, nv=16, M=B)
    elif termal:
        for s in (1, -1):
            y.kure((.020, .036, max(.002, .038 * goz_)), m_isik("termal_goz", isi(.90), 1.0), c=(.165, .080 * s, .050), nu=10, nv=18, M=B)
        y.kure((.036, .050, .034), m_isik("termal_burun", isi(.66), 1.0), c=(.322, 0, -.026), nu=12, nv=22, M=B)
        if agiz > .04:
            y.kure((.112, .052, .012 + .044 * agiz), m_isik("termal_agiz", isi(.80), 1.0), c=(.150, 0, -.112 - .030 * agiz), nu=12, nv=22, M=B)
    else:
        kp = malzeme("ayi_kapak" + kurk, srgb("#E4DDCF" if kurk != DERI else "#34343F"), .8)
        for s in (1, -1):
            goz(y, B, (.139, .080 * s, .050), .047, goz_, bak, "#4A2E1C", kp, gul * .5, .10 * s, bebek=.50)
            q = np.array([(.176, .042 * s, .108 + .020 * kas - .014 * max(0, -kas)), (.166, .082 * s, .118 + .030 * kas), (.132, .118 * s, .104 + .018 * kas)])
            y.boru(_ara([tuple(k) for k in q], 4), _dag([.006, .0115, .005], 9), malzeme("ayi_kas" + kurk, srgb("#BDB4A4" if kurk != DERI else "#5A5866"), .8), n=8, M=B)
    if not (bos or termal):
        y.kure((.036, .050, .034), kr, c=(.322, 0, -.026), nu=12, nv=22, M=B)
        a = np.linspace(-1, 1, 21)                              # dudak çizgisi: burnun altından yanaklara
        bas = np.stack([.300 - .115 * np.abs(a) ** 1.5, 0 * a, -.066 + .015 * np.abs(a)], -1)
        fi = (.5 * math.pi - np.abs(a) * (1.10 + .32 * gul))
        yon = np.stack([.10 + 0 * a, np.sign(a) * np.cos(fi), -np.sin(fi)], -1)
        L = yuzeyde(g, bas @ B[:3, :3].T + B[:3, 3], yon @ B[:3, :3].T, .25)
        if agiz < .12:
            y.boru(L, .0052, kr, n=7)
        y.boru(yuzeyde(g, np.array([[.27, 0, z] for z in np.linspace(-.040, -.075, 4)]) @ B[:3, :3].T + B[:3, 3], B[:3, 0], .2), .0045, kr, n=6)
        if agiz > .04:
            y.kure((.112, .052, .012 + .044 * agiz), malzeme("ayi_agiz", srgb("#5A141C"), .5), c=(.150, 0, -.112 - .030 * agiz), nu=12, nv=22, M=B)
            y.kure((.080, .036, .014), malzeme("ayi_dil", srgb("#F0707C"), .4), c=(.150, 0, -.094), nu=9, nv=18, M=J)
    if gozluk:
        cm, tl = malzeme("gunes_gozlugu", srgb("#11131A"), .06, kat=1.0), m_plastik("gozluk_sap", "#FF3D6E", .3, isima=.1)
        for s in (1, -1):
            c = np.array([.196, .080 * s, .050])
            y.kure((.016, .062, .046), cm, c=tuple(c), nu=12, nv=26, M=B @ tas(*c) @ rot("Z", .22 * s) @ tas(*-c))
            t = np.linspace(0, TAU, 33)
            y.boru(np.stack([.200 - .22 * np.abs(np.cos(t) * .062) * (np.cos(t) * s > 0), .080 * s + .066 * np.cos(t), .050 + .050 * np.sin(t)], -1), .0085, tl, n=8, M=B)
            y.boru(_ara([(.188, .146 * s, .056), (.10, .198 * s, .062), (-.04, .196 * s, .060)], 5), .0075, tl, n=8, M=B)
        y.boru(np.array([[.204, .020, .056], [.210, 0, .062], [.204, -.020, .056]]), .008, tl, n=8, M=B)
    if acik is not None:
        fermuar(g, y, G, float(acik), ten)
    if ek:
        ek(y, g, B, G)
    return g, y, B, G, uclar


def fermuar(g, y, G, q, ten, zt=.985, zb=.33):
    """Göğüsten göbeğe inen fermuar: q kadar açılır, açılan yerde ten görünür."""
    zf = zt - q * (zt - zb)
    W = lambda z: (.012 + .150 * q) * np.clip((z - zf) / max(1e-6, zt - zf), 0, 1) ** .70
    if q > .01:
        g.boya(G, lambda p: np.clip((W(p[:, 2]) - np.abs(p[:, 1])) / .006, 0, 1) * (p[:, 0] > .02) * (p[:, 2] > zf) * (p[:, 2] < zt + .035), ten)
    al, kn = malzeme("fermuar_altin", srgb("#E3AE45"), .25, metal=.75, isima=.05), malzeme("kurk_kenar", srgb("#FFFFFF"), .9, kumas=.4)
    R, t0 = G[:3, :3], G[:3, 3]
    yz = lambda Y, Z: yuzeyde(g, np.stack([0 * Y, Y, Z], -1) @ R.T + t0, R[:, 0], .55)
    if q > .01:
        z = np.linspace(zf, zt + .01, 26)
        for s in (1, -1):
            K = yz(W(z) * s, z)
            y.boru(K, _dag([.008, .017, .018, .016], 26), kn, n=10)
            D = yz(np.maximum(0, W(z) - .017) * s, z)
            for i in range(1, 26):
                y.kure((.007, .010, .0062), al, c=tuple(D[i] + R[:, 0] * .004), nu=5, nv=8)
    k = max(2, int((zf - zb) / .026))
    if zf - zb > .03:
        z = np.linspace(zb, zf - .012, k)
        for i, p in enumerate(yz(.005 * (-1) ** np.arange(k), z)):
            y.kure((.006, .012, .0062), al, c=tuple(p + R[:, 0] * .002), nu=5, nv=8)
    p = yz(np.zeros(1), np.array([zf]))[0] + R[:, 0] * .010
    M = np.eye(4)
    M[:3, :3], M[:3, 3] = R, p
    y.kutu((-.010, -.020, -.026), (.014, .020, .018), al, .006, M=M)
    y.boru(np.array([[.016, 0, -.012], [.028, .010, -.034], [.030, .011, -.070], [.030, 0, -.082], [.030, -.011, -.070], [.028, -.010, -.034], [.016, 0, -.012]]), .0055, al, n=8, M=M)


def fermuar_yeri(q, zt=.985, zb=.33):
    """Fermuar kulpunun yaklaşık yeri (ayının kendi ekseninde)."""
    z = zt - q * (zt - zb)
    x = max(.03 + .285 * math.sqrt(max(0, 1 - ((z - .57) / .325) ** 2)), .215 * math.sqrt(max(0, 1 - ((z - .885) / .215) ** 2)))
    return np.array([x + .10, 0, z - .07])


def askida_kurk():
    """Askıya asılmış boş ayı kürkü; -Y'ye bakar, askının çengeli z=1.62'de."""
    g, y, B, G, _ = ayi(((.03, .30, .42), (.03, -.30, .42)), (0, .30, .10), acik=1.0, bos=True, ten="#6E6874", kurk="#F2EDE2", adim=.016, kutup=((0, 1, 0), (0, -1, 0)))
    k = kok("kurk")
    for m, a in ((g.mesh("kurk"), "kurk"), (y.mesh("kurk_sert", 50), "kurk_sert")):
        o = ekle(bpy.data.objects.new(a, m))
        o.parent, o.rotation_euler, o.scale = k, (0, 0, -math.pi / 2), (.46, 1, 1)
    y = Yapi()
    me = malzeme("aski_metal", srgb("#B9C2CC"), .22, metal=.9)
    y.boru(_ara([(0, .02, 1.38), (0, .02, 1.47), (.004, .02, 1.52), (.036, .02, 1.555), (.028, .02, 1.60), (-.010, .02, 1.612), (-.034, .02, 1.590)], 6), .011, me, n=10)
    y.nesne("aski", 60).parent = k
    return k


def askilik(en=1.5, h=1.61, y0=.02):
    y, me, th = Yapi(), malzeme("aski_metal", srgb("#B9C2CC"), .22, metal=.9), m_plastik("aski_ayak", "#30343F", .4)
    y.boru(np.array([[-en / 2, y0, h], [0, y0, h], [en / 2, y0, h]]), .019, me, n=14)
    for s in (-1, 1):
        y.boru(np.array([[s * en / 2, y0, .03], [s * en / 2, y0, h / 2], [s * en / 2, y0, h + .03]]), .019, me, n=14)
        y.kure(.032, me, c=(s * en / 2, y0, h + .04), nu=9, nv=16)
        y.boru(np.array([[s * en / 2, y0 - .30, .03], [s * en / 2, y0, .045], [s * en / 2, y0 + .30, .03]]), .022, th, n=12)
    return y.nesne("askilik", 60)


# ---------------------------------------------------------------- tüy ve ışık
def m_tuy(guc=.95, taban=.10):
    """Renksiz, saydam tüy: ortası camsı, kenarları parlak."""
    def kur(nt, out):
        f = _dugum(nt, "ShaderNodeLayerWeight")
        f.inputs[0].default_value = .5
        em, tr, mx = (_dugum(nt, "ShaderNode" + k) for k in ("Emission", "BsdfTransparent", "MixShader"))
        em.inputs["Color"].default_value, em.inputs["Strength"].default_value = srgb("#FFFFFF"), guc
        nt.links.new(_mat(nt, "ADD", taban, _mat(nt, "POWER", f.outputs["Facing"], 2.6), clamp=True), mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return _ozel(f"tuy{guc}{taban}", kur)


def tuy(P, r=.03, mat=None, agiz=True, n=22):
    """Verilen yol boyunca içi boş saydam tüp."""
    y, P = Yapi(), np.asarray(P, float)
    m = mat or m_tuy()
    y.boru(P, r, m, n=n)
    y.boru(P, .42 * np.asarray(r), m_tuy(.55, .05), n=n)         # içteki boşluğun duvarı
    if agiz:
        d = P[-1] - P[-2]
        d /= np.linalg.norm(d)
        u = np.cross(d, [0, 1.0, 0]) if abs(d[1]) < .9 else np.cross(d, [1.0, 0, 0])
        u /= np.linalg.norm(u)
        v, a = np.cross(d, u), np.linspace(0, TAU, 33)[:, None]
        rr = float(np.atleast_1d(r)[-1])
        y.boru(P[-1] + rr * .96 * (np.cos(a) * u + np.sin(a) * v), rr * .09, m_isik("tuy_agiz", "#FFFFFF", 1.0), n=7)
    return _yalniz_kamera(y.nesne("tuy", 60))


class Fotonlar:
    """Kırık yollar boyunca kuyruklu koşan ışık taneleri. yollar: her biri (k, 3) nokta; t0: çıkış anları."""

    def __init__(self, yollar, t0, hiz=3.0, uz=.35, r=.012, mat=None):
        self.y, self.t0, self.hiz, self.uz, self.r, self.m = [np.asarray(q, float) for q in yollar], t0, hiz, uz, r, mat or m_isik("foton", "#FFE27A", 2.2)
        self.L = [np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))] for q in self.y]
        self.o = _yalniz_kamera(ekle(bpy.data.objects.new("fotonlar", bpy.data.meshes.new("f"))))

    def ayarla(self, t):
        y, say = Yapi(), 0
        for P, L, t0 in zip(self.y, self.L, self.t0):
            s = self.hiz * (t - t0)
            if s <= 0 or s - self.uz >= L[-1]:
                continue
            a = np.clip(s - self.uz * np.linspace(1, 0, 9), 0, L[-1])
            if a[-1] - a[0] < 1e-3:
                continue
            Q = np.stack([np.interp(a, L, P[:, i]) for i in range(3)], -1) + np.linspace(0, 1e-5, 9)[:, None]
            y.boru(Q, self.r * np.linspace(.15, 1, 9), self.m, n=7)
            if s < L[-1]:
                y.kure(self.r * 1.7, self.m, c=tuple(Q[-1]), nu=6, nv=9)
            say += 1
        if not say:
            y.kure(1e-4, self.m, c=(0, 50, 0), nu=3, nv=4)
        e, self.o.data = self.o.data, y.mesh("f", 60)
        bpy.data.meshes.remove(e)


def cimbiz(L=.9):
    """Cımbız: ucu orijinde, gövdesi +Z'ye uzanır."""
    y, me = Yapi(), malzeme("cimbiz", srgb("#D5DAE2"), .18, metal=.85)
    for s in (1, -1):
        y.boru(_ara([(0, 0, 0), (.030 * s, 0, .10 * L), (.082 * s, 0, .42 * L), (.052 * s, 0, .82 * L), (.014 * s, 0, L)], 5), _dag([.008, .016, .026, .026, .024], 21), me, n=12, basik=1.9)
    y.kutu((-.034, -.034, L - .02), (.034, .034, L + .10), me, .012)
    return y.nesne("cimbiz", 50)


# ---------------------------------------------------------------- kar, buz, güneş
def m_kar(renk="#EEF5FF"):
    return malzeme("kar" + renk, srgb(renk), .75, kumas=.2, kabart=(16, .35), leke=.06, leke_olcek=2.2)


def kar_zemin(en=16, on=-5, arka=16, tumsek=.10, tohum=3, renk="#EEF5FF", duz=1.1):
    """Dalgalı kar; orijinin çevresi (duz yarıçapı) düz kalır."""
    r = np.random.default_rng(tohum)
    X, Y = np.meshgrid(np.linspace(-en / 2, en / 2, 120), np.linspace(on, arka, 150), indexing="ij")
    Z = 0 * X
    for _ in range(26):
        a, f = r.uniform(0, TAU), r.uniform(.4, 2.6)
        Z += np.sin(f * (X * math.cos(a) + Y * math.sin(a)) + r.uniform(0, TAU)) / f ** .8
    Z = tumsek * Z / 3 * np.clip((np.hypot(X, Y * .8) - duz) / 2.2, 0, 1)
    y = Yapi()
    y.izgara(np.stack([X, Y, Z], -1), m_kar(renk))
    o = y.nesne("kar", 60)
    o.data.shade_smooth()
    return o


def m_buz(renk="#BFE6F8"):
    return malzeme("buz" + renk, srgb(renk), .16, kat=.8, leke=.12, leke_olcek=1.6)


def buz_dagi(yer, h=2.4, w=1.6, tohum=0, renk="#BFE6F8"):
    """Köşeli buz tepesi; ucu karlı."""
    r = np.random.default_rng(tohum)
    n = 9
    a = np.linspace(0, TAU, n, endpoint=False) + r.uniform(-.2, .2, n)
    q = r.uniform(.75, 1.2, n)
    K = []
    for z, k in ((-.2, 1.10), (.12, 1.0), (.40, .72), (.66, .42), (.86, .20)):
        K.append(np.stack([w * k * q * np.cos(a) * r.uniform(.88, 1.12, n), w * .8 * k * q * np.sin(a) * r.uniform(.88, 1.12, n), h * (z + .05 * r.uniform(-1, 1, n))], -1))
    K.append(np.repeat([[r.uniform(-.1, .1) * w, 0, h]], n, 0) + r.normal(0, .01, (n, 3)))
    y = Yapi()
    y.izgara(np.array(K[:4]), m_buz(renk), kv=True)
    y.izgara(np.array(K[3:]), m_kar("#FFFFFF"), kv=True)
    o = y.nesne("buz_dagi", 0)
    o.location = yer
    return o


def buz_adasi(r=1.5, h=.30, tohum=2):
    """Suda yüzen buz parçası: üstü kar, yanları buz; üst yüzü z=0."""
    g = np.random.default_rng(tohum)
    n = 26
    a = np.linspace(0, TAU, n, endpoint=False)
    q = r * (1 + .10 * np.sin(3 * a + 1) + g.uniform(-.05, .05, n))
    H = lambda k, z: np.stack([k * q * np.cos(a), k * q * np.sin(a), 0 * a + z], -1)
    y = Yapi()
    y.izgara(np.array([H(1e-3, .02), H(.5, .02), H(.93, .01), H(1.0, -.03)]), m_kar("#FFFFFF"), kv=True)
    y.izgara(np.array([H(1.0, -.03), H(1.03, -.10), H(.98, -.20), H(.90, -h)]), m_buz("#A9DDF5"), kv=True)
    return y.nesne("buz_adasi", 35)


def su_yuzu(z=-.16, renk="#1F86D0"):
    return duzlem("su", (-30, 30), (-8, 40), z, malzeme("su_ust" + renk, srgb(renk), .10, kat=1.0, kabart=(3.2, .5), isima=.06))


def kar_tanesi(r=.012):
    y = Yapi()
    y.kure(r, m_isik("kar_tanesi", "#FFFFFF", .95), nu=5, nv=8)
    return y.mesh("kar_tanesi", 0)


class Gunes:
    """Gülen güneş; ışınları döner. -Y'ye bakar."""

    def __init__(self, r=.36, yuz=True):
        self.kok, m = kok("gunes_yuz"), m_isik("gunes_isin", "#FFB81F", 1.05)
        if yuz:
            self.yuz = emoji_yuz("gulen", r, "#FFCB3A")
        else:
            y = Yapi()
            y.kure(r, m_isik("gunes_top", "#FFD34D", 1.0), nu=20, nv=34)
            self.yuz = y.nesne("gunes_top", 60)
        self.yuz.parent = self.kok
        y = Yapi()
        for i in range(12):
            a, u = TAU * i / 12, (1.62 if i % 2 == 0 else 1.42)
            d = np.array([math.cos(a), 0, math.sin(a)])
            y.boru(np.array([d * r * 1.12, d * r * (1.12 + u) / 2, d * r * u]), np.array([.17, .10, .008]) * r, m, n=10)
        self.isin = y.nesne("gunes_isin", 60)
        self.isin.parent = self.kok

    def ayarla(self, t):
        self.isin.rotation_euler.y = .7 * t
        k = 1 + .05 * math.sin(6 * t)
        self.isin.scale = (k, 1, k)


class Termometre:
    """Cam termometre; altı z=0, boyu h. ayarla(q): 0-1 doluluk."""

    def __init__(self, h=.80, renk="#FF2E3E"):
        self.kok, self.h = kok("termometre"), h
        y, r = Yapi(), .055 * h / .8
        y.kutu((-.115 * h / .8, r * .6, 0), (.115 * h / .8, r * 1.4, h), m_plastik("termo_tahta", "#FFFFFF", .5), .035)
        for i in range(11):
            z = (.26 + .60 * i / 10) * h
            y.kutu((.045 * h / .8, r * .5, z - .004), ((.095 if i % 5 == 0 else .075) * h / .8, r * .62, z + .004), m_plastik("termo_cizgi", "#22262F", .5), .001)
        m = m_isik("termo_sivi" + renk, renk, .55)
        y.kure(r, m, c=(0, r * .2, .15 * h), nu=14, nv=24)
        y.nesne("termo", 50).parent = self.kok
        y = Yapi()
        y.donel([(0, .021 * h / .8, .021 * h / .8), (1, .021 * h / .8, .021 * h / .8)], m, n=18, kapak=True)
        self.s = y.nesne("sivi", 50)
        self.s.parent, self.s.location = self.kok, (0, r * .2, .17 * h)
        y = Yapi()
        y.boru(np.array([[0, r * .2, .15 * h], [0, r * .2, .5 * h], [0, r * .2, .90 * h]]), .032 * h / .8, m_tuy(.9, .06), n=22)
        _yalniz_kamera(y.nesne("termo_cam", 60)).parent = self.kok

    def ayarla(self, q):
        self.s.scale = (1, 1, max(.01, .73 * q * self.h))


def sezlong():
    """Plaj şezlongu: +X'e doğru uzanır, sırtı -X'te; oturma yüksekliği .30."""
    y, th, ku = Yapi(), m_plastik("sezlong_tahta", "#C98A4B", .5), m_cizgili("#FF4F6D", "#FFFFFF", 5, 0, 0)
    for s in (1, -1):
        y.boru(np.array([[-.40, .36 * s, .26], [.2, .36 * s, .25], [.72, .36 * s, .24]]), .026, th, n=12)
        y.boru(np.array([[-.36, .36 * s, .25], [-.60, .36 * s, .62], [-.80, .36 * s, .98]]), .026, th, n=12)
        for x in (-.28, .60):
            y.boru(np.array([[x, .36 * s, .25], [x + .04, .36 * s, .12], [x + .06, .36 * s, 0]]), .024, th, n=12)
    P = np.array([[-.80, .98], [-.60, .62], [-.40, .275], [.10, .255], [.72, .245]])
    X = np.stack([np.interp(np.linspace(0, 4, 25), range(5), P[:, i]) for i in (0, 1)], -1)
    y.izgara(np.stack([np.stack([X[:, 0], 0 * X[:, 0] + s, X[:, 1] - .035 * (1 - (s / .35) ** 2)], -1) for s in np.linspace(-.35, .35, 9)]), ku)
    return y.nesne("sezlong", 50)


def bardak(renk="#FF6A2B", semsiye=True):
    """Buzlu içecek; tabanı z=0, boyu .26."""
    y = Yapi()
    y.donel([(.012, .058, .058), (.20, .080, .080)], m_isik("icecek" + renk, renk, .42), n=30, kapak=True)
    if semsiye:
        y.boru(np.array([[-.03, 0, .10], [-.055, 0, .24], [-.085, 0, .40]]), .005, m_plastik("semsiye_sap", "#F6E2B8", .6), n=6)
        for i in range(8):
            a = np.linspace(TAU * i / 8, TAU * (i + 1) / 8, 5)
            y.izgara(np.stack([np.stack([-.085 + q * np.cos(a), q * np.sin(a), .405 - .5 * q + .0 * a], -1) for q in (.002, .05, .10)]), m_plastik("semsiye%d" % (i % 2), ("#FF3D6E", "#FFFFFF")[i % 2], .6, isima=.1))
    for i, (x, q, z) in enumerate(((.02, .02, .205), (-.025, -.02, .215), (.01, -.04, .20))):
        y.kutu((x - .022, q - .022, z - .022), (x + .022, q + .022, z + .022), malzeme("buz_kup", srgb("#E8FAFF"), .1, kat=1.0, isima=.15), .006)
    o = y.nesne("bardak", 50)
    y = Yapi()
    y.donel([(0, .064, .064), (.012, .066, .066), (.26, .092, .092)], m_tuy(.9, .06), n=34)
    _yalniz_kamera(y.nesne("bardak_cam", 60)).parent = o
    return o


# ---------------------------------------------------------------- termal kamera
class Atlas:
    """C x R karelik resmi olan düz ekran (-Y'ye bakar); kare(i) ile oynar."""

    def __init__(self, ad, en, boy, C=6, R=4, isima=1.0):
        self.o = resimli("atlas", en, boy, m_resim(ad, .2, isima=isima))
        self.uv, self.C, self.R = self.o.data.uv_layers[0].uv, C, R
        u = np.zeros(len(self.uv) * 2, np.float32)
        self.uv.foreach_get("vector", u)
        self.u0 = u.reshape(-1, 2)

    def kare(self, i):
        i = int(i) % (self.C * self.R)
        c, r, p = i % self.C, i // self.C, .004
        u, v = self.u0[:, 0], self.u0[:, 1]
        self.uv.foreach_set("vector", np.stack([(c + p + (1 - 2 * p) * u) / self.C, 1 - (r + 1 - p - (1 - 2 * p) * v) / self.R], -1).astype(np.float32).ravel())
        self.o.data.update()


def termal_kamera(atlas, C=6, R=4):
    """Elde tutulan termal kamera; ekranı -Y'ye bakar, ortası orijinde, eni .62. (kök, Atlas)"""
    k = kok("termal_kamera")
    d = lambda e, b, r: yuvarlak([(-e / 2, -b / 2), (e / 2, -b / 2), (e / 2, b / 2), (-e / 2, b / 2)], r, 10)
    a = sekil3([d(.62, .74, .075)], m_plastik("termal_govde", "#FFB81F", .45), .10, .018)
    a.parent = k
    b = sekil3([d(.55, .67, .050)], m_plastik("termal_ic", "#20242E", .4), .02, .006)
    b.parent, b.location = k, (0, -.052, 0)
    s = Atlas(atlas, .48, .56, C, R, 1.0)
    s.o.parent, s.o.location = k, (0, -.066, .025)
    y = Yapi()
    for i, r in enumerate(("#FF3D4E", "#3EC6FF", "#4BD37B")):
        y.kure((.020, .010, .020), m_plastik("dugme" + r, r, .3, isima=.15), c=(-.09 + .09 * i, -.064, -.295), nu=8, nv=16)
    for q in (-1, 1):
        y.kutu((q * .345 - .035, -.045, -.24), (q * .345 + .035, .045, .24), m_plastik("termal_tutma", "#20242E", .7), .028)
    y.nesne("termal_ek", 50).parent = k
    return k, s


def eldivenli_el(s=1, renk="#E8452C"):
    """Kameranın yanını kavrayan eldiven (s=1 sağda); kökü elin ortasında."""
    y, m = Yapi(), malzeme("eldiven" + renk, srgb(renk), .8, kumas=.3)
    y.kure((.075, .085, .105), m, c=(.02 * s, .01, 0), nu=16, nv=28)
    y.kure((.042, .050, .070), m, c=(-.050 * s, -.075, .040), nu=12, nv=20, M=rot("Y", -.5 * s))
    for i in range(3):
        y.kure((.060, .032, .030), m, c=(-.020 * s, -.055, -.055 + .050 * i - .02), nu=10, nv=18)
    y.boru(np.array([[.05 * s, .02, -.08], [.10 * s, .0, -.20], [.20 * s, -.06, -.42], [.34 * s, -.14, -.80]]), [.078, .088, .105, .120], malzeme("mont_kol", srgb("#2456B8"), .8, kumas=.2), n=22)
    y.boru(np.array([[.058 * s, .016, -.095], [.082 * s, .008, -.155]]), .100, malzeme("eldiven_kenar", srgb("#FFFFFF"), .9, kumas=.4), n=22)
    return y.nesne("eldiven", 60)
