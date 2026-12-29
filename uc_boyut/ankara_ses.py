"""'Angora aslında Ankara demek' videosunun sesi: darbukalı, klarnetli, bağlama tadında bir oyun havası; meleyen keçi, miyavlayan kedi, damga."""
from beste import (Beste, Efekt, bas, boing, celesta, cik, dum, flut, gicirti, gum, hisirti, hz, isilti, kanun, karistirici, kitap_gum, klarnet, klavinet, kayan_duduk, marimba,
                   mele, miyav, pat, ped, pirinc, pizz, puf, sihir, tahta_tik, titrek, tokmak, ud, yayli, yukselis, zil)

# ankara.py'deki anlar
VUR, DUS, DAMGA, DON, SOY, ETIKET = .62, 1.02, 1.04, .46, .50, .72


def muzik(sure, kes):
    b = Beste(sure, kes)
    # açılış: tos vurana kadar gerilim, sonra oyun havası
    o, p = VUR / b.boy("kanca"), DUS / b.boy("kanca")
    b.cal(gum(), kes["kanca"], .70)
    b.ezgi("kanca", "D3 . D3 A2 D3", pizz, .50, bit=o, oda=.2)
    b.ritim("kanca", "DkDkttttt", .70, 0, o)
    b.cal(gum(), kes["kanca"] + VUR, .85)
    b.cal(gum(), kes["kanca"] + DUS, .80)
    b.cal(zil(1.4, .4), kes["kanca"] + DUS, .20, .6)
    b.ezgi("kanca", "D5 C5 Bb4 A4 D5 - F#5 G5 A5 -", klarnet, .24, bas_=p, oda=.4)
    b.ezgi("kanca", "D4 C4 Bb3 A3 D4 D4 F#4 G4 A4 A4", ud, .44, bas_=p, oda=.25)
    b.ezgi("kanca", "D2 . . A2 D2 . . A2 D3 .", bas, .46, bas_=p, oda=.1)
    b.ritim("kanca", "D.tkD.DtkA", .92, p)
    # Avrupalılar: klavsenli saray adımı
    b.ezgi("kale", "D5 F#5 A5 F#5 G5 E5 F#5 D5 E5 A4", klavinet, .26, oda=.4)
    b.ezgi("kale", "D3 . A3 . E3 . A3 . C#4 .", klavinet, .24, oda=.3)
    b.ezgi("kale", "D2 . . . E2 . . . A2 .", bas, .44, oda=.1)
    b.ritim("kale", "K.h.S.h.KS", .62)
    # harita: ney yerine klarnet nefesi, kanun; harfler çakılınca vurgu
    b.akor("harita", "D3 A3 F#4 | G3 Bb3 D4", ped, .12)
    b.ezgi("harita", "A4 - Bb4 A4 . . . . . . D5 -", klarnet, .19, oda=.5)
    b.ezgi("harita", "D4 A4 D5 . F#4 G4 A4 Bb4 C5 D5 A4 .", kanun, .30, oda=.4)
    b.ezgi("harita", "D2 . . D2 G2 . . D2 G2 . D2 .", bas, .44, oda=.1)
    b.ritim("harita", "D..tD.ttttD.", .74)
    # berber keçi: tarak vuruşlarına oturan marimba
    b.akor("berber", "G3 B3 D4 | A3 C#4 E4", ped, .10)
    b.ezgi("berber", "G4 B4 D5 . B4 G4 . A4 C#5 E5 . C#5 A4 .", marimba, .38, oda=.35)
    b.ezgi("berber", "G2 . D3 . G2 . D3 A2 . E3 . A2 E3 .", bas, .46, oda=.1)
    b.ezgi("berber", ". . . . D6 . . . . . E6 . . .", flut, .10, oda=.5)
    b.ritim("berber", "K.hKA.hK.hAKA.", .70)
    # dünya: oyun havasının büyüğü
    b.cal(gum(), kes["dunya"], .75)
    b.akor("dunya", "D3 A3 D4 F#4 | G3 D4 G4 Bb4 | A3 E4 A4 C#5", yayli, .11)
    b.ezgi("dunya", "D5 - F#5 G5 A5 - Bb5 A5 G5 - F#5 G5 A5 - - G5 F#5 E5", klarnet, .22, oda=.45)
    b.ezgi("dunya", "D4 D4 F#4 G4 A4 A4 Bb4 A4 G4 G4 F#4 G4 A4 A4 E4 G4 F#4 E4", ud, .42, oda=.25)
    b.ezgi("dunya", "D2 . . A2 D2 . G2 . . D3 G2 . A2 . . E3 A2 .", bas, .46, oda=.1)
    b.ritim("dunya", "D.tkD.DtkD.tkD.tkA", .90)
    # kedi: göz kırpma
    b.ezgi("kedi", "E5 G#5 B5 . E6 .", pizz, .46, oda=.4)
    b.ezgi("kedi", "E2 . . . E3 .", bas, .44, oda=.1)
    b.ritim("kedi", "K.h.AA", .66)
    # pasaport: sinsi bekleyiş, damgada tam takım
    o = DAMGA / b.boy("pasaport")
    b.ezgi("pasaport", "E3 . G3 . A3 . Bb3", pizz, .48, bit=o, oda=.3)
    b.ezgi("pasaport", "E5 . D5 . C#5 . Bb4", celesta, .20, bit=o, oda=.5)
    b.ritim("pasaport", "x.y.x.ytt", .74, 0, o)
    b.cal(gum(), kes["pasaport"] + DAMGA, .80)
    b.cal(zil(1.2, .4), kes["pasaport"] + DAMGA, .16, .6)
    for i, k in enumerate(("A4", "C#5", "E5")):
        b.cal(pirinc(hz(k), .36), kes["pasaport"] + DAMGA, .17, .35 + .15 * i)
    b.ezgi("pasaport", "A4 C#5 E5 . D5 C#5 A4 - .", klarnet, .20, bas_=o, oda=.4)
    b.ezgi("pasaport", "A2 . . E3 A2 . E3 A2 .", bas, .46, bas_=o, oda=.1)
    b.ritim("pasaport", "D.tkD.DtA", .86, o)
    # tavşan: zıplama, dönüş, ta-daa
    o = (DON + .28) / b.boy("tavsan")
    b.ezgi("tavsan", "G4 . D5 . G5", marimba, .44, bit=o, oda=.35)
    b.ritim("tavsan", "K.K.SSS", .70, 0, o)
    b.cal(gum(), kes["tavsan"] + DON + .28, .80)
    b.cal(zil(1.5, .4), kes["tavsan"] + DON + .28, .18, .4)
    b.akor("tavsan", "G2 G2 *2 | G3 B3 D4 G4 *3 | E3 G3 B3 E4 *2", ped, .11)
    b.ezgi("tavsan", "G5 - D5 G5 B5 - A5 G5 E5 - G5 -", flut, .15, bas_=o, oda=.5)
    b.ezgi("tavsan", "G4 D4 G4 B4 D5 B4 G4 D4 E4 G4 B4 E5", kanun, .28, bas_=o, oda=.4)
    b.ezgi("tavsan", "G2 . D3 . G2 . B2 . E2 . B2 .", bas, .46, bas_=o, oda=.1)
    b.ritim("tavsan", "K.hKA.hKK.A.", .72, o)
    # yün: yumuşacık
    b.akor("yun", "C3 G3 E4 | D3 A3 F#4 | G3 B3 D4", ped, .13, .5)
    b.ezgi("yun", "E5 - G5 - E5 - D5 - F#5 - A5 - G5 - - - - -", yayli, .12, oda=.5)
    b.ezgi("yun", "C5 E5 G5 E5 C5 E5 D5 F#5 A5 F#5 D5 F#5 G4 B4 D5 G5 D5 B4", celesta, .20, oda=.5)
    b.ezgi("yun", "C2 . . G2 . . D2 . . A2 . . G2 . . D3 G2 .", bas, .44, oda=.1)
    b.ritim("yun", "K..hA..hK..hA..hKA", .58)
    # dolap: merak, sonra ışıltılı açılış
    o = .34 / b.boy("dolap")
    b.cal(yukselis(.32), kes["dolap"], .20)
    b.ezgi("dolap", "A2 Bb2 B2", titrek, .22, bit=o)
    b.cal(gum(), kes["dolap"] + .34, .66)
    b.akor("dolap", "D3 A3 F#4 | A3 E4 C#5", ped, .12)
    b.ezgi("dolap", "D5 F#5 A5 D6 . A5 F#5 . E5 A5", celesta, .24, bas_=o, oda=.6)
    b.ezgi("dolap", "D2 . A2 D2 . A2 . A2 E3 A2", bas, .46, bas_=o, oda=.1)
    b.ritim("dolap", "K.hKA.hKAA", .72, o)
    # final: oyun havası, tam takım; sonu başa bağlanıyor
    b.cal(gum(), kes["son"], .85)
    b.akor("son", "D3 A3 D4 F#4 | G3 D4 G4 Bb4 | D3 A3 D4 F#4", yayli, .11)
    b.ezgi("son", "D5 C5 Bb4 A4 D5 - F#5 G5 A5 - Bb5 A5 G5 F#5 G5 A5 D5 - A5 -", klarnet, .23, oda=.4)
    b.ezgi("son", "D4 C4 Bb3 A3 D4 D4 F#4 G4 A4 A4 Bb4 A4 G4 F#4 G4 A4 D4 D4 A4 A4", ud, .44, oda=.25)
    b.ezgi("son", "D2 . . A2 D2 . . G2 . . D3 G2 . A2 . . D2 . A2 D3", bas, .46, oda=.1)
    b.ritim("son", "D.tkD.DtkD.tkD.tkDtA", .92)
    b.cal(yukselis(.40), kes["son"] + b.boy("son") - .42, .20)
    return b.bitir()


def efekt(sure, kes, an):
    e = Efekt(sure, kes)
    # açılış: homurtu, tos, düşen harfler, meleme
    e.an("kanca", .20, hisirti(.30), .20, .5)
    e.an("kanca", VUR, tokmak(), .50, .5)
    e.an("kanca", VUR + .01, kitap_gum(1.1), .40, .5)
    e.an("kanca", VUR + .02, kayan_duduk(.34, 500, 1500), .10, .5)
    e.an("kanca", DUS - .02, pat(.8), .34, .45)
    e.an("kanca", DUS + .05, pat(1.0), .34, .6)
    e.an("kanca", 1.86, mele(.40, 340), .22, .5)
    # Avrupalılar tek tek
    for i, f in enumerate((.04, .22, .40)):
        e.an("kale", f, boing(1.1 + .25 * i), .15, .25 + .25 * i)
        e.an("kale", f + .10, pat(.9 + .15 * i), .20, .25 + .25 * i)
    # harita: kale beliriyor, altı harf çakılıyor
    e.an("harita", .0, hisirti(.30), .24, .4)
    e.an("harita", .10, puf(), .20, .5)
    for i in range(6):
        e.an("harita", SOY + .09 + .055 * i, tokmak(), .24 + .03 * i, .3 + .08 * i)
    # berber: tarak ve uçuşan tiftik
    for i in range(6):
        e.an("berber", .333 * i, hisirti(.24), .15, .55)
    for i in range(9):
        e.an("berber", .55 + .145 * i, pat(1.25 + .06 * i), .11, .7)
    # dünya
    e.an("dunya", .0, sihir(.6), .16, .5)
    for i in range(6):
        e.an("dunya", .10 + .06 * i, pat(1.0 + .12 * i), .13, .3 + .08 * i)
    e.an("dunya", 2.02, mele(.42, 360), .17, .5)
    # kedi
    e.an("kedi", .08, isilti(.6, 14), .13, .5)
    e.an("kedi", .54, pat(1.7), .24, .6)
    # pasaport: kapak açılıyor, damga, miyav
    e.an("pasaport", .12, hisirti(.32), .26, .5)
    e.an("pasaport", DAMGA, kitap_gum(1.0), .62, .6)
    e.an("pasaport", DAMGA + .005, tahta_tik(), .40, .6)
    e.an("pasaport", 1.90, miyav(.44), .24, .5)
    # tavşan
    e.an("tavsan", .19, boing(1.2), .15, .3)
    e.an("tavsan", .40, boing(1.5), .15, .45)
    e.an("tavsan", DON, kayan_duduk(.26, 420, 1300), .10, .5)
    e.an("tavsan", DON + .28, puf(), .28, .5)
    e.an("tavsan", 1.74, cik(1.0), .13, .45)
    e.an("tavsan", 1.92, cik(1.2), .13, .55)
    # yün
    e.an("yun", .10, hisirti(.42), .16, .5)
    for i, t in enumerate((.62, .98, 1.34, 1.70, 2.06)):
        e.an("yun", t, pat(1.4 + .1 * i), .11, .3 + .1 * i)
    e.an("yun", .55, isilti(1.0, 12), .12, .5)
    # dolap
    e.an("dolap", .06, gicirti(.36, 1.1), .07, .5)
    e.an("dolap", .40, isilti(1.0, 26), .15, .5)
    e.an("dolap", ETIKET, pat(1.5), .22, .65)
    # final: üçü birden sevinip başa dönüyor
    e.an("son", .0, kitap_gum(.8), .36, .5)
    e.an("son", .44, puf(), .26, .5)
    for i in range(6):
        e.an("son", .24 + .476 * i, pat(1.0 + .1 * (i % 3)), .13, (.3, .5, .7)[i % 3])
    e.an("son", e.boy("son") - .40, hisirti(.40), .34, .5)
    return e.y


karistir = karistirici(muzik, efekt, .27, .55)
