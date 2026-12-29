"""'Dünya Kupası'nı köpek buldu' videosunun düz resimleri: gazete, saat kadranı, tuğla, pul panosu, tribün, Rio gecesi, kayıp ilanı."""
import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from cizim import Baski, gurultu, kagit, rgb, tip, yaz

r0 = np.random.default_rng


def _boya(w, h, zemin):
    im = Image.new("RGB", (w, h), rgb(zemin))
    return im, ImageDraw.Draw(im)


def kupa_silueti(d, cx, y0, h, renk):
    """Kanatlı kupa silüeti: tepe y0'da, boy h piksel."""
    P = lambda *q: [(cx + x * h, y0 + y * h) for x, y in q]
    d.polygon(P((-.165, .03), (.165, .03), (.135, .14), (.07, .23), (-.07, .23), (-.135, .14)), fill=renk)                 # çanak
    d.ellipse([*P((-.165, .0))[0], *P((.165, .06))[0]], fill=renk)
    for s in (-1, 1):
        d.polygon(P((s * .02, .43), (s * .06, .24), (s * .13, .20), (s * .185, .27), (s * .185, .36), (s * .12, .42)), fill=renk)      # kanat
    d.ellipse([*P((-.036, .29))[0], *P((.036, .37))[0]], fill=renk)
    d.polygon(P((-.05, .37), (.05, .37), (.04, .52), (.065, .79), (-.065, .79), (-.04, .52)), fill=renk)
    d.polygon(P((-.10, .79), (.10, .79), (.115, .84), (.135, 1.0), (-.135, 1.0), (-.115, .84)), fill=renk)


def gazete():
    """1966 havasında bir gazete sayfası (uydurma ad)."""
    b = Baski(1000, 1360, "#EFE8D6", 21, .8)
    k = "#26231F"
    b.yazi("LONDON NEWS", "kitap", 118, 500, 92, k, encok=900)
    b.cizgi([(50, 168), (950, 168)], k, 5).cizgi([(50, 212), (950, 212)], k, 3)
    b.yazi("MARCH 1966", "daktilo", 30, 500, 190, k)
    b.yazi("WORLD CUP", "anton", 200, 500, 335, k, encok=880)
    b.yazi("STOLEN!", "anton", 230, 500, 575, k, encok=880)
    b.kutu((60, 720), (480, 1290), "#B9B09B")
    r = r0(5)
    for x0, y0 in ((520, 720), (740, 720)):
        for i in range(27):
            b.cizgi([(x0, y0 + 12 + i * 21), (x0 + (200 if i % 9 != 8 else r.uniform(70, 150)), y0 + 12 + i * 21)], "#6E675A", 7)
    b.kaydet("gazete")
    from cizim import KLASOR
    im = Image.open(f"{KLASOR}/gazete.png").convert("RGB")
    d = ImageDraw.Draw(im)
    kupa_silueti(d, 270, 760, 490, rgb("#3A352C"))
    im.save(f"{KLASOR}/gazete.png")


def kadran():
    n = 1000
    im, d = _boya(n, n, "#2B3440")
    c = n / 2
    d.rectangle([0, 0, n, n], fill=rgb("#B9964E"))
    d.rectangle([24, 24, n - 24, n - 24], fill=rgb("#26364A"))
    d.ellipse([40, 40, n - 40, n - 40], fill=rgb("#C9A24A"))
    d.ellipse([58, 58, n - 58, n - 58], fill=rgb("#FBF6E6"))
    d.ellipse([c - 250, c - 250, c + 250, c + 250], outline=rgb("#26364A"), width=9)
    for i in range(60):
        a = math.tau * i / 60
        for r1, r2, w in (((415, 432, 8) if i % 5 else (400, 432, 18)),):
            d.line([(c + r1 * math.sin(a), c - r1 * math.cos(a)), (c + r2 * math.sin(a), c - r2 * math.cos(a))], fill=rgb("#1D2733"), width=w)
    f = tip("kitap", 104)
    for i, m in enumerate("XII I II III IV V VI VII VIII IX X XI".split()):
        a = 30 * i
        t = Image.new("L", (300, 300), 0)
        ImageDraw.Draw(t).text((150, 150), m, font=f, fill=255, anchor="mm")
        t = t.rotate(-a, Image.BICUBIC)
        q = math.radians(a)
        im.paste(rgb("#1D2733"), (int(c + 330 * math.sin(q)) - 150, int(c - 330 * math.cos(q)) - 150), t)
    for a, u, w in ((math.radians(22 * 6), 385, 24), (math.radians(30 * 10 + 11), 245, 40)):            # 10'u 22 geçiyor
        s, k = math.sin(a), -math.cos(a)
        d.polygon([(c + u * s, c + u * k), (c + 60 * s + w * k, c + 60 * k - w * s), (c - 60 * s, c - 60 * k), (c + 60 * s - w * k, c + 60 * k + w * s)], fill=rgb("#16324F"))
    d.ellipse([c - 30, c - 30, c + 30, c + 30], fill=rgb("#C9A24A"))
    yaz("saat_kadran", np.asarray(im, np.float32) / 255)


def tugla(ad="tugla", ana="#9A4B34", harc="#CBBBA3"):
    """Döşenebilir tuğla: 1024x1024'te 4x12 tuğla."""
    n, r = 1024, r0(3)
    z = np.ones((n, n, 3), np.float32) * np.array(rgb(harc)) / 255
    bw, bh = n // 4, n // 12
    a = np.array(rgb(ana)) / 255
    for i in range(12):
        for j in range(4):
            x0, y0 = j * bw + (bw // 2) * (i % 2), i * bh
            c = np.clip(a * r.uniform(.78, 1.18) + r.normal(0, .015, 3), 0, 1)
            xs = np.arange(x0 + 6, x0 + bw - 6) % n
            z[y0 + 5:y0 + bh - 5, xs] = c
    im = Image.fromarray((z * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    z = np.asarray(im, np.float32) / 255 * (1 + .10 * (r.random((n, n, 1)) - .5))
    yaz(ad, np.clip(z, 0, 1))


def pullar():
    """Pul sergisi panosu 900x1200 (desenler uydurma)."""
    b = kagit(900, 1200, "#F3EEDF", 9, .4)
    im = Image.fromarray((np.clip(b, 0, 1) * 255).astype(np.uint8))
    d, r = ImageDraw.Draw(im), r0(8)
    R = ["#B3202A", "#24538F", "#2E7D4F", "#C98A1B", "#6A3C8C", "#1E8A93", "#C2562A"]
    for i in range(5):
        for j in range(4):
            x, y, w, h = 70 + j * 200, 70 + i * 220, 160, 180
            for q in range(0, w + 1, 16):
                for yy in (y, y + h):
                    d.ellipse([x + q - 5, yy - 5, x + q + 5, yy + 5], fill=rgb("#FFFFFF"))
            d.rectangle([x, y, x + w, y + h], fill=rgb("#FFFFFF"))
            c = rgb(R[r.integers(7)])
            d.rectangle([x + 12, y + 12, x + w - 12, y + h - 12], fill=c)
            t, cx, cy = r.integers(5), x + w / 2, y + h / 2
            ak = rgb("#FBF3DF")
            if t == 0:
                d.ellipse([cx - 42, cy - 46, cx + 42, cy + 38], fill=ak)
            elif t == 1:
                d.polygon([(cx - 52, cy + 30), (cx + 52, cy + 30), (cx + 34, cy + 52), (cx - 34, cy + 52)], fill=ak)
                d.polygon([(cx - 4, cy + 24), (cx - 4, cy - 56), (cx + 44, cy + 24)], fill=ak)
            elif t == 2:
                for k in range(8):
                    a = math.tau * k / 8
                    d.ellipse([cx + 30 * math.cos(a) - 17, cy + 30 * math.sin(a) - 17, cx + 30 * math.cos(a) + 17, cy + 30 * math.sin(a) + 17], fill=ak)
            elif t == 3:
                d.polygon([(cx, cy - 58), (cx + 50, cy + 44), (cx - 50, cy + 44)], fill=ak)
            else:
                kupa_silueti(d, cx, cy - 62, 122, ak)
    yaz("pullar", np.asarray(im, np.float32) / 255)


def tribun():
    """Dolu tribün 2048x1024: yukarı doğru küçülen binlerce seyirci."""
    w, h, r = 2048, 1024, r0(12)
    im, d = _boya(w, h, "#1A2233")
    R = ["#E9E3D8", "#D7263D", "#FFFFFF", "#31507F", "#E8B23A", "#5A6270", "#B9C3D3", "#F4D9C0", "#C81E2A"]
    y = 20.0
    while y < h + 30:
        b = 7 + 15 * y / h
        x = r.uniform(-b, 0)
        while x < w + b:
            c = np.array(rgb(R[r.integers(9)])) * r.uniform(.55, 1.0)
            dy = r.uniform(-.25, .25) * b
            d.ellipse([x - b * .62, y + dy + b * .3, x + b * .62, y + dy + b * 2.1], fill=tuple(int(v) for v in c))
            t = np.array(rgb(("#E9B48C", "#D69C72", "#F0C6A2")[r.integers(3)])) * r.uniform(.7, 1.0)
            d.ellipse([x - b * .40, y + dy - b * .50, x + b * .40, y + dy + b * .42], fill=tuple(int(v) for v in t))
            x += b * r.uniform(1.25, 1.7)
        y += b * 1.35
    z = np.asarray(im.filter(ImageFilter.GaussianBlur(1.3)), np.float32) / 255
    yaz("tribun", z * np.linspace(.45, 1.0, h)[:, None, None])


def rio():
    """Guanabara Körfezi, gece 1600x1200: ay, Pão de Açúcar tepesi, ışıklı kıyı."""
    w, h = 1600, 1200
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u = (y / h)[..., None]
    z = np.array(rgb("#0B1A3E")) / 255 * (1 - u) + np.array(rgb("#4A4C9A")) / 255 * u
    g = np.exp(-((x - 1130) ** 2 + (y - 270) ** 2) / 260 ** 2)[..., None]
    z = z + g * .35 * np.array([1, .95, .8])
    ay = np.clip(82 - np.hypot(x - 1130, y - 270), 0, 1)[..., None]
    z = z * (1 - ay) + ay * np.array([1, .97, .86])
    r = r0(4)
    for _ in range(170):
        a, b = r.integers(0, w), r.integers(0, 620)
        z[b:b + 2, a:a + 2] += r.uniform(.2, .8)
    tepe = lambda c, g_, b, us=2.0: b * np.clip(1 - np.abs((x[0] - c) / g_) ** us, 0, 1)
    uf = 800
    s1 = uf - np.maximum(tepe(300, 420, 150), tepe(1350, 520, 190, 1.6))
    s2 = uf - np.maximum.reduce([tepe(640, 150, 390, 2.6), tepe(420, 190, 170, 2.0), tepe(860, 210, 90)])
    for s, c in ((s1, "#1B2450"), (s2, "#0E1430")):
        m = ((y > s[None]) & (y < uf))[..., None]
        z = np.where(m, np.array(rgb(c)) / 255, z)
    den = (y >= uf)[..., None]
    dal = gurultu(h, w, (90, 26), 3, 3)[..., None] if False else (.5 + .5 * np.sin(y * .32 + 2.2 * np.sin(x * .013) + x * .02))[..., None]
    z = np.where(den, np.array(rgb("#101B45")) / 255 + .12 * dal * np.exp(-((x - 1130) / 190) ** 2)[..., None] * np.array([1, .95, .8]) * 3, z)
    for _ in range(420):                                    # kıyı ışıkları ve yansımaları
        a = r.integers(0, w - 4)
        b = uf - r.integers(2, 34)
        c = np.array([1.0, r.uniform(.65, .9), r.uniform(.3, .6)]) * r.uniform(.5, 1)
        z[b:b + 4, a:a + 4] = c
        q = r.integers(20, 90)
        z[uf + 4:uf + 4 + q, a:a + 3] += (c * np.linspace(.30, 0, q)[:, None])[:, None, :]
    yaz("rio", np.clip(z, 0, 1))


def ilan():
    """'KAYIP' ilanı 900x1240."""
    b = Baski(900, 1240, "#F2E3BE", 31, 1.0)
    b.kutu((34, 34), (866, 1206), "#5A2A18", 8)
    b.yazi("KAYIP!", "anton", 250, 450, 190, "#B3202A", encok=720)
    b.yazi("DÜNYA KUPASI", "anton", 118, 450, 1040, "#3A2417", encok=740)
    b.yazi("1983'ten beri aranıyor", "kitap", 54, 450, 1135, "#3A2417", encok=720)
    b.kaydet("ilan")
    from cizim import KLASOR
    im = Image.open(f"{KLASOR}/ilan.png").convert("RGB")
    d = ImageDraw.Draw(im)
    kupa_silueti(d, 458, 352, 592, rgb("#8A5A14"))
    kupa_silueti(d, 450, 345, 592, rgb("#D9A02C"))
    im.save(f"{KLASOR}/ilan.png")


def cephe():
    """İngiliz sıra evleri 2048x1024: tuğla cephe, cumbalı beyaz pencereler, renkli kapılar."""
    w, h, r = 2048, 1024, r0(6)
    im, d = _boya(w, h, "#8E4A35")
    for yy in range(0, h, 14):
        for xx in range(-(yy // 14 % 2) * 20, w, 40):
            c = np.array(rgb("#9A5038")) * r.uniform(.82, 1.14)
            d.rectangle([xx + 1, yy + 1, xx + 38, yy + 12], fill=tuple(int(min(255, v)) for v in c))
    d.rectangle([0, 0, w, 210], fill=rgb("#4B5058"))
    for yy in range(0, 210, 22):
        d.line([(0, yy), (w, yy)], fill=rgb("#3D4148"), width=3)
    d.rectangle([0, 204, w, 228], fill=rgb("#E9E4D8"))
    K = ["#1F4E8C", "#B3202A", "#24693F", "#17181C"]

    def cam(x, y, a, b):
        d.rectangle([x - 14, y - 14, x + a + 14, y + b + 14], fill=rgb("#EFEAE0"))
        d.rectangle([x, y, x + a, y + b], fill=rgb("#2E3E52"))
        d.polygon([(x, y), (x + a * .55, y), (x, y + b * .8)], fill=rgb("#48607C"))
        d.rectangle([x + a / 2 - 4, y, x + a / 2 + 4, y + b], fill=rgb("#EFEAE0"))
        d.rectangle([x, y + b / 2 - 4, x + a, y + b / 2 + 4], fill=rgb("#EFEAE0"))
        d.rectangle([x - 24, y + b + 14, x + a + 24, y + b + 30], fill=rgb("#D8D2C4"))
    for i in range(4):
        x = i * 512
        cam(x + 60, 300, 130, 190)
        cam(x + 300, 300, 130, 190)
        cam(x + 50, 640, 190, 220)
        d.rectangle([x + 316, 610, x + 444, 940], fill=rgb("#EFEAE0"))
        d.rectangle([x + 330, 640, x + 430, 940], fill=rgb(K[i]))
        d.ellipse([x + 412, 790, x + 424, 802], fill=rgb("#E0B040"))
        d.rectangle([x + 300, 940, x + 460, 980], fill=rgb("#BDB6A8"))
        d.rectangle([x + 506, 0, x + 518, h], fill=rgb("#7A3E2C"))
    d.rectangle([0, 980, w, h], fill=rgb("#8F8A80"))
    yaz("cephe", np.asarray(im.filter(ImageFilter.GaussianBlur(.8)), np.float32) / 255)


def ekose():
    n = 512
    z = np.ones((n, n, 3), np.float32) * np.array(rgb("#A9834F")) / 255
    x = np.arange(n) / n * 4 % 1
    for m, c, g in (((x > .10) & (x < .40), "#5E4226", .5), ((x > .62) & (x < .68), "#B3402A", .6), ((x > .82) & (x < .86), "#EAD9B0", .5)):
        c = np.array(rgb(c)) / 255
        for mm in (m[None, :, None], m[:, None, None]):
            z = z * (1 - g * mm) + c * g * mm
    yaz("ekose", z)


def ingiltere():
    im, d = _boya(1000, 600, "#FBFBF8")
    d.rectangle([440, 0, 560, 600], fill=rgb("#CE1124"))
    d.rectangle([0, 240, 1000, 360], fill=rgb("#CE1124"))
    yaz("ingiltere", np.asarray(im, np.float32) / 255)


HEPSI = dict(ingiltere=ingiltere, gazete=gazete, kadran=kadran, tugla=tugla, pullar=pullar, tribun=tribun, rio=rio, ilan=ilan, cephe=cephe, ekose=ekose)


def _ciz(k):
    HEPSI[k]()


if __name__ == "__main__":
    from multiprocessing import Pool
    ad = sys.argv[1:] or list(HEPSI)
    with Pool(min(4, len(ad))) as h:
        for i in [h.apply_async(_ciz, (k,)) for k in ad]:
            i.get()
    print("çizildi:", ", ".join(ad))
