"""'Venüs'te bir gün bir yıldan uzun' videosunun sesi: uzay merakı (lidyen, teremin), devrilen terazi, uyuklatan dönüş valsi, yörünge yarışı, plak cızırtısıyla ters dönüş."""
from beste import (Beste, Efekt, boing, can, cark, celesta, geri_vurus, gum, hisirti, horlama, hz, isilti, kalabalik, karistirici, kayan_duduk, kitap_gum, klarnet, koro, marimba, parti_dudugu,
                   pat, ped, pirinc, pizz, plak, roket, ruzgar, sihir, soru, teremin, tokmak, yayli, yukselis, zil)

DUSUS, CARPMA = .74, 1.16                              # venus.py'deki anlar
TUR_SON, YIL_SON = 3.79 - .62, 3.96 - .66
GEZ = (.78, .92, 1.06)
TERS = 1.60
SOK = 1.24


def muzik(sure, kes):
    b = Beste(sure, kes)
    # terazi: do lidyen merak, çarpınca "ta-daa"
    b.akor("terazi", "C3 G3 E4 | D3 A3 F#4", ped, .15)
    b.ezgi("terazi", "C5 E5 G5 F#5 . . . . . . . . . . . .", celesta, .26)
    b.ezgi("terazi", "C4 . E4 . . . . . . . . . . . . .", pizz, .44, oda=.3)
    b.ritim("terazi", "x.y.x...", .95, 0, CARPMA / b.boy("terazi"))
    t, kal = kes["terazi"] + CARPMA, b.boy("terazi") - CARPMA
    b.cal(gum(), t, .72)
    b.cal(zil(1.8, .5), t, .24, .4)
    for i, k in enumerate(("D3", "A3", "D4", "F#4")):
        b.cal(pirinc(hz(k), kal * .80), t, .16, .3 + .12 * i)
    b.ezgi("terazi", "D5 F#5 A5 D6 E6 D6 A5 F#5", marimba, .30, bas_=CARPMA / b.boy("terazi"))
    b.ritim("terazi", "K.hhA.hh", .8, CARPMA / b.boy("terazi"), 1)
    b.cal(geri_vurus(.7), kes["venus"] - .7, .34)
    # Venüs: geniş açılış, teremin teması
    b.cal(gum(), kes["venus"], .60)
    b.akor("venus", "G2 D3 B3 D4 | A2 E3 C#4 E4", ped, .16)
    b.akor("venus", "G3 B3 D4 | A3 C#4 E4", koro, .13)
    b.ezgi("venus", "D5 - - B4 C#5 - E5 -", teremin, .13, gez=.12)
    b.ezgi("venus", "G4 B4 D5 G5 D5 B4 G4 B4 A4 C#5 E5 A5 E5 C#5 A4 C#5", celesta, .20)
    b.ezgi("venus", "G2 . D3 G2 A2 . E3 A2", pizz, .44, oda=.3)
    b.ritim("venus", "K.hhA.hhK.hhA.hh", .72)
    # kendi turu: uyuklatan vals, sonunda varış
    o = TUR_SON / b.boy("tur")
    b.akor("tur", "G2 D3 B3 | E2 B2 G3 | C3 G3 E4 | D3 A3 F#4 | G2 D3 B3", ped, .14)
    b.ezgi("tur", "G2 B3+D4 B3+D4 E2 B3+E4 B3+E4 C3 G3+E4 G3+E4 D3 A3+F#4 A3+F#4", pizz, .40, bit=o, oda=.35)
    b.ezgi("tur", "D5 - B4 G4 - B4 E5 - D5 A4 - D5", klarnet, .12, bit=o, gez=.1)
    b.ezgi("tur", "B5 . . G5 . . C6 . . A5 . .", celesta, .20, bit=o)
    b.ritim("tur", "x.y.y.x.y.y.x.y.y.x.y.y.", .95, 0, o)
    t = kes["tur"] + TUR_SON
    for i, k in enumerate(("G3", "D4", "G4", "B4")):
        b.cal(pirinc(hz(k), .42), t, .15, .3 + .12 * i)
    b.cal(zil(1.6, .5), t, .20, .5)
    b.ezgi("tur", "G5 B5 D6 G6", marimba, .30, bas_=o)
    b.ritim("tur", "K.A.", .85, o, 1)
    # yörünge yarışı: koşan yaylılar
    o = YIL_SON / b.boy("yorunge")
    b.akor("yorunge", "A2 E3 C4 | F2 C3 A3 | G2 D3 B3 | E3 B3 G#4", ped, .14)
    b.ezgi("yorunge", "A3 A3 C4 A3 E4 A3 C4 A3 F3 F3 A3 F3 C4 F3 A3 F3 G3 G3 B3 G3 D4 G3 B3 G3 E3 E3 G#3 E3 B3 E3 G#3 B3", yayli, .27, bit=o, oda=.3)
    b.ezgi("yorunge", "A4 - C5 E5 - D5 C5 A4 B4 - D5 G5 - F5 E5 G#5", teremin, .11, bit=o, gez=.12)
    b.ezgi("yorunge", "A2 . A2 E2 F2 . F2 C3 G2 . G2 D3 E2 . E2 E3", pizz, .44, bit=o, oda=.25)
    b.ritim("yorunge", "K.h.A.h.K.hhA.h.K.h.A.h.K.hhAAAA", .85, 0, o)
    b.cal(yukselis(1.1), kes["yorunge"] + YIL_SON - 1.1, .22)
    t = kes["yorunge"] + YIL_SON
    b.cal(gum(), t, .50)
    b.cal(zil(1.8, .5), t, .24, .5)
    for i, k in enumerate(("A3", "C#4", "E4", "A4")):
        b.cal(pirinc(hz(k), .46), t, .16, .3 + .12 * i)
    b.ezgi("yorunge", "A5 C#6 E6 A6", celesta, .24, bas_=o)
    # ters: Venüs bekler, gezegenler birer nota, sonra plak ve inen ezgi
    o = TERS / b.boy("ters")
    b.akor("ters", "D3 A3 F#4 *1.6 | Bb2 F3 D4 *.8 | Eb3 Bb3 G4 *.85", ped, .14)
    b.ezgi("ters", "D3 . A3 D3 . A3 D3 .", pizz, .40, bit=o, oda=.3)
    for a, k in zip(GEZ, ("D5", "F#5", "A5")):
        b.cal(marimba(hz(k)), kes["ters"] + a, .44, .5)
        b.cal(celesta(hz(k) * 2, .8), kes["ters"] + a + .12, .20, .5)
    b.ritim("ters", "x.y.x.y.", .9, 0, o)
    t = kes["ters"] + TERS
    b.cal(gum(), t, .60)
    b.ezgi("ters", "D6 Bb5 F5 D5 Eb5 D5 Bb4 G4", marimba, .34, bas_=o)
    b.ezgi("ters", "Bb4 - F4 - Eb4 - G4 -", teremin, .12, bas_=o, gez=.1)
    b.ezgi("ters", "Bb2 . F3 . Eb3 . Bb2 .", pizz, .44, bas_=o, oda=.3)
    b.ritim("ters", "K.hhA.hhK.hhAhAA", .82, o, 1)
    # batıdan doğuş: pusun içinden yükselen akor, şaşkınlık, sol yedili açılışa bağlanır
    o = SOK / b.boy("batidan")
    b.akor("batidan", "C3 G3 E4 *1.24 | B2 F3 Ab3 D4 *.75 | G2 D3 B3 F4 *.88", ped, .15)
    b.ezgi("batidan", "C4 E4 G4 C5 E5 G5", yayli, .30, bit=o, oda=.6)
    b.akor("batidan", "C4 E4 G4 *1.24", koro, .14)
    b.cal(teremin(hz("G5"), 1.0, a=hz("C4")), kes["batidan"] + .15, .10, .5)
    t = kes["batidan"] + SOK
    for i, k in enumerate(("B3", "F4", "Ab4", "D5")):
        b.cal(pirinc(hz(k), .34), t, .16, .3 + .12 * i)
    b.cal(zil(1.4, .5), t, .16, .5)
    b.ezgi("batidan", "D5 . Ab4 . F4 G4 B4 D5 F5 G5", pizz, .42, bas_=o, oda=.3)
    b.ritim("batidan", "B...S.A.K.hhA.AA", .80, o, 1)
    return b.bitir()


def efekt(sure, kes, an):
    e = Efekt(sure, kes)
    # terazi
    e.an("terazi", DUSUS - .02, kayan_duduk(CARPMA - DUSUS + .02, 1150, 330), .17, .35)
    e.an("terazi", CARPMA, kitap_gum(.8), .85, .35)
    e.an("terazi", CARPMA, can(740, 1.2), .20, .4)
    e.an("terazi", CARPMA + .02, isilti(.9, 14), .16, .35)
    # Venüs ve roket
    e.an("venus", .0, roket(1.75, .42), .62, .45)
    e.an("venus", .05, sihir(.8), .13)
    # kendi turu: sayaç, horultu, varış
    e.an("tur", .10, cark(TUR_SON - .10), .30, .5)
    e.an("tur", .86, horlama(.80), .20, .6)
    e.an("tur", 1.72, horlama(.80), .20, .4)
    e.an("tur", TUR_SON, tokmak(), .40)
    e.an("tur", TUR_SON, can(1175, 1.2), .24)
    e.an("tur", TUR_SON + .02, kalabalik(.6, 1.1), .24)
    e.an("tur", TUR_SON + .10, parti_dudugu(.34, 392), .20, .65)
    # yörünge
    e.an("yorunge", .05, kayan_duduk(.22, 520, 1040), .14, .35)
    e.an("yorunge", .10, cark(YIL_SON - .10), .26, .5)
    e.an("yorunge", .95, hisirti(.50), .50, .8)
    e.an("yorunge", 2.10, hisirti(.50), .50, .2)
    e.an("yorunge", YIL_SON, tokmak(), .40)
    e.an("yorunge", YIL_SON, kalabalik(.66, 1.15), .30)
    e.an("yorunge", YIL_SON + .04, isilti(.6, 12), .16)
    # ters
    for i, a in enumerate(GEZ):
        e.an("ters", a, pat(.85 + .15 * i), .44, (.5, .25, .75)[i])
    e.an("ters", TERS - .10, plak(.40), .40)
    e.an("ters", TERS + .10, boing(1.1), .26)
    e.an("ters", TERS + .12, isilti(.9, 14), .16)
    # batıdan doğuş
    e.an("batidan", .0, ruzgar(e.boy("batidan")), .20)
    e.an("batidan", SOK, boing(.9), .34)
    e.an("batidan", SOK + .10, pat(1.2), .34, .6)
    e.an("batidan", SOK + .17, pat(1.5), .30, .7)
    e.an("batidan", SOK + .22, soru(), .20, .6)
    return e.y


karistir = karistirici(muzik, efekt, .28, .58)
