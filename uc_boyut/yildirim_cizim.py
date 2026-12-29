"""Yıldırım videosunun gökleri: fırtınalı gece ve ufku kızaran fırtına."""
import os
import sys

import numpy as np
from PIL import Image

from cizim import KLASOR
from kutup_cizim import _gecis, bulutlu


def _kaydet(z, ad):
    os.makedirs(KLASOR, exist_ok=True)
    Image.fromarray(np.clip(z, 0, 255).astype(np.uint8)).save(os.path.join(KLASOR, ad + ".png"))


def firtina_gece(w=1100, h=1400):
    z = _gecis(h, ((0, "#080B26"), (.40, "#1B2360"), (.62, "#3A3F8C"), (.74, "#5B57A6"), (1, "#7A6FB4"))) * np.ones((1, w, 1))
    z = bulutlu(z, (92, 100, 168), .75, 3, -.1, .72, .05)
    _kaydet(bulutlu(z, (20, 24, 66), .80, 8, -.1, .60, .25), "firtina_gece")


def firtina_aksam(w=1100, h=1400):
    z = _gecis(h, ((0, "#121845"), (.40, "#37398A"), (.58, "#7D559F"), (.68, "#F0826A"), (.735, "#FFC98A"), (1, "#FFE0B0"))) * np.ones((1, w, 1))
    z = bulutlu(z, (120, 104, 176), .70, 6, -.1, .66, .1)
    _kaydet(bulutlu(z, (34, 34, 88), .82, 11, -.1, .56, .15), "firtina_aksam")


if __name__ == "__main__":
    for f in (firtina_gece, firtina_aksam):
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
            f()
            print("çizildi:", f.__name__)
