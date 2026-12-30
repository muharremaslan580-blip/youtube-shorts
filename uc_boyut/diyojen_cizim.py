"""Diyojen videosunun düz resimleri: gökyüzleri, Sinop tabelası, Sinop'un görüneceği harita, küpün kapı levhası ve vazodaki siyah figürler."""
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import harita_cizim
from cizim import KLASOR, KOK, Baski, rgb
from kutup_cizim import kaydet

BU = os.path.dirname(os.path.abspath(__file__))


def _gok(ad, renkler, bulut="#FFFFFF", n=9, w=1200, h=1500, tohum=4, yildiz=0, guc=235):
    """renkler: [(yukarıdan aşağı yer 0-1, renk)]"""
    z = np.linspace(0, 1, h)
    k = np.array([p for p, _ in renkler])
    C = np.stack([np.interp(z, k, [rgb(c)[i] for _, c in renkler]) for i in range(3)], -1)
    im = Image.fromarray(np.repeat(C[:, None], w, 1).astype(np.uint8)).convert("RGBA")
    r = np.random.default_rng(tohum)
    if yildiz:
        d = ImageDraw.Draw(im)
        for _ in range(yildiz):
            x, y, b = r.uniform(0, w), r.uniform(0, h * .62), r.uniform(.8, 3.0)
            d.ellipse([x - b, y - b, x + b, y + b], fill=(255, 246, 214, int(r.uniform(130, 255))))
    for i in range(n):
        x, y, b = r.uniform(0, w), h * r.uniform(.12, .52), r.uniform(60, 130)
        m = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(m)
        for j in range(8):
            q, s = x + (j - 3.5) * b * .46, b * (.32 + .34 * np.sin(np.pi * (j + .5) / 8)) * r.uniform(.8, 1.15)
            d.ellipse([q - s, y - s * 1.05, q + s, y + s * .8], fill=guc)
        d.rectangle([x - 2.2 * b, y + b * .16, x + 2.2 * b, y + b * .9], fill=0)
        im.paste(Image.new("RGBA", (w, h), rgb(bulut) + (255,)), (0, 0), m.filter(ImageFilter.GaussianBlur(5)))
    kaydet(im.convert("RGB"), ad)


def gok():
    _gok("hel_gok", [(0, "#2F97EE"), (.45, "#7FCBFA"), (.72, "#D7F0FF"), (1, "#FFF3D6")])


def aksam():
    _gok("hel_gece", [(0, "#141B4D"), (.40, "#3A2E7E"), (.62, "#8A4A92"), (.76, "#E58A6E"), (1, "#F6B26B")], bulut="#5B3F8C", n=5, yildiz=170, guc=110)


def tabela():
    b = Baski(1200, 600, "#1557B0", 4, .12)
    b.kutu((26, 26), (1174, 574), "#FFFFFF", 14, 44)
    b.yazi("SİNOP", "anton", 330, 600, 262, "#FFFFFF", ara=14, encok=1010)
    b.yazi("HOŞ GELDİNİZ", "ince", 92, 600, 494, "#FFE27A", ara=10, encok=900)
    b.kaydet("tabela_sinop")


def levha():
    b = Baski(900, 340, "#C98B4B", 6, .5)
    b.kutu((20, 20), (880, 320), "#6B3C18", 10, 30)
    b.yazi("DİYOJEN", "anton", 190, 450, 170, "#4A2510", ara=8, encok=760)
    b.kaydet("levha_diyojen")


def harita():
    harita_cizim.eski("harita_sinop", bo=(26, 45), en=(33, 45), w=1400, baslik=None, sus=False)


def friz():
    """Vazodaki resim: aynı 3D kişilerin siyah gölgeleri çekilir, kil rengi üstüne oturur."""
    hedef = os.path.join(KLASOR, "friz.png")
    if os.path.exists(hedef):
        return
    g = os.path.join(KLASOR, "friz_ham")
    os.makedirs(g, exist_ok=True)
    subprocess.run([os.path.join(KOK, "cache", "bpy-venv", "bin", "python"), "diyojen.py", "friz", g, "--sure", "1", "--kare", "0", "--gen", "1600", "--ornek", "8"], cwd=BU, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    im = Image.open(os.path.join(g, "friz_0000.png")).convert("L")
    w, h = im.size
    W, H = 1600, 1066
    b = w * H // W
    m = np.asarray(im.crop((0, (h - b) // 2, w, (h + b) // 2)).resize((W * 2, H * 2), Image.LANCZOS), np.float32) / 255
    z = np.where(m[..., None] < .22, rgb("#1D120E"), np.where(m[..., None] < .84, rgb("#9C4A1E"), rgb("#DE7F3A")))      # kişiler siyah, küp kızıl
    im = Image.fromarray(z.astype(np.uint8)).resize((W, H), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    for y0, s in ((0, 1), (H, -1)):                             # üstte ve altta menderes bezeği
        d.rectangle([0, min(y0, y0 + s * 92), 1600, max(y0, y0 + s * 92)], fill=rgb("#DE7F3A"))
        d.rectangle([0, min(y0 + s * 84, y0 + s * 96), 1600, max(y0 + s * 84, y0 + s * 96)], fill=rgb("#1D120E"))
        for x in range(0, 1600, 100):
            P = [(x + 6, 74), (x + 6, 14), (x + 82, 14), (x + 82, 58), (x + 36, 58), (x + 36, 36), (x + 58, 36)]
            d.line([(a, y0 + s * b) for a, b in P] , fill=rgb("#1D120E"), width=11, joint="curve")
            d.line([(x + 6, y0 + s * 74), (x + 106, y0 + s * 74)], fill=rgb("#1D120E"), width=11)
    kaydet(im, "friz")


HEPSI = {"gok": gok, "aksam": aksam, "tabela": tabela, "levha": levha, "harita": harita, "friz": friz}
if __name__ == "__main__":
    for k in sys.argv[1:] or HEPSI:
        HEPSI[k]()
        print("çizildi:", k)
