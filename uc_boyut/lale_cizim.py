"""Lale videosunun düz resimleri: Hollanda dekoru, çini duvar, tek çini, Avrupa haritası, boş isimli ferman."""
import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import harita_cizim
from cizim import KLASOR, Baski, gurultu, kagit, rgb, tip
from kutup_cizim import kaydet


def dekor():
    """Karton Hollanda manzarası: bulutlu gök, renk renk lale şeritleri, kanal, uzakta değirmenler."""
    W, H, U = 1500, 1900, 1300
    t = np.linspace(0, 1, U)[:, None, None]
    a = np.zeros((H, W, 3), np.float32)
    a[:U] = np.array(rgb("#58B7F0")) * (1 - t) + np.array(rgb("#DDF4FF")) * t
    a[U:] = rgb("#6DB84A")
    im = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(im)
    for x, y, b in ((230, 330, 92), (1180, 240, 108), (760, 610, 70), (1330, 800, 74), (110, 860, 64)):
        for o, s, k in ((-1.4, .2, .72), (-.5, -.25, 1.0), (.55, -.12, .92), (1.4, .22, .70), (0, .28, .9)):
            d.ellipse([x + (o - k) * b, y + (s - k) * b, x + (o + k) * b, y + (s + k) * b], fill=(255, 255, 255))
    R = ("#E4202C", "#FFC83A", "#FF6FA5", "#FFFFFF", "#8E4FC0", "#FF8A2A", "#E4202C", "#FFD94A", "#FF6FA5")
    n = 22
    for i in range(n):                                            # kaçış noktasına giden lale şeritleri
        x0, x1 = (i / n - .5) * 5.2 * W + W / 2, ((i + .62) / n - .5) * 5.2 * W + W / 2
        q0, q1 = W / 2 + (x0 - W / 2) * .035, W / 2 + (x1 - W / 2) * .035
        d.polygon([(x0, H), (x1, H), (q1, U + 6), (q0, U + 6)], fill=rgb(R[i % len(R)]))
        for j in range(26):
            v = (j / 26) ** 2.2
            y = U + 14 + v * (H - U)
            for u in np.linspace(.12, .88, 4):
                x = (q0 + (x0 - q0) * v) * (1 - u) + (q1 + (x1 - q1) * v) * u
                r = 3 + 26 * v
                d.ellipse([x - r * .7, y - r, x + r * .7, y + r * .5], fill=tuple(int(c * .86) for c in rgb(R[i % len(R)])))
    d.rectangle([0, U - 6, W, U + 14], fill=rgb("#4E9A3A"))
    for x, k in ((250, 1.0), (1270, .85), (980, .5)):              # uzak değirmenler
        d.polygon([(x - 40 * k, U), (x + 40 * k, U), (x + 24 * k, U - 130 * k), (x - 24 * k, U - 130 * k)], fill=rgb("#A5523A"))
        d.pieslice([x - 30 * k, U - 165 * k, x + 30 * k, U - 100 * k], 180, 360, fill=rgb("#3E4A66"))
        for i in range(4):
            b = math.pi / 4 + i * math.pi / 2
            d.line([(x, U - 138 * k), (x + 100 * k * math.cos(b), U - 138 * k + 100 * k * math.sin(b))], fill=(255, 255, 255), width=int(13 * k))
    for i in range(16):
        x = 40 + i * 98
        d.ellipse([x - 46, U - 46, x + 46, U + 26], fill=rgb("#3F8F3A" if i % 2 else "#57A845"))
    kaydet(im.filter(ImageFilter.GaussianBlur(1.0)), "hollanda_dekor")


def _lale(d, x, y, b, k="#D2232A", s="#1F6FA8", ys="#1E8A7A", nokta=True):
    """Çini üslubunda, sivri yapraklı lale; (x, y) sapın dibi."""
    f = lambda P: [(x + a * b, y - c * b) for a, c in P]
    d.line(f([(0, 0), (0, 1.0)]), fill=rgb(ys), width=max(3, int(.05 * b)))
    for q in (1, -1):
        d.polygon(f([(0, .05), (q * .20, .30), (q * .34, .85), (q * .14, .55), (0, .25)]), fill=rgb(ys))
        d.polygon(f([(0, 1.0), (q * .20, 1.12), (q * .24, 1.42), (q * .36, 1.85), (q * .12, 1.55), (0, 1.25)]), fill=rgb(k), outline=rgb(s), width=max(2, int(.02 * b)))
    d.polygon(f([(0, 1.0), (.15, 1.22), (.13, 1.52), (0, 2.0), (-.13, 1.52), (-.15, 1.22)]), fill=rgb(k), outline=rgb(s), width=max(2, int(.02 * b)))
    if nokta:
        d.ellipse([x - .04 * b, y - 1.42 * b, x + .04 * b, y - 1.28 * b], fill=(255, 255, 255))


def cini():
    N, K = 4, 380
    z = kagit(N * K, N * K, "#F7FAFA", 4, .25)
    im = Image.fromarray((np.clip(z, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for i in range(N):
        for j in range(N):
            x, y = i * K, j * K
            d.rectangle([x + 3, y + 3, x + K - 3, y + K - 3], outline=rgb("#B9CBD3"), width=5)
            cx, cy = x + K / 2, y + K / 2
            for q in range(4):                                    # köşe çeyrek madalyonları
                a, b = (x, y, x + K, y + K)[q % 2 * 2], (y, y + K)[q // 2]
                d.ellipse([a - 92, b - 92, a + 92, b + 92], fill=rgb("#1F6FB8"))
                d.ellipse([a - 70, b - 70, a + 70, b + 70], fill=rgb("#27B3A8"))
                d.ellipse([a - 40, b - 40, a + 40, b + 40], fill=rgb("#F7FAFA"))
            if (i + j) % 2 == 0:
                _lale(d, cx, cy + 128, 132)
                for s in (1, -1):
                    d.ellipse([cx + s * 88 - 26, cy + 14, cx + s * 88 + 26, cy + 66], fill=rgb("#1F6FB8"))
                    d.ellipse([cx + s * 88 - 11, cy + 29, cx + s * 88 + 11, cy + 51], fill=rgb("#F7FAFA"))
            else:
                for q in range(8):
                    a = math.pi * q / 4
                    d.ellipse([cx + 68 * math.cos(a) - 34, cy + 68 * math.sin(a) - 34, cx + 68 * math.cos(a) + 34, cy + 68 * math.sin(a) + 34], fill=rgb("#1F6FB8" if q % 2 else "#D2232A"))
                d.ellipse([cx - 42, cy - 42, cx + 42, cy + 42], fill=rgb("#FFC83A"))
    kaydet(im.filter(ImageFilter.GaussianBlur(.7)), "cini_duvar")
    b = 900                                                       # tek çini: lalenin portresi
    im = Image.fromarray((np.clip(kagit(b, b, "#F9FCFC", 5, .2), 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    d.rectangle([18, 18, b - 18, b - 18], outline=rgb("#1F6FB8"), width=34)
    d.rectangle([66, 66, b - 66, b - 66], outline=rgb("#27B3A8"), width=12)
    for x in (120, b - 120):
        for y in (120, b - 120):
            d.ellipse([x - 44, y - 44, x + 44, y + 44], fill=rgb("#D2232A"))
            d.ellipse([x - 18, y - 18, x + 18, y + 18], fill=rgb("#FFC83A"))
    _lale(d, b / 2, 740, 300, nokta=False)
    for s in (1, -1):                                             # gözler ve gülümseme
        d.ellipse([b / 2 + s * 34 - 20, 318, b / 2 + s * 34 + 20, 362], fill=(255, 255, 255))
        d.ellipse([b / 2 + s * 34 - 9, 332, b / 2 + s * 34 + 9, 354], fill=(20, 20, 30))
    d.arc([b / 2 - 34, 350, b / 2 + 34, 400], 20, 160, fill=(255, 255, 255), width=9)
    kaydet(im, "cini_lale")


def ferman():
    W, H = 1100, 1500
    z = kagit(W, H, "#F6E7C2", 8, .8)
    im = Image.fromarray((np.clip(z, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for i, (c, w) in enumerate((("#1F4F8E", 46), ("#E3A52E", 16), ("#B5202E", 10))):
        o = 26 + (0, 50, 70)[i]
        d.rectangle([o, o, W - o, H - o], outline=rgb(c), width=w)
    for i in range(17):
        for y in (49, H - 49):
            x = 70 + i * 60
            d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=rgb("#E3A52E"))
    for i in range(24):
        for x in (49, W - 49):
            y = 70 + i * 59
            d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=rgb("#E3A52E"))
    d.text((W / 2, 300), "1718 – 1730", font=tip("kitap", 150), fill=rgb("#4A2C12"), anchor="mm")
    d.line([(210, 830), (890, 830)], fill=rgb("#B5202E"), width=8)
    d.text((W / 2, 1010), "DEVRİ", font=tip("anton", 250), fill=rgb("#4A2C12"), anchor="mm")
    for s in (1, -1):
        _lale(d, W / 2 + s * 330, 1360, 92)
    _lale(d, W / 2, 1385, 108)
    kaydet(im, "ferman_lale")


def harita():
    H = harita_cizim.eski("harita_avrupa", (-6, 36), (32, 64), 1000, "", "", False)
    print("oranlar", {k: tuple(round(float(v), 3) for v in H.oran(*p)) for k, p in dict(istanbul=(28.97, 41.01), viyana=(16.37, 48.2), hollanda=(4.9, 52.2)).items()}, H.w, H.h)


def tulbent():
    """Beyaz tülbent: kenarı renkli oyalı, içi serpme laleli."""
    b = 1000
    im = Image.fromarray((np.clip(kagit(b, b, "#FFFDF6", 6, .15), 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for i in range(5):
        for j in range(5):
            _lale(d, 130 + i * 185 + (j % 2) * 92 - 46, 250 + j * 170, 46, k=("#E4202C", "#FF6FA5", "#FFB21E")[(i + 2 * j) % 3], s="#B5202E", ys="#3FA34A", nokta=False)
    for i in range(25):
        for x, y in ((20 + i * 40, 26), (20 + i * 40, b - 26), (26, 20 + i * 40), (b - 26, 20 + i * 40)):
            d.ellipse([x - 17, y - 17, x + 17, y + 17], fill=rgb(("#E4202C", "#FFB21E", "#2E9BE6", "#FF6FA5", "#3FB65A")[i % 5]))
    kaydet(im, "tulbent_oya")


HEPSI = {"tulbent": tulbent, "dekor": dekor, "cini": cini, "ferman": ferman, "harita": harita}
if __name__ == "__main__":
    for k in sys.argv[1:] or HEPSI:
        HEPSI[k]()
        print("çizildi:", k)
