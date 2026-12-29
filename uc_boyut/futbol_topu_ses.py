"""'Futbol topu neden siyah beyaz' videosunun sesi: 70'ler funk'ı (klavinet, bas, pirinç), Meksika borazanları, cızırtılı televizyon ve tokat, 12 + 20 basamaklı tırmanış, bayram havası."""
from beste import (Beste, Efekt, alkis, bas, boing, cam_sesi, can, celesta, cizirti, flut, gicirti, gitar, gum, hisirti, hz, isilti, kalabalik, karistirici, kayan_duduk, kitap_gum, klarnet, klavinet, koro,
                   marimba, pat, ped, piyano, pirinc, pizz, puf, saplak, sihir, soru, tokmak, tv_mac, yayli, yukselis, zil)

SIYAH, BEYAZ, VUR, DUS, DOK = 1.77, 2.10, .46, .14, .36                      # futbol_topu.py'deki anlar
ON2 = [.62 + .042 * i for i in range(12)]
YIRMI = [.13 + .020 * i for i in range(20)]
TAM = .51


def muzik(sure, kes):
    b = Beste(sure, kes)
    # patlayan televizyon: mi minör funk
    b.cal(gum(), kes["patlak"], .70)
    b.cal(zil(1.8, .5), kes["patlak"], .24, .4)
    for i, k in enumerate(("E3", "B3", "E4", "G4")):
        b.cal(pirinc(hz(k), .34), kes["patlak"], .17, .3 + .12 * i)
    b.akor("patlak", "E3 B3 D4 | A2 E3 G3 C#4", ped, .12)
    b.ezgi("patlak", "E4 . G4 E4 . A4 B4 A4 A4 . C#5 A4 . B4 D5 E5", klavinet, .34, oda=.3)
    b.ezgi("patlak", "E2 . E2 G2 . E2 A2 B2 A2 . A2 C#3 . A2 B2 D3", bas, .46, oda=.15)
    b.ritim("patlak", "K.hhA.hKK.hhA.hh", .86)
    for t, a in ((SIYAH, ("E3", "G3", "B3", "E4")), (BEYAZ, ("G3", "B3", "E4", "G4"))):
        for i, k in enumerate(a):
            b.cal(pirinc(hz(k), .20), kes["patlak"] + t, .17, .3 + .12 * i)
    # Meksika: üçlü aralıkla borazanlar, gitar
    b.cal(gum(), kes["meksika"], .50)
    b.akor("meksika", "G2 D3 B3 | D3 A3 F#4", ped, .11)
    b.ezgi("meksika", "D5+B4 . D5+B4 E5+C5 D5+B4 . B4+G4 . C5+A4 . C5+A4 D5+B4 C5+A4 . A4+F#4 .", pirinc, .145, oda=.6, gez=.1)
    b.ezgi("meksika", "G2 B3+D4 D3 B3+D4 D3 A3+C4 A2 A3+C4", gitar, .40, oda=.3)
    b.ritim("meksika", "KhhhAhhhKhhhAhAA", .74)
    # salon: rahat funk
    b.akor("oda", "C3 G3 Bb3 E4", ped, .14)
    b.ezgi("oda", "C4 . Eb4 E4 . G4 Bb4 G4", klavinet, .34, oda=.3)
    b.ezgi("oda", "C2 . . C2 Eb2 E2 . G2", bas, .46, oda=.15)
    b.ritim("oda", "K.hhA.hh", .80)
    # ekran: cızırtıda bekleyiş, tokatla yerine oturan melodi
    o = VUR / b.boy("ekran")
    b.ezgi("ekran", "B3 C4 B3 C4", yayli, .26, bit=o, oda=.4)
    t = kes["ekran"] + VUR
    for i, k in enumerate(("F3", "C4", "F4", "A4")):
        b.cal(pirinc(hz(k), .30), t, .16, .3 + .12 * i)
    b.akor("ekran", "F2 C3 A3 *.46 | F2 C3 Eb4 A4 *1.39", ped, .12)
    b.ezgi("ekran", "F4 . A4 F4 . C5 D5 C5 . A4 F4 .", klavinet, .34, bas_=o, oda=.3)
    b.ezgi("ekran", "F2 . . F2 A2 . C3 . D3 C3 . A2", bas, .46, bas_=o, oda=.15)
    b.ritim("ekran", "K.hhA.hhK.AA", .80, o, 1)
    # eski top: tombul bas adımlar
    b.akor("eski", "D3 A3 F4", ped, .11)
    b.ezgi("eski", "D2 . A2 . D2 .", pirinc, .30, oda=.4)
    b.ezgi("eski", ". F4 . D4 . A3", klarnet, .15, oda=.5)
    b.ritim("eski", "K.S.KS", .70)
    # top nerede, görünmüyor: parmak ucunda
    b.ezgi("kayip", "E3 . F3 . F#3 . G3 .", pizz, .48, oda=.35)
    b.ezgi("kayip", ". B4 . Bb4 . B4 . C5", klarnet, .12, oda=.6)
    b.ritim("kayip", "x.y.x.y.", .95)
    b.ezgi("aile", "G#3 . E3 . G#3 . B3 . D4 .", pizz, .48, oda=.35)
    b.ezgi("aile", "D5 - C#5 . D5 - C#5 . F5 -", klarnet, .12, oda=.6)
    b.ritim("aile", "x.y.x.y.KK", .90)
    # 12 siyah: her parçaya bir basamak
    b.akor("siyah12", "A2 E3 A3 *.62 | A2 E3 G3 C#4 *.93", ped, .13)
    b.ezgi("siyah12", "A2 . E3 A2 . G2", bas, .44, bit=.40, oda=.15)
    b.ritim("siyah12", "K.hhA.", .72, 0, .40)
    for a, k in zip(ON2, "A3 B3 C#4 D4 E4 F#4 G4 A4 B4 C#5 D5 E5".split()):
        b.cal(marimba(hz(k)), kes["siyah12"] + a + .16, .38, .5)
        b.cal(piyano(hz(k) / 2, .3), kes["siyah12"] + a + .16, .20, .5)
    b.cal(yukselis(.42), kes["beyaz20"] - .40, .16)
    # 20 beyaz: hızlı tırmanış, tamamlanınca akor
    for i, a in enumerate(YIRMI):
        b.cal(celesta(hz("A4") * 2 ** ([0, 2, 4, 5, 7, 9, 10, 12, 14, 16, 17, 19, 21, 22, 24, 26, 28, 29, 31, 33][i] / 12), .4), kes["beyaz20"] + a, .20, .3 + .02 * i)
    t = kes["beyaz20"] + TAM
    b.cal(gum(), t, .80)
    b.cal(zil(1.6, .5), t, .28, .5)
    for i, k in enumerate(("D3", "A3", "D4", "F#4", "A4")):
        b.cal(pirinc(hz(k), .42), t, .16, .3 + .1 * i)
    b.akor("beyaz20", "A2 E3 C#4 *.51 | D3 A3 F#4 *.47", ped, .13)
    b.ritim("beyaz20", "SSSSSSSS", .46, 0, TAM / b.boy("beyaz20"))
    # Telstar televizyonda: funk patlaması
    b.akor("yeni", "D3 A3 C4 F#4 | G2 D3 B3 F4", ped, .12)
    b.ezgi("yeni", "D4 . F#4 D4 . A4 C5 A4 G4 . B4 D5 . F5 D5 B4", klavinet, .34, oda=.3)
    b.ezgi("yeni", "D2 . D2 F#2 . A2 C3 A2 G2 . G2 B2 . D3 F3 D3", bas, .46, oda=.15)
    b.ezgi("yeni", "F#4+D4 . . F#4+D4 . . G4+E4 - F4+D4 . . F4+D4 . . G4+D4 -", pirinc, .13, oda=.5)
    b.ritim("yeni", "K.hhA.hKK.hhA.AA", .86)
    # herkes bayıldı: flüt ve el çırpma
    b.cal(gum(), kes["sevgi"], .50)
    b.akor("sevgi", "C3 G3 E4 | F2 C3 A3", ped, .12)
    b.ezgi("sevgi", "G5 E5 C5 E5 G5 - A5 G5 A5 F5 C5 F5 A5 - C6 B5", flut, .17, oda=.6)
    b.ezgi("sevgi", "C3 G3+E4 G2 G3+E4 F2 A3+C4 C3 A3+C4", pizz, .42, oda=.3)
    b.ritim("sevgi", "K.A.K.AAK.A.K.AA", .78)
    # emoji: dokunuş, fırlayan top
    o = DOK / b.boy("emoji")
    b.akor("emoji", "A2 E3 C4 *.36 | D3 A3 F#4 *.94", ped, .12)
    b.ezgi("emoji", "A4 C5 E5", pizz, .44, bit=o, oda=.4)
    b.ezgi("emoji", "D5 F#5 A5 D6 . A5 F#5 A5", marimba, .34, bas_=o)
    b.ezgi("emoji", "D2 . F#2 . A2 . C3 .", bas, .44, bas_=o, oda=.15)
    b.ritim("emoji", "K.hhA.hh", .80, o, 1)
    # son: fanfar, açılışa bağlanan si yedili
    b.cal(gum(), kes["son"], .70)
    b.cal(zil(1.8, .5), kes["son"], .24, .5)
    b.akor("son", "G2 D3 B3 *.80 | B2 F#3 A3 D#4 *.82", ped, .13)
    b.akor("son", "B3 D4 G4 *.80 | A3 D#4 F#4 *.82", koro, .12)
    b.ezgi("son", "G4+B4 - B4+D5 - D5+G5 - . . F#4+B4 - A4+D#5 - B4+F#5 - - .", pirinc, .145, oda=.6, gez=.1)
    b.ezgi("son", "G4 B4 D5 G5 B5 G5 D5 B4 B4 D#5 F#5 A5 B5 A5 F#5 D#5", klavinet, .26, oda=.3)
    b.ezgi("son", "G2 . G2 B2 . D3 G2 . B2 . B2 D#3 . F#3 A2 B2", bas, .46, oda=.15)
    b.ritim("son", "K.hhA.hhK.hhA.AA", .84)
    return b.bitir()


def efekt(sure, kes, an):
    e = Efekt(sure, kes)
    # patlak
    e.an("patlak", .0, cam_sesi(.8), .50, .45)
    e.an("patlak", .02, hisirti(.40), .42, .5)
    e.an("patlak", .0, cizirti(1.5), .050, .4)
    e.an("patlak", .62, gicirti(.55, 1.5), .10, .4)
    e.an("patlak", SIYAH, pat(.8), .40, .5)
    e.an("patlak", BEYAZ, pat(1.25), .40, .5)
    # Meksika: topun sekişleri
    for a in (.434, 1.054, 1.674):
        e.an("meksika", a, tokmak(), .34, .5)
    e.an("meksika", .0, kalabalik(1.8, 1.05), .15)
    # salon
    e.an("oda", .0, tv_mac(1.08), .20, .5)
    e.an("oda", .28, kalabalik(.5, 1.3), .10, .5)
    # ekran
    e.an("ekran", .0, cizirti(VUR), .11, .5)
    e.an("ekran", VUR, saplak(), .62, .55)
    e.an("ekran", VUR + .02, boing(1.0), .22, .5)
    e.an("ekran", VUR + .08, tv_mac(1.2), .16, .5)
    # eski top
    e.an("eski", DUS, kitap_gum(.8), .78, .5)
    e.an("eski", DUS + .50, tokmak(), .30, .5)
    # top nerede
    for i, a in enumerate((.22, .42)):
        e.an("kayip", a, soru(1.0 + .15 * i), .20, .3 + .4 * i)
    e.an("kayip", .0, tv_mac(1.05), .10, .5)
    # aile
    for i in range(3):
        e.an("aile", .10 + .14 * i, soru(.9 + .12 * i), .17, (.25, .75, .5)[i])
    e.an("aile", .15, gicirti(.35, .9), .13, .4)
    e.an("aile", .78, gicirti(.35, 1.1), .13, .6)
    # 12 siyah
    e.an("siyah12", .02, hisirti(.5), .22, .5)
    for i, a in enumerate(ON2):
        e.an("siyah12", a + .16, pat(.70 + .03 * i), .20, .3 + .035 * i)
    # 20 beyaz
    for i, a in enumerate(YIRMI[::2]):
        e.an("beyaz20", a, pat(1.1 + .05 * i), .15, .3 + .04 * i)
    e.an("beyaz20", TAM, kitap_gum(.9), .52, .5)
    e.an("beyaz20", TAM + .02, isilti(.6, 14), .16, .5)
    # Telstar
    e.an("yeni", .02, kalabalik(1.3, 1.1), .20)
    e.an("yeni", .06, isilti(.8, 14), .13, .6)
    # sevgi
    for a in (.0, .46, .92, 1.38):
        e.an("sevgi", a, tokmak(), .20, .5)
    e.an("sevgi", .0, kalabalik(1.4, 1.4), .13)
    # emoji
    e.an("emoji", DOK, pat(1.4), .46, .5)
    e.an("emoji", DOK + .02, puf(), .22, .5)
    e.an("emoji", DOK + .04, sihir(.7), .13, .6)
    # son
    e.an("son", .0, isilti(.8, 14), .14, .5)
    e.an("son", .02, kalabalik(1.2, 1.2), .15)
    e.an("son", e.boy("son") - .34, kayan_duduk(.32, 420, 1500), .10, .5)
    e.an("son", e.boy("son") - .34, hisirti(.36), .40, .5)
    return e.y


karistir = karistirici(muzik, efekt, .27, .55)
