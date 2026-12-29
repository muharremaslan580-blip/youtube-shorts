"""Gezegen yüzeyleri, Güneş, Ay ve yıldızlı gökyüzü resimleri (cache/cizim/<ad>.png). Hepsi koddan; yalnız kıta sınırları Natural Earth'ten (kamu malı, npm world-atlas).

Yüzeyler 2048x1024 düz harita: sol kenar -180 boylam, üst kenar kuzey kutbu. Dikiş izi olmasın diye gürültü küre üstünde, üç boyutlu hesaplanır.
"""
import io
import json
import os
import subprocess
import sys
import tarfile

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from cizim import KLASOR, KOK, rgb, yaz

W, H = 2048, 1024
LON = (np.arange(W, dtype=np.float32) + .5) / W * 2 * np.pi - np.pi
LAT = np.pi / 2 - (np.arange(H, dtype=np.float32) + .5) / H * np.pi
LO, LA = np.meshgrid(LON, LAT)
KARA = "https://registry.npmjs.org/world-atlas/-/world-atlas-2.0.2.tgz"


def yuzey(lo=LO, la=LA):
    return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1)


def gur3(P, olcek, detay=5, tohum=0, pur=.5):
    """Üç boyutlu yumuşak gürültü, 0-1."""
    n = 32
    L = np.random.default_rng(tohum).random((n, n, n)).astype(np.float32)
    y, g, top = 0, 1.0, 0.0
    for i in range(detay):
        Q = P * olcek * 2 ** i + 11.3 * (i + 1)
        a = np.floor(Q).astype(np.int32)
        f = (Q - a).astype(np.float32)
        f = f * f * (3 - 2 * f)
        a0, a1 = a % n, (a + 1) % n
        c = [L[X, Y, Z] for X in (a0[..., 0], a1[..., 0]) for Y in (a0[..., 1], a1[..., 1]) for Z in (a0[..., 2], a1[..., 2])]
        c = [c[k] * (1 - f[..., 2]) + c[k + 1] * f[..., 2] for k in (0, 2, 4, 6)]
        c = [c[k] * (1 - f[..., 1]) + c[k + 1] * f[..., 1] for k in (0, 2)]
        y = y + g * (c[0] * (1 - f[..., 0]) + c[1] * f[..., 0])
        top, g = top + g, g * pur
    return np.clip((y / top - .5) * 1.9 + .5, 0, 1)


def renk(v, duraklar):
    """0-1 değeri renk geçişine çevirir."""
    x = [d for d, _ in duraklar]
    c = np.array([rgb(k) for _, k in duraklar], np.float32) / 255
    return np.stack([np.interp(v, x, c[:, i]) for i in range(3)], -1).astype(np.float32)


def kar(a, b, m):
    return a * (1 - m[..., None]) + (np.array(rgb(b), np.float32) / 255 if isinstance(b, str) else b) * m[..., None]


def kraterler(z, P, n, r0, r1, tohum, guc=.35):
    """Küre üstüne krater: parlak kenar, koyu çanak."""
    g = np.random.default_rng(tohum)
    d = g.normal(size=(n, 3))
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    k = np.zeros(P.shape[:2], np.float32)
    for m, r in zip(d, r0 + (r1 - r0) * g.random(n) ** 3):
        la = np.arcsin(m[2])
        i0, i1 = np.searchsorted(-LAT, [-(la + 1.6 * r), -(la - 1.6 * r)])
        q = np.arccos(np.clip(P[i0:i1] @ m.astype(np.float32), -1, 1)) / r
        k[i0:i1] += np.where(q < 1.6, 1.1 * np.exp(-((q - 1) / .13) ** 2) - .7 * np.exp(-(q / .72) ** 4), 0)
    return z * (1 + guc * np.clip(k, -1.2, 1.2))[..., None]


def bant(la, genlik, P, tohum):
    """Rüzgârla dalgalanan enlem."""
    return la + genlik * (gur3(P * [1, 1, 2.2], 3.2, 5, tohum) - .5)


# ---------------------------------------------------------------- gezegenler
def venus():
    P = yuzey()
    a = gur3(yuzey(LO + 1.25 * np.abs(LA) ** 1.4, LA) * [1, 1, 3.4], 1.9, 6, 3)
    b = gur3(yuzey(LO + 1.9 * np.abs(LA) ** 1.3 + 1.6 * (a - .5), LA) * [1, 1, 4.6], 2.6, 6, 8)
    v = np.clip(.55 * a + .45 * b + .10 * np.cos(3 * LA) + .05 * (gur3(P, 14, 3, 5) - .5), 0, 1)
    return renk(v, [(0, "#8E4A1E"), (.28, "#C4772E"), (.46, "#E3A24A"), (.62, "#F3C878"), (.80, "#FBE6B4"), (1, "#FFF7E0")])


def _kara():
    yol = os.path.join(KOK, "cache", "land-50m.json")
    if not os.path.exists(yol):
        z = subprocess.run(["curl", "-sfL", KARA], capture_output=True, check=True).stdout
        with tarfile.open(fileobj=io.BytesIO(z)) as t, open(yol, "wb") as f:
            f.write(t.extractfile("package/land-50m.json").read())
    d = json.load(open(yol))
    s, k = np.array(d["transform"]["scale"]), np.array(d["transform"]["translate"])
    A = [np.cumsum(np.array(a), 0) * s + k for a in d["arcs"]]
    im = Image.new("L", (W * 2, H * 2), 0)
    c = ImageDraw.Draw(im)

    for g in d["objects"]["land"].get("geometries", [d["objects"]["land"]]):
        for p in (g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]):
            for i, h in enumerate(p):
                P = np.vstack([A[j] if j >= 0 else A[~j][::-1] for j in h])
                x = np.degrees(np.unwrap(np.radians(P[:, 0])))              # 180. boylamı geçen kıyı kopmasın
                for kay in (-360, 0, 360):
                    c.polygon([((q + kay + 180) / 360 * W * 2, (90 - r) / 180 * H * 2) for q, r in zip(x, P[:, 1])], fill=0 if i else 255)
    return im.resize((W, H), Image.LANCZOS)


def dunya():
    P, k = yuzey(), _kara()
    m = np.asarray(k, np.float32) / 255
    kiyi = np.asarray(k.filter(ImageFilter.GaussianBlur(14)), np.float32) / 255
    lo, la = np.degrees(LO), np.degrees(LA)
    g1, g2 = gur3(P, 4, 6, 1), gur3(P, 11, 4, 2)
    deniz = kar(renk(g1, [(0, "#123F86"), (1, "#1F63B8")]), "#46B4E0", np.clip(kiyi * 1.5, 0, .75))
    sg = lambda q: 1 / (1 + np.exp(-np.clip(q, -40, 40)))
    kutu = lambda x0, x1, y0, y1, y=7: sg((lo - x0) / y * 2) * sg((x1 - lo) / y * 2) * sg((la - y0) / y * 2.4) * sg((y1 - la) / y * 2.4)
    col = np.clip(kutu(-18, 58, 14, 34) + .9 * kutu(118, 143, -31, -19) + .8 * kutu(55, 110, 35, 46) + .7 * kutu(-118, -104, 24, 39) + .7 * kutu(13, 24, -30, -18) + .4 * kutu(-73, -66, -40, -18), 0, 1)
    kara = renk(.65 * g2 + .35 * g1, [(0, "#2C6B2F"), (.5, "#57993F"), (1, "#93B95A")])
    kara = kar(kara, renk(g2, [(0, "#C98F4B"), (1, "#F0D08C")]), np.clip(col * 1.25 + .5 * (g1 - .5), 0, 1))
    kara = kar(kara, "#A9A27A", np.clip((np.abs(la) - 52) / 16, 0, .8))
    kara = kar(kara, "#FFFFFF", np.clip((np.maximum(la - 70, -la - 60) + 10 * (g2 - .5)) / 5, 0, 1))
    kara = kar(kara, "#FFFFFF", np.clip(kutu(-58, -24, 62, 90, 4) * 1.6, 0, 1))
    z = kar(deniz, kara, m)
    z = kar(z, "#FFFFFF", np.clip((np.abs(la) - 82 + 8 * (g2 - .5)) / 4, 0, 1))
    b = gur3(yuzey(LO + .5 * np.sin(3 * LA), LA) * [1, 1, 1.9], 3.4, 6, 21)
    return kar(z, "#FFFFFF", np.clip((b - .60) / .17, 0, .92))


def mars():
    P = yuzey()
    g = .6 * gur3(P, 2.2, 6, 4) + .4 * gur3(P, 7, 5, 9)
    z = renk(g, [(0, "#6E2B18"), (.38, "#A94724"), (.6, "#D46F38"), (1, "#F0A56A")])
    z = kraterler(z, P, 160, .01, .07, 4, .20)
    return kar(z, "#FFF6EC", np.clip((np.abs(np.degrees(LA)) - 78 + 10 * (g - .5)) / 4, 0, 1))


def jupiter():
    P = yuzey()
    L = bant(LA, .16, P, 6)
    v = .5 + .30 * np.sin(L * 15) + .16 * np.sin(L * 31 + 1) + .22 * (gur3(P * [1, 1, 5], 5, 5, 7) - .5)
    z = renk(np.clip(v, 0, 1), [(0, "#9C5A35"), (.3, "#C98B5B"), (.55, "#E9CDA4"), (.8, "#F7ECD6"), (1, "#FFFDF6")])
    d = np.hypot((LO + 1.0) / .30, (LA + .38) / .135)
    z = kar(z, "#F6E3C6", np.clip(1.35 - d, 0, 1) * .7)
    return kar(z, "#C4472A", np.clip((1 - d) * 3.2, 0, .95) * (.86 + .14 * np.sin(d * 14)))


def saturn():
    P = yuzey()
    L = bant(LA, .05, P, 16)
    v = .5 + .30 * np.sin(L * 9 + .6) + .13 * np.sin(L * 24) + .06 * np.sin(L * 47)
    return renk(np.clip(v, 0, 1), [(0, "#B98A4F"), (.4, "#DDB878"), (.75, "#F3DCA6"), (1, "#FFF3D2")])


def uranus():
    return renk(np.clip(.5 + .35 * np.sin(LA * 2.4) + .10 * (gur3(yuzey() * [1, 1, 4], 3, 4, 2) - .5), 0, 1), [(0, "#6CC7D2"), (.6, "#9DE3E6"), (1, "#D6F7F5")])


def neptun():
    P = yuzey()
    v = .5 + .22 * np.sin(bant(LA, .2, P, 3) * 9) + .5 * (gur3(P * [1, 1, 4], 3, 5, 5) - .5)
    z = renk(np.clip(v, 0, 1), [(0, "#1B3FA8"), (.55, "#2F6BE0"), (1, "#8FC2FF")])
    return kar(z, "#122A7A", np.clip(1.3 - np.hypot((LO + .9) / .28, (LA + .35) / .12), 0, .8))


def merkur():
    P = yuzey()
    g = .5 * gur3(P, 3, 6, 11) + .5 * gur3(P, 12, 4, 12)
    return kraterler(renk(g, [(0, "#6F665E"), (.5, "#9C9186"), (1, "#CFC4B6")]), P, 520, .008, .09, 11, .34)


def ay():
    P = yuzey()
    g = .45 * gur3(P, 2.6, 5, 31) + .55 * gur3(P, 11, 5, 32)
    z = renk(g, [(0, "#9A9A9E"), (.5, "#C4C3C2"), (1, "#EEECE6")])
    d = np.clip((gur3(P * [1.2, 1, 1], 1.35, 4, 40) - .53) / .10, 0, 1) * np.clip((P[..., 0] + .35) / .5, 0, 1)      # denizler, yakın yüzde
    return kraterler(kar(z, "#6F7078", d * .72), P, 640, .006, .10, 31, .30)


def gunes():
    P = yuzey()
    a = gur3(P, 7, 5, 51)
    b = np.abs(gur3(P, 13, 4, 52) - .5) * 2
    v = np.clip(.62 * a + .38 * (1 - b), 0, 1)
    return renk(v, [(0, "#F0720C"), (.4, "#FF9A1A"), (.62, "#FFC23A"), (.85, "#FFE27C"), (1, "#FFF6C8")])


def saturn_halka():
    """Halka: x içeriden dışarı (0-1), tek satırlık bantlar 1024x8; siyah yerler boşluk."""
    q = np.linspace(0, 1, 1024)
    r = np.random.default_rng(5)
    g = np.interp(q, np.linspace(0, 1, 90), r.random(90)) * .5 + np.interp(q, np.linspace(0, 1, 340), r.random(340)) * .5
    p = np.interp(q, [0, .05, .25, .30, .62, .64, .70, .715, .97, 1], [0, .25, .45, .95, 1, .04, .04, .85, .75, 0]) * (.72 + .5 * (g - .3))
    z = renk(g, [(0, "#B69468"), (.5, "#DEC296"), (1, "#FBEBCB")]) * np.clip(p, 0, 1)[:, None]
    return np.repeat(z[None], 8, 0)


def yildizlar():
    """Samanyolu ve yıldızlar, 1440x2560."""
    w, h = 1440, 2560
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    P = np.stack([x / w * 2.2, y / w * 2.2, 0 * x + .7], -1)
    a, b = gur3(P, 1.3, 6, 61), gur3(P, 2.6, 6, 62)
    d = (x / w - .5) * .86 + (y / h - .46) * 1.05                         # çapraz ışıklı şerit
    s = np.exp(-(d / .22) ** 2) * (.35 + .9 * a)
    z = renk(np.clip(y / h, 0, 1), [(0, "#070B22"), (.5, "#0B1030"), (1, "#0A0820")])
    z = z + s[..., None] * renk(b, [(0, "#1B1E5E"), (.5, "#4A2F8E"), (.8, "#9A4BA6"), (1, "#F29ABF")]) * .62
    z *= (1 - .45 * np.exp(-(d / .06) ** 2) * np.clip((b - .45) / .2, 0, 1))[..., None]
    r = np.random.default_rng(63)
    k = np.zeros((h, w, 3), np.float32)
    for n, g, sig in ((5200, .75, 0), (900, 1.0, 1), (130, 1.0, 2)):
        X, Y = r.integers(4, w - 4, n), r.integers(4, h - 4, n)
        R = np.array([(1, 1, 1), (.75, .85, 1), (1, .88, .7)])[r.integers(0, 3, n)] * (r.random(n) ** 2 * g + .15)[:, None]
        for dx in range(-sig, sig + 1):
            for dy in range(-sig, sig + 1):
                k[Y + dy, X + dx] = np.maximum(k[Y + dy, X + dx], R * np.exp(-(dx * dx + dy * dy) / (.6 * sig + .2)))
    return np.clip(z + k, 0, 1)


HEPSI = dict(venus=venus, dunya=dunya, mars=mars, jupiter=jupiter, saturn=saturn, uranus=uranus, neptun=neptun, merkur=merkur, ay=ay, gunes=gunes, saturn_halka=saturn_halka,
             yildizlar=yildizlar)


def ciz(*adlar):
    """İstenen resimleri çizer; dosyası bu betikten yeniyse atlar."""
    for a in adlar:
        yol = os.path.join(KLASOR, f"g_{a}.png")
        if not os.path.exists(yol) or os.path.getmtime(yol) < os.path.getmtime(__file__):
            yaz("g_" + a, HEPSI[a]())
            print("çizildi:", a, flush=True)


if __name__ == "__main__":
    ciz(*(sys.argv[1:] or HEPSI))
