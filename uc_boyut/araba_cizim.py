"""'Bir araba nasıl yapılır' videosunun düz resimleri: fabrika duvarı ve zemini, uyarı şeridi, 1913 salonu, düğün fonu."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from cizim import rgb
from kutup_cizim import kaydet


def _gecis(w, h, a, b, us=1.0):
    t = np.linspace(0, 1, h)[:, None, None] ** us
    A, B = np.array(rgb(a), float), np.array(rgb(b), float)
    return Image.fromarray(np.broadcast_to(A * (1 - t) + B * t, (h, w, 3)).astype(np.uint8))


def _disli(d, x, y, r, n, renk, ic):
    P = []
    for i in range(n * 4):
        a = 2 * math.pi * i / (n * 4)
        k = r * (1.16 if i % 4 in (1, 2) else .96)
        P.append((x + k * math.cos(a), y + k * math.sin(a)))
    d.polygon(P, fill=renk)
    d.ellipse([x - r * .42, y - r * .42, x + r * .42, y + r * .42], fill=ic)


def duvar():
    W, H = 2250, 1600
    im = _gecis(W, H, "#1E8C9E", "#35B3BE")
    d = ImageDraw.Draw(im)
    for x in range(0, W, 90):                                      # oluklu sac duvar
        d.rectangle([x, 0, x + 44, H], fill=rgb("#2BA0AE") if x % 180 else rgb("#2797A6"))
    for i in range(5):                                             # pencereler
        x0 = 60 + i * 440
        d.rounded_rectangle([x0 - 16, 330, x0 + 386, 900], 14, fill=rgb("#125B6B"))
        g = _gecis(370, 538, "#9FE4FF", "#F6FDFF")
        im.paste(g, (x0, 346))
        d = ImageDraw.Draw(im)
        for k in range(1, 4):
            d.rectangle([x0 + k * 92 - 5, 346, x0 + k * 92 + 5, 884], fill=rgb("#125B6B"))
        for k in range(1, 5):
            d.rectangle([x0, 346 + k * 108 - 5, x0 + 370, 346 + k * 108 + 5], fill=rgb("#125B6B"))
        d.polygon([(x0 + 30, 884), (x0 + 200, 346), (x0 + 250, 346), (x0 + 80, 884)], fill=rgb("#FFFFFF"))
    for y in (70, 236):                                            # çatı makası
        d.rectangle([0, y, W, y + 26], fill=rgb("#0F4F5F"))
    for x in range(-90, W, 180):
        d.line([(x, 250), (x + 90, 82), (x + 180, 250)], fill=rgb("#0F4F5F"), width=18, joint="curve")
    for x in (0, 460, 900, 1340, 1780, 2220):                      # kolonlar
        d.rectangle([x - 26, 0, x + 26, H], fill=rgb("#0F4F5F"))
        for y in range(300, H, 120):
            d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=rgb("#2BA0AE"))
    for y, r, k in ((962, "#FFB52E", 34), (1040, "#E8503A", 24)):  # borular
        d.rectangle([0, y - k // 2, W, y + k // 2], fill=rgb(r))
        d.rectangle([0, y - k // 2 + 4, W, y - k // 2 + 10], fill=rgb("#FFE3A6" if k > 30 else "#FF9C86"))
        for x in range(140, W, 330):
            d.rectangle([x, y - k // 2 - 7, x + 26, y + k // 2 + 7], fill=rgb("#C77A12" if k > 30 else "#A5301E"))
    for x, y, r, n, c in ((300, 1210, 110, 10, "#167C8C"), (470, 1290, 74, 8, "#1B8797"), (1660, 1200, 120, 11, "#167C8C"), (1840, 1300, 80, 8, "#1B8797"), (1060, 1230, 90, 9, "#1B8797")):
        _disli(d, x, y, r, n, rgb(c), rgb("#35B3BE"))
    d.rectangle([0, 1420, W, H], fill=rgb("#174A5A"))
    for i in range(6):                                             # sarkan lambalar
        x = 240 + i * 400
        d.line([(x, 262), (x, 330)], fill=rgb("#0F4F5F"), width=8)
        d.pieslice([x - 62, 318, x + 62, 420], 180, 360, fill=rgb("#FFC22E"))
        d.ellipse([x - 26, 356, x + 26, 392], fill=rgb("#FFFBE8"))
    kaydet(im.filter(ImageFilter.GaussianBlur(3.2)), "fab_duvar")


def zemin():
    r = np.random.default_rng(4)
    im = Image.new("RGB", (1024, 1024), rgb("#BFD0DE"))
    d = ImageDraw.Draw(im)
    for i in range(4):
        for j in range(4):
            k = int(r.integers(-6, 7))
            a = np.clip(np.array(rgb("#BFD0DE")) + k, 0, 255)
            d.rectangle([i * 256 + 3, j * 256 + 3, i * 256 + 252, j * 256 + 252], fill=tuple(int(q) for q in a))
    kaydet(im, "fab_zemin")


def serit(ad="fab_serit", a="#FFC62B", b="#23262E", w=768, h=192):
    im = Image.new("RGB", (w, h), rgb(a))
    d = ImageDraw.Draw(im)
    for i in range(-2, 9):
        x = i * 128
        d.polygon([(x, h), (x + 64, h), (x + 64 + h, 0), (x + h, 0)], fill=rgb(b))
    kaydet(im, ad)


def salon_1913():
    W, H = 2250, 1600
    r = np.random.default_rng(2)
    im = Image.new("RGB", (W, H), rgb("#8A4B2C"))
    d = ImageDraw.Draw(im)
    for j in range(0, H, 34):                                      # tuğla
        for i in range(-1, W // 80 + 1):
            x = i * 80 + (40 if (j // 34) % 2 else 0)
            k = float(r.uniform(.86, 1.10))
            d.rectangle([x + 2, j + 2, x + 77, j + 31], fill=tuple(int(min(255, q * k)) for q in rgb("#A85F38")))
    for i in range(5):                                             # kemerli pencereler
        x0 = 60 + i * 440
        d.pieslice([x0 - 18, 250, x0 + 338, 606], 180, 360, fill=rgb("#4A2614"))
        d.rectangle([x0 - 18, 428, x0 + 338, 960], fill=rgb("#4A2614"))
        g = _gecis(320, 690, "#FFF1C4", "#FFD285")
        m = Image.new("L", (320, 690), 0)
        dm = ImageDraw.Draw(m)
        dm.pieslice([0, 0, 320, 320], 180, 360, fill=255)
        dm.rectangle([0, 160, 320, 690], fill=255)
        im.paste(g, (x0, 266), m)
        d = ImageDraw.Draw(im)
        for k in range(1, 4):
            d.rectangle([x0 + k * 80 - 4, 280, x0 + k * 80 + 4, 956], fill=rgb("#4A2614"))
        for k in range(6):
            d.rectangle([x0, 424 + k * 104 - 4, x0 + 320, 424 + k * 104 + 4], fill=rgb("#4A2614"))
    for y in (60, 200):
        d.rectangle([0, y, W, y + 34], fill=rgb("#3A1E10"))
    for x in range(-100, W, 220):
        d.line([(x, 215), (x + 110, 80), (x + 220, 215)], fill=rgb("#3A1E10"), width=22, joint="curve")
    d.rectangle([0, 128, W, 142], fill=rgb("#D7A24A"))              # tavan mili ve kasnaklar
    for i, x in enumerate(range(180, W, 430)):
        R = 64 if i % 2 else 48
        d.line([(x - R, 135), (x - 40, 1130)], fill=rgb("#4A2A18"), width=10)
        d.line([(x + R, 135), (x + 60, 1130)], fill=rgb("#4A2A18"), width=10)
        d.ellipse([x - R, 135 - R, x + R, 135 + R], fill=rgb("#D7A24A"))
        d.ellipse([x - R * .62, 135 - R * .62, x + R * .62, 135 + R * .62], fill=rgb("#7A4A20"))
    d.rectangle([0, 1130, W, H], fill=rgb("#5B3018"))
    for x in range(0, W, 150):
        d.rectangle([x, 1130, x + 8, H], fill=rgb("#48240F"))
    kaydet(im.filter(ImageFilter.GaussianBlur(3.4)), "fab_1913")
    im = Image.new("RGB", (1024, 1024), rgb("#A8754A"))
    d = ImageDraw.Draw(im)
    for i in range(8):
        k = float(r.uniform(.90, 1.08))
        d.rectangle([i * 128 + 3, 0, i * 128 + 125, 1024], fill=tuple(int(min(255, q * k)) for q in rgb("#B07D50")))
        y = int(r.integers(100, 900))
        d.rectangle([i * 128, y, i * 128 + 128, y + 5], fill=rgb("#7A5230"))
    kaydet(im, "fab_1913_zemin")


def _kalp(d, x, y, b, renk):
    t = np.linspace(0, 2 * np.pi, 80)
    d.polygon([(x + b * .0625 * q, y - b * .0625 * w) for q, w in zip(16 * np.sin(t) ** 3, 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))], fill=renk)


def dugun():
    W, H = 1300, 2080
    r = np.random.default_rng(8)
    im = _gecis(W, H, "#FF7FB0", "#FFD0DC").convert("RGBA")
    for _ in range(3):
        k = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(k)
        for _ in range(26):
            x, y, b = r.uniform(0, W), r.uniform(0, H), r.uniform(24, 100)
            if r.random() < .5:
                _kalp(d, x, y, b, (255, 255, 255, int(r.uniform(40, 90))))
            else:
                d.ellipse([x - b * .6, y - b * .6, x + b * .6, y + b * .6], fill=(255, 240, 200, int(r.uniform(30, 80))))
        im = Image.alpha_composite(im, k.filter(ImageFilter.GaussianBlur(float(r.uniform(2, 7)))))
    kaydet(im.convert("RGB"), "dugun_fon")


if __name__ == "__main__":
    duvar()
    zemin()
    serit()
    salon_1913()
    dugun()
