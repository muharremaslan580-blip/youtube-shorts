"""'Göbeklitepe' videosunun sesi: davullu, neyli, kanunlu muzip Anadolu havası; doğum günü şarkısı esintisi, ip gıcırtısı, taş düşmesi, tilki ve yılan sesleri."""
from beste import (Beste, Efekt, bas, boing, can, celesta, dum, ezilme, flut, gicirti, gum, hisirti, hz, isilti, kalabalik, kanun, karistirici, kayan_duduk, kitap_gum, klarnet, marimba, ney, parti_dudugu, pat,
                   ped, pirinc, pizz, puf, ruzgar, sihir, soru, tahta_tik, teremin, titrek, ud, yayli, yukselis, zil)

DIK = .60                                                       # gobeklitepe.py: taşın dikildiği an (çekim boyunun oranı)


def muzik(sure, kes):
    b = Beste(sure, kes)
    # açılış: ağır başlı dede (bas klarnet), minik bebek (celesta)
    b.cal(gum(), kes["kanca"], .60)
    b.akor("kanca", "D3 A3 F4 | A2 E3 C#4", ped, .13)
    b.ezgi("kanca", "D3 . F3 . E3 . C#3 .", klarnet, .22, oda=.4)
    b.ezgi("kanca", ". . . A5 . D6 . A5", celesta, .24, oda=.5)
    b.ezgi("kanca", "D2 . A2 . A2 . E2 .", pizz, .46, oda=.3)
    b.ritim("kanca", "D.t.D.tk", .80)
    # pastalar: doğum günü havası
    b.akor("pasta", "F3 A3 C4 | C3 G3 E4 | F3 A3 C4 F4", ped, .12)
    b.ezgi("pasta", "C5 C5 D5 C5 F5 E5", parti_dudugu_, .11, oda=.4)
    b.ezgi("pasta", "F4 A4 C5 G4 C5 E5 F4 A4 C5 F5 C5 A4", marimba, .32, oda=.4)
    b.ezgi("pasta", "F2 . . C3 . . F2 . C3 F2 . .", bas, .44, oda=.15)
    b.ritim("pasta", "K.AK.AK.AKAA", .72)
    # Urfa: geniş, neyli
    b.akor("urfa", "D3 A3 D4 F4 | Bb2 F3 D4", ped, .15)
    b.ezgi("urfa", "A4 - - Bb4 A4 G4 A4 - - F4 G4 A4", ney, .24, oda=.9)
    b.ezgi("urfa", "D4 F4 A4 D5 A4 F4 Bb3 D4 F4 Bb4 F4 D4", kanun, .26, gez=.7)
    b.ezgi("urfa", "D2 - - A2 - - Bb1 - - F2 - -", bas, .42, oda=.2)
    b.ritim("urfa", "D.tkD.t.D.tkDtk.", .78)
    # inşa: gerilen iş havası, taş oturunca açılıyor
    o = DIK
    b.akor("yil", "D3 A3 *1.0 | E3 A3 C#4 *1.0", titrek, .13)
    b.ezgi("yil", "D3 D3 . D3 E3 E3 . E3 F3 F3 . F3 G3 G3 A3 A3", pizz, .48, bit=o, oda=.3)
    b.ezgi("yil", "D4 - E4 - F4 - G4 A4", yayli, .22, bit=o, oda=.5)
    b.ritim("yil", "D..tD..tD..tDtDt", .90, 0, o)
    b.cal(yukselis(.7), kes["yil"] + b.boy("yil") * o - .70, .22)
    b.cal(gum(), kes["yil"] + b.boy("yil") * o, .85)
    for i, k in enumerate(("D3", "A3", "D4", "F#4", "A4")):
        b.cal(pirinc(hz(k), .8), kes["yil"] + b.boy("yil") * o + .02, .17, .3 + .1 * i)
    b.ezgi("yil", "D5 F#5 A5 D6 A5 F#5", kanun, .28, bas_=o + .06, oda=.6)
    b.ezgi("yil", "D2 . . D2 A2 .", bas, .44, bas_=o, oda=.2)
    # zürafa: uzayan boyun, sonra şaşkınlık
    b.akor("boy", "C3 G3 E4 | F#2 C3 Eb4 A4", ped, .12)
    b.ezgi("boy", "C4 E4 G4 B4 C5 E5 G5 C6 . . . . . . . .", marimba, .34, oda=.4)
    b.ezgi("boy", ". . . . . . . . Eb5 - C5 - A4 - F#4 -", klarnet, .20, oda=.5)
    b.ezgi("boy", "C2 . G2 . C2 . G2 . F#2 . . . F#2 . . .", bas, .44, oda=.15)
    b.ritim("boy", "K.h.A.h.K.h.A.hh", .70)
    # tilki: sinsi pizzicato
    b.akor("tilki", "D3 A3 C4", ped, .11)
    b.ezgi("tilki", "D4 . F4 D4 . Ab4 G4 F4", pizz, .46, oda=.4)
    b.ezgi("tilki", "D2 . . . D2 . A2 .", bas, .44, oda=.15)
    b.ritim("tilki", "D.tkD.tk", .80)
    # yılan: kıvrılan ney
    b.akor("yilan", "D3 Ab3 C4 | D3 G3 Bb3", titrek, .13)
    b.ezgi("yilan", "D5 Eb5 F#5 Eb5 G5 F#5 Eb5 D5 C5 D5", ney, .20, oda=.7)
    b.ezgi("yilan", "D3 . . A3 . . D3 . A3 .", ud, .40, oda=.4)
    b.ritim("yilan", "D.tktkD.tktk", .82)
    # tarım yok: duraksayan soru
    b.akor("bugday", "G2 D3 B3 | E3 B3 G4", ped, .11)
    b.ezgi("bugday", "G3 . B3 . D4 . . . C#4 . . .", pizz, .46, oda=.4)
    b.ezgi("bugday", ". . . . . . D5 F5 . . C#5 E5", klarnet, .17, oda=.5)
    b.ritim("bugday", "x.y.x.y.x.y.", .85)
    # final: halay
    b.akor("avci", "D3 A3 F#4 | G3 B3 D4 | A3 C#4 E4 | D3 A3 D4 F#4", ped, .13)
    b.ezgi("avci", "D5 E5 F#5 D5 G5 F#5 E5 D5 C#5 D5 E5 C#5 D5 A4 D5 .", kanun, .32, oda=.5)
    b.ezgi("avci", "D5 - F#5 - G5 - E5 - C#5 - E5 - D5 - - .", flut, .15, oda=.6)
    b.ezgi("avci", "D2 . A2 . G2 . D3 . A2 . E2 . D2 . D2 .", bas, .46, oda=.15)
    b.ritim("avci", "D.tkD.tkD.tkDtDt K...K...K...K.K.", .85)
    b.cal(yukselis(.40), kes["avci"] + b.boy("avci") - .42, .20)
    return b.bitir()


def parti_dudugu_(f, d):
    return parti_dudugu(max(.12, d), f)


def efekt(sure, kes, an):
    e = Efekt(sure, kes)
    # açılış
    e.an("kanca", .0, hisirti(.30), .30, .5)
    e.an("kanca", .42, boing(1.5), .16, .6)
    e.an("kanca", .45, isilti(.7, 14), .14, .6)
    for i in range(2):
        e.an("kanca", .10 + .66 * i, tahta_tik(), .22, .3)
    # pasta
    e.an("pasta", .0, kitap_gum(.6), .30, .5)
    e.an("pasta", .02, kalabalik(1.1, 1.1), .16, .5)
    # Urfa
    e.an("urfa", .0, ruzgar(e.boy("urfa")), .20, .4)
    # inşa
    o = e.boy("yil") * DIK
    for i in range(3):
        e.an("yil", .08 + .50 * i, gicirti(.40, .55 + .06 * i), .13, .4)
    e.an("yil", o, dum(48, .5), .85, .45)
    e.an("yil", o + .01, ezilme(.6, .5, 4), .34, .45)
    e.an("yil", o + .10, puf(), .22, .5)
    # zürafa
    e.an("boy", .0, kayan_duduk(.50, 330, 990), .13, .6)
    e.an("boy", .60, soru(1.0), .16, .6)
    e.an("boy", .72, isilti(.7, 14), .12, .4)
    # tilki
    e.an("tilki", .28, ezilme(1.3, .30, 3), .26, .5)
    for i in range(4):
        e.an("tilki", .34 + .19 * i, pat(1.4 + .1 * (i % 2)), .16, .4 + .06 * i)
    # yılan: tıslama
    for i in range(3):
        e.an("yilan", .04 + .46 * i, hisirti(.40), .20, .3 + .2 * i)
    # soru işaretleri
    for i, f in enumerate((.30, .50, .68)):
        e.an("bugday", f, soru(.9 + .12 * i), .20, (.3, .7, .2)[i])
    # final
    e.an("avci", .0, kitap_gum(.8), .40, .5)
    e.an("avci", .10, kalabalik(1.6, 1.0), .16, .5)
    e.an("avci", .52, puf(), .22, .5)
    e.an("avci", .54, isilti(1.0, 18), .10, .5)
    e.an("avci", e.boy("avci") - .40, hisirti(.40), .40, .5)
    return e.y


karistir = karistirici(muzik, efekt, .27, .55)
