"""Angora = Ankara videosunun düz resimleri: eski Anadolu haritası, kedi pasaportu (vesikalığı aynı 3D kediden çekilir)."""
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

import harita_cizim
from cizim import KLASOR, KOK, Baski, rgb

BU = os.path.dirname(os.path.abspath(__file__))


def pati(d, x, y, b, renk):
    d.ellipse([x - .62 * b, y - .10 * b, x + .62 * b, y + .86 * b], fill=renk)
    for a, c in ((-.78, -.22), (-.30, -.62), (.30, -.62), (.78, -.22)):
        d.ellipse([x + (a - .24) * b, y + (c - .30) * b, x + (a + .24) * b, y + (c + .30) * b], fill=renk)


def vesikalik():
    """Kedinin yüzünü bir kare çizdirip kırpar."""
    hedef = os.path.join(KLASOR, "kedi_vesikalik.png")
    if not os.path.exists(hedef):
        g = os.path.join(KLASOR, "portre")
        os.makedirs(g, exist_ok=True)
        subprocess.run([os.path.join(KOK, "cache", "bpy-venv", "bin", "python"), "ankara.py", "portre", g, "--sure", "1", "--kare", "0", "--gen", "540", "--ornek", "12"], cwd=BU, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        im = Image.open(os.path.join(g, "portre_0000.png")).convert("RGB")
        w, h = im.size
        im.crop((0, (h - int(w * 1.2)) // 2, w, (h + int(w * 1.2)) // 2)).save(hedef)
    return Image.open(hedef)


def pasaport():
    b = Baski(1200, 820, "#E9F1F4", 12, .35)
    for i in range(26):                                         # ince güvenlik deseni
        x = np.linspace(0, 1200, 200)
        b.cizgi(list(zip(x, 30 + i * 32 + 16 * np.sin(x / 70 + i * .55))), "#BFD8E2", 2)
    b.kutu((0, 0), (1200, 96), "#7A1F33")
    b.yazi("KEDİ PASAPORTU", "anton", 66, 600, 46, "#FFD98A", ara=6)
    b.kutu((52, 138), (470, 640), "#FFFFFF", r=16).kutu((52, 138), (470, 640), "#7A1F33", 5, 16)
    for i, (k, v) in enumerate((("ADI", "PAMUK"), ("MEMLEKETİ", "ANKARA"), ("GÖZLERİ", "MAVİ + KEHRİBAR"), ("CİNSİ", ""))):
        y = 168 + i * 122
        b.yazi(k, "ince", 34, 520, y, "#7A1F33", "lm")
        b.yazi(v, "anton", 58, 520, y + 52, "#22262F", "lm", encok=620)
    b.kutu((520, 560), (1140, 690), "#22262F", 3, 10)
    b.yazi("P<ANKARA<<PAMUK<<<<<<<<<<<<", "daktilo", 48, 600, 762, "#22262F", encok=1100)
    b.kaydet("pasaport_ic")
    p = os.path.join(KLASOR, "pasaport_ic.png")
    im = Image.open(p).convert("RGB")
    im.paste(vesikalik().resize((400, 480), Image.LANCZOS), (61, 149))
    im.save(p)
    b = Baski(700, 960, "#7A1F33", 7, .5)
    b.kutu((34, 34), (666, 926), "#E9B94C", 5, 18)
    b.yazi("KEDİ", "anton", 96, 350, 190, "#F2C65A", ara=10)
    b.yazi("PASAPORTU", "anton", 84, 350, 800, "#F2C65A", ara=6)
    b.kaydet("pasaport_kapak")
    p = os.path.join(KLASOR, "pasaport_kapak.png")
    im = Image.open(p).convert("RGB")
    pati(ImageDraw.Draw(im), 350, 470, 150, rgb("#F2C65A"))
    im.save(p)


def harita():
    harita_cizim.eski("harita_ankara", baslik=None)


HEPSI = {"harita": harita, "pasaport": pasaport}
if __name__ == "__main__":
    for k in sys.argv[1:] or HEPSI:
        HEPSI[k]()
        print("çizildi:", k)
