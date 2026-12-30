"""Kelebek videosunun müziği ve efektleri: hafif vals gibi kanat çırpan flüt ve kanun, acı biber alarmı, dev ayak basışı, şeker çanları, uçak inişi, aşçı puanı, yumurta poplamaları, bitki yarışması, kıtır kıtır kemirme."""
from beste import *  # noqa: F401,F403
from beste import Beste, Efekt, _son, gur, karistirici, suz, zaman  # noqa: F401
from cilek_ses import mantar
import numpy as np


def cirpma(d=.9, hz_=9, g=1.0):
    """Kelebek kanadı: yumuşak pır pır."""
    t = zaman(d)
    return _son(suz(gur(d), 350, 2400) * (.5 + .5 * np.sin(TAU * hz_ * t)) ** 3 * np.sin(np.pi * t / d) ** .5 * g)


def kitir(g=1.0):
    """Tek lokma: çıtır yaprak ısırığı."""
    t = zaman(.10)
    x = suz(gur(.10), 1200, 7000) * np.exp(-45 * t)
    for k in (.018, .037, .055):
        j = int(k * SR)
        b = zaman(.012)
        x[j:j + len(b)] += .8 * np.sin(TAU * 2600 * b) * np.exp(-300 * b)
    return _son(x * g)


def pervane(d=.6):
    """Küçük pervaneli uçak: alçalan vızıltı."""
    t = zaman(d)
    f = 210 - 70 * t / d
    p = TAU * np.cumsum(f) / SR
    y = np.tanh(2 * np.sin(p)) * (.6 + .4 * np.sin(TAU * 27 * t))
    return _son(suz(y, 180, 2600) * np.minimum(1, t / .05) * .6)


def muzik(sure, kes):
    b = Beste(sure, kes)
    # 1-2
    b.ezgi("kanca", "D5 F#5 A5 D6 . C#6 B5 A5 F#5 G5 A5 -", flut, .24, tut=1.0)
    b.akor("kanca", "D3+A3+F#4 | G3+D4+B4 | A2+E3+C#4", kanun, .26)
    b.ritim("kanca", "K.h.hhS.h.hhK.S.", .32)
    b.ezgi("aci", "A5 A#5 A5 A#5 B5 C6 C#6 D6", pirinc, .15, tut=.5)
    b.akor("aci", "A2 A#2 B2 C3", bas, .30)
    b.ritim("aci", "K.SSSSSSKSSS", .38)
    # 3-5
    b.akor("ayak", "D2+A2 | D3+A3", bas, .30)
    b.ezgi("ayak", ". D4 F#4 A4", pizz, .30)
    b.ezgi("dil", "D5 B4 D5 G5 E5 D5 B4 A4", klarnet, .22, tut=.7)
    b.akor("dil", "G3+D4+B4 | A3+E4+C#5", kanun, .26)
    b.ritim("dil", "K.h.S.h.K.S.", .32)
    b.ezgi("alici", "A5 . . D6 . . F#6 . . A6 - . D6 F#6 A6 -", celesta, .28)
    b.akor("alici", "D3+A3+F#4 | B2+F#3+D4 | G3+D4+B4", pad, .22)
    b.ritim("alici", "K.h.S.h.K.h.S.h.", .30)
    # 6-9
    b.ezgi("secim", "F#5 A5 F#5 D5 . E5 G5 E5 C#5 .", marimba, .30)
    b.akor("secim", "D3+A3 | A2+E3", pizz, .28)
    b.ritim("secim", "x.y.x.y.x.y.", .28)
    b.ezgi("inis", "A5 G5 F#5 E5 D5 - D5 A5", flut, .22)
    b.akor("inis", "G3+D4+B4 | A3+E4+C#5 | D3+A3+F#4", kanun, .26)
    b.ritim("inis", "SSSSSSK.S.", .30)
    b.ezgi("once", "D5 . F#5 . A5 . F#5 .", pizz, .34)
    b.akor("once", "D3+A3 | G2+D3", bas, .28)
    b.ezgi("tadina", "B4 C#5 D5 - . . A5 D6 F#6 - - -", marimba, .30)
    b.akor("tadina", "G3+D4+B4 | A3+E4+C#5 | D3+A3+F#4", kanun, .28)
    b.ritim("tadina", "x.y.x.y.K.S.K.SS", .32)
    # 10-12
    b.ezgi("disi", "F#5 A5 D6 C#6 A5 F#5", flut, .24)
    b.akor("disi", "D3+A3+F#4 | B2+F#3+D4", kanun, .28)
    b.ritim("disi", "K.hhS.hh", .34)
    b.ezgi("yumurta", "D5 F#5 A5 D6 F#6 A6 F#6 D6", celesta, .26)
    b.akor("yumurta", "G3+D4+B4 | A3+E4+C#5", pizz, .28)
    b.ritim("yumurta", "K.h.S.h.K.S.", .32)
    b.ezgi("bitki", "D5 C#5 C5 B4 . E5 D#5 D5 C#5 . F#5 A5 D6 F#6 A6 -", marimba, .30)
    b.akor("bitki", "B2+F#3 | E3+B3 | A2+E3 | D3+A3+F#4", yayli, .22)
    b.ritim("bitki", "x.y.x.y.x.y.x.y.x.y.x.K.S.K.SSK.", .30)
    # 13-16
    b.akor("cikis", "A2+E3+C#4 | D3+A3+F#4", titrek, .20, )
    b.ezgi("cikis", "E5 E5 E5 E5 . A5 D6 F#6 A6 -", pizz, .30)
    b.ritim("cikis", "SSSSSSK.S.K.", .30)
    b.ezgi("ac", "D4 F#4 A4 F#4 D4 F#4 A4 C5 B4 A4", klavinet, .24, tut=.6)
    b.akor("ac", "D3 D3 G2 A2", bas, .32)
    b.ritim("ac", "K.SK.SK.SK.SKSSS", .42)
    b.ezgi("secer", "C5 B4 A#4 A4 . D5 F#5 A5 D6 -", klarnet, .22)
    b.akor("secer", "G2+D3 | A2+E3 | D3+A3+F#4", kanun, .28)
    b.ritim("secer", "K.h.S...K.hhS.hh", .34)
    b.ezgi("kirt", "D5 F#5 A5 F#5 G5 B5 D6 B5 A5 C#6 E6 C#6 D6 - - .", flut, .24)
    b.akor("kirt", "D3+A3+F#4 | G3+D4+B4 | A3+E4+C#5 | D3+A3+F#4", kanun, .28)
    b.ritim("kirt", "KhShKhShKhShKhS.", .36)
    return b.bitir()


def efekt(sure, kes, an):
    e = Efekt(sure, kes)
    # 1-2
    for i in range(6):
        e.an("kanca", .06 + .227 * i, ezilme(1.2, .16, 3 + i), .12, pan=.3 * (-1) ** i)
    e.an("kanca", .02, cirpma(1.3, 6), .08)
    e.an("aci", .15, boing(1.7), .22)
    e.an("aci", .18, buhar(.6, .5), .14)
    # 3-5
    e.an("ayak", .14, dum(70, .25), .40)
    e.an("ayak", .16, yaprak_sesi(), .14)
    e.an("dil", .05, ezilme(.9, .3, 5), .16, pan=-.4)
    e.an("dil", .60, ezilme(1.0, .3, 6), .12, pan=-.4)
    for i, (t0, f) in enumerate(((.22, 1175), (.62, 1480), (1.04, 1760))):
        e.an("alici", t0, can(f, .5), .16, pan=.5 * (i - 1))
        e.an("alici", t0 + .02, isilti(.3, 5), .08, pan=.5 * (i - 1))
    # 6-9
    e.an("secim", .0, cirpma(1.17, 9), .14)
    e.an("secim", .10, soru(), .08, pan=-.5)
    e.an("inis", .0, pervane(.62), .16, pan=-.3)
    e.an("inis", .62, pat(), .26)
    e.an("inis", .64, isilti(.35, 6), .10)
    for i in range(4):
        e.an("once", .04 + .213 * i, tahta_tik(), .20, pan=.35 * (-1) ** i)
    e.an("tadina", .20, ezilme(1.4, .14, 8), .10)
    e.an("tadina", .74, zil(.5, .5), .16)
    e.an("tadina", .76, kagit_patlamasi(), .16)
    # 10-12
    e.an("disi", .0, sihir(.6), .06)
    for i, t0 in enumerate((.06, .22, .38, .54, .62)):
        e.an("yumurta", t0, mantar(.85 + .14 * i), .15 + .02 * i, pan=(-.5, .5, 0, -.25, .3)[i])
    e.an("bitki", .22, polis_dudugu()[:int(.12 * SR)] * .6, .10)
    e.an("bitki", .22, raspberi(.22, 1.0, .5), .14)
    e.an("bitki", .84, raspberi(.22, .85, .5), .14)
    e.an("bitki", 1.44, zil(.5, .6), .13)
    e.an("bitki", 1.48, kagit_patlamasi(), .16)
    for t0 in (.44, 1.06):
        e.an("bitki", t0, cirpma(.36, 10), .16)
    # 13-16
    for i in range(6):
        e.an("cikis", .08 + .075 * i, tahta_tik(), .14, pan=.2 * (-1) ** i)
    e.an("cikis", .55, moloz(.25, 6, .5), .18)
    e.an("cikis", .57, mantar(1.1), .26)
    for i in range(7):
        e.an("ac", .02 + .1725 * i, metal(620, .08, .4), .12, pan=.4 * (-1) ** i)
        e.an("ac", .02 + .1725 * i, dum(110, .10), .12)
    e.an("secer", .0, suz(gur(.18), 600, 4000) * np.hanning(int(.18 * SR)), .12, pan=-.5)
    e.an("secer", .16, raspberi(.18, 1.1, .5), .12)
    e.an("secer", .46, geri_vurus()[:int(.25 * SR)], .10)
    e.an("secer", .70, sihir(.4), .07)
    for i in range(9):
        e.an("kirt", .06 + .1515 * i, kitir(), .26, pan=.15 * (-1) ** i)
    e.an("kirt", .0, cirpma(1.4, 7), .07, pan=.4)
    return e.y


karistir = karistirici(muzik, efekt, .27, .55)
