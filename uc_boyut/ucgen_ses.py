"""'Üçgen kelimesini Atatürk türetti' videosunun sesi: neşeli okul teması, eski mektepte kanun-darbuka (hicaz), sarayda görkemli tema, Sivas'ta marş."""
from beste import (Beste, Efekt, R, bas, can, celesta, geri_vurus, gum, hisirti, isilti, kanun, karistirici, kitap_gum, koro, kursun, marimba, okul_zili, pat, ped,
                   pirinc, piyano, pizz, sihir, soru, tahta_tik, tebesir, titrek, tuy_sesi, ud, yayli, yukselis, zil, flut, hz)

KELIME = (.02, .25, .82, 1.39, 1.85)          # sahnede kelimelerin fırladığı anlar (ucgen.c_kelime ile aynı)


def muzik(sure, kes):
    b = Beste(sure, kes)
    # açılış: okul teması, do majör
    b.cal(gum(), 0, .55)
    b.cal(zil(2.0, .5), 0, .20, .6)
    b.akor("ucgen", "C3 G3 E4 | F3 C4 A4 *.8 | G3 D4 B4 *.7", ped, .13)
    b.ezgi("ucgen", "G5 E5 C5 E5 G5 C6 B5 G5 A5 G5", celesta, .20)
    b.ezgi("ucgen", "G4 E4 C4 E4 G4 C5 B4 G4 A4 G4", marimba, .30)
    b.ezgi("ucgen", "C3 G3 C3 G3 F3", pizz, .42, oda=.3)
    b.ezgi("ucgen", ". E4+G4 . E4+G4 . E4+G4 . F4+A4 . F4+B4", pizz, .24, oda=.3)
    b.ritim("ucgen", "h.hhh.hhhh ..A...A...", .9)
    # eski mektep: hicaz, kanun ve darbuka
    b.akor("musel", "D3 A3 D4", ped, .12)
    b.ezgi("musel", "D5 Eb5 F#5 G5 F#5 Eb5 D5 C5 D5 . A4 .", kanun, .34, gez=.2)
    b.ezgi("musel", "D3 . D3 A2 D3 .", ud, .50, oda=.3)
    b.ritim("musel", "D.tkt.D.t.kk", .95)
    # 1937: kitap çıkıyor
    b.akor("kitap", "A2 E3 C4 | F2 C3 A3", ped, .15)
    b.ezgi("kitap", "A4 C5 E5 A5 G5 E5 F5 A5 C6 B5 A5 G5", marimba, .30)
    b.ezgi("kitap", "A5 . E5 . G5 . F5 . C6 . A5 .", celesta, .15)
    b.ezgi("kitap", "A2 A2 A2 F2 F2 F2", yayli, .42, oda=.3)
    b.ritim("kitap", "h.hhh.hhh.hh ..A...A...A.", .8)
    # yazarı kim: merak
    b.akor("yazarsiz", "G2 D3 F3 B3", titrek, .15)
    b.ezgi("yazarsiz", "G5 . F5 . D5 . B4 .", celesta, .20)
    b.ezgi("yazarsiz", "G3 . G3 . G3 . G3 G3", pizz, .34, oda=.3)
    b.ritim("yazarsiz", "x.y.x.y.", .85)
    b.cal(geri_vurus(.8), kes["yazan"] - .8, .50)
    # Atatürk yazdı: görkemli
    t, d = kes["yazan"], b.boy("yazan")
    b.cal(gum(), t, .90)
    b.cal(zil(2.2, .6), t, .30, .4)
    b.akor("yazan", "C3 G3 C4 E4 | F2 C3 A3 F4 *.8 | G2 D3 B3 G4 *.6", pirinc, .16)
    b.akor("yazan", "E4 G4 C5 | F4 A4 C5 *.8 | G4 B4 D5 *.6", koro, .20)
    b.ezgi("yazan", "E5 G5 C6 E6 C6 A5 B5 D6", piyano, .26)
    b.ritim("yazan", "B.....BB", .85)
    # kelimeler: her kelime bir basamak yukarı
    for a, k in zip(KELIME, ("C5", "E5", "G5", "C6", "E6")):
        for okt, c, g in ((1, celesta, .34), (.5, marimba, .50)):
            b.cal(c(hz(k) * okt, 1.2), kes["kelime"] + a, g, .5, .7)
    b.akor("kelime", "F2 C3 A3 | G2 D3 B3 | C3 G3 E4 *1.1", ped, .14)
    b.ezgi("kelime", "F2 F2 C3 F2 G2 G2 D3 G2 C3 C3 G2 C3", bas, .30, oda=.2)
    b.ritim("kelime", "K.h.A.h.K.h.A.hh", .85)
    for i, k in enumerate(("C6", "E6", "G6", "C7")):
        b.cal(celesta(hz(k), 1.0), kes["kelime"] + 2.32 + i * .09, .22, .35 + .1 * i, .8)
    # Sivas: ağırbaşlı marş
    b.akor("sivas", "A2 E3 A3 C4 | F2 C3 F3 A3", pirinc, .13)
    b.ezgi("sivas", "C5 - D5 E5 - G5 F5 -", flut, .22, gez=.1)
    b.ritim("sivas", "S..SS.SS B...B...", .60)
    b.akor("ders", "F2 C3 A3 | G2 D3 B3 | G2 D3 F3 *.6", ped, .15)
    b.ezgi("ders", "A5 F5 C5 F5 B5 G5 D5 G5", piyano, .22)
    b.ezgi("ders", "F2 F2 G2 G2", yayli, .40, oda=.3)
    b.cal(yukselis(.7), kes["bugun"] - .7, .26)
    # bugün: tema geri döner, sonu açılışa bağlanır
    b.akor("bugun", "C3 G3 E4 | A2 E3 C4 | F3 C4 A4 | G3 D4 B4", ped, .13)
    b.ezgi("bugun", "G5 E5 C5 E5 A5 E5 C5 E5 A5 C6 F6 C6 B5 D6 G6 .", celesta, .20)
    b.ezgi("bugun", "G4 E4 C4 E4 A4 E4 C4 E4 A4 C5 F5 C5 B4 D5 G5 .", marimba, .30)
    b.ezgi("bugun", "C3 G3 A2 E3 F3 C3 G3 D3", pizz, .42, oda=.3)
    b.ritim("bugun", "K.h.A.h.K.h.A.h.", .55, 0, .5)
    b.ritim("bugun", "K.h.A.hhK.h.A.hh", .85, .5, 1)
    return b.bitir()


def efekt(sure, kes, an):
    e = Efekt(sure, kes)
    e.an("ucgen", .0, isilti(1.8, 20), .16, .55)
    e.an("ucgen", .22, hisirti(.7), .8, .5)                             # üçgen dönüyor
    e.an("musel", .03, tebesir(1.25, 4.5), .55, .42)
    for i in range(5):                                                 # çubuk tahtaya vuruyor
        e.an("musel", .40 + i * .195, tahta_tik(), .85 - .13 * i, .45)
    for a, f, p in ((1.30, 1.0, .3), (1.46, 1.35, .72), (1.62, .85, .52)):   # soru işaretleri
        e.an("musel", a, soru(f), .42, p)
    for i in range(10):
        e.an("kitap", .10 + .115 * i, kitap_gum(R.uniform(.95, 1.25)), .34 + .03 * (i % 3), .3 if i % 2 else .7)
    e.an("kitap", .52, kitap_gum(.75), 1.0, .5)
    e.an("yazarsiz", .0, hisirti(.5), .6, .6)
    e.an("yazarsiz", .92, pat(.9), .55, .5)
    e.an("yazarsiz", 1.22, soru(.75), .75, .5)
    e.an("yazan", .0, gum(), .4)
    e.an("yazan", .15, tuy_sesi(e.boy("yazan") - .2), .55, .62)
    e.an("yazan", .2, isilti(1.3, 16), .16, .45)
    for i, a in enumerate(KELIME):
        e.an("kelime", a, pat(.8 + .16 * i), .80, (.3, .7, .5, .3, .7)[i])
        e.an("kelime", a, hisirti(.28), .5, .5)
    e.an("sivas", .0, okul_zili(.55), .20, .35)
    e.an("sivas", .10, tebesir(e.boy("sivas") - .1, 3.0), .42, .5)
    e.an("ders", .0, tebesir(e.boy("ders") - .25, 3.6), .80, .52)
    e.an("bugun", .0, kursun(1.25), .75, .5)
    e.an("bugun", 1.32, sihir(1.0), .30, .5)
    e.an("bugun", 1.34, pat(.7), .7)
    e.an("bugun", 1.36, hisirti(.6), .9, .5)
    for i in range(3):
        e.an("bugun", 1.80 + .08 * i, pat(1.1 + .2 * i), .35, (.5, .3, .7)[i])
    return e.y


karistir = karistirici(muzik, efekt)
