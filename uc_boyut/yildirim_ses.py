"""'Yıldırım Güneş'ten 5 kat sıcak' videosunun sesi: elektro gitarlı, davullu çizgi film rock'ı; çarpma, gök gürültüsü, yağmur, patlayan termometre."""
from beste import (Beste, Efekt, bas, boing, carpma, celesta, dum, elektro, flut, gok_gurultusu, gum, hisirti, hz, isilti, karistirici, kitap_gum, klarnet, klavinet, marimba,
                   pat, ped, pirinc, pizz, puf, sihir, soru, tahta_tik, titrek, yagmur, yayli, yukselis, zil)

# yildirim.py'deki anlar
VUR, PAT, AN = .62, .78, 1.00
GUNES5 = [.12 + .14 * i for i in range(5)]
CAK = (.22, .98)
DAVUL = [.30 + .26 * i for i in range(8)]
SAY = (.58, .90, 1.22)


def muzik(sure, kes):
    b = Beste(sure, kes)
    # açılış: gitar rifi, şimşek çarpınca vurgu
    b.cal(gum(), kes["kanca"], .80)
    b.ezgi("kanca", "E2 . E2 G2 . E2 A2 . Bb2 . A2 G2", elektro, .30, 2, tut=.8, oda=.25)
    b.ezgi("kanca", "E2 . E2 G2 . E2 A2 . Bb2 . A2 G2", bas, .44, oda=.1)
    b.ritim("kanca", "K.hKS.K.hKS.", .80)
    b.cal(zil(1.0, .3), kes["kanca"] + VUR, .16, .7)
    # terazi: düşen her güneş bir basamak
    b.akor("bes", "E3 B3 G4 | A2 E3 C#4", ped, .12)
    for i, (f, k) in enumerate(zip(GUNES5, ("E4", "G4", "A4", "B4", "D5"))):
        b.cal(marimba(hz(k), .8), kes["bes"] + f + .10, .52, .35 + .1 * i, .4)
        b.cal(pizz(hz(k) / 2), kes["bes"] + f + .10, .40, .6, .3)
    b.ezgi("bes", "E2 . . E2 . . E2 . G2 A2 . A2", bas, .44, oda=.1)
    b.ritim("bes", "K.h.K.h.S.KS", .74)
    for i, k in enumerate(("E4", "A4", "C#5")):
        b.cal(pirinc(hz(k), .40), kes["bes"] + .80, .17, .35 + .15 * i)
    # kasaba: gerilim
    b.akor("hava", "E3 B3 D4 | C3 G3 F#4", titrek, .15)
    b.ezgi("hava", "E3 . G3 . B3 . C4 . B3 . G3 .", pizz, .44, oda=.5)
    b.ezgi("hava", "E2 - - - C2 - - -", bas, .42, oda=.2)
    b.ritim("hava", "B..B..B.B.B.BBBB", .60)
    # termometre: yükselen dizi, patlayınca tam takım
    o = PAT / b.boy("otuzbin")
    b.ezgi("otuzbin", "E3 F3 F#3 G3 G#3 A3 Bb3 B3", yayli, .26, bit=o, oda=.4)
    b.ezgi("otuzbin", "E3 F3 F#3 G3 G#3 A3 Bb3 B3", pizz, .46, bit=o, oda=.3)
    b.ritim("otuzbin", "KKKKKKKK SSSSSSSS", .50, 0, o)
    b.cal(yukselis(.70), kes["otuzbin"] + PAT - .70, .24)
    b.cal(gum(), kes["otuzbin"] + PAT, .90)
    b.cal(zil(1.8, .5), kes["otuzbin"] + PAT, .24, .6)
    b.ezgi("otuzbin", "E2 . E2 G2 . A2 E2 . E2 Bb2 A2 G2", elektro, .32, 2, bas_=o, tut=.8, oda=.25)
    b.ezgi("otuzbin", "E2 . E2 G2 . A2 E2 . E2 Bb2 A2 G2", bas, .44, bas_=o, oda=.1)
    b.ezgi("otuzbin", "E5 - D5 B4 - G4 A4 - B4 D5 - -", pirinc, .12, bas_=o, oda=.4)
    b.ritim("otuzbin", "K.hKS.K.hKS.", .82, o)
    # gözlüklü güneş: çalımlı funk
    b.akor("gunes", "A2 G3 C#4", ped, .10)
    b.ezgi("gunes", "A3 . A3 G3 . A3 C4 . C#4 E4 . G3", klavinet, .34, oda=.25)
    b.ezgi("gunes", "A2 . . G2 A2 . . C3 C#3 E3 . G2", bas, .48, oda=.1)
    b.ritim("gunes", "K.hhA.hKK.A.", .74)
    # 5.500: sönen trombon, kıs kıs gülen şimşek
    b.akor("besbin", "Bb2 F3 D4 | A2 E3 C4", ped, .11)
    b.ezgi("besbin", "Bb3 - A3 - Ab3 - G3 - . . . . . .", pirinc, .24, bit=1, oda=.4)
    b.ezgi("besbin", "Bb2 . A2 . Ab2 . G2 . E2 . G2 E2 G2 .", bas, .44, oda=.15)
    b.ezgi("besbin", ". . . . . . . . E5 D#5 E5 B4 G4 .", klarnet, .18, oda=.4)
    b.ritim("besbin", "K...K...K.AKA.", .66)
    # hava: sakin, sonra patlama
    o = AN / b.boy("genisle")
    b.akor("genisle", "C3 G3 E4 | A2 E3 C4", ped, .13, .5)
    b.ezgi("genisle", "G5 E5 C5 E5 A5 E5 C5 E5", celesta, .22, bit=o, oda=.6)
    b.ezgi("genisle", "E5 - - - C5 - - -", flut, .13, bit=o, oda=.6)
    b.ezgi("genisle", "C3 . G3 . A2 . E3 .", pizz, .42, bit=o, oda=.3)
    b.cal(yukselis(.60), kes["genisle"] + AN - .60, .24)
    b.cal(gum(), kes["genisle"] + AN, .95)
    b.cal(zil(1.8, .5), kes["genisle"] + AN, .24, .4)
    b.ezgi("genisle", "C2 . C2 C2 . D2 E2 . E2 E2 G2 A2", elektro, .30, 2, bas_=o, tut=.8, oda=.25)
    b.ezgi("genisle", "C2 . C2 C2 . D2 E2 . E2 E2 G2 A2", bas, .44, bas_=o, oda=.1)
    b.ezgi("genisle", "C5 - E5 G5 - F#5 E5 - G5 B5 - -", yayli, .13, bas_=o, oda=.4)
    b.ritim("genisle", "K.KKS.K.KKSS", .82, o)
    # davulcu bulut: solo
    for i, t in enumerate(DAVUL):
        b.cal(dum((62, 92)[i % 2], .30), kes["gok"] + t, .95, (.38, .62)[i % 2], .3)
        b.cal(kitap_gum(1.1), kes["gok"] + t, .30, .5, .2)
    b.ezgi("gok", "E2 . . . . E2 . . G2 . . . A2 . Bb2 .", elektro, .26, 2, tut=1.4, oda=.25)
    b.ritim("gok", "h.h.h.h.h.h.h.h. ......S.......SS", .70)
    # saniyeleri say: saat tıkırtısı
    b.akor("say", "A2 E3 C4 G4", ped, .11)
    b.ritim("say", "x.y.x.y.x.", .80)
    for t, k in zip(SAY, ("E5", "F#5", "A5")):
        b.cal(celesta(hz(k), .9), kes["say"] + t, .34, .3, .5)
        b.cal(pizz(hz(k) / 4), kes["say"] + t, .46, .5, .3)
    # 9 ÷ 3
    b.akor("bol", "D3 A3 F#4", ped, .11)
    b.ezgi("bol", "D4 F#4 A4 D5 . A4 D5 F#5", marimba, .36, oda=.35)
    b.ezgi("bol", "D2 . A2 . D2 . A2 D3", bas, .44, oda=.1)
    b.ritim("bol", "K.A.K.AA", .74)
    # fırtına nerede: tabelalar basamak basamak
    b.akor("uzak", "E3 B3 G4 | D3 A3 F#4", titrek, .13)
    b.ezgi("uzak", "E4 G4 B4 E5 . . D5 F#5", pizz, .46, oda=.4)
    b.ezgi("uzak", "E2 . . E2 D2 . D2 .", bas, .44, oda=.15)
    b.ritim("uzak", "K.h.KKh.", .72)
    # final: rif, tam takım; döngüye bağlanan yükseliş
    b.cal(gum(), kes["son"], .85)
    b.ezgi("son", "E2 . E2 G2 . E2 A2 . Bb2 A2 G2 E2", elektro, .32, 2, tut=.8, oda=.25)
    b.ezgi("son", "E2 . E2 G2 . E2 A2 . Bb2 A2 G2 E2", bas, .44, oda=.1)
    b.ezgi("son", "E4 - G4 B4 - - D5 - B4 - E5 -", pirinc, .13, oda=.4)
    b.ritim("son", "K.hKS.K.hKSS", .82)
    b.cal(yukselis(.40), kes["son"] + b.boy("son") - .42, .22)
    return b.bitir()


def efekt(sure, kes, an):
    e = Efekt(sure, kes)
    # açılış: çarpma ve terleyen güneş
    e.an("kanca", .0, carpma(.30, 1), .20, .3)
    e.an("kanca", VUR, carpma(.45, 2), .42, .6)
    e.an("kanca", VUR + .02, puf(), .22, .7)
    e.an("kanca", VUR + .35, boing(1.6), .13, .75)
    # terazi: düşen güneşler
    for i, f in enumerate(GUNES5):
        e.an("bes", f + .10, pat(1.0 + .16 * i), .26, .65)
    e.an("bes", .80, isilti(.7, 16), .16, .5)
    # kasaba
    e.an("hava", .0, yagmur(e.boy("hava")), .22, .5)
    for i, a in enumerate(CAK):
        e.an("hava", a, carpma(.30, 5 + i), .30, .5)
        e.an("hava", a + .03, gok_gurultusu(1.1, 1.0, .9, 3 + i), .62, .45 + .1 * i)
    # termometre
    e.an("otuzbin", .10, carpma(.62, 9), .20, .5)
    e.an("otuzbin", PAT, gok_gurultusu(.8, 1.4, 1.0, 7), .55, .6)
    e.an("otuzbin", PAT + .01, puf(), .30, .6)
    for i in range(7):
        e.an("otuzbin", PAT + .25 + .11 * i, pat(1.2 + .12 * (i % 3)), .11, .3 + .07 * i)
    # güneş
    e.an("gunes", .02, sihir(.5), .12, .5)
    e.an("gunes", .86, isilti(.6, 14), .14, .4)
    # 5.500
    e.an("besbin", .30, soru(.72), .20, .65)
    e.an("besbin", .55, hisirti(.35), .22, .2)
    for i in range(4):
        e.an("besbin", .98 + .14 * i, pat(1.5 - .08 * i), .13, .3)
    # hava patlıyor
    e.an("genisle", AN, gok_gurultusu(1.5, 1.1, 1.2, 11), .72, .5)
    for i, t in enumerate((0, .52, .86, 1.24)):
        e.an("genisle", AN + t, carpma(.30, 20 + i), .26, .45 + .05 * i)
    # davulcu bulut
    e.an("gok", .0, yagmur(e.boy("gok"), 1, 5), .26, .5)
    e.an("gok", DAVUL[1], gok_gurultusu(1.5, 1.0, .6, 13), .80, .5)
    # say
    e.an("say", .10, carpma(.24, 31), .26, .7)
    e.an("say", .16, gok_gurultusu(1.0, 1.0, .4, 15), .30, .7)
    e.an("say", .0, yagmur(e.boy("say"), 1, 7), .15, .5)
    for i, t in enumerate(SAY):
        e.an("say", t, pat(1.0 + .2 * i), .24, .3)
    # böl
    for i in range(5):
        e.an("bol", .02 + .06 * i, tahta_tik(), .20, .5)
    for t, f in ((.10, 1.0), (.34, 1.2), (.52, 1.45)):
        e.an("bol", t, pat(f), .30, .3 + .4 * (t - .10))
    # uzaktaki fırtına
    for i, f in enumerate((.06, .23, .40)):
        e.an("uzak", f, kitap_gum(1.2 + .2 * i), .26, (.65, .3, .6)[i])
    e.an("uzak", .14, gok_gurultusu(1.1, .9, .2, 17), .34, .5)
    # final
    e.an("son", .0, kitap_gum(.8), .40, .5)
    e.an("son", .30, carpma(.36, 41), .22, .3)
    e.an("son", .32, pat(1.2), .24, .3)
    e.an("son", .64, pat(1.5), .24, .7)
    e.an("son", e.boy("son") - .40, hisirti(.40), .36, .5)
    return e.y


karistir = karistirici(muzik, efekt, .27, .55)
