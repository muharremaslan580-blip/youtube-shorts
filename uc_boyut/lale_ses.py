"""Lale videosunun müziği ve efektleri: laternalı Hollanda valsi bozulur, bozkır davulu, saray fasılı, gece bahçesi, mezat klavseni, sihirli harfler."""
from beste import *  # noqa: F401,F403
from beste import Beste, Efekt, _son, gur, karistirici, suz, zaman  # noqa: F401
import numpy as np


def laterna(f, d):
    """Panayır laternası: hafif tremololu boru sesi."""
    return org(f, d) * (1 + .18 * np.sin(TAU * 6.2 * zaman(d)))


def muzik(sure, kes):
    b = Beste(sure, kes)
    # 1-2: laterna valsi → dekor devrilince bozkıra geçiş
    b.ezgi("kanca", "G4 B4 D5 G5 F#5 D5 E5 C5 A4 D5 C5 A4", laterna, .20, bit=.98, tut=.9)
    b.akor("kanca", "G2+D3 | G2+D3 | A2+C3 | D3+F#3", cekme, .26)
    b.ritim("kanca", "K.h.h.K.h.h.", .30)
    b.ezgi("degil", "- . D4 E4 G4 A4 D5 -", flut, .26, bas_=.30)
    b.akor("degil", "D2+A2 | D3+A3", yayli, .22)
    b.ritim("degil", "....D.tkD.D.", .55)
    # 3-5: bozkır
    b.ezgi("yabani", "D4 F4 G4 A4 G4 F4 D4 C4", elektro, .13, tut=.8)
    b.akor("yabani", "D2+A2 | F2+C3", cekme, .28)
    b.ritim("yabani", "D.tkD.tkD.tkDDtk", .55)
    b.ezgi("asya", "A3 D4 G4 C5 D5 -", flut, .26, bit=.8)
    b.akor("asya", "D3+A3", yayli, .24)
    b.ritim("asya", "K..hK.S.", .40)
    b.ezgi("dag", "D5 C5 A4 G4 A4 C5 D5 E5 G5 E5 D5 C5 D5 - G5 -", flut, .27)
    b.akor("dag", "D3+A3 | C3+G3 | G2+D3 | D3+A3", ud, .30)
    b.ritim("dag", "D.t.D.tkD.t.DDtk", .48)
    # 6-8: İstanbul
    b.ezgi("sultan", "D5 Eb5 F#5 G5 F#5 Eb5 D5 - C5 D5 Eb5 D5 C5 Bb4 A4 -", kanun, .26)
    b.akor("sultan", "D3+A3 | G2+D3 | C3+G3 | D3+A3", ud, .28)
    b.ritim("sultan", "D.kkT.k.D.k.T.kk", .42)
    b.ezgi("istanbul", "A4 Bb4 C5 D5 Eb5 D5", ney, .24)
    b.akor("istanbul", "G2+D3 | A2+E3", ud, .28)
    b.ritim("istanbul", "D.k.T.k.", .42)
    b.ezgi("yol", "D4 G4 B4 D5 G4 C5 E5 G5 A5 G5 E5 C5 G5 - B5 -", pizz, .34)
    b.akor("yol", "G2+D3 | C3+G3 | D3+A3 | G2+D3", cekme, .28)
    b.ritim("yol", "K.h.S.h.K.hhS.h.", .36)
    # 9-11: Lale Devri
    b.ezgi("saray", "G4 A4 Bb4 C5 D5 C5 Bb4 A4 G4 Bb4 D5 -", klarnet, .20)
    b.akor("saray", "G2+D3 | D3+A3 | G2+D3", ud, .30)
    b.ritim("saray", "D.TkD.T.D.TkD.Tk", .46)
    b.ezgi("ferman", "D4 F#4 A4 C5 D5 F#5 A5 -", kanun, .28)
    b.akor("ferman", "D3+A3 | C3+G3 | D3+A3+D4", yayli, .22)
    b.ritim("ferman", "D.k.D.k.D.kkDDDD", .42)
    b.ezgi("devir", "D5 Eb5 F#5 A5 G5 F#5 Eb5 D5", ney, .24)
    b.akor("devir", "D3+A3+D4 | G2+D3+Bb3", pad, .20)
    b.akor("devir", "D3 A3 F#3 | G3 D3 Bb3", kanun, .20)
    b.ritim("devir", "D...T..kD...T.k.", .36)
    # 12-14: Hollanda mezadı
    b.ezgi("muzayede", "D5 C#5 D5 A4 F#4 A4 D5 E5 F#5 E5 D5 C#5", klavinet, .22, tut=.6)
    b.akor("muzayede", "D3+F#3 | A2+E3 | D3+A3", cekme, .30)
    b.ritim("muzayede", "K.h.S.h.K.h.S.hh", .36)
    b.ezgi("sogan", "D5 F#5 A5 D6 A5 F#5", celesta, .28)
    b.akor("sogan", "D3+A3+F#4 | G2+D3+B3", koro, .22)
    b.ezgi("ev", "D4 E4 F4 G4 A4 B4 C#5 D5 F#5 A5 D5 - F#5 - D5 -", pizz, .32)
    b.akor("ev", "D3+A3 | A2+E3 | D3+F#3 | D3+A3", cekme, .28)
    b.ritim("ev", "h.h.K.S.K.h.K.S.", .38)
    # 15-18: kelime
    b.ezgi("tulip", "D4 A4 D5 F#5 E5 D5 C#5 A4 B4 C#5 D5 E5 F#5 - A5 -", pirinc, .13, tut=.7)
    b.akor("tulip", "D3+F#3 | A2+E3 | B2+F#3 | A2+E3", cekme, .28)
    b.ritim("tulip", "K.h.S.h.K.h.S.hh", .36)
    b.ezgi("tulbent", "D5 Eb5 F#5 G5 A5 G5 F#5 Eb5 D5 F#5 A5 D6", kanun, .26)
    b.akor("tulbent", "D3+A3 | G2+D3 | D3+F#3+A3", ud, .28)
    b.ritim("tulbent", "D.kkT.k.D.k.T.kk", .40)
    b.ezgi("sarik", "D5 . F#5 . A5 . F#5 A5", marimba, .32)
    b.akor("sarik", "G2+D3 | A2+E3", cekme, .28)
    b.ritim("sarik", "K.h.K.h.", .34)
    b.ezgi("benzer", "D5 F#5 A5 D6 B5 G5 A5 F#5 G4 B4 D5 G5", laterna, .18, tut=.9)
    b.akor("benzer", "D3+A3 | G2+D3 | A2+E3 | G2+D3", cekme, .28)
    b.ritim("benzer", "K.h.S.h.K.h.S.h.", .36)
    return b.bitir()


def efekt(sure, kes, an):
    e = Efekt(sure, kes)
    # 1-2: yok yok, dekor devriliyor
    e.an("kanca", .06, boing(1.1), .28)
    for i in range(6):
        e.an("kanca", .20 + .19 * i, suz(gur(.10), 900, 5200) * np.hanning(int(.10 * SR)), .12, pan=.4 * (-1) ** i)
    e.an("degil", .0, gicirti(.30, 1.1), .16)
    e.an("degil", .28, gum(), .55)
    e.an("degil", .30, moloz(.5, 14, .5), .22)
    e.an("degil", .40, kagit_patlamasi(), .20)
    # 3-5
    e.an("yabani", .06, hirlama(.45), .30)
    e.an("yabani", .48, hirlama(.34, 1.35), .22)
    e.an("yabani", .20, ruzgar(.6), .14)
    e.an("asya", .0, geri_vurus(), .22)
    e.an("asya", .27, boing(1.5), .34)
    e.an("asya", .30, isilti(.4, 7), .20)
    for i in range(9):
        e.an("dag", .06 + .10 * i, baloncuk(1, .10, i, .9 + .10 * i), .26, pan=.6 * math.sin(2.1 * i))
    e.an("dag", .84, pat(), .30)
    e.an("dag", .60, mele(.45, 350), .20, pan=.4)
    # 6-8
    e.an("sultan", .28, koklama(.45), .22)
    e.an("sultan", .92, isilti(.5, 9), .22)
    e.an("sultan", 1.0, dum(70, .25), .22)
    e.an("sultan", 1.22, dum(70, .25), .18)
    e.an("istanbul", .02, marti_sesi(), .18, pan=-.4)
    e.an("istanbul", .40, vapur(.45), .16, pan=.3)
    for i in range(5):
        e.an("yol", .08 + .175 * i, boing(1.25 + .12 * i), .18, pan=.5 - .25 * i)
    e.an("yol", .96, zil(.7, .5), .24)
    e.an("yol", .98, kagit_patlamasi(), .20)
    # 9-11
    e.an("saray", .30, koklama(.35), .16, pan=-.4)
    e.an("saray", .62, koklama(.35), .16, pan=.4)
    for i in range(4):
        e.an("ferman", .17 + .155 * i, tuy_sesi(.15), .24)
        e.an("ferman", .22 + .155 * i, pat(), .14)
    e.an("ferman", .85, isilti(.35, 8), .24)
    for t0, p in ((.08, -.5), (.40, .5), (.76, -.2)):
        e.an("devir", t0, fisek_patlamasi(.6), .22, pan=p)
    e.an("devir", .20, isilti(.8, 8), .10)
    # 12-14
    e.an("muzayede", .0, kalabalik(1.1, 1.1), .20)
    for i in range(5):
        e.an("muzayede", .10 + .20 * i, altin(3, .18), .14, pan=.5 * (-1) ** i)
    e.an("sogan", .05, zil(.6, .3), .14)
    e.an("sogan", .22, isilti(.4, 8), .15)
    e.an("ev", .17, dum(60, .3), .45)
    e.an("ev", .22, gicirti(.40, .9), .16)
    e.an("ev", .30, kayan_duduk(.35, 420, 1200), .12)
    for i in range(7):
        e.an("ev", .64 + .085 * i, altin(4, .25), .18, pan=.6 * math.sin(1.7 * i))
    e.an("ev", .66, tokmak(), .30)
    # 15-18
    for i in range(5):
        e.an("tulip", .62 + .075 * i, tahta_tik(), .30, pan=-.4 + .2 * i)
    e.an("tulbent", .0, isilti(.4, 7), .16)
    e.an("tulbent", .55, boing(1.3), .16)
    for i in range(5):
        e.an("tulbent", .98 + .06 * i, tahta_tik(), .28, pan=-.4 + .2 * i)
    e.an("tulbent", .95, sihir(.55), .13)
    e.an("sarik", .30, pat(), .22)
    e.an("sarik", .32, zil(.4, .25), .08)
    e.an("benzer", .05, pat(), .34)
    e.an("benzer", .08, kagit_patlamasi(), .22)
    e.an("benzer", .30, boing(1.2), .16)
    e.an("benzer", .98, geri_vurus(), .14)
    e.an("benzer", 1.19, gum(), .34)
    return e.y


def hirlama(d=.4, k=1.0):
    """Kedi gibi çizgi film hırlaması."""
    t = zaman(d)
    f = 95 * k * (1 + .25 * np.sin(math.pi * t / d))
    p = TAU * np.cumsum(f) / SR
    y = np.sign(np.sin(p)) * .5 + np.sin(2 * p) * .4
    y = y * (.55 + .45 * np.sin(TAU * 27 * t)) + .35 * gur(d)
    return _son(suz(y, 180, 2600) * np.sin(math.pi * np.clip(t / d, 0, 1)) ** .6)


def koklama(d=.4):
    """Çiçek koklama: burundan derin nefes."""
    t = zaman(d)
    return _son(suz(gur(d), 1400, 5200) * (t / d) ** 1.6 * (1 - (t / d) ** 8))


def vapur(d=.5):
    """İstanbul vapuru düdüğü."""
    t = zaman(d)
    y = sum(np.sin(TAU * f * t + .3 * np.sin(TAU * 5 * t)) / (i + 1) ** .6 for i, f in enumerate((196, 247, 392, 494, 588)))
    return _son(y / 2.5 * np.minimum(1, t / .05) * np.minimum(1, (d - t) / .08))


def fisek_patlamasi(d=.6):
    """Uzaktan havai fişek."""
    t = zaman(d)
    c = np.random.default_rng(int(d * 1000)).random(len(t)) > .9965
    return _son(suz(gur(d), 160, 1500) * np.exp(-9 * t) * 1.2 + suz(c * gur(d) * 9, 1500, 7000) * np.exp(-3 * t) * (t > .08))


karistir = karistirici(muzik, efekt, .27, .55)
