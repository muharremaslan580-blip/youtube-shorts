"""Yumuşak hatlı canlılar: kapsül ve elipsoitler tek deri gibi kaynaşır (işaretli uzaklık alanı + yüzey ağı), renkler deriye boyanır.
Burada köpek var; ayı, kedi gibi diğer hayvanlar da Govde ile aynı yolla kurulur. Hayvanlar +X'e bakar, ayak tabanı z=0."""
import math

import bpy
import numpy as np

from varlik import _ara, _dag, halka
from yapi import TAU, Yapi, ekle, malzeme, rot, srgb, tas, _dugum


def m_deri_renkli(ad="canli_deri", puruz=.78, sheen=.35, kat=0.0):
    """Rengi mesh'teki "renk" özniteliğinden alan yumuşak tüy/deri."""
    def kur(nt, b, tc):
        a = _dugum(nt, "ShaderNodeAttribute", attribute_name="renk")
        nt.links.new(a.outputs["Color"], b.inputs["Base Color"])
    return malzeme(ad, puruz=puruz, kumas=sheen, kat=kat, kur=kur)


class Govde:
    """Kaynaşan parçalar. k: komşularıyla ne kadar yumuşak birleştiği."""

    def __init__(self, adim=.010):
        self.adim, self.p, self.b, self.mat = adim, [], [], None

    def kapsul(self, a, b, ra, rb, renk, k=.030):
        self.p.append(("k", np.asarray(a, float), np.asarray(b, float), ra, rb, renk, k))

    def yol(self, P, r, renk, k=.030):
        r = np.broadcast_to(np.asarray(r, float), (len(P),))
        for i in range(len(P) - 1):
            self.kapsul(P[i], P[i + 1], r[i], r[i + 1], renk, k)

    def elips(self, c, r, renk, M=None, k=.030):
        """M verilirse c ve eksenler o dönüşümün içindedir."""
        c, r = np.asarray(c, float), np.broadcast_to(np.asarray(r, float), (3,)).astype(float)
        R = np.eye(3)
        if M is not None:
            o = np.linalg.norm(M[:3, 0])
            R, c, r = M[:3, :3] / o, M[:3, :3] @ c + M[:3, 3], r * o
        self.p.append(("e", c, r, R, None, renk, k))

    def boya(self, M, f, renk):
        """f(yerel noktalar) → 0-1: o kadar bu renge boyanır."""
        self.b.append((np.linalg.inv(M), f, np.array(srgb(renk)[:3])))

    # ---- alan
    @staticmethod
    def _d(p, X, Y, Z):
        if p[0] == "k":
            _, a, b, ra, rb, _, _ = p
            u = b - a
            uu = max(1e-12, u @ u)
            x, y, z = X - a[0], Y - a[1], Z - a[2]
            nk = x * u[0] + y * u[1] + z * u[2]
            t = np.clip(nk / uu, 0, 1)
            return np.sqrt(np.maximum(1e-12, x * x + y * y + z * z - 2 * t * nk + t * t * uu)) - (ra + (rb - ra) * t)
        _, c, r, R, _, _, _ = p
        x, y, z = X - c[0], Y - c[1], Z - c[2]
        q = [(x * R[0, i] + y * R[1, i] + z * R[2, i]) / r[i] for i in range(3)]
        k0 = np.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2)
        k1 = np.sqrt((q[0] / r[0]) ** 2 + (q[1] / r[1]) ** 2 + (q[2] / r[2]) ** 2)
        return k0 * (k0 - 1) / np.maximum(k1, 1e-9)

    def alan(self, X, Y, Z, tek=False):
        D, hep = None, []
        for p in self.p:
            d = self._d(p, X, Y, Z)
            if tek:
                hep.append(d)
            if D is None:
                D = d + 0 * (X + Y + Z)
            else:
                k = p[-1]
                h = np.maximum(k - np.abs(D - d), 0) / k
                D = np.minimum(D, d) - h * h * k * .25
        return (D, hep) if tek else D

    def _kutu(self):
        a, b = [], []
        for p in self.p:
            if p[0] == "k":
                r = max(p[3], p[4])
                a.append(np.minimum(p[1], p[2]) - r)
                b.append(np.maximum(p[1], p[2]) + r)
            else:
                e = np.abs(p[3]) @ p[2]
                a.append(p[1] - e)
                b.append(p[1] + e)
        return np.min(a, 0) - 3 * self.adim, np.max(b, 0) + 3 * self.adim

    def ag(self):
        """Yüzey ağı: işaret değiştiren her hücreye bir nokta, sonra noktalar tam yüzeye oturtulur."""
        h = self.adim
        a, b = self._kutu()
        n = np.ceil((b - a) / h).astype(int) + 1
        X = (a[0] + h * np.arange(n[0], dtype=np.float32))[:, None, None]
        Y = (a[1] + h * np.arange(n[1], dtype=np.float32))[None, :, None]
        Z = (a[2] + h * np.arange(n[2], dtype=np.float32))[None, None, :]
        D = self.alan(X, Y, Z).astype(np.float32)
        S = D < 0
        kose = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
        dil = lambda A, c: A[c[0]:n[0] - 1 + c[0], c[1]:n[1] - 1 + c[1], c[2]:n[2] - 1 + c[2]]
        s = sum(dil(S, c).astype(np.int8) for c in kose)
        m = (s > 0) & (s < 8)
        ix = np.full(m.shape, -1, np.int64)
        I = np.argwhere(m)
        ix[m] = np.arange(len(I))
        dd = {c: dil(D, c)[m] for c in kose}
        top, say = np.zeros((len(I), 3)), np.zeros(len(I))
        for c in kose:
            for ax in range(3):
                if c[ax]:
                    continue
                e = tuple(1 if q == ax else c[q] for q in range(3))
                u, v = dd[c], dd[e]
                w = (u < 0) != (v < 0)
                t = u[w] / (u[w] - v[w])
                P = np.tile(np.array(c, float), (w.sum(), 1))
                P[:, ax] += t
                top[w] += P
                say[w] += 1
        V = a + h * (I + top / say[:, None])
        F = []
        for ax in range(3):
            u, v = [q for q in range(3) if q != ax]
            s0 = [slice(None)] * 3
            s1 = [slice(None)] * 3
            s0[ax], s1[ax] = slice(0, n[ax] - 1), slice(1, n[ax])
            A, B = S[tuple(s0)], S[tuple(s1)]
            E = np.argwhere(A != B)
            E = E[(E[:, u] > 0) & (E[:, v] > 0) & (E[:, u] < n[u] - 1) & (E[:, v] < n[v] - 1)]
            q = []
            for du, dv in ((1, 1), (0, 1), (0, 0), (1, 0)):
                C = E.copy()
                C[:, u] -= du
                C[:, v] -= dv
                q.append(ix[C[:, 0], C[:, 1], C[:, 2]])
            q = np.stack(q, -1)
            ters = A[E[:, 0], E[:, 1], E[:, 2]] == (ax == 1)
            q[ters] = q[ters][:, ::-1]
            F.append(q)
        F = np.concatenate(F)
        for _ in range(2):                                     # noktaları yüzeye çek
            d0 = self.alan(V[:, 0], V[:, 1], V[:, 2])
            e = h * .5
            G = np.stack([self.alan(V[:, 0] + e * (i == 0), V[:, 1] + e * (i == 1), V[:, 2] + e * (i == 2)) - d0 for i in range(3)], -1) / e
            g2 = np.maximum((G ** 2).sum(-1), .25)
            V = V - np.clip(d0 / g2, -h * .6, h * .6)[:, None] * G
        D, hep = self.alan(V[:, 0], V[:, 1], V[:, 2], tek=True)
        W = np.exp(-np.clip(np.array(hep) - np.min(hep, 0), 0, 1) / (.45 * h))
        R = np.array([srgb(p[5])[:3] for p in self.p])
        C = (W.T @ R) / W.sum(0)[:, None]
        for Mi, f, r in self.b:
            w = np.clip(f(V @ Mi[:3, :3].T + Mi[:3, 3]), 0, 1)[:, None]
            C = C * (1 - w) + r * w
        return V, F, C

    def mesh(self, ad, mat=None):
        V, F, C = self.ag()
        me = bpy.data.meshes.new(ad)
        me.vertices.add(len(V))
        me.vertices.foreach_set("co", V.astype(np.float32).ravel())
        me.loops.add(F.size)
        me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
        me.polygons.add(len(F))
        me.polygons.foreach_set("loop_start", (np.arange(len(F)) * 4).astype(np.int32))
        me.materials.append(mat or self.mat or m_deri_renkli())
        me.attributes.new("renk", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.concatenate([C, np.ones((len(C), 1))], 1).astype(np.float32).ravel())
        me.update(calc_edges=True)
        me.shade_smooth()
        return me


# ---------------------------------------------------------------- göz
def _yama(M, c, r, a, b, yukari):
    """Küre parçası: a (0 ön, + yukarı/geri) ve b (yana) açıları; göz kapağı ve bebek için."""
    A, B = np.meshgrid(a, b, indexing="ij")
    P = np.stack([np.cos(B) * np.cos(A), np.sin(B), np.cos(B) * np.sin(A)], -1) * r + np.asarray(c)
    del yukari
    return P @ M[:3, :3].T + M[:3, 3]


def _pul(M, c, r, yon, ac, mat, y, n=18):
    """Küre üstünde yuvarlak pul (iris, bebek, ışık): yon'a bakan ac yarıçaplı daire."""
    d = np.asarray(yon, float) / np.linalg.norm(yon)
    u = np.cross([0, 0, 1.0], d)
    u /= np.linalg.norm(u)
    v = np.cross(d, u)
    t, f = np.linspace(1e-3, ac, 5)[:, None, None], np.linspace(0, TAU, n, endpoint=False)[None, :, None]
    P = np.asarray(c) + r * (np.cos(t) * d + np.sin(t) * (np.cos(f) * u + np.sin(f) * v))
    y.izgara(P, mat, kv=True, M=M, kapak=True)


def goz(y, M, c, r, acik=1.0, bak=(0, 0), iris="#7A4A1E", kapak=None, gul=0.0, yan=0.0, bebek=.42):
    """Çizgi film gözü. acik: 0 kapalı, 1 normal, 1.4 fal taşı; bak: (sağ-sol, yukarı-aşağı); gul: alt kapak kalkar; yan: gözün dışa dönüklüğü (rad)."""
    ak, kara, isik = malzeme("goz_ak2", srgb("#FDFCF7"), .10, kat=1.0), malzeme("goz_kara2", srgb("#0E0B09"), .08, kat=1.0), malzeme("goz_isik", srgb("#FFFFFF"), .3, isima=1.6)
    y.kure(r, ak, c=c, nu=14, nv=22, M=M)
    d = np.array([1.0, .85 * bak[0] + math.tan(yan), .85 * bak[1]])
    _pul(M, c, r * 1.010, d, .74, malzeme("iris" + iris, srgb(iris), .15, kat=1.0), y)
    _pul(M, c, r * 1.020, d, bebek + .10 * max(0, acik - 1), kara, y)
    _pul(M, c, r * 1.034, d + [0, .26, .34], .15, isik, y, 12)
    _pul(M, c, r * 1.034, d + [0, -.20, -.24], .07, isik, y, 10)
    if kapak is not None:
        b = np.linspace(-1.45, 1.45, 15)
        ust = np.interp(acik, [0, 1, 1.45], [-.42, .78, 1.25])
        alt = np.interp(acik, [0, 1, 1.45], [-.36, -.95, -1.2]) + .45 * gul
        y.izgara(_yama(M, c, r * 1.10, np.linspace(ust, 2.2, 9), b, 1), kapak)
        y.izgara(_yama(M, c, r * 1.10, np.linspace(-2.2, alt, 9), b, 0), kapak)
        for a in (ust, alt):
            y.boru(_yama(M, c, r * 1.10, np.array([a]), b, 0)[0], r * .055, kapak, n=6)


# ---------------------------------------------------------------- köpek
AK, KARA = "#F6EFE2", "#1E1B1C"


def kopek(faz=None, adimlik=.13, otur=0.0, bas=(0, 0, 0), kafa=(0, 0, 0), agiz=0.0, dil=0.0, kulak=0.0, kuyruk=0.0, goz_=1.0, bak=(0, 0), kas=0.0, gul=0.5, egil=0.0,
          tasma="#D7263D", pati=None, adim=.0105, ek=None):
    """Pickles: siyah beyaz çoban köpeği kırması. (gövde, sert parçalar, baş dönüşümü).
    faz: yürüyüş açısı; otur 0-1; bas: (yana, aşağı, eğik); kafa: başın yerine ek (x, y, z); kulak: -1 geri, 1 dik; kuyruk: sallanma; egil 0-1: önünü yere eğer (koklama, kazma); pati: kalkan ön ayağın ucu (x, y, z), y'nin işareti hangi ayak olduğunu söyler."""
    g, y = Govde(adim), Yapi()
    s, e = float(otur), float(egil)
    ka = lambda a, b: np.asarray(a, float) * (1 - s) + np.asarray(b, float) * s
    zip_ = .012 * abs(math.sin(faz)) if faz is not None else 0.0
    gog = ka((.155, 0, .37 - .11 * e + zip_), (.060, 0, .385))                 # göğüs, bel, kalça
    bel = ka((-.01, 0, .365 - .04 * e + zip_), (-.025, 0, .275))
    kal = ka((-.175, 0, .37 + .03 * e + zip_), (-.095, 0, .165))
    g.elips((0, 0, 0), ka((.150, .118, .140), (.118, .118, .160)), AK, tas(*gog), .05)
    g.kapsul(gog + [-.04, 0, 0], bel, .118, .108, AK, .05)
    g.kapsul(bel, kal, .108, .110, AK, .05)
    g.elips((0, 0, 0), ka((.120, .108, .115), (.125, .135, .130)), AK, tas(*kal), .05)
    H = ka((.350, 0, .640 - .30 * e + zip_ * .6), (.150, 0, .690)) + np.asarray(kafa, float) + [.05 * e, 0, 0]
    boyun = ka(gog + [.06, 0, .07], gog + [.015, 0, .08])
    g.kapsul(boyun, H + [-.045, 0, -.055], .092, .078, AK, .05)
    g.kapsul(gog + ka((.085, 0, .055), (.060, 0, .060)), gog + ka((.120, 0, -.060), (.088, 0, -.075)), .072, .034, AK, .06)      # göğüs kabarığı
    # bacaklar: çapraz ayaklar birlikte
    for i, (on, yy) in enumerate(((1, 1), (1, -1), (0, 1), (0, -1))):
        f = 0.0 if faz is None else faz + (0 if (on, yy) in ((1, 1), (0, -1)) else math.pi)
        dx, dz = (0, 0) if faz is None else (adimlik * math.cos(f), .055 * max(0, math.sin(f)))
        w = yy
        if on:
            P = [ka((.165, .070 * w, .30 - .09 * e), (.085, .070 * w, .335)), ka((.140 + .3 * dx, .078 * w, .185 - .05 * e + .4 * dz), (.112, .078 * w, .190)),
                 ka((.165 + dx, .080 * w, .062 + dz), (.120, .080 * w, .060)), ka((.190 + dx, .080 * w, .034 + dz), (.150, .080 * w, .034))]
            if pati is not None and pati[1] * w > 0:
                T = np.asarray(pati, float)
                P = [P[0], (P[0] + T) / 2 + [.02, .012 * w, -.050], T, T + [.022, 0, .006]]
            g.yol(P[:3], (.062, .043, .034), AK, .032)
            g.elips(P[3], (.054, .041, .032), AK, k=.022)
        else:
            P = [ka((-.170, .066 * w, .315), (-.075, .100 * w, .165)), ka((-.110 + .4 * dx, .086 * w, .205 + .5 * dz), (.055, .138 * w, .150)),
                 ka((-.215 + .8 * dx, .086 * w, .115 + dz), (-.035, .132 * w, .050)), ka((-.195 + dx, .086 * w, .052 + dz), (.030, .136 * w, .034)), ka((-.165 + dx, .086 * w, .032 + dz), (.075, .136 * w, .031))]
            g.yol(P[:4], (ka([.088], [.098])[0], ka([.054], [.062])[0], .034, .031), AK, .035)
            g.elips(P[4], (.052, .040, .030), AK, k=.022)
    # kuyruk: ucu beyaz, gür
    w = kuyruk
    K = [ka((-.27, 0, .41), (-.205, 0, .105)), ka((-.345, .05 * w, .485), (-.290, .06 * w, .070)), ka((-.385, .13 * w, .590), (-.365, .16 * w, .085)), ka((-.365, .21 * w, .690), (-.415, .27 * w, .140))]
    K = _ara([tuple(k + [0, 0, zip_ + .02 * e]) for k in K], 4)
    r = _dag([.034, .047, .054, .044, .012], len(K))
    for j in range(len(K) - 1):
        g.kapsul(K[j], K[j + 1], r[j], r[j + 1], KARA if j < len(K) * .62 else AK, .022)
    # baş
    B = tas(*H) @ rot("Z", bas[0]) @ rot("Y", bas[1]) @ rot("X", bas[2]) @ np.diag([1.12, 1.12, 1.12, 1.0])
    g.elips((0, 0, 0), (.122, .122, .116), KARA, B, .03)
    g.elips((.052, 0, -.010), (.085, .098, .078), KARA, B, .03)
    P_ = lambda *q: (B @ np.array([*q, 1.0]))[:3]
    g.kapsul(P_(.075, 0, -.030), P_(.195, 0, -.044), .070 * 1.12, .046 * 1.12, AK, .030)           # burun köprüsü
    for t in (1, -1):
        g.elips((.085, .046 * t, -.060), (.062, .044, .040), AK, B, .030)
        g.elips((.158, .024 * t, -.066), (.040, .028, .026), AK, B, .022)
        g.elips((-.020, .078 * t, -.055), (.060, .050, .062), AK, B, .035)                         # yanak tüyü
        E = B @ tas(-.012, .088 * t, .082) @ rot("X", -t * (1.05 - .55 * kulak)) @ rot("Y", -.22 + .35 * min(0, kulak)) @ rot("Z", .95 * t)
        g.elips((0, 0, .046), (.056, .018, .070), KARA, E, .020)
        U = E @ tas(.004, 0, .102) @ rot("X", -t * (1.10 - .9 * max(0, kulak)))                    # kıvrık uç
        g.elips((.004, 0, .026), (.040, .015, .046), KARA, U, .022)
    J = B @ tas(.045, 0, -.085) @ rot("Y", .06 + .62 * agiz) @ tas(-.045, 0, .085)                 # çene
    PJ = lambda *q: (J @ np.array([*q, 1.0]))[:3]
    g.kapsul(PJ(.050, 0, -.088), PJ(.158, 0, -.096), .036 * 1.12, .026 * 1.12, AK, .010 if agiz > .12 else .016)
    # boya: alında beyaz çizgi, sırtta siyah eyer
    yum = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)
    g.boya(B, lambda q: yum(.020 + .20 * np.clip(q[:, 0] - .02, 0, 1) - np.abs(q[:, 1]), -.003, .004) * yum(q[:, 0], -.03, -.01) * yum(q[:, 2], -.06, -.05), AK)
    T = tas(*bel)
    ey = lambda q: yum(q[:, 2] + .016 * np.sin(q[:, 0] * 38) + .010 * np.sin(q[:, 0] * 71 + 1) + .05 * s, .012, .022) * yum(q[:, 0], -.40, -.38) * yum(.155 + .02 * np.sin(q[:, 1] * 50) - q[:, 0], 0, .012)
    if s < .5:
        g.boya(T, ey, KARA)
    else:
        S = tas(*kal) @ rot("Y", -.95)
        g.boya(S, lambda q: yum(q[:, 2] + .014 * np.sin(q[:, 0] * 40), .040, .050) * yum(.300 - q[:, 0], 0, .012), KARA)
    # göz, burun, ağız
    kp = malzeme("kopek_kapak", srgb(KARA), .7, kumas=.2)
    for t in (1, -1):
        goz(y, B, (.091, .051 * t, .031), .0375, goz_, (bak[0], bak[1]), "#8A5522", kp, gul * .6, .10 * t)
        k_ = np.array([(.112, .026 * t, .078 + .012 * kas + .010 * kas), (.108, .052 * t, .088 + .022 * kas), (.090, .076 * t, .078 + .014 * kas)])
        y.boru(_ara([tuple(q) for q in k_], 4), _dag([.0045, .0085, .0045], 9), malzeme("kopek_kas", srgb("#C9905A"), .8), n=8, M=B)
    bn = malzeme("kopek_burun", srgb("#141112"), .18, kat=1.0)
    y.kure((.024, .031, .022), bn, c=(.238, 0, -.022), nu=12, nv=20, M=B)
    y.kure((.016, .018, .014), bn, c=(.236, 0, -.038), nu=9, nv=14, M=B)
    if agiz > .04:
        y.kure((.085, .032, .010 + .030 * agiz), malzeme("kopek_agiz", srgb("#4A1016"), .5), c=(.105, 0, -.088 - .016 * agiz), nu=10, nv=18, M=B)
    if dil > .02:
        u = .5 + .5 * dil
        yol = _ara([(.070, 0, -.078), (.130, 0, -.074), (.168, 0, -.080), (.190 + .008 * u, .004, -.100 - .022 * dil), (.192, .006, -.118 - .062 * dil)], 5)
        y.boru(yol, _dag([.016, .024, .026, .026, .024, .012], len(yol)), malzeme("kopek_dil", srgb("#F0707C"), .32, kat=.5), n=16, M=J, basik=.32)
    for t in (1, -1):                                          # dudak çizgisi
        y.boru(_ara([(.226, .002 * t, -.056), (.205, .012 * t, -.080), (.165, .036 * t, -.088), (.110, .066 * t, -.076 + .012 * gul), (.082, .076 * t, -.052 + .020 * gul)], 4), .0032, bn, n=6, M=B)
    if tasma:
        yn = (H + [-.045, 0, -.055]) - boyun
        yn = yn / np.linalg.norm(yn)
        o = boyun + yn * np.linalg.norm(H + [-.045, 0, -.055] - boyun) * .62
        ox = np.cross([0, 1.0, 0], yn)
        ox /= np.linalg.norm(ox)
        T = np.eye(4)
        T[:3, 0], T[:3, 1], T[:3, 2], T[:3, 3] = ox, [0, 1, 0], yn, o
        halka(y, .098, .095, 0, .0135, malzeme("tasma" + tasma, srgb(tasma), .4, kat=.4), n=44, m=9, M=T, basik=1.7)
        al = malzeme("kolye", srgb("#F2B53A"), .22, metal=1.0)
        y.donel([(-.004, .024, .024), (.004, .024, .024)], al, n=26, M=T @ tas(.112, 0, -.034) @ rot("Y", math.pi / 2 - .15), kapak=True)
    if ek:
        ek(y, g, B, boyun)
    return g, y, B


class Hayvan:
    """Her karede yeniden kurulan canlı. kur(**poz) → (Govde, Yapi, ...)."""

    def __init__(self, kur, yer=(0, 0, 0), don=0.0, olcek=1.0, poz=None, **sabit):
        self.kur, self.poz, self.sabit = kur, poz or (lambda t: {}), sabit
        self.kok = ekle(bpy.data.objects.new("hayvan", None))
        self.kok.location, self.kok.rotation_euler, self.kok.scale = yer, (0, 0, don), (olcek,) * 3
        self.o = [ekle(bpy.data.objects.new(a, bpy.data.meshes.new(a))) for a in ("hayvan_deri", "hayvan_sert")]
        for o in self.o:
            o.parent = self.kok
        self.ayarla(0.0)

    def ayarla(self, t):
        g, y, *self.ek = self.kur(**{**self.sabit, **self.poz(t)})
        for o, m in zip(self.o, (g.mesh("deri"), y.mesh("sert", 50))):
            e, o.data = o.data, m
            bpy.data.meshes.remove(e)
