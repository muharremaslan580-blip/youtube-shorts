"""Düz çizimler için ortak araçlar: kara tahta, kitap kapağı, defter, takvim yaprağı... Hepsi PIL ile koddan çizilir, cache/cizim/<ad>.png olur.

Tahta ve defter resimlerinde kırmızı kanal çizginin gücü, yeşil kanal çizilme sırası (0-1), mavi kanal renkli tebeşirdir:
sahnede ortak.m_tebesir bunları 'o anda çiziliyormuş gibi' açar.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from el_yazmasi import gurultu, yay  # noqa: F401  (yay: sahne betikleri buradan alır)

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KLASOR = os.path.join(KOK, "cache", "cizim")
TIP = os.path.join(KOK, "cache", "yazitipi")
KAYNAK = "https://raw.githubusercontent.com/google/fonts/main/ofl/"          # hepsi SIL Open Font License
TIPLER = {"anton": ("anton/Anton-Regular.ttf", None), "el": ("caveat/Caveat%5Bwght%5D.ttf", 700), "osmanli": ("arefruqaa/ArefRuqaa-Bold.ttf", None),
          "ince": ("josefinsans/JosefinSans%5Bwght%5D.ttf", 600), "daktilo": ("courierprime/CourierPrime-Bold.ttf", None), "kitap": ("playfairdisplay/PlayfairDisplay%5Bwght%5D.ttf", 800)}


def tip_yolu(ad):
    """Yazı tipi dosyası; yoksa bir kez indirilir."""
    u = TIPLER[ad][0]
    yol = os.path.join(TIP, os.path.basename(u).replace("%5B", "_").replace("%5D", ""))
    if not os.path.exists(yol):
        import subprocess
        os.makedirs(TIP, exist_ok=True)
        subprocess.run(["curl", "-sfL", "-o", yol, KAYNAK + u], check=True)
    return yol


def tip(ad, boy):
    f = ImageFont.truetype(tip_yolu(ad), int(boy), layout_engine=ImageFont.Layout.RAQM)
    if TIPLER[ad][1]:
        f.set_variation_by_axes([TIPLER[ad][1]])
    return f


def rgb(s):
    return tuple(int(s.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))


def duz(P, n=40):
    """Köşeli çizgiyi eşit aralıklı noktalara böler."""
    P = np.asarray(P, float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    s = np.linspace(0, d[-1], n)
    return np.stack([np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])], -1)


class Tebesir:
    """Çizilme sırası taşıyan tebeşir / kalem katmanı. Ölçüler piksel."""

    def __init__(self, w, h, tohum=1, kat=2):
        self.w, self.h, self.k, self.tohum = w, h, kat, tohum
        self.im = np.zeros((h, w, 3), np.float32)
        self.r = np.random.default_rng(tohum)

    def _ekle(self, maske, sira, renkli, alan):
        """alan: sıranın geçerli olduğu, çizgiden biraz geniş bölge (kenar pikselleri erken belirmesin)."""
        m = np.asarray(maske.resize((self.w, self.h), Image.LANCZOS), np.float32) / 255
        yeni = (m > self.im[..., 0]) | (alan & (self.im[..., 0] < .02))
        self.im[..., 0] = np.maximum(m, self.im[..., 0])
        self.im[..., 1] = np.where(yeni, sira, self.im[..., 1])
        self.im[..., 2] = np.where(yeni, renkli, self.im[..., 2])

    def cizgi(self, P, kal=9, s=(0, 0), renkli=0.0, titre=1.2, g=255):
        """P: noktalar; s: çizilmeye başladığı ve bittiği an (0-1)."""
        P = duz(P, max(24, int(np.hypot(*np.diff(np.asarray(P, float), axis=0).T).sum() / 14)))
        P = P + np.stack([np.convolve(self.r.normal(0, titre, len(P) + 6), np.ones(7) / 7, "valid") for _ in range(2)], -1) * 2
        k = self.k
        ink, od, al = Image.new("L", (self.w * k, self.h * k), 0), Image.new("L", (self.w, self.h), 0), Image.new("1", (self.w, self.h), 0)
        a, b, c = ImageDraw.Draw(ink), ImageDraw.Draw(od), ImageDraw.Draw(al)
        for i, (p, q) in enumerate(zip(P, P[1:])):
            w = kal * self.r.uniform(.86, 1.10)
            a.line([tuple(p * k), tuple(q * k)], fill=g, width=int(w * k))
            a.ellipse([*(q * k - w * k / 2), *(q * k + w * k / 2)], fill=g)
            z = int(255 * (s[0] + (s[1] - s[0]) * i / max(1, len(P) - 2)))
            for d_, f_ in ((b, z), (c, 1)):
                d_.line([tuple(p), tuple(q)], fill=f_, width=int(kal * 2.6))
                d_.ellipse([*(q - kal * 1.3), *(q + kal * 1.3)], fill=f_)
        self._ekle(ink, np.asarray(od, np.float32) / 255, renkli, np.asarray(al, bool))

    def yazi(self, metin, ad, boy, x, y, s=(0, 0), renkli=0.0, capa="mm", sagdan=False, g=255, egik=0.0):
        """Yazı; soldan sağa (Osmanlıcada sağdan sola) açılır. Dönen: kapladığı kutu."""
        k = self.k
        f = tip(ad, boy * k)
        ink = Image.new("L", (self.w * k, self.h * k), 0)
        d = ImageDraw.Draw(ink)
        kw = dict(direction="rtl", language="ar") if sagdan else {}
        d.text((x * k, y * k), metin, font=f, fill=g, anchor=capa, **kw)
        kutu = [q / k for q in d.textbbox((x * k, y * k), metin, font=f, anchor=capa, **kw)]
        if egik:
            ink = ink.rotate(egik, center=(x * k, y * k), resample=Image.BICUBIC)
        X = np.clip((np.arange(self.w) - kutu[0]) / max(1, kutu[2] - kutu[0]), 0, 1)
        X = 1 - X if sagdan else X
        alan = np.zeros((self.h, self.w), bool)
        p = 12 if not egik else int(kutu[2] - kutu[0])
        alan[max(0, int(kutu[1]) - p):int(kutu[3]) + p, max(0, int(kutu[0]) - 12):int(kutu[2]) + 12] = True
        self._ekle(ink, np.broadcast_to((s[0] + (s[1] - s[0]) * X)[None], (self.h, self.w)), renkli, alan)
        return kutu

    def kaydet(self, ad, kuru=1.0):
        """kuru: tebeşir taneliliği (0: düz mürekkep)."""
        n1, n2 = gurultu(self.w, self.h, 3, 1.2, self.tohum), gurultu(self.w, self.h, 200, 0.3, self.tohum + 1)
        ink = self.im[..., 0] * np.clip(1 - kuru * (.10 - .30 * n2), 1 - .95 * kuru, 1)
        x = np.stack([ink.clip(0, 1), self.im[..., 1], np.where(self.im[..., 2] > 0, self.im[..., 2], np.clip(.25 + .08 * n1, 0, .49))], -1)
        yaz(ad, x)


def yaz(ad, x):
    os.makedirs(KLASOR, exist_ok=True)
    Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(KLASOR, ad + ".png"))


def kagit(w, h, zemin="#F1E7CF", tohum=3, kir=.6):
    """Hafif lekeli, kenarı sararmış kâğıt (0-1 dizi)."""
    n1, n2 = gurultu(w, h, 3, 1.5, tohum), gurultu(w, h, 70, .8, tohum + 1)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.minimum(np.minimum(x, w - x) / w, np.minimum(y, h - y) / h)
    k = np.clip(1 - d / .12, 0, 1) ** 2 * kir
    z = np.array(rgb(zemin), np.float32)[None, None] / 255 * (1 + .03 * n1 * kir + .015 * n2)[..., None]
    return (z * (1 - (.25 * k * (1 + .3 * n1))[..., None] * np.array([.55, .85, 1.2], np.float32))).clip(0, 1)


def bas(z, maske, renk):
    """0-1 dizinin üstüne maskeyle renk basar."""
    m = np.asarray(maske, np.float32)[..., None] / 255
    return z * (1 - m) + np.array(rgb(renk), np.float32) / 255 * m


class Baski:
    """Kapak ve takvim gibi basılı yüzler: kâğıt üstüne renk renk baskı."""

    def __init__(self, w, h, zemin="#F1E7CF", tohum=3, kir=.6):
        self.w, self.h, self.z, self.tohum = w, h, kagit(w, h, zemin, tohum, kir), tohum

    def _maske(self, ciz):
        im = Image.new("L", (self.w * 2, self.h * 2), 0)
        ciz(ImageDraw.Draw(im))
        return im.resize((self.w, self.h), Image.LANCZOS)

    def yazi(self, metin, ad, boy, x, y, renk="#222222", capa="mm", ara=0, sagdan=False, encok=None):
        """ara: harf aralığı (piksel); encok: sığacağı en çok genişlik."""
        kw = dict(direction="rtl", language="ar") if sagdan else {}
        f = tip(ad, boy * 2)
        while encok and f.getlength(metin, **kw) / 2 + ara * (len(metin) - 1) > encok:
            boy *= .96
            f = tip(ad, boy * 2)

        def ciz(d):
            if not ara:
                return d.text((x * 2, y * 2), metin, font=f, fill=255, anchor=capa, **kw)
            en = [f.getlength(c) for c in metin]
            q = x * 2 - (sum(en) + ara * 2 * (len(metin) - 1)) / 2
            for c, e in zip(metin, en):
                d.text((q, y * 2), c, font=f, fill=255, anchor="l" + capa[1])
                q += e + ara * 2
        self.z = bas(self.z, self._maske(ciz), renk)
        return self

    def kutu(self, a, b, renk, kal=0, r=0):
        """kal=0: dolu; yoksa çerçeve."""
        q = [a[0] * 2, a[1] * 2, b[0] * 2, b[1] * 2]
        self.z = bas(self.z, self._maske(lambda d: d.rounded_rectangle(q, r * 2, fill=None if kal else 255, outline=255 if kal else None, width=int(kal * 2) or 1)), renk)
        return self

    def cizgi(self, P, renk, kal=3):
        self.z = bas(self.z, self._maske(lambda d: d.line([tuple(np.array(p) * 2) for p in P], fill=255, width=int(kal * 2), joint="curve")), renk)
        return self

    def kaydet(self, ad):
        yaz(ad, self.z * (1 + .012 * gurultu(self.w, self.h, 120, .4, self.tohum + 5))[..., None])


def ok_ucu(p, aci, boy):
    """Çizgi ucuna ok: iki kısa kanat."""
    return [(p[0] - boy * math.cos(aci + q), p[1] - boy * math.sin(aci + q)) for q in (.5, -.5)]
