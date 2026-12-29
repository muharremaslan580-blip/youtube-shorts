"""1970'lerden bir ev: ahşap kasalı tüplü televizyon (resmi kare kare değişir), dantel, kanepe, abajur, duvar kâğıdı, oturan insanlar."""
import math

import bpy
import numpy as np

from cekimler import nesne
from ev import yuzlu
from kutuphane import _yalniz_kamera, duzlem, kumas, lamba, m_isik
from ortak import _png, m_plastik, m_resim, resimli, yuvarlak
from varlik import halka
from yapi import TAU, Yapi, _dugum, ekle, m_altin, m_tahta, malzeme, rot, srgb, tas


def m_alfa_resim(ad, puruz=.9, isima=0.0):
    """Saydam yerleri olan resim (dantel gibi)."""
    def kur(nt, b, tc):
        t = _dugum(nt, "ShaderNodeTexImage", image=_png(ad))
        nt.links.new(tc.outputs["UV"], t.inputs[0])
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
        nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
        if isima:
            nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = isima
    return malzeme(f"alfa_{ad}_{isima}", puruz=puruz, kur=kur)


class Televizyon:
    """Ekranı -Y'ye bakar; altı z=0, ortası x=0; eni 1.04, boyu .74 (antensiz). atlas: cache/cizim'de C sütun x R satır resim."""
    EKRAN = (-.135, -.262, .372)                                  # ekranın ortası
    SW, SH = .665, .505

    def __init__(self, atlas, C=6, R=4, isima=1.0, dantel=True, renk=("#9A5B2C", "#54290F"), anten=True):
        W, H, D = 1.04, .74, .46
        self.kok = ekle(bpy.data.objects.new("televizyon", None))
        y, ah = Yapi(), m_tahta("tv_ahsap", *renk, puruz=.32, yag=.5)
        y.kutu((-W / 2, -D / 2, 0), (W / 2, D / 2, H), ah, .045)
        y.kutu((-W / 2 + .035, -D / 2 - .012, .035), (W / 2 - .035, -D / 2 + .03, H - .035), m_plastik("tv_on", "#2B211B", .4), .015)
        y.kutu((-.30, D / 2 - .02, .10), (.30, D / 2 + .12, H - .10), m_plastik("tv_arka", "#2B211B", .6), .05)
        ex, ey, ez = self.EKRAN
        k = yuvarlak([(-self.SW / 2, -self.SH / 2), (self.SW / 2, -self.SH / 2), (self.SW / 2, self.SH / 2), (-self.SW / 2, self.SH / 2)], .085, 10)
        k = np.vstack([k, k[:2]])
        y.boru(np.stack([ex + k[:, 0], 0 * k[:, 0] - D / 2 - .012, ez + k[:, 1]], -1), .030, m_plastik("tv_cerceve", "#EFE6D2", .3), n=12)
        px = .355                                                 # sağdaki düğmeli bölüm
        y.kutu((px - .105, -D / 2 - .026, .075), (px + .105, -D / 2, H - .075), m_plastik("tv_panel", "#EFE6D2", .35), .012)
        me = malzeme("tv_metal", srgb("#C9CDD4"), .25, metal=.8)
        X = rot("X", math.pi / 2)
        self.dugme = []
        for z in (.565, .425):
            q = Yapi()
            q.donel([(0, .058, .058), (.012, .058, .058), (.016, .046, .046), (.040, .040, .040), (.044, .034, .034), (.0445, .001, .001)], me, n=30)
            q.kutu((-.006, .006, .040), (.006, .036, .050), m_plastik("tv_ibre", "#D8352B", .3), .001)
            o = q.nesne("dugme", 40)
            o.parent, o.location, o.rotation_euler = self.kok, (px, -D / 2 - .026, z), (math.pi / 2, 0, 0)
            self.dugme.append(o)
        for i in range(8):
            y.kutu((px - .078, -D / 2 - .030, .110 + .026 * i), (px + .078, -D / 2 - .020, .122 + .026 * i), m_plastik("tv_izgara", "#6B4A2B", .5), .001)
        y.nesne("kasa", 40).parent = self.kok
        a, b = np.meshgrid(np.linspace(-1, 1, 21), np.linspace(-1, 1, 37), indexing="ij")      # bombeli cam
        P = np.stack([ex + self.SW / 2 * a, -D / 2 - .014 - .030 * (1 - a ** 2) * (1 - b ** 2), ez + self.SH / 2 * b], -1)
        y = Yapi()
        y.izgara(P, m_resim(atlas, .10, isima=isima, kat=1.0))
        self.ekran = y.nesne("ekran", 0)
        self.ekran.data.shade_smooth()
        self.ekran.parent = self.kok
        self.C, self.R, self.uv = C, R, self.ekran.data.uv_layers[0].uv
        u = np.zeros(len(self.uv) * 2, np.float32)
        self.uv.foreach_get("vector", u)
        self.u0 = u.reshape(-1, 4, 2)
        self.anten = None
        if anten:
            y = Yapi()
            y.kure((.055, .045, .028), m_plastik("tv_arka", "#2B211B", .6), c=(0, 0, .010), nu=8, nv=18)
            for s in (-1, 1):
                p = np.array([.21 * s, 0, .40])
                y.boru(np.array([[.02 * s, 0, .02], p * .5 + [0, 0, .01], p]), [.0065, .0055, .0045], me, n=8)
                y.kure(.012, me, c=tuple(p), nu=7, nv=10)
            self.anten = y.nesne("anten", 40)
            self.anten.parent, self.anten.location = self.kok, (.10, .05, H)
        if dantel:
            self._dantel(D, H)
        self.kare(0)

    def _dantel(self, D, H):
        """Kasanın üstünden öne sarkan dantel ve üstünde küçük bir vazo."""
        u, v = np.meshgrid(np.linspace(-1, 1, 13), np.r_[np.linspace(0, .62, 8), np.linspace(.66, 1, 9)], indexing="ij")
        q = np.clip((v - .62) / .38, 0, 1)
        yy = np.where(v < .62, .10 - (D / 2 + .118) * v / .62, -D / 2 - .018 - .010 * np.sin(q * math.pi) - .006 * np.sin(9 * u) * q)
        zz = np.where(v < .62, H + .004, H + .004 - .205 * q)
        y = Yapi()
        y.izgara(np.stack([-.18 + .27 * u, yy, zz], -1), m_alfa_resim("dantel"))
        o = y.nesne("dantel", 0)
        o.data.shade_smooth()
        o.parent = self.kok
        y, vz, ye = Yapi(), m_plastik("vazo", "#2F7FC2", .2), malzeme("sap_yesil", srgb("#3E8E41"), .7)
        y.donel([(0, .030, .030), (.010, .040, .040), (.050, .052, .052), (.090, .034, .034), (.115, .024, .024), (.130, .032, .032)], vz, n=30, kapak=True)
        halka(y, .0505, .0505, .055, .0045, m_plastik("vazo_ak", "#FBFAF5", .3), n=30, m=6)
        for i, (x, z, r) in enumerate(((-.035, .235, "#FF5D73"), (.012, .275, "#FFC93C"), (.050, .225, "#FF8A3C"))):
            y.boru(np.array([[0, 0, .10], [x * .5, 0, .17], [x, 0, z]]), .0035, ye, n=6)
            for j in range(6):
                a = TAU * j / 6
                y.kure((.0135, .008, .0135), m_plastik("yaprak" + r, r, .5), c=(x + .016 * math.cos(a), -.004, z + .016 * math.sin(a)), nu=6, nv=10)
            y.kure(.010, m_plastik("gobek", "#7A4A1E", .6), c=(x, -.012, z), nu=6, nv=10)
        o = y.nesne("vazo", 50)
        o.parent, o.location = self.kok, (-.30, .02, H + .005)

    def kare(self, i, kayma=0.0, sikis=1.0):
        """Atlasın i. resmi. kayma: resmin dikey kayması (0-1), sikis<1: resim kapanırken ince çizgi."""
        i = int(i) % (self.C * self.R)
        c, r = i % self.C, i // self.C
        u, v = self.u0[..., 0], self.u0[..., 1]
        if kayma:
            a = (v.min(1, keepdims=True) + kayma) % 1
            v = np.minimum(a + v - v.min(1, keepdims=True), 1)
        if sikis < 1:
            v = np.clip((v - .5) / max(1e-3, sikis) + .5, 0, 1)
        pay = .004
        self.uv.foreach_set("vector", np.stack([(c + pay + (1 - 2 * pay) * u) / self.C, 1 - (r + 1 - pay - (1 - 2 * pay) * v) / self.R], -1).astype(np.float32).ravel())
        self.ekran.data.update()


def sehpa(en=1.30, der=.50, h=.46, renk=("#8A4F26", "#4A2410")):
    y, ah = Yapi(), m_tahta("sehpa", *renk, puruz=.35, yag=.4)
    y.kutu((-en / 2, -der / 2, h - .20), (en / 2, der / 2, h), ah, .020)
    for i in range(2):
        x = -en / 4 + en / 2 * i
        y.kutu((x - en / 4 + .03, -der / 2 - .012, h - .175), (x + en / 4 - .03, -der / 2 + .01, h - .03), m_tahta("sehpa2", "#A8683A", "#6A3A1B", puruz=.35, yag=.4), .010)
        y.kure(.014, m_altin(), c=(x, -der / 2 - .022, h - .10), nu=8, nv=12)
    for sx in (-1, 1):
        for sy in (-1, 1):
            y.boru(np.array([[sx * (en / 2 - .10), sy * (der / 2 - .08), h - .19], [sx * (en / 2 - .06), sy * (der / 2 - .05), (h - .19) / 2], [sx * (en / 2 - .02), sy * (der / 2 - .02), 0]]), [.026, .021, .015], ah, n=12)
    return y.nesne("sehpa", 40)


def koltuk(en=1.95, renk="#C8702A", yastik=("#7B3B1D", "#F0C24B")):
    """Üç kişilik kanepe: -Y'ye bakar; oturma yüksekliği .45, arkalığı 1.0."""
    y, k = Yapi(), kumas(renk, .9)
    y.kutu((-en / 2, -.42, .10), (en / 2, .42, .30), k, .05)
    for i in range(3):
        x0 = -en / 2 + .16 + (en - .32) / 3 * i
        y.kutu((x0 + .006, -.44, .28), (x0 + (en - .32) / 3 - .006, .22, .45), k, .055)
        y.kutu((x0 + .006, .12, .42), (x0 + (en - .32) / 3 - .006, .36, 1.00), k, .065)
    for s in (-1, 1):
        y.kutu((s * en / 2, -.44, .10), (s * (en / 2 - .17), .42, .64), k, .065)
    y.kutu((-en / 2 + .02, .30, .10), (en / 2 - .02, .44, .92), k, .05)
    for s, r in zip((-1, 1), yastik):
        y.kutu((-.17, -.055, -.17), (.17, .055, .17), kumas(r, .9), .05, M=tas(s * (en / 2 - .30), .06, .62) @ rot("Z", .25 * s) @ rot("X", -.25))
    for sx in (-1, 1):
        for sy in (-1, 1):
            y.boru(np.array([[sx * (en / 2 - .12), sy * .32, .11], [sx * (en / 2 - .10), sy * .33, .05], [sx * (en / 2 - .08), sy * .34, 0]]), [.026, .022, .016], m_tahta("sehpa", "#8A4F26", "#4A2410"), n=10)
    return y.nesne("koltuk", 40)


def abajur(yer, guc=14, renk="#F2A33A", boy=1.55):
    y = Yapi()
    y.donel([(0, .15, .15), (.02, .15, .15), (.04, .03, .03)], m_altin(), n=30, kapak=True)
    y.boru(np.array([[0, 0, .03], [0, 0, boy / 2], [0, 0, boy - .10]]), .013, m_altin(), n=10)
    y.donel([(boy - .22, .24, .24), (boy + .16, .14, .14)], malzeme("abajur" + renk, srgb(renk), .9, isima=1.15), n=40)
    for z, r in ((boy - .22, .24), (boy + .16, .14)):
        halka(y, r, r, z, .008, m_altin(), n=40, m=6)
    o = y.nesne("abajur", 50)
    o.location = yer
    if guc:
        lamba((yer[0], yer[1] - .05, yer[2] + boy), guc, "#FFC177", .10)
    return o


def oda70(duvar_y=1.6, yari=2.6, zemin="hali70"):
    """Turunculu kahverengili duvar kâğıdı, süpürgelik, desenli halı."""
    d = duzlem("duvar", (-yari, yari), duvar_y, (0, 3.2), m_resim("duvar70", .95), uv=(2 * yari / .84, 3.2 / .84))
    y = Yapi()
    y.kutu((-yari, duvar_y - .03, 0), (yari, duvar_y + .01, .12), m_tahta("supurgelik", "#7A4320", "#3E1D0B"), .01)
    y.nesne("supurgelik", 30)
    duzlem("yer", (-yari, yari), (-4.0, duvar_y), 0, m_tahta("parke70", "#A9682F", "#6B3A17", serit=7, puruz=.45, yag=.2))
    if zemin:
        duzlem("hali", (-1.35, 1.35), (-1.9, .75), .006, m_resim(zemin, .98))
    return d


def tablo(x, z, en, boy, resim, y_=1.58):
    o = resimli(resim, en, boy, m_resim(resim, .8))
    o.location = (x, y_ - .03, z)
    y, m = Yapi(), m_tahta("tablo", "#B4793A", "#6E431C")
    for a, b in (((-en / 2 - .03, -boy / 2 - .03), (en / 2 + .03, -boy / 2)), ((-en / 2 - .03, boy / 2), (en / 2 + .03, boy / 2 + .03)), ((-en / 2 - .03, -boy / 2), (-en / 2, boy / 2)), ((en / 2, -boy / 2), (en / 2 + .03, boy / 2))):
        y.kutu((x + a[0], y_ - .05, z + a[1]), (x + b[0], y_, z + b[1]), m, .006)
    y.nesne("tablo", 30)
    return o


# ---------------------------------------------------------------- oturan insanlar
def oturan_bacaklar(renk="#23305A", kr="#2A1B12", ince=1.0):
    """Kisi(etek=False) için oturan bacaklar: kalça z=.93, +X'e bakar. Kişi, oturma yüksekliği - .88*ölçek kadar aşağı konur."""
    y, k, d = Yapi(), kumas(renk, .8), malzeme("ayakkabi" + kr, srgb(kr), .3, kat=.6)
    y.donel([(.80, .150, .190), (.88, .165, .205), (.99, .162, .202)], k, n=30, kapak=True)
    for s in (1, -1):
        y.boru(np.array([[0, .10 * s, .90], [.20, .115 * s, .925], [.40, .12 * s, .915], [.475, .12 * s, .84], [.485, .12 * s, .66], [.470, .12 * s, .46]]), np.array([.105, .102, .092, .084, .078, .080]) * ince, k, n=18)
        y.kure((.125, .062, .050), d, c=(.525, .122 * s, .425), nu=9, nv=16)
    return y.nesne("bacaklar", 60)


def uzun_sac(renk="#7A3E1C", bant="#FF8A3C"):
    """ek=: omza inen uzun saç ve saç bandı."""
    def ek(y, G, B):
        m = malzeme("sac" + renk, srgb(renk), .75, leke=.45, leke_olcek=34, kabart=(70, .5))
        a = np.linspace(math.radians(62), math.radians(298), 30)
        Z = np.linspace(0, 1, 12)
        P = np.stack([np.stack([.004 + (.112 + .030 * q ** 1.5) * np.cos(a), (.104 + .042 * math.sin(q * 2.4)) * np.sin(a), 0 * a + 1.755 - .285 * q + .008 * np.sin(6 * a) * q], -1) for q in Z])
        y.izgara(P, m, M=B)
        y.kure((.112, .101, .070), m, c=(-.004, 0, 1.752), nu=10, nv=26, M=B)
        if bant:
            halka(y, .120, .104, 1.752, .011, kumas(bant), n=40, m=7, M=B @ tas(0, 0, 0), basik=.6)
    return ek


class Seyirci:
    """Kanepede oturan kişi. yon=-1 kameraya (-Y), +1 televizyona (+Y) bakar. poz(t) yuzlu ayarları."""

    def __init__(self, x, y_, yon=-1, olcek=.82, poz=None, pantolon_="#23305A", bacak=True, otur=.45, **kw):
        self.poz, self.kw, self.z = poz, {**dict(etek=False), **kw}, otur - .82 * olcek
        self.m, self.uc = yuzlu(**{**self.kw, **poz(0)})
        self.o = nesne("seyirci", self.m, (x, y_, self.z), yon * math.pi / 2, olcek=olcek)
        if bacak:
            oturan_bacaklar(pantolon_).parent = self.o

    def ayarla(self, t, zip_=0.0):
        V, self.uc = yuzlu(yalniz_v=True, **{**self.kw, **self.poz(t)})
        self.m.vertices.foreach_set("co", V.ravel())
        self.m.update()
        self.o.location.z = self.z + zip_
