"""'Everest okyanusun dibinde kaybolur' videosunun sesi: batan dağın düşüşü, karanlık dip, zirve fanfarı, vinç, baloncuklu şaka, basınç gerilimi, denizaltı sonarı."""
from beste import (Beste, Efekt, balina_sesi, baloncuk, bas, boing, can, cark, celesta, ezilme, geri_vurus, gicirti, gum, hisirti, hz, isilti, kalabalik, karistirici, kayan_duduk, kitap_gum,
                   klarnet, koro, marimba, pat, ped, pirinc, pizz, ruzgar, sicrama, sihir, sonar, tahta_tik, teremin, tokmak, yayli, yukselis, zil)

BATIS, RAPTIYE, CARPMA, SERIT, BAYRAK = 1.40, .50, .47, .80, .42            # mariana.py'deki anlar
IKI_KM, EZ, YIGIN, INIS, GOR = 1.16, (.46, .92, 1.36, 1.74), .456, .30, 1.30


def muzik(sure, kes):
    b = Beste(sure, kes)
    # batan dağ: re minör, ağır pirinç; tepe kaybolunca inen ezgi
    o = BATIS / b.boy("batis")
    b.cal(gum(), kes["batis"], .70)
    b.cal(zil(1.8, .5), kes["batis"], .22, .4)
    b.akor("batis", "D3 A3 F4 *.7 | Bb2 F3 D4 *.7 | A2 E3 C#4 *.93", ped, .15)
    for i, k in enumerate(("D3", "A3", "D4", "F4")):
        b.cal(pirinc(hz(k), .62), kes["batis"], .15, .3 + .12 * i)
    for i, k in enumerate(("Bb2", "F3", "Bb3", "D4")):
        b.cal(pirinc(hz(k), .60), kes["batis"] + .70, .14, .3 + .12 * i)
    b.ezgi("batis", "D4 F4 A4 D5 Bb4 F4 D4 Bb3", yayli, .28, bit=o, oda=.4)
    b.ritim("batis", "K..SK.SS", .85, 0, o)
    b.cal(gum(), kes["batis"] + BATIS, .62)
    b.ezgi("batis", "A5 G5 E5 C#5 A4 G4 E4 C#4", marimba, .30, bas_=o)
    b.ezgi("batis", "A2 . . E2 . .", pizz, .46, bas_=o, oda=.3)
    # küre: merak
    b.akor("kure", "D3 A3 F#4 *.5 | G2 D3 B3 *.67", ped, .14)
    b.ezgi("kure", "D5 F#5 A5 C#6 E6 F#6", celesta, .22, bit=RAPTIYE / b.boy("kure"))
    b.ezgi("kure", "G4 B4 D5 G5", marimba, .32, bas_=RAPTIYE / b.boy("kure"))
    b.ezgi("kure", "D3 A3 G2 D3", pizz, .44, oda=.3)
    b.ritim("kure", "K.hhA.hh", .80)
    # çukur: basamak basamak iniş
    b.akor("cukur", "C3 G3 Eb4 | Ab2 Eb3 C4", ped, .14)
    b.ezgi("cukur", "G4 F4 Eb4 D4 C4 Bb3 Ab3 G3", pizz, .44, oda=.4)
    b.ezgi("cukur", "G5 . Eb5 . C5 . Ab4 .", celesta, .20)
    b.ritim("cukur", "h.h.h.h.", .8)
    # dip: karanlık, çarpma, şaşkın balık
    o = CARPMA / b.boy("dip")
    b.akor("dip", "D2 A2 D3 *.47 | D2 A2 F3 Bb3 *1.5", ped, .16)
    b.cal(gum(), kes["dip"] + CARPMA, .72)
    b.ezgi("dip", "D2 . F2 . E2 . Eb2 D2", bas, .46, bas_=o, oda=.2)
    b.ezgi("dip", ". . Bb3 A3 . Ab3 G3 .", klarnet, .13, bas_=o, gez=.1)
    b.ritim("dip", "B...x.y.x.y.", .85, o, 1)
    # Everest: aydınlık, tırmanan yaylılar
    b.cal(yukselis(.6), kes["dag"] - .45, .16)
    b.akor("dag", "D3 A3 F#4 | G2 D3 B3", ped, .15)
    b.ezgi("dag", "D4 E4 F#4 A4 B4 D5 E5 F#5 A5 B5 D6 F#6", yayli, .28, oda=.4)
    b.ezgi("dag", "D3 . A3 . G2 . D3 .", pizz, .42, oda=.3)
    b.ritim("dag", "K.S.K.SS", .72)
    # zirve: bayrak dikilince fanfar
    o = BAYRAK / b.boy("zirve")
    b.ritim("zirve", "SSSSSSSS", .50, 0, o)
    b.cal(gum(), kes["zirve"] + BAYRAK, .70)
    b.cal(zil(2.2, .5), kes["zirve"] + BAYRAK, .30, .5)
    b.akor("zirve", "A2 E3 C#4 *.42 | D3 A3 F#4 *1.0 | G2 D3 B3 *.55 | A2 E3 C#4 *.55", ped, .16)
    b.akor("zirve", "A3 C#4 E4 *.42 | A3 D4 F#4 *1.0 | B3 D4 G4 *.55 | A3 C#4 E4 *.55", koro, .12)
    b.ezgi("zirve", "D4 F#4 A4 D5 - - B4 - D5 C#5 - E5", pirinc, .15, bas_=o, oda=.8, gez=.1)
    b.ezgi("zirve", "D5 F#5 A5 D6 A5 F#5 G5 B5 D6 A5 C#6 E6", celesta, .18, bas_=o)
    b.ritim("zirve", "K.hhA.hhK.hhA.hhK.AA", .80, o, 1)
    # vinç: mekanik iniş
    b.akor("indir", "D3 A3 F4 | C3 G3 E4", ped, .14)
    b.ezgi("indir", "D4 C4 Bb3 A3 G3 F3 E3 D3", pizz, .46, oda=.3)
    b.ezgi("indir", "F5 . E5 . D5 . C5 .", marimba, .26)
    b.ritim("indir", "K.h.A.h.", .82)
    # kesit: ölçü, "2 km"
    o = IKI_KM / b.boy("kesit")
    b.akor("kesit", "Bb2 F3 D4 *1.16 | C3 G3 E4 *.71", ped, .14)
    b.ezgi("kesit", "Bb3 D4 F4 Bb4 D5 F5", pizz, .42, bit=o, oda=.4)
    b.ezgi("kesit", "F5 . D5 . Bb5 . F5 .", celesta, .20, bit=o)
    b.ezgi("kesit", "C5 E5 G5 C6", marimba, .34, bas_=o)
    b.ritim("kesit", "h.hhA.hhK.AA", .75)
    # dalgıç dağcı: şaşkın klarnet
    b.akor("dalgic", "F2 C3 A3 | E2 B2 G#3", ped, .13)
    b.ezgi("dalgic", "F2 . A2 . E2 . B2 .", pizz, .46, oda=.3)
    b.ezgi("dalgic", "A4 . C5 A4 G#4 . E4 .", klarnet, .13, gez=.1)
    b.ezgi("dalgic", "F5 A5 C6 . E5 G#5 B5 .", celesta, .18)
    b.ritim("dalgic", "h.hhA.hh", .75)
    # basınç: yarım ses yarım ses gerilen motif
    b.akor("basinc", "A2 E3 C4 *.46 | Bb2 F3 Db4 *.46 | B2 F#3 D4 *.44 | C3 G3 Eb4 *.38 | C#3 G#3 E4 *.46", ped, .15)
    b.ezgi("basinc", "A3 C4 E4 C4 Bb3 Db4 F4 Db4 B3 D4 F#4 D4 C4 Eb4 G4 Eb4 C#4 E4 G#4 E4", yayli, .28, oda=.3)
    b.ezgi("basinc", "A2 . Bb2 . B2 . C3 . C#3 .", pizz, .46, oda=.25)
    b.ritim("basinc", "K.h.K.h.K.h.K.h.KSSS", .85)
    b.cal(yukselis(1.0), kes["basinc"] + b.boy("basinc") - .95, .20)
    # bin küp: tırmanan ksilofon, çarpma
    o = YIGIN / b.boy("bin")
    b.ezgi("bin", "D4 E4 F4 G4 A4 B4 C#5 D5 E5 F5", marimba, .36, bit=o)
    t = kes["bin"] + YIGIN
    b.cal(gum(), t, .85)
    b.cal(zil(1.8, .5), t, .28, .5)
    for i, k in enumerate(("D3", "A3", "D4", "F#4", "A4")):
        b.cal(pirinc(hz(k), .80), t, .15, .3 + .1 * i)
    b.akor("bin", "A2 E3 C#4 *.456 | D3 A3 F#4 *1.17", ped, .15)
    b.ezgi("bin", "D3 A3 D4 A3 F#3 A3 D3 A2", pizz, .42, bas_=o, oda=.3)
    b.ritim("bin", "K.hhA.hhAA", .82, o, 1)
    # iniş: derin bas ve sonar
    b.akor("inis", "B2 F#3 D4 | G2 D3 B3", ped, .15)
    b.ezgi("inis", "B2 . F#3 . G2 . D3 .", bas, .44, oda=.2)
    b.ezgi("inis", "F#5 . D5 B4 . D5 G5 .", celesta, .18)
    b.cal(teremin(hz("F#4"), 1.1, a=hz("B4")), kes["inis"] + .1, .08, .6)
    b.ritim("inis", "h.h.A.h.", .72)
    # 1960: varış sevinci, sonra camdaki balık
    o, q = INIS / b.boy("ilk"), GOR / b.boy("ilk")
    b.cal(gum(), kes["ilk"] + INIS, .66)
    b.cal(zil(1.8, .5), kes["ilk"] + INIS, .24, .5)
    b.akor("ilk", "A2 E3 C#4 *.30 | D3 A3 F#4 *.55 | G2 D3 B3 *.45 | Bb2 E3 G3 C#4 *1.2", ped, .15)
    b.ezgi("ilk", "D5 F#5 A5 D6 B5 G5 D5 G5", marimba, .32, bas_=o, bit=q)
    b.ezgi("ilk", "A4 - D5 - B4 - G4 -", pirinc, .12, bas_=o, bit=q, oda=.6)
    b.ritim("ilk", "K.hhA.hh", .80, o, q)
    t = kes["ilk"] + GOR
    for i, k in enumerate(("Bb3", "E4", "G4", "C#5")):
        b.cal(pirinc(hz(k), .30), t, .15, .3 + .12 * i)
    b.ezgi("ilk", "E3 . Bb2 . G2 . . A2 . C#3 E3 G3", pizz, .46, bas_=q, oda=.3)
    b.ezgi("ilk", ". . C#5 Bb4 . G4 E4 . . C#4 E4 G4", klarnet, .12, bas_=q, gez=.1)
    b.ritim("ilk", "B...h.hhA.SS", .80, q, 1)
    return b.bitir()


def efekt(sure, kes, an):
    e = Efekt(sure, kes)
    # batış
    e.an("batis", .0, sicrama(1.1), .46, .45)
    e.an("batis", .60, kayan_duduk(BATIS - .60, 900, 260), .10, .5)
    e.an("batis", BATIS, sicrama(.9), .34, .5)
    e.an("batis", BATIS + .10, baloncuk(9, .8, 3), .22, .5)
    # küre ve raptiye
    e.an("kure", .0, hisirti(.45), .40, .3)
    e.an("kure", RAPTIYE, pat(.8), .52)
    e.an("kure", RAPTIYE, tokmak(), .30)
    e.an("kure", RAPTIYE + .02, isilti(.6, 12), .13)
    # çukur
    e.an("cukur", .02, sicrama(.5), .20, .5)
    e.an("cukur", .10, cark(.95, 14, 40), .17, .5)
    # dip
    e.an("dip", CARPMA, kitap_gum(.7), .85, .35)
    e.an("dip", CARPMA + .02, baloncuk(7, .7, 5), .24, .4)
    e.an("dip", CARPMA + .06, boing(.8), .26, .65)
    # Everest
    e.an("dag", .0, ruzgar(e.boy("dag")), .14)
    e.an("dag", .02, cark(SERIT - .02, 16, 60), .20, .3)
    e.an("dag", SERIT, can(1175, 1.0), .20, .3)
    # zirve
    e.an("zirve", .0, ruzgar(e.boy("zirve")), .15)
    e.an("zirve", BAYRAK, tokmak(), .46, .6)
    e.an("zirve", BAYRAK + .02, kalabalik(1.3, 1.15), .20)
    e.an("zirve", BAYRAK + .06, hisirti(.35), .30, .7)
    # vinç
    e.an("indir", .0, sicrama(.8), .26, .5)
    e.an("indir", .10, gicirti(.95, .8), .17, .5)
    e.an("indir", 1.12, kitap_gum(.8), .42, .5)
    # kesit
    e.an("kesit", .05, sonar(), .13, .4)
    e.an("kesit", .34, kayan_duduk(.44, 420, 1300), .11, .55)
    e.an("kesit", IKI_KM, pat(1.1), .46, .65)
    e.an("kesit", IKI_KM + .02, isilti(.6, 12), .12, .65)
    # dalgıç
    e.an("dalgic", .0, baloncuk(12, 1.2, 6), .30, .4)
    e.an("dalgic", .25, balina_sesi(1.0), .16, .65)
    e.an("dalgic", .32, boing(1.2), .18, .5)
    # basınç
    for i, a in enumerate(EZ):
        e.an("basinc", a, ezilme(1.0 + .10 * i, .42, 2 + i), .46, .45)
        e.an("basinc", a + .05, baloncuk(4, .3, 7 + i, 1.3), .14, .5)
    # bin küp
    for i in range(10):
        e.an("bin", .15 + .034 * i, tahta_tik(), .42, .4 + .03 * i)
    e.an("bin", YIGIN, kitap_gum(.8), .80, .6)
    e.an("bin", YIGIN + .10, boing(1.3), .18, .25)
    # iniş
    e.an("inis", .05, sonar(), .15, .5)
    e.an("inis", .70, sonar(), .13, .5)
    e.an("inis", .0, baloncuk(9, 1.2, 9), .16, .5)
    # 1960
    e.an("ilk", INIS, kitap_gum(.8), .62, .5)
    e.an("ilk", INIS + .04, kalabalik(.80, 1.2), .22)
    e.an("ilk", GOR - .42, sihir(.4), .09, .8)
    e.an("ilk", GOR, boing(.85), .34, .6)
    e.an("ilk", GOR + .04, geri_vurus(.2), .18, .5)
    e.an("ilk", GOR + .30, baloncuk(6, .6, 11), .20, .5)
    return e.y


karistir = karistirici(muzik, efekt, .27, .55)
