"""Okyanus videolarının düz resimleri: su altı fonu, derin fon, basınç göstergesi, metre şeridi, kesitteki kaya katmanları."""
import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from cizim import KLASOR, gurultu, rgb, tip, yaz


def _renk(*s):
    return np.array([rgb(k) for k in s], np.float32) / 255


def _gecisli(w, h, duraklar):
    """Yukarıdan aşağı renk geçişi: [(0-1, renk)]"""
    z = np.linspace(0, 1, h)
    d, c = [k for k, _ in duraklar], _renk(*[r for _, r in duraklar])
    return np.repeat(np.stack([np.interp(z, d, c[:, i]) for i in range(3)], -1)[:, None], w, 1).astype(np.float32)


def su_fon():
    """Yüzeyden süzülen ışıklarla aydınlık su altı."""
    w, h = 1000, 1600
    x = _gecisli(w, h, [(0, "#8CEBF2"), (.16, "#3FC4E0"), (.45, "#1583B8"), (.75, "#0B4C86"), (1, "#062A58")])
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    r = np.random.default_rng(4)
    for i in range(13):
        a = 60 + i * 74 + r.uniform(-20, 20)
        g, e = r.uniform(14, 46), r.uniform(-90, -10)
        d.polygon([(a - g * .4, -10), (a + g * .4, -10), (a + g * 2.1 + e * 3.2, h * r.uniform(.55, .95)), (a - g * 1.6 + e * 3.2, h * .9)], fill=int(r.uniform(45, 105)))
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(16)), np.float32) / 255
    k = m * np.linspace(1, 0, h)[:, None] ** 1.3
    x = x + k[..., None] * _renk("#CFF8FF")[0] * .75 + (.012 * gurultu(w, h, 5, 1.4, 8))[..., None]
    yaz("su_fon", x.clip(0, 1))


def derin_fon():
    w, h = 800, 1400
    x = _gecisli(w, h, [(0, "#0E3F78"), (.35, "#092A5A"), (.7, "#061A3E"), (1, "#040F27")])
    yaz("derin_fon", (x * (1 + .10 * gurultu(w, h, 3, 1.4, 5))[..., None]).clip(0, 1))


def manometre():
    n = 900
    im = Image.new("RGB", (n, n), rgb("#FBF7EA"))
    d = ImageDraw.Draw(im)
    c = n / 2
    ac = lambda q: math.radians(135 + 270 * q)                      # 0-1 → açı (soldan aşağıdan saat yönünde)
    for i in range(300):
        q = i / 299
        r_ = np.interp(q, [0, .45, .75, 1], [0, 1, 2, 2])
        a, b, e = (np.array(rgb(k)) for k in ("#35B56A", "#FFC533", "#E2231A"))
        ren = a + (b - a) * min(1, r_) if r_ <= 1 else b + (e - b) * (r_ - 1)
        d.arc([62, 62, n - 62, n - 62], math.degrees(ac(q)) - .8, math.degrees(ac(q)) + .8, fill=tuple(int(k) for k in ren), width=54)
    f, g = tip("anton", 62), tip("anton", 78)
    for i in range(51):
        a = ac(i / 50)
        u, k = (150, 9) if i % 10 == 0 else (136, 4)
        d.line([(c + (c - 122) * math.cos(a), c + (c - 122) * math.sin(a)), (c + (c - u - 14) * math.cos(a), c + (c - u - 14) * math.sin(a))], fill=rgb("#23262E"), width=k)
        if i % 10 == 0:
            m = f"{i * 20:,}".replace(",", ".")
            d.text((c + (c - 225) * math.cos(a), c + (c - 225) * math.sin(a)), m, font=f, fill=rgb("#23262E"), anchor="mm")
    d.text((c, n - 190), "BASINÇ", font=g, fill=rgb("#C2201A"), anchor="mm")
    m = Image.new("L", (n, n), 0)
    ImageDraw.Draw(m).ellipse([4, 4, n - 4, n - 4], fill=255)
    z = Image.new("RGB", (n, n), rgb("#C9962F"))
    z.paste(im, (0, 0), m)
    yaz("manometre", np.asarray(z, np.float32) / 255)


def serit():
    """Sarı metre şeridi: altta 0, üstte 8.849."""
    w, h = 260, 2600
    im = Image.new("RGB", (w, h), rgb("#FFCF2E"))
    d = ImageDraw.Draw(im)
    k = rgb("#1E2026")
    y = lambda m: h - 20 - m / 8849 * (h - 60)
    for i in range(0, 89):
        u = 82 if i % 10 == 0 else 62 if i % 5 == 0 else 40
        d.line([(0, y(i * 100)), (u, y(i * 100))], fill=k, width=9 if i % 10 == 0 else 5)
        if i % 10 == 0 and i:
            d.text((w - 14, y(i * 100)), f"{i // 10}.000", font=tip("anton", 62), fill=k, anchor="rm")
    d.rectangle([0, 0, w, 48], fill=rgb("#E2231A"))
    d.rectangle([0, 0, 8, h], fill=k)
    d.rectangle([w - 8, 0, w, h], fill=k)
    yaz("metre_serit", np.asarray(im, np.float32) / 255)


def katman():
    """Kesilmiş deniz tabanı: üst üste kaya katmanları."""
    w, h = 1600, 1000
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    g = gurultu(w, h, 3, 1.6, 11)
    s = y / h + .030 * g + .02 * np.sin(x / w * 9)
    C = _renk("#C9A878", "#A67C52", "#8A5F42", "#B08A62", "#6E4A3A", "#8D6A54", "#54382F", "#6B4C40", "#3E2A28")
    kes = np.array([.10, .20, .30, .43, .52, .66, .76, .88])
    i = np.searchsorted(kes, s)
    z = C[np.clip(i, 0, len(C) - 1)]
    u = np.min(np.abs(s[..., None] - kes), -1)
    z = z * (1 - .30 * np.clip(1 - u / .006, 0, 1))[..., None] * (1 + .10 * gurultu(w, h, 40, .9, 12))[..., None]
    im = Image.fromarray((z.clip(0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    r = np.random.default_rng(6)
    for _ in range(150):
        a, b, q = r.uniform(0, w), r.uniform(0, h), r.uniform(4, 15)
        ren = tuple(int(k * r.uniform(.72, 1.25)) for k in im.getpixel((int(a), int(b))))
        d.ellipse([a - q * 1.5, b - q, a + q * 1.5, b + q], fill=tuple(min(255, k) for k in ren))
    yaz("katman", np.asarray(im.filter(ImageFilter.GaussianBlur(.8)), np.float32) / 255)


HEPSI = dict(su_fon=su_fon, derin_fon=derin_fon, manometre=manometre, serit=serit, katman=katman)

if __name__ == "__main__":
    for ad in sys.argv[1:] or HEPSI:
        HEPSI[ad]()
        print("çizildi:", ad)
