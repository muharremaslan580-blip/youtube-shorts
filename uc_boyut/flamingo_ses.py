"""Flamingo videosunun müziği ve efektleri: ninni gibi başlayıp yumurta çatlayınca zıplayan marimba, yavru taburu marşı, su altı baloncukları, lokanta valsi, hayvanat bahçesi laternası, İzmir'e kordon havası."""
from beste import *  # noqa: F401,F403
from beste import Beste, Efekt, _girtlak, _son, gur, karistirici, suz, zaman  # noqa: F401
import numpy as np


def civciv(d=.16, f=2100):
    """Yavru kuş cikcikleri: hızla inip çıkan ıslık."""
    t = zaman(d)
    g = f * (1 + .45 * np.sin(math.pi * t / d) + .05 * np.sin(TAU * 38 * t))
    y = np.sin(TAU * np.cumsum(g) / SR) + .25 * np.sin(2 * TAU * np.cumsum(g) / SR)
    return _son(y * np.sin(math.pi * t / d) ** .8 * .7)


def flamingo_sesi(d=.34, k=1.0):
    """Flamingonun kaza benzer, genizden gelen iki heceli sesi."""
    t = zaman(d)
    f = 430 * k * (1 + .22 * np.sin(math.pi * np.clip(t / d, 0, 1)) - .10 * t / d)
    p = TAU * np.cumsum(f) / SR
    y = sum(np.sin(n * p) / n ** .7 for n in range(1, 9)) * (1 + .35 * np.sin(TAU * 34 * t))
    z = np.sin(math.pi * np.clip(t / (.42 * d), 0, 1)) + np.sin(math.pi * np.clip((t - .48 * d) / (.50 * d), 0, 1))
    return _son(suz(y, 500, 3600) * z * .35)


def deklansor():
    """Fotoğraf makinesi sesi."""
    y = np.zeros(int(.16 * SR))
    for a, g in ((.0, 1.0), (.055, .7)):
        i = int(a * SR)
        x = suz(gur(.03), 1800, 8000) * np.exp(-180 * zaman(.03)) * g
        y[i:i + len(x)] += x
    return _son(y)


def muzik(sure, kes):
    b = Beste(sure, kes)
    # 1-4: yuva, yavru taburu
    b.ezgi("kanca", "G4 B4 D5 G5 D5 B4 C5 E5", celesta, .30)
    b.akor("kanca", "G2+D3+B3 | C3+G3", pizz, .28)
    b.ritim("kanca", "K.h.K.hh", .34)
    b.ezgi("yumurta", "D5 G5 B5 D6 B5 -", marimba, .34)
    b.akor("yumurta", "G2+D3 | D3+A3", cekme, .28)
    b.ritim("yumurta", "K.S.K.SS", .36)
    b.ezgi("yavru", "G4 G4 B4 G4 D5 B4 G4 B4 C5 C5 E5 C5", klarnet, .20, tut=.6)
    b.akor("yavru", "G2 D3 G2 D3 | C3 G2 C3 G2", cekme, .32)
    b.ritim("yavru", "K.S.K.S.K.S.K.SS", .38)
    b.ezgi("gri", "D5 . B4 . E5 . D5 G5 B5 -", marimba, .32)
    b.akor("gri", "D3+A3 | G2+D3", cekme, .28)
    b.ritim("gri", "K.h.S.h.K.h.S.hh", .34)
    # 5-8: pembe nereden?
    b.ezgi("soru", "E4 G4 Bb4 C#5 E5 -", pizz, .34)
    b.akor("soru", "E3+Bb3+C#4", titrek, .20)
    b.ezgi("yemek", "C5 E5 G5 C6 G5 E5", kanun, .22)
    b.akor("yemek", "C3+G3+E4 | F2+C3+A3", pad, .22)
    b.ritim("yemek", "K.hhS.h.", .32)
    b.ezgi("karides", "C5 E5 F5 G5 A5 G5 E5 C5", marimba, .32)
    b.akor("karides", "C3+G3 | F2+C3", gitar, .28)
    b.ritim("karides", "K.hhS.hhK.hhS.hh", .34)
    b.ezgi("boya", "G4 C5 E5 G5 A5 G5 E5 G5 C6 - E6 -", pirinc, .13, bas_=.38, tut=.8)
    b.akor("boya", "G2+D3+F3 | C3+G3+E4", cekme, .30)
    b.ritim("boya", "k.k.kkkkK.S.K.SS", .40)
    # 9-10: lokanta
    b.ezgi("yedikce", "C4 E4 G4 C5 E5 G5 C6 E6", marimba, .32)
    b.akor("yedikce", "C3+G3 | F2+C3 | G2+D3 | C3+G3", cekme, .28)
    b.ritim("yedikce", "K.h.S.h.K.h.S.hh", .34)
    b.ezgi("sofra", "E5 D#5 E5 G5 C5 E5 A4 C5 D5 C5 B4 D5 G5 F5 E5 D5 C5 -", klavinet, .20, tut=.8)
    b.akor("sofra", "C3+G3 | A2+E3 | D3+A3 | G2+D3 | C3+G3", gitar, .28)
    b.ritim("sofra", "K.h.h.K.h.h.K.h.h.K.h.h.", .30)
    # 11-13: hayvanat bahçesi
    b.ezgi("zoo", "G4 C5 E5 G5 A5 G5 E5 C5", org, .17, tut=.8)
    b.akor("zoo", "C3+G3 | G2+D3", cekme, .30)
    b.ritim("zoo", "K.h.S.h.K.hhS.hh", .38)
    b.ezgi("solma", "E5 D5 C5 B4 A4 G#4 E4 -", flut, .24)
    b.akor("solma", "A2+E3+C4 | E2+B2+G#3", yayli, .22)
    b.ezgi("takviye", "C5 D5 E5 G5 E5 D5 C5 - G4 A4 C5 E5 G5 - C6 -", kanun, .24)
    b.akor("takviye", "C3+G3 | F2+C3 | G2+D3 | C3+G3", gitar, .28)
    b.ritim("takviye", "K.h.S.h.K.h.K.h.S.h.K.SS", .34)
    # 14-16: İzmir
    b.ezgi("izmir", "A4 D5 F#5 A5 G5 F#5", klarnet, .20)
    b.akor("izmir", "D3+A3 | G2+D3", ud, .30)
    b.ritim("izmir", "D.kkT.k.", .42)
    b.ezgi("gediz", "D5 F#5 A5 D6 C#6 A5", kanun, .25)
    b.akor("gediz", "D3+A3+F#4 | A2+E3+C#4", pad, .20)
    b.ritim("gediz", "D.k.T.kk", .42)
    b.ezgi("son", "B4 D5 F#5 G5 A5 F#5 D5 E5 F#5 D5 - -", klarnet, .20)
    b.akor("son", "G2+D3+B3 | A2+E3+C#4 | D3+A3+F#4", ud, .30)
    b.ritim("son", "D.kkT.k.D.k.T.kk", .40)
    return b.bitir()


def efekt(sure, kes, an):
    e = Efekt(sure, kes)
    for i, g in enumerate((.10, .14, .20)):
        e.an("kanca", .18 + .27 * i, tahta_tik(), 1.6 * g, pan=.3)
    e.an("kanca", .06, dalga(.9), .10)
    e.an("yumurta", .03, kagit_patlamasi(), .30)
    e.an("yumurta", .05, boing(1.5), .26)
    e.an("yumurta", .30, civciv(.15, 2300), .20)
    e.an("yumurta", .56, flamingo_sesi(.32, 1.25), .16, pan=-.4)
    for i in range(9):
        e.an("yavru", .05 + .145 * i, vak(.09, 2.1 + .25 * (i % 3), .8), .11, pan=.5 * (-1) ** i)
    e.an("yavru", .92, civciv(.14, 2500), .14, pan=.5)
    e.an("gri", .04, pat(), .24, pan=-.4)
    e.an("gri", .50, pat(), .24, pan=.4)
    e.an("gri", .92, isilti(.4, 8), .20)
    e.an("soru", .02, soru(), .16)
    e.an("yemek", .0, sicrama(.35, .7), .24)
    e.an("yemek", .20, baloncuk(9, .6, 3, 1.1), .28)
    for i in range(3):
        e.an("karides", .06 + .30 * i, boing(1.7 + .2 * i), .13, pan=(0, -.5, .5)[i])
    e.an("karides", .10, baloncuk(7, .7, 5, 1.4), .20)
    e.an("boya", .13, hupletme(), .26)
    e.an("boya", .20, kayan_duduk(.50, 1100, 300), .13)
    e.an("boya", .66, kagit_patlamasi(), .26)
    e.an("boya", .70, sihir(.7), .14)
    for i in range(4):
        e.an("yedikce", .03 + .26 * i, boing(1.0 + .22 * i), .19, pan=-.6 + .4 * i)
    e.an("sofra", .03, zil(.5, .3), .10)
    e.an("sofra", .70, metal(900, .45, .5), .18)
    e.an("sofra", .71, kayan_duduk(.30, 500, 1500), .10)
    for i in range(3):
        e.an("sofra", .96 + .34 * i, hupletme(), .20)
    e.an("sofra", 1.74, raspberi(.22, 90, .4), .10)
    e.an("sofra", 1.76, isilti(.3, 6), .16)
    e.an("zoo", .02, kalabalik(.9, 1.2), .14)
    e.an("zoo", .30, flamingo_sesi(.30, 1.1), .12, pan=-.5)
    e.an("zoo", .68, flamingo_sesi(.26, 1.3), .10, pan=.5)
    e.an("solma", .10, kayan_duduk(.48, 1300, 260), .16)
    e.an("solma", .56, flamingo_sesi(.34, 1.45), .16)
    e.an("takviye", .24, baloncuk(3, .3, 7, .8), .20)
    e.an("takviye", .40, isilti(.6, 10), .12)
    for i in range(3):
        e.an("takviye", 1.12 + .11 * i, hupletme(), .16, pan=.3)
    e.an("takviye", 1.54, kagit_patlamasi(), .22, pan=.3)
    e.an("takviye", 1.57, sihir(.32), .12)
    e.an("izmir", .02, marti_sesi(), .16, pan=.4)
    e.an("izmir", .46, deklansor(), .34)
    e.an("gediz", .0, suz(gur(.9), 300, 1500) * np.hanning(int(.9 * SR)), .06)
    for i in range(4):
        e.an("gediz", .05 + .20 * i, flamingo_sesi(.24, .95 + .12 * (i % 3)), .10, pan=.7 * (-1) ** i)
    for i in range(6):
        e.an("son", .02 + .15 * i, suz(gur(.11), 250, 1400) * np.hanning(int(.11 * SR)), .12, pan=-.5 + .15 * i)
    e.an("son", .56, boing(1.3), .20, pan=.3)
    e.an("son", .74, flamingo_sesi(.34, 1.15), .16, pan=.3)
    for i, g in enumerate((.10, .14, .18)):
        e.an("son", 1.02 + .17 * i, tahta_tik(), 1.5 * g)
    return e.y


karistir = karistirici(muzik, efekt, .27, .55)
