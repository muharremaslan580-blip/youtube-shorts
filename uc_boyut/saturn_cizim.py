"""Satürn videosunun düz resimleri: gezegen yüzeyleri ve küçük bilyeler için sade Dünya."""
import numpy as np
from PIL import Image, ImageFilter

from cizim import rgb
from gezegen_cizim import _kara, ciz
from kutup_cizim import kaydet


def mini_dunya():
    k = _kara().resize((512, 256), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.6))
    m = np.clip((np.asarray(k, np.float32) / 255 - .30) / .25, 0, 1)[..., None]
    y = np.abs(np.linspace(90, -90, 256))[:, None, None]
    deniz, kara, buz = (np.array(rgb(c), np.float32) for c in ("#2C86E8", "#5CC24A", "#FFFFFF"))
    z = deniz * (1 - m) + kara * m
    b = np.clip((y - 74) / 6, 0, 1)
    kaydet(Image.fromarray((z * (1 - b) + buz * b).clip(0, 255).astype(np.uint8)), "g_minidunya")


if __name__ == "__main__":
    ciz("saturn", "dunya", "ay", "saturn_halka", "yildizlar")
    mini_dunya()
