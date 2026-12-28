"""Sahnelerde kullanılan hazır varlıklar: yeniçeri, Fatih, Bizans askeri, kadırga, zincir, sur, şehir, ağaç, çimen."""
import math

import bpy
import numpy as np

from yapi import (TAU, Yapi, ekle, m_altin, m_bayrak, m_boya, m_celik, m_demir, m_deri, m_halat, m_kece, m_kumas, m_sur, m_tahta,
                  m_ten, m_yelken, m_zirh, malzeme, rot, srgb, tas, _dugum, _gurultu, _karisim, _mat, _rampa)

KAFTAN = ["#B3202A", "#1F6B4A", "#24508C", "#C07A1E", "#7E2A3A", "#2F7D7A", "#A8401F", "#4A4F8C"]


def _ara(p, n):
    """Köşe noktalarından yumuşak eğri (Catmull-Rom)."""
    p = np.asarray(p, float)
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(len(p) - 1):
        a, b, c, d = q[i:i + 4]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [p[-1]])


def _dag(v, k):
    """v değer dizisini k noktaya yay."""
    v = np.asarray(v, float)
    return np.interp(np.linspace(0, 1, k), np.linspace(0, 1, len(v)), v)


def halka(y, rx, ry, z, r, mat, n=36, m=8, M=None, basik=1.0):
    th, ph = np.linspace(0, TAU, n, endpoint=False), np.linspace(0, TAU, m, endpoint=False)
    T, F = np.meshgrid(th, ph, indexing="ij")
    P = np.stack([(rx + r * np.cos(F)) * np.cos(T), (ry + r * np.cos(F)) * np.sin(T), z + r * basik * np.sin(F)], -1)
    y.izgara(P, mat, ku=True, kv=True, M=M)


def sarik(y, c, R, H, mat, M=None, n=56, sarim=5.0, derin=0.075, duz=1.0):
    """Sarık: çapraz kumaş dolamaları olan basık halka gövde."""
    ph = np.linspace(0.12, math.pi - 0.25, 26)
    th = np.linspace(0, TAU, n, endpoint=False)
    PH, TH = np.meshgrid(ph, th, indexing="ij")
    dal = np.abs(np.sin(sarim * PH + TH + 0.35 * np.sin(2 * TH))) ** 0.8
    rr = R * np.sin(PH) ** 0.55 * (1 - derin + derin * dal)
    P = np.stack([c[0] + rr * np.cos(TH), c[1] + rr * np.sin(TH) * duz, c[2] + H * np.cos(PH) * (1 - derin * 0.6 + derin * 0.6 * dal)], -1)
    y.izgara(P, mat, kv=True, M=M, kapak=True)


def _kol(y, omuz, el, mat, ten, n, M, r=(0.088, 0.082, 0.070, 0.066, 0.062, 0.075), kutup=(0, 0, -1), manset=None):
    """Omuzdan ele iki kemikli kol; dirsek 'kutup' yönüne bükülür."""
    S, T = np.array(omuz, float), np.array(el, float)
    l1, l2 = 0.29, 0.27
    d = T - S
    L = min(np.linalg.norm(d), l1 + l2 - 0.005)
    u = d / (np.linalg.norm(d) + 1e-9)
    T = S + u * L
    x = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
    h = math.sqrt(max(0, l1 * l1 - x * x))
    k = np.array(kutup, float)
    k -= u * k.dot(u)
    k /= np.linalg.norm(k) + 1e-9
    E = S + u * x + k * h
    yol = _ara([S, S + (E - S) * 0.55, E, E + (T - E) * 0.55, T], 4)
    y.boru(yol, _dag(r, len(yol)), mat, n=n, M=M)
    if manset:
        a = E + (T - E) * 0.80
        s = T + (T - E) / (np.linalg.norm(T - E) + 1e-9) * 0.012      # kürk, kolun ucunu örtsün
        y.boru(np.array([a, a + (s - a) * 0.5, s]), [r[-1] + 0.012] * 3, manset, n=n, M=M)
    f = (T - E) / (np.linalg.norm(T - E) + 1e-9)
    c = T + f * 0.045
    y.kure((0.045, 0.040, 0.052), ten, c=c, nu=8, nv=12, M=M)
    y.kure((0.018, 0.018, 0.036), ten, c=c + np.array([0.012, 0.0, 0.040]), nu=6, nv=8, M=M)
    return T + f * 0.05


def _bacak(faz, yonu, z0):
    """Yürüyüş: kalça-diz-bilek noktaları. faz None ise düz duruş."""
    if faz is None:
        a, b = 0.03 * yonu, 0.04
    else:
        a = 0.46 * math.cos(TAU * faz)
        b = 0.14 + 0.95 * max(0.0, -math.sin(TAU * faz))
    H = np.array([0, 0.105 * yonu, z0])
    K = H + 0.43 * np.array([math.sin(a), 0, -math.cos(a)])
    A = K + 0.42 * np.array([math.sin(a - b), 0, -math.cos(a - b)])
    return H, K, A, a - b


def _govde(y, tip, faz, egim, eller, kalite, salvar, cizme):
    """Bacak + etek + gövde + kol + baş. Dönen: gövde matrisi."""
    kum, ten = m_kumas(), m_ten()
    n = {2: 40, 1: 26, 0: 14}[kalite]
    f2 = None if faz is None else (faz + 0.5) % 1
    L, R = _bacak(faz, 1, 0.9), _bacak(f2, -1, 0.9)
    dip = 0.075 - min(L[2][2], R[2][2])
    D = tas(0, 0, dip)
    for H, K, A, ac in (L, R):
        yol = _ara([H, (H + K) / 2 + [0.01, 0, 0], K, (K + A) / 2, A], 3)
        y.boru(yol[:-3], _dag([0.125, 0.13, 0.115, 0.075], len(yol) - 3), salvar, n=max(8, n // 2), M=D)
        y.boru(np.array([K + (A - K) * 0.35, K + (A - K) * 0.7, A, A - [0, 0, 0.03]]), [0.074, 0.062, 0.055, 0.056], cizme, n=max(8, n // 2), M=D)
        F = D @ tas(*A) @ rot("Y", -ac * 0.6)
        y.kure((0.145, 0.055, 0.052), cizme, c=(0.065, 0, -0.022), nu=8, nv=14, M=F)
        y.kure((0.035, 0.030, 0.030), cizme, c=(0.195, 0, 0.004), nu=6, nv=8, M=F)
    ac = 0 if faz is None else abs(math.cos(TAU * faz))
    y.donel([(0.40, 0.25 + 0.17 * ac, 0.275, 0.13), (0.55, 0.235 + 0.12 * ac, 0.262, 0.10), (0.72, 0.205 + 0.05 * ac, 0.24, 0.06),
             (0.88, 0.175, 0.212, 0.02), (1.0, 0.155, 0.195, 0)], kum, n=n, katn=9, kat=1.0, faz=0.6, M=D @ rot("Y", egim * 0.25))
    G = D @ tas(0, 0, 0.94) @ rot("Y", egim) @ tas(0, 0, -0.94)
    y.donel([(0.95, 0.150, 0.192), (1.05, 0.148, 0.192), (1.16, 0.160, 0.212), (1.28, 0.168, 0.232), (1.37, 0.155, 0.236),
             (1.43, 0.125, 0.196), (1.475, 0.085, 0.120), (1.51, 0.062, 0.070)], kum, n=n, M=G, kapak=True)
    y.boru(np.array([[0, 0, 1.46], [0.004, 0, 1.52], [0.01, 0, 1.59]]), [0.056, 0.052, 0.054], ten, n=max(8, n // 2), M=G)
    B = G @ tas(0.01, 0, 1.665) @ rot("Y", -egim * 0.55) @ tas(-0.01, 0, -1.665)
    ph = np.linspace(0.001, math.pi - 0.001, 14)
    y.donel([(1.665 + 0.132 * math.cos(p), 0.102 * math.sin(p) * (1 - 0.13 * max(0, -math.cos(p))),
              0.086 * math.sin(p) * (1 - 0.20 * max(0, -math.cos(p)))) for p in ph], ten, n=max(12, n // 2 + 4), M=B @ tas(0.012, 0, 0))
    uc = []
    for i, yy in enumerate((1, -1)):
        uc.append(_kol(y, (0.0, 0.205 * yy, 1.395), eller[i], kum, ten, max(8, n // 2), G, kutup=(-0.25, 0.55 * yy, -1)))
    return G, B, uc


def _nesne_mesh(y, ad):
    return y.mesh(ad, 60)


def yeniceri(faz=None, egim=0.0, eller=((0.12, 0.27, 0.92), (0.12, -0.27, 0.92)), kalite=1, bork=True):
    """Yeniçeri: keçe börk, kaftan (rengi nesneden), kuşak, şalvar, çizme. Mesh döner."""
    y = Yapi()
    n = {2: 40, 1: 26, 0: 14}[kalite]
    salvar = m_boya("salvar", "#2B3A55", 0.85)
    G, B, _ = _govde(y, "yeniceri", faz, egim, eller, kalite, salvar, m_deri("cizme", "#C9962E"))
    kus = m_boya("kusak", "#E8D9B0", 0.85)
    for i, z in enumerate((0.965, 1.0, 1.035)):
        halka(y, 0.158, 0.200, z, 0.024, kus, n=n, m=6, M=G)
    if bork:
        kece, al = m_kece(), m_altin()
        y.donel([(1.715, 0.108, 0.092), (1.72, 0.114, 0.098), (1.785, 0.116, 0.100), (1.79, 0.110, 0.094)], al, n=n, M=B)
        yol = _ara([(0.0, 0, 1.76), (0.004, 0, 1.86), (-0.012, 0, 1.955), (-0.080, 0, 2.005), (-0.160, 0, 1.965), (-0.200, 0, 1.84),
                    (-0.214, 0, 1.68), (-0.222, 0, 1.50)], 4)
        k = len(yol)
        T = np.gradient(yol, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True)
        N = np.stack([T[:, 2], np.zeros(k), -T[:, 0]], -1)
        th = np.linspace(0, TAU, n, endpoint=False)
        gen, kal = _dag([0.092, 0.092, 0.094, 0.098, 0.102, 0.105, 0.112, 0.118], k), _dag([0.108, 0.106, 0.098, 0.075, 0.048, 0.034, 0.028, 0.022], k)
        P = yol[:, None] + kal[:, None, None] * np.cos(th)[None, :, None] * N[:, None] + gen[:, None, None] * np.sin(th)[None, :, None] * np.array([0, 1.0, 0])
        y.izgara(P, kece, kv=True, M=B, kapak=True)
        y.boru(np.array([[0.122, 0, 1.74], [0.126, 0, 1.84], [0.128, 0, 1.95]]), [0.014, 0.012, 0.016], al, n=8, M=B)
    return _nesne_mesh(y, "yeniceri")


def bizansli(kalite=1, mizrak=True, kalkan=True, bas=0.0, eller=((0.20, 0.30, 1.02), (0.22, -0.34, 1.30)), egim=0.0):
    """Bizans muhafızı: konik miğfer, zincir enselik, pul zırh, pelerin, mızrak, kalkan. Mesh döner."""
    y = Yapi()
    n = {2: 44, 1: 28, 0: 14}[kalite]
    zirh, cel, al = m_zirh(), m_celik(), m_altin()
    G, B, _ = _govde(y, "bizans", None, egim, eller, kalite, m_boya("salvar2", "#4A2436", 0.85), m_deri("cizme2", "#4A2A18"))
    y.donel([(0.74, 0.235, 0.265), (0.86, 0.205, 0.238), (1.0, 0.172, 0.212), (1.10, 0.170, 0.214), (1.22, 0.184, 0.236), (1.34, 0.178, 0.248),
             (1.42, 0.140, 0.205), (1.47, 0.095, 0.125)], zirh, n=n, M=G)
    halka(y, 0.178, 0.216, 1.0, 0.020, m_deri("kemer", "#6B3A1C"), n=n, m=6, M=G)
    for yy in (1, -1):
        y.kure((0.105, 0.085, 0.095), cel, c=(0, 0.225 * yy, 1.39), nu=10, nv=16, M=G)
    B = B @ rot("Z", bas)
    y.donel([(1.66, 0.128, 0.112), (1.70, 0.126, 0.110), (1.78, 0.116, 0.100), (1.85, 0.090, 0.078), (1.92, 0.048, 0.042), (1.97, 0.016, 0.015), (2.03, 0.007, 0.007)], cel, n=n, M=B, kapak=True)
    halka(y, 0.128, 0.112, 1.665, 0.013, al, n=n, m=8, M=B)
    y.kure(0.018, al, c=(0, 0, 2.03), nu=8, nv=10, M=B)
    th = np.linspace(0.95, TAU - 0.95, max(12, n - 8))
    zz = np.linspace(1.665, 1.42, 7)
    P = np.stack([np.outer(np.linspace(0.122, 0.190, 7), np.cos(th)), np.outer(np.linspace(0.108, 0.205, 7), np.sin(th)), np.repeat(zz[:, None], len(th), 1)], -1)
    y.izgara(P, m_orgu(), M=B, uv=(1, 1))
    pel = np.zeros((10, 22, 3))
    for i, z in enumerate(np.linspace(1.44, 0.30, 10)):
        w = np.linspace(-1, 1, 22)
        g = 0.22 + 0.13 * (i / 9)
        pel[i] = np.stack([-0.14 - 0.10 * (i / 9) ** 0.7 - 0.05 * (1 - w ** 2) + 0.028 * (i / 9) * np.sin(w * 11 + 1), w * g, np.full(22, z)], -1)
    y.izgara(pel, m_kumas(), M=G)
    if mizrak:
        y.boru(np.array([[0.25, -0.36, 0.02], [0.25, -0.36, 1.3], [0.25, -0.36, 2.55]]), 0.017, m_tahta("sap", "#8A5A30", "#4E2C14"), n=8)
        y.donel([(2.52, 0.022, 0.022), (2.58, 0.045, 0.012), (2.66, 0.036, 0.010), (2.86, 0.002, 0.002)], cel, n=10, M=tas(0.25, -0.36, 0))
    if kalkan:
        K = tas(0.27, 0.36, 0.98) @ rot("Z", 0.45) @ rot("Y", math.pi / 2)
        y.donel([(0.10, 0.001, 0.001), (0.085, 0.10, 0.10), (0.05, 0.25, 0.25), (0.0, 0.37, 0.37)], m_boya("kalkan", "#5B1F4E", 0.5), n=n, M=K)
        halka(y, 0.37, 0.37, 0.0, 0.018, al, n=n, m=8, M=K)
        y.kure((0.07, 0.07, 0.05), al, c=(0, 0, 0.10), nu=8, nv=14, M=K)
    return _nesne_mesh(y, "bizansli")


def m_orgu():
    """Zincir örgü (halkalı zırh)."""
    def kur(nt, b, tc):
        v = _dugum(nt, "ShaderNodeTexVoronoi")
        v.inputs["Scale"].default_value = 130
        nt.links.new(tc.outputs["Object"], v.inputs["Vector"])
        nt.links.new(_rampa(nt, v.outputs["Distance"], [(0.15, srgb("#17181B")), (0.42, srgb("#A3A8AF")), (0.65, srgb("#33353A"))]), b.inputs["Base Color"])
        bp = _dugum(nt, "ShaderNodeBump")
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.8, 0.01
        nt.links.new(v.outputs["Distance"], bp.inputs["Height"])
        nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return malzeme("orgu", puruz=0.35, metal=0.9, kur=kur)


def m_saray(ad="saray", zemin="#8E1420", motif="#E3AE45", olcek=(10, 7)):
    """Sultan kaftanı: ipek üstüne sırma şemse motifi (UV ile dizilir)."""
    def kur(nt, b, tc):
        sx = _dugum(nt, "ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["UV"], sx.inputs[0])
        u, v = _mat(nt, "MULTIPLY", sx.outputs[1], olcek[0] * TAU / 2), _mat(nt, "MULTIPLY", sx.outputs[0], olcek[1] * TAU / 2)
        a = _mat(nt, "MULTIPLY", _mat(nt, "SINE", u), _mat(nt, "SINE", v))
        a = _mat(nt, "ABSOLUTE", a)
        ic = _mat(nt, "GREATER_THAN", a, 0.80)
        dis = _mat(nt, "MULTIPLY", _mat(nt, "GREATER_THAN", a, 0.50), _mat(nt, "LESS_THAN", a, 0.64))
        f = _mat(nt, "MAXIMUM", ic, dis)
        nt.links.new(_karisim(nt, f, srgb(zemin), srgb(motif)), b.inputs["Base Color"])
        nt.links.new(_mat(nt, "MULTIPLY", f, 0.85), b.inputs["Metallic"])
        nt.links.new(_mat(nt, "SUBTRACT", 0.55, _mat(nt, "MULTIPLY", f, 0.22)), b.inputs["Roughness"])
    return malzeme(ad, kumas=0.4, kur=kur)


def m_kurk():
    return malzeme("kurk", srgb("#EDE3D0"), 1.0, kumas=1.0, leke=0.45, leke_olcek=22, kabart=(55, 1.0))


def fatih(eller=((0.30, 0.24, 1.02), (0.16, -0.30, 0.96)), egim=0.0, yalniz_v=False):
    """Fatih Sultan Mehmet: sırmalı kaftan, kürk yakalı üstlük, büyük beyaz kavuk, sorguç, kılıç. Mesh döner; pelerin ayrı."""
    y = Yapi()
    n = 64
    ten, al, beyaz = m_ten(), m_altin(), m_kece()
    ic, dis, kurk = m_saray("ic_kaftan", "#7A0F1B", "#E8B44C", (12, 6)), m_saray("dis_kaftan", "#12314F", "#D9A441", (9, 5)), m_kurk()
    for yy in (1, -1):
        y.kure((0.15, 0.06, 0.055), m_deri("sultan_cizme", "#B8860B"), c=(0.09, 0.11 * yy, 0.055), nu=8, nv=14)
    G = tas(0, 0, 0.94) @ rot("Y", egim) @ tas(0, 0, -0.94)
    # iç kaftan
    y.donel([(0.07, 0.27, 0.27, 0.10), (0.30, 0.245, 0.25, 0.08), (0.60, 0.21, 0.225, 0.05), (0.88, 0.175, 0.205, 0.02), (1.0, 0.165, 0.198, 0)],
            ic, n=n, kat=1.0, katn=8, faz=0.4)
    y.donel([(0.97, 0.165, 0.198), (1.08, 0.164, 0.200), (1.20, 0.176, 0.222), (1.31, 0.182, 0.240), (1.39, 0.166, 0.238), (1.45, 0.130, 0.195),
             (1.50, 0.085, 0.110), (1.54, 0.066, 0.070)], ic, n=n, M=G, kapak=True)
    # dış kaftan: önü açık, arkadan sarar
    aci = np.linspace(0.42, TAU - 0.42, 60)
    prof = [(0.05, 0.345, 0.36, .10), (0.28, 0.315, 0.335, .08), (0.55, 0.275, 0.30, .055), (0.82, 0.232, 0.262, .03), (1.0, 0.208, 0.242, .015),
            (1.15, 0.205, 0.246, 0), (1.29, 0.206, 0.262, 0), (1.39, 0.182, 0.258, 0), (1.46, 0.140, 0.205, 0), (1.50, 0.105, 0.135, 0)]
    P = np.array([[[rx * math.cos(t) * (1 + k * math.sin(9 * t)), ry * math.sin(t) * (1 + k * math.sin(9 * t)), z] for t in aci] for z, rx, ry, k in prof])
    y.izgara(P, dis, M=G, uv=(1, 1))
    for j in (0, -1):
        kenar = _ara(P[:, j] * np.array([1.02, 1.0, 1]), 3)
        y.boru(kenar, _dag([0.030, 0.032, 0.034, 0.040, 0.050], len(kenar)), kurk, n=12, M=G)
    P2 = np.array([[0.118 * math.cos(t) - 0.012, 0.152 * math.sin(t), 1.495 + 0.022 * -math.cos(t)] for t in np.linspace(0.62, TAU - 0.62, 30)])
    y.boru(P2, _dag([0.044, 0.056, 0.062, 0.056, 0.044], 30), kurk, n=14, M=G)
    # kemer
    y.donel([(0.985, 0.176, 0.208), (0.99, 0.184, 0.216), (1.045, 0.184, 0.216), (1.05, 0.176, 0.208)], al, n=n, M=G)
    y.kure((0.022, 0.045, 0.038), al, c=(0.188, 0, 1.018), nu=10, nv=16, M=G)
    y.kure((0.016, 0.022, 0.020), malzeme("yakut", srgb("#B00020"), 0.08, kat=1.0), c=(0.204, 0, 1.018), nu=8, nv=12, M=G)
    # kollar
    uc = [_kol(y, (0.0, 0.222 * yy, 1.40), eller[i], dis, ten, 22, G, r=(0.105, 0.100, 0.088, 0.082, 0.085, 0.100), kutup=(-0.35, 0.6 * yy, -0.8), manset=kurk)
          for i, yy in enumerate((1, -1))]
    # baş
    y.boru(np.array([[0, 0, 1.48], [0.004, 0, 1.55], [0.01, 0, 1.62]]), [0.060, 0.056, 0.058], ten, n=18, M=G)
    B = G @ tas(0, 0, 0.035)
    ph = np.linspace(0.001, math.pi - 0.001, 22)
    y.donel([(1.665 + 0.136 * math.cos(p), 0.105 * math.sin(p) * (1 - 0.13 * max(0, -math.cos(p))),
              0.088 * math.sin(p) * (1 - 0.20 * max(0, -math.cos(p)))) for p in ph], ten, n=36, M=B @ tas(0.012, 0, 0))
    sarik(y, (0.0, 0, 1.815), 0.198, 0.118, beyaz, M=B, n=96, sarim=6, derin=0.10)
    # kavuğun dilimli kırmızı tepesi
    th = np.linspace(0, TAU, 72, endpoint=False)
    kv = np.array([[[r * math.cos(t) * (1 + 0.035 * abs(math.sin(8 * t))), r * math.sin(t) * (1 + 0.035 * abs(math.sin(8 * t))), z] for t in th]
                   for z, r in ((1.86, 0.128), (1.94, 0.122), (1.99, 0.100), (2.02, 0.062), (2.035, 0.01))])
    y.izgara(kv, m_boya("kavuk", "#A3121F", 0.8), kv=True, M=B, kapak=True)
    # sorguç
    y.kure((0.020, 0.036, 0.050), al, c=(0.200, 0, 1.83), nu=12, nv=16, M=B)
    y.kure((0.014, 0.020, 0.024), malzeme("yakut", srgb("#B00020"), 0.08, kat=1.0), c=(0.217, 0, 1.83), nu=8, nv=12, M=B)
    for k, (dx, dy) in enumerate(((0, 0), (-0.02, 0.028), (-0.02, -0.028), (-0.04, 0.05), (-0.04, -0.05))):
        yol = _ara([(0.20, 0, 1.87), (0.205 + dx * 0.4, dy * 0.4, 1.97), (0.195 + dx, dy, 2.07), (0.150 + dx, dy * 1.5, 2.15 - 0.012 * k)], 5)
        y.boru(yol, _dag([0.005, 0.016, 0.022, 0.016, 0.002], len(yol)), beyaz, n=8, M=B, basik=0.4)
    if yalniz_v:
        return np.concatenate(y.V).astype(np.float32), uc
    return y.mesh("fatih", 60), uc


def kilic(uz=0.92):
    """Eğri Türk kılıcı: kabza orijinde, namlu +Z yönünde, sırtı -X'e kıvrılır."""
    y = Yapi()
    cel, al = m_celik(), m_altin()
    t = np.linspace(0, 1, 26)
    egri = np.stack([-0.17 * t ** 2.1, np.zeros(26), 0.10 + uz * t], -1)
    gen = np.where(t < 0.68, 0.021 + 0.002 * t, 0.021 + 0.012 * np.sin((t - 0.68) / 0.32 * math.pi)) * np.clip((1 - t) / 0.10, 0.02, 1)
    T = np.gradient(egri, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = np.stack([T[:, 2], np.zeros(26), -T[:, 0]], -1)
    kes = np.array([[1, 0], [0.2, 1], [-1, 0.55], [-1, -0.55], [0.2, -1]])
    P = egri[:, None] + gen[:, None, None] * kes[None, :, :1] * N[:, None] + 0.0035 * kes[None, :, 1:] * np.array([0, 1.0, 0])
    y.izgara(P, cel, kv=True, kapak=True)
    y.boru(np.array([[-0.10, 0, 0.09], [0, 0, 0.095], [0.10, 0, 0.09]]), [0.012, 0.018, 0.012], al, n=10)
    y.boru(_ara([(0, 0, 0.09), (0.004, 0, 0.0), (0.0, 0, -0.06), (0.03, 0, -0.10)], 4), 0.019, m_deri("kabza", "#2A1410"), n=12)
    y.kure(0.026, al, c=(0.034, 0, -0.105), nu=8, nv=12)
    return y.mesh("kilic", 35)


# ---------------------------------------------------------------- kumaş (pelerin, bayrak, yelken)
class Kumas:
    """Her karede köşeleri yeniden hesaplanan ızgara kumaş."""

    def __init__(self, ad, fn, nu, nv, mat, kalin=0.0):
        u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij")
        self.u, self.v, self.fn = u, v, fn
        y = Yapi()
        y.izgara(fn(u, v, 0.0), mat)
        self.o = y.nesne(ad, 0)
        self.o.data.shade_smooth()
        if kalin:
            s = self.o.modifiers.new("k", "SOLIDIFY")
            s.thickness = kalin

    def ayarla(self, t):
        self.o.data.vertices.foreach_set("co", self.fn(self.u, self.v, t).astype(np.float32).ravel())
        self.o.data.update()


def bayrak(ad, boy=2.4, en=1.55, faz=0.0, guc=1.0, mat=None):
    """Direğe x=0'da bağlı, +X'e uçan bayrak. u: direkten uca, v: aşağıdan yukarı."""
    def fn(u, v, t):
        a = guc * u ** 0.85
        d = 0.22 * a * np.sin(u * 7.0 - t * 6.2 + v * 1.1 + faz) + 0.10 * a * np.sin(u * 13 - t * 9.1 + v * 2.3 + faz * 2)
        return np.stack([boy * u * (0.955 + 0.02 * np.sin(t * 5 + faz)), d, en * (v - 0.5) - 0.20 * u ** 1.6 + 0.05 * np.sin(u * 5 - t * 4 + faz) * u], -1)
    return Kumas(ad, fn, 34, 18, mat or m_bayrak())


def pelerin(ad, renk, boy=1.36, gen=0.27, acil=0.45, ruz=0.55, faz=0.0):
    """Omuzdan (x≈-0.13, z≈1.46) sarkıp arkaya savrulan pelerin."""
    def fn(u, v, t):   # u: yukarıdan aşağı, v: soldan sağa
        w = 2 * v - 1
        g = gen + acil * u ** 1.1 * 0.75
        geri = 0.10 + ruz * u ** 1.5 * (0.85 + 0.15 * np.sin(t * 2.3 + faz))
        kiv = (0.035 + 0.075 * u) * np.sin(w * 9.5 + t * 3.1 - u * 5.0 + faz) * u ** 0.6 + 0.05 * u * np.sin(w * 4 - t * 4.4 + u * 6 + faz)
        x = -0.12 - geri + 0.16 * w ** 2 * (1 - 0.8 * u) + kiv
        y = w * g + 0.05 * u * np.sin(t * 2.7 + u * 4 + faz)
        z = 1.455 - boy * (u - 0.16 * ruz * u ** 2.2) - 0.05 * w ** 2 * (1 - u) + 0.05 * u ** 2 * np.sin(t * 3.7 + w * 2 + faz)
        return np.stack([x, y, z], -1)
    k = Kumas(ad, fn, 40, 44, m_kumas(), kalin=0.012)
    k.o.color = srgb(renk)
    return k


# ---------------------------------------------------------------- kadırga
class Kadirga:
    """Osmanlı kadırgası. Yerel eksen: pruva +X, omurga z=0. 'kok' boş nesnesi taşınır."""
    BOY = 22.0

    def __init__(self, ad="kadirga", kalite=2, yelken_aci=0.55, kizak=True, kurek=True, renk="#B3202A", faz=0.0, sus=True):
        self.faz, self.kurek_var = faz, kurek
        self.kok = ekle(bpy.data.objects.new(ad, None))
        self.kalite = kalite
        self._govde(kalite, kizak, renk, sus)
        self._direk(yelken_aci, kalite)
        if kurek:
            self._kurekler()

    @classmethod
    def gen(c, s):
        s = np.asarray(s, float)
        return 2.35 * np.where(s > 0.45, 1 - np.clip((s - 0.45) / 0.55, 0, 1) ** 2.7, 1 - 0.46 * np.clip((0.45 - s) / 0.45, 0, 1) ** 2.2) + 0.03

    @classmethod
    def kupeste(c, s):
        s = np.asarray(s, float)
        return 2.15 + 1.25 * np.clip((s - 0.5) / 0.5, 0, 1) ** 2.2 + 1.55 * np.clip((0.42 - s) / 0.42, 0, 1) ** 2.0

    @classmethod
    def omurga(c, s):
        s = np.asarray(s, float)
        return 2.1 * np.clip((s - 0.80) / 0.20, 0, 1) ** 2 + 1.3 * np.clip((0.13 - s) / 0.13, 0, 1) ** 2

    def _x(self, s):
        return (np.asarray(s, float) - 0.5) * self.BOY

    def _bagla(self, o):
        o.parent = self.kok
        return o

    def _govde(self, kalite, kizak, renk, sus):
        y = Yapi()
        ns, nv = (72, 40) if kalite == 2 else (36, 18)
        kapl, bant, al, koyu = m_tahta("kaplama", "#A8703E", "#6B4020", serit=11), m_boya("bant", renk, 0.5), m_altin(), m_tahta("koyu_tahta", "#7A4A26", "#3A2010")
        s = np.linspace(0, 1, ns)
        B, G, K = self.gen(s), self.kupeste(s), self.omurga(s)

        def kesit(v, ofs=0.0):
            f = np.abs(v) * math.pi / 2
            yy = np.sign(v) * np.outer(B - ofs, np.sin(f) ** 0.72)
            zz = K[:, None] + np.outer(G - K, (1 - np.cos(f) ** 1.15) * 0.9 + 0.1 * np.abs(v))
            return np.stack([np.repeat(self._x(s)[:, None], len(v), 1), yy, zz], -1)
        for yon in (1, -1):
            y.izgara(kesit(yon * np.linspace(0, 0.80, nv)), kapl)
            y.izgara(kesit(yon * np.linspace(0.80, 1.0, 6)), bant)
            y.izgara(kesit(yon * np.linspace(0.55, 1.0, 6), 0.10), koyu)
            for v, r, m in ((0.80, 0.06, al if sus else koyu), (0.62, 0.06, koyu), (1.0, 0.085, koyu)):
                y.boru(kesit(np.array([yon * v]))[:, 0], r, m, n=8)
        # güverte
        d = np.linspace(-1, 1, 9)
        y.izgara(np.stack([np.repeat(self._x(s)[:, None], 9, 1), np.outer(B - 0.12, d) * 0.97, np.repeat((G - 0.62)[:, None], 9, 1)], -1), m_tahta("guverte", "#C08D55", "#8A5A30", serit=16))
        # kıç aynası
        y.izgara(np.stack([np.full((2, 9), self._x(0)), np.stack([d * B[0], d * B[0]]), np.stack([K[0] + (G[0] - K[0]) * np.abs(d) ** 2.4, np.full(9, G[0])])], -1), bant)
        # omurga ve pruva mahmuzu
        y.boru(np.stack([self._x(s), 0 * s, K - 0.05], -1), 0.12, koyu, n=8)
        zx = self._x(1)
        y.boru(_ara([(zx - 1.6, 0, 2.55), (zx + 0.6, 0, 2.75), (zx + 3.0, 0, 3.05)], 6), _dag([0.20, 0.15, 0.07], 13), koyu, n=12)
        y.donel([(0, 0.075, 0.075), (0.12, 0.10, 0.10), (0.5, 0.012, 0.012)], al, n=14, M=tas(zx + 2.95, 0, 3.045) @ rot("Y", math.pi / 2 - 0.13))
        # apostis (kürek kirişi)
        for yon in (1, -1):
            ss = np.linspace(0.16, 0.86, 20)
            ky = np.minimum(self.gen(ss) + 0.55, 2.85)
            y.boru(np.stack([self._x(ss), yon * ky, np.full(20, 2.32)], -1), 0.07, koyu, n=8)
            for a in np.linspace(0.18, 0.84, 10 if kalite == 2 else 5):
                y.boru(np.array([[self._x(a), yon * (self.gen(a) - 0.1), self.kupeste(a) - 0.05], [self._x(a), yon * min(self.gen(a) + 0.55, 2.85), 2.32]]), 0.05, koyu, n=6)
            if sus:
                for a in np.linspace(0.20, 0.82, 13):    # küpeştede kalkanlar
                    M = tas(self._x(a), yon * (self.gen(a) + 0.09), self.kupeste(a) + 0.16) @ rot("X", -yon * math.pi / 2)
                    y.donel([(0.09, 0.001, 0.001), (0.06, 0.16, 0.16), (0.0, 0.31, 0.31)], m_boya("kalkan_k" if int(a * 100) % 2 else "kalkan_y", "#A8202A" if int(a * 100) % 2 else "#1F5B46", 0.5), n=18, M=M)
                    halka(y, 0.31, 0.31, 0.0, 0.018, al, n=18, m=6, M=M)
                    y.kure((0.06, 0.06, 0.05), al, c=(0, 0, 0.09), nu=6, nv=10, M=M)
        # kıç köşkü: kemerli tente
        x0, x1 = self._x(0.02), self._x(0.21)
        th = np.linspace(0, math.pi, 17)
        for k, x in enumerate(np.linspace(x0, x1, 4)):
            y.boru(np.stack([np.full(17, x), 1.45 * np.cos(th), 3.35 + 1.75 * np.sin(th)], -1), 0.05, al if sus else koyu, n=8)
        for i in range(8):
            u = np.linspace(x0 + (x1 - x0) * i / 8, x0 + (x1 - x0) * (i + 1) / 8, 3)
            P = np.stack([np.repeat(u[:, None], 17, 1), np.tile(1.50 * np.cos(th), (3, 1)), np.tile(3.38 + 1.80 * np.sin(th), (3, 1))], -1)
            y.izgara(P[:, 2:-2], m_boya("tente_a", "#B3202A", 0.8) if i % 2 else m_boya("tente_b", "#EFE2C4", 0.8))
        y.boru(_ara([(x0 + 0.2, 0, 3.2), (x0 - 0.7, 0, 4.2), (x0 - 0.9, 0, 5.3), (x0 - 0.35, 0, 6.0)], 6), _dag([0.16, 0.12, 0.09, 0.05], 19), koyu, n=10)
        y.kure((0.20, 0.20, 0.27), malzeme("fener", srgb("#FFC46B"), 0.3, isima=6.0), c=(x0 - 0.30, 0, 6.05), nu=10, nv=14)
        halka(y, 0.17, 0.17, 6.28, 0.04, al, n=16, m=6, M=tas(x0 - 0.30, 0, 0))
        if kizak:
            agac = m_tahta("kizak", "#8A5A30", "#4A2A14")
            for yon in (1, -1):
                y.kutu((-8.2, yon * 1.05 - 0.17, -0.42), (8.0, yon * 1.05 + 0.17, -0.08), agac, 0.04)
                for x in np.linspace(-6.8, 6.6, 7):
                    y.boru(np.array([[x, yon * 1.05, -0.2], [x, yon * 1.75, 0.95]]), 0.09, agac, n=8)
            for x in np.linspace(-7.4, 7.2, 8):
                y.kutu((x - 0.13, -1.7, -0.22), (x + 0.13, 1.7, 0.0), agac, 0.03)
        self.govde = self._bagla(y.nesne("govde", 40))

    def _direk(self, aci, kalite):
        y = Yapi()
        koyu, al = m_tahta("koyu_tahta"), m_altin()
        xm, zt = self._x(0.56), 14.2
        y.boru(np.array([[xm, 0, 1.2], [xm, 0, 8], [xm, 0, zt]]), [0.20, 0.17, 0.10], koyu, n=12)
        y.donel([(zt, 0.13, 0.13), (zt + 0.10, 0.17, 0.17), (zt + 0.25, 0.05, 0.05), (zt + 0.5, 0.02, 0.02)], al, n=14, M=tas(xm, 0, 0))
        if kalite == 2:
            for yon in (1, -1):
                for a in (0.40, 0.46, 0.66, 0.72):
                    y.boru(np.array([[xm, 0, zt - 0.8], [self._x(a), yon * self.gen(a), self.kupeste(a)]]), 0.022, m_halat(), n=5)
        y.boru(np.array([[xm, 0, zt - 0.5], [self._x(0.985), 0, 3.3]]), 0.022, m_halat(), n=5)
        # sereni direğe göre döndür
        S = tas(xm, 0, 0) @ rot("Z", aci) @ tas(-xm, 0, 0)
        A, C, D = np.array([xm + 7.6, 0.18, 4.7]), np.array([xm - 5.6, 0.18, 16.0]), np.array([xm - 5.9, 0.18, 4.6])
        y.boru(np.array([A + (A - C) * 0.03, (A + C) / 2, C + (C - A) * 0.05]), [0.07, 0.14, 0.05], koyu, n=10, M=S)
        self.direk = self._bagla(y.nesne("direk", 40))
        R, tt = S[:3, :3].T, S[:3, 3]

        def yelken(u, v, t):   # u: seren boyunca, v: serenden etege
            Y = A + u[..., None] * (C - A)
            E = A + u[..., None] * (D - A)
            P = Y + v[..., None] * (E - Y)
            sis = np.sin(np.pi * np.clip(v, 0, 1)) ** 0.8 * np.sin(np.pi * np.clip(u * 0.92 + 0.08, 0, 1)) ** 0.7
            P[..., 1] += 2.1 * sis * (1 + 0.05 * np.sin(t * 1.7 + self.faz)) + 0.10 * np.sin(u * 14 - t * 5 + v * 4 + self.faz) * u * v
            return P @ R + tt
        self.yelken = Kumas("yelken", yelken, 40, 26, m_yelken())
        self._bagla(self.yelken.o)
        self.flama = bayrak("flama", 3.4, 1.35, self.faz)
        self.flama.o.location = (xm, 0, zt - 0.35)
        self.flama.o.rotation_euler = (0, 0, math.pi * 0.86)
        self._bagla(self.flama.o)
        self.kic = bayrak("kic_bayrak", 2.6, 1.7, self.faz + 2)
        self.kic.o.location = (self._x(0.0) - 0.2, 0, 7.4)
        self.kic.o.rotation_euler = (0, 0, math.pi * 0.9)
        self._bagla(self.kic.o)
        d = Yapi()
        d.boru(np.array([[self._x(0) - 0.2, 0, 3.0], [self._x(0) - 0.2, 0, 8.4]]), 0.05, koyu, n=8)
        d.kure(0.10, al, c=(self._x(0) - 0.2, 0, 8.45), nu=8, nv=12)
        self._bagla(d.nesne("kic_direk", 40))

    def _kurekler(self):
        self.kx = self._x(np.linspace(0.20, 0.82, 14))
        self.kurek = self._bagla(self._kurek_mesh(0.0).nesne("kurek", 40))

    def _kurek_mesh(self, t):
        y = Yapi()
        m = m_tahta("kurek", "#C79A62", "#8A5C30")
        a = 0.32 * math.sin(t * 2.6 + self.faz)
        k = 0.20 + 0.13 * math.cos(t * 2.6 + self.faz)
        for x in self.kx:
            for yon in (1, -1):
                d = np.array([math.sin(a), yon * math.cos(a) * math.cos(k), math.sin(k)])
                p = np.array([x, yon * 2.75, 2.42])
                y.boru(np.array([p - d * 1.6, p + d * 2.4, p + d * 4.4]), [0.045, 0.038, 0.032], m, n=6)
                y.boru(np.array([p + d * 4.3, p + d * 4.6, p + d * 5.4, p + d * 5.5]), [0.03, 0.10, 0.12, 0.05], m, n=8, basik=0.25)
        return y

    def guncelle(self, t):
        for k in (self.yelken, self.flama, self.kic):
            k.ayarla(t)
        if self.kurek_var:
            y = self._kurek_mesh(t)
            self.kurek.data.vertices.foreach_set("co", np.concatenate(y.V).astype(np.float32).ravel())
            self.kurek.data.update()

    def kopya(self, ad="gemi"):
        """Aynı mesh'leri paylaşan kopya (uzak gemiler için)."""
        k = ekle(bpy.data.objects.new(ad, None))
        for c in self.kok.children:
            o = ekle(c.copy())
            o.parent = k
        return k


# ---------------------------------------------------------------- zincir, kütük, sur, şehir
def zincir_halkasi():
    y = Yapi()
    R, D, r = 0.34, 0.30, 0.125
    a = np.linspace(-math.pi / 2, math.pi / 2, 13)
    P = np.concatenate([np.stack([D + R * np.cos(a), R * np.sin(a)], -1), np.stack([-D - R * np.cos(a), -R * np.sin(a)], -1)])
    P = np.concatenate([P, np.zeros((len(P), 1))], 1)
    k, m = len(P), 14
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = np.stack([T[:, 1], -T[:, 0], np.zeros(k)], -1)
    ph = np.linspace(0, TAU, m, endpoint=False)
    G = P[:, None] + r * (np.cos(ph)[None, :, None] * N[:, None] + np.sin(ph)[None, :, None] * np.array([0, 0, 1.0]))
    y.izgara(G, m_demir(), ku=True, kv=True)
    return y.mesh("halka", 60)


def tug(boy=3.0):
    """Tuğ: ucunda altın top ve hilal, altında at kılı püskül olan sancak direği."""
    y = Yapi()
    al = m_altin()
    y.boru(np.array([[0, 0, 0], [0, 0, boy / 2], [0, 0, boy]]), 0.022, m_boya("tug_sap", "#8E1420", 0.5), n=10)
    y.kure((0.075, 0.075, 0.085), al, c=(0, 0, boy + 0.04), nu=10, nv=16)
    a = np.linspace(-0.62 * math.pi, 0.62 * math.pi, 18) + math.pi * 1.5
    y.boru(np.stack([0 * a, 0.11 * np.cos(a), boy + 0.27 + 0.11 * np.sin(a)], -1), 0.004 + 0.018 * np.sin(np.linspace(0, math.pi, 18)), al, n=8)
    for z, r, renk in ((boy - 0.10, 0.10, "#7A0F1B"), (boy - 0.52, 0.085, "#1B1512")):
        halka(y, 0.03, 0.03, z, 0.022, al, n=16, m=6)
        y.donel([(z - 0.02, 0.028, 0.028, 0), (z - 0.10, r * 0.75, r * 0.75, .10), (z - 0.26, r, r, .18), (z - 0.44, r * 0.8, r * 0.8, .30), (z - 0.52, r * 0.35, r * 0.35, .4)],
                malzeme("kil" + renk, srgb(renk), 0.75, leke=0.4, leke_olcek=30), n=40, katn=13, kat=1.0, kapak=True)
    return y.mesh("tug", 50)


def cadir(renk="#B3202A", serit="#E3AE45", r=2.6, h=1.9):
    """Koni çatılı Osmanlı çadırı: şeritli etek, altın alem."""
    y = Yapi()
    d, s, al = m_boya("cadir" + renk, renk, 0.9), m_boya("cadir_serit" + serit, serit, 0.8), m_altin()
    y.donel([(-0.6, r, r, .03), (h, r * 0.96, r * 0.96, .03)], d, n=36, katn=12, kat=1.0)
    y.donel([(h - 0.34, r * 1.10, r * 1.10, .05), (h + 0.02, r * 1.06, r * 1.06, .02)], s, n=36, katn=12, kat=1.0)
    y.donel([(h, r * 1.08, r * 1.08), (h + 0.75, r * 0.62, r * 0.62), (h + 1.9, r * 0.05, r * 0.05)], d, n=36)
    y.kure(0.13, al, c=(0, 0, h + 1.98), nu=8, nv=12)
    y.boru(np.array([[0, 0, h + 1.9], [0, 0, h + 2.2], [0, 0, h + 2.55]]), [0.03, 0.025, 0.008], al, n=8)
    return y.mesh("cadir", 40)


def zincir(yol_fn, adet, olcek=1.0):
    """yol_fn(s) 0-1 → nokta. Halkalar sırayla 90° dönük dizilir."""
    from mathutils import Matrix, Vector
    me = zincir_halkasi()
    s = np.linspace(0, 1, adet + 1)
    P = np.array([yol_fn(x) for x in s])
    os_ = []
    for i in range(adet):
        a, b = Vector(P[i]), Vector(P[i + 1])
        o = ekle(bpy.data.objects.new("halka", me))
        q = (b - a).to_track_quat("X", "Z")
        o.matrix_world = Matrix.Translation((a + b) / 2) @ q.to_matrix().to_4x4() @ Matrix.Rotation(math.pi / 2 * (i % 2) + 0.25, 4, "X") @ Matrix.Scale(olcek, 4)
        os_.append(o)
    return os_


def kutuk(uz=6.2, r=0.135):
    y = Yapi()
    m = m_tahta("yagli_kutuk", "#8F5E35", "#3E2412", puruz=0.45, yag=0.45, eksen=1)
    uc = malzeme("kutuk_uc", srgb("#D9B27C"), 0.7, leke=0.3, leke_olcek=12)
    t = np.linspace(-uz / 2, uz / 2, 24)
    rr = r * (1 + 0.05 * np.sin(t * 2.3) + 0.03 * np.sin(t * 5.1))
    y.boru(np.stack([0 * t, t, 0 * t], -1), rr, m, n=20)
    for yy in (-1, 1):
        y.donel([(0, r * 0.97, r * 0.97), (0.012, r * 0.5, r * 0.5), (0.013, 0.001, 0.001)], uc, n=20, M=tas(0, yy * uz / 2, 0) @ rot("X", -yy * math.pi / 2))
    return y.mesh("kutuk", 50)


def _mazgal(y, m, x0, x1, yy, z, kal=0.7, gen=1.0, bos=0.85, yuk=1.25, eksen="x"):
    n = max(1, int((x1 - x0 + bos) / (gen + bos)))
    adim = (x1 - x0 + bos) / n
    for i in range(n):
        a = x0 + i * adim
        p, q = (a, yy - kal / 2, z), (a + adim - bos, yy + kal / 2, z + yuk)
        if eksen == "y":
            p, q = (p[1], p[0], p[2]), (q[1], q[0], q[2])
        y.kutu(p, q, m, 0.05)


def sur_duvari(uz=120, yuk=9.0, kal=3.2, ara=24.0, kule=(8.5, 15.0), kapi=False):
    """X boyunca uzanan sur, dış yüzü -Y'ye bakar. Mesh döner."""
    y = Yapi()
    m = m_sur()
    y.kutu((-uz / 2, 0, -3), (uz / 2, kal, yuk), m, 0.08)
    _mazgal(y, m, -uz / 2, uz / 2, 0.4, yuk)
    y.kutu((-uz / 2, -0.15, yuk - 0.45), (uz / 2, 0.0, yuk - 0.05), m, 0.05)
    g, h = kule
    for x in np.arange(-uz / 2 + ara / 2, uz / 2, ara):
        y.kutu((x - g / 2, -g * 0.55, -3), (x + g / 2, g * 0.45, h - 0.2), m, 0.10)   # üst yüz, tacın üst yüzüyle çakışmasın
        y.kutu((x - g / 2 - 0.25, -g * 0.55 - 0.25, h - 0.5), (x + g / 2 + 0.25, g * 0.45 + 0.25, h), m, 0.06)
        for yy in (-g * 0.55 + 0.3, g * 0.45 - 0.3):
            _mazgal(y, m, x - g / 2, x + g / 2, yy, h, eksen="x")
        for xx in (x - g / 2 + 0.3, x + g / 2 - 0.3):
            _mazgal(y, m, -g * 0.55, g * 0.45, xx, h, eksen="y")
        kar = malzeme("karanlik", srgb("#120D08"), 1.0)
        for zz in (h * 0.45, h * 0.72):
            for dx in (-1.7, 1.7):
                y.kutu((x + dx - 0.28, -g * 0.55 - 0.03, zz), (x + dx + 0.28, -g * 0.55 + 0.1, zz + 1.3), kar, 0.01)
    return y.mesh("sur", 30)


def ayasofya():
    y = Yapi()
    d, kur, pen = m_boya("ayasofya", "#C9997A", 0.9), m_boya("kursun", "#7F8D99", 0.55), malzeme("karanlik", srgb("#120D08"), 1.0)
    y.kutu((-22, -20, 0), (22, 20, 19), d, 0.3)
    y.kutu((-16, -16, 19), (16, 16, 27), d, 0.3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            y.kutu((sx * 17 - 3, sy * 18 - 4, 0), (sx * 17 + 3, sy * 18 + 4, 29), d, 0.3)
    ph = np.linspace(0, math.pi / 2, 14)
    y.donel([(27, 16.4, 16.4), (31, 16.4, 16.4)], d, n=48)
    y.donel([(31 + 11.5 * math.sin(p), 16.6 * math.cos(p) + 0.01, 16.6 * math.cos(p) + 0.01) for p in ph], kur, n=48, kapak=True)
    for i in range(24):
        a = TAU * i / 24
        y.kutu((-0.7, -0.4, 27.8), (0.7, 0.4, 30.4), pen, 0.05, M=rot("Z", a) @ tas(16.2, 0, 0) @ rot("Z", math.pi / 2))
    for sx in (-1, 1):
        y.donel([(17 + 11.0 * math.sin(p), 14 * math.cos(p) + 0.01, 14 * math.cos(p) + 0.01) for p in ph], kur, n=40, M=tas(sx * 17, 0, 2))
    y.kure(0.8, m_altin(), c=(0, 0, 43.4))
    return y.mesh("ayasofya", 40)


def galata():
    y = Yapi()
    m, kur, kar = m_sur(), m_boya("kulah", "#6E7E8C", 0.6), malzeme("karanlik", srgb("#120D08"), 1.0)
    y.donel([(-2, 8.6, 8.6), (30, 8.0, 8.0), (30.2, 8.9, 8.9), (31.5, 8.9, 8.9), (31.6, 7.6, 7.6), (39, 7.6, 7.6), (39.2, 8.6, 8.6), (40, 8.6, 8.6)], m, n=40)
    y.donel([(40, 8.9, 8.9), (55, 0.4, 0.4), (58, 0.05, 0.05)], kur, n=40)
    for i in range(14):
        a = TAU * i / 14
        y.kutu((7.3, -0.7, 33), (7.75, 0.7, 37), kar, 0.05, M=rot("Z", a))
    return y.mesh("galata", 35)


def evler(rng, n, xr, yr, z_fn):
    """Kiremit çatılı evler, tek mesh."""
    y = Yapi()
    duv = [m_boya(f"ev{i}", r, 0.9) for i, r in enumerate(("#E3D2B0", "#D2B48A", "#C9A27A", "#E8DCC4"))]
    cat, kar = m_boya("kiremit", "#A9502F", 0.85), malzeme("karanlik", srgb("#120D08"), 1.0)
    for i in range(n):
        x, yy = rng.uniform(*xr), rng.uniform(*yr)
        g, d, h = rng.uniform(5, 9), rng.uniform(5, 8), rng.uniform(4, 9)
        M = tas(x, yy, z_fn(x, yy)) @ rot("Z", rng.uniform(-0.35, 0.35) + (math.pi / 2 if rng.random() < 0.4 else 0))
        y.kutu((-g / 2, -d / 2, -4), (g / 2, d / 2, h), duv[i % 4], 0.05, M=M)
        c, o = h + rng.uniform(1.4, 2.4), 0.5
        V = [(-g / 2 - o, -d / 2 - o, h), (g / 2 + o, -d / 2 - o, h), (g / 2 + o, d / 2 + o, h), (-g / 2 - o, d / 2 + o, h), (-g / 2 + d * 0.3, 0, c), (g / 2 - d * 0.3, 0, c)]
        y.ucgen(V, [(0, 1, 5), (0, 5, 4), (1, 2, 5), (2, 3, 4), (2, 4, 5), (3, 0, 4)], cat, M=M)
        for k in range(3):
            xx = -g / 2 + g * (k + 0.75) / 3.5
            y.kutu((xx, -d / 2 - 0.03, h * 0.45), (xx + 0.8, -d / 2 + 0.1, h * 0.45 + 1.3), kar, 0.02, M=M)
    return y.nesne("evler", 0)


# ---------------------------------------------------------------- bitki
def m_yaprak(ad, r1, r2):
    def kur(nt, b, tc):
        geo = _dugum(nt, "ShaderNodeNewGeometry")
        nt.links.new(_karisim(nt, geo.outputs["Random Per Island"], srgb(r1), srgb(r2)), b.inputs["Base Color"])
    return malzeme(ad, puruz=0.75, saydam=0.35, kur=kur)


def _yapraklar(y, rng, C, boy, mat):
    n = len(C)
    a, b = rng.normal(size=(n, 3)), rng.normal(size=(n, 3))
    a /= np.linalg.norm(a, axis=1, keepdims=True)
    b -= a * (a * b).sum(1, keepdims=True)
    b /= np.linalg.norm(b, axis=1, keepdims=True)
    s = boy * rng.uniform(0.6, 1.3, (n, 1))
    V = np.stack([C - a * s, C + b * s * 0.55, C + a * s, C - b * s * 0.55], 1).reshape(-1, 3)
    i = np.arange(n) * 4
    y.ucgen(V, np.concatenate([np.stack([i, i + 1, i + 2], -1), np.stack([i, i + 2, i + 3], -1)]), mat)


def agac(rng, tur="erguvan"):
    y = Yapi()
    govde = m_deri("agac_govde", "#4B3220")
    if tur == "servi":
        n = 5200
        t = rng.random(n) ** 0.85
        r = 1.15 * np.sin(np.pi * np.clip(t * 0.93 + 0.05, 0, 1)) ** 0.75 * (1 - 0.45 * t) * rng.random(n) ** 0.25
        a = rng.random(n) * TAU
        _yapraklar(y, rng, np.stack([r * np.cos(a), r * np.sin(a), 0.6 + 10.5 * t], -1), 0.24, m_yaprak("servi", "#1F3D22", "#3B5E2C"))
        y.boru(np.array([[0, 0, -0.5], [0, 0, 2]]), [0.2, 0.15], govde, n=8)
    else:
        for k in range(4):
            a = TAU * k / 4 + rng.uniform(-.3, .3)
            y.boru(_ara([(0, 0, -0.4), (0.15 * math.cos(a), 0.15 * math.sin(a), 1.3), (1.1 * math.cos(a), 1.1 * math.sin(a), 2.9)], 5), _dag([0.22, 0.15, 0.05], 11), govde, n=8)
        C = []
        for k in range(9):
            a, rr = rng.random() * TAU, rng.uniform(0.3, 1.9)
            m = 520
            v = rng.normal(size=(m, 3))
            v /= np.linalg.norm(v, axis=1, keepdims=True)
            C.append(np.array([rr * math.cos(a), rr * math.sin(a), rng.uniform(2.6, 4.3)]) + v * rng.uniform(0.9, 1.3) * rng.random((m, 1)) ** 0.3 * [1, 1, 0.75])
        r1, r2 = {"erguvan": ("#C2458E", "#E58BC0"), "cinar": ("#4F7A2A", "#8CA63C")}[tur]
        _yapraklar(y, rng, np.concatenate(C), 0.20, m_yaprak(tur, r1, r2))
    return y.mesh(tur, 40)


def cimen(rng, P, boy=0.22):
    """P (n,3) köklerinde çim demetleri, tek mesh."""
    n, k = len(P), 5
    kok = np.repeat(P, k, 0) + np.concatenate([rng.normal(0, 0.07, (n * k, 2)), np.zeros((n * k, 1))], 1)
    a = rng.random(n * k) * TAU
    h = boy * rng.uniform(0.5, 1.35, n * k)
    d = np.stack([np.cos(a), np.sin(a), 0 * a], -1)
    e = np.stack([-np.sin(a), np.cos(a), 0 * a], -1) * 0.011
    up = np.array([0, 0, 1.0])
    o = kok + up * h[:, None] * 0.55 + d * h[:, None] * 0.12
    u = kok + up * h[:, None] * 0.98 + d * h[:, None] * 0.42
    V = np.stack([kok - e, kok + e, o + e * 0.7, o - e * 0.7, u], 1).reshape(-1, 3)
    i = np.arange(n * k) * 5
    y = Yapi()
    y.ucgen(V, np.concatenate([np.stack([i, i + 1, i + 2], -1), np.stack([i, i + 2, i + 3], -1), np.stack([i + 3, i + 2, i + 4], -1)]), m_yaprak("ot", "#5E7D27", "#A8AE4E"))
    return y.nesne("cimen", 0)


def laleler(rng, P):
    y = Yapi()
    sap, tac = m_yaprak("ot", "#5E7D27", "#A8AE4E"), m_yaprak("lale", "#C1121F", "#F0532D")
    for p in P:
        h = rng.uniform(0.20, 0.34)
        M = tas(*p) @ rot("X", rng.normal(0, 0.12)) @ rot("Y", rng.normal(0, 0.12))
        y.boru(np.array([[0, 0, 0], [0, 0, h]]), 0.006, sap, n=4, M=M)
        y.donel([(h - 0.01, 0.008, 0.008), (h + 0.02, 0.030, 0.030), (h + 0.055, 0.032, 0.032), (h + 0.085, 0.020, 0.020)], tac, n=7, M=M)
    return y.nesne("laleler", 0)
