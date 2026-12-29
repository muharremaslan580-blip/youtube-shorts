"""'Dünya Kupası'nı köpek buldu' videosunun sesi: sinsi hırsız ezgisi, Westminster çanları, dedektif cazı, tırıs, büyük fanfar, törensel trampet; sonda soru işareti."""
from beste import (Beste, Efekt, bas, boing, calar_zil, can, celesta, geri_vurus, gicirti, gum, hav, hisirti, hz, isilti, kagit_patlamasi, kalabalik, karistirici, kayan_duduk, kitap_gum, klarnet, kokla,
                   korna, koro, marimba, parti_dudugu, pat, ped, pirinc, pizz, polis_dudugu, sihir, soru, tahta_tik, tokmak, yayli, yirtma, yukselis, zil)

ALARM, KOPEK, BULDU, KUPA, MADALYA = .60, .48, 1.18, .42, .46        # pickles.py'deki anlar
KIRIK, CEKIS, SORU = 1.42, 2.42, 1.02
GUN = [.16 + .215 * i for i in range(7)]


def muzik(sure, kes):
    b = Beste(sure, kes)
    # hırsız: parmak ucunda mi minör, alarmda dağılır
    o = ALARM / b.boy("hirsiz")
    b.akor("hirsiz", "E3 B3 G4", ped, .12)
    b.ezgi("hirsiz", "E3 F#3 G3 Bb3", pizz, .52, bit=o, oda=.3)
    b.ezgi("hirsiz", "B4 Bb4 G4 E4", klarnet, .13, bit=o, gez=.1)
    b.ezgi("hirsiz", "E4 G4 Bb4 C#5 E5 G5", pizz, .42, bas_=o, oda=.3)
    b.ritim("hirsiz", "x.y.SSSSSSSS", .80)
    # köpek: sol majör, neşeli
    b.cal(gum(), kes["kopek"], .55)
    b.akor("kopek", "G2 D3 B3 | C3 G3 E4", ped, .15)
    b.ezgi("kopek", "G2 B3+D4 D3 B3+D4 C3 E4+G4 G2 E4+G4", pizz, .42, oda=.3)
    b.ezgi("kopek", "G4 B4 D5 G5 E5 G5 C6 E6", marimba, .32)
    b.ritim("kopek", "K.hhA.hh", .82)
    # Londra: Westminster çeyrek çanı (halk malı), yürüyüş yaylıları
    b.akor("londra", "C3 G3 E4 | F2 C3 A3 | G2 D3 B3 | C3 G3 E4", ped, .15)
    b.ezgi("londra", "C3 . G2 . F2 . C3 . G2 . D3 . C3 . G2 .", pizz, .42, oda=.3)
    b.ezgi("londra", "E5 G5 C6 G5 F5 A5 C6 A5 G5 B5 D6 B5 E5 G5 C6 E6", celesta, .15)
    b.ritim("londra", "K.h.A.h.K.h.A.hh", .70)
    # vitrin boş: sus, sonra "vah vah"
    b.akor("sergi", "Ab2 D3 F3 B3", ped, .14)
    b.ezgi("sergi", "B4 F5 D5 Ab4 . . . .", pizz, .42, oda=.4)
    for i, (k, d) in enumerate((("F4", .20), ("E4", .20), ("Eb4", .20), ("D4", .46))):
        b.cal(pirinc(hz(k), d), kes["sergi"] + .62 + .24 * i, .16, .5)
    b.ritim("sergi", "B.......", .8)
    # polis: yürüyen bas, fırça zil
    o = 1.72 / b.boy("polis")
    b.akor("polis", "E3 B3 G4 *1.72 | A2 E3 C4 *.56 | B2 F#3 A3 D#4 *.56", ped, .12)
    b.ezgi("polis", "E2 G2 A2 Bb2 B2 D3 E3 D3", bas, .46, bit=o, oda=.2)
    b.ezgi("polis", "E3 G3 A3 Bb3 B3 D4 E4 D4", pizz, .34, bit=o, oda=.3)
    b.ezgi("polis", ". . E5 G5 - Bb5 A5 G5 . E5 G5 E5 D5 - . .", klarnet, .11, bit=o, gez=.1)
    b.ritim("polis", "h.hhA.hhh.hhA.hh", .80, 0, o)
    for i, (k, d) in enumerate((("C4", .24), ("B3", .24), ("Bb3", .24), ("A3", .50))):
        b.cal(pirinc(hz(k), d), kes["polis"] + 1.76 + .26 * i, .15, .4)
    # Pickles: tırıs
    b.akor("kokla", "G2 D3 B3 | D3 A3 F#4", ped, .13)
    b.ezgi("kokla", "G2 D4 B3 D4 D3 F#4 A3 F#4", pizz, .44, oda=.3)
    b.ezgi("kokla", "D5 . B4 D5 G5 . F#5 A5", marimba, .28)
    b.ritim("kokla", "K.hhA.hh", .75)
    # paket: merak, büyüyen titreyiş
    o = BULDU / b.boy("paket")
    b.akor("paket", "E3 B3 G4 *1.18 | C3 G3 E4 *.45 | D3 A3 F#4 *.45", ped, .14)
    b.ezgi("paket", "E5 . G5 . F#5 . B4 . E5 . G5 .", celesta, .22, bit=o)
    b.ezgi("paket", "E4 F#4 G4 A4", yayli, .22, bit=o, oda=.7)
    b.ezgi("paket", "E5 G5 C6 D6 F#6 A6", celesta, .24, bas_=o)
    b.ritim("paket", "x.y.x.y.", .85, 0, o)
    b.cal(yukselis(.8), kes["kupa"] - .55, .24)
    b.cal(geri_vurus(.7), kes["kupa"] + KUPA - .7, .34)
    # kupa: koro ve fanfar
    t, kal = kes["kupa"] + KUPA, b.boy("kupa") - KUPA
    o = KUPA / b.boy("kupa")
    b.ritim("kupa", "SSSSSSSS", .55, 0, o)
    b.cal(gum(), t, .80)
    b.cal(zil(2.2, .5), t, .32, .4)
    b.akor("kupa", "D3 A3 F#4 *.42 | G2 D3 B3 G4 *1.5", ped, .16)
    b.akor("kupa", "A3 D4 F#4 *.42 | B3 D4 G4 *1.5", koro, .17)
    b.ezgi("kupa", "G4 G4 G4 B4 D5 - G5 -", pirinc, .17, bas_=o, oda=.8, gez=.1)
    b.ezgi("kupa", "G5 B5 D6 G6 B5 D6 G6 B6", celesta, .20, bas_=o)
    b.ritim("kupa", "K.hhA.hhKhAA", .85, o, 1)
    # şampiyon: marş
    b.akor("sampiyon", "C3 G3 E4 | F2 C3 A3 | G2 D3 B3", ped, .14)
    b.ezgi("sampiyon", "E5 - G5 C6 - A5 G5 - E5 D5 G5 B5", pirinc, .15, oda=.8, gez=.1)
    b.ezgi("sampiyon", "C4 E4 G4 E4 F4 A4 C5 A4 G4 B4 D5 B4", yayli, .22, oda=.5)
    b.ezgi("sampiyon", "C3 G2 F2 C3 G2 D3", pizz, .42, oda=.3)
    b.ritim("sampiyon", "K.S.KSS.K.S.KSSS", .80)
    # madalya: trampet, sonra selam
    o = MADALYA / b.boy("madalya")
    b.ritim("madalya", "SSSSSSSSSSSS", .60, 0, o)
    b.cal(gum(), kes["madalya"] + MADALYA, .60)
    b.cal(zil(1.8, .5), kes["madalya"] + MADALYA, .28, .5)
    b.akor("madalya", "G2 D3 B3 *.46 | C3 G3 E4 *.65 | D3 A3 F#4 *.64", ped, .14)
    b.ezgi("madalya", "C5 E5 G5 C6 D5 F#5 A5 D6", marimba, .32, bas_=o)
    b.ezgi("madalya", "C3 G4 G2 G4 D3 A4 A2 A4", pizz, .42, bas_=o, oda=.3)
    b.ezgi("madalya", "G5 - E5 G5 A5 - F#5 -", klarnet, .11, bas_=o, gez=.1)
    b.ritim("madalya", "K.hhA.hh", .80, o, 1)
    # 1983: hırsız ezgisi geri gelir
    o = KIRIK / b.boy("yeniden")
    q = CEKIS / b.boy("yeniden")
    b.akor("yeniden", "E3 B3 G4 *1.42 | C3 F#3 Bb3 E4 *1.0 | B2 F#3 A3 D#4 *.54", ped, .13)
    b.ezgi("yeniden", "E3 . F#3 . G3 . Bb3 . A3 . G3 .", pizz, .48, bit=o, oda=.3)
    b.ezgi("yeniden", "B4 - - Bb4 - - G4 - - E4 - -", klarnet, .12, bit=o, gez=.1)
    b.ritim("yeniden", "x.y.x.y.x.y.", .85, 0, o)
    b.cal(gum(), kes["yeniden"] + KIRIK, .62)
    b.ezgi("yeniden", "E3 . G3 . Bb3 . C#4 .", pizz, .46, bas_=o, bit=q, oda=.3)
    b.ezgi("yeniden", "E5 Eb5 D5 C#5", klarnet, .12, bas_=o, bit=q, gez=.1)
    b.ritim("yeniden", "h.hhh.hh", .80, o, q)
    for i, k in enumerate(("B3", "D#4", "F#4", "A4")):
        b.cal(pirinc(hz(k), .30), kes["yeniden"] + CEKIS, .14, .3 + .12 * i)
    # hâlâ kayıp: cevapsız kalan ezgi, başa bağlanır
    o = SORU / b.boy("kayip")
    b.akor("kayip", "A2 E3 C4 *1.02 | B2 F#3 A3 D#4 *.77", ped, .14)
    b.ezgi("kayip", "A2 C3 E3 F#3", bas, .42, bit=o, oda=.2)
    b.ezgi("kayip", "A3 C4 E4 F#4", pizz, .40, bit=o, oda=.3)
    b.ezgi("kayip", "E5 - C5 - A4 - B4 -", klarnet, .13, bit=o, gez=.1)
    b.ezgi("kayip", "B4 D#5 F#5 A5 B5 .", celesta, .26, bas_=o)
    b.ritim("kayip", "h.hhA.hhh.hhA.S.", .78)
    return b.bitir()


def efekt(sure, kes, an):
    e = Efekt(sure, kes)
    # hırsız
    e.an("hirsiz", ALARM, calar_zil(.60), .15, .7)
    e.an("hirsiz", ALARM + .02, boing(1.2), .26, .5)
    e.an("hirsiz", .84, kayan_duduk(.36, 480, 1500), .15, .7)
    # köpek
    e.an("kopek", KOPEK, hav(1.0), .62, .4)
    e.an("kopek", KOPEK + .26, hav(1.12), .46, .4)
    e.an("kopek", KOPEK + .02, isilti(.8, 14), .14, .6)
    # Londra: çan ve otobüs
    for a, f in ((.10, 659), (.62, 523), (1.14, 587), (1.66, 392)):
        e.an("londra", a, can(f, 1.7), .27, .35)
    e.an("londra", .95, korna(), .13, .7)
    e.an("londra", .15, hisirti(1.5), .26, .7)
    # sergi
    e.an("sergi", .12, boing(.85), .30, .6)
    e.an("sergi", .55, soru(), .26, .7)
    # polis: her gün bir çarpı
    e.an("polis", .02, polis_dudugu(.30), .09, .4)
    for i, a in enumerate(GUN):
        e.an("polis", a, pat(.8 + .07 * i), .32, .2 + .1 * i)
        e.an("polis", a, tahta_tik(), .50, .2 + .1 * i)
    e.an("polis", 1.74, hisirti(.30), .40, .5)
    # Pickles
    e.an("kokla", .04, kokla(3), .34, .5)
    e.an("kokla", .52, kokla(4), .34, .55)
    for i in range(8):
        e.an("kokla", .05 + .165 * i, tahta_tik(), .20, .40 + .03 * i)
    e.an("kokla", 1.08, soru(1.3), .10, .6)
    # paket
    e.an("paket", .05, hisirti(.45), .16, .3)
    e.an("paket", .62, kokla(4), .22, .4)
    e.an("paket", BULDU, sihir(.8), .18, .55)
    e.an("paket", BULDU + .06, hav(1.05), .46, .3)
    # kupa
    e.an("kupa", .02, hisirti(.40), .60, .6)
    e.an("kupa", KUPA, kagit_patlamasi(), .60, .6)
    e.an("kupa", KUPA + .05, isilti(1.3, 20), .20, .6)
    e.an("kupa", KUPA + .10, hav(1.1), .34, .25)
    # şampiyon
    e.an("sampiyon", .0, kalabalik(e.boy("sampiyon"), 1.15), .34)
    e.an("sampiyon", .40, parti_dudugu(.40, 440), .15, .25)
    e.an("sampiyon", 1.05, parti_dudugu(.34, 523), .13, .75)
    # madalya
    e.an("madalya", MADALYA, can(1175, 1.3), .24)
    e.an("madalya", MADALYA + .02, kalabalik(1.2, 1.1), .22)
    for a, p in ((.52, .2), (.78, .8), (1.08, .3), (1.34, .7), (1.52, .2)):
        e.an("madalya", a, tahta_tik(), .42, p)
    e.an("madalya", MADALYA + .30, hav(1.0), .42, .5)
    # 1983
    e.an("yeniden", .74, gicirti(.62), .26, .6)
    e.an("yeniden", KIRIK, kitap_gum(.8), .80, .5)
    e.an("yeniden", KIRIK + .01, yirtma(.30), .42, .5)
    for i in range(4):
        e.an("yeniden", KIRIK + .16 + .09 * i, tahta_tik(), .34, .3 + .13 * i)
    e.an("yeniden", CEKIS, kayan_duduk(.20, 420, 1250), .16, .5)
    e.an("yeniden", CEKIS + .20, tokmak(), .34)
    # hâlâ kayıp
    e.an("kayip", .52, hisirti(.24), .34, .5)
    for i in range(3):
        e.an("kayip", SORU + .08 * i, pat(1.1 + .2 * i), .32, .4 + .12 * i)
    e.an("kayip", SORU + .26, soru(1.1), .24, .55)
    return e.y


karistir = karistirici(muzik, efekt, .27, .55)
