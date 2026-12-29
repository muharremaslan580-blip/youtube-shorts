"""Gerçek kıyı çizgisinden (Natural Earth, kamu malı) harita çizimi. eski(): parşömen havası, dalgalı kıyı, dağ ve ırmak işaretleri."""
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from cizim import KOK, gurultu, kagit, rgb, tip, yaz

DAG = [(30.4, 37.1), (31.2, 37.0), (32.1, 36.9), (33.0, 36.9), (33.9, 37.1), (34.8, 37.5), (35.6, 37.9), (36.4, 38.2), (37.3, 38.1), (38.3, 38.2), (33.4, 41.2), (34.3, 41.4), (36.6, 40.6), (37.6, 40.6), (38.5, 40.7), (31.7, 40.6), (29.2, 39.9), (30.3, 39.0)]
IRMAK = {"kizilirmak": [(38.4, 39.9), (37.0, 39.75), (36.0, 39.2), (34.9, 38.7), (33.9, 38.75), (33.4, 39.3), (33.5, 39.9), (34.1, 40.4), (34.4, 41.0), (35.3, 41.2), (35.95, 41.7)],
         "sakarya": [(31.2, 39.0), (32.0, 39.45), (31.9, 40.0), (30.9, 40.15), (30.3, 40.45), (30.6, 41.1)], "seyhan": [(36.0, 38.6), (35.6, 37.8), (35.3, 37.1), (34.9, 36.75)]}


def kiyilar():
    """[(dolu mu, boylam-enlem noktaları)]"""
    from gezegen_cizim import _kara
    yol = os.path.join(KOK, "cache", "land-50m.json")
    if not os.path.exists(yol):
        _kara()
    d = json.load(open(yol))
    s, k = np.array(d["transform"]["scale"]), np.array(d["transform"]["translate"])
    A = [np.cumsum(np.array(a), 0) * s + k for a in d["arcs"]]
    for g in d["objects"]["land"].get("geometries", [d["objects"]["land"]]):
        for p in (g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]):
            for i, h in enumerate(p):
                yield i == 0, np.vstack([A[j] if j >= 0 else A[~j][::-1] for j in h])


class Harita:
    def __init__(self, bo, en, w):
        """bo: (batı, doğu) boylam; en: (güney, kuzey) enlem; w: piksel genişliği"""
        self.b, self.e, self.w = bo, en, w
        self.h = int(w * (en[1] - en[0]) / ((bo[1] - bo[0]) * math.cos(math.radians(sum(en) / 2))))

    def __call__(self, lon, lat):
        return (np.asarray(lon) - self.b[0]) / (self.b[1] - self.b[0]) * self.w, (self.e[1] - np.asarray(lat)) / (self.e[1] - self.e[0]) * self.h

    def oran(self, lon, lat):
        """Kâğıdın ortasına göre yer: (x: -.5..5, y: -.5..5 yukarı artı)"""
        x, y = self(lon, lat)
        return x / self.w - .5, .5 - y / self.h

    def kara(self, k=2):
        im = Image.new("L", (self.w * k, self.h * k), 0)
        c = ImageDraw.Draw(im)
        for dolu, P in kiyilar():
            x, y = self(P[:, 0], P[:, 1])
            if x.max() < -self.w or x.min() > 2 * self.w or y.max() < -self.h or y.min() > 2 * self.h:
                continue
            c.polygon(list(zip(x * k, y * k)), fill=255 if dolu else 0)
        return np.asarray(im.resize((self.w, self.h), Image.LANCZOS), np.float32) / 255


def eski(ad, bo=(27, 39), en=(33, 46), w=1000, baslik="ANADOLU", alt="HARİTASI", sus=True):
    H = Harita(bo, en, w)
    m = H.kara()
    z = kagit(H.w, H.h, "#EBD3A0", 5, .9)
    n = gurultu(H.w, H.h, 6, 1.5, 9)[..., None]
    ren = lambda s: np.array(rgb(s), np.float32) / 255
    M = m[..., None]
    z = z * (1 - M) * ren("#BFD6C4") / ren("#EBD3A0") * .98 + z * M * (1.02 + .04 * n)
    im = Image.fromarray((m * 255).astype(np.uint8))
    for i, r in enumerate((6, 13, 21, 30)):                          # kıyıya paralel dalga çizgileri
        q = np.asarray(im.filter(ImageFilter.GaussianBlur(r)), np.float32) / 255
        c = np.exp(-((q - .13) / (.020 * (1 + .25 * i))) ** 2) * (1 - m) * (.70 - .14 * i)
        z = z * (1 - c[..., None]) + ren("#5E8791") * c[..., None]
    q = np.asarray(im.filter(ImageFilter.GaussianBlur(9)), np.float32) / 255
    g = np.clip(1 - q, 0, .5) * m * .9
    z = z * (1 - g[..., None]) + ren("#B07A34") * g[..., None]
    k = np.clip(1 - np.abs(m - .5) * 2, 0, 1) ** .6
    z = z * (1 - k[..., None]) + ren("#4A2C12") * k[..., None]
    t = Image.fromarray((np.clip(z, 0, 1) * 255).astype(np.uint8)).resize((H.w * 2, H.h * 2), Image.LANCZOS)
    d, mur = ImageDraw.Draw(t), rgb("#4A2C12")
    F = lambda P: [tuple(2 * v for v in H(*p)) for p in P]
    for P in IRMAK.values():
        P = np.array(P)
        s = np.linspace(0, len(P) - 1, 90)
        q = np.stack([np.interp(s, np.arange(len(P)), P[:, i]) + .05 * np.sin(s * (5 + 2 * i) + i) for i in (0, 1)], -1)
        d.line(F(q), fill=rgb("#4F8C99"), width=9, joint="curve")
    x, y = (2 * v for v in H(33.38, 38.75))
    d.ellipse([x - 24, y - 46, x + 24, y + 46], fill=rgb("#CFE3D4"), outline=rgb("#4F8C99"), width=5)
    for a, b in DAG:
        x, y = (2 * v for v in H(a, b))
        for j, (o, u) in enumerate(((-34, 34), (12, 48))):
            d.polygon([(x + o - u * .8, y + 24), (x + o, y - u), (x + o + u * .8, y + 24)], fill=rgb("#D9B06A"), outline=mur, width=5)
            d.polygon([(x + o, y - u), (x + o + u * .8, y + 24), (x + o + u * .16, y + 24)], fill=rgb("#A9773A"))
    if sus:
        cx, cy, R = (2 * v for v in (H.w * .20, H.h * .845, 74))       # rüzgâr gülü
        for i in range(16):
            a, r = math.pi * i / 8, R * (1.35 if i % 4 == 0 else .95 if i % 2 == 0 else .55)
            for s in (1, -1):
                b = a + s * math.pi / 14
                d.polygon([(cx, cy), (cx + r * math.sin(a), cy - r * math.cos(a)), (cx + .30 * R * math.sin(b), cy - .30 * R * math.cos(b))], fill=mur if s > 0 else rgb("#D8503A" if i % 4 == 0 else "#F1DFB6"), outline=mur)
        d.ellipse([cx - .62 * R, cy - .62 * R, cx + .62 * R, cy + .62 * R], outline=mur, width=4)
        gx, gy = (2 * v for v in (H.w * .76, H.h * .235))             # yelkenli
        d.polygon([(gx - 74, gy + 26), (gx + 74, gy + 26), (gx + 48, gy + 62), (gx - 52, gy + 62)], fill=rgb("#8A4B22"), outline=mur)
        for o, h, b in ((-34, 78, 26), (10, 100, 32)):
            d.line([(gx + o, gy + 26), (gx + o, gy - h)], fill=mur, width=6)
            d.pieslice([gx + o - b, gy - h, gx + o + b * 1.7, gy + 10], -90, 90, fill=rgb("#FBF1D8"), outline=mur, width=4)
    if baslik:
        d.text((H.w, H.h * .125), baslik, font=tip("kitap", 150), fill=mur, anchor="mm")
    if baslik and alt:
        d.text((H.w, H.h * .195), alt, font=tip("kitap", 62), fill=rgb("#8A4B22"), anchor="mm")
    for i, (a, k) in enumerate(((22, 10), (46, 4))):
        d.rectangle([a, a, H.w * 2 - a, H.h * 2 - a], outline=mur, width=k)
    yaz(ad, np.asarray(t.resize((H.w, H.h), Image.LANCZOS), np.float32) / 255)
    return H


if __name__ == "__main__":
    H = eski("harita_anadolu")
    print("çizildi: harita_anadolu", H.w, H.h)
