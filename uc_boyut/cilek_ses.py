"""Çilek videosunun müziği ve efektleri: manav şenliği (gitar, marimba, klarnet), nokta yürüyüşü, bebek tohuma ninni, sayaç, polisiye klarnet, uzayan burun, muzun sahnesi."""
from beste import *  # noqa: F401,F403
from beste import Beste, Efekt, _son, gur, karistirici, suz, zaman  # noqa: F401
import numpy as np


def mantar(f=1.0):
    """Şişe mantarı gibi 'pop'."""
    t = zaman(.12)
    f_ = (420 + 900 * np.exp(-60 * t)) * f
    return _son((np.sin(TAU * np.cumsum(f_) / SR) * np.exp(-38 * t) + .3 * suz(gur(.12), 900, 5000) * np.exp(-150 * t)) * .9)


def sayac_tik(d=.55, n=16):
    """Hızlanarak çevrilen sayaç."""
    y = np.zeros(int((d + .05) * SR))
    for i in range(n):
        j = int((i / n) ** .8 * d * SR)
        t = zaman(.03)
        x = np.sin(TAU * (1500 + 70 * i) * t) * np.exp(-140 * t)
        y[j:j + len(x)] += x
    return _son(y * .6)


def muzik(sure, kes):
    b = Beste(sure, kes)
    # 1-2: merak ve yürüyüş
    b.ezgi("kanca", "G4 C5 E5 G5 . F5 D5 B4", marimba, .34)
    b.akor("kanca", "C3+G3+E4 | C3+G3+E4 | G2+D3+B3", gitar, .28)
    b.ritim("kanca", "K.h.S.hhK.h.S...", .34)
    b.ezgi("protesto", "C5 C5 G4 . C5 C5 E5 -", pirinc, .15, tut=.6)
    b.akor("protesto", "C3 G2 C3 G2", bas, .32)
    b.ritim("protesto", "K.SSK.SSK.SSKSSS", .40)
    # 3-5: minik meyve
    b.ezgi("biri", "C5 E5 G5 C6", marimba, .32)
    b.akor("biri", "F3+C4+A4 | G3+D4+B4", gitar, .26)
    b.ezgi("icinde", "E5 G5 C6 B5 G5 E5", celesta, .28)
    b.akor("icinde", "C3+G3+E4 | A2+E3+C4", pad, .22)
    b.ezgi("ayri", "G4 C5 E5 G5 - E5 G5 C6 - . G5 C6 E6 - - -", pirinc, .14, tut=.85)
    b.akor("ayri", "C3+G3+E4 | F3+C4+A4 | G3+D4+B4 | C3+G3+E4", gitar, .28)
    b.ritim("ayri", "K..hS..hK..hS.K.K.h.S.h.", .36)
    # 6-8: sayım
    b.ezgi("kac", "E4 G4 E4 A4 F4 A4 G4 B4", klarnet, .22, tut=.7)
    b.akor("kac", "C3+G3 | F2+C3 | G2+D3", pizz, .30)
    b.ritim("kac", "x.y.x.y.x.y.", .30)
    b.ezgi("say", "C5 D5 E5 F5 G5 A5 B5 C6 D6 E6 G6 -", marimba, .30)
    b.akor("say", "C3+G3 | G2+D3", titrek, .22)
    b.ritim("say", "SSSSSSSSK...", .34)
    b.ezgi("ordu", "G5 G5 A5 B5 C6 - G5 C6 E6 -", pirinc, .13, tut=.8)
    b.akor("ordu", "C3+G3+E4 | F3+C4+A4 | G3+D4+B4", gitar, .28)
    b.ritim("ordu", "KhShKhShKhShKSSS", .38)
    # 9-11: kırmızı kısım
    b.akor("yeriz", "A2+E3+C4 | G#2+D3+B3", titrek, .24)
    b.ritim("yeriz", "K.K.K.SS", .34)
    b.ezgi("kirmizi", "E5 . G5 C6 . B5 G5 .", marimba, .32)
    b.akor("kirmizi", "C3+G3+E4 | E3+B3+G4", gitar, .28)
    b.ritim("kirmizi", "K.h.S.h.", .32)
    b.ezgi("cicek", "C4 E4 F4 A4 G4 B4 C5 D5 E5 G5 C6 -", flut, .24, tut=1.05)
    b.akor("cicek", "F3+C4+A4 | G3+D4+B4 | C3+G3+E4", yayli, .22)
    b.ritim("cicek", "h.h.h.h.h.h.K.SS", .24)
    # 12-14: polisiye
    b.ezgi("supheli", "A4 - G#4 A4 C5 - B4 -", klarnet, .24)
    b.akor("supheli", "A2 E3 G#2 E3", bas, .30)
    b.ritim("supheli", "h.hhh.hh", .30)
    b.ezgi("bilim", "E5 D5 C5 B4 C5 E5", pizz, .30)
    b.akor("bilim", "A2+E3 | E3+B3", pad, .18)
    b.ritim("bilim", "x.y.x.y.", .28)
    b.ezgi("burun", "C5 E5 . . D5 F5 . . E5 G5 B5 - . . . .", klavinet, .24, tut=.7)
    b.akor("burun", "C3+G3 | G2+D3 | C3+G3 | F#2+C3", pizz, .30)
    b.ritim("burun", "K.h.S.h.K.h.S...", .32)
    # 15-17: muzun sahnesi
    b.ritim("ilginc", "SSSSSSSSSSSS", .28)
    b.akor("ilginc", "G2+D3+F3+B3", titrek, .24)
    b.ezgi("muz", "C5 . E5 G5 . A5 G5 E5 F5 . D5 .", pirinc, .16, tut=.6)
    b.akor("muz", "C3 C3 G2 A2 F2 G2", bas, .32)
    b.ritim("muz", "K.hAK.hAKKhA", .40)
    b.ezgi("uzumsu", "G5 E5 C5 E5 G5 C6 - A5 F5 A5 C6 B5 D6 C6 - .", marimba, .32)
    b.akor("uzumsu", "C3+G3+E4 | F3+C4+A4 | G3+D4+B4 | C3+G3+E4", gitar, .30)
    b.ritim("uzumsu", "K.hhS.hhK.hhS.K.", .38)
    return b.bitir()


def efekt(sure, kes, an):
    e = Efekt(sure, kes)
    # 1-2
    e.an("kanca", .02, boing(1.2), .22)
    e.an("kanca", .60, soru(), .12, pan=.4)
    e.an("protesto", .0, kalabalik(1.05, 1.3), .16)
    e.an("protesto", .10, islik(), .08, pan=-.5)
    # 3-5
    e.an("biri", .02, mantar(1.0), .34)
    e.an("biri", .26, pat(), .20)
    e.an("icinde", .02, gicirti(.25, 1.1), .16)
    e.an("icinde", .08, isilti(.7, 9), .11)
    e.an("ayri", .0, kayan_duduk(.30, 380, 900), .12)
    e.an("ayri", .33, pat(), .28)
    e.an("ayri", .80, kagit_patlamasi(), .24)
    e.an("ayri", .82, sihir(.6), .12)
    # 6-8
    for i in range(6):
        e.an("kac", .04 + .17 * i, tahta_tik(), .16, pan=.4 * (-1) ** i)
    e.an("say", .02, sayac_tik(.52), .22)
    e.an("say", .56, zil(.35, .5), .16)
    e.an("ordu", .0, kalabalik(1.1, 1.2), .20)
    e.an("ordu", .0, hisirti(1.0, .4), .08)
    # 9-11
    e.an("yeriz", .02, titreme()[:int(.6 * SR)], .10, pan=.4)
    e.an("kirmizi", .0, suz(gur(.16), 1200, 7000) * np.hanning(int(.16 * SR)), .20)
    e.an("kirmizi", .10, sicrama(.35, .4), .18)
    e.an("cicek", .02, kayan_duduk(.20, 500, 900), .06)
    e.an("cicek", .24, kayan_duduk(.88, 240, 720), .07)
    for i in range(4):
        e.an("cicek", .52 + .11 * i, yaprak_sesi(), .10, pan=.3 * (-1) ** i)
    e.an("cicek", 1.12, sihir(.5), .16)
    # 12-14
    e.an("supheli", .64, flas(), .26)
    e.an("bilim", .30, zil(.4, .4), .12)
    for i, (t0, f) in enumerate(((.10, 1.0), (.52, 1.2), (.98, 1.45))):
        e.an("burun", t0, kayan_duduk(.24, 330 * f, 760 * f), .16, pan=.1 + .2 * i)
        e.an("burun", t0 + .20, boing(1.3 * f), .12, pan=.2 * i)
    # 15-17
    e.an("ilginc", .10, soru(), .14)
    e.an("ilginc", .02, hisirti(.5, .4), .10, pan=.3)
    e.an("muz", .0, suz(gur(.3), 400, 3000) * np.hanning(int(.3 * SR)), .20)
    e.an("muz", .24, kalabalik(.9, 1.2), .16)
    e.an("muz", .46, isilti(.4, 6), .14)
    e.an("uzumsu", .26, kagit_patlamasi(), .17)
    e.an("uzumsu", .30, sihir(.5), .06)
    e.an("uzumsu", .98, boing(1.7), .16, pan=-.5)
    return e.y


karistir = karistirici(muzik, efekt, .27, .55)
