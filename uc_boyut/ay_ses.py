"""Ay videosunun müziği ve efektleri: hüzünlü teremin vedası, teleskop merakı, Ay'da zıplayan bas, lazer ve koşan ışık, zil çalan sonuç, yarış borusu."""
from beste import *  # noqa: F401,F403
from beste import Beste, Efekt, _son, gur, karistirici, suz, zaman  # noqa: F401
import numpy as np


def lazer_sesi(d=.5):
    """Çizgi film lazeri: hızla inen parlak ses ve arkasında vızıltı."""
    t = zaman(d)
    f = 420 + 2600 * np.exp(-13 * t)
    p = TAU * np.cumsum(f) / SR
    y = (np.sin(p) + .5 * np.sign(np.sin(p)) * .6) * np.exp(-4.5 * t) + .22 * np.sin(TAU * 220 * t) * np.sin(TAU * 31 * t) * np.exp(-3 * t)
    return _son(suz(y, 200, 6500) * .7)


def kos_sesi(n=5, d=.5):
    """Koşan küçük ayaklar: pıtı pıtı."""
    y = np.zeros(int((d + .06) * SR))
    for i in range(n):
        j = int(i * d / n * SR)
        t = zaman(.05)
        x = (np.sin(TAU * (900 + 160 * (i % 2)) * t) * np.exp(-90 * t) + .4 * suz(gur(.05), 1500, 6000) * np.exp(-120 * t))
        y[j:j + len(x)] += x
    return _son(y * .7)


def torpu_sesi(d=.12):
    """Tırnak törpüsü."""
    t = zaman(d)
    return _son(suz(gur(d), 2600, 8000) * np.sin(math.pi * t / d) ** .7)


def muzik(sure, kes):
    b = Beste(sure, kes)
    # 1-2: veda
    b.ezgi("kanca", "E5 - G5 F#5 E5 - B4 C5", teremin, .20)
    b.akor("kanca", "E3+B3+G4 | C3+G3+E4", pad, .22)
    b.ritim("kanca", "K...h...", .30)
    b.ezgi("ip", "B4 D5 E5 G5 E5 G5 A5 B5 A5 B5 D6 -", marimba, .32)
    b.akor("ip", "G2+D3 | C3+G3 | D3+A3", cekme, .30)
    b.ritim("ip", "K.hhS.hhK.SS", .36)
    # 3-6: ölçüm
    b.ezgi("bilim", "E4 F#4 G4 B4 A4 G4 F#4 B4", klarnet, .20)
    b.akor("bilim", "E3+B3 | A2+E3 | B2+F#3", pizz, .30)
    b.ritim("bilim", "x.y.x.y.", .30)
    b.ezgi("apollo", "G4 . B4 . D5 . G5 . F#5 D5", pirinc, .13, tut=.8)
    b.akor("apollo", "G2 D3 | C3 G3", bas, .30)
    b.akor("apollo", "G3+B3+D4 | C4+E4+G4", pad, .16)
    b.ritim("apollo", "K..hS..hK.SS", .34)
    b.ezgi("ayna", "D5 G5 B5 D6 B5 G5 A5 B5", celesta, .30)
    b.akor("ayna", "G2+D3+B3 | E3+B3+G4", koro, .20)
    b.ritim("ayna", "K...S...", .30)
    b.ezgi("olcum", "B4 D5 G5 D5 B4 D5 A5 -", marimba, .32)
    b.akor("olcum", "C3+G3 | D3+A3", cekme, .28)
    b.ritim("olcum", "K.hhS.hh", .34)
    # 7-10: lazer
    b.akor("lazer", "E3+B3+G4 | D3+A3+F#4", titrek, .22)
    b.ritim("lazer", "K.SS", .40)
    b.ezgi("gidis", "E4 G4 B4 E5 G5 B5 E6 B5 G5 E5 B4 G4", klavinet, .22, tut=.6)
    b.akor("gidis", "E3+B3 | C3+G3 | D3+A3 | E3+B3", bas, .28)
    b.ritim("gidis", "KhhhShhhKhhhShhh", .34)
    b.ezgi("mesafe", "G4 B4 D5 G5 A5 B5", flut, .24)
    b.akor("mesafe", "G2+D3+B3 | A2+E3+C4", yayli, .20)
    b.ritim("mesafe", "K.h.S.h.", .32)
    b.ezgi("milim", "E5 . F#5 . G5 . . . A5 . . . B5 D6 G6 -", pizz, .34)
    b.akor("milim", "C3+G3 | D3+A3 | E3+B3 | G2+D3", pad, .20)
    b.ritim("milim", "x.y.x.y.x.y.K.SS", .30)
    # 11-14: sonuç
    b.ritim("sonuc", "SSSSSSSS", .34)
    b.akor("sonuc", "D3+A3+C4+F#4", titrek, .22)
    b.ezgi("yilda", "G4 A4 B4 C5 D5 E5 F#5 G5", kanun, .26)
    b.akor("yilda", "G2+D3 | C3+G3 | D3+A3", cekme, .28)
    b.ritim("yilda", "K.h.S.h.K.SS", .34)
    b.ezgi("cm", "D5 G5 B5 D6 - B5 D6 G6 - - B5 D6", pirinc, .13, tut=.85)
    b.akor("cm", "G2+D3+B3 | C3+G3+E4 | G2+D3+B3", cekme, .30)
    b.ritim("cm", "K.S.K.SSK.h.", .38)
    b.ezgi("uzak", "B5 A5 G5 E5 F#5 - D5 E5 B4 -", teremin, .19)
    b.akor("uzak", "C3+G3+E4 | D3+A3+F#4 | G2+D3+B3", yayli, .22)
    # 15-17: tırnak
    b.ezgi("tirnak", "G4 G#4 A4 A#4 B4 C5 C#5 D5", klarnet, .20)
    b.akor("tirnak", "G2+D3 | G#2+D#3 | A2+E3 | D3+A3", pizz, .30)
    b.ritim("tirnak", "K.h.S.h.", .32)
    b.ezgi("yaris", "D5 D5 G5 . D5 D5 B5 -", pirinc, .14, tut=.6)
    b.akor("yaris", "G2 D3 G2 D3 | C3 G3 D3 A3", cekme, .30)
    b.ritim("yaris", "KhShKhShKhShKSSS", .36)
    b.ezgi("son", "G4 B4 D5 B4 G4 - F5 E5 - -", celesta, .28)
    b.akor("son", "G2+D3+B3 | E3+B3+G4", pizz, .26)
    b.ritim("son", "K.h.K.h.", .28)
    return b.bitir()


def efekt(sure, kes, an):
    e = Efekt(sure, kes)
    # 1-2
    e.an("kanca", .02, ruzgar(.8), .10)
    e.an("kanca", .55, sicrama(.35, .4), .10, pan=-.4)
    for i, t0 in enumerate((.10, .48, .86)):
        e.an("ip", t0, boing(1.1 + .22 * i), .20, pan=-.1 + .3 * i)
        e.an("ip", t0 - .04, gicirti(.12, 1.2 + .1 * i), .12)
        e.an("ip", t0 + .07, pat(), .14, pan=.2 * i)
    # 3-6
    e.an("bilim", .02, gicirti(.25, .8), .10, pan=.3)
    e.an("bilim", .56, soru(), .14)
    for i in range(3):
        e.an("apollo", .02 + .645 * i, puf(), .24, pan=.2)
        e.an("apollo", .04 + .645 * i, kayan_duduk(.40, 320, 640), .07)
    e.an("ayna", .22, dum(80, .25), .34)
    e.an("ayna", .30, isilti(.6, 10), .20)
    e.an("ayna", .38, zil(.5, .3), .10)
    e.an("olcum", .02, lazer_sesi(.4), .16, pan=-.4)
    e.an("olcum", .18, baloncuk(6, .6, 4, 1.6), .14)
    # 7-10
    e.an("lazer", .09, lazer_sesi(.5), .32)
    e.an("gidis", .06, kos_sesi(7, .52), .30, pan=-.2)
    e.an("gidis", .60, boing(1.8), .22, pan=.5)
    e.an("gidis", .66, kos_sesi(7, .50), .28, pan=.1)
    e.an("gidis", 1.18, calar_zil()[:int(.10 * SR)], .10)
    e.an("mesafe", .02, fermuar_sesi(.35), .20)
    e.an("mesafe", .22, roket()[:int(.70 * SR)] * np.linspace(1, 0, len(roket()[:int(.70 * SR)])), .08)
    e.an("milim", .62, tahta_tik(), .30)
    e.an("milim", .80, tahta_tik(), .20)
    e.an("milim", 1.06, pat(), .24)
    e.an("milim", 1.14, zil(.5, .4), .12)
    # 11-14
    e.an("sonuc", .20, yirtma(), .20)
    for i in range(11):
        e.an("yilda", .072 * (i + 1), kagit_patlamasi()[:int(.08 * SR)], .09, pan=.5 * (-1) ** i)
    e.an("cm", .04, kayan_duduk(.55, 300, 1300), .13)
    e.an("cm", .66, kagit_patlamasi(), .24)
    e.an("cm", .68, sihir(.6), .12)
    e.an("uzak", .0, ruzgar(1.2), .10)
    e.an("uzak", .30, hisirti(.25, .5), .10, pan=-.4)
    e.an("uzak", .80, hisirti(.25, .5), .10, pan=-.4)
    # 15-17
    e.an("tirnak", .12, gicirti(.75, 1.3), .12)
    e.an("tirnak", .12, kayan_duduk(.78, 260, 1100), .10)
    e.an("yaris", .0, parti_dudugu(.22, 1.1), .10)
    e.an("yaris", .12, suz(gur(.62), 500, 3800) * np.hanning(int(.62 * SR)), .20, pan=.2)
    e.an("yaris", .40, boing(1.5), .16)
    for i in range(5):
        e.an("son", .02 + .125 * i, torpu_sesi(.11), .20, pan=-.3)
    e.an("son", .66, boing(1.6), .24)
    e.an("son", .68, zil(.4, .3), .10)
    e.an("son", .90, ruzgar(.33), .10)
    return e.y


karistir = karistirici(muzik, efekt, .27, .55)
