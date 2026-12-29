"""'Kutup ayısı beyaz değil' videosunun sesi: çanlı, pizzicatolu muzip kış havası; fermuar, pipet, flaş, tipi, termal kamera bipleri."""
from beste import (SR, TAU, Beste, Efekt, R, alkis, bas, boing, can, celesta, fermuar_sesi, flas, flut, gicirti, gitar, gum, hisirti, hz, hupletme, isilti, karistirici, kitap_gum, klarnet, marimba, pat,
                   ped, pirinc, pizz, puf, ruzgar, sihir, sonar, soru, teremin, titrek, titreme, yayli, yukselis, zil)

VUR, CEK, F1, F2, A0, A1 = 1.10, .46, .28, 1.02, .36, 1.22                     # kutup_ayisi.py'deki anlar


def muzik(sure, kes):
    b = Beste(sure, kes)
    # açılış: çanlar, parmak ucunda bas
    b.cal(gum(), kes["kanca"], .55)
    b.akor("kanca", "C3 G3 E4 *1.1 | F#2 C3 Eb4 A4 *.72", ped, .13)
    b.ezgi("kanca", "G5 E5 C5 E5 G5 A5 G5 E5", celesta, .24, bit=VUR / b.boy("kanca"))
    b.ezgi("kanca", "C3 . G3 . C3 . G3 .", pizz, .46, bit=VUR / b.boy("kanca"), oda=.3)
    b.ritim("kanca", "K.hhK.hh", .62, 0, VUR / b.boy("kanca"))
    for i, k in enumerate(("F#3", "C4", "Eb4", "A4")):
        b.cal(pirinc(hz(k), .55), kes["kanca"] + VUR, .16, .3 + .12 * i)
    # tüy: gerilen tel, kopunca pat
    o = CEK / b.boy("tuy")
    b.ezgi("tuy", "E4 F4 F#4 G4", yayli, .26, bit=o, oda=.4)
    b.akor("tuy", "C3 G3 E4", ped, .11)
    b.ezgi("tuy", "C6 . G5 E5", pizz, .42, bas_=o, oda=.4)
    # pipet: baloncuklu marimba
    b.akor("bos", "F2 C3 A3", ped, .11)
    b.ezgi("bos", "F4 A4 C5 F5 A5 C6 . A5", marimba, .34, oda=.4)
    b.ezgi("bos", "F2 . C3 . F2 . C3 .", bas, .42, oda=.15)
    b.ritim("bos", "K.h.A.h.", .66)
    # ışık: parlak arpej
    b.akor("isik", "G2 D3 B3 | A2 E3 C#4", ped, .12)
    b.ezgi("isik", "G4 B4 D5 G5 B5 D6 G5 B5 A4 C#5 E5 A5 C#6 E6 A5 C#6", celesta, .22, gez=.8)
    b.ezgi("isik", "G3 D4 G3 D4 A3 E4 A3 E4", pizz, .40, oda=.3)
    # poz: çalımlı yürüyüş
    b.akor("bize", "C3 E3 G3 B3 | A2 C3 E3 G3 | D3 F3 A3 C4", ped, .11)
    b.ezgi("bize", "C3 E3 G3 A3 A2 C3 E3 G3 D3 F3 A3 B3", bas, .46, oda=.15)
    b.ezgi("bize", ". G4 . E4 . G4 A4 . . F4 A4 B4", klarnet, .17, oda=.5)
    b.ritim("bize", "K.A.K.A.K.AA", .72)
    # fermuar: gizemli, yükselen
    b.akor("fermuar", "A2 E3 C4 | A2 F3 C4 D4", ped, .13)
    b.ezgi("fermuar", "A3 . C4 . E4 . G#4 A4 B4 C5", pizz, .46, oda=.4)
    b.ezgi("fermuar", "A2 - - - E2 - - -", bas, .40, oda=.2)
    b.cal(yukselis(.75), kes["siyah"] - .74, .20)
    # simsiyah: ta-daa, kıs kıs gülen klarnet
    b.cal(gum(), kes["siyah"], .80)
    b.cal(zil(1.6, .5), kes["siyah"], .26, .5)
    for i, k in enumerate(("A2", "E3", "A3", "C4", "E4")):
        b.cal(pirinc(hz(k), .40), kes["siyah"], .17, .3 + .1 * i)
    b.ezgi("siyah", ". . . . E4 D#4 E4 C4 A3 .", klarnet, .20, oda=.4)
    b.ezgi("siyah", ". . . . A2 . E2 . A2 .", bas, .42, oda=.15)
    # güneşlenme: ada havası, gitar ve çelik davul gibi marimba
    b.akor("gunes", "C3 G3 E4 | F2 C3 A3", ped, .10)
    b.ezgi("gunes", "G4 E5 . D5 E5 . G5 E5 F5 . A5 G5 . F5 E5 D5", marimba, .36, oda=.4)
    b.ezgi("gunes", "C3 G3+E4 . G3+E4 F2 A3+C4 . A3+C4", gitar, .40, oda=.3)
    b.ezgi("gunes", "C2 . . C2 . E2 F2 . . F2 . G2", bas, .42, oda=.15)
    b.ritim("gunes", "KhhhAhhKhhKhAhhh", .68)
    # ısı: yükselen dizi
    b.akor("emme", "D3 A3 F4 | E3 B3 G4 | F3 C4 A4 | G3 D4 B4", ped, .13)
    b.ezgi("emme", "D4 F4 A4 E4 G4 B4 F4 A4 C5 G4 B4 D5", pizz, .42, oda=.4)
    b.ezgi("emme", "D5 - - E5 - - F5 - - G5 - -", flut, .16, oda=.6)
    b.ezgi("emme", "D2 . D2 E2 . E2 F2 . F2 G2 . G2", bas, .42, oda=.15)
    b.ritim("emme", "K.hK.hK.hKhA", .66)
    # tipi: ürperen yaylılar üstünde aldırmaz ıslık gibi flüt
    b.akor("soguk", "C3 G3 Eb4 | Ab2 Eb3 C4", titrek, .15)
    b.ezgi("soguk", "C5 . E5 G5 . E5 A5 G5 . E5 F5 D5", flut, .18, oda=.6)
    b.ezgi("soguk", "C3 . . G2 . . Ab2 . . G2 . .", pizz, .42, oda=.3)
    # termal: elektronik nabız
    b.akor("termal", "D3 A3 C4", ped, .12)
    b.ezgi("termal", "D2 D2 A2 D2 C3 D2 A2 D2", bas, .46, oda=.15)
    b.ritim("termal", "K.h.K.h.", .74)
    # ayı nerede: teremin ve parmak ucu
    a = 1 - .42 / b.boy("son")
    b.akor("son", "D3 Ab3 C4 F4 *.80 | G2 D3 F3 B3 *.20", ped, .13)
    b.ezgi("son", "D3 . F3 . Ab3 . F3 . D3 . B2 .", pizz, .46, bit=a, oda=.4)
    b.ezgi("son", ". D5 . Ab4 . B4 . D5 . F5 . .", klarnet, .14, bit=a, oda=.6)
    b.ritim("son", "x.y.x.y.x.y.", .85, 0, a)
    b.cal(yukselis(.40), kes["son"] + b.boy("son") - .44, .24)
    for i, k in enumerate(("G2", "D3", "G3", "B3", "F4")):
        b.cal(pirinc(hz(k), .30), kes["son"] + b.boy("son") - .30, .17, .3 + .1 * i)
    return b.bitir()


def efekt(sure, kes, an):
    e = Efekt(sure, kes)
    # açılış
    e.an("kanca", .0, hisirti(.34), .34, .5)
    e.an("kanca", VUR, kitap_gum(1.1), .74, .5)
    e.an("kanca", VUR + .03, boing(.8), .18, .5)
    # tüy
    e.an("tuy", .06, gicirti(.38, 1.6), .13, .5)
    e.an("tuy", CEK, pat(1.8), .52, .5)
    e.an("tuy", CEK + .05, hisirti(.24), .22, .5)
    # pipet
    e.an("bos", .06, hupletme(.40), .20, .5)
    # ışık
    e.an("isik", .0, isilti(1.0, 26), .12, .5)
    # fotoğraf
    for f in (F1, F2):
        e.an("bize", f, flas(), .42, .3)
    e.an("bize", F2 + .12, isilti(.5, 12), .10, .6)
    # fermuar
    e.an("fermuar", A0, fermuar_sesi(A1 - A0), .34, .5)
    # simsiyah
    e.an("siyah", .0, kitap_gum(.8), .45, .5)
    e.an("siyah", .34, titreme(.6), .10, .6)
    # güneş
    e.an("gunes", .0, isilti(.7, 10), .09, .6)
    e.an("gunes", .75, can(1.9), .10, .6)
    # ısı
    e.an("emme", .1, isilti(1.4, 18), .10, .4)
    # tipi
    e.an("soguk", .0, ruzgar(e.boy("soguk")), .20, .5)
    e.an("soguk", .15, titreme(1.3), .13, .3)
    # termal
    for i in range(3):
        e.an("termal", .06 + .30 * i, sonar(1450, .16), .16, .6)
    # ayı nerede
    for i in range(3):
        e.an("son", .10 + .16 * i, soru(.9 + .12 * i), .18, .3 + .2 * i)
    e.an("son", .42, pat(1.5), .14, .5)
    e.an("son", .98, pat(1.7), .14, .5)
    e.an("son", 1.12, pat(1.9), .14, .5)
    e.an("son", e.boy("son") - .42, hisirti(.42), .44, .5)
    return e.y


karistir = karistirici(muzik, efekt, .27, .55)
