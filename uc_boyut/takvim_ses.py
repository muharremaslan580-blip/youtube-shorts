"""'Türkiye bir gecede 585 yıl atladı' videosunun sesi: şenlikli yılbaşı teması, gece kutu müziği, çölde hicaz, mecliste marş, dominoda tırmanan pizzicato."""
from beste import (Beste, Efekt, boing, calar_zil, can, cark, celesta, fisek, flut, geri_vurus, gitar, gum, hisirti, horlama, hz, isilti, islik, kalabalik, karistirici, kayan_duduk,
                   kitap_gum, klarnet, koro, kuslar, marimba, ney, parti_dudugu, pat, ped, pirinc, pizz, puf, ruzgar, sihir, tahta_tik, tokmak, ud, yayli, yirtma, yukselis, zil)

SAYAC_DUR = 1.93                                       # takvim.py'deki anlar
KOPMA = 1.02
TAS = [.52 + .205 * (k + 1) for k in range(6)]
PUF = 2.26


def muzik(sure, kes):
    b = Beste(sure, kes)
    # açılış: do majör yılbaşı teması
    b.cal(gum(), 0, .60)
    b.cal(zil(2.0, .5), 0, .24, .6)
    b.akor("sayac", "C3 G3 E4 | A2 E3 C4 | F3 C4 A4 | G3 D4 B4", ped, .14)
    b.ezgi("sayac", "G5 C6 E6 C6 A5 C6 E6 A6 F5 A5 C6 F6 G5 B5 D6 G6", celesta, .22)
    b.ezgi("sayac", "G4 C5 E5 C5 A4 C5 E5 A5 F4 A4 C5 F5 G4 B4 D5 G5", marimba, .30)
    b.ezgi("sayac", "C3 G3 A2 E3 F3 C3 G3 D3", pizz, .44, oda=.3)
    b.ritim("sayac", "KhhhAhhhKhhhAhhh z.z.z.z.z.z.z.z.", .85)
    b.cal(yukselis(1.2), kes["sayac"] + SAYAC_DUR - 1.2, .24)
    b.cal(zil(2.0, .5), kes["sayac"] + SAYAC_DUR, .18, .4)
    b.akor("sayac", "C4 E4 G4", koro, .10)
    # gece: kutu müziği ve saat
    b.akor("gece", "F3 C4 A4", ped, .13)
    b.ezgi("gece", "C6 A5 F5 A5", celesta, .24)
    b.ritim("gece", "x.y.", .9)
    b.akor("yaprak", "F3 C4 A4 | D3 A3 F4 | Bb2 F3 D4 | C3 G3 E4", ped, .13)
    b.ezgi("yaprak", "C6 F6 C6 A5 F5 A5 D6 F6 D6 Bb5 G5 E5", celesta, .24)
    b.ezgi("yaprak", "F3 . . D3 . . Bb2 . . C3 . .", pizz, .34, oda=.4)
    b.ritim("yaprak", "x.y.x.y.x.y.", .95)
    b.cal(geri_vurus(.9), kes["kopar"] - .9, .40)
    # sabah: gitar ve flüt, yaprak kopunca ritim girer
    b.akor("kopar", "G3 D4 B4 | C3 G3 E4 | D3 A3 F#4", ped, .14)
    b.ezgi("kopar", "G3 D4 G4 B4 D5 B4 C4 E4 G4 C5 D4 F#4 A4 D5 A4 F#4", gitar, .26)
    b.ezgi("kopar", "D5 - G5 B5 - A5 E5 - G5 A5 - D6", flut, .11, gez=.1)
    b.ritim("kopar", "K.h.A.h.K.hh", .80, .42, 1)
    # uyandı: şaşkın üfleme
    b.akor("uyan", "B2 F3 Ab3 D4 *1.2 | C3 G3 C4 E4 *.8", pirinc, .15)
    b.ezgi("uyan", "D5 B4 Ab4 F4 E4 . C5 .", pizz, .40, oda=.3)
    b.ritim("uyan", "B...S.A.", .85)
    # Hicret: hicaz
    b.akor("hicret", "D3 A3 D4", ped, .13)
    b.ezgi("hicret", "D3 . A3 . Bb3 A3 F#3 . D3 . A3 . G3 F#3 Eb3 .", ud, .46, oda=.35)
    b.ezgi("hicret", "D5 - Eb5 F#5 G5 - F#5 Eb5 D5 - C5 D5 - - . .", ney, .17, gez=.1)
    b.ritim("hicret", "D.tkD.t.D.tkD.tk", .90)
    # Meclis: kısa marş
    b.akor("meclis", "C3 G3 C4 E4 | F2 C3 A3 C4 | G2 D3 B3 G4", pirinc, .16)
    b.ezgi("meclis", "G4 C5 E5 G5 F5 A5 G5 -", yayli, .30, oda=.5)
    b.ritim("meclis", "S..SS.SSS.SS B...B...B..B", .62)
    # domino: her taş bir nota, sonunda patlama
    t = kes["domino"]
    b.ezgi("domino", "A3 . A3 . A3 .", pizz, .34, bas_=0, bit=.17, oda=.3)
    for a, k in zip(TAS, ("A4", "B4", "C5", "D5", "E5", "A5")):
        b.cal(pizz(hz(k)), t + a, .55, .5, .4)
        b.cal(marimba(hz(k) * 2), t + a, .26, .6, .5)
    b.akor("domino", "A2 E3 C4 *1.75 | F2 C3 A3 *.6 | G2 D3 B3 *.65", ped, .15)
    b.cal(gum(), t + TAS[-1], .75)
    b.cal(zil(1.8, .5), t + TAS[-1], .26, .4)
    b.ezgi("domino", "F5 A5 C6 F6 G5 B5 D6 G6", celesta, .24, bas_=TAS[-1] / b.boy("domino"))
    b.ezgi("domino", "F2 F2 G2 G2", yayli, .40, bas_=TAS[-1] / b.boy("domino"), oda=.3)
    b.ritim("domino", "K.h.A.hh", .8, TAS[-1] / b.boy("domino"), 1)
    # doğum günü: komik klarnet, sakal uzadıkça tırmanır
    o = PUF / b.boy("pasta")
    b.ezgi("pasta", "C3 E4+G4 G2 E4+G4 C3 E4+G4 G2 E4+G4 C#3 F4+Ab4 Ab2 F4+Ab4 D3 F#4+A4 A2 F#4+A4", pizz, .34, bit=o, oda=.3)
    b.ezgi("pasta", "G4 . E4 G4 C5 . G4 . Ab4 . F4 Ab4 A4 Bb4 B4 C5", klarnet, .13, bit=o, gez=.1)
    b.ritim("pasta", "h.hhh.hhh.hhh.hh", .85, 0, o)
    t = kes["pasta"] + PUF
    kalan = b.boy("pasta") - PUF
    for i, k in enumerate(("C3", "G3", "C4", "E4", "G4")):       # "ta-daa"
        b.cal(pirinc(hz(k), kalan * .55), t + .10, .16, .3 + .1 * i)
    for i, k in enumerate(("G2", "D3", "B3", "F4", "G4")):
        b.cal(pirinc(hz(k), kalan * .36), t + .10 + kalan * .56, .15, .3 + .1 * i)
    b.ezgi("pasta", ". C5 E5 G5 C6 . B5 D6", marimba, .32, bas_=o)
    b.ritim("pasta", "K.hhA.hh", .85, o, 1)
    b.cal(yukselis(.6), kes["mutlu"] - .6, .24)
    # kapanış: tema döner, sol majörde kalıp açılışa bağlanır
    b.cal(gum(), kes["mutlu"], .70)
    b.cal(zil(2.0, .5), kes["mutlu"], .30, .4)
    b.akor("mutlu", "C3 G3 E4 | F3 C4 A4 | G3 D4 B4", ped, .14)
    b.akor("mutlu", "C4 E4 G4 | F4 A4 C5 | G4 B4 D5", koro, .13)
    b.ezgi("mutlu", "G5 C6 E6 G6 F5 A5 C6 F6 G5 B5 D6 G6", celesta, .22)
    b.ezgi("mutlu", "G4 C5 E5 G5 F4 A4 C5 F5 G4 B4 D5 G5", marimba, .30)
    b.ezgi("mutlu", "C3 G2 F2 C3 G2 D3", pizz, .44, oda=.3)
    b.ritim("mutlu", "K.hhA.hhKhAA z.z.z.z.z.z.", .85)
    return b.bitir()


def efekt(sure, kes, an):
    e = Efekt(sure, kes)
    # sayaç ve havai fişekler
    e.an("sayac", .0, fisek(1.6, 1.1), .42, .3)
    e.an("sayac", .08, cark(SAYAC_DUR - .08), .50, .5)
    e.an("sayac", .22, islik(.40), .16, .6)
    e.an("sayac", .62, fisek(1.5, .9), .42, .7)
    e.an("sayac", 1.35, fisek(1.3, 1.2), .20, .8)
    e.an("sayac", SAYAC_DUR, tokmak(), .45)
    e.an("sayac", SAYAC_DUR, can(1318, 1.2), .24)
    e.an("sayac", SAYAC_DUR + .02, isilti(.9, 14), .18, .5)
    e.an("sayac", SAYAC_DUR + .52, fisek(.9, 1.0), .34, .35)
    # gece
    e.an("gece", .06, horlama(.92), .34, .5)
    e.an("gece", .0, ruzgar(e.boy("gece")), .10)
    e.an("yaprak", .10, horlama(.95), .15, .35)
    e.an("yaprak", 2.75, can(587, 2.6), .70, .55)
    e.an("yaprak", 2.80, hisirti(.35), .5, .5)
    # sabah ve kopan yaprak
    e.an("kopar", .0, kuslar(2.6, 8), .10, .35)
    e.an("kopar", KOPMA + .02, yirtma(.42), .62, .5)
    e.an("kopar", KOPMA + .40, hisirti(.55), .50, .35)
    e.an("kopar", KOPMA + .34, isilti(1.2, 18), .20, .55)
    e.an("kopar", KOPMA + .36, pat(.9), .35)
    # uyandı
    e.an("uyan", .0, calar_zil(.85), .17, .72)
    e.an("uyan", .06, boing(1.0), .40, .5)
    e.an("uyan", .26, pat(1.2), .36, .62)
    e.an("uyan", .33, pat(1.5), .32, .7)
    # çöl: yıllar yanıyor
    e.an("hicret", .0, ruzgar(e.boy("hicret")), .22)
    for a, f, p in ((.05, 523, .5), (1.05, 587, .65), (1.45, 659, .35), (1.90, 784, .65), (2.45, 1047, .5)):
        e.an("hicret", a, can(f, 1.3), .26 if f < 1000 else .42, p)
    for a, p in ((1.15, .7), (1.60, .3), (2.05, .7)):
        e.an("hicret", a, hisirti(.35), .55, p)
    e.an("hicret", 2.45, sihir(.7), .20)
    # meclis: eller, dönen levha, tokmak
    for i in range(5):
        e.an("meclis", .08 + .075 * i, hisirti(.22), .34, .25 + .12 * i)
    e.an("meclis", .0, kalabalik(e.boy("meclis"), .8), .16)
    e.an("meclis", .42, hisirti(.40), .8, .5)
    e.an("meclis", .78, tokmak(), .95)
    e.an("meclis", .98, tokmak(), .60)
    e.an("meclis", .82, isilti(.8, 10), .14)
    # domino
    for i, a in enumerate(TAS[:-1]):
        e.an("domino", a, tahta_tik(), .95, .38 + .05 * i)
        e.an("domino", a, kitap_gum(1.6), .28, .38 + .05 * i)
    e.an("domino", TAS[-1], kitap_gum(.8), 1.0)
    e.an("domino", TAS[-1], can(1175, 1.4), .34)
    e.an("domino", TAS[-1] + .04, isilti(1.0, 16), .20)
    # pasta
    e.an("pasta", .42, pat(.8), .55, .35)
    e.an("pasta", .55, kayan_duduk(1.50, 330, 1250), .20, .4)
    e.an("pasta", PUF, puf(), 1.0, .4)
    e.an("pasta", PUF + .10, parti_dudugu(.42, 392), .34, .62)
    e.an("pasta", PUF + .16, kalabalik(1.2, 1.15), .30)
    e.an("pasta", PUF + .74, parti_dudugu(.30, 494), .24, .4)
    # kapanış
    e.an("mutlu", .0, cark(.30, 30, 60), .40)
    e.an("mutlu", .30, tokmak(), .70)
    e.an("mutlu", .02, fisek(1.4, 1.0), .45, .7)
    e.an("mutlu", .30, fisek(1.2, 1.15), .40, .5)
    e.an("mutlu", .55, fisek(1.0, .9), .36, .25)
    e.an("mutlu", 1.05, fisek(.5, 1.1), .30, .4)
    e.an("mutlu", .10, kalabalik(1.4, 1.1), .34)
    return e.y


karistir = karistirici(muzik, efekt, .27, .52)         # efekt çok: konuşma öne çıksın
