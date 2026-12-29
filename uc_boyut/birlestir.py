"""Çizilen kareleri büyütür, ışık/renk ekler, yazı katmanını bindirir ve sesle birlikte videoya çevirir."""
import json
import math
import os
import subprocess
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageFilter

GEN, YUK = 1080, 1920
_v = None


def _kenar():
    global _v
    if _v is None:
        y, x = np.mgrid[0:YUK, 0:GEN].astype(np.float32)
        r = np.hypot((x / GEN - 0.5) * 1.15, (y / YUK - 0.5) * 1.05) / 0.72
        _v = (1 - 0.22 * np.clip(r, 0, 1.2) ** 2.6)[..., None].astype(np.float32)
    return _v


def kare(a):
    yol, yazi, g, t = a                # g: kesmedeki vuruş gücü
    im = Image.open(yol).convert("RGB")
    w, h = im.size
    z = 1.012 + 0.085 * g * math.exp(-t / 0.085)
    s = 11 * g * math.exp(-t / 0.16) * w / GEN
    cx, cy = w / 2 + s * math.sin(t * 71), h / 2 + s * math.sin(t * 93 + 1)
    bw, bh = w / z, h / z
    l, u = min(max(cx - bw / 2, 0), w - bw), min(max(cy - bh / 2, 0), h - bh)
    im = im.resize((GEN, YUK), Image.LANCZOS, box=(l, u, l + bw, u + bh)).filter(ImageFilter.UnsharpMask(1.7, 70, 2))
    x = np.asarray(im, np.float32) / 255
    # parlak yerlerden yayılan ışık
    k = np.asarray(im.resize((GEN // 4, YUK // 4), Image.BOX), np.float32) / 255
    par = np.clip((k.max(-1, keepdims=True) - 0.74) / 0.26, 0, 1) ** 1.5 * k
    pi = Image.fromarray((par * 255).astype(np.uint8))
    b = sum(q * np.asarray(pi.filter(ImageFilter.GaussianBlur(r)).resize((GEN, YUK), Image.BILINEAR), np.float32) / 255 for r, q in ((5, 0.16), (22, 0.26)))
    x = 1 - (1 - x) * (1 - np.clip(b, 0, 1) * np.array([1.0, 0.93, 0.80], np.float32))
    # renk: hafif kontrast, sıcak ışık, serin gölge
    x = np.clip(x, 0, 1) ** 0.88                 # gölgeleri aç
    x = x + 0.20 * (x * x * (3 - 2 * x) - x)
    L = x @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    L = L[..., None]
    x = L + (x - L) * 1.07
    x = x * (1 + (L - 0.45) * np.array([0.050, 0.006, -0.055], np.float32)) * _kenar()
    y = np.asarray(Image.open(yazi).convert("RGBA"), np.float32) / 255
    x = x * (1 - y[..., 3:]) + y[..., :3] * y[..., 3:]
    return (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes()


def isler(plan, cikis, fps):
    return [(os.path.join(cikis, "kare", f"{c['ad']}_{j:04d}.png"), os.path.join(cikis, "yazi", f"{c['ilk'] + j:04d}.png"), c.get("vurus", 0.35) if i else 0.0, j / fps)
            for i, c in enumerate(plan) for j in range(c["son"] - c["ilk"])]


def birlestir(plan, cikis, fps, ses, hedef, isci=4, baslik=""):
    li, yarim = isler(plan, cikis, fps), hedef[:-4] + ".yarim.mp4"          # yarım kalan video bitmiş sanılmasın
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{GEN}x{YUK}", "-r", str(fps), "-i", "-", "-i", ses,
                           "-map", "0:v", "-map", "1:a", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                           "-maxrate", "10M", "-bufsize", "20M", "-g", str(fps * 2), "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-metadata", f"title={baslik}", "-shortest", yarim], stdin=subprocess.PIPE)
    with Pool(isci) as h:
        for x in h.imap(kare, li, chunksize=4):
            ff.stdin.write(x)
    ff.stdin.close()
    if ff.wait():
        raise SystemExit("ffmpeg hata verdi")
    os.replace(yarim, hedef)
