"""'Venüs'te gün yıldan uzun' videosunun resimleri: gezegen yüzeyleri ve Venüs'ün puslu ufku."""
import sys

import numpy as np

from cizim import yaz
from gezegen_cizim import ciz, gur3, kar, renk


def ufuk():
    """Venüs göğü, 1600x1600: altta parlak sarı pus, yukarıda koyu turuncu bulut."""
    n = 1600
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n
    P = np.stack([x * 2.4, y * 8.5, 0 * x + .3], -1)
    a, b = gur3(P, 1.2, 6, 71), gur3(P * [1.5, 1.2, 1], 2.4, 5, 72)
    z = renk(np.clip(y + .10 * (a - .5), 0, 1), [(0, "#7A2F12"), (.35, "#C4601F"), (.68, "#F09A35"), (.88, "#FFC962"), (1, "#FFE6A0")])
    z = kar(z, "#5A1E0C", np.clip((b - .56) / .30, 0, .55) * (1 - y))
    yaz("venus_ufuk", kar(z, "#FFE09A", np.clip((a - .60) / .25, 0, .5) * y))


if __name__ == "__main__":
    ciz("venus", "dunya", "mars", "jupiter", "gunes", "yildizlar")
    if len(sys.argv) == 1 or "ufuk" in sys.argv:
        ufuk()
