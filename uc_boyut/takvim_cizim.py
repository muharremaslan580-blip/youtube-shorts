"""'Bir gecede 585 yıl' videosunun düz çizimleri: sayaç rakamları, takvim yaprakları, duvar kâğıdı, halı, saat kadranı, gece şehri, çöl göğü, kanun kâğıdı.

    python3 uc_boyut/takvim_cizim.py [ad ...]     → cache/cizim/*.png
"""
import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from cizim import Baski, bas, gurultu, kagit, rgb, tip, yaz


def ortala(b, metin, ad, boy, cx, cy, renk, en=None):
    """Harfin gerçek kutusunu (cx, cy)'ye ortalar; Baski.yazi satır yüksekliğine göre ortalar, rakamlar kayar."""
    f = tip(ad, boy * 2)
    x0, y0, x1, y1 = f.getbbox(metin)
    if en and (x1 - x0) / 2 > en:
        f = tip(ad, boy * 2 * en / ((x1 - x0) / 2))
        x0, y0, x1, y1 = f.getbbox(metin)
    b.z = bas(b.z, b._maske(lambda d: d.text((cx * 2 - (x0 + x1) / 2, cy * 2 - (y0 + y1) / 2), metin, font=f, fill=255)), renk)


def serit():
    """Sayaç tamburu: 0-9 alt alta (her biri 400x640); ayrıca hızlı dönerken görünen dikine bulanık hâli."""
    h = 640
    b = Baski(400, 10 * h, "#F8F1E0", 3, 0)
    for i in range(10):
        ortala(b, str(i), "anton", 740, 200, h * i + h // 2, "#191A20", 306)
        b.cizgi([(0, h * i), (400, h * i)], "#C8B486", 7)
    yaz("sayac_serit", b.z)
    k = 560
    c = np.cumsum(np.concatenate([b.z[-k:], b.z, b.z[:k]]).astype(np.float64), 0)
    yaz("sayac_bulanik", ((c[k + k // 2:k + k // 2 + 10 * h] - c[k // 2:k // 2 + 10 * h]) / k).astype(np.float32))


def yaprak(ad, yil, yil_o, gun, gun_o, ay_o, hafta_o, kir, tohum):
    """Duvar takvimi yaprağı 800x1040: yıl ve gün iki rakamla, ay ve gün adı eski harflerle (1926'da harfler henüz değişmemişti)."""
    b = Baski(800, 1040, "#F8F1DE", tohum, .45)
    koyu = "#23262E"
    r = kir or koyu
    b.kutu((26, 26), (774, 1014), r, 6).kutu((42, 42), (758, 998), r, 2)
    b.kutu((42, 42), (758, 356), r)
    ortala(b, yil, "anton", 300, 400, 199, "#FBF5E4", 640)
    ortala(b, gun, "anton", 420, 280, 580, r, 340)
    b.yazi(yil_o, "osmanli", 120, 610, 420, r, sagdan=True)
    b.yazi(gun_o, "osmanli", 250, 610, 610, r, sagdan=True)
    b.cizgi([(90, 800), (710, 800)], r, 4)
    b.yazi(ay_o, "osmanli", 118, 520, 885, koyu, sagdan=True, encok=360)
    b.yazi(hafta_o, "osmanli", 84, 205, 895, koyu, sagdan=True, encok=230)
    b.kaydet(ad)


def kart():
    """Takvimin arkalığı 1000x1560: yaldızlı bordo, üstünde karlı gece manzarası."""
    b = Baski(1000, 1560, "#7C1522", 9, .7)
    al = "#D9A94A"
    b.kutu((28, 28), (972, 1532), al, 8, 30).kutu((52, 52), (948, 1508), al, 3, 22)
    im = Image.new("RGB", (840, 330))
    d = ImageDraw.Draw(im)
    for i in range(330):
        k = i / 330
        d.line([(0, i), (840, i)], fill=tuple(int(a * (1 - k) + c * k) for a, c in zip(rgb("#14235C"), rgb("#7D9BD0"))))
    d.ellipse([610, 40, 690, 120], fill=rgb("#FFF3C4"))
    r = np.random.default_rng(4)
    for _ in range(60):
        x, y = r.integers(0, 840), r.integers(0, 200)
        d.ellipse([x, y, x + 3, y + 3], fill=(255, 255, 255))
    d.polygon([(0, 330), (0, 250), (170, 190), (330, 245), (520, 180), (700, 240), (840, 205), (840, 330)], fill=rgb("#EAF1FB"))
    for x, h in ((300, 150), (470, 150)):                          # minareler ve kubbe
        d.rectangle([x - 7, 235 - h, x + 7, 260], fill=rgb("#2A3560"))
        d.polygon([(x - 10, 235 - h), (x + 10, 235 - h), (x, 190 - h)], fill=rgb("#2A3560"))
    d.pieslice([325, 130, 445, 250], 180, 360, fill=rgb("#2A3560"))
    d.rectangle([315, 190, 455, 262], fill=rgb("#2A3560"))
    for x in (345, 385, 425):
        d.rectangle([x - 7, 215, x + 7, 243], fill=rgb("#FFD978"))
    b.z[84:414, 80:920] = np.asarray(im.filter(ImageFilter.GaussianBlur(.8)), np.float32) / 255
    b.kutu((80, 84), (920, 414), al, 7)
    for i in range(11):                                            # altta yaldızlı dizi
        x = 120 + i * 76
        b.kutu((x - 14, 1450 - 14), (x + 14, 1450 + 14), al, 0, 14)
    b.kaydet("takvim_kart")


def duvar(ad, zemin, motif, serit_):
    """Duvar kâğıdı 1000x1000 (yan yana döşenir)."""
    n = 1000
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n * 2 * math.pi
    f = np.zeros((n, n), np.float32)
    for s in (0, 1):                                               # yarım kaydırılmış iki sıra şemse motifi
        X, Y = np.mod(2 * x + math.pi * s, 2 * math.pi) - math.pi, np.mod(2 * y + math.pi * s, 2 * math.pi) - math.pi
        r, a = np.hypot(X * 1.35, Y * .85), np.arctan2(Y * .85, X * 1.35)
        yap = .92 + .30 * np.cos(6 * a) + .10 * np.cos(12 * a)
        f = np.maximum(f, np.clip((yap - r) * 9, 0, 1) * np.clip((r - .62 * yap) * 9, 0, 1))
        f = np.maximum(f, np.clip((.40 + .12 * np.cos(4 * a) - r) * 9, 0, 1))
        f = np.maximum(f, np.clip(1 - np.abs(r - 1.42) * 14, 0, 1) * (np.cos(16 * a) > 0))
    z = np.array(rgb(zemin), np.float32)[None, None] / 255 * (1 + .03 * gurultu(n, n, 90, .5, 5))[..., None]
    z = z * (1 - .5 * (np.abs(np.sin(4 * x)) < .05)[..., None]) + .5 * (np.abs(np.sin(4 * x)) < .05)[..., None] * np.array(rgb(serit_), np.float32) / 255
    yaz(ad, z * (1 - .75 * f[..., None]) + .75 * f[..., None] * np.array(rgb(motif), np.float32) / 255)


def hali():
    """Kilim 900x1400."""
    w, h = 900, 1400
    im = Image.new("RGB", (w, h), rgb("#8E1B26"))
    d = ImageDraw.Draw(im)
    R = [rgb(k) for k in ("#F1DFB4", "#1F3A63", "#D88B2A", "#2E6B4F", "#5A0F18")]
    for i, (k, r) in enumerate(((0, R[1]), (46, R[0]), (62, R[4]), (120, R[0]), (134, rgb("#A42430")))):
        d.rectangle([k, k, w - k, h - k], fill=r)
    for i in range(0, w - 200, 58):
        for y in (72, h - 112):
            d.polygon([(75 + i, y + 20), (97 + i, y), (119 + i, y + 20), (97 + i, y + 40)], fill=R[2 + i // 58 % 2])
    for i in range(0, h - 270, 58):
        for x in (72, w - 112):
            d.polygon([(x, 137 + i), (x + 20, 115 + i), (x + 40, 137 + i), (x + 20, 159 + i)], fill=R[2 + i // 58 % 2])

    def elmas(cx, cy, b, renkler):
        for k, r in enumerate(renkler):
            q = b * (1 - k / len(renkler))
            P = []
            for s in range(4):                                     # basamaklı kenar
                for j in range(6):
                    a, c = q * (1 - j / 6), q * j / 6 * 1.35
                    a2 = q * (1 - (j + 1) / 6)
                    X = [(a, c), (a, q * (j + 1) / 6 * 1.35), (a2, q * (j + 1) / 6 * 1.35)]
                    X = X if s in (0, 2) else X[::-1]
                    P += [((cx + u * (1 if s in (0, 3) else -1)), cy + v * (1 if s in (0, 1) else -1)) for u, v in X]
            d.polygon(P, fill=r)
    for cy in (400, 700, 1000):
        elmas(450, cy, 210, (R[0], R[1], R[2], R[4], R[0]))
    for cy in (250, 550, 850, 1150):
        for cx in (215, 685):
            elmas(cx, cy, 80, (R[3], R[0], R[1]))
    z = np.asarray(im, np.float32) / 255
    n = gurultu(w, h, 160, .3, 8)
    dok = 1 + .10 * n + .05 * np.sin(np.arange(h) * 1.6)[:, None]
    yaz("hali", z * dok[..., None] * .92)


def kadran():
    """Duvar saati kadranı 700x700, Roma rakamlı."""
    b = Baski(700, 700, "#F7F0DD", 6, .3)
    b.kutu((8, 8), (692, 692), "#B98A35", 14, 342)
    f = "#1D1E24"
    for i in range(60):
        a = i * math.pi / 30
        r0 = 300 if i % 5 else 288
        b.z = b.z
        b.cizgi([(350 + r0 * math.sin(a), 350 - r0 * math.cos(a)), (350 + 312 * math.sin(a), 350 - 312 * math.cos(a))], f, 3 if i % 5 else 8)
    for i, k in enumerate(("XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI")):
        a = i * math.pi / 6
        b.yazi(k, "kitap", 74, 350 + 235 * math.sin(a), 350 - 235 * math.cos(a), f)
    b.kaydet("kadran")


def yorgan():
    """Saten yorgan 1200x1200: baklava dikişli."""
    n = 1200
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n
    u, v = (x + y) * 6, (x - y) * 6
    k = np.minimum(np.abs(np.mod(u, 1) - .5), np.abs(np.mod(v, 1) - .5)) * 2          # 1: dikiş hattından en uzak
    d = 1 - np.maximum(np.abs(np.mod(u, 1) - .5), np.abs(np.mod(v, 1) - .5)) * 2
    ton = .62 + .50 * np.clip(d, 0, 1) ** .6 + .10 * k
    r = np.hypot(np.mod(u, 1) - .5, np.mod(v, 1) - .5)
    z = np.array(rgb("#C62F4B"), np.float32)[None, None] / 255 * ton[..., None]
    c = np.clip((.13 - r) * 40, 0, 1)[..., None]
    z = z * (1 - c) + c * np.array(rgb("#F4C95D"), np.float32) / 255 * (.9 + .2 * k[..., None])
    kn = ((x < .06) | (x > .94) | (y < .06) | (y > .94))[..., None]
    yaz("yorgan", np.where(kn, np.array(rgb("#F3E6CE"), np.float32) / 255, z))


def _yildizli(z, r, n, ust, w, h):
    for _ in range(n):
        i, j = int(r.integers(0, ust)), int(r.integers(0, w - 3))
        b = int(r.integers(1, 4))
        z[i:i + b, j:j + b] += r.uniform(.25, .9)
    return z


def _gecis(w, h, duraklar):
    y = np.linspace(0, 1, h)
    c = np.array([rgb(k) for _, k in duraklar], np.float32) / 255
    q = np.array([a for a, _ in duraklar])
    return np.repeat(np.stack([np.interp(y, q, c[:, i]) for i in range(3)], -1)[:, None], w, 1).astype(np.float32)


def sehir():
    """Yılbaşı gecesi İstanbul silueti 2000x2400: üstte gece göğü, altta ışıklı kıyı ve deniz."""
    w, h, uf = 2000, 2400, 1720
    r = np.random.default_rng(12)
    z = _gecis(w, uf, [(0, "#090E30"), (.45, "#1C1D5C"), (.78, "#5B2F7A"), (1, "#C25A78")])
    z = _yildizli(z, r, 420, 1100, w, h)
    su = _gecis(w, h - uf, [(0, "#A04A72"), (.25, "#3B2A68"), (1, "#0B0F30")])
    Y, X = np.mgrid[0:h - uf, 0:w].astype(np.float32)
    su += (.06 * np.sin(Y * .9 / (1 + Y / 60) + 2 * np.sin(X * .02 + Y * .1)))[..., None]
    z = np.concatenate([z, su])
    im = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(im)
    tp = [(i, uf - 150 - 60 * math.sin(i / 330 + .4) - 30 * math.sin(i / 120)) for i in range(0, w + 20, 20)]
    ust = lambda x: tp[int(min(w, max(0, x))) // 20][1]
    d.polygon([(0, uf)] + tp + [(w, uf)], fill=255)

    def cami(cx, b, t):
        d.pieslice([cx - b, t - b, cx + b, t + b], 180, 360, fill=255)
        for s in (-1, 1):
            d.pieslice([cx + s * b * 1.1 - b * .5, t - b * .1, cx + s * b * 1.1 + b * .5, t + b * .9], 180, 360, fill=255)
            for q in (1.75, 2.3):
                x = cx + s * b * q
                d.rectangle([x - 6, t - b * 1.8, x + 6, uf], fill=255)
                d.polygon([(x - 9, t - b * 1.8), (x + 9, t - b * 1.8), (x, t - b * 2.4)], fill=255)
        d.rectangle([cx - b * 1.7, t, cx + b * 1.7, uf], fill=255)
    cami(520, 105, ust(520) + 10)
    cami(1720, 70, ust(1720) + 10)
    kx, kt = 1180, ust(1180)                                       # Galata Kulesi
    d.rectangle([kx - 38, kt - 190, kx + 38, uf], fill=255)
    d.rectangle([kx - 46, kt - 205, kx + 46, kt - 185], fill=255)
    d.polygon([(kx - 44, kt - 205), (kx + 44, kt - 205), (kx, kt - 330)], fill=255)
    for _ in range(120):                                           # evler
        x = r.integers(0, w)
        q, e = ust(x), r.integers(26, 60)
        y = r.uniform(q + 6, uf - 20)
        d.rectangle([x, y - e * .4, x + e, uf], fill=255)
        d.polygon([(x - 4, y - e * .4), (x + e + 4, y - e * .4), (x + e / 2, y - e * .75)], fill=255)
    m = np.asarray(im.filter(ImageFilter.GaussianBlur(1.1)), np.float32)[..., None] / 255
    z = z * (1 - m) + np.array(rgb("#0D1030"), np.float32) / 255 * m
    for _ in range(620):
        j = int(r.integers(0, w - 7))
        i = int(r.integers(int(ust(j)) + 8, uf - 6))
        c = np.array([1.0, r.uniform(.62, .90), r.uniform(.25, .6)], np.float32)
        e = int(r.integers(3, 7))
        z[i:i + e + 1, j:j + e] = c * r.uniform(.7, 1.15)
        n = int(r.integers(40, 190))
        z[uf + 4:uf + 4 + n, j:j + e] += (c * .30)[None, None] * np.linspace(1, 0, n)[:, None, None]
    yaz("sehir_gece", z)


def col():
    """Çölde şafak öncesi gök 2000x1500 (ufuk altta)."""
    w, h = 2000, 1500
    r = np.random.default_rng(6)
    z = _gecis(w, h, [(0, "#0A1238"), (.45, "#23306E"), (.74, "#6A4C86"), (.90, "#D98663"), (1, "#FFD08A")])
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    s = np.exp(-((y - 430 + (x - 1000) * .42) / 150) ** 2) * (.6 + .5 * gurultu(w, h, 8, 1.4, 3)) * np.clip(1 - y / 1000, 0, 1)       # samanyolu
    z = z + (s * .24)[..., None] * np.array([.85, .85, 1.1], np.float32)
    z = _yildizli(z, r, 900, 1050, w, h)
    ax, ay = 1370, 420
    d = np.hypot(x - ax, y - ay)
    z = z + (np.exp(-d / 150) * .35)[..., None] * np.array([1, .96, .82], np.float32)
    hilal = (d < 62) & (np.hypot(x - ax - 26, y - ay + 14) > 54)
    yaz("col_gok", np.where(hilal[..., None], np.array([1, .97, .84], np.float32), z))


def pano(ad, yil, renk):
    """Meclisteki yıl levhası 1400x700."""
    b = Baski(1400, 700, "#1D2B45", 4, .4)
    b.kutu((26, 26), (1374, 674), "#D9A94A", 12)
    ortala(b, yil, "anton", 520, 700, 352, renk, 1140)
    b.kaydet(ad)


def kanun():
    """Kabul edilen kanunun kâğıdı 900x1200."""
    b = Baski(900, 1200, "#F3E9D0", 7, .6)
    k = "#26262C"
    b.yazi("KANUN No. 698", "kitap", 82, 450, 150, k)
    b.cizgi([(120, 220), (780, 220)], k, 4)
    b.yazi("Takvimde Tarih Mebdeinin", "kitap", 50, 450, 300, k)
    b.yazi("Tebdili Hakkında Kanun", "kitap", 50, 450, 366, k)
    r = np.random.default_rng(2)
    for i in range(9):
        x = 110
        while x < 780 - (330 if i in (3, 8) else 0):
            e = r.uniform(24, 90)
            b.cizgi([(x, 480 + i * 46), (min(790, x + e), 480 + i * 46)], "#6B665C", 9)
            x += e + 18
    b.yazi("26 Kânunuevvel 1341", "kitap", 46, 450, 960, k)
    b.yazi("(26 Aralık 1925)", "kitap", 40, 450, 1022, k)
    b.kaydet("kanun")


def blok(ad, gun, ay, yil, zemin, renk):
    """Domino taşı yüzü 600x900: takvim yaprağı. Aralık taşlarında gün üstte, arkadakiler de okunsun."""
    b = Baski(600, 900, zemin, 5, .25)
    if yil is None:
        ortala(b, gun, "anton", 640, 300, 330, "#1E2028", 490)
        b.kutu((0, 690), (600, 900), renk)
        ortala(b, ay, "anton", 140, 300, 795, "#FFF8E6", 500)
    else:
        b.kutu((0, 0), (600, 215), renk)                          # önündeki taş alt yarıyı örter: yazılar üstte
        ortala(b, gun + " " + ay, "anton", 150, 300, 110, "#FFF8E6", 520)
        ortala(b, yil, "anton", 300, 300, 385, "#1E2028", 530)
        b.kutu((60, 560), (540, 572), renk)
        ortala(b, "YENİ YIL", "anton", 120, 300, 680, renk, 460)
    b.kaydet(ad)


def turk_bayragi():
    """Türk bayrağı, 1200x800, resmî oranlarla (G=800)."""
    G, k = 800, 3
    im = Image.new("L", (1200 * k, G * k), 0)
    d = ImageDraw.Draw(im)
    da = lambda cx, r, f: d.ellipse([(cx - r) * G * k, (.5 - r) * G * k, (cx + r) * G * k, (.5 + r) * G * k], fill=f)
    da(.5, .25, 255)
    da(.5625, .20, 0)
    cx, r = .5625 - .20 + 1 / 3 + .125, .125
    P = [((cx + (r if i % 2 == 0 else r * .381966) * math.cos(math.pi + math.pi * i / 5)) * G * k, (.5 + (r if i % 2 == 0 else r * .381966) * math.sin(math.pi + math.pi * i / 5)) * G * k) for i in range(10)]
    d.polygon(P, fill=255)
    m = np.asarray(im.resize((1200, G), Image.LANCZOS), np.float32)[..., None] / 255
    yaz("turk_bayragi", np.array(rgb("#E30A17"), np.float32) / 255 * (1 - m) + m)


HEPSI = {"serit": serit, "kart": kart, "hali": hali, "kadran": kadran, "yorgan": yorgan, "sehir": sehir, "col": col, "kanun": kanun, "bayrak": turk_bayragi,
         "yaprak_31": lambda: yaprak("yaprak_31", "1341", "١٣٤١", "31", "٣١", "كانون اول", "پنجشنبه", None, 11),
         "yaprak_1": lambda: yaprak("yaprak_1", "1926", "١٩٢٦", "1", "١", "كانون ثانی", "جمعه", "#C01F28", 12),
         "duvar": lambda: duvar("duvar_yesil", "#4F7566", "#86A892", "#3E6154"),
         "pano": lambda: (pano("pano_1341", "1341", "#EDE6D2"), pano("pano_1926", "1926", "#FFD04A")),
         "blok": lambda: ([blok(f"blok_{g}", str(g), "ARALIK", None, "#FBF6E8", "#31507F") for g in range(26, 32)], blok("blok_1", "1", "OCAK", "1926", "#FFF6DC", "#C8202B"))}


def ciz(k):
    HEPSI[k]()


if __name__ == "__main__":
    from multiprocessing import Pool
    ad = sys.argv[1:] or list(HEPSI)
    with Pool(min(4, len(ad))) as h:
        for i in [h.apply_async(ciz, (k,)) for k in ad]:
            i.get()
    print("çizildi:", ", ".join(ad))
