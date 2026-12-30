"""'Gölge etme' diyen Sinoplu Diyojen videosunun sesi: lir, kaval ve bendirli güneşli bir köy havası; düşen gölge, martılar, geri saran saat, kişneyen at, şıngırdayan altın."""
from beste import (Beste, Efekt, altin, bas, boing, cam_sesi, celesta, dalga, dum, flut, gicirti, gum, hav, hisirti, hz, isilti, kanun, karistirici, kayan_duduk, kisne, kitap_gum, klarnet,
                   kuslar, marimba, marti_sesi, metal, pat, ped, pirinc, pizz, puf, saat, sihir, tahta_tik, titrek, tokmak, ud, yayli, yukselis, zil)

# diyojen.py'deki anlar
GOLGE, BAGIR = .30, .42
IGNE, BEBEK = .44, .80
FIRLAT = (.02, .16, .30, .44, .58)
EV = (.20, .46, .74, .98)
HEDIYE = (.16, .42, .66, .90, 1.16)
SICRA, IT = .40, .74


def muzik(sure, kes):
    b = Beste(sure, kes)
    # açılış: keyifli lir, gölge düşünce kalın bir uğultu, bağırınca havaya giriş
    o = BAGIR / b.boy("kanca")
    b.ezgi("kanca", "A4 C#5 E5", kanun, .30, bit=o * .8, oda=.4)
    b.cal(pirinc(hz("D2"), .50), kes["kanca"] + GOLGE - .16, .20, .5)
    b.cal(gum(), kes["kanca"] + BAGIR, .85)
    b.cal(zil(1.2, .4), kes["kanca"] + BAGIR + .02, .10, .6)
    b.ezgi("kanca", "D5 E5 F#5 A5 . B5 A5 F#5", flut, .15, bas_=o, oda=.45)
    b.ezgi("kanca", "D4 F#4 A4 D5 A4 F#4 G4 A4", ud, .44, bas_=o, oda=.25)
    b.ezgi("kanca", "D2 . A2 D2 . A2 D2 .", bas, .46, bas_=o, oda=.1)
    b.ritim("kanca", "D.tkD.DA", .86, o)
    # Sinop: deniz kıyısı, neşeli
    b.akor("sinop", "G3 B3 D4 | A3 C#4 E4", ped, .10)
    b.ezgi("sinop", "B5 . D6 B5 A5 . C#6 A5", flut, .13, oda=.5)
    b.ezgi("sinop", "G4 B4 D5 B4 A4 C#5 E5 C#5", kanun, .30, oda=.35)
    b.ezgi("sinop", "G2 . . D3 A2 . . E3", bas, .46, oda=.1)
    b.ritim("sinop", "D.tkDkA.", .84)
    # adı: karanlıkta bir es, sonra fırlayış
    o = .13 / b.boy("ad")
    b.cal(gum(), kes["ad"] + .13, .74)
    b.akor("ad", "D3 A3 F#4 *3 | G3 D4 B4 *2", ped, .11)
    b.ezgi("ad", "D5 - F#5 A5 - F#5 G5 B5 A5 -", klarnet, .20, bas_=o, oda=.4)
    b.ezgi("ad", "D4 A4 F#4 A4 D4 A4 G4 D5 B4 G4", ud, .44, bas_=o, oda=.25)
    b.ezgi("ad", "D2 . A2 . D2 . G2 . D3 .", bas, .46, bas_=o, oda=.1)
    b.ritim("ad", "D.tkD.DtkA", .86, o)
    # zaman geri sarıyor: inen notalar, tapınakla açılan akor
    o = 1.02 / b.boy("yil")
    b.ezgi("yil", "D6 C6 A5 G5 F5 D5 C5 A4 G4 F4 D4 C4", celesta, .20, bit=o, oda=.5)
    b.ezgi("yil", "D3 . C3 . Bb2 . A2 .", pizz, .50, bit=o, oda=.2)
    b.ritim("yil", "xtytxtytxtyt", .74, 0, o)
    b.cal(gum(), kes["yil"] + 1.02, .74)
    b.akor("yil", "D3 A3 D4 F#4 | A3 E4 A4", yayli, .12)
    b.ezgi("yil", "D5 F#5 A5 . D6 -", kanun, .32, bas_=o, oda=.5)
    b.ezgi("yil", "D2 . A2 D2 . A2", bas, .46, bas_=o, oda=.1)
    b.ritim("yil", "D.tkDA", .82, o)
    # bebek: ninni
    o = IGNE / b.boy("dogdu")
    b.ezgi("dogdu", "A3 . B3 . C#4", pizz, .46, bit=o, oda=.25)
    b.cal(gum(), kes["dogdu"] + IGNE, .60)
    b.akor("dogdu", "D3 A3 F#4 | G3 D4 B4", ped, .12)
    b.ezgi("dogdu", "F#5 A5 F#5 D6 - A5 B5 G5 A5 -", celesta, .24, bas_=o, oda=.6)
    b.ezgi("dogdu", "D2 . . A2 . . G2 . D3 .", bas, .42, bas_=o, oda=.1)
    b.ritim("dogdu", "D..hD.h.D.", .60, o)
    # eşyalar: her fırlatışta bir vurgu
    o = .74 / b.boy("esya")
    b.ezgi("esya", "D4 E4 F#4 G4 A4", marimba, .44, bit=o, oda=.3)
    b.ezgi("esya", "D2 . A2 . D3", bas, .48, bit=o, oda=.1)
    b.ritim("esya", "D.DkDkDkDk", .88, 0, o)
    b.ezgi("esya", "D5 A4 F#4 D4 . A4", kanun, .32, bas_=o, oda=.35)
    b.ezgi("esya", "D2 . . D2 A2 D2", bas, .46, bas_=o, oda=.1)
    b.ritim("esya", "A.AtDA", .80, o)
    # küp ev: akşam serinliği
    b.akor("kup", "G3 D4 B4 | E3 B3 G4 | A3 E4 C#5", ped, .13, .5)
    b.ezgi("kup", "B4 - D5 - G5 - E5 - - D5 C#5 - E5 - - -", klarnet, .16, oda=.55)
    b.ezgi("kup", "G4 B4 D5 B4 G4 B4 E4 G4 B4 G4 A4 C#5 E5 C#5 A4 .", kanun, .28, oda=.5)
    b.ezgi("kup", "G2 . . D3 . . E2 . . B2 . A2 . . E3 .", bas, .44, oda=.1)
    b.ritim("kup", "D..kD.t.D.tkD..t", .66)
    # rivayet: lirde boydan boya bir süzülüş
    b.ezgi("rivayet", "A3 B3 D4 E4 F#4 A4 B4 D5 E5 F#5 A5 .", kanun, .34, oda=.6)
    b.ritim("rivayet", "D..A", .74)
    # Büyük İskender: borular
    b.cal(gum(), kes["iskender"], .90)
    b.cal(zil(1.4, .4), kes["iskender"], .13, .5)
    for t, d_, ks in ((0, .20, "D4 F#4 A4"), (.24, .10, "D4 F#4 A4"), (.36, .10, "D4 F#4 A4"), (.48, .44, "F#4 A4 D5")):
        for i, k in enumerate(ks.split()):
            b.cal(pirinc(hz(k), d_ + .08), kes["iskender"] + t, .115, .3 + .2 * i)
    b.ezgi("iskender", "D2 . D2 D2 A2 . D2 .", bas, .48, oda=.1)
    b.ritim("iskender", "G.S.SSG.", .66)
    # dile benden: hediyeler çıktıkça yükselen ezgi
    b.akor("dile", "D3 A3 D4 F#4 | G3 D4 G4 B4 | A3 E4 A4 C#5", yayli, .11)
    b.ezgi("dile", "D5 . F#5 . G5 . A5 - B5 . A5 - C#6 - B5 A5 - -", flut, .14, oda=.5)
    b.ezgi("dile", "D4 F#4 A4 F#4 D4 A4 G4 B4 D5 B4 G4 D5 A4 C#5 E5 C#5 A4 E5", kanun, .30, oda=.4)
    b.ezgi("dile", "D2 . . A2 D2 . G2 . . D3 G2 . A2 . . E3 A2 .", bas, .46, oda=.1)
    b.ritim("dile", "D.tkD.DtkD.tkD.tkA", .84)
    # cevap: herkes susmuş bekliyor
    b.ezgi("cevap", "D3 . F3 . G3 . Ab3 . A3 . Bb3 .", pizz, .46, oda=.3)
    b.ezgi("cevap", "D5 . . . Ab4 . . . A4 . . .", celesta, .18, oda=.6)
    b.ezgi("cevap", "D3 Eb3", titrek, .13)
    b.ritim("cevap", "x...y...x...y...", .80)
    # gölge etme!
    b.cal(gum(), kes["golge"], .90)
    for i, k in enumerate(("D3", "A3", "D4")):
        b.cal(pirinc(hz(k), .30), kes["golge"], .11, .3 + .2 * i)
    b.cal(gum(), kes["golge"] + SICRA, .74)
    b.ezgi("golge", "D4 . . . A4 D5 F#5 A5", ud, .42, oda=.3)
    b.ezgi("golge", "D2 . D2 . D2 A2 D2 .", bas, .48, oda=.1)
    b.ritim("golge", "D.D.DtkA", .88)
    # güneş geri geldi: başa bağlanan neşe
    b.cal(gum(), kes["ihsan"], .74)
    b.akor("ihsan", "D3 A3 D4 F#4 | G3 D4 G4 B4 | A3 E4 A4 C#5", ped, .11)
    b.ezgi("ihsan", "D5 E5 F#5 A5 . B5 A5 F#5 G5 - B5 A5 G5 E5 C#5 .", flut, .15, bit=.92, oda=.45)
    b.ezgi("ihsan", "D4 F#4 A4 D5 A4 F#4 G4 B4 D5 G4 B4 D5 A4 C#5 E5 .", ud, .44, bit=.92, oda=.25)
    b.ezgi("ihsan", "D2 . A2 D2 . A2 G2 . D3 G2 . D3 A2 . E3 .", bas, .46, bit=.92, oda=.1)
    b.ritim("ihsan", "D.tkD.DtD.tkDtkA", .86, 0, .92)
    b.cal(pirinc(hz("D2"), .40), kes["ihsan"] + b.boy("ihsan") - .34, .15, .5)
    return b.bitir()


def efekt(sure, kes, an):
    e = Efekt(sure, kes)
    # açılış: gölge kayarak geliyor, gözlük tık diye kalkıyor
    e.an("kanca", .0, hisirti(.36), .26, .6)
    e.an("kanca", GOLGE + .04, tahta_tik(), .22, .5)
    e.an("kanca", BAGIR, kitap_gum(.9), .30, .5)
    e.an("kanca", .60, kuslar(.8, 4), .05, .3)
    # Sinop: martılar, dalga, tabelanın arkasından fırlayış
    e.an("sinop", .0, dalga(.97), .10, .4)
    e.an("sinop", .02, tahta_tik(), .26, .5)
    e.an("sinop", .12, boing(1.4), .15, .5)
    e.an("sinop", .50, marti_sesi(2, .20), .11, .3)
    # adı: iki göz, saman patlaması, köpek
    e.an("ad", .03, pat(1.7), .16, .5)
    e.an("ad", .13, puf(), .28, .5)
    e.an("ad", .14, hisirti(.34), .24, .5)
    e.an("ad", .64, pat(1.2), .20, .7)
    e.an("ad", 1.22, hav(), .20, .7)
    # zaman geri: tıkırtı, batan apartmanlar, yükselen tapınak
    e.an("yil", .0, saat(1.0), .16, .5)
    for i in range(5):
        e.an("yil", .27 + .05 * i, tokmak(), .15, .25 + .12 * i)
    e.an("yil", .30, dum(46, .5), .24, .5)
    e.an("yil", .60, yukselis(.42), .15, .5)
    e.an("yil", 1.02, kitap_gum(1.0), .32, .5)
    for i in range(4):
        e.an("yil", .72 + .10 * i, pat(1.0 + .15 * i), .13, .2 + .2 * i)
    # iğne düşüyor, yazı, bebek
    e.an("dogdu", .10, kayan_duduk(.34, 1500, 500), .09, .5)
    e.an("dogdu", IGNE, tokmak(), .34, .5)
    e.an("dogdu", .52, pat(1.1), .18, .5)
    e.an("dogdu", BEBEK, boing(1.5), .14, .5)
    e.an("dogdu", BEBEK + .06, sihir(.55), .13, .5)
    # eşyalar uçuyor, uzakta kırılıyor
    for i, a in enumerate(FIRLAT):
        e.an("esya", a, hisirti(.24), .24, .7 if i % 2 else .3)
    e.an("esya", .50, cam_sesi(.5, .8), .09, .2)
    e.an("esya", .66, tahta_tik(), .20, .8)
    e.an("esya", .92, metal(1.3, .3), .06, .7)
    for i in range(3):
        e.an("esya", .84 + .165 * i, pat(.9), .14, .5)
    # küp ev kuruluyor
    for i, a in enumerate(EV):
        e.an("kup", a, pat(.9 + .14 * i), .20, (.6, .25, .8, .5)[i])
    e.an("kup", EV[1] + .02, tahta_tik(), .20, .25)
    e.an("kup", 1.30, isilti(.7, 12), .10, .5)
    # rivayet: vazo dönüyor
    e.an("rivayet", .0, hisirti(.46), .30, .5)
    # İskender: kişneme, toz, nal
    e.an("iskender", .05, kisne(.80), .19, .55)
    e.an("iskender", .30, tokmak(), .26, .45)
    e.an("iskender", .36, tokmak(), .20, .55)
    # hediyeler
    for i, a in enumerate(HEDIYE):
        e.an("dile", a, pat(.95 + .10 * i), .20, (.25, .75, .2, .8, .5)[i])
    e.an("dile", HEDIYE[0] + .05, altin(12, .6), .12, .3)
    e.an("dile", HEDIYE[3] + .02, isilti(.8, 14), .10, .7)
    # cevap: eğilenlerin gıcırtısı, sakal sıvazlama, aklına geliyor
    e.an("cevap", .02, gicirti(.40, .8), .05, .6)
    for i in range(3):
        e.an("cevap", .18 + .42 * i, hisirti(.30, .6), .12, .45)
    e.an("cevap", 1.48, isilti(.4, 7), .13, .5)
    e.an("cevap", 1.86, hisirti(.34), .22, .5)
    # gölge etme: savrulan saman, yana sıçrayan İskender
    e.an("golge", .04, hisirti(.30), .20, .5)
    e.an("golge", SICRA, kayan_duduk(.34, 420, 1300), .09, .7)
    e.an("golge", SICRA + .30, isilti(.6, 16), .13, .5)
    # başka ihsan istemem: gözlük iniyor, hediyeler savruluyor, yeni bir gölge
    e.an("ihsan", .18, tahta_tik(), .20, .5)
    e.an("ihsan", IT + .02, hisirti(.36), .26, .7)
    e.an("ihsan", IT + .08, altin(9, .35), .11, .8)
    e.an("ihsan", 1.26, kuslar(.6, 4), .05, .3)
    e.an("ihsan", e.boy("ihsan") - .38, hisirti(.38), .28, .6)
    return e.y


karistir = karistirici(muzik, efekt, .27, .55)
