"""'Bir araba nasıl yapılır' videosunun sesi: atölye ritmi, pres gümbürtüsü, kaynak cızırtısı, orgla düğün marşı (Wagner, 1850), 1913 için ragtime piyano."""
from beste import (Beste, Efekt, ahuga, baloncuk, bas, boing, buhar, calar_zil, can, celesta, cekme, dum, elektro, gum, hisirti, hz, isilti, karistirici, kaynak_sesi, klarnet,
                   klavinet, korna, marimba, metal, org, parti_dudugu, pat, ped, pirinc, piyano, pres_vurus, servo, sicrama, tahta_tik, titrek, yukselis, zil)

# araba.py'deki anlar
PATLA, PRES, VUR, FIRLA = .70, .74, (.50, 1.12), (.72, 1.34)
DAL, CIK, BULUS, YUZUK, DUSTU, KIRMIZI = 1.30, 1.78, 1.24, 1.02, 1.10, 1.98


def muzik(sure, kes):
    b = Beste(sure, kes)
    # açılış: atölye fankı
    b.cal(gum(), kes["kanca"], .75)
    b.ezgi("kanca", "C4 . E4 G4 . A4 G4 . C5 . A4 G4 . E4 G4 B4", marimba, .40, oda=.35)
    b.ezgi("kanca", ". C4 . . C4 . . C4 . . A3 . . B3 . .", klavinet, .20, oda=.2)
    b.ezgi("kanca", "C2 . . C2 E2 . G2 . A2 . . A2 G2 . B2 .", bas, .50, oda=.1)
    b.ritim("kanca", "K.hAK.hAK.hAKhAA", .74)
    b.cal(zil(1.2, .4), kes["kanca"] + PATLA, .12, .6)
    # pres iniyor: titreme, sonra güm
    o = PRES / b.boy("pres")
    b.ezgi("pres", "E3 F3 E3 F3 F#3 G3", titrek, .26, bit=o, oda=.4)
    b.ritim("pres", "B.B.BBSSSS", .60, 0, o)
    b.cal(yukselis(.50), kes["pres"] + PRES - .52, .20)
    for i, k in enumerate(("C3", "G3", "C4")):
        b.cal(pirinc(hz(k), .50), kes["pres"] + PRES, .15, .35 + .15 * i)
    b.ezgi("pres", "C2 . C2 D#2 E2", bas, .52, bas_=o, oda=.1)
    b.ritim("pres", "K.A.A", .70, o)
    # kapı, tavan: fabrika ritmi
    b.ezgi("kapi", "C2 . C2 . D#2 . C2 . C2 . F2 . G2 . C2 . E2 F2 F#2 G2", bas, .50, oda=.1)
    b.ezgi("kapi", ". . . . . C5 E5 . . C5 G5 . . G4 C5 E5 G5 E5 C5 D5", marimba, .38, oda=.35)
    b.ezgi("kapi", ". G3+C4 . . . G3+C4 . . . A3+C4 . . . G3+C4 . G3+C4 . A3+D4 . B3+D4", klavinet, .20, oda=.2)
    b.ritim("kapi", "K.hAK.hAK.hAK.hAK.AA", .74)
    # robotlar: köşeli, elektronik
    b.ezgi("robot", "A2 A3 C4 E4 A4 E4 C4 G3 B3", klavinet, .30, oda=.25)
    b.ezgi("robot", "A1 . A2 . A1 . A2 G2 G#2", bas, .50, oda=.1)
    b.ezgi("robot", "E5 . . C5 . . E5 D5 .", marimba, .30, oda=.35)
    b.ritim("robot", "K.hhA.hhK", .72)
    # kaynak: gitar
    b.ezgi("kaynak", "A2 . A2 C3 . A2 D3 . C3 G2 .", elektro, .17, oda=.2)
    b.ezgi("kaynak", "A1 A1 A2 A1 A1 A2 D2 D2 D3 G2 G2", bas, .50, oda=.1)
    b.ezgi("kaynak", "A4 C5 E5 . A5 . G5 E5 . D5 B4", marimba, .28, oda=.35)
    b.ritim("kaynak", "KhAhKhAhKhA", .74)
    # gövde hazır: borazanlar
    for a, k in ((.0, ("F4", "A4", "C5")), (.29, ("G4", "B4", "D5")), (.58, ("C4", "E4", "G4", "C5"))):
        for i, q in enumerate(k):
            b.cal(pirinc(hz(q), .26 if a < .5 else .55), kes["govde"] + a, .14, .3 + .14 * i)
    b.ezgi("govde", "F4 A4 C5 G4 B4 D5 C5 E5 G5 C6 G5", marimba, .38, oda=.35)
    b.ezgi("govde", "F2 . F2 G2 . G2 C2 . G2 C3 .", bas, .50, oda=.1)
    b.ritim("govde", "K.AK.AK.hAA", .76)
    # havuz: arp aşağı süzülür, suyun altında durulur, çıkınca yükselir
    o, p = DAL / b.boy("boya"), CIK / b.boy("boya")
    b.akor("boya", "C3 G3 E4 | F3 A3 E4 | G3 B3 D4", ped, .11)
    b.ezgi("boya", "E5 D5 C5 B4 A4 G4 F4 E4 D4", cekme, .34, bit=o, oda=.6)
    b.ezgi("boya", "C2 . G2 . F2 . C3 . G2", bas, .46, bit=o, oda=.1)
    b.ritim("boya", "K.hhA.hhK", .62, 0, o)
    b.ezgi("boya", "G4 B4 D5 G5 B5 D6", cekme, .34, bas_=p, oda=.6)
    b.ezgi("boya", "G5 - - D6 - -", celesta, .22, bas_=p, oda=.6)
    b.ezgi("boya", "G2 . D3 G2 A2 B2", bas, .48, bas_=p, oda=.1)
    b.ritim("boya", "K.hAAA", .72, p)
    # düğün marşı: gelin geliyor
    b.ezgi("motor", "G4 - - - C5 - - C5 C5 - - - - - - -", org, .30, oda=.8)
    b.ezgi("motor", "E4 - - - E4 - - E4 E4 - - - - - - -", org, .15, oda=.8)
    b.ezgi("motor", "C3 - - - C3 - - C3 G3 - - - C3 - - -", org, .22, oda=.6)
    b.ezgi("motor", "C2 . . . C2 . . . C2 . G2 . C2 . G2 .", bas, .42, oda=.2)
    b.ritim("motor", "B...B..BB.h.B.hh", .60)
    b.cal(gum(), kes["motor"] + BULUS, .55)
    for i, k in enumerate(("C5", "E5", "G5", "C6")):
        b.cal(can(hz(k), 1.3), kes["motor"] + BULUS + .14 * i, .10, .3 + .13 * i, .5)
    # marşın devamı, bu kez bütün takım zıplayarak
    b.ezgi("evlilik", "G4 - - - D5 - - B4 C5 - - - E5 G5 C6 .", pirinc, .24, oda=.5)
    b.ezgi("evlilik", "G4 . G4 . D5 . D5 B4 C5 . C5 . E5 G5 C6 .", marimba, .36, oda=.35)
    b.akor("evlilik", "G3 B3 D4 | C3 E3 G3", org, .12, .6)
    b.ezgi("evlilik", "G2 . D3 . G2 . D3 . C2 . G2 . C2 G2 C3 .", bas, .50, oda=.1)
    b.ritim("evlilik", "KhAhKhAhKhAhKAAh", .76)
    b.cal(isilti(.8, 14), kes["evlilik"] + YUZUK, .16, .5)
    # 1913: ragtime
    b.ezgi("bant", "E5 C5 . G4 C5 . E5 D5 . C5 A4 . C5 D5 E5 .", piyano, .30, oda=.25)
    b.ezgi("bant", "C3 . E4+G4 . G2 . E4+G4 . F3 . A3+C4 . G3 . B3+D4 .", piyano, .26, oda=.2)
    b.ezgi("bant", "C2 . . . G2 . . . F2 . . . G2 . . .", bas, .46, oda=.1)
    b.ritim("bant", "K.hhA.hhK.hhA.hh", .66)
    # eskiden: üşengeç
    b.ezgi("saat", "E4 - D#4 - D4 - C#4 -", klarnet, .26, oda=.4)
    b.ezgi("saat", "E2 . D#2 . D2 . C#2 .", bas, .46, oda=.1)
    b.ritim("saat", "xyxyxyxy", .70)
    b.cal(yukselis(.30), kes["saat"] + b.boy("saat") - .30, .16)
    # şimdi: tam gaz ragtime, sonu başa bağlanır
    b.cal(gum(), kes["hizli"], .75)
    b.ezgi("hizli", "C5 E5 G5 . A5 G5 . E5 C6 . A5 G5 E5 F5 F#5 G5 .", piyano, .32, oda=.25)
    b.ezgi("hizli", "C3 E4+G4 G2 E4+G4 C3 E4+G4 G2 E4+G4 F3 A3+C4 C3 A3+C4 G3 B3+D4 G3 B3+D4 .", piyano, .26, oda=.2)
    b.ezgi("hizli", "C2 . G2 . C2 . G2 . F2 . C3 . G2 . D3 G2 B2", bas, .50, oda=.1)
    b.ezgi("hizli", "C5 E5 G5 . A5 G5 . E5 C6 . A5 G5 E5 F5 F#5 G5 .", marimba, .22, oda=.35)
    b.ritim("hizli", "KhAhKhAhKhAhKhAAA", .80)
    for i, k in enumerate(("C4", "E4", "G4", "C5")):
        b.cal(pirinc(hz(k), .36), kes["hizli"] + DUSTU, .13, .3 + .13 * i)
    b.cal(zil(1.3, .5), kes["hizli"] + DUSTU, .18, .5)
    b.cal(yukselis(.34), kes["hizli"] + b.boy("hizli") - .36, .18)
    return b.bitir()


def efekt(sure, kes, an):
    e = Efekt(sure, kes)
    # açılış: dağılan parçalar
    e.an("kanca", .0, metal(1.1, .5), .20, .4)
    e.an("kanca", .06, boing(1.1), .16, .6)
    e.an("kanca", PATLA, metal(.8, .5), .16, .6)
    e.an("kanca", PATLA + .02, boing(1.4), .12, .4)
    for i, a in enumerate((.16, .28, .45, .92, 1.10, 1.34, 1.52)):
        e.an("kanca", a, metal(1.7 + .22 * (i % 4), .16), .05, .2 + .1 * i)
    e.an("kanca", 1.98, korna(.085, 1.35), .15, .55)
    # pres
    e.an("pres", .02, hisirti(.30), .24, .3)
    e.an("pres", .30, buhar(.30), .10, .6)
    e.an("pres", PRES, pres_vurus(), .72, .5)
    e.an("pres", PRES + .28, buhar(.38), .16, .4)
    # kapı ve tavan: güm, fırlama, tın
    for i, (a, f) in enumerate(zip(VUR, FIRLA)):
        e.an("kapi", a, pres_vurus(), .60, .5)
        e.an("kapi", a + .05, buhar(.30), .10, .6)
        e.an("kapi", f - .10, boing(1.0 + .25 * i), .14, .45 + .1 * i)
        e.an("kapi", f + .05, metal(1.5 + .3 * i, .45), .12, .4 + .2 * i)
        e.an("kapi", f + .05, isilti(.5, 9), .12, .4 + .2 * i)
    e.an("kapi", .74, hisirti(.22), .18, .3)
    # robotlar
    e.an("robot", .0, servo(.42, 260, 520), .12, .25)
    e.an("robot", .30, servo(.45, 340, 640), .10, .75)
    e.an("robot", .72, servo(.34, 520, 300), .10, .3)
    e.an("robot", 1.06, metal(1.0, .4), .20, .5)
    e.an("robot", 1.12, metal(1.5, .3), .12, .6)
    # kaynak
    e.an("kaynak", .0, pat(.7), .20, .3)
    e.an("kaynak", .09, pat(.8), .18, .7)
    for i in range(6):
        for j in (0, 1):
            e.an("kaynak", .10 + .235 * i + .11 * j, kaynak_sesi(.19, 3 * i + j), .15, .30 + .4 * j)
    # gövde hazır
    e.an("govde", .0, metal(.9, .5), .14, .5)
    e.an("govde", .30, pat(.7), .26, .5)
    e.an("govde", .34, parti_dudugu(.36, 466), .08, .7)
    for i in range(5):
        e.an("govde", .20 + .29 * i, metal(2.1, .12), .05, .2 if i % 2 else .8)
    # boya havuzu
    e.an("boya", .22, servo(.95, 300, 170), .09, .5)
    e.an("boya", .98, sicrama(.5), .22, .45)
    e.an("boya", DAL - .06, sicrama(1.0), .48, .5)
    e.an("boya", DAL + .06, baloncuk(9, .5, 4, .8), .26, .5)
    e.an("boya", CIK, sicrama(.8), .36, .5)
    for i, a in enumerate((2.02, 2.13, 2.22, 2.33, 2.44)):
        e.an("boya", a, pat(1.5 + .15 * (i % 3)), .10, .3 + .1 * i)
    # gelin ve damat
    e.an("motor", .10, servo(1.0, 220, 420), .07, .5)
    e.an("motor", BULUS - .02, pat(.6), .34, .5)
    e.an("motor", BULUS, metal(1.2, .4), .12, .5)
    e.an("motor", BULUS + .10, isilti(.8, 16), .20, .5)
    e.an("motor", BULUS + .30, korna(.07, 1.35), .12, .5)
    # düğün
    e.an("evlilik", .10, pat(1.2), .18, .4)
    e.an("evlilik", .16, pat(1.4), .18, .6)
    e.an("evlilik", YUZUK, can(1320, 1.1), .12, .5)
    for i in range(4):
        e.an("evlilik", .28 + .56 * i, can(660 if i % 2 else 784, .9), .06, .25 if i % 2 else .75)
    e.an("evlilik", 1.95, korna(.07, 1.35), .12, .5)
    # 1913 bandı
    e.an("bant", .02, tahta_tik(), .30, .5)
    e.an("bant", .10, metal(1.9, .2), .07, .4)
    for i in range(7):
        e.an("bant", .18 + .29 * i, metal(1.35 + .25 * (i % 2), .22), .08, .3 if i % 2 else .7)
    e.an("bant", 1.95, ahuga(.40), .07, .6)
    # eskiden
    e.an("saat", .0, dum(90, .3), .40, .5)
    # şimdi
    for i in range(3):
        e.an("hizli", .06 + .30 * i, pat(1.0 + .2 * i), .20, .3 + .2 * i)
    e.an("hizli", .16, ahuga(.42), .08, .4)
    e.an("hizli", 1.02, calar_zil(.42), .10, .5)
    e.an("hizli", DUSTU, pat(.6), .30, .5)
    e.an("hizli", KIRMIZI, boing(.9), .16, .5)
    e.an("hizli", KIRMIZI + .10, korna(.075, 1.35), .15, .5)
    e.an("hizli", KIRMIZI + .06, can(1760, .5), .05, .6)
    return e.y


karistir = karistirici(muzik, efekt, .27, .55)
