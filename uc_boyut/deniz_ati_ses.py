"""'Denizatlarında yavruları erkekler doğurur' videosunun sesi: marimbalı, ukuleleli ada havası; keseye düşen yumurtalar, ninni, çalar saat, fışkıran yavrular."""
from beste import (Beste, Efekt, baloncuk, bas, boing, calar_zil, celesta, cik, dum, flut, gitar, gum, hisirti, hz, isilti, karistirici, kayan_duduk, kitap_gum, klarnet, marimba,
                   parti_dudugu, pat, ped, pirinc, pizz, puf, sihir, sicrama, titrek, yayli, yukselis, zil)

# deniz_ati.py'deki anlar
DOG, SIMGE, KAP, UY = 1.95, 1.30, 1.12, 1.10
HAFTA, KAS, DOGUM, FOTO = (.04, .52, 1.00), .78, (.05, .46, .87, 1.28), .62


def muzik(sure, kes):
    b = Beste(sure, kes)
    # açılış: ada havası, doğum anına kadar trampet
    o = DOG / b.boy("kanca")
    b.cal(gum(), kes["kanca"], .70)
    b.ezgi("kanca", "C4 E4 G4 . A4 G4 E4 . F4 A4 C5 . B4 D5", marimba, .40, bit=o, oda=.35)
    b.ezgi("kanca", "C3+G3 . E4+G4 . C3+G3 E4+G4 . E4+G4 F3+C4 . A4+C5 . G3+D4 B4", gitar, .20, bit=o, oda=.25)
    b.ezgi("kanca", "C2 . . G2 C2 . . G2 F2 . . C2 G2 .", bas, .46, bit=o, oda=.1)
    b.ritim("kanca", "K.hhA.hhK.SSSS", .70, 0, o)
    b.cal(yukselis(.50), kes["kanca"] + DOG - .50, .20)
    b.cal(gum(), kes["kanca"] + DOG, .60)
    b.cal(zil(1.5, .4), kes["kanca"] + DOG, .12, .6)
    b.ezgi("kanca", "C5 E5 G5 C6 . G5", marimba, .30, bas_=o, oda=.4)
    b.ezgi("kanca", "C2 . G2 C3 . G2", bas, .46, bas_=o, oda=.1)
    for i, k in enumerate(("C4", "E4", "G4", "C5")):
        b.cal(pirinc(hz(k), .42), kes["kanca"] + DOG, .11, .3 + .13 * i)
    b.ritim("kanca", "K.hKAh", .52, o)
    # anne: cilveli klarnet, vals gibi
    b.akor("dans", "A2 E3 C4", ped, .10)
    b.ezgi("dans", "E5 F5 E5 D#5 E5 A5", klarnet, .20, oda=.45)
    b.ezgi("dans", "A2 . E3+C4 A2 E3+C4 .", gitar, .24, oda=.3)
    b.ritim("dans", "K.hA.h", .60)
    # yumurtalar: damla damla marimba
    b.akor("yumurta", "D3 A3 F4 | G2 D3 B3", ped, .11)
    b.ezgi("yumurta", "D5 F5 A5 F5 D5 F5 B4 D5 G5 D5 B4 D5", marimba, .36, oda=.4)
    b.ezgi("yumurta", "D2 . . A2 . . G2 . . D3 . .", bas, .46, oda=.1)
    b.ritim("yumurta", "K.hhA.K.hhAA", .66)
    # kese kapanıyor
    o = KAP / b.boy("kese")
    b.akor("kese", "C3 G3 E4 | F3 A3 C4 | C3 G3 E4", ped, .11)
    b.ezgi("kese", "C5 . E5 . G5 . A5 .", pizz, .46, bit=o, oda=.4)
    b.ezgi("kese", "C2 . G2 . F2 . G2 .", bas, .46, bit=o, oda=.1)
    b.ritim("kese", "K.h.A.hh", .62, 0, o)
    b.cal(dum(82, .22), kes["kese"] + KAP + .08, .80)
    b.ezgi("kese", "G4 C5 E5 G5 C6", marimba, .40, bas_=o, oda=.4)
    b.ezgi("kese", "C2 . G2 . C3", bas, .44, bas_=o, oda=.1)
    # kesenin içi: müzik kutusu ninnisi
    b.akor("icerisi", "F3 C4 A4 | C3 G3 E4 | F3 C4 A4", ped, .15, .6)
    b.ezgi("icerisi", "C5 - A5 - G5 - E5 - F5 - C6 -", celesta, .30, oda=.7)
    b.ezgi("icerisi", "F3 C4 A4 C4 E3 C4 G4 C4 F3 C4 A4 C5", pizz, .28, oda=.5)
    b.ezgi("icerisi", "F2 - - - C2 - - - F2 - - -", bas, .40, oda=.2)
    b.ritim("icerisi", "B.....B.....", .50)
    b.cal(isilti(1.0, 18), kes["icerisi"] + UY, .22, .5)
    # haftalar: her hafta yarım ses yukarı
    b.ezgi("hafta", "C4 E4 G4 . . C#4 F4 G#4 . . D4 F#4 A4 D5 .", marimba, .40, oda=.35)
    b.ezgi("hafta", "C2 . G2 . . C#2 . G#2 . . D2 . A2 D3 .", bas, .48, oda=.1)
    for a, k in zip(HAFTA, (("C4", "E4", "G4"), ("C#4", "F4", "G#4"), ("D4", "F#4", "A4"))):
        for i, q in enumerate(k):
            b.cal(pirinc(hz(q), .24), kes["hafta"] + a, .15, .35 + .15 * i)
    b.ritim("hafta", "K.hA.K.hA.K.hAA", .72)
    # zamanı geldi: telaş
    o = KAS / b.boy("zaman")
    b.ezgi("zaman", "E3 F3 E3 F3 E3 F3", titrek, .26, bit=o, oda=.4)
    b.ritim("zaman", "BxBxBxBx", .70, 0, o)
    b.ezgi("zaman", "G3 G#3 A3 Bb3 B3 C4", yayli, .22, bas_=o, oda=.4)
    b.ezgi("zaman", "G2 G2 G2 G2 G2 G2", bas, .46, bas_=o, oda=.1)
    b.ritim("zaman", "SSSSSSSSSS", .52, o)
    b.cal(yukselis(.62), kes["zaman"] + b.boy("zaman") - .62, .24)
    # doğum: her fışkırmada tam takım
    b.cal(zil(1.8, .5), kes["dogum"] + DOGUM[0], .20, .6)
    for i, (a, k) in enumerate(zip(DOGUM, (("C4", "E4", "G4", "C5"), ("F4", "A4", "C5", "F5"), ("G4", "B4", "D5", "G5"), ("C5", "E5", "G5", "C6")))):
        b.cal(gum(), kes["dogum"] + a, .80)
        for j, q in enumerate(k):
            b.cal(pirinc(hz(q), .30), kes["dogum"] + a, .16, .3 + .13 * j)
    b.ezgi("dogum", "C5 E5 G5 F5 A5 C6 G5 B5 D6 C6 G5 E5", marimba, .38, oda=.4)
    b.ezgi("dogum", "C2 . G2 F2 . C3 G2 . D3 C2 G2 C3", bas, .48, oda=.1)
    b.ritim("dogum", "K.AK.AK.AKAA", .80)
    # boy boy babalar: pes, orta, tiz
    for a, k, g in ((.04, "G5", .40), (.24, "C5", .42), (.44, "C4", .50)):
        b.cal(marimba(hz(k), .7), kes["tur"] + a, g, .3 + a, .4)
    b.ezgi("tur", ". . . . G3 A3 B3 C4", klarnet, .22, oda=.4)
    b.ezgi("tur", "C2 . G2 . C2 . G2 B2", bas, .46, oda=.1)
    b.ritim("tur", "K.hKA.hA", .70)
    # 1000+
    b.cal(gum(), kes["bin"], .85)
    b.cal(zil(1.4, .5), kes["bin"], .18, .4)
    b.akor("bin", "C4 E4 G4 C5", yayli, .14)
    b.ezgi("bin", "C5 E5 G5 C6 G5 C6", marimba, .44, oda=.4)
    b.ezgi("bin", "C2 C3 C2 C3 G2 G2", bas, .50, oda=.1)
    b.ritim("bin", "KhAKhA", .86)
    # final: ada havası geri geliyor, başa bağlanıyor
    b.akor("son", "F3 C4 A4 | G3 D4 B4 | C3 G3 E4", ped, .11)
    b.ezgi("son", "A4 C5 F5 . D5 G5 . B4 C5 E5 G5 .", marimba, .40, oda=.35)
    b.ezgi("son", "F2 . C3 F2 G2 . D3 G2 C2 . G2 C3", bas, .48, oda=.1)
    b.ezgi("son", "F5 - - A5 G5 - - B5 C6 - - -", flut, .13, oda=.5)
    b.ritim("son", "K.hhA.hhK.AA", .74)
    b.cal(yukselis(.36), kes["son"] + b.boy("son") - .38, .18)
    return b.bitir()


def efekt(sure, kes, an):
    e = Efekt(sure, kes)
    # açılış: bakan yavru, kasılma, fışkırma
    e.an("kanca", .0, baloncuk(8, 1.0, 2), .22, .4)
    e.an("kanca", .32, pat(1.6), .26, .45)
    e.an("kanca", .62, cik(1.1), .10, .45)
    e.an("kanca", SIMGE, pat(1.2), .22, .25)
    e.an("kanca", DOG - .03, puf(), .22, .5)
    e.an("kanca", DOG - .04, kayan_duduk(.20, 700, 2200), .04, .5)
    for i in range(8):
        e.an("kanca", DOG + .06 + .07 * i, pat(1.2 + .10 * (i % 5)), .06, .2 + .08 * i)
    # anne
    e.an("dans", .0, hisirti(.40), .22, .4)
    e.an("dans", .22, pat(1.4), .20, .65)
    e.an("dans", .50, isilti(.35, 8), .08, .4)
    # yumurtalar
    for i in range(18):
        e.an("yumurta", .56 + .058 * i, pat(1.3 + .07 * (i % 6)), .08, .62)
    e.an("yumurta", .0, baloncuk(10, 1.4, 5), .16, .5)
    # kese
    for i in range(7):
        e.an("kese", .28 + .12 * i, pat(1.1 + .08 * i), .14, .5)
    e.an("kese", KAP, hisirti(.16), .24, .5)
    e.an("kese", KAP + .10, boing(1.5), .16, .5)
    e.an("kese", KAP + .10, isilti(.5, 12), .13, .5)
    # içerisi
    e.an("icerisi", .0, baloncuk(9, 1.6, 7, .8), .15, .5)
    for i in range(9):
        e.an("icerisi", UY + .035 * i, pat(1.3 + .08 * i), .12, .25 + .06 * i)
    e.an("icerisi", 1.42, cik(1.15), .10, .4)
    # haftalar
    for i, a in enumerate(HAFTA):
        e.an("hafta", a, boing(1.35 - .2 * i), .17, .65)
        if i:
            e.an("hafta", a, hisirti(.26), .26, .3)
    # zamanı geldi
    e.an("zaman", .0, calar_zil(.74), .10, .3)
    for i in range(3):
        e.an("zaman", KAS + .20 * i, kitap_gum(1.3), .26, .6)
    # doğum
    for i, a in enumerate(DOGUM):
        e.an("dogum", a, puf(), .30, .55)
        e.an("dogum", a, baloncuk(8, .5, 10 + i, 1.2), .16, .5)
        for j in range(4):
            e.an("dogum", a + .08 + .07 * j, pat(1.2 + .12 * j + .05 * i), .13, .2 + .15 * j)
    e.an("dogum", 1.62, cik(1.2), .10, .3)
    # boy boy
    for i, a in enumerate((.04, .24, .44)):
        e.an("tur", a, boing(1.7 - .4 * i), .16, .25 + .25 * i)
    # 1000+
    e.an("bin", .0, sihir(.6), .09, .5)
    e.an("bin", .0, kitap_gum(1.0), .24, .5)
    e.an("bin", .10, parti_dudugu(.40, 440), .035, .3)
    # aile fotoğrafı
    for i, a in enumerate((.14, .34)):
        e.an("son", a, cik(1.0 + .15 * i), .09, .3 + .4 * i)
    e.an("son", FOTO, pat(1.7), .28, .45)
    e.an("son", FOTO, isilti(.5, 10), .13, .5)
    e.an("son", e.boy("son") - .42, sicrama(.42), .20, .5)
    return e.y


karistir = karistirici(muzik, efekt, .27, .55)
