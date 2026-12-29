"""Göbeklitepe videosunun gökleri: gündüz, gün batımı, yıldızlı gece."""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

from cizim import KLASOR, gurultu
from kutup_cizim import _gecis, bulutlu


def _kaydet(z, ad):
    os.makedirs(KLASOR, exist_ok=True)
    Image.fromarray(np.clip(z, 0, 255).astype(np.uint8)).save(os.path.join(KLASOR, ad + ".png"))


def bozkir_gun(w=1100, h=1400):
    z = _gecis(h, ((0, "#1F78D1"), (.38, "#4BA3EA"), (.60, "#9AD2F7"), (.72, "#FBE9C6"), (1, "#FFF2D8"))) * np.ones((1, w, 1))
    _kaydet(bulutlu(z, (255, 255, 255), .92, 5, .10, .70), "bozkir_gun")


def bozkir_aksam(w=1100, h=1400):
    z = _gecis(h, ((0, "#2B2A6B"), (.30, "#7A3E8E"), (.50, "#E8655A"), (.62, "#FF9A45"), (.71, "#FFD27A"), (1, "#FFE2A8"))) * np.ones((1, w, 1))
    _kaydet(bulutlu(z, (255, 176, 140), .75, 9, .10, .68), "bozkir_aksam")


def bozkir_gece(w=1100, h=1400):
    r = np.random.default_rng(12)
    z = _gecis(h, ((0, "#070B24"), (.45, "#152457"), (.70, "#3B4F8E"), (1, "#5A6CA8"))) * np.ones((1, w, 1))
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    s = np.exp(-((y - .32 * h - .28 * (x - w / 2)) / 130) ** 2) * (.6 + .4 * np.clip(.45 * gurultu(w, h, 5, 1.5, 3) + .3, 0, 1.4))       # samanyolu
    z += s[..., None] * np.array([70, 74, 110])
    for i in range(420):
        cx, cy = r.uniform(6, w - 7), r.uniform(6, h * .72)
        s = r.choice([1.1, 1.5, 2.1, 3.0], p=[.45, .33, .17, .05])
        x0, y0 = int(cx) - 8, int(cy) - 8
        q = np.exp(-((x[max(0, y0):y0 + 17, max(0, x0):x0 + 17] - cx) ** 2 + (y[max(0, y0):y0 + 17, max(0, x0):x0 + 17] - cy) ** 2) / (2 * s * s))
        z[max(0, y0):y0 + 17, max(0, x0):x0 + 17] += q[..., None] * np.array(((255, 255, 255), (255, 236, 200), (205, 222, 255))[i % 3]) * r.uniform(.55, 1.2)
    im = Image.fromarray(np.clip(z, 0, 255).astype(np.uint8))
    im.save(os.path.join(KLASOR, "bozkir_gece.png"))


if __name__ == "__main__":
    for f in (bozkir_gun, bozkir_aksam, bozkir_gece):
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
            f()
            print("çizildi:", f.__name__)
