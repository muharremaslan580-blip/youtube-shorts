"""'Üçgen kelimesini Atatürk türetti' videosunun düz çizimleri: dört kara tahta, kitap kapağı, defter, Boğaz'ın gece manzarası.

    python3 uc_boyut/ucgen_cizim.py [ad ...]     → cache/cizim/*.png
"""
import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from cizim import Baski, Tebesir, kagit, ok_ucu, rgb, yaz, yay

W, H = 2500, 1440                          # kara tahta: 1 metre = 1000 piksel, sol üst köşe x=-1.25, z=2.42


def tp(x, z):
    """Sahne metresi → tahta pikseli"""
    return np.array([(x + 1.25) * 1000, (2.42 - z) * 1000])


def eskenar(cx, cz, b):
    """Eşkenar üçgenin köşeleri (tepe, sol, sağ), ağırlık merkezi (cx, cz), metre."""
    R = b / math.sqrt(3)
    return [tp(cx + R * math.cos(a), cz + R * math.sin(a)) for a in np.radians((90, 210, 330))]


def t_acilis():
    c = Tebesir(W, H, 5)
    A, B, C = eskenar(0, 1.66, .94)
    c.cizgi([A, B], 13)
    c.cizgi([B, C], 13)
    c.cizgi([C, A], 13)
    c.yazi("a² + b² = c²", "el", 130, 560, 1160, renkli=.0)
    c.yazi("A = a·h / 2", "el", 130, 1950, 1130)
    c.yazi("180°", "el", 150, 520, 560, renkli=1)
    c.cizgi(yay(2010, 560, 150, 150, 0, 360, 60), 9)
    c.cizgi([(2010, 560), (2130, 470)], 9, renkli=1)
    c.kaydet("t_acilis")


ESKI = dict(k=[tp(-.24 + dx, 1.33 + dz) for dx, dz in ((0, .20), (-.24, -.17), (.24, -.17))])


def t_eski():
    c = Tebesir(W, H, 8)
    c.yazi("هندسه", "osmanli", 120, 1840, 230, sagdan=True, g=170)                    # hendese: geometri
    x, y = tp(-.24, 1.80)
    c.yazi("مثلث", "osmanli", 330, x, y, (0, .55), sagdan=True)                      # müselles: üçgen
    A, B, C = ESKI["k"]
    c.cizgi([A, B], 13, (.55, .68))
    c.cizgi([B, C], 13, (.68, .84))
    c.cizgi([C, A], 13, (.84, 1.0))
    for (p, k, dx, dy) in ((A, "ا", -48, -8), (B, "ب", -52, 22), (C, "ج", 56, 18)):
        c.yazi(k, "osmanli", 92, p[0] + dx, p[1] + dy, (.9, .95), 1, sagdan=True)
    c.kaydet("t_eski")


# Sivas: elin izleyeceği yol, sırayla. (noktalar [metre], başlangıç, bitiş)
_S = [(.04, 1.88), (-.22, 1.43), (.36, 1.43)]
SIVAS = [([_S[0], _S[1]], .00, .24), ([_S[1], _S[2]], .27, .52), ([_S[2], _S[0]], .55, .80)]


def t_sivas():
    c = Tebesir(W, H, 11)
    for P, a, b in SIVAS:
        c.cizgi([tp(*p) for p in P], 17, (a, b))
    (ax, az), (bx, bz), (cx, cz) = _S
    q = tp(cx, cz)
    c.cizgi(yay(q[0], q[1], 112, 112, 180, 235, 24), 13, (.84, .95), 1)          # sağ köşede açı yayı
    c.yazi("açı", "el", 88, *tp(cx - .175, cz + .055), (.90, .97), 1)
    c.yazi("kenar", "el", 88, *tp(cx - .085, 1.70), (0, 0), egik=-57)
    c.yazi("taban", "el", 88, *tp(.07, 1.375), (0, 0))
    c.yazi("ÜÇGEN", "el", 190, *tp(.10, 1.20), (0, 0), 1)
    c.yazi("13 Kasım 1937", "el", 84, *tp(-.86, 2.30), g=200)
    c.kaydet("t_sivas")


def t_kelime():
    c = Tebesir(W, H, 14)
    for i in range(26):
        c.cizgi([(i * 100, 0), (i * 100, H)], 2.5, g=70, titre=.2)
    for i in range(15):
        c.cizgi([(0, i * 100), (W, i * 100)], 2.5, g=70, titre=.2)
    for r in (330, 480):
        c.cizgi(yay(1250, 720, r, r, 0, 360, 90), 5, g=110)
    c.kaydet("t_kelime")


def kapak():
    b = Baski(850, 1200, "#EADBB4", 6, .9)
    koyu, kir = "#23304E", "#B3261E"
    b.kutu((38, 38), (812, 1162), koyu, 6).kutu((56, 56), (794, 1144), koyu, 2)
    b.yazi("KÜLTÜR BAKANLIĞI", "ince", 46, 425, 118, koyu, ara=6)
    b.yazi("GEOMETRİ", "anton", 178, 425, 268, kir, ara=4, encok=690)
    b.cizgi([(180, 392), (670, 392)], koyu, 4)
    A, B, C = [(425 + 172 * math.cos(a), 585 - 172 * math.sin(a)) for a in np.radians((90, 210, 330))]
    b.cizgi([tuple(p) for p in yay(425, 585, 172, 172, 0, 360, 120)], koyu, 6)
    b.cizgi([A, B, C, A, B], koyu, 6)
    b.cizgi([(425, 585), A], kir, 5)
    b.yazi("DEVLET BASIMEVİ", "ince", 44, 425, 1040, koyu, ara=5)
    b.yazi("İSTANBUL 1937", "ince", 44, 425, 1096, koyu, ara=5)
    b.kaydet("kapak_geometri")


def geo_sayfa(ad, sag):
    """Geometri kitabının açık iki sayfası (880x1200)."""
    b = Baski(880, 1200, "#F0E4C6", 12 + sag, .8)
    koyu, kir = "#2A2A30", "#B3261E"
    b.yazi("ÜÇGEN" if not sag else "ÇEMBER", "kitap", 92, 440, 130, kir, ara=6)
    if not sag:
        A, B, C = [(440 + 210 * math.cos(a), 440 - 210 * math.sin(a)) for a in np.radians((90, 210, 330))]
        b.cizgi([A, B, C, A, B], koyu, 7)
        for p, k in ((A, "A"), (B, "B"), (C, "C")):
            b.yazi(k, "kitap", 56, 440 + (p[0] - 440) * 1.24, 440 + (p[1] - 440) * 1.20, koyu)
    else:
        b.cizgi([tuple(p) for p in yay(440, 430, 190, 190, 0, 360, 120)], koyu, 7)
        b.cizgi([(440, 430), (590, 313)], kir, 6)
        b.yazi("r", "kitap", 56, 500, 345, kir)
    r = np.random.default_rng(5 + sag)
    for i in range(11):                                       # satır gibi görünen çizgiler
        x = 110
        while x < 770 - (300 if i % 4 == 3 else 0):
            e = r.uniform(26, 92)
            b.cizgi([(x, 720 + i * 38), (min(x + e, 770), 720 + i * 38)], "#6A6458", 9)
            x += e + 18
    b.kaydet(ad)


def defter():
    """Bugünün kareli defteri: çizgiler ayrı resimde, el yazısı sırayla açılır. 1500x2000, 10000 piksel = 1 metre."""
    w, h = 1500, 2000
    z = kagit(w, h, "#FDFCF6", 4, .08)
    d = Image.new("L", (w, h), 0)
    q = ImageDraw.Draw(d)
    for i in range(0, w, 50):
        q.line([(i, 0), (i, h)], fill=120, width=3)
    for i in range(0, h, 50):
        q.line([(0, i), (w, i)], fill=120, width=3)
    m = np.asarray(d, np.float32)[..., None] / 255
    z = z * (1 - m) + np.array(rgb("#9CC4EE"), np.float32) / 255 * m
    z[:, 148:154] = np.array(rgb("#F08A8A"), np.float32) / 255
    yaz("defter_kagit", z)
    c = Tebesir(w, h, 21)
    for P, a, b in DEFTER:
        c.cizgi([(p[0] * 10000 + w / 2, h / 2 - p[1] * 10000) for p in P], 15, (a, b), titre=.8)
    c.yazi("üçgen", "el", 270, 800, 1160, (0, 0), 1)
    c.yazi("açı", "el", 200, 430, 1420, (0, 0))
    c.yazi("çember", "el", 200, 1010, 1420, (0, 0))
    c.yazi("yarıçap", "el", 200, 520, 1660, (0, 0))
    c.yazi("artı  +", "el", 200, 1130, 1660, (0, 0))
    c.yazi("eksi  −", "el", 200, 560, 1880, (0, 0))
    c.kaydet("defter", 0)


_D = [(.004, .086), (-.044, .010), (.052, .010)]
DEFTER = [([_D[0], _D[1]], 0, .30), ([_D[1], _D[2]], .34, .64), ([_D[2], _D[0]], .68, 1.0)]


def manzara():
    """Dolmabahçe'den gece Boğaz: ay, yakamoz, karşı kıyının ışıkları."""
    w, h = 1800, 1400
    uf = 860
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    k = np.clip(y / uf, 0, 1)[..., None]
    z = np.array(rgb("#0C1A45"), np.float32) / 255 * (1 - k) + np.array(rgb("#3E67A8"), np.float32) / 255 * k
    ax, ay = 760, 330
    d = np.hypot(x - ax, y - ay)
    z = z + (np.exp(-d / 210) * .42 + np.exp(-d / 60) * .55)[..., None] * np.array([1.0, .95, .80], np.float32)
    z = np.where((d < 58)[..., None], np.array([1.0, .97, .86], np.float32) * (1 - .10 * ((np.sin(x / 13) * np.cos(y / 17)) > .4))[..., None], z)
    r = np.random.default_rng(3)
    for _ in range(150):
        i, j = r.integers(0, 640), r.integers(0, w)
        z[i:i + 3, j:j + 3] += r.uniform(.2, .7)
    # deniz ve yakamoz
    s = np.clip((y - uf) / (h - uf), 0, 1)
    den = np.array(rgb("#2C5088"), np.float32) / 255 * (1 - s[..., None]) + np.array(rgb("#0A1838"), np.float32) / 255 * s[..., None]
    dal = np.sin((y - uf) * .22 / (.18 + s) + 3 * np.sin(x * .013 + y * .05)) * np.sin(x * .031 + 4 * np.sin(y * .09))
    en = 40 + 330 * s
    yak = np.exp(-((x - ax) / en) ** 2) * np.clip(dal * 1.5 + .25, 0, 1)
    den = den + yak[..., None] * np.array([1.0, .92, .70], np.float32) * .85 + (.03 * dal)[..., None]
    z = np.where((y > uf)[..., None], den, z)
    # karşı kıyı
    im = Image.new("L", (w, h), 0)
    q = ImageDraw.Draw(im)
    tepe = [(i, uf - 78 - 30 * math.sin(i / 260 + .6) - 18 * math.sin(i / 97)) for i in range(0, w + 20, 20)]
    q.polygon([(0, uf + 2)] + tepe + [(w, uf + 2)], fill=255)

    def cami(cx, b):
        t = uf - 74
        q.pieslice([cx - b, t - b, cx + b, t + b], 180, 360, fill=255)
        q.rectangle([cx - b * 1.15, t, cx + b * 1.15, uf], fill=255)
        q.line([(cx, t - b), (cx, t - b * 1.4)], fill=255, width=4)
        for s_ in (-1.6, 1.6):
            q.rectangle([cx + s_ * b - 4, t - b * 1.7, cx + s_ * b + 4, uf], fill=255)
            q.polygon([(cx + s_ * b - 6, t - b * 1.7), (cx + s_ * b + 6, t - b * 1.7), (cx + s_ * b, t - b * 2.2)], fill=255)
    cami(520, 44)
    cami(1500, 34)
    m = np.asarray(im.filter(ImageFilter.GaussianBlur(1.0)), np.float32)[..., None] / 255
    z = z * (1 - m) + np.array(rgb("#0E1A38"), np.float32) / 255 * m
    for _ in range(170):
        j = int(r.integers(0, w - 4))
        ust = int(tepe[j // 20][1]) + 10
        i = int(r.integers(ust, uf - 2))
        c = np.array([1.0, r.uniform(.65, .9), r.uniform(.3, .55)], np.float32)
        z[i:i + 4, j:j + 4] = c
        z[uf + 4:uf + 4 + int(r.integers(20, 70)), j:j + 3] += c * .22
    yaz("manzara_bogaz", z)


HEPSI = dict(t_acilis=t_acilis, t_eski=t_eski, t_sivas=t_sivas, t_kelime=t_kelime, kapak=kapak, geo_sol=lambda: geo_sayfa('geo_sol', 0), geo_sag=lambda: geo_sayfa('geo_sag', 1), defter=defter, manzara=manzara)

def ciz(k):
    HEPSI[k]()


if __name__ == "__main__":
    from multiprocessing import Pool
    ad = sys.argv[1:] or list(HEPSI)
    with Pool(min(4, len(ad))) as h:                     # resimler birbirinden bağımsız
        for i in [h.apply_async(ciz, (k,)) for k in ad]:
            i.get()
    print("çizildi:", ", ".join(ad))
