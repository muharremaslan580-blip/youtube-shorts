"""'Futbol topu neden siyah beyaz' videosunun düz resimleri: 70'ler duvar kâğıdı ve halısı, dantel, karlı ekran, telefon sohbeti; televizyondaki maç (Blender'da çizilip siyah beyaz yayına çevrilir)."""
import math
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from cizim import KLASOR, gurultu, rgb, tip

BURASI = os.path.dirname(os.path.abspath(__file__))
BPY = os.path.join(os.path.dirname(BURASI), "cache", "bpy-venv", "bin", "python")
r0 = np.random.default_rng


def kaydet(im, ad):
    os.makedirs(KLASOR, exist_ok=True)
    im.save(os.path.join(KLASOR, ad + ".png"))


def duvar70():
    n, k = 840, 2
    im = Image.new("RGB", (n * k, n * k), rgb("#D8AE6E"))
    d = ImageDraw.Draw(im)
    h = n * k // 2
    for i in range(-1, 3):
        for j in range(-1, 3):
            cx, cy = i * h + (h // 2 if j % 2 else 0), j * h + h // 2
            for w, b, c in ((.485, .485, "#A4622F"), (.425, .425, "#CF7B36"), (.330, .330, "#DB9A48"), (.225, .225, "#A4622F"), (.150, .150, "#E2BC7E")):
                W, B = w * h, b * h
                d.rounded_rectangle([cx - W, cy - B, cx + W, cy + B], radius=.62 * W, fill=rgb(c))
    im = im.resize((n, n), Image.LANCZOS)
    z = np.asarray(im, np.float32) / 255 * (1 + .025 * gurultu(n, n, 40, .8, 3))[..., None]
    kaydet(Image.fromarray((z.clip(0, 1) * 255).astype(np.uint8)), "duvar70")


def hali70():
    w, h = 1200, 1180
    im = Image.new("RGB", (w, h), rgb("#8E2F22"))
    d = ImageDraw.Draw(im)
    for m, c in ((26, "#F0C878"), (44, "#5C2418"), (90, "#D9702B"), (120, "#F3DDB0"), (134, "#7A2A1E")):
        d.rectangle([m, m, w - m, h - m], fill=rgb(c))
    for i in range(12):
        x = 60 + i * (w - 120) / 11
        for y in (67, h - 67):
            d.polygon([(x - 26, y), (x, y - 20), (x + 26, y), (x, y + 20)], fill=rgb("#F0C878"))
    for r, c in ((390, "#F3DDB0"), (366, "#D9702B"), (270, "#5C2418"), (236, "#F0C878"), (150, "#8E2F22"), (90, "#F3DDB0"), (52, "#D9702B")):
        d.polygon([(w / 2 + r * 1.05, h / 2), (w / 2, h / 2 + r), (w / 2 - r * 1.05, h / 2), (w / 2, h / 2 - r)], fill=rgb(c))
    z = np.asarray(im, np.float32) / 255 * (1 + .10 * gurultu(w, h, 120, .4, 5))[..., None]
    kaydet(Image.fromarray((z.clip(0, 1) * 255).astype(np.uint8)), "hali70")


def dantel():
    """Delikli dantel örtü: üstü kasada, altı dilimli kenarla ekrana sarkar."""
    w, h, k = 700, 1000, 2
    a = Image.new("L", (w * k, h * k), 0)
    d = ImageDraw.Draw(a)
    H = h * k
    W = w * k
    d.rectangle([0, 0, W, .86 * H], fill=255)
    n = 7
    for i in range(n):                                            # dilimli kenar
        x = (i + .5) * W / n
        d.ellipse([x - W / n * .5, .86 * H - W / n * .5, x + W / n * .5, .86 * H + W / n * .5], fill=255)
        for q in range(5):
            b = math.pi * (.12 + .19 * q)
            e = (x + W / n * .33 * math.cos(b), .86 * H + W / n * .33 * math.sin(b))
            d.ellipse([e[0] - 9, e[1] - 9, e[0] + 9, e[1] + 9], fill=0)
        d.ellipse([x - 16, .86 * H - 4, x + 16, .86 * H + 28], fill=0)
    s = W / 7
    for i in range(-1, 8):                                       # çiçek motifli delikler
        for j in range(0, 9):
            cx, cy = (i + .5) * s + (s / 2 if j % 2 else 0), (j + .55) * s * .98
            if cy > .80 * H:
                continue
            for q in range(8):
                b = math.tau * q / 8
                e = (cx + .27 * s * math.cos(b), cy + .27 * s * math.sin(b))
                d.ellipse([e[0] - .078 * s, e[1] - .078 * s, e[0] + .078 * s, e[1] + .078 * s], fill=0)
            d.ellipse([cx - .07 * s, cy - .07 * s, cx + .07 * s, cy + .07 * s], fill=0)
    d.line([(0, .835 * H), (W, .835 * H)], fill=255, width=14)
    a = a.resize((w, h), Image.LANCZOS)
    im = Image.new("RGBA", (w, h), rgb("#FBF8F0") + (0,))
    im.putalpha(a)
    kaydet(im, "dantel")


def karli(C=3, R=2, w=480, h=360):
    r, im = r0(4), Image.new("RGB", (C * w, R * h))
    for i in range(C * R):
        z = r.random((h // 3, w // 3)) ** 1.4
        z = np.asarray(Image.fromarray((z * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR), np.float32) / 255
        z *= 1 + .5 * np.exp(-((np.arange(h)[:, None] - h * (.15 + .7 * r.random())) / 26) ** 2)
        im.paste(Image.fromarray((np.clip(np.stack([z * .93, z * .97, z * 1.06], -1), 0, 1) * 235).astype(np.uint8)), (i % C * w, i // C * h))
    kaydet(im, "karli")


def mac(ad, C=6, R=4, w=480, h=360):
    """Blender'da 24 karelik maç: siyah beyaz, düşük kontrast, tarama çizgileri."""
    yol = os.path.join(KLASOR, f"mac_{ad}.png")
    if os.path.exists(yol) and "--zorla" not in sys.argv:
        return
    k = os.path.join(KLASOR, "mac_" + ad)
    os.makedirs(k, exist_ok=True)
    with open(os.path.join(k, "log.txt"), "w") as f:
        subprocess.run([BPY, "futbol_topu.py", f"mac_{ad}", k, "--sure", "1", "--gen", str(w), "--ornek", "4", "--is", "1", "--kare", ",".join(map(str, range(C * R)))], cwd=BURASI, check=True, stdout=f, stderr=f)
    im, r = Image.new("RGB", (C * w, R * h)), r0(8)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    vin = 1 - .42 * (((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2) / 2
    for i in range(C * R):
        q = Image.open(os.path.join(k, f"mac_{ad}_{i:04d}.png")).convert("L").resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.8))
        z = np.asarray(q, np.float32) / 255
        z = .10 + .86 * z
        z = z * vin * (.90 + .10 * np.sin(y * math.tau / 4)) + r.normal(0, .022, (h, w))
        im.paste(Image.fromarray((np.clip(np.stack([z * .95, z * .985, z * 1.05], -1), 0, 1) * 255).astype(np.uint8)), (i % C * w, i // C * h))
    kaydet(im, f"mac_{ad}")


def _emoji(d, tur, cx, cy, r):
    sari, kh = rgb("#FFC93A"), rgb("#4A2410")
    if tur in "gshu":
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=sari)
        for s in (-1, 1):
            x = cx + s * .36 * r
            if tur == "h":
                _kalp(d, x, cy - .22 * r, .30 * r, rgb("#F0283C"))
            elif tur == "u":
                d.arc([x - .18 * r, cy - .32 * r, x + .18 * r, cy + .02 * r], 200, 340, fill=kh, width=max(3, int(.09 * r)))
            else:
                d.ellipse([x - .11 * r, cy - .42 * r, x + .11 * r, cy - .06 * r], fill=kh)
        if tur == "s":
            d.ellipse([cx - .18 * r, cy + .16 * r, cx + .18 * r, cy + .62 * r], fill=kh)
        else:
            d.chord([cx - .55 * r, cy - .32 * r, cx + .55 * r, cy + .66 * r], 0, 180, fill=kh)
    elif tur == "k":
        _kalp(d, cx, cy, r, rgb("#FF2E4C"))
    elif tur == "y":
        d.polygon([(cx + (r if i % 2 == 0 else .45 * r) * math.sin(math.pi * i / 5), cy - (r if i % 2 == 0 else .45 * r) * math.cos(math.pi * i / 5)) for i in range(10)], fill=rgb("#FFB81F"))
    elif tur == "a":                                             # alev
        d.polygon([(cx, cy - r), (cx + .62 * r, cy - .05 * r), (cx + .60 * r, cy + .55 * r), (cx, cy + r), (cx - .60 * r, cy + .55 * r), (cx - .62 * r, cy), (cx - .28 * r, cy - .22 * r)], fill=rgb("#FF6A2B"))
        d.ellipse([cx - .32 * r, cy + .15 * r, cx + .32 * r, cy + .92 * r], fill=rgb("#FFD23C"))
    elif tur == "b":                                             # balon
        d.ellipse([cx - .68 * r, cy - r, cx + .68 * r, cy + .55 * r], fill=rgb("#3E9BFF"))
        d.line([(cx, cy + .55 * r), (cx + .1 * r, cy + r)], fill=rgb("#8A94A6"), width=5)
    elif tur == "c":                                             # çiçek
        for i in range(6):
            q = math.tau * i / 6
            d.ellipse([cx + .55 * r * math.cos(q) - .42 * r, cy + .55 * r * math.sin(q) - .42 * r, cx + .55 * r * math.cos(q) + .42 * r, cy + .55 * r * math.sin(q) + .42 * r], fill=rgb("#FF7FB0"))
        d.ellipse([cx - .3 * r, cy - .3 * r, cx + .3 * r, cy + .3 * r], fill=rgb("#FFD23C"))


def _kalp(d, cx, cy, r, c):
    a = np.linspace(0, math.tau, 60)
    d.polygon(list(zip(cx + r / 16 * 16 * np.sin(a) ** 3, cy - r / 16 * (13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)))), fill=c)


def sohbet():
    """Telefon ekranı: maç sohbeti ve emoji klavyesi; topun yeri (4x5 ızgaranın ortası) boş bırakılır."""
    k, w, h = 2, 900, 1880
    im = Image.new("RGB", (w * k, h * k), rgb("#E6EEF6"))
    d = ImageDraw.Draw(im)
    f = lambda b: tip("ince", b * k)
    K = lambda *q: [v * k for v in q]
    d.rectangle(K(0, 0, w, 190), fill=rgb("#1F7AE0"))
    d.ellipse(K(50, 70, 150, 170), fill=rgb("#FFD23C"))
    d.text(K(185, 118), "Halı Saha", font=f(58), fill="white", anchor="lm")
    for y, m, sag in ((300, "Akşam maç var mı?", 0), (450, "Varım!", 1), (600, "Topu kim getiriyor?", 0)):
        W = d.textlength(m, font=f(54)) / k + 80
        x = w - 50 - W if sag else 50
        d.rounded_rectangle(K(x, y, x + W, y + 112), radius=44 * k, fill=rgb("#BFE5FF" if sag else "#FFFFFF"))
        d.text(K(x + 40, y + 56), m, font=f(54), fill=rgb("#1B2A3C"), anchor="lm")
    d.rounded_rectangle(K(40, 790, w - 40, 900), radius=52 * k, fill="white")
    d.text(K(90, 845), "Mesaj yaz...", font=f(48), fill=rgb("#8FA0B5"), anchor="lm")
    d.rectangle(K(0, 940, w, h), fill=rgb("#F7F9FC"))
    s = "gkhys" + "uabcg" + "kh*sy" + "cugak" + "bshyu"
    for i, c in enumerate(s):
        cx, cy = 90 + 180 * (i % 5), 1050 + 180 * (i // 5)
        if c == "*":
            d.rounded_rectangle(K(cx - 88, cy - 88, cx + 88, cy + 88), radius=36 * k, fill=rgb("#CFE4FF"))
        else:
            _emoji(d, c, cx * k, cy * k, 62 * k)
    kaydet(im.resize((w, h), Image.LANCZOS), "sohbet")


def tablo70():
    w, h, k = 700, 520, 2
    im = Image.new("RGB", (w * k, h * k), rgb("#F6D9A0"))
    d = ImageDraw.Draw(im)
    d.ellipse([230 * k, 90 * k, 470 * k, 330 * k], fill=rgb("#E8622C"))
    for y0, c, f in ((300, "#C98A3A", 0), (350, "#8E5A2A", 2), (410, "#5B3A1E", 4)):
        d.polygon([(0, h * k)] + [(x * k, (y0 + 38 * math.sin(x / 90 + f)) * k) for x in range(0, w + 11, 10)] + [(w * k, h * k)], fill=rgb(c))
    kaydet(im.resize((w, h), Image.LANCZOS), "tablo70")


def gunes70():
    n, k = 1400, 2
    im = Image.new("RGB", (n * k, n * k))
    d = ImageDraw.Draw(im)
    R = ("#F2A33A", "#E8622C", "#F6CF7A", "#B8431F")
    m = 24
    for i in range(m):
        a, b = math.tau * i / m, math.tau * (i + 1) / m
        c, L = n * k / 2, n * k
        d.polygon([(c, c), (c + L * math.cos(a), c + L * math.sin(a)), (c + L * math.cos(b), c + L * math.sin(b))], fill=rgb(R[i % 4]))
    kaydet(im.resize((n, n), Image.LANCZOS), "gunes70")


if __name__ == "__main__":
    ad = [a for a in sys.argv[1:] if not a.startswith("--")]
    for f in (duvar70, hali70, dantel, karli, sohbet, tablo70, gunes70):
        if not ad or f.__name__ in ad:
            f()
            print("çizildi:", f.__name__)
    if not ad or "mac" in ad:
        with ThreadPoolExecutor(2) as h:
            list(h.map(mac, ("eski", "yeni")))
        print("çizildi: mac")
