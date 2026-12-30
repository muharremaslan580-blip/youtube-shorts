"""Satürn videosunun sesi: uzayda sulu bir çizgi film havası; cup sesi, lastik ördek, dar küvet, terazi, batan Dünya, fermuar, balonlar, bulutlara gömülen astronot, kavanoza dolan bilyeler."""
from beste import (Beste, Efekt, baloncuk, bas, bilye, boing, celesta, cik, fermuar_sesi, flut, gicirti, gum, hisirti, hz, isilti, karistirici, kayan_duduk, kitap_gum, klarnet, marimba, metal, pad, pat, ped,
                   pirinc, pizz, puf, ruzgar, sicrama, tahta_tik, teremin, titrek, vak, yayli, yukselis, zil)

# saturn.py'deki anlar
CUP, SIKIS, TART, BAT, DIP = .20, .30, (.10, .26, 1.12), .12, .92
HE, BAS, DUS, EL, SON, ZIP = .66, .42, .62, 1.24, .82, (.44, .92)


def muzik(sure, kes):
    b = Beste(sure, kes)
    # cup! sonra salına salına yüzme
    o = CUP / b.boy("kanca")
    b.cal(gum(), kes["kanca"] + CUP, .95)
    b.akor("kanca", "C3 G3 E4 | F3 A3 C4", ped, .11)
    b.ezgi("kanca", "E5 . G5 C6 . A5 G5 . E5 F5 G5 .", marimba, .42, bas_=o, oda=.35)
    b.ezgi("kanca", "C2 . G2 C3 . G2 F2 . C3 F2 . C3", bas, .48, bas_=o, oda=.1)
    b.ezgi("kanca", ". . . . . E6 . D6 . C6 . .", flut, .12, bas_=o, oda=.5)
    b.ritim("kanca", "K.hAh.K.hAh.", .74, o)
    # dar küvet: şişman tuba yürüyüşü
    o = SIKIS / b.boy("sigmaz")
    b.ezgi("sigmaz", "C4 B3 A#3 A3", titrek, .20, bit=o, oda=.4)
    b.cal(gum(), kes["sigmaz"] + SIKIS, .90)
    b.ezgi("sigmaz", "A2 . E2 A2 . E2 A2", bas, .52, bas_=o, oda=.1)
    b.ezgi("sigmaz", "C4 D4 D#4 E4 . C4 A3", klarnet, .24, bas_=o, oda=.35)
    b.ritim("sigmaz", "K.hAKhA", .74, o)
    # dev küvet: köpüklü vals
    b.cal(zil(1.6, .4), kes["kuvet"] + .16, .08, .6)
    b.akor("kuvet", "F3 A3 C4 E4 | G3 B3 D4 F4", pad, .13)
    b.ezgi("kuvet", "C6 A5 F5 C6 A5 G5 D6 B5 G5", celesta, .26, oda=.6)
    b.ezgi("kuvet", "F2 C3 A3 F2 C3 A3 G2 D3 B3", pizz, .42, oda=.2)
    b.ezgi("kuvet", "A4 . C5 . . D5 . . B4", flut, .16, oda=.55)
    b.ritim("kuvet", "K.hh.hK.h", .58)
    # terazi: merak
    o = TART[2] / b.boy("kup")
    b.ezgi("kup", "D4 . F4 . A4 . G4 .", pizz, .44, bit=o, oda=.25)
    b.ezgi("kup", "D2 . . . A2 . . .", bas, .46, bit=o, oda=.1)
    b.ritim("kup", "x.y.x.y.", .74, 0, o)
    b.ezgi("kup", "D5 F5 A5 D6", marimba, .42, bas_=o, oda=.35)
    b.ezgi("kup", "G2 . D2 G2", bas, .48, bas_=o, oda=.1)
    b.ritim("kup", "K.AK", .70, o)
    # Dünya batıyor: aşağı inen kromatik, dipte güm; Satürn caz takılıyor
    o = DIP / b.boy("batar")
    b.ezgi("batar", "C5 B4 A#4 A4 G#4 G4 F#4 F4", marimba, .40, bit=o, oda=.35)
    b.ezgi("batar", "C3 B2 A#2 A2 G#2 G2 F#2 F2", bas, .46, bit=o, oda=.1)
    b.ritim("batar", "K.hhK.hh", .64, 0, o)
    b.ezgi("batar", "E5 G5 . C6", klarnet, .22, bas_=o, oda=.35)
    b.ezgi("batar", "C2 . G2 C3", bas, .48, bas_=o, oda=.1)
    b.ritim("batar", "K.hA", .70, o)
    # fermuar
    b.ezgi("fermuar", "E4 F4 F#4 G4 G#4 A4 A#4", titrek, .20, oda=.4)
    b.ezgi("fermuar", "E2 . E2 . E2 E2 E2", bas, .46, oda=.1)
    b.ritim("fermuar", "x.x.xxxx", .70)
    # balonlar
    b.cal(gum(), kes["atom"], .55)
    b.akor("atom", "A3 C#4 E4 | D4 F#4 A4", yayli, .10)
    b.ezgi("atom", "A4 C#5 E5 A5 . F#5 A5 D6", marimba, .42, oda=.35)
    b.ezgi("atom", "A2 . E3 A2 D3 . A2 D3", pizz, .48, oda=.2)
    b.ritim("atom", "K.hAK.hA", .74)
    # bulutlar: uzayda umut, sonra puff
    o = DUS / b.boy("gaz")
    b.ezgi("gaz", "C4 E4 G4 C5 .", pirinc, .18, bit=o, oda=.4)
    b.ezgi("gaz", "C2 . C2 G2 .", bas, .48, bit=o, oda=.1)
    b.ritim("gaz", "SSSS.", .56, 0, o)
    b.akor("gaz", "F3 A3 C4 E4 | F3 G#3 C4 D4", pad, .13)
    b.ezgi("gaz", "A5 G5 E5 C5 . D5 C5 . G4 .", teremin, .13, bas_=o, oda=.6)
    b.ezgi("gaz", "F2 . . C3 . F2 . C3 F2 .", bas, .44, bas_=o, oda=.1)
    b.ritim("gaz", "..K.h.K.hA", .60, o)
    # Dünyalar dökülüyor: tırmanış
    b.akor("doldur", "C3 G3 E4 | F3 C4 A4", yayli, .11)
    b.ezgi("doldur", "C5 D5 E5 F5 G5 A5 B5 C6", celesta, .26, oda=.5)
    b.ezgi("doldur", "C3 G3 C3 G3 F3 C4 F3 C4", pizz, .46, oda=.2)
    b.ritim("doldur", "K.hAK.hA", .70)
    o = SON / b.boy("say")
    b.akor("say", "G3 D4 B4 | G3 F4 B4", yayli, .12)
    b.ezgi("say", "D5 E5 F5 F#5 G5 G#5 A5 B5", marimba, .42, bit=o, oda=.35)
    b.ezgi("say", "G2 G2 G2 G2 G2 G2 G2 G2", bas, .46, bit=o, oda=.1)
    b.ritim("say", "SSSSSSSS", .60, 0, o)
    b.cal(gum(), kes["say"] + SON, .80)
    b.ezgi("say", "C6 E6 G6", celesta, .26, bas_=o, oda=.5)
    b.ezgi("say", "C3 . G2", bas, .48, bas_=o, oda=.1)
    b.ritim("say", "KhA", .74, o)
    # tramplen: iki yay, bir uçuş (başa bağlanır)
    b.ezgi("tok", "G4 . B4 . D5 . G4 B4 D5 F5", marimba, .42, oda=.35)
    b.ezgi("tok", "G2 . D3 . G2 . G2 . D3 G2", bas, .48, oda=.1)
    b.ezgi("tok", "G3 B3 D4 . G3 B3 D4 F4 . .", pizz, .36, oda=.2)
    b.ritim("tok", "K.hAK.hAhA", .72)
    b.cal(yukselis(.44), kes["tok"] + ZIP[1], .16)
    return b.bitir()


def efekt(sure, kes, an):
    e = Efekt(sure, kes)
    # cup
    e.an("kanca", .0, kayan_duduk(.20, 1300, 420), .10, .5)
    e.an("kanca", CUP, sicrama(1.0), .85, .5)
    e.an("kanca", CUP, kitap_gum(.8), .38, .5)
    e.an("kanca", CUP + .10, baloncuk(9, .55, 3, .9), .22, .5)
    e.an("kanca", .62, sicrama(.5), .20, .5)
    e.an("kanca", 1.18, vak(980), .13, .2)
    e.an("kanca", 1.42, cik(1.0), .10, .55)
    # dar küvet
    e.an("sigmaz", .0, kayan_duduk(.28, 900, 240), .10, .5)
    e.an("sigmaz", SIKIS, kitap_gum(.7), .66, .5)
    e.an("sigmaz", SIKIS, sicrama(.8), .45, .5)
    e.an("sigmaz", SIKIS + .03, metal(.6, .5), .10, .5)
    for i in range(4):
        e.an("sigmaz", SIKIS + .32 + .13 * i, gicirti(.12, 1.5 + .2 * i), .16, .5)
    e.an("sigmaz", SIKIS + .05, boing(1.3), .10, .75)
    # dev küvet
    e.an("kuvet", .14, hisirti(.45), .20, .5)
    e.an("kuvet", .12, baloncuk(14, 1.1, 7, 1.0), .22, .5)
    e.an("kuvet", .10, ruzgar(1.2), .10, .5)
    e.an("kuvet", .62, vak(1050), .13, .75)
    e.an("kuvet", .92, vak(1180, .16), .10, .75)
    # terazi
    e.an("kup", TART[0], kitap_gum(1.3), .32, .3)
    e.an("kup", TART[1], kitap_gum(1.0), .38, .7)
    e.an("kup", TART[0] + .02, metal(1.1, .3), .06, .3)
    e.an("kup", TART[1] + .02, metal(.95, .35), .07, .7)
    e.an("kup", TART[2] - .26, gicirti(.24, 1.1), .16, .5)
    e.an("kup", TART[2], kitap_gum(.8), .42, .7)
    e.an("kup", TART[2] - .04, kayan_duduk(.30, 500, 1100), .08, .3)
    e.an("kup", 1.02, pat(.9), .30, .3)
    e.an("kup", 1.16, pat(1.2), .30, .7)
    # Dünya batıyor
    e.an("batar", BAT, sicrama(.8), .55, .35)
    e.an("batar", BAT + .05, kayan_duduk(.78, 760, 150), .12, .35)
    e.an("batar", BAT + .10, baloncuk(12, .9, 9, .75), .26, .35)
    e.an("batar", DIP, kitap_gum(.55), .66, .35)
    e.an("batar", DIP + .06, puf(), .18, .35)
    e.an("batar", DIP + .22, baloncuk(3, .3, 4, .7), .20, .35)
    # fermuar
    e.an("fermuar", .10, fermuar_sesi(.50), .30, .5)
    e.an("fermuar", .30, puf(), .24, .5)
    e.an("fermuar", .32, hisirti(.60), .28, .5)
    for i in range(12):
        e.an("fermuar", .32 + .045 * i, pat(1.1 + .08 * i), .10, .25 + .5 * (i % 2))
    # balonlar
    e.an("atom", .0, pat(.8), .34, .35)
    e.an("atom", .04, boing(1.0), .12, .35)
    e.an("atom", HE, pat(1.3), .40, .7)
    e.an("atom", HE + .02, boing(1.7), .12, .7)
    for i, f in enumerate((1.7, 2.0, 1.85)):                       # helyum sesi: incecik kıkırdama
        e.an("atom", HE + .14 + .10 * i, cik(f, .10), .10, .7)
    e.an("atom", HE, isilti(.5, 10), .10, .7)
    # bulutlar
    e.an("gaz", .0, kayan_duduk(.40, 700, 480), .06, .5)
    e.an("gaz", BAS, pat(.6), .24, .5)
    e.an("gaz", DUS, puf(), .55, .5)
    e.an("gaz", DUS + .02, kayan_duduk(.50, 900, 180), .13, .5)
    e.an("gaz", DUS + .06, hisirti(.55), .30, .5)
    e.an("gaz", EL, pat(.9), .34, .5)
    for i in range(3):
        e.an("gaz", EL + .20 + .15 * i, hisirti(.12), .16, .4 + .2 * (i % 2))
    # bilyeler
    e.an("doldur", .0, bilye(1.10, 60), .13, .5)
    e.an("doldur", .0, hisirti(1.0), .14, .5)
    e.an("say", .0, bilye(SON, 60, 1.0, (1800, 4000)), .13, .5)
    for i in range(18):
        e.an("say", .02 + .044 * i, tahta_tik(), .07, .5)
    e.an("say", SON, kitap_gum(.8), .55, .5)
    e.an("say", SON + .02, isilti(.35, 10), .16, .5)
    # hıçkırık, zıplama
    e.an("tok", .08, cik(.55, .10), .16, .5)
    e.an("tok", .10, pat(1.4), .28, .5)
    e.an("tok", ZIP[0] - .04, boing(1.0), .20, .4)
    e.an("tok", ZIP[1] - .06, boing(.75), .30, .4)
    e.an("tok", ZIP[1], kayan_duduk(.46, 420, 1500), .11, .5)
    return e.y


karistir = karistirici(muzik, efekt, .27, .55)
