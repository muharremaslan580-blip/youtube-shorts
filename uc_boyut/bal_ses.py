"""'Bal neden bozulmaz' videosunun sesi: vızıldayan neşeli pizzicato, Mısır'da ney ve darbuka, mikroplara sinsi klarnet, çölde ıssız ney, ringde bakır borular."""
from beste import (Beste, Efekt, altin, baloncuk, bas, boing, celesta, cizirti, dum, ezilme, fisek, flut, gicirti, gum, hisirti, hz, isilti, kalabalik, kanun, karistirici, kayan_duduk,
                   kitap_gum, klarnet, marimba, metal, moloz, ney, parti_dudugu, pat, ped, pirinc, pizz, puf, raspberi, ruzgar, saat, sicrama, sihir, tahta_tik, teremin, titrek, tokmak,
                   ud, vizilti, yagmur, yayli, yukselis, zil)

# bal.py'deki anlar
KUF = (.20, .58)
YAS, UFLE, BEZ, MUMYA = .40, .30, .22, .86
KON = (.12, .26, .70)
BOL, BOYA, DAMLA = .52, .40, .40
YUMRUK = (.50, .98)
SIK = .80
ATLA = (.42, .62, .80)


def muzik(sure, kes):
    b = Beste(sure, kes)
    # açılış: vızıl vızıl
    b.akor("kanca", "G3 B3 D4 | A3 C4 E4", ped, .10)
    b.ezgi("kanca", "G4 B4 D5 G5 E5 D5 B4 D5", pizz, .50, oda=.25)
    b.ezgi("kanca", "D6 . B5 D6 . G6 E6 D6", celesta, .15, oda=.5)
    b.ezgi("kanca", "G2 . D3 G2 . D3 A2 .", bas, .46, oda=.1)
    b.ritim("kanca", "K.hSk.hS", .72)
    # yıllar geçiyor: saat tıkırtısı üstünde yaşlanan ezgi
    o = YAS / b.boy("yaslandi")
    b.ezgi("yaslandi", "G4 A4 B4 C5 D5 E5", marimba, .44, bit=o, oda=.3)
    b.cal(gum(), kes["yaslandi"] + YAS, .66)
    b.akor("yaslandi", "C4 E4 G4 *2 | D4 F#4 A4 *2", ped, .11)
    b.ezgi("yaslandi", "E5 - D5 C5 B4 - A4 G4 A4 - B4 C5", klarnet, .17, bas_=o, oda=.4)
    b.ezgi("yaslandi", "C3 . G3 . C3 . D3 . A3 . D3 .", bas, .46, bas_=o, oda=.1)
    b.ritim("yaslandi", "xtytxtytxtytxtyt", .78)
    # Mısır: hicaz dizisi
    b.ezgi("arkeolog", "D4 Eb4 F#4 G4 A4 F#4", ud, .46, oda=.25)
    b.ezgi("arkeolog", "D5 - F#5 G5 A5 -", ney, .16, oda=.5)
    b.ezgi("arkeolog", "D2 . D2 A2 D2 .", bas, .48, oda=.1)
    b.ritim("arkeolog", "D.tkDkA.", .92)
    b.akor("mezar", "D3 A3 D4 | Eb3 Bb3 G4", yayli, .12)
    b.ezgi("mezar", "A5 - Bb5 A5 G5 F#5 G5 Eb5", ney, .17, oda=.65)
    b.ezgi("mezar", "D3 . F#3 . G3 . Eb3 .", pizz, .46, oda=.3)
    b.ritim("mezar", "D...tkD...tk", .72)
    o = UFLE / b.boy("toz")
    b.ezgi("toz", "D4 Eb4 F#4", kanun, .34, bit=o, oda=.4)
    b.cal(gum(), kes["toz"] + UFLE, .70)
    b.ezgi("toz", "G4 A4 Bb4 A4 D5 -", kanun, .36, bas_=o, oda=.45)
    b.akor("toz", "D3 A3 F#4", ped, .13)
    b.ezgi("toz", "D2 . A2 D2 . A2", bas, .46, bas_=o, oda=.1)
    b.ritim("toz", "DtkDtk", .84, o)
    # bal küpü: ışıl ışıl açılan akor, mumya gelince sinsi
    o, u = BEZ / b.boy("mumya"), MUMYA / b.boy("mumya")
    b.cal(gum(), kes["mumya"] + BEZ, .70)
    b.akor("mumya", "D3 A3 D4 F#4 *3 | G3 D4 G4 Bb4 *2 | A3 C#4 E4 A4 *2", yayli, .12)
    b.ezgi("mumya", "D5 F#5 A5 D6 F#6 -", celesta, .24, bas_=o, bit=u, oda=.6)
    b.ezgi("mumya", "G3 . Bb3 . D4 . C#4 . A3 .", pizz, .52, bas_=u, oda=.3)
    b.ezgi("mumya", "D5 Eb5 D5 - C#5 Bb4 C#5 - D5 -", klarnet, .18, bas_=u, oda=.45)
    b.ezgi("mumya", "D2 . A2 . D2 . G2 . . D3 . A2 . E3 .", bas, .45, oda=.1)
    b.ritim("mumya", "D.tkDkD.tkDkD.tkA", .78)
    # sırrı ne: dedektif
    b.akor("sir", "E3 G3 B3 D4 | F#3 A3 C4 E4", ped, .12)
    b.ezgi("sir", "E3 F#3 G3 A3 B3 A3 G3 F#3 E3 F#3 G3 B3", pizz, .54, oda=.25)
    b.ezgi("sir", ". . B4 - Bb4 - A4 - . D5 . .", klarnet, .18, oda=.45)
    b.ritim("sir", "k.h.S.h.k.hkS.h.", .60)
    # az su: her gözde bir nota
    b.ezgi("su", "G4 A4 B4 D5 E5 G5 A5 B5 D6 . . B5 . G5 . D5 . . G5 .", celesta, .24, oda=.5)
    b.akor("su", "G3 D4 B4 | C4 E4 G4 | D4 F#4 A4", ped, .12)
    b.ezgi("su", "G4 . B4 D5 . B4 C5 . E5 G5 . E5 D5 . F#5 A5 . F#5", marimba, .40, oda=.3)
    b.ezgi("su", "G2 . D3 . C3 . G3 . D3 . A3 .", bas, .46, oda=.1)
    b.ritim("su", "K.hkS.h.K.hkS.hh", .66)
    # mikroplar: her konuşta bir vuruş
    for a, k in zip(KON, ("E2", "E2", "Bb2")):
        b.cal(gum(), kes["mikrop"] + a, .70)
        b.cal(pirinc(hz(k), .30), kes["mikrop"] + a, .16, .5)
    b.ezgi("mikrop", "E3 F3 E3 Bb3 A3 F3 E3 F3 G#3 B3 Bb3 A3", pizz, .54, oda=.25)
    b.ezgi("mikrop", ". . E5 - F5 E5 . Bb4 - B4 E5 -", klarnet, .18, oda=.45)
    b.ritim("mikrop", "K..kS..kK..kS.kk", .74)
    # şekere saplanma
    b.ezgi("seker", "E5 D5 C5 B4 A4 G4 F4 E4 D4 C4", marimba, .44, oda=.3)
    b.ezgi("seker", "A2 . G2 . F2 . E2 .", bas, .48, oda=.1)
    b.akor("seker", "A3 C4 E4 | F3 A3 D4", titrek, .13)
    b.ritim("seker", "KkSkKkSkKkSkKkSk", .74)
    # susuz çöl
    b.ezgi("susuz", "A5 - - G5 F5 E5 - - D5 -", ney, .20, oda=.75)
    b.akor("susuz", "A2 E3 A3 | D3 A3 D4", yayli, .12)
    b.ezgi("susuz", "A3 . E4 . D4 . A3 .", ud, .40, oda=.4)
    b.ritim("susuz", "D..t..D..t..", .66)
    # bölünemiyor: gerilim, sönüş
    o = BOL / b.boy("cogalma")
    b.ezgi("cogalma", "E4 F4 F#4 G4 G#4 A4 Bb4 B4", titrek, .15, bit=o)
    b.ezgi("cogalma", "E3 F3 F#3 G3 G#3 A3", pizz, .52, bit=o, oda=.2)
    b.ritim("cogalma", "SSSSSSSS", .50, 0, o)
    b.ezgi("cogalma", "Bb3 - A3 - G#3 - - -", pirinc, .16, bas_=o + .06, oda=.3)
    b.ezgi("cogalma", "Bb2 . A2 . G#2 . . .", bas, .46, bas_=o + .06, oda=.1)
    b.ritim("cogalma", "K..S..K.", .72, o)
    # laboratuvar: turnusol
    o = BOYA / b.boy("asidik")
    b.ezgi("asidik", "C5 E5 G5 E5", celesta, .20, bit=o, oda=.4)
    b.cal(gum(), kes["asidik"] + BOYA, .60)
    b.ezgi("asidik", "C4 E4 G4 C5 A4 F4 A4 C5 G4 B4 D5 G5", marimba, .42, oda=.3)
    b.akor("asidik", "C4 E4 G4 | F3 A3 C4 | G3 B3 D4", ped, .11)
    b.ezgi("asidik", "C3 . G3 F2 . C3 G2 . D3", bas, .46, oda=.1)
    b.ritim("asidik", "K.hkS.hkK.hkS.hh", .68)
    # azıcık damla
    b.ezgi("azicik", "G4 . A4 . B4 .", pizz, .46, bit=DAMLA / b.boy("azicik"), oda=.3)
    b.ezgi("azicik", "D5 G5 B5 D6 G6 -", celesta, .26, bas_=DAMLA / b.boy("azicik"), oda=.65)
    b.akor("azicik", "G3 B3 D4 A4", ped, .13)
    b.ezgi("azicik", "G2 . D3 . G2 .", bas, .44, oda=.1)
    b.ritim("azicik", "K.h.S.hh", .60)
    # ring: borular ve yumruklar
    u = 1.30 / b.boy("peroksit")
    b.ezgi("peroksit", "G4 . G4 G4 . C5 . G4 . G4 G4 . D5 .", pirinc, .16, bit=u, tut=.8, oda=.3)
    b.ezgi("peroksit", "C3 C3 . C3 C3 . Eb3 . F3 F3 . F3 G3 .", bas, .50, bit=u, oda=.1)
    b.ritim("peroksit", "K.SkK.SkK.SkK.Sk", .84, 0, u)
    b.cal(gum(), kes["peroksit"] + 1.30, .85)
    b.cal(zil(1.2, .4), kes["peroksit"] + 1.30, .11, .5)
    for i, k in enumerate(("C4", "E4", "G4", "C5")):
        b.cal(pirinc(hz(k), .60), kes["peroksit"] + 1.30, .10, .2 + .2 * i)
    b.ezgi("peroksit", "C5 E5 G5 C6 . G5 C6 .", flut, .16, bas_=u, oda=.4)
    b.ritim("peroksit", "A.AhA.Ah", .74, u)
    # kapak: tırmanan gam, tık
    o = SIK / b.boy("kapak")
    b.ezgi("kapak", "C4 D4 E4 F4 G4 A4 B4 C5 D5 E5 F5 G5", marimba, .44, bit=o, oda=.25)
    b.ezgi("kapak", "C3 . G2 . C3 . G2 .", bas, .48, bit=o, oda=.1)
    b.ritim("kapak", "KhShKhShKhSh", .74, 0, o)
    b.cal(gum(), kes["kapak"] + SIK, .84)
    b.akor("kapak", "C4 E4 G4 C5", ped, .10)
    b.ezgi("kapak", "G5 . C6 G5 C6 -", celesta, .24, bas_=o, oda=.5)
    b.ezgi("kapak", "C3 . G2 C3 . .", bas, .46, bas_=o, oda=.1)
    b.ritim("kapak", "A.hAhh", .70, o)
    # nem: gri bulut
    b.akor("nem", "A3 C4 E4 | Bb3 D4 F4", titrek, .13)
    b.ezgi("nem", "E5 - D5 C5 . D5 E5 - F5 - E5 D5", klarnet, .18, oda=.5)
    b.ezgi("nem", "A3 . C4 . E4 . C4 . Bb3 . D4 . F4 . D4 .", pizz, .48, oda=.3)
    b.ezgi("nem", "A2 . . E3 . . Bb2 . . F3 . .", bas, .46, oda=.1)
    b.ritim("nem", "K..hS..hK..hS..h", .66)
    # bozuldu: mikrop partisi, arı kapağı çarpıyor
    u = 1 - .28 / b.boy("bozul")
    b.ezgi("bozul", "E5 G#5 B5 E6 B5 G#5 E5 G#5 A5 C6 B5 G#5", flut, .15, bit=u, oda=.35)
    b.ezgi("bozul", "E4 . E4 G#4 . B4 A4 . A4 G#4 . E4", marimba, .42, bit=u, oda=.25)
    b.ezgi("bozul", "E2 E3 E2 E3 A2 A3 E2 E3", bas, .48, bit=u, oda=.1)
    b.ritim("bozul", "KhShKhShKhShKhSh", .84, 0, u)
    b.cal(gum(), kes["bozul"] + b.boy("bozul") - .26, .88)
    b.ezgi("bozul", "G4 D5", pizz, .50, bas_=1 - .20 / b.boy("bozul"), oda=.3)
    return b.bitir()


def efekt(sure, kes, an):
    e = Efekt(sure, kes)
    # açılış: pof pof küf, sinekler, kurtçuk
    for i, a in enumerate(KUF):
        e.an("kanca", a, puf(), .22, .5)
        e.an("kanca", a + .02, pat(1.1 - .2 * i), .20, .3 + .4 * i)
    e.an("kanca", .0, vizilti(.34, 205), .11, .5)
    e.an("kanca", KUF[1] + .02, vizilti(.52, 360, 1, 330), .05, .3)
    e.an("kanca", .72, boing(1.7), .13, .3)
    # yaşlanan arı
    e.an("yaslandi", .02, hisirti(.30), .20, .5)
    e.an("yaslandi", YAS - .03, puf(), .30, .5)
    e.an("yaslandi", YAS + .02, sihir(.55), .11, .5)
    e.an("yaslandi", .92, tahta_tik(), .22, .7)
    e.an("yaslandi", 1.10, tahta_tik(), .20, .7)
    # Mısır
    e.an("arkeolog", .05, hisirti(.20), .20, .6)
    e.an("arkeolog", .15, boing(1.3), .18, .55)
    for i in range(5):
        e.an("mezar", .02 + .125 * i, tokmak(), .16, .15 + .09 * i)
    e.an("mezar", .0, cizirti(.95), .06, .5)
    e.an("mezar", .40, gicirti(.40, .7), .06, .8)
    # toz
    e.an("toz", UFLE - .10, ruzgar(.55), .34, .4)
    e.an("toz", UFLE, puf(), .34, .6)
    e.an("toz", UFLE + .16, isilti(.5, 12), .11, .6)
    # bez kapak, altın ışık, mumya
    e.an("mumya", BEZ, pat(.8), .30, .5)
    e.an("mumya", BEZ + .02, kayan_duduk(.34, 500, 1300), .07, .6)
    e.an("mumya", BEZ + .14, sihir(.70), .14, .5)
    e.an("mumya", MUMYA + .04, gicirti(.36, .6), .07, .8)
    e.an("mumya", MUMYA + .22, tokmak(), .20, .75)
    for i in range(3):
        e.an("mumya", 1.34 + .16 * i, tahta_tik(), .14, .75)
    # dedektif
    e.an("sir", .0, vizilti(.70, 190, 1, 240), .12, .4)
    for i, a in enumerate((.06, .18, .30)):
        e.an("sir", a, pat(1.2 + .2 * i), .16, (.2, .8, .75)[i])
    e.an("sir", .80, hisirti(.44), .22, .5)
    # on yedi mavi göz, yalnız damla
    for i in range(17):
        e.an("su", .10 + .022 * i, pat(1.3 + .05 * i), .085, .3 + .025 * i)
    e.an("su", .72, sicrama(.5), .20, .5)
    e.an("su", .74, boing(1.5), .15, .5)
    # mikroplar konuyor
    for i, a in enumerate(KON):
        e.an("mikrop", a, ezilme(1.0 + .15 * i, .34, 2 + i), .26, (.25, .75, .5)[i])
        e.an("mikrop", a + .01, sicrama(.4), .13, (.25, .75, .5)[i])
    e.an("mikrop", .40, metal(1.6, .25), .07, .8)
    e.an("mikrop", .92, metal(1.4, .25), .07, .2)
    # küp şeker yağmuru
    e.an("seker", .0, moloz(.90, 22), .18, .5)
    for i in range(3):
        e.an("seker", .10 + .28 * i, ezilme(.8 + .1 * i, .36, 5 + i), .20, .3 + .2 * i)
    # çöl
    e.an("susuz", .0, ruzgar(1.0), .20, .5)
    for i in range(4):
        e.an("susuz", .06 + .24 * i, hisirti(.20, .7), .16, .3 + .1 * i)
    # bölünme: geriliyor, pof, sönüyor
    e.an("cogalma", .02, gicirti(.48, 1.3), .10, .5)
    e.an("cogalma", BOL, puf(), .30, .5)
    e.an("cogalma", BOL + .03, raspberi(.50, 78), .15, .5)
    e.an("cogalma", BOL + .05, tokmak(), .24, .7)
    # turnusol
    e.an("asidik", .10, sicrama(.4), .20, .5)
    e.an("asidik", BOYA, pat(1.5), .22, .5)
    e.an("asidik", BOYA + .02, isilti(.5, 10), .11, .4)
    e.an("asidik", .46, boing(.8), .16, .75)
    # tek damla
    e.an("azicik", .10, vizilti(.26, 215), .055, .6)
    e.an("azicik", .16, kayan_duduk(.24, 1500, 700), .06, .4)
    e.an("azicik", DAMLA, sicrama(.5), .24, .4)
    e.an("azicik", DAMLA + .02, sihir(.44), .12, .4)
    # ring
    e.an("peroksit", .02, pat(1.0), .22, .5)
    for i, a in enumerate(YUMRUK):
        e.an("peroksit", a - .10, hisirti(.16), .24, (.3, .7)[i])
        e.an("peroksit", a, dum(62, .34), .46, (.3, .7)[i])
        e.an("peroksit", a, pat(.7), .36, (.3, .7)[i])
        e.an("peroksit", a + .04, kayan_duduk(.36, 520, 1700), .10, (.15, .85)[i])
    e.an("peroksit", 1.30, kalabalik(.68), .12, .5)
    e.an("peroksit", 1.32, kitap_gum(.8), .22, .5)
    # kapak dönüyor
    e.an("kapak", .02, gicirti(.34, 1.2), .08, .5)
    e.an("kapak", .40, gicirti(.36, 1.6), .08, .5)
    e.an("kapak", .02, vizilti(.74, 200, 1, 300), .09, .5)
    e.an("kapak", SIK, tokmak(), .40, .5)
    e.an("kapak", SIK, metal(1.1, .4), .10, .5)
    e.an("kapak", SIK + .04, isilti(.45, 12), .12, .5)
    # nem bulutu
    e.an("nem", .0, hisirti(.40), .24, .3)
    e.an("nem", .08, yagmur(1.05), .22, .5)
    for i, a in enumerate(ATLA):
        e.an("nem", a, sicrama(.45), .22, (.4, .6, .5)[i])
    e.an("nem", .50, baloncuk(9, .62), .16, .5)
    # köpük partisi, kapak küt
    e.an("bozul", .0, baloncuk(14, 1.0, 3), .20, .5)
    e.an("bozul", .06, parti_dudugu(.42), .10, .4)
    e.an("bozul", .10, kalabalik(1.0, 1.5), .08, .5)
    e.an("bozul", .86, vizilti(.32, 200, 1, 340), .14, .7)
    e.an("bozul", e.boy("bozul") - .26, tokmak(), .44, .5)
    e.an("bozul", e.boy("bozul") - .26, metal(1.0, .3), .10, .5)
    return e.y


karistir = karistirici(muzik, efekt, .27, .55)
