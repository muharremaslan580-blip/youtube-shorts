"""Bal videosunun düz resimleri: kavanoz etiketi, Mısır mezarı duvarı, mutfak duvarı, asitlik ölçeği."""
import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from cizim import Baski, gurultu, kagit, rgb
from kutup_cizim import kaydet


def _altigen(d, x, y, r, **kw):
    d.polygon([(x + r * math.cos(math.pi * k / 3), y + r * math.sin(math.pi * k / 3)) for k in range(6)], **kw)


def etiket():
    b = Baski(1200, 580, "#FFF6DC", 3, .15)
    b.kutu((24, 24), (1176, 556), "#D98A12", 12, 40)
    b.yazi("BAL", "anton", 360, 640, 300, "#B4610A", ara=26)
    b.kaydet("etiket_bal")
    from cizim import KLASOR
    p = KLASOR + "/etiket_bal.png"
    im = Image.open(p).convert("RGB")
    d = ImageDraw.Draw(im)
    for x, y in ((150, 180), (150, 290), (150, 400), (246, 235), (246, 345), (1040, 235), (1040, 345), (1100, 290)):
        _altigen(d, x, y, 58, fill=rgb("#FFC02A"), outline=rgb("#D98A12"), width=7)
    im.save(p)


def _simge(d, tur, x, y, b, c):
    """b boyunda, (x, y) ortalı basit hiyeroglif."""
    w = max(3, int(b * .10))
    if tur == 0:                                                 # göz
        d.arc([x - .5 * b, y - .36 * b, x + .5 * b, y + .36 * b], 180, 360, fill=c, width=w)
        d.arc([x - .5 * b, y - .30 * b, x + .5 * b, y + .24 * b], 0, 180, fill=c, width=w)
        d.ellipse([x - .15 * b, y - .20 * b, x + .15 * b, y + .10 * b], fill=c)
        d.line([(x + .02 * b, y + .22 * b), (x - .06 * b, y + .46 * b)], fill=c, width=w)
        d.arc([x + .02 * b, y + .14 * b, x + .42 * b, y + .48 * b], 0, 160, fill=c, width=w)
    elif tur == 1:                                               # ankh
        d.ellipse([x - .18 * b, y - .48 * b, x + .18 * b, y - .06 * b], outline=c, width=w)
        d.line([(x, y - .06 * b), (x, y + .48 * b)], fill=c, width=w)
        d.line([(x - .28 * b, y + .06 * b), (x + .28 * b, y + .06 * b)], fill=c, width=w)
    elif tur == 2:                                               # su dalgası
        for k in (-.24, 0, .24):
            d.line([(x + (i / 8 - .5) * b, y + k * b + (.07 * b if i % 2 else -.07 * b)) for i in range(9)], fill=c, width=w, joint="curve")
    elif tur == 3:                                               # kuş
        d.ellipse([x - .30 * b, y - .16 * b, x + .24 * b, y + .22 * b], fill=c)
        d.ellipse([x + .06 * b, y - .46 * b, x + .34 * b, y - .16 * b], fill=c)
        d.polygon([(x + .32 * b, y - .36 * b), (x + .50 * b, y - .28 * b), (x + .32 * b, y - .24 * b)], fill=c)
        d.polygon([(x - .24 * b, y), (x - .54 * b, y + .26 * b), (x - .10 * b, y + .20 * b)], fill=c)
        for k in (-.04, .10):
            d.line([(x + k * b, y + .2 * b), (x + k * b, y + .48 * b), (x + (k + .12) * b, y + .48 * b)], fill=c, width=max(2, w // 2))
    elif tur == 4:                                               # güneş
        d.ellipse([x - .30 * b, y - .30 * b, x + .30 * b, y + .30 * b], outline=c, width=w)
        d.ellipse([x - .08 * b, y - .08 * b, x + .08 * b, y + .08 * b], fill=c)
    elif tur == 5:                                               # arı
        d.ellipse([x - .36 * b, y - .10 * b, x + .12 * b, y + .18 * b], outline=c, width=w)
        for k in (-.22, -.08):
            d.line([(x + k * b, y - .08 * b), (x + k * b, y + .16 * b)], fill=c, width=w)
        d.ellipse([x + .10 * b, y - .10 * b, x + .34 * b, y + .14 * b], fill=c)
        d.polygon([(x - .04 * b, y - .08 * b), (x - .34 * b, y - .46 * b), (x + .06 * b, y - .40 * b)], outline=c, width=max(2, w // 2))
        d.line([(x + .28 * b, y - .08 * b), (x + .44 * b, y - .30 * b)], fill=c, width=max(2, w // 2))
    elif tur == 6:                                               # kamış
        d.polygon([(x - .10 * b, y - .48 * b), (x + .16 * b, y - .30 * b), (x + .10 * b, y + .20 * b), (x - .10 * b, y + .20 * b)], fill=c)
        d.line([(x, y + .2 * b), (x, y + .48 * b)], fill=c, width=w)
    else:                                                        # küp
        d.polygon([(x - .16 * b, y - .40 * b), (x + .16 * b, y - .40 * b), (x + .30 * b, y - .10 * b), (x + .14 * b, y + .42 * b), (x - .14 * b, y + .42 * b), (x - .30 * b, y - .10 * b)], fill=c)


def duvar():
    W, H = 1500, 1500
    z = kagit(W, H, "#E2BC7A", 6, 1.2) * (1 + .05 * gurultu(W, H, 40, 1.2, 4))[..., None]
    im = Image.fromarray((np.clip(z, 0, 1) * 255).astype(np.uint8))
    d, r = ImageDraw.Draw(im), np.random.default_rng(5)
    R = [rgb(c) for c in ("#8C4A1E", "#1F5E9C", "#B5361F", "#2E7F6E", "#8C4A1E")]
    n = 10
    for i in range(n + 1):
        d.line([(i * W / n, 210), (i * W / n, H)], fill=rgb("#A8743A"), width=6)
    for i in range(n):
        for j in range(9):
            _simge(d, int(r.integers(0, 8)), (i + .5) * W / n, 290 + j * 140, 104, R[int(r.integers(0, 5))])
    for y0, c in ((0, "#1F5E9C"), (70, "#E3A52E"), (120, "#B5361F")):          # üst bezek
        d.rectangle([0, y0, W, y0 + 58], fill=rgb(c))
    for i in range(30):
        d.polygon([(i * 50, 58), (i * 50 + 25, 8), (i * 50 + 50, 58)], fill=rgb("#F0D9A0"))
        d.ellipse([i * 50 + 11, 132, i * 50 + 39, 166], fill=rgb("#F0D9A0"))
    kaydet(im.filter(ImageFilter.GaussianBlur(.8)), "misir_duvar")


def olcek():
    """Turnusol renk ölçeği: soldan (asidik) sağa (bazik)."""
    b = Baski(1400, 420, "#FFFFFF", 3, .05)
    R = ("#E8262E", "#F2552A", "#F78A24", "#FBBE2A", "#F4E23A", "#A9D13C", "#4FB24A", "#2E9C8A", "#2F7FC4", "#4A55B4", "#6B3FA0")
    for i, c in enumerate(R):
        b.kutu((40 + i * 120, 40), (40 + i * 120 + 116, 270), c, r=14)
    b.yazi("ASİDİK", "anton", 88, 210, 344, "#D8262E")
    b.yazi("BAZİK", "anton", 88, 1210, 344, "#4A3FA0")
    b.kaydet("asit_olcegi")


HEPSI = {"etiket": etiket, "duvar": duvar, "olcek": olcek}
if __name__ == "__main__":
    for k in sys.argv[1:] or HEPSI:
        HEPSI[k]()
        print("çizildi:", k)
