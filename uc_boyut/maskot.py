"""Ayakta duran, tüylü çizgi film hayvanları: Ankara keçisi, Ankara kedisi, Angora tavşanı. Yüz ve kollar karakter.py'den; tüyler yüzeye dikilen gerçek teller."""
import math

import bpy
import numpy as np

from canli import Govde, m_deri_renkli
from karakter import Kollar, Yuz
from okyanus import kok
from ortak import m_plastik
from varlik import _ara, _dag, halka
from yapi import TAU, Yapi, ekle, malzeme, rot, srgb, tas


def tel_agi(C, r, mat, ad="tel", kenar=3):
    """Çok sayıda ince tel tek ağda. C: (tel, nokta, 3); r: (tel, nokta) yarıçap."""
    n, m, _ = C.shape
    D = np.gradient(C, axis=1)
    D /= np.linalg.norm(D, axis=-1, keepdims=True) + 1e-12
    a = np.where(np.abs(D[..., 2:3]) < .9, np.array([0, 0, 1.0]), np.array([1.0, 0, 0]))
    U = np.cross(D, a)
    U /= np.linalg.norm(U, axis=-1, keepdims=True) + 1e-12
    W = np.cross(D, U)
    f = TAU * np.arange(kenar) / kenar
    V = C[:, :, None] + r[:, :, None, None] * (np.cos(f)[None, None, :, None] * U[:, :, None] + np.sin(f)[None, None, :, None] * W[:, :, None])
    i, j, k = np.meshgrid(np.arange(n), np.arange(m - 1), np.arange(kenar), indexing="ij")
    ix = lambda j_, k_: i * m * kenar + j_ * kenar + k_ % kenar
    F = np.stack([ix(j, k), ix(j, k + 1), ix(j + 1, k + 1), ix(j + 1, k)], -1).reshape(-1, 4)
    me = bpy.data.meshes.new(ad)
    me.vertices.add(n * m * kenar)
    me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(F.size)
    me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", (np.arange(len(F)) * 4).astype(np.int32))
    me.materials.append(mat)
    me.update(calc_edges=True)
    me.shade_smooth()
    return me


def yuzey(V, F, n, maske=None, tohum=0):
    """Dörtgen ağın üstünden rastgele nokta ve normal."""
    r = np.random.default_rng(tohum)
    Q = V[F]
    N = np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])
    a = np.linalg.norm(N, axis=1)
    N /= a[:, None] + 1e-12
    w = a * (np.clip(maske(Q.mean(1)), 0, 1) if maske else 1)
    i = r.choice(len(F), n, p=w / w.sum())
    u, v = r.random((2, n, 1))
    P = (1 - u) * ((1 - v) * Q[i, 0] + v * Q[i, 3]) + u * ((1 - v) * Q[i, 1] + v * Q[i, 2])
    return P, N[i]


def tuyler(V, F, n, boy, kalin, mat, maske=None, dagil=.35, sark=.35, tarak=(0, 0, 0), kivir=0.0, tur=2.5, m=5, tohum=0, uc=.10, kenar=3, ad="tuy"):
    """Yüzeye dikilen teller. dagil: rastgelelik; sark: yerçekimiyle sarkma; tarak: tarama yönü; kivir: lüle yarıçapı (tur kadar dolanır)."""
    r = np.random.default_rng(tohum + 77)
    P, N = yuzey(V, F, n, maske, tohum)
    d = N + dagil * r.normal(size=(n, 3)) + np.asarray(tarak, float)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    L = boy * r.uniform(.65, 1.25, n)
    t = np.linspace(0, 1, m)
    C = P[:, None] - .02 * boy * N[:, None] + (d * L[:, None])[:, None] * t[None, :, None]
    C[..., 2] -= sark * L[:, None] * t[None] ** 2
    if kivir:
        a = np.cross(d, [0, 0, 1.0]) + 1e-9
        a /= np.linalg.norm(a, axis=1, keepdims=True)
        b = np.cross(d, a)
        f = TAU * tur * t[None] + r.uniform(0, TAU, (n, 1))
        g = (kivir * np.minimum(1, 4 * t))[None]
        C += (g * np.cos(f))[..., None] * a[:, None] + (g * np.sin(f))[..., None] * b[:, None]
    q = kalin * r.uniform(.8, 1.2, (n, 1)) * (uc + (1 - uc) * (1 - t[None] ** 2.2))
    return tel_agi(C, np.broadcast_to(q, (n, m)), mat, ad, kenar)


def m_kurkt(renk="#FFF7EA", isima=.20):
    return malzeme("kurkt" + renk, srgb(renk), .92, kumas=.45, isima=isima)


def _parca(ad, me, ebeveyn):
    o = ekle(bpy.data.objects.new(ad, me))
    o.parent = ebeveyn
    return o


def boynuz(s=1, renk="#B79A72"):
    """Geriye ve yana kıvrılan boğumlu boynuz; dibi orijinde."""
    a = np.linspace(0, 1, 34)
    P = np.stack([s * (.02 + .135 * a ** 1.25), .02 + .12 * np.sin(1.9 * a), .245 * np.sin(1.75 * a) ** .9], -1)
    r = .036 * (1 - a) ** .75 + .004 + .0035 * np.sin(a * 62) * (1 - a)
    y = Yapi()
    y.boru(P, r, malzeme("boynuz" + renk, srgb(renk), .5, leke=.18), n=16)
    return y.mesh("boynuz", 60)


class Maskot:
    """Ayak tabanı orijinde, -Y'ye bakan hayvan (boyu ≈ 1.1-1.3). tur: keci, kedi, tavsan. kazak: renk verilirse tüylü kazak giyer. sik: tüy sıklığı katı."""

    AYAR = {"keci": dict(renk="#F4E4CC", tuy="#FFF6E4", el="#5B4636", iris="#C98A2B", yanak="#FFB3A0", omuz=(.20, .52)),
            "kedi": dict(renk="#FFFFFF", tuy="#FFFDF8", el="#FFFFFF", iris=("#3FA9F5", "#F2A21B"), yanak="#FFB9C6", omuz=(.185, .50)),
            "tavsan": dict(renk="#FBEFEA", tuy="#FFFBF7", el="#FFF4EE", iris="#8A3B2A", yanak="#FFA9BC", omuz=(.24, .46))}

    def __init__(self, tur="keci", kazak=None, sik=1.0):
        a = self.AYAR[tur]
        self.tur, self.kok, self.ic = tur, kok(tur), kok(tur + "_ic")
        self.ic.parent = self.kok
        self.dr, self.tm, self.oz = m_deri_renkli("maskot_deri", .8, .4), m_kurkt(a["tuy"]), a["omuz"]
        self.bas = kok("bas")
        self.bas.parent = self.ic
        self.kulak, self.kuyruk = [], None
        getattr(self, "_" + tur)(a, sik, kazak)
        k = kazak or a["tuy"]
        self.kol = Kollar(self.ic, .040, k, a["el"], .82)
        self.kollar()
        self.bz = tuple(self.bas.location)

    # ---- yapım
    def _govde(self, elipsler, renk, kazak, sik, tuy, bz, r):
        g = Govde(.022)
        for c, q in elipsler:
            g.elips(c, q, renk, k=.07)
        V, F, _ = g.ag()
        if kazak:
            m = m_plastik("kazak" + kazak, kazak, .9, isima=.10)
            o = Govde(.022)
            for c, q in elipsler:
                o.elips(c, np.array(q) * [1.06, 1.06, .98], kazak, k=.07)
            _parca("kazak", o.mesh("kazak", m), self.ic)
            Vk, Fk, _ = o.ag()
            _parca("kazak_tuy", tuyler(Vk, Fk, int(5200 * sik), .040, .0036, m, dagil=.7, sark=.2, tohum=5, m=4), self.ic)
            y = Yapi()
            for z, k in ((bz - .02, .036), (.165, .034)):
                rr = r[0] * (.70 if z > .4 else .93)
                halka(y, rr, rr * r[1] / r[0], z, k, m, n=50, m=12)
            _parca("yaka", y.mesh("yaka", 60), self.ic)
        else:
            _parca("govde", g.mesh("govde", self.dr), self.ic)
            tuy(V, F)

    def _ayak(self, x, renk, r=.062, one=.05, tirnak=None):
        y = Yapi()
        for s in (1, -1):
            y.boru(np.array([[x * s, 0, .22], [x * s, 0, .13], [x * s, 0, .05]]), [r * 1.05, r, r * .95], self.dr if False else m_plastik("bacak" + renk, renk, .8), n=16)
            y.kure((r * 1.15, r * 1.45, r * .80), m_plastik("ayak" + (tirnak or renk), tirnak or renk, .6), c=(x * s, -one * .6, r * .72), nu=12, nv=20)
        return _parca("ayak", y.mesh("ayak", 60), self.ic)

    def _keci(self, a, sik, kazak):
        r = (.25, .21, .27)
        lule = lambda V, F: _parca("lule", tuyler(V, F, int(560 * sik), .175, .0155, self.tm, maske=lambda p: (p[:, 2] < .66) * 1.0, dagil=.12, sark=.85, kivir=.017, tur=2.6, m=26, kenar=6, tohum=2, uc=.35), self.ic)
        self._govde([((0, 0, .40), r), ((0, 0, .57), (.17, .16, .13))], a["renk"], kazak, sik, lule, .66, r)
        self._ayak(.115, a["renk"], .056, .05, "#5B4636")
        self.bas.location = (0, -.02, .70)
        g = Govde(.016)
        g.elips((0, 0, .13), (.175, .165, .175), a["renk"], k=.06)
        g.elips((0, -.150, .055), (.108, .120, .085), "#FBEBDD", k=.06)
        for s in (1, -1):
            g.elips((.030 * s, -.255, .082), (.012, .012, .009), "#D9908A", k=.012)
        V, F, _ = g.ag()
        _parca("bas_deri", g.mesh("bas", self.dr), self.bas)
        _parca("perem", tuyler(V, F, int(150 * sik), .092, .0130, self.tm, maske=lambda p: ((p[:, 2] > .235) & (p[:, 1] > -.115)) * 1.0, dagil=.25, sark=.75, tarak=(0, -.55, .1), kivir=.015, tur=2.0, m=20, kenar=6, tohum=4, uc=.35), self.bas)
        _parca("sakal", tuyler(V, F, int(34 * sik) + 8, .14, .0105, self.tm, maske=lambda p: ((p[:, 2] < -.010) & (p[:, 1] < -.10) & (np.abs(p[:, 0]) < .05)) * 1.0, dagil=.15, sark=.9, tarak=(0, -.1, -.5), kivir=.009, tur=1.8, m=16, kenar=6, tohum=6, uc=.25), self.bas)
        for s in (1, -1):
            b = _parca("boynuz", boynuz(s), self.bas)
            b.location = (.055 * s, -.01, .275)
            k = Govde(.012)
            k.elips((.085 * s, 0, -.03), (.105, .026, .055), a["renk"], rot("Y", .55 * s), k=.02)
            k.elips((.085 * s, -.016, -.03), (.080, .018, .036), "#F3B7A6", rot("Y", .55 * s), k=.01)
            q = _parca("kulak", k.mesh("kulak", self.dr), self.bas)
            q.location = (.155 * s, .01, .165)
            self.kulak.append((q, s))
        y = Yapi()
        y.kure((.040, .026, .024), malzeme("keci_burun", srgb("#D98C86"), .35, kat=.5), c=(0, -.262, .092), nu=10, nv=18)
        _parca("burun", y.mesh("burun", 60), self.bas)
        self.yuz = Yuz(self.bas, (0, -.158, .185), .056, a["renk"], .02, 1.22, a["iris"], "#8A6A48", a["yanak"], agiz_y=-2.75, agiz_x=1.62, agiz_b=.92)

    def _kedi(self, a, sik, kazak):
        r = (.195, .17, .25)
        tuy = lambda V, F: (_parca("tuy", tuyler(V, F, int(4200 * sik), .075, .0056, self.tm, dagil=.35, sark=.55, tarak=(0, 0, -.4), tohum=2, m=5, uc=.25), self.ic),
                            _parca("gerdan", tuyler(V, F, int(1100 * sik), .13, .0068, self.tm, uc=.25, maske=lambda p: ((p[:, 2] > .50) & (p[:, 1] < .05)) * 1.0, dagil=.25, sark=.8, tarak=(0, -.25, -.3), tohum=3, m=6), self.ic))
        self._govde([((0, 0, .36), r), ((0, 0, .54), (.135, .125, .11))], a["renk"], kazak, sik, tuy, .62, r)
        self._ayak(.095, a["renk"], .055)
        self.bas.location = (0, -.02, .66)
        g = Govde(.016)
        g.elips((0, 0, .14), (.215, .175, .180), a["renk"], k=.06)
        for s in (1, -1):
            g.elips((.040 * s, -.170, .075), (.055, .042, .040), a["renk"], k=.03)
        V, F, _ = g.ag()
        _parca("bas_deri", g.mesh("bas", self.dr), self.bas)
        _parca("yanak_tuy", tuyler(V, F, int(2000 * sik), .090, .0058, self.tm, uc=.25, maske=lambda p: np.clip((np.abs(p[:, 0]) - .12) / .05, 0, 1) * (p[:, 2] < .19) * (p[:, 1] > -.12), dagil=.25, sark=.35, tarak=(0, .1, -.55), tohum=4, m=5), self.bas)
        _parca("bas_tuy", tuyler(V, F, int(2400 * sik), .030, .0034, self.tm, maske=lambda p: (p[:, 1] > -.10) * 1.0 + .0, dagil=.4, sark=.3, tarak=(0, .6, 0), tohum=5, m=4), self.bas)
        for s in (1, -1):
            y = Yapi()
            t = np.linspace(0, 1, 9)
            for k, (rr, m, o) in enumerate(((1.0, self.dr if False else m_plastik("kedi_kulak", "#FFFFFF", .8), 0), (.66, m_plastik("kedi_kulak_ic", "#FFB1BE", .8, isima=.05), -.022))):
                P = []
                for u in t:
                    q = rr * .078 * (1 - u ** 1.5) + .003
                    c = np.linspace(0, TAU, 22, endpoint=False)
                    P.append(np.stack([.030 * s * u + q * np.cos(c), o + (.45 * q + .006) * np.sin(c) - .02 * u, .165 * rr * u + 0 * c], -1))
                y.izgara(np.stack(P), m, kv=True, kapak=True)
            q = _parca("kulak", y.mesh("kulak", 60), self.bas)
            q.location, q.rotation_euler = (.115 * s, -.02, .275), (0, .24 * s, 0)
            self.kulak.append((q, s))
        y, by = Yapi(), malzeme("biyik", srgb("#E9EEF5"), .4, isima=.25)
        y.kure((.026, .018, .017), malzeme("kedi_burun", srgb("#FF8FA3"), .3, kat=.6), c=(0, -.214, .104), nu=10, nv=18)
        for s in (1, -1):
            for i in range(3):
                a_ = (.20, .0, -.22)[i]
                y.boru(np.array([[.060 * s, -.205, .076 - .012 * i], [.150 * s, -.225, .078 + .35 * a_ * .1 - .012 * i], [.255 * s, -.195, .070 + .30 * a_ - .012 * i]]), [.0032, .0026, .0010], by, n=6)
        _parca("burun", y.mesh("burun", 60), self.bas)
        self.yuz = Yuz(self.bas, (0, -.160, .175), .062, a["renk"], .02, 1.28, a["iris"], "#B9A58F", a["yanak"], agiz_y=-1.95, agiz_x=.80, agiz_b=.80)
        # gür kuyruk
        self.kuyruk = kok("kuyruk")
        self.kuyruk.parent, self.kuyruk.location = self.ic, (.10, .12, .22)
        g, P = Govde(.018), _ara([(0, 0, 0), (.16, .04, .02), (.27, .04, .16), (.27, .03, .36), (.20, .02, .50)], 5)
        rk = _dag([.040, .055, .066, .060, .028], len(P))
        g.yol(P, rk, a["renk"], .02)
        V, F, _ = g.ag()
        _parca("kuyruk_deri", g.mesh("kuyruk", self.dr), self.kuyruk)
        _parca("kuyruk_tuy", tuyler(V, F, int(3300 * sik), .125, .0066, self.tm, dagil=.35, sark=.25, tarak=(.1, 0, .5), tohum=7, m=6, uc=.25), self.kuyruk)

    def _tavsan(self, a, sik, kazak):
        r = (.30, .28, .29)
        tuy = lambda V, F: _parca("tuy", tuyler(V, F, int(7000 * sik), .160, .0072, self.tm, dagil=.32, sark=.45, tohum=2, m=6, uc=.25), self.ic)
        self._govde([((0, 0, .36), r), ((0, 0, .52), (.22, .20, .15))], a["renk"], kazak, sik, tuy, .62, r)
        self._ayak(.135, a["renk"], .060, .22)
        self.bas.location = (0, -.05, .62)
        g = Govde(.016)
        g.elips((0, 0, .14), (.200, .180, .170), a["renk"], k=.06)
        for s in (1, -1):
            g.elips((.036 * s, -.172, .078), (.050, .040, .038), "#FFF8F4", k=.03)
        V, F, _ = g.ag()
        _parca("bas_deri", g.mesh("bas", self.dr), self.bas)
        on = lambda p: np.clip((p[:, 1] + .13 + .5 * np.clip(np.hypot(p[:, 0], p[:, 2] - .14) - .13, 0, 1)) / .05, 0, 1)
        _parca("bas_tuy", tuyler(V, F, int(4000 * sik), .130, .0068, self.tm, uc=.25, maske=on, dagil=.30, sark=.40, tarak=(0, .15, 0), tohum=4, m=6), self.bas)
        for s in (1, -1):
            g = Govde(.013)
            K = _ara([(0, 0, 0), (.028 * s, 0, .13), (.050 * s, -.01, .27), (.060 * s, -.02, .37)], 4)
            g.yol(K, _dag([.036, .054, .050, .022], len(K)), a["renk"], .02)
            V, F, _ = g.ag()
            P = V * [1, .45, 1]
            q = kok("kulak")
            q.parent, q.location, q.rotation_euler = self.bas, (.085 * s, 0, .27), (0, .10 * s, 0)
            o = _parca("kulak_d", g.mesh("kulak", self.dr), q)
            o.scale = (1, .45, 1)
            y = Yapi()
            y.boru(np.array(K[1:-2]) * [1, 1, 1] + [0, -.018, 0], np.array(_dag([.018, .034, .030, .010], len(K) - 3)), m_plastik("tavsan_ic", "#FFB4C2", .8, isima=.05), n=14, basik=.35) if False else [y.kure((.026, .008, .115), m_plastik("tavsan_ic", "#FFB4C2", .8, isima=.05), c=(.036 * s, -.024, .20), nu=12, nv=18, M=rot("Y", .08 * s))]
            _parca("kulak_ic", y.mesh("kulak_ic", 60), q)
            _parca("puskul", tuyler(P, F, int(700 * sik), .100, .0064, self.tm, uc=.25, maske=lambda p: np.clip((p[:, 2] - .24) / .06, 0, 1), dagil=.35, sark=.55, tohum=8, m=6), q)
            _parca("kulak_tuy", tuyler(P, F, int(900 * sik), .045, .0036, self.tm, maske=lambda p: (p[:, 1] > -.004) * 1.0, dagil=.4, sark=.3, tohum=9, m=4), q)
            self.kulak.append((q, s))
        y = Yapi()
        y.kure((.024, .017, .016), malzeme("kedi_burun", srgb("#FF8FA3"), .3, kat=.6), c=(0, -.212, .106), nu=10, nv=18)
        _parca("burun", y.mesh("burun", 60), self.bas)
        self.yuz = Yuz(self.bas, (0, -.158, .180), .062, a["renk"], .02, 1.26, a["iris"], "#C9A79B", a["yanak"], agiz_y=-2.0, agiz_x=.80, agiz_b=.78)

    # ---- hareket
    def kollar(self, sol=(-.30, -.06, .26), sag=(.30, -.06, .26), ds=(-.04, 0, 0), dg=(.04, 0, 0), ps="yumruk", pg="yumruk"):
        """Ellerin yeri (kökün eksenlerinde)."""
        x, z = self.oz
        self.kol.ayarla([((-x, -.03, z), sol, ds, ps), ((x, -.03, z), sag, dg, pg)])

    def ayarla(self, yer=(0, 0, 0), don=0.0, egim=0.0, ez=0.0, bas=(0, 0, 0), kulak=0.0, kuyruk=0.0, olcek=1.0):
        """ez: basılma (+) / uzama (-); bas: (yana dön, öne eğ, yana yatır); kulak: sallanma."""
        self.kok.location, self.kok.rotation_euler, self.kok.scale = yer, (0, egim, don), (olcek,) * 3
        self.ic.scale = (1 + .5 * ez, 1 + .5 * ez, 1 - ez)
        self.bas.rotation_euler = (bas[1], bas[2], bas[0])
        for q, s in self.kulak:
            q.rotation_euler.y = {"keci": 0, "kedi": .24 * s, "tavsan": .10 * s}[self.tur] + kulak * (s if self.tur == "keci" else 1)
        if self.kuyruk:
            self.kuyruk.rotation_euler = (0, .25 * kuyruk, .5 * kuyruk)
