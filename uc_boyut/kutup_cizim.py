"""Kutup videosunun düz resimleri: gündüz göğü, kutup ışıklı gece, termal kamera göstergesi; elde tutulan kameranın ekranındaki görüntü (Blender'da çizilir)."""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from atlas import atlas
from cizim import KLASOR, gurultu, rgb, tip


def kaydet(im, ad):
    os.makedirs(KLASOR, exist_ok=True)
    im.save(os.path.join(KLASOR, ad + ".png"))


def _gecis(h, renkler):
    y = np.linspace(0, 1, h)
    K = np.array([rgb(r) for _, r in renkler], np.float32)
    return np.stack([np.interp(y, [a for a, _ in renkler], K[:, i]) for i in range(3)], -1)[:, None]


def bulutlu(z, renk=(255, 255, 255), guc=.8, tohum=4, y0=.15, y1=.62, esik=.45):
    """z (h, w, 3) göğüne yumuşak, enine uzun bulutlar ekler."""
    h, w = z.shape[:2]
    a = gurultu(w, 2 * h, 4, 1.75, tohum)[::2]
    b = np.clip((a - esik) / 1.5, 0, 1)
    b = b * b * (3 - 2 * b)
    v = np.linspace(0, 1, h)[:, None]
    b = (b * np.clip((v - y0) / .12, 0, 1) * np.clip((y1 - v) / .12, 0, 1) * guc)[..., None]
    return z * (1 - b) + np.array(renk, np.float32) * b


def kutup_gunduz(w=1100, h=1400):
    z = _gecis(h, ((0, "#1260C2"), (.38, "#2A86E2"), (.60, "#6FC0F6"), (.72, "#C4E8FD"), (1, "#F2FAFF"))) * np.ones((1, w, 1))
    kaydet(Image.fromarray(np.clip(bulutlu(z, (255, 255, 255), .72, 4, .02, .74), 0, 255).astype(np.uint8)), "kutup_gunduz")


def kutup_gece(w=1100, h=1400):
    r = np.random.default_rng(6)
    z = _gecis(h, ((0, "#050B26"), (.6, "#0E2A56"), (1, "#2A5A8E"))) * np.ones((1, w, 1)) / 255
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    for _ in range(260):
        cx, cy, s = r.uniform(0, w), r.uniform(0, h * .7), r.uniform(.7, 1.8)
        a, b = int(cy), int(cx)
        z[max(0, a - 1):a + 1, max(0, b - 1):b + 1] += .5 * s
    for y0, A, f, faz, guc, alt, ust in ((760, 120, 2.1, .4, .95, "#35F5A0", "#7A4BFF"), (560, 90, 3.0, 2.2, .7, "#4BFFC4", "#B04BFF"), (900, 70, 1.6, 4.0, .5, "#2BE08A", "#3E8BFF")):
        k = y0 + A * np.sin(math.tau * f * x / w / 2 + faz) + .35 * A * np.sin(math.tau * 2.7 * f * x / w / 2 + 2 * faz)
        u = (k - y) / 420
        ser = .65 + .35 * np.interp(x[0], np.arange(0, w + 9, 9), r.random(len(np.arange(0, w + 9, 9))))[None]
        g = np.where(u > 0, np.exp(-2.6 * u) * (1 - np.exp(-u * 30)), np.exp(18 * u) * .0) * ser * guc
        c = np.stack([np.interp(np.clip(u, 0, 1), [0, 1], [rgb(alt)[i] / 255, rgb(ust)[i] / 255]) for i in range(3)], -1)
        z += g[..., None] * c
    kaydet(Image.fromarray((np.clip(z, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)), "kutup_gece")


def _isi_renk(T):
    K = ((0, "0A0438"), (.18, "2B0B7A"), (.38, "7A1696"), (.55, "D1365A"), (.72, "F98A1D"), (.88, "FFD84A"), (1, "FFFDE0"))
    return tuple(int(np.interp(T, [k for k, _ in K], [int(r[i:i + 2], 16) for _, r in K])) for i in (0, 2, 4))


def termal_hud(w=1080, h=1920):
    """Tam ekran termal görüntünün üstüne binen saydam gösterge."""
    im = Image.new("RGBA", (w, h), (255, 255, 255, 0))
    d = ImageDraw.Draw(im)
    a, b, c, e, L, ak = 70, 590, w - 70, 1185, 90, (255, 255, 255, 235)
    for x, y, sx, sy in ((a, b, 1, 1), (c, b, -1, 1), (a, e, 1, -1), (c, e, -1, -1)):
        d.line([(x + sx * L, y), (x, y), (x, y + sy * L)], fill=ak, width=9, joint="curve")
    for i in range(300):
        d.line([(c - 62, e - 95 - i * 1.35), (c - 30, e - 95 - i * 1.35)], fill=(*_isi_renk(i / 299), 255), width=3)
    d.rectangle([c - 64, e - 95 - 300 * 1.35, c - 28, e - 93], outline=ak, width=4)
    f = tip("anton", 44)
    d.text((c - 78, e - 95 - 405), "37°", font=f, fill=ak, anchor="rm")
    d.text((c - 78, e - 100), "-40°", font=f, fill=ak, anchor="rm")
    d.ellipse([a + 34, b + 36, a + 62, b + 64], fill=(255, 60, 60, 255))
    d.text((a + 80, b + 50), "KAYIT", font=f, fill=ak, anchor="lm")
    kaydet(im, "termal_hud")


def termal_ekran():
    """Kameranın küçük ekranındaki görüntü: kâşif parlıyor, ayının yalnız gözleri ve burnu var."""
    f, k = tip("anton", 38), (255, 255, 255)

    def isle(q, i):
        d = ImageDraw.Draw(q)
        w, h = q.size
        for x, y, sx, sy in ((22, 22, 1, 1), (w - 22, 22, -1, 1), (22, h - 22, 1, -1), (w - 22, h - 22, -1, -1)):
            d.line([(x + sx * 46, y), (x, y), (x, y + sy * 46)], fill=k, width=6)
        d.text((40, 44), "TERMAL", font=f, fill=k)
        if i % 12 < 8:
            d.ellipse([w - 70, 50, w - 46, 74], fill=(255, 60, 60))
        return q
    atlas("termal_ekran", "kutup_ayisi.py", "termal_ekran", 6, 4, 480, 560, isle, zorla="--zorla" in sys.argv)


if __name__ == "__main__":
    ad = [a for a in sys.argv[1:] if not a.startswith("--")]
    for f in (kutup_gunduz, kutup_gece, termal_hud, termal_ekran):
        if not ad or f.__name__ in ad:
            f()
            print("çizildi:", f.__name__)
