"""Ay videosunun düz resimleri: çizgi film Ay'ı (yumuşak koyu denizler, tek yandan gölgeli kraterler; yüzün geleceği yer boş), Dünya ve yıldızlar."""
import numpy as np

from cizim import rgb, yaz
from gezegen_cizim import LAT, ciz, gur3, yuzey


def yumus(a, b, x):
    k = np.clip((x - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


def ay2():
    P = yuzey()
    z = np.array(rgb("#E0DCD0"), np.float32) / 255 * (.95 + .09 * gur3(P, 2.4, 4, 71))[..., None]
    z = z * (1 - .15 * yumus(.50, .57, gur3(P * [1.1, 1, 1], 1.25, 3, 43)))[..., None]
    q = np.random.default_rng(9)
    yuz, N = np.array([np.cos(.16), 0, np.sin(.16)]), []
    for R, n in ((.27, 5), (.18, 9), (.115, 17), (.07, 42), (.036, 95)):
        k = 0
        for _ in range(6000):
            if k == n:
                break
            v = q.normal(size=3)
            v /= np.linalg.norm(v)
            if np.arccos(np.clip(v @ yuz, -1, 1)) < .66 + R or any(np.arccos(np.clip(v @ u, -1, 1)) < 1.12 * (R + Q) for u, Q in N):
                continue
            N.append((v, R))
            k += 1
    for v, R in N:
        i0, i1 = np.searchsorted(-LAT, [-(np.arcsin(v[2]) + 1.4 * R), -(np.arcsin(v[2]) - 1.4 * R)])
        p = P[i0:i1]
        d = np.arccos(np.clip(p @ v.astype(np.float32), -1, 1)) / R
        do = np.cross([0, 0, 1.0], v)
        do /= np.linalg.norm(do) + 1e-9
        y = .7 * do - .7 * np.cross(v, do)                              # ekranda sağ-aşağı
        c = v + .30 * R * y
        c /= np.linalg.norm(c)
        e = np.arccos(np.clip(p @ c.astype(np.float32), -1, 1)) / R
        ic = 1 - yumus(.94, 1.04, d)
        s = np.clip(((p - v.astype(np.float32)) @ y.astype(np.float32)) / R, 0, 1)
        z[i0:i1] *= (1 - ic * (.11 + .17 * yumus(.78, 1.0, e)) + .13 * np.exp(-((d - 1.07) / .07) ** 2) * s)[..., None]
    return np.clip(z, 0, 1)


if __name__ == "__main__":
    ciz("dunya", "yildizlar")
    yaz("g_ay2", ay2())
