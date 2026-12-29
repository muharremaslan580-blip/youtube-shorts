"""Kabartma emojiler ve telefon: gülen, kalp gözlü, şaşkın yüzler, kalp, sohbet ekranlı cep telefonu. Hepsi -Y'ye bakar, ortası orijinde."""
import math

import numpy as np

from kutuphane import m_isik  # noqa: F401
from ortak import m_plastik, m_resim, resimli, sekil3, yuvarlak
from yapi import TAU, Yapi, malzeme, srgb


def kalp_sekli(b=1.0, n=70):
    a = np.linspace(0, TAU, n, endpoint=False)
    P = np.stack([16 * np.sin(a) ** 3, 13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a) + 2.5], -1) / 32 * b
    return P[::-1]


def kalp3(b=.2, renk="#FF2E4C", kalin=None, isima=.12):
    """Yastık gibi kabarık kalp."""
    k, P = kalin or .42 * b, kalp_sekli(b) + [0, .06 * b]
    y, q = Yapi(), np.linspace(-math.pi / 2, math.pi / 2, 15)
    s = np.maximum(1e-3, np.cos(q)) ** .55
    y.izgara(np.stack([np.stack([P[:, 0] * a, 0 * P[:, 0] + k / 2 * math.sin(u), P[:, 1] * a], -1) for a, u in zip(s, q)]), m_plastik("kalp" + renk, renk, .22, isima=isima), kv=True)
    return y.nesne("kalp", 60)


def _yuzde(r, x, z, d=0.0):
    """Yüzün ön yüzeyinde (x, z) noktasının y'si."""
    return -.62 * r * math.sqrt(max(0, 1 - (x * x + z * z) / (r * r))) - d


def emoji_yuz(tur="gulen", r=.2, renk="#FFC93A"):
    y, kr = Yapi(), malzeme("emoji_koyu", srgb("#4A2410"), .35, kat=.4)
    y.kure((r, .62 * r, r), m_plastik("emoji" + renk, renk, .30, isima=.10), nu=26, nv=44)
    ak = malzeme("emoji_ak", srgb("#FFFFFF"), .3, kat=.4)
    if tur != "kalp":
        for s in (-1, 1):
            x, z = .34 * r * s, .24 * r
            y.kure((.115 * r, .05 * r, (.19 if tur == "gulen" else .16) * r), kr, c=(x, _yuzde(r, x, z), z), nu=12, nv=20)
            y.kure((.036 * r, .02 * r, .050 * r), ak, c=(x - .035 * r, _yuzde(r, x, z, .045 * r), z + .075 * r), nu=8, nv=12)
    if tur == "saskin":
        y.kure((.19 * r, .05 * r, .25 * r), kr, c=(0, _yuzde(r, 0, -.36 * r), -.36 * r), nu=12, nv=22)
        for s in (-1, 1):
            a = np.linspace(-1, 1, 7)
            y.boru(np.stack([.34 * r * s + .13 * r * a, [_yuzde(r, .34 * r * s + .13 * r * q, .60 * r) for q in a], .58 * r + .05 * r * (1 - a ** 2)], -1), .026 * r, kr, n=8)
    else:                                                          # kocaman gülen ağız
        a = np.linspace(-1, 1, 15)
        for q, m in ((np.linspace(0, 1, 8), kr),):
            P = np.zeros((len(a), len(q), 3))
            for i, u in enumerate(a):
                for j, w in enumerate(q):
                    x, z = .56 * r * u, -.10 * r - .52 * r * w * math.sqrt(max(0, 1 - u * u)) - .05 * r * (1 - u * u)
                    P[i, j] = (x, _yuzde(r, x, z, .012 * r), z)
            y.izgara(P, m)
        P = np.zeros((11, 5, 3))
        for i, u in enumerate(np.linspace(-1, 1, 11)):
            for j, w in enumerate(np.linspace(0, 1, 5)):
                x, z = .30 * r * u, -.60 * r + .20 * r * w * math.sqrt(max(0, 1 - u * u)) - .04 * r * math.sqrt(max(0, 1 - u * u))
                P[i, j] = (x, _yuzde(r, x, z, .022 * r), z)
        y.izgara(P, malzeme("emoji_dil", srgb("#F0475B"), .4))
    o = y.nesne("emoji_" + tur, 60)
    if tur == "kalp":
        for s in (-1, 1):
            k = kalp3(.60 * r, "#F0283C", .20 * r)
            k.parent, k.location, k.rotation_euler = o, (.37 * r * s, _yuzde(r, .37 * r, .26 * r, .02 * r), .26 * r), (-.20, 0, .38 * s)
    return o


def telefon3(ekran, en=.90, boy=1.86, isima=.95, renk="#20242E"):
    """Cep telefonu; ekran: cache/cizim/<ekran>.png."""
    r = .11 * en
    d = lambda e, b, q: yuvarlak([(-e / 2, -b / 2), (e / 2, -b / 2), (e / 2, b / 2), (-e / 2, b / 2)], q, 10)
    g = sekil3([d(en, boy, r)], malzeme("tel_govde", srgb(renk), .25, metal=.6, kat=.6), .085 * en, .018 * en)
    pay = .040 * en
    o = resimli("tel_ekran", en - 2 * pay, boy - 2 * pay, m_resim(ekran, .15, isima=isima, kat=.8))
    o.parent, o.location = g, (0, -.0435 * en, 0)
    y = Yapi()
    y.kutu((-.13 * en, -.0465 * en, boy / 2 - .105 * en), (.13 * en, -.0440 * en, boy / 2 - .065 * en), malzeme("tel_kamera", srgb("#08090C"), .3), .001)
    y.nesne("tel_kamera", 30).parent = g
    return g
