"""Okul sahneleri: sınıf (eski mektep, 1930'lar, bugün), kara tahta, sıralar, soba, öğrenciler, kapaklı kitap, tebeşir, çubuk.

Tahta y=0 duvarında, sınıf -Y'ye uzanır; kamera -Y'den +Y'ye bakar. Birim metre.
"""
import math

import numpy as np

from cekimler import nesne
from kutuphane import GV, _bas, _eller, _sac, duzlem, huzme, kumas, m_huzme, m_isik
from ortak import m_resim, m_tebesir
from sahne import alan_isigi
from varlik import _ara, _dag
from yapi import TAU, Yapi, m_altin, m_celik, m_ten, m_tahta, malzeme, rot, srgb, tas, _mat, _dugum

TAHTA = ((-1.25, 1.25), (.98, 2.42))          # tahtanın eni ve yüksekliği (metre); resimleri 2500x1440


# ---------------------------------------------------------------- oda
def cam_pencere(en=1.0, boy=1.7, guc=2.2, renk="#BFE0FF", kar=False, cerceve="#E9E2D2"):
    """Dört gözlü sınıf penceresi. Alt ortası orijinde, +X'e bakar (sol duvar için)."""
    def kur(nt, b, tc):
        sx = _dugum(nt, "ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Object"], sx.inputs[0])
        g = _mat(nt, "ADD", .75, _mat(nt, "MULTIPLY", sx.outputs[2], .28))
        nt.links.new(_mat(nt, "MULTIPLY", g, guc), b.inputs["Emission Strength"])
        b.inputs["Emission Color"].default_value = srgb(renk)
    cam, ce = malzeme("cam" + renk + str(guc), srgb("#90A8C0"), .2, kur=kur), malzeme("cerceve" + cerceve, srgb(cerceve), .5)
    y = Yapi()
    y.izgara(np.array([[[0, -en / 2, 0], [0, -en / 2, boy]], [[0, en / 2, 0], [0, en / 2, boy]]], float), cam)
    k = .05
    for a, b in (((-.03, -en / 2 - k, -k), (.05, -en / 2, boy + k)), ((-.03, en / 2, -k), (.05, en / 2 + k, boy + k)), ((-.03, -en / 2, boy), (.05, en / 2, boy + k)), ((-.03, -en / 2 - .09, -k - .02), (.13, en / 2 + .09, 0)),
                 ((-.01, -.022, 0), (.03, .022, boy)), ((-.01, -en / 2, boy * .62), (.03, en / 2, boy * .62 + .035))):
        y.kutu(a, b, ce, .006)
    if kar:
        km = malzeme("kar", srgb("#F4F8FF"), .9, isima=.5)
        for i in range(9):
            q = -en / 2 + en * (i + .5) / 9
            y.kure((.035, .07, .022 + .014 * math.sin(i * 1.7) ** 2), km, c=(.03, q, .004), nu=6, nv=10)
    return y.mesh("pencere", 40)


def soba():
    """Döküm soba ve borusu."""
    y = Yapi()
    d, k, kor = malzeme("dokum", srgb("#2A2C30"), .45, metal=.6, kabart=(30, .2)), malzeme("boru", srgb("#6E7278"), .4, metal=.8), m_isik("kor", "#FF7A22", 7)
    y.donel([(.10, .17, .17), (.13, .20, .20), (.18, .185, .185), (.55, .175, .175), (.60, .20, .20), (.64, .195, .195), (.68, .12, .12), (.72, .075, .075)], d, n=32, kapak=True)
    for a in (.8, 2.4, 4.0, 5.5):
        y.boru(np.array([[.15 * math.cos(a), .15 * math.sin(a), .13], [.19 * math.cos(a), .19 * math.sin(a), .06], [.20 * math.cos(a), .20 * math.sin(a), 0]]), [.022, .018, .024], d, n=8)
    y.boru(np.array([[0, 0, .70], [0, 0, 1.6], [0, 0, 3.0]]), .062, k, n=18)
    for z in (.95, 1.75, 2.5):
        y.donel([(z, .064, .064), (z + .01, .072, .072), (z + .03, .072, .072), (z + .04, .064, .064)], k, n=18)
    y.kutu((-.075, -.196, .24), (.075, -.172, .40), d, .008)
    for i in range(4):
        y.kutu((-.052 + i * .030, -.199, .265), (-.038 + i * .030, -.192, .375), kor, .001)
    return y.mesh("soba", 40)


def kara_tahta(ad, zemin="#1D3B31", cerceve="#8A5A32", parla=0.0, renkli="#FFD75A"):
    """Çerçeveli kara tahta (duvarda, y=0). Dönen: çizimin açılma değeri (0-1)."""
    (x0, x1), (z0, z1) = TAHTA
    m, il = m_tebesir(ad, zemin, parla=parla, renkli=renkli)
    duzlem("tahta", (x0, x1), -.030, (z0, z1), m)
    y, ah = Yapi(), m_tahta("tahta_cerceve", cerceve, "#4A2A14", puruz=.45)
    k = .07
    for a, b in (((x0 - k, -.055, z0 - k), (x1 + k, 0, z0)), ((x0 - k, -.055, z1), (x1 + k, 0, z1 + k)), ((x0 - k, -.055, z0), (x0, 0, z1)), ((x1, -.055, z0), (x1 + k, 0, z1)), ((x0, -.13, z0 - k - .012), (x1, -.02, z0 - k + .012))):
        y.kutu(a, b, ah, .008)
    te = malzeme("tebesir_cubuk", srgb("#F6F3EA"), .9)
    for i, x in enumerate((-.62, -.50, .40, .55)):
        y.boru(np.array([[x, -.09, z0 - k + .020], [x + .03, -.088 + .01 * (i % 2), z0 - k + .020], [x + .062, -.086, z0 - k + .020]]), .0075, te if i != 1 else malzeme("tebesir_sari", srgb("#FFD24A"), .9), n=9)
    y.kutu((.02, -.115, z0 - k + .012), (.17, -.055, z0 - k + .055), malzeme("silgi_kece", srgb("#7A4A2A"), .9), .008)
    y.nesne("cerceve", 40)
    return il


def sinif(tahta, donem="cumhuriyet", pencere_isik=None, kar=False, il0=1.0, parla=0.0, renkli="#FFD75A", sobali=False):
    """donem: eski (kerpiç, loş), cumhuriyet (1930'lar), bugun (aydınlık). Dönen: tahta çiziminin açılma değeri."""
    R = {"eski": dict(ust="#C8A878", alt="#7A5232", zemin=("#7A5230", "#3C2212"), cer="#6B4424", tah="#20211F", cam=("#FFDFA6", 2.0)),
         "cumhuriyet": dict(ust="#E9DEC0", alt="#5E8C7E", zemin=("#9A6A3E", "#54301A"), cer="#8A5A32", tah="#1D3B31", cam=("#CFE4FF", 2.2)),
         "bugun": dict(ust="#F2F0E8", alt="#7EC4E8", zemin=("#D6A56A", "#A0713E"), cer="#E3B777", tah="#1F5A45", cam=("#DDF0FF", 3.0))}[donem]
    duzlem("zemin", (-3.2, 3.2), (-7, 0), 0, m_tahta("sinif_zemin", *R["zemin"], serit=0, puruz=.45, yag=.15))
    duzlem("duvar", (-3.2, 3.2), 0, (0, 3.7), malzeme("siva_ust", srgb(R["ust"]), .92, leke=.14, leke_olcek=1.4))
    y, al, ci = Yapi(), malzeme("siva_alt", srgb(R["alt"]), .55, leke=.14, leke_olcek=2.0), malzeme("siva_cizgi", srgb("#5A3A22"), .5)
    y.kutu((-3.2, -.012, 0), (3.2, 0, .80), al, .002)
    y.kutu((-3.2, -.022, .80), (3.2, 0, .835), ci, .003)
    for s in (-1, 1):
        y.kutu((s * 2.9, -7, 0), (s * 2.9 + s * .05, 0, .80), al, .002)
        y.kutu((s * 2.885, -7, .80), (s * 2.95, 0, .835), ci, .003)
        y.kutu((s * 2.92, -7, .80), (s * 2.97, 0, 3.7), malzeme("siva_ust", srgb(R["ust"]), .92), .002)
    y.kutu((-1.9, -1.15, 0), (1.9, 0, .14), m_tahta("kursu", *R["zemin"], puruz=.45), .01)
    y.nesne("duvarlar", 30)
    il = kara_tahta(tahta, R["tah"], R["cer"], parla, renkli)
    il.default_value = il0
    cr, cg = pencere_isik or R["cam"]
    for i, q in enumerate((-1.35, -3.1, -4.9)):
        nesne("pencere", cam_pencere(1.05, 1.75, cg, cr, kar), (-2.90, q, 1.05))
    hz = m_huzme("sinif_huzme" + cr, cr, .10 if donem != "eski" else .16, 1.0)
    for q in (-1.35, -3.1):
        for d in (-.28, .28):
            huzme((-2.8, q + d, 2.2), (.9, q + d + .5, .1), .5, 1.0, hz, (0, .3, 1))
    if sobali:
        nesne("soba", soba(), (1.95, -.55, 0))
    return il


# ---------------------------------------------------------------- sıra ve öğrenciler
def sira(renk=("#A8703C", "#5C3518")):
    """İki kişilik eski okul sırası; oturan +Y'ye bakar. Masa üstü z=.72, oturak z=.43."""
    y, ah = Yapi(), m_tahta("sira" + renk[0], *renk, puruz=.4, yag=.2)
    M = tas(0, 0, .72) @ rot("X", .10)
    y.kutu((-.58, .0, -.028), (.58, .40, 0), ah, .006, M=M)
    y.kutu((-.58, .40, .008), (.58, .50, .036), ah, .006, M=M)
    y.kutu((-.56, .02, .50), (.56, .44, .525), ah, .005)
    y.kutu((-.58, -.44, .405), (.58, -.14, .43), ah, .006)
    y.kutu((-.58, -.475, .60), (.58, -.450, .80), ah, .006)
    for x in (-.56, .53):
        y.kutu((x, -.47, 0), (x + .03, -.42, .78), ah, .006)
        y.kutu((x, .40, 0), (x + .03, .46, .74), ah, .006)
        y.kutu((x, -.47, .33), (x + .03, .44, .40), ah, .006)
        y.kutu((x, -.47, .03), (x + .03, .46, .08), ah, .006)
    for x in (-.29, .29):
        y.donel([(.745, .022, .022), (.772, .022, .022), (.773, .014, .014), (.755, .012, .012), (.754, .001, .001)], malzeme("hokka_beyaz", srgb("#F4F1E8"), .2), n=18, M=tas(x, .47, .0))
    return y.mesh("sira", 35)


def ogrenci(eller, egim=0.0, bas=(0, 0), sac="#2B1C12", kiz=False, onluk="#23242B", yaka="#F3F0E6", kurdele="#F6F3EC", kafa=1.14, yalniz_v=False):
    """Önlüklü, beyaz yakalı öğrenci (yüzsüz). kiz: örgülü saç ve kurdele."""
    y, ten = Yapi(), m_ten()
    kum, beyaz = kumas(onluk), kumas(yaka)
    G = tas(0, 0, .9) @ rot("Y", egim) @ tas(0, 0, -.9)
    y.donel([(.42, .21, .25, .06), (.65, .185, .22, .04), (.93, .165, .20)], kum, n=36, kat=1.0, katn=8)
    y.donel([tuple(k) for k in GV], kum, n=40, M=G, kapak=True)
    y.donel([(1.512, .062, .070), (1.506, .078, .088), (1.484, .110, .146), (1.452, .146, .204), (1.444, .148, .206), (1.450, .130, .186), (1.474, .098, .132)], beyaz, n=44, M=G)
    uc = _eller(y, G, eller, kum, ten, (.076, .070, .060, .054, .050, .052), manset=beyaz)
    y.boru(np.array([[0, 0, 1.46], [.004, 0, 1.52], [.01, 0, 1.59]]), .052, ten, n=16, M=G)
    B = G @ tas(0, 0, 1.5) @ rot("Z", bas[0]) @ rot("Y", bas[1]) @ np.diag([kafa, kafa, kafa, 1.0]) @ tas(0, 0, -1.515)
    _bas(y, B, ten)
    _sac(y, B, sac, .42 if kiz else .10)
    if kiz:
        sm, km = malzeme("sac" + sac, srgb(sac), .75), kumas(kurdele, .6)
        for s in (1, -1):
            P = _ara([(-.050, .070 * s, 1.600), (-.072, .100 * s, 1.545), (-.078, .112 * s, 1.47), (-.075, .108 * s, 1.40)], 5)
            for i, p in enumerate(P):
                y.kure((.021 - .0004 * i, .023 - .0004 * i, .019), sm, c=p, nu=7, nv=10, M=B)
            for d in (1, -1):
                y.kure((.010, .028, .017), km, c=P[-1] + [-.012, .024 * d, -.012], nu=7, nv=12, M=B)
            y.kure(.010, km, c=P[-1] + [-.014, 0, -.012], nu=6, nv=8, M=B)
            y.kure((.013, .015, .024), sm, c=P[-1] + [0, 0, -.036], nu=7, nv=9, M=B)
    if yalniz_v:
        return np.concatenate(y.V).astype(np.float32), uc
    return y.mesh("ogrenci", 60), uc


class Oturan:
    """Sırada oturan öğrenci; el ve baş hareketi fonksiyonla verilir: poz(t) → (eller, eğim, baş)."""

    def __init__(self, x, y, poz=None, olcek=.80, don=math.pi / 2, z=.43, **kw):
        self.poz, self.kw = poz or (lambda t: (((.40, .17, .98), (.40, -.17, .98)), .10, (.10 * math.sin(t * 1.3 + x * 5), .02))), kw
        e, g, b = self.poz(0)
        self.m, _ = ogrenci(e, g, b, **kw)
        self.o = nesne("ogrenci", self.m, (x, y - .30, z - .90 * olcek), don, olcek=olcek)

    def ayarla(self, t):
        e, g, b = self.poz(t)
        V, _ = ogrenci(e, g, b, yalniz_v=True, **self.kw)
        self.m.vertices.foreach_set("co", V.ravel())
        self.m.update()


def parmak_kaldir(t, faz=0.0, an=0.0):
    """Parmak kaldıran öğrencinin pozu."""
    p = float(np.clip((t - an) / .35, 0, 1))
    p = p * p * (3 - 2 * p)
    return (((.36, .16, .98), (.36 - .30 * p, -.17 - .05 * p, .98 + .98 * p + .015 * p * math.sin(t * 9 + faz))), .10 - .08 * p, (.10 * math.sin(t * 1.5 + faz), .0))


# ---------------------------------------------------------------- küçük eşya
def cubuk_mesh(uz=1.0):
    """Muallimin işaret çubuğu: sapı orijinde, +Z yönünde."""
    y = Yapi()
    y.boru(np.array([[0, 0, 0], [0, 0, uz * .5], [0, 0, uz]]), [.0095, .0070, .0042], m_tahta("cubuk", "#C08A4A", "#7A4A20", puruz=.4), n=9)
    y.kure(.0065, malzeme("cubuk_uc", srgb("#B3202A"), .4), c=(0, 0, uz), nu=6, nv=9)
    return y.mesh("cubuk", 50)


def tebesir_mesh(boy=.062, renk="#F8F5EC"):
    """Tebeşir: ucu orijinde, +Z yönünde."""
    y = Yapi()
    y.boru(np.array([[0, 0, 0], [0, 0, boy / 2], [0, 0, boy]]), .0075, malzeme("tebesir_" + renk, srgb(renk), .9), n=12)
    return y.mesh("tebesir", 40)


def kapakli_kitap(ad, en=.17, boy=.24, kalin=.014, renk="#2C4F86", arka=None):
    """Kapağı cache/cizim/<ad>.png olan kapalı kitap: yatık durur, kapak +Z'ye bakar, üstü +Y; sırtı -X."""
    y = Yapi()
    d = malzeme("cilt_" + ad, srgb(renk), .6, leke=.12, leke_olcek=16)
    y.kutu((-en / 2 + .003, -boy / 2 + .004, .0018), (en / 2 - .004, boy / 2 - .004, kalin - .0018), malzeme("kitap_blok", srgb("#E8DCBE"), .9, leke=.25, leke_olcek=50), .0006)
    for a, b in ((0, .002), (kalin - .002, kalin)):
        y.kutu((-en / 2, -boy / 2, a), (en / 2, boy / 2, b), d, .0008)
    y.kutu((-en / 2 - .001, -boy / 2, 0), (-en / 2 + .004, boy / 2, kalin), d, .0015)
    z = kalin + .0004
    y.izgara(np.array([[[-en / 2, -boy / 2, z], [-en / 2, boy / 2, z]], [[en / 2, -boy / 2, z], [en / 2, boy / 2, z]]], float), m_resim(ad, .55))
    return y.mesh("kapakli", 40)
