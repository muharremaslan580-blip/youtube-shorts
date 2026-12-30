"""Derinkuyu videosunun düz resimleri: Kapadokya göğü ve 1963 takvimi."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from cizim import Baski, bas, rgb
from kutup_cizim import kaydet


def gok():
    W, H = 1400, 1750
    t = np.linspace(0, 1, H)[:, None, None]
    d = [(0, "#3E8FD8"), (.35, "#8CC9F2"), (.62, "#FFE3B8"), (.80, "#FFC68A"), (1, "#F7A86C")]
    C = np.stack([np.interp(t[:, 0, 0], [k for k, _ in d], [rgb(c)[i] for _, c in d]) for i in range(3)], -1)
    im = Image.fromarray(np.broadcast_to(C[:, None, :], (H, W, 3)).astype(np.uint8)).convert("RGBA")
    r = np.random.default_rng(6)
    for y0, n, a in ((330, 5, 210), (620, 6, 180), (850, 5, 150)):       # bulutlar
        k = Image.new("RGBA", (W, H), (255, 255, 255, 0))
        q = ImageDraw.Draw(k)
        for _ in range(n):
            x, y = r.uniform(0, W), y0 + r.uniform(-70, 70)
            for _ in range(9):
                bx, by, b = x + r.uniform(-120, 120), y + r.uniform(-16, 16), r.uniform(26, 60)
                q.ellipse([bx - b * 1.5, by - b * .55, bx + b * 1.5, by + b * .55], fill=(255, 250, 240, a))
        im = Image.alpha_composite(im, k.filter(ImageFilter.GaussianBlur(11)))
    q = ImageDraw.Draw(im)
    for j, (y0, c, h, n) in enumerate(((1330, "#E7B78C", 170, 13), (1430, "#D79E70", 210, 11), (1540, "#C98B5C", 190, 9))):   # uzak vadiler
        P = [(0, H)]
        for x in range(0, W + 1, 8):
            v = 40 * math.sin(x / 190 + j * 2) + 22 * math.sin(x / 71 + j)
            for i in range(n):
                cx = (i + .5) * W / n + 40 * math.sin(i * 7 + j)
                v += h * math.exp(-abs((x - cx) / (24 + 10 * ((i + j) % 3))) ** 1.5) * (.55 + .45 * math.sin(i * 5 + j) ** 2)
            P.append((x, y0 - v))
        q.polygon(P + [(W, H)], fill=rgb(c))
    kaydet(im.convert("RGB").filter(ImageFilter.GaussianBlur(2.6)), "kapadokya_gok")


def takvim():
    b = Baski(560, 700, "#FFFDF6", 5, .3)
    b.kutu((0, 0), (560, 190), "#C8232C")
    b.yazi("YIL", "anton", 110, 280, 98, "#FFFFFF", ara=10)
    b.yazi("1963", "anton", 250, 280, 430, "#1E2129", encok=500)
    b.yazi("DERİNKUYU", "ince", 54, 280, 632, "#C8232C", encok=480)
    b.kaydet("takvim_1963")


def yaprak():
    """1963'ten önce uçup giden yıllar."""
    b = Baski(560, 700, "#FFFDF6", 7, .3)
    b.kutu((0, 0), (560, 190), "#C8232C")
    b.yazi("YIL", "anton", 110, 280, 98, "#FFFFFF", ara=10)
    b.yazi("1962", "anton", 250, 280, 430, "#1E2129", encok=500)
    b.kaydet("takvim_yaprak")


def tabela():
    """Kahverengi turistik yol tabelası düzeni: aşağıyı gösteren ok."""
    b = Baski(1100, 560, "#6B3F1E", 3, .15)
    b.kutu((22, 22), (1078, 538), "#FFFFFF", 9, 26)
    b.yazi("YERALTI", "anton", 190, 400, 160, "#FFFFFF", encok=620)
    b.yazi("ŞEHRİ", "anton", 190, 400, 400, "#FFFFFF", encok=620)
    b.z = bas(b.z, b._maske(lambda d: d.polygon([(1720, 180), (1920, 180), (1920, 600), (2072, 600), (1820, 940), (1568, 600), (1720, 600)], fill=255)), "#FFC93C")
    b.kaydet("tabela_derinkuyu")


if __name__ == "__main__":
    gok()
    takvim()
    yaprak()
    tabela()
