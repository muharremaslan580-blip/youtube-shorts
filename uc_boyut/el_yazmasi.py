"""Voynich tarzı uydurma yazı ve el yazması sayfaları. Harfler çizgi olarak tanımlı: hem sayfaya mürekkeple hem 3D boru olarak çizilir.

    python3 uc_boyut/el_yazmasi.py      → cache/el_yazmasi/*.png   (sahneler bu resimleri okur)

Gerçek el yazmasından görsel alınmaz; hepsi koddan çizilir.
"""
import math
import os

import numpy as np

TAU = 2 * math.pi
KLASOR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cache", "el_yazmasi")


# ---------------------------------------------------------------- harfler (x sağa, y yukarı; küçük harf boyu 1)
def yay(cx, cy, rx, ry, a0, a1, n=14):
    a = np.radians(np.linspace(a0, a1, n))
    return np.stack([cx + rx * np.cos(a), cy + ry * np.sin(a)], -1)


def egri(*p, n=6):
    p = np.asarray(p, float)
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(len(p) - 1):
        a, b, c, d = q[i:i + 4]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [p[-1]])


_t8 = np.linspace(0, TAU, 26)
_C = [yay(.36, .5, .28, .52, 60, 300), yay(1.0, .5, .28, .52, 60, 300), egri((.50, .96), (.80, 1.06), (1.14, .95))]
HARF = {
    "o": (.80, [yay(.36, .5, .30, .50, 95, 455, 20)]),
    "a": (1.0, [yay(.36, .5, .30, .50, 60, 420, 20), egri((.64, .98), (.66, .5), (.72, .06), (.86, .10))]),
    "e": (.66, [yay(.42, .5, .32, .52, 55, 300, 16)]),
    "i": (.38, [egri((.06, .92), (.14, .5), (.22, .02), (.32, .08))]),
    "n": (.85, [egri((.06, .92), (.14, .45), (.24, .02), (.50, .08), (.74, .55), (.72, 1.10), (.42, 1.38), (.22, 1.22))]),
    "r": (.72, [egri((.08, .95), (.16, .5), (.22, .0)), egri((.16, .55), (.34, 1.02), (.62, 1.28), (.50, 1.50), (.28, 1.36))]),
    "s": (.72, [yay(.42, .5, .32, .52, 70, 300, 16), egri((.52, .98), (.66, 1.22), (.52, 1.52), (.26, 1.42))]),
    "y": (.80, [yay(.36, .66, .28, .34, 20, 380, 18), egri((.64, .78), (.66, .30), (.50, -.28), (.18, -.58), (-.02, -.42))]),
    "d": (.82, [np.stack([.38 + .29 * np.sin(2 * _t8), .78 + .80 * np.cos(_t8)], -1)]),
    "l": (.80, [egri((.04, 1.02), (.06, .56), (.30, .50), (.66, .56)), egri((.60, 1.06), (.54, .5), (.40, -.30), (.20, -.50), (.10, -.25), (.34, .05))]),
    "q": (.92, [egri((.58, 1.50), (.30, 1.0), (.02, .56), (.40, .50), (.86, .54)), egri((.58, 1.50), (.60, .8), (.54, -.10), (.44, -.45))]),
    "C": (1.26, _C),
    "S": (1.26, _C + [egri((.62, 1.22), (.50, 1.50), (.72, 1.76), (.98, 1.60))]),
    "k": (1.12, [egri((.14, .0), (.10, .9), (.14, 1.96)), egri((.14, 1.92), (.48, 2.06), (.92, 2.02), (1.04, 1.66), (.80, 1.36), (.56, 1.58), (.54, 1.0), (.60, .02))]),
    "t": (1.14, [egri((.34, .0), (.32, .9), (.34, 1.5), (.16, 1.30), (-.02, 1.56), (.10, 1.96), (.42, 2.04), (.80, 2.00), (1.08, 1.86), (1.06, 1.46), (.80, 1.36),
                      (.72, 1.62), (.72, .9), (.78, .02))]),
    "p": (1.6, [egri((.34, .0), (.32, .9), (.36, 1.6), (.10, 1.42), (-.10, 1.72), (.14, 2.10), (.9, 2.16), (1.6, 2.06), (1.82, 1.78), (1.6, 1.58), (1.42, 1.76))]),
}
KELIME = ("daiin ol Cedy aiin Sedy Col or ar Cey qokeey qokeedy dar Sey qokedy qokaiin al dy okaiin Cor Sol dal okeey otedy qotedy Ceol saiin oteey okedy "
          "qokal kCy Sor yCedy tCedy Cdy otaiin CoKy Seody lCedy okal otal dain Ceky qotaiin oky Ctaiin sar rain").replace("K", "k").split()


def kelime_yollari(k, egik=0.12):
    """Kelimenin çizgileri ve genişliği (küçük harf boyu 1)."""
    x, L = 0.0, []
    for h in k:
        w, yol = HARF[h]
        L += [np.stack([p[:, 0] + x + egik * p[:, 1], p[:, 1]], -1) for p in yol]
        x += w
    return L, x


# ---------------------------------------------------------------- sayfa çizimi
W, H, KAT = 1100, 1500, 2


def gurultu(w, h, taban, egim, tohum):
    n = max(w, h)
    f = np.fft.rfft2(np.random.default_rng(tohum).normal(size=(n, n)))
    k = np.hypot(np.fft.fftfreq(n)[:, None] * n, np.fft.rfftfreq(n)[None] * n)
    a = np.fft.irfft2(f * np.where(k > 0.5, (np.maximum(k, taban) / taban) ** -egim, 0), s=(n, n))[:h, :w]
    return (a - a.mean()) / a.std()


class Tuval:
    """Mürekkep (tek kanal) ve boya (renkli) katmanları."""

    def __init__(self, w=W, h=H, kat=KAT, tohum=1):
        from PIL import Image, ImageDraw
        self.w, self.h, self.k, self.r = w, h, kat, np.random.default_rng(tohum)
        self.ink = Image.new("L", (w * kat, h * kat), 0)
        self.boya = Image.new("RGBA", (w * kat, h * kat), (0, 0, 0, 0))
        self.di, self.db = ImageDraw.Draw(self.ink), ImageDraw.Draw(self.boya)

    def cizgi(self, P, kal=3.0, g=235, kaligrafi=True):
        P = np.asarray(P, float) * self.k
        for a, b in zip(P, P[1:]):
            w = kal * self.k * ((.62 + .55 * abs(math.sin(math.atan2(b[1] - a[1], b[0] - a[0]) - 0.7))) if kaligrafi else 1)
            self.di.line([tuple(a), tuple(b)], fill=g, width=max(1, round(w)))
            r = w / 2
            self.di.ellipse([b[0] - r, b[1] - r, b[0] + r, b[1] + r], fill=g)

    def leke(self, P, renk, a=190):
        P = np.asarray(P, float) * self.k
        h = renk.lstrip("#")
        self.db.polygon([tuple(p) for p in P], fill=tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,))

    def kelime(self, k, x, y, boy, kal=None, g=235):
        """(x, y): taban çizgisi. Dönen: bitiş x'i."""
        L, w = kelime_yollari(k)
        s = boy * self.r.uniform(.96, 1.04)
        g = int(g * self.r.uniform(.80, 1.0))
        for p in L:
            self.cizgi(np.stack([x + p[:, 0] * s, y - p[:, 1] * s], -1), kal or boy * .125, g)
        return x + w * s

    def satirlar(self, x0, x1, y, boy, adet, ara=2.7, engel=None, paragraf=6, son=True):
        """x0-x1 arasına satır satır yaz. engel(y) → atlanacak (a, b) aralığı ya da None."""
        for i in range(adet):
            yy = y + i * boy * ara
            e = engel(yy) if engel else None
            x = x0 + self.r.uniform(-3, 3)
            sag = x1 - (self.r.uniform(.25, .6) * (x1 - x0) if son and i % paragraf == paragraf - 1 else 0)
            ilk = i % paragraf == 0
            while True:
                k = KELIME[self.r.integers(len(KELIME))]
                if ilk:
                    k, ilk = "p" + k, False
                w = kelime_yollari(k)[1] * boy
                if e and x < e[1] and x + w > e[0]:
                    x = e[1]
                    continue
                if x + w > sag:
                    break
                x = self.kelime(k, x, yy + self.r.uniform(-1.2, 1.2), boy) + boy * self.r.uniform(.55, .8)

    def halka_yazi(self, cx, cy, r, boy, a0=0.0, tam=TAU):
        a = a0
        while a < a0 + tam - 0.12:
            L, w = kelime_yollari(KELIME[self.r.integers(len(KELIME))])
            for p in L:
                t, q = a + p[:, 0] * boy / r, r + p[:, 1] * boy
                self.cizgi(np.stack([cx + q * np.sin(t), cy - q * np.cos(t)], -1), boy * .12, 215)
            a += (w + .7) * boy / r

    def bitir(self, zemin="#EBDFC2", murekkep="#3E2614", tohum=3, kenar=1.0):
        """Parşömen üstüne boya ve mürekkep. Dönen: (resim, mürekkep maskesi)"""
        from PIL import Image
        rgb = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
        ink = np.asarray(self.ink.resize((self.w, self.h), Image.LANCZOS), np.float32) / 255
        b = np.asarray(self.boya.resize((self.w, self.h), Image.LANCZOS), np.float32) / 255
        n1, n2 = gurultu(self.w, self.h, 3, 1.5, tohum), gurultu(self.w, self.h, 60, 0.9, tohum + 1)
        y, x = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        d = np.minimum(np.minimum(x, self.w - x) / self.w, np.minimum(y, self.h - y) / self.h * 1.3)
        kir = np.clip(1 - d / 0.13, 0, 1) ** 2 * kenar
        z = rgb(zemin)[None, None] * (1 + 0.045 * n1 + 0.022 * n2)[..., None]
        z = z * (1 - (0.36 * kir * (1 + 0.35 * n1))[..., None] * np.array([0.55, 0.85, 1.25], np.float32))
        z = np.where((n1 > 1.75)[..., None], z * np.array([.93, .88, .78], np.float32), z)
        a = (b[..., 3] * (0.80 + 0.13 * n2 + 0.10 * n1))[..., None].clip(0, 1)
        z = z * (1 - a) + z * b[..., :3] * 1.18 * a
        m = (ink * np.clip(0.92 + 0.10 * n2, 0, 1))[..., None]
        z = z * (1 - m) + rgb(murekkep) * m
        return (z.clip(0, 1) * 255).astype(np.uint8), (ink.clip(0, 1) * 255).astype(np.uint8)


YESIL, KOYU, MAVI, KIRMIZI, SARI, KAHVE = "#6E8B3D", "#4C6B34", "#3F6EA8", "#B0452F", "#D8A23A", "#8A5A34"


def yon(a):
    return np.array([math.cos(a), -math.sin(a)])


def yaprak(c, p, a, boy, en, renk, loplar=0, testere=0, egik=0.0):
    """p tabanlı, a yönlü yaprak: boya, dış çizgi, damarlar."""
    u = np.linspace(0, 1, 34)
    g = en * np.sin(math.pi * u ** .8) ** .8
    if loplar:
        g = g * (.62 + .48 * np.abs(np.sin(math.pi * loplar * u)))
    if testere:
        g = g * (1 + .30 * ((u * testere) % 1 - .5))
    ac = a + egik * u
    orta = np.asarray(p, float) + np.cumsum(np.stack([np.cos(ac), -np.sin(ac)], -1), 0) * boy / 34
    N = np.stack([np.sin(ac), np.cos(ac)], -1)
    dis = np.vstack([orta + N * g[:, None], (orta - N * g[:, None])[::-1]])
    c.leke(dis + c.r.uniform(-3, 3, 2), renk)
    c.cizgi(np.vstack([dis, dis[:1]]), 2.3, 220)
    c.cizgi(orta, 1.8, 190)
    for i in range(5, 30, 5):
        for s in (1, -1):
            c.cizgi([orta[i], orta[i] + N[i] * s * g[i] * .72 + yon(ac[i]) * boy * .07], 1.2, 150)
    return orta[-1]


def cicek(c, p, r, renk, n=14, gobek=SARI):
    for i in range(n):
        a = TAU * i / n
        yaprak(c, np.asarray(p) + yon(a) * r * .42, a, r * .72, r * .14, renk if i % 2 else "#DCE3E8")
    P = yay(p[0], p[1], r * .44, r * .44, 0, 360, 40)
    c.leke(P, gobek, 230)
    c.cizgi(P, 2.6)
    for q in (.30, .18):
        for i in range(int(q * 50)):
            a = TAU * i / int(q * 50)
            o = np.asarray(p) + yon(a) * r * q
            c.cizgi([o, o + [2, 2]], 5)


def kok(c, p, boy, n=7, renk=KAHVE):
    for i in range(n):
        a = -math.pi / 2 + (i - (n - 1) / 2) * .36
        t = np.linspace(0, 1, 16)
        P = np.asarray(p) + np.stack([np.cos(a) * boy * t + 12 * np.sin(t * 7 + i), -np.sin(a) * boy * t], -1)
        N = np.array([math.sin(a), math.cos(a)])
        g = (boy * .055 * (1 - t) + 2)[:, None]
        dis = np.vstack([P + N * g, (P - N * g)[::-1]])
        c.leke(dis, renk)
        c.cizgi(dis, 2.0, 215)


def govde(c, P, g0, g1, renk=KOYU):
    P = np.asarray(P, float)
    T = np.gradient(P, axis=0)
    N = np.stack([-T[:, 1], T[:, 0]], -1) / (np.linalg.norm(T, axis=1, keepdims=True) + 1e-9)
    g = np.linspace(g0, g1, len(P))[:, None]
    c.leke(np.vstack([P + N * g, (P - N * g)[::-1]]), renk)
    c.cizgi(P + N * g, 2.2)
    c.cizgi(P - N * g, 2.2)


def bitki(c, tur, cx, ust, alt):
    b = alt - ust
    y = lambda q: alt - b * q
    if tur == 0:            # dev mavi çiçek, lop lop yapraklar
        P = egri((cx, y(.14)), (cx + .035 * b, y(.34)), (cx - .03 * b, y(.55)), (cx + .01 * b, y(.80)), n=14)
        kok(c, (cx, y(.15)), .16 * b)
        govde(c, P, 13, 8)
        for i, q in enumerate((6, 14, 22, 30)):
            for s in (1, -1):
                yaprak(c, P[q + (s > 0) * 2], math.pi / 2 - s * (1.18 - .06 * i), b * (.30 - .035 * i), b * .062, (YESIL, KOYU)[(i + (s > 0)) % 2], loplar=4, egik=s * .35)
        cicek(c, (cx + .01 * b, y(.86)), .155 * b, MAVI)
    elif tur == 1:          # el gibi yapraklar, yumru kök
        P0 = yay(cx, y(.12), .10 * b, .075 * b, 0, 360, 36)
        c.leke(P0, KIRMIZI)
        c.cizgi(P0, 2.8)
        kok(c, (cx, y(.07)), .10 * b, 5)
        for s, ey, eb in ((-.33, .60, 1), (0, .80, 1.15), (.33, .64, 1)):
            P = egri((cx + s * .08 * b, y(.18)), (cx + s * .55 * b, y(.18 + (ey - .18) * .5)), (cx + s * b, y(ey)), n=12)
            govde(c, P, 9, 6)
            for j in range(5):
                yaprak(c, P[-1], math.pi / 2 + (j - 2) * .62, .20 * b * eb * (1 - .10 * abs(j - 2)), .034 * b, (YESIL, MAVI, KOYU)[j % 3], testere=7)
            for j in range(4):
                q = P[6 + j * 4] + [(-1) ** j * 26, 0]
                B = yay(q[0], q[1], 13, 13, 0, 360, 16)
                c.leke(B, KIRMIZI, 230)
                c.cizgi(B, 2.0)
    else:                   # sarkan testere yapraklar, çan tohumlar
        P = egri((cx - .05 * b, y(.14)), (cx + .05 * b, y(.40)), (cx - .02 * b, y(.66)), (cx + .10 * b, y(.88)), (cx + .24 * b, y(.86)), n=12)
        kok(c, (cx - .05 * b, y(.15)), .17 * b, 9, "#A06A3A")
        govde(c, P, 12, 5)
        for i, q in enumerate((6, 13, 20, 27)):
            for s in (1, -1):
                yaprak(c, P[q], math.pi / 2 - s * 1.25, b * (.33 - .04 * i), b * .040, (KOYU, YESIL)[i % 2], testere=9, egik=-s * .9)
        for i, q in enumerate((34, 40, 47)):
            o = P[min(q, len(P) - 1)]
            u = np.linspace(0, 1, 14)
            g = .012 * b + .045 * b * u ** 1.5
            dis = np.vstack([np.stack([o[0] + g, o[1] + .02 * b + u * .12 * b], -1), np.stack([o[0] - g, o[1] + .02 * b + u * .12 * b], -1)[::-1]])
            c.leke(dis, (KIRMIZI, SARI, MAVI)[i])
            c.cizgi(np.vstack([dis, dis[:1]]), 2.4)


def sayfa_bitki(tur, tohum):
    c = Tuval(tohum=tohum)
    bitki(c, tur, W * .52, 330, 1420)
    c.satirlar(110, W - 90, 130, 25, 3, paragraf=3)
    c.satirlar(90, W * .30, (420, 900, 420)[tur], 21, 8, paragraf=8, son=False)      # yazı yaprakların üstüne gelmesin
    c.satirlar(W * .78, W - 70, (1010, 1010, 720)[tur], 21, (6, 6, 4)[tur], paragraf=6, son=False)
    return c.bitir(tohum=tohum + 40)


def sayfa_yazi(tohum, yildiz=False):
    c = Tuval(tohum=tohum)
    c.satirlar(165 if yildiz else 105, W - 95, 150, 24, 20, paragraf=5 if yildiz else 7)
    if yildiz:
        for i in range(4):
            p, a = np.array([112, 140 + i * 5 * 24 * 2.7]), np.linspace(0, TAU, 15)[:-1]
            r = np.where(np.arange(14) % 2, 13, 34)
            P = p + np.stack([r * np.sin(a), -r * np.cos(a)], -1)
            c.leke(P, (KIRMIZI, SARI)[i % 2], 230)
            c.cizgi(np.vstack([P, P[:1]]), 2.4)
    return c.bitir(tohum=tohum + 40)


def sayfa_iri(tohum):
    """Yakın plan için iri harfli sayfa."""
    c = Tuval(tohum=tohum)
    c.satirlar(100, W - 70, 190, 46, 11, paragraf=11, son=False)
    return c.bitir(tohum=tohum + 40)


def sayfa_gok(tohum):
    """Halkalı gökyüzü çizelgesi."""
    c = Tuval(tohum=tohum)
    m, r0 = np.array([W / 2, 740.0]), 450
    for q, renk in ((1.0, "#D9C28A"), (.80, "#5E86B5"), (.50, "#D9C28A"), (.22, SARI)):
        c.leke(yay(*m, r0 * q, r0 * q, 0, 360, 90), renk, 210)
    for q in (1.0, .885, .80, .50, .385, .22):
        c.cizgi(yay(*m, r0 * q, r0 * q, 0, 360, 120), 2.6)
    c.halka_yazi(*m, r0 * .91, 19)
    c.halka_yazi(*m, r0 * .41, 19)
    for i in range(12):
        a = TAU * i / 12
        c.cizgi([m + yon(a) * r0 * .50, m + yon(a) * r0 * .80], 2.2)
        s, t = m + yon(a + TAU / 24) * r0 * .65, np.linspace(0, TAU, 17)[:-1]
        r = np.where(np.arange(16) % 2, 11, 34)
        P = s + np.stack([r * np.sin(t), -r * np.cos(t)], -1)
        c.leke(P, "#F3E7C4", 245)
        c.cizgi(np.vstack([P, P[:1]]), 2.2)
    for i in range(16):
        a = TAU * i / 16
        c.cizgi([m + yon(a) * r0 * .24, m + yon(a) * r0 * (.36 if i % 2 else .30)], 4)
    c.satirlar(120, W - 100, 120, 25, 2, paragraf=2)
    c.satirlar(120, W - 100, 1300, 25, 3, paragraf=3)
    return c.bitir(tohum=tohum + 40)


def tebesir_tahta():
    """Şifre çözücülerin kara tahtası: harf sıraları, oklar, sorular."""
    from PIL import ImageFont
    w, h = 2000, 1100
    c = Tuval(w, h, 1, 77)
    f = ImageFont.truetype(os.path.join(os.path.dirname(KLASOR), "..", "assets", "fonts", "Montserrat.ttf"), 92)
    f.set_variation_by_axes([600])
    for i, (x0, x1) in enumerate(((90, 1130), (90, 1050), (90, 1150))):
        c.satirlar(x0, x1, 200 + i * 150, 46, 1, son=False)
    for i, (k, s) in enumerate((("o", "= A ?"), ("S", "= E ?"), ("k", "= T ?"), ("y", "= S ?"))):
        c.kelime(k, 1330, 240 + i * 165, 62, 9)
        c.di.text((1480, 165 + i * 165), s, font=f, fill=225)
        if i in (0, 2):
            c.cizgi([(1300, 250 + i * 165), (1760, 180 + i * 165)], 9, 240, False)
    c.di.text((110, 640), "17  4  21  9  17  30", font=f, fill=200)
    c.di.text((110, 780), "5  12  4  4  26  8", font=f, fill=200)
    c.cizgi(yay(330, 205, 235, 95, 0, 360, 60), 7, 235, False)
    c.cizgi(egri((560, 250), (700, 330), (1000, 560), (1250, 540)), 7, 220, False)
    c.cizgi([(1210, 505), (1255, 540), (1205, 575)], 7, 220, False)
    for x, y, b in ((980, 720, 210), (1180, 800, 140)):
        g = ImageFont.truetype(f.path, b * 2)
        g.set_variation_by_axes([700])
        c.di.text((x, y - 60), "?", font=g, fill=245)
    ink = np.asarray(c.ink, np.float32) / 255
    n1, n2 = gurultu(w, h, 3, 1.2, 5), gurultu(w, h, 160, 0.4, 6)
    ink = ink * np.clip(0.80 + 0.35 * n2, .15, 1)
    z = np.array([.105, .175, .150], np.float32) * (1 + .16 * n1)[..., None] + (.035 * np.clip(n1, 0, 3))[..., None]
    return ((z * (1 - ink[..., None]) + np.array([.93, .94, .88], np.float32) * ink[..., None]).clip(0, 1) * 255).astype(np.uint8)


def not_kagidi(tohum):
    """Çalışma kâğıdı: harf sıraları ve üstü çizilmiş denemeler."""
    c = Tuval(700, 960, 2, tohum)
    c.satirlar(60, 640, 110, 24, 12, ara=2.9, paragraf=4)
    for i in range(3):
        y = 230 + i * 210
        c.cizgi([(70, y), (600, y - 14)], 7, 230, False)
    c.cizgi(yay(420, 760, 130, 60, 0, 360, 40), 6, 235, False)
    return c.bitir("#F4F0E2", "#23324F", tohum + 9, .25)[0]


def hepsi():
    from PIL import Image
    os.makedirs(KLASOR, exist_ok=True)
    isler = {"mavi": lambda: sayfa_bitki(0, 11), "el": lambda: sayfa_bitki(1, 12), "can": lambda: sayfa_bitki(2, 13), "yazi": lambda: sayfa_yazi(21),
             "yildiz": lambda: sayfa_yazi(22, True), "iri": lambda: sayfa_iri(23), "gok": lambda: sayfa_gok(31), "tahta": lambda: (tebesir_tahta(), None), "not": lambda: (not_kagidi(51), None)}
    for ad, f in isler.items():
        r, m = f()
        Image.fromarray(r).save(os.path.join(KLASOR, ad + ".png"))
        if m is not None and ad == "iri":
            Image.fromarray(m).save(os.path.join(KLASOR, ad + "_ink.png"))
        print(ad, r.shape, flush=True)


if __name__ == "__main__":
    hepsi()
