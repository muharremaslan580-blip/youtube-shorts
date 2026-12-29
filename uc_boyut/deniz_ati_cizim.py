"""Denizatı videosunun düz resimleri: ışık huzmeli resif fonu, hafta takvimi yaprakları."""
import sys

import numpy as np
from PIL import Image

from cizim import Baski, gurultu, rgb
from kutup_cizim import kaydet


def _gecis(h, w, durak):
    z = np.linspace(0, 1, h)
    return np.repeat(np.stack([np.interp(z, [d for d, _ in durak], [rgb(c)[i] / 255 for _, c in durak]) for i in range(3)], -1)[:, None], w, 1)


def resif_fon(ad="resif_fon", w=1000, h=1600, ust="#C8FBF2", orta="#38C6DA", alt="#0E5FA8", tohum=3):
    z = _gecis(h, w, ((0, ust), (.30, orta), (.72, "#1C86C4"), (1, alt)))
    y, x = np.mgrid[0:h, 0:w]
    a = np.arctan2(x - w * .42, y + h * .22)                       # yukarıdan inen ışık huzmeleri
    r = np.random.default_rng(tohum)
    isik = sum(np.exp(-((a - r.uniform(-.55, .55)) / r.uniform(.010, .035)) ** 2) * r.uniform(.3, 1) for _ in range(22))
    z += (isik * np.clip(1 - y / (h * .85), 0, 1) ** 1.2 * .13)[..., None]
    for k, (taban, renk, guc) in enumerate(((.70, "#2C9CCB", .55), (.80, "#1A7DB8", .7))):    # uzaktaki kayalar
        g = gurultu(w, 8, 4 + 3 * k, 1.4, tohum + k)[0]
        s = h * (taban - .06 * g + .03 * np.sin(np.arange(w) / 60 + k))
        m = np.clip((y - s) / 14, 0, 1)[..., None] * guc
        z = z * (1 - m) + np.array(rgb(renk)) / 255 * m
    kaydet(Image.fromarray((np.clip(z, 0, 1) * 255 + .5).astype(np.uint8)), ad)


def takvim():
    for i, c in ((1, "#2F6BE0"), (2, "#F0782A"), (3, "#D8283C")):
        b = Baski(700, 760, "#FFFDF4", 5 + i, .3)
        b.kutu((0, 0), (700, 190), c)
        for x in (150, 550):
            b.kutu((x - 22, 40), (x + 22, 84), "#FFFFFF", r=22)
        b.yazi(f"{i}.", "anton", 330, 350, 385, c)
        b.yazi("HAFTA", "anton", 150, 350, 640, "#22262F", ara=6)
        b.kaydet(f"hafta_{i}")


HEPSI = {"resif_fon": resif_fon, "takvim": takvim}
if __name__ == "__main__":
    for k in sys.argv[1:] or HEPSI:
        HEPSI[k]()
        print("çizildi:", k)
