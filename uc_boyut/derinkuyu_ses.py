"""Derinkuyu yeraltı şehri videosunun sesi: ud, kanun ve darbukayla merak dolu bir hava; hayvanlar, su, rüzgâr, yuvarlanan taş kapı ve 1963'te kırılan duvar."""
from beste import (Beste, Efekt, anir, baloncuk, bas, boing, celesta, cik, dum, flut, gicirti, gum, hisirti, hz, isilti, kagit_patlamasi, kalabalik, kanun, karistirici, kayan_duduk,
                   kitap_gum, klarnet, kuslar, marimba, mele, metal, mo, moloz, ney, pat, ped, pirinc, pizz, puf, raspberi, ruzgar, sicrama, tahta_tik, titrek, tokmak, ud,
                   yaprak_sesi, yayli, yukselis, yuvarlanma, zil)

# derinkuyu.py'deki anlar
DAL, GENIS, VARIS, KONDU, DIP = .48, 2.05, .98, .66, .74
KAPAN, BAM, VURUS, CEKIC, ONCE, YIKIL = 1.00, .30, (.42, .98), (.52, 1.10, 1.66), .10, .56


def muzik(sure, kes):
    b = Beste(sure, kes)
    # açılış: iniş boyunca aşağı süzülen kanun, sonunda bütün şehir
    o = GENIS / b.boy("kanca")
    b.cal(gum(), kes["kanca"], .75)
    b.ezgi("kanca", "D5 . F#5 G5 A5 G5 F#5 D#5 D5 C5 A#4 A4 G4 A4", kanun, .32, bit=o, oda=.4)
    b.ezgi("kanca", "D4 . D4 F#4 . G4 A4 . G4 F#4 . D#4 D4 C4", ud, .42, bit=o, oda=.25)
    b.ezgi("kanca", "D2 . . A2 D2 . . A2 G2 . . D3 A2 .", bas, .46, bit=o, oda=.1)
    b.ritim("kanca", "D.tkD.DtkD.ttt", .86, 0, o)
    b.cal(gum(), kes["kanca"] + GENIS, .70)
    b.cal(zil(1.4, .4), kes["kanca"] + GENIS, .16, .6)
    for i, k in enumerate(("D4", "F#4", "A4", "D5")):
        b.cal(pirinc(hz(k), .46), kes["kanca"] + GENIS, .12, .3 + .13 * i)
    b.ezgi("kanca", "D3 . A3 D4", ud, .40, bas_=o, oda=.25)
    # köstebek: tıngır mıngır
    b.ezgi("giris", "D4 F#4 A4 . D5 A4 F#4 G4 A4 .", marimba, .40, oda=.35)
    b.ezgi("giris", "D2 . A2 . D2 . A2 . D3 .", bas, .48, oda=.1)
    b.ezgi("giris", ". . . . D6 . . . A5 .", flut, .10, oda=.5)
    b.ritim("giris", "K.hAK.hAKA", .72)
    # düşüş: kromatik iniş, sonra 85!
    o = VARIS / b.boy("derinlik")
    b.ezgi("derinlik", "D5 C#5 C5 B4 A#4 A4 G#4 G4", pizz, .46, bit=o, oda=.3)
    b.ezgi("derinlik", "D3 C#3 C3 B2 A#2 A2 G#2 G2", bas, .42, bit=o, oda=.1)
    b.ritim("derinlik", "DkDkDktt", .74, 0, o)
    b.cal(gum(), kes["derinlik"] + VARIS, .80)
    b.ezgi("derinlik", "D4 F#4 A4", ud, .46, bas_=o, oda=.25)
    b.ezgi("derinlik", "D2 . D2", bas, .48, bas_=o, oda=.1)
    # gökdelen: büyük, ağır
    o = KONDU / b.boy("bina")
    b.ezgi("bina", "A3 A#3 B3 C4", titrek, .22, bit=o, oda=.4)
    b.ritim("bina", "SSSS", .56, 0, o)
    b.cal(gum(), kes["bina"] + KONDU, .90)
    for i, k in enumerate(("D3", "A3", "D4", "F#4")):
        b.cal(pirinc(hz(k), .50), kes["bina"] + KONDU, .15, .3 + .13 * i)
    b.ezgi("bina", "D2 . D3 . A2 D2", bas, .50, bas_=o, oda=.1)
    b.ritim("bina", "K.hAKA", .74, o)
    # kalabalık: oyun havası
    b.ezgi("kisiler", "D5 F#5 G5 A5 G5 F#5", klarnet, .22, oda=.4)
    b.ezgi("kisiler", "D4 F#4 G4 A4 G4 F#4", ud, .40, oda=.25)
    b.ezgi("kisiler", "D2 . A2 D2 . A2", bas, .46, oda=.1)
    b.ritim("kisiler", "D.tDtk", .92)
    # hayvanlar: komik yürüyüş
    b.ezgi("hayvanlar", "D4 . F#4 . A4 . G4 F#4", klarnet, .22, oda=.35)
    b.ezgi("hayvanlar", "D3 A3 D3 A3 D3 A3 G2 A2", pizz, .46, oda=.2)
    b.ritim("hayvanlar", "K.h.K.hA", .72)
    # herkes yerleşiyor: oda oda yükselen kanun
    b.akor("sigar", "D3 A3 F#4 | G3 A#3 D4 | A3 C#4 E4", ped, .12)
    b.ezgi("sigar", "D4 F#4 A4 D5 . G4 A#4 D5 G5 . A4 C#5 E5 A5", kanun, .32, oda=.4)
    b.ezgi("sigar", "D4 . A4 . D4 G4 . D5 . G4 A4 . E5 .", marimba, .30, oda=.35)
    b.ezgi("sigar", "D2 . . A2 . G2 . . D3 . A2 . E3 A2", bas, .46, oda=.1)
    b.ritim("sigar", "D.tkD.DtkD.tkA", .86)
    # ahır: tembel klarnet
    b.ezgi("ahir", "G4 . A#4 A4 G4 F#4 D4", klarnet, .20, oda=.35)
    b.ezgi("ahir", "G2 . D3 . G2 . D3", pizz, .48, oda=.2)
    b.ritim("ahir", "K.h.K.h", .66)
    # kuyu
    b.ezgi("kuyu", "D5 A5 D6 A5", celesta, .26, oda=.6)
    b.ezgi("kuyu", "D2 . . A2", bas, .44, oda=.1)
    # baca: rüzgârla süzülen ney
    o = DIP / b.boy("baca")
    b.akor("baca", "G2 D3 A#3 | A2 E3 C#4", ped, .13)
    b.ezgi("baca", "A5 G5 F#5 D#5 D5", ney, .24, bit=o, oda=.6)
    b.ezgi("baca", "G2 . D3 . G2", bas, .42, bit=o, oda=.1)
    b.ezgi("baca", "A4 C#5 E5 A5 G5 E5 C#5", marimba, .36, bas_=o, oda=.35)
    b.ezgi("baca", "A2 . E3 . A2 . E3", bas, .46, bas_=o, oda=.1)
    b.ritim("baca", "K.hAK.A", .70, o)
    # baskın: savaş davulu
    b.ezgi("baskin", "D3 D3 D#3 D3 F3 D3 D#3 D3", yayli, .24, oda=.35)
    b.ezgi("baskin", "D2 . D2 D2 . D2 D2 D2", bas, .48, oda=.1)
    b.ritim("baskin", "B.BBB.BB", .82)
    # taş yuvarlanıyor: tırmanan gerilim, güm
    o = KAPAN / b.boy("yuvarla")
    b.ezgi("yuvarla", "D3 D#3 E3 F3 F#3 G3 G#3", titrek, .22, bit=o, oda=.4)
    b.ezgi("yuvarla", "D2 D2 D#2 D#2 E2 E2 F2", bas, .44, bit=o, oda=.1)
    b.ritim("yuvarla", "tktktkS", .74, 0, o)
    b.cal(gum(), kes["yuvarla"] + KAPAN, 1.0)
    b.ezgi("yuvarla", "D4 D5", ud, .46, bas_=o, oda=.25)
    # kapandı: çarpma, sonra dalga geçen klarnet
    o = .60 / b.boy("kapandi")
    b.cal(gum(), kes["kapandi"] + BAM, .75)
    b.ezgi("kapandi", "A4 F#4 D#4 D4 . A4", klarnet, .22, bas_=o, oda=.35)
    b.ezgi("kapandi", "D3 . A2 . D3 A2", pizz, .48, bas_=o, oda=.2)
    b.ritim("kapandi", "K.hAKA", .72, o)
    # 1963: eski plak havası
    b.akor("yil", "D3 F#3 A3 | G3 B3 D4", ped, .10)
    b.ezgi("yil", "F#4 . A4 . B4 A4 G4 . F#4", klarnet, .20, oda=.45)
    b.ezgi("yil", "D3 . A3 . D3 G2 . D3 .", pizz, .44, oda=.2)
    b.ritim("yil", "K.h.K.h.h", .60)
    # tadilat: balyozla aynı tempoda
    b.ezgi("tadilat", "D3 . D3 F3 . D3 G3 . F3 D3 . C3", pizz, .48, oda=.2)
    b.ezgi("tadilat", "D2 . . . D2 . . . F2 . . .", bas, .44, oda=.1)
    b.ezgi("tadilat", ". . D5 . . . D#5 . . . F5 .", celesta, .20, oda=.5)
    b.ritim("tadilat", "x.y.x.y.x.yt", .74)
    # delik: sessizlik, güm, ışık
    o = YIKIL / b.boy("delik")
    b.ezgi("delik", "D3 D#3 D3 D#3", titrek, .24, bit=o, oda=.4)
    b.cal(gum(), kes["delik"] + YIKIL, 1.0)
    b.cal(zil(1.5, .4), kes["delik"] + YIKIL, .15, .6)
    b.ezgi("delik", "D5 F#5 A5 D6 F#6", celesta, .26, bas_=o, oda=.6)
    b.akor("delik", "D3 A3 D4 F#4", yayli, .12)
    b.ezgi("delik", "D2 . . A2 D3", bas, .46, bas_=o, oda=.1)
    # son: oda oda yanan şehir, başa bağlanan ezgi
    b.cal(gum(), kes["gecit"], .60)
    b.akor("gecit", "D3 A3 F#4 | G3 D4 A#4 | A3 E4 C#5", yayli, .11)
    b.ezgi("gecit", "D4 F#4 A4 D5 G4 A#4 D5 A4 C#5 E5 A5", kanun, .34, oda=.4)
    b.ezgi("gecit", "D4 . A4 D4 G4 . D4 A4 . E4 A4", ud, .42, oda=.25)
    b.ezgi("gecit", "D2 . A2 . G2 . D3 A2 . E3 A2", bas, .48, oda=.1)
    b.ritim("gecit", "D.tkD.DtkDt", .90)
    b.cal(yukselis(.42), kes["gecit"] + b.boy("gecit") - .44, .18)
    return b.bitir()


def efekt(sure, kes, an):
    e = Efekt(sure, kes)
    # açılış
    e.an("kanca", .0, kuslar(.7, 5), .10, .7)
    e.an("kanca", DAL - .06, kayan_duduk(.80, 900, 260), .09, .5)
    e.an("kanca", DAL, hisirti(.80), .30, .5)
    for i in range(7):                                            # yanan odalar
        e.an("kanca", .80 + .085 * i, pat(1.5 - .10 * i), .10, .3 + .4 * (i % 2))
    e.an("kanca", GENIS - .55, hisirti(.55), .20, .5)
    e.an("kanca", GENIS, isilti(.6, 12), .14, .5)
    # köstebek
    e.an("giris", .04, pat(.6), .36, .35)
    e.an("giris", .06, boing(1.5), .15, .35)
    e.an("giris", .10, puf(), .22, .35)
    e.an("giris", .26, tahta_tik(), .34, .65)
    e.an("giris", .56, cik(1.1), .10, .35)
    # kovayla düşüş
    e.an("derinlik", .02, kayan_duduk(.94, 1250, 280), .12, .5)
    e.an("derinlik", .05, ruzgar(.90), .30, .5)
    for i in range(9):
        e.an("derinlik", .10 + .10 * i, tahta_tik(), .10, .3 if i % 2 else .7)
    e.an("derinlik", VARIS, kitap_gum(1.0), .55, .5)
    e.an("derinlik", VARIS + .02, boing(1.0), .14, .5)
    # gökdelen
    e.an("bina", .04, kayan_duduk(.60, 700, 170), .11, .6)
    e.an("bina", .10, hisirti(.50), .30, .6)
    e.an("bina", KONDU, kitap_gum(.7), .75, .55)
    e.an("bina", KONDU + .04, moloz(.6, 9), .16, .6)
    # insanlar, hayvanlar
    e.an("kisiler", .0, kalabalik(.95), .36, .5)
    e.an("hayvanlar", .10, mele(.50, 360), .13, .25)
    e.an("hayvanlar", .42, mo(.62, 165), .16, .35)
    e.an("hayvanlar", .30, anir(.70, 290), .07, .8)
    for i in range(8):
        e.an("hayvanlar", .05 + .135 * i, tokmak(), .06, .3 + .4 * (i % 2))
    # yerleşme
    for i in range(16):
        e.an("sigar", .08 + .072 * i, pat(1.0 + .07 * i), .12, .25 + .5 * ((i * 7) % 5) / 4)
    e.an("sigar", 1.40, mele(.40, 420), .06, .7)
    # ahır, kuyu
    e.an("ahir", .02, mo(.72, 150), .20, .35)
    e.an("ahir", .24, hisirti(.24), .30, .65)
    e.an("ahir", .27, pat(.8), .18, .65)
    e.an("ahir", .52, mele(.42, 350), .11, .7)
    e.an("kuyu", .15, sicrama(1.0), .50, .5)
    e.an("kuyu", .22, baloncuk(6, .3, 5, .9), .20, .5)
    # rüzgâr ve rüzgârgülü
    e.an("baca", .0, ruzgar(1.6), .42, .5)
    e.an("baca", .02, hisirti(.70), .30, .5)
    for i in range(20):
        a = DIP + .06 + .95 * (i / 20) ** .62
        e.an("baca", a, yaprak_sesi(), .085, .6)
    e.an("baca", DIP + .04, cik(.9, .16), .10, .4)
    # askerler
    e.an("baskin", .0, kalabalik(1.05, .62), .26, .5)
    for i in range(8):
        e.an("baskin", .02 + .135 * i, tokmak(), .13, .3 + .4 * (i % 2))
        e.an("baskin", .06 + .135 * i, metal(1.5 + .2 * (i % 3), .14), .045, .7 - .4 * (i % 2))
    # taş kapı
    e.an("yuvarla", .0, yuvarlanma(1.02), .40, .6)
    e.an("yuvarla", KAPAN, kitap_gum(.62), .90, .5)
    e.an("yuvarla", KAPAN + .03, puf(), .26, .5)
    e.an("yuvarla", KAPAN + .10, moloz(.35, 6), .12, .5)
    for i in range(4):
        e.an("kapandi", .02 + .075 * i, tokmak(), .10, .35 + .3 * (i % 2))
    e.an("kapandi", BAM, metal(.75, .7), .22, .35)
    e.an("kapandi", BAM + .03, metal(.95, .6), .18, .65)
    e.an("kapandi", BAM + .02, tokmak(), .40, .5)
    e.an("kapandi", BAM + .16, boing(1.2), .12, .5)
    e.an("kapandi", .70, raspberi(.62), .20, .5)
    e.an("kapandi", .64, isilti(.7, 9), .08, .3)
    # 1963
    for i in range(5):
        e.an("yil", .02 + .105 * i, yaprak_sesi(), .34, .3)
    e.an("yil", .02, kuslar(1.1, 6), .07, .7)
    for v in VURUS:
        e.an("yil", v, kitap_gum(1.1), .34, .6)
        e.an("yil", v + .04, tahta_tik(), .12, .6)
    # balyoz
    for i, v in enumerate(CEKIC):
        e.an("tadilat", v - .16, hisirti(.18), .22, .4)
        e.an("tadilat", v, kitap_gum(.85), .60, .5)
        e.an("tadilat", v, tokmak(), .40, .5)
        e.an("tadilat", v + .05, moloz(.42, 7), .16, .5)
        e.an("tadilat", v + .06, cik(1.0 + .15 * i), .09, .85)
    # duvar yıkılıyor
    e.an("delik", ONCE, kitap_gum(.8), .50, .5)
    e.an("delik", ONCE + .04, moloz(.30, 5), .12, .5)
    e.an("delik", YIKIL, kitap_gum(.55), .95, .5)
    e.an("delik", YIKIL + .02, moloz(.62, 15), .34, .5)
    e.an("delik", YIKIL + .06, isilti(.7, 14), .16, .5)
    # büyük keşif
    e.an("gecit", .12, hisirti(1.0), .24, .5)
    for i in range(11):
        e.an("gecit", .16 + .080 * i, pat(1.6 - .08 * i), .11, .3 + .4 * (i % 2))
    e.an("gecit", .95, isilti(.7, 14), .14, .5)
    return e.y


karistir = karistirici(muzik, efekt, .27, .55)
