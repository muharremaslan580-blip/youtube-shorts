"""3D sahne parçaları (Blender'ın Python modülü bpy ile): asker, kadırga, zincir, sur, tepe, deniz, gökyüzü.

Her şey koddan üretilir, dışarıdan model ya da görsel alınmaz. Birim metre, ileri yön +X, yukarı +Z.
"""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

TAU = 2 * math.pi
MAT = {}


# ---------------------------------------------------------------- temel
def temizle():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MAT.clear()


def ekle(o, koleksiyon=None):
    (koleksiyon or bpy.context.scene.collection).objects.link(o)
    return o


def srgb(h, a=1.0):
    """'#RRGGBB' → doğrusal renk (r,g,b,a)"""
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (a,)


def rot(eksen, aci):
    return np.array(Matrix.Rotation(aci, 4, eksen))


def tas(x=0, y=0, z=0):
    return np.array(Matrix.Translation((x, y, z)))


class Yapi:
    """Parçaları (ızgara, boru, küre, kutu) tek mesh'te toplar; malzeme ve UV taşır."""

    def __init__(self):
        self.V, self.F4, self.F3, self.M4, self.M3, self.U4, self.U3 = [], [], [], [], [], [], []
        self.n, self.mats = 0, []

    def slot(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def izgara(self, P, mat, ku=False, kv=False, M=None, uv=(1, 1), kapak=False):
        """P (nu,nv,3). ku/kv: o yönde kapalı halka. kapak: u uçlarını yelpazeyle kapat."""
        P = np.asarray(P, dtype=np.float64)
        nu, nv, _ = P.shape
        V = P.reshape(-1, 3)
        if M is not None:
            V = V @ M[:3, :3].T + M[:3, 3]
        U, W = np.meshgrid(np.arange(nu if ku else nu - 1), np.arange(nv if kv else nv - 1), indexing="ij")
        U, W = U.ravel(), W.ravel()
        a, b = U * nv + W, ((U + 1) % nu) * nv + W
        c, d = ((U + 1) % nu) * nv + (W + 1) % nv, U * nv + (W + 1) % nv
        F = np.stack([a, b, c, d], -1) + self.n
        du, dv = nu if ku else nu - 1, nv if kv else nv - 1
        uvf = np.stack([np.stack([U, W], -1), np.stack([U + 1, W], -1), np.stack([U + 1, W + 1], -1),
                        np.stack([U, W + 1], -1)], 1) / np.array([du, dv]) * np.array(uv)
        self.F4.append(F)
        self.U4.append(uvf)
        self.M4.append(np.full(len(F), self.slot(mat)))
        self.V.append(V)
        base = self.n
        self.n += len(V)
        if kapak and kv:
            for row, ters in ((0, True), (nu - 1, False)):
                ring = V[row * nv:(row + 1) * nv]
                self.V.append(ring.mean(0)[None])
                ci = self.n
                self.n += 1
                i = np.arange(nv)
                j = (i + 1) % nv
                T = np.stack([np.full(nv, ci), base + row * nv + (j if ters else i), base + row * nv + (i if ters else j)], -1)
                self.F3.append(T)
                self.U3.append(np.zeros((nv, 3, 2)))
                self.M3.append(np.full(nv, self.slot(mat)))
        return self

    def boru(self, yol, r, mat, n=10, M=None, basik=1.0, uv=(1, 1)):
        """Çizgi boyunca boru. r sayı ya da nokta başına dizi; basik: ikinci eksen oranı."""
        yol = np.asarray(yol, dtype=np.float64)
        k = len(yol)
        r = np.broadcast_to(np.asarray(r, dtype=np.float64), (k,))
        T = np.gradient(yol, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
        ref = np.array([0, 0, 1.0]) if abs(T[0][2]) < 0.9 else np.array([1.0, 0, 0])
        N = np.zeros_like(yol)
        v = ref - T[0] * ref.dot(T[0])
        N[0] = v / np.linalg.norm(v)
        for i in range(1, k):
            v = N[i - 1] - T[i] * N[i - 1].dot(T[i])
            N[i] = v / (np.linalg.norm(v) + 1e-12)
        B = np.cross(T, N)
        th = np.linspace(0, TAU, n, endpoint=False)
        P = yol[:, None] + r[:, None, None] * (np.cos(th)[None, :, None] * N[:, None] * basik + np.sin(th)[None, :, None] * B[:, None])
        return self.izgara(P, mat, kv=True, M=M, kapak=True, uv=uv)

    def donel(self, prof, mat, n=32, kat=0.0, katn=9, faz=0.0, M=None, uv=(1, 1), kapak=False):
        """Döner yüzey: prof [(z, rx, ry, kıvrım)], kıvrım: kumaş katı derinliği (0-1)."""
        prof = np.array([tuple(p) + (0,) * (4 - len(p)) for p in prof], dtype=np.float64)
        th = np.linspace(0, TAU, n, endpoint=False)
        w = np.sin(katn * th + faz) * 0.6 + np.sin((katn * 2 - 3) * th + faz * 2.1) * 0.28 + np.sin((katn + 4) * th - faz) * 0.3
        rr = 1 + kat * prof[:, 3:4] * w[None]
        P = np.stack([prof[:, 1:2] * np.cos(th) * rr, prof[:, 2:3] * np.sin(th) * rr, np.repeat(prof[:, :1], n, 1)], -1)
        return self.izgara(P, mat, kv=True, M=M, uv=uv, kapak=kapak)

    def kure(self, r, mat, c=(0, 0, 0), nu=12, nv=20, M=None, uv=(1, 1)):
        rx, ry, rz = (r, r, r) if np.isscalar(r) else r
        ph = np.linspace(0.001, math.pi - 0.001, nu)
        prof = [(rz * math.cos(p), rx * math.sin(p), ry * math.sin(p)) for p in ph]
        T = tas(*c)
        return self.donel(prof, mat, n=nv, M=T if M is None else M @ T, uv=uv)

    def kutu(self, a, b, mat, w=0.02, M=None):
        """a-b köşeleri arasında, kenarları w kadar kırık kutu."""
        a, b = np.minimum(a, b).astype(float), np.maximum(a, b).astype(float)
        w = min(w, *(0.45 * (b - a)))
        V, idx = [], {}
        for sx in (0, 1):
            for sy in (0, 1):
                for sz in (0, 1):
                    s = np.array([sx, sy, sz])
                    kose = np.where(s, b, a)
                    ic = np.where(s, -w, w)
                    for ax in range(3):
                        p = kose + ic
                        p[ax] = kose[ax]
                        idx[(sx, sy, sz, ax)] = len(V)
                        V.append(p)
        F = []
        for ax in range(3):
            o = [i for i in range(3) if i != ax]
            for s in (0, 1):
                q = []
                for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    k = [0, 0, 0]
                    k[ax], k[o[0]], k[o[1]] = s, u, v
                    q.append(idx[(*k, ax)])
                F.append(q)
            for u in (0, 1):
                for v in (0, 1):
                    k0, k1 = [0, 0, 0], [0, 0, 0]
                    k0[ax], k1[ax] = 0, 1
                    k0[o[0]] = k1[o[0]] = u
                    k0[o[1]] = k1[o[1]] = v
                    F.append([idx[(*k0, o[0])], idx[(*k1, o[0])], idx[(*k1, o[1])], idx[(*k0, o[1])]])
        V = np.array(V)
        if M is not None:
            V = V @ M[:3, :3].T + M[:3, 3]
        F = np.array(F) + self.n
        m = self.slot(mat)
        self.V.append(V)
        self.F4.append(F)
        self.M4.append(np.full(len(F), m))
        self.U4.append(np.zeros((len(F), 4, 2)))
        T = np.array([[idx[(x, y, z, 0)], idx[(x, y, z, 1)], idx[(x, y, z, 2)]] for x in (0, 1) for y in (0, 1) for z in (0, 1)]) + self.n
        self.F3.append(T)
        self.M3.append(np.full(len(T), m))
        self.U3.append(np.zeros((len(T), 3, 2)))
        self.n += len(V)
        return self

    def ucgen(self, V, F, mat, M=None):
        V = np.asarray(V, float)
        if M is not None:
            V = V @ M[:3, :3].T + M[:3, 3]
        F = np.asarray(F) + self.n
        self.V.append(V)
        self.F3.append(F)
        self.M3.append(np.full(len(F), self.slot(mat)))
        self.U3.append(np.zeros((len(F), 3, 2)))
        self.n += len(V)
        return self

    def mesh(self, ad, yumusak=50):
        V = np.concatenate(self.V)
        F4 = np.concatenate(self.F4) if self.F4 else np.zeros((0, 4), int)
        F3 = np.concatenate(self.F3) if self.F3 else np.zeros((0, 3), int)
        me = bpy.data.meshes.new(ad)
        me.vertices.add(len(V))
        me.vertices.foreach_set("co", V.astype(np.float32).ravel())
        loops = np.concatenate([F4.ravel(), F3.ravel()])
        me.loops.add(len(loops))
        me.loops.foreach_set("vertex_index", loops.astype(np.int32))
        me.polygons.add(len(F4) + len(F3))
        start = np.concatenate([np.arange(len(F4)) * 4, len(F4) * 4 + np.arange(len(F3)) * 3])
        me.polygons.foreach_set("loop_start", start.astype(np.int32))
        mi = np.concatenate([np.concatenate(self.M4) if self.M4 else [], np.concatenate(self.M3) if self.M3 else []])
        for m in self.mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", mi.astype(np.int32))
        uv = np.concatenate([np.concatenate(self.U4).reshape(-1, 2) if self.U4 else np.zeros((0, 2)),
                             np.concatenate(self.U3).reshape(-1, 2) if self.U3 else np.zeros((0, 2))])
        me.uv_layers.new(name="UV").uv.foreach_set("vector", uv.astype(np.float32).ravel())
        me.update(calc_edges=True)
        me.validate()
        if yumusak:
            me.shade_smooth()
            me.set_sharp_from_angle(angle=math.radians(yumusak))
        return me

    def nesne(self, ad, yumusak=50, koleksiyon=None):
        return ekle(bpy.data.objects.new(ad, self.mesh(ad, yumusak)), koleksiyon)


# ---------------------------------------------------------------- malzemeler
def _dugum(nt, tip, **kw):
    n = nt.nodes.new(tip)
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def _karisim(nt, f, a, b, tur="MIX"):
    """Renk karışımı: f sayı/soket, a ve b renk/soket → renk soketi"""
    n = _dugum(nt, "ShaderNodeMix", data_type="RGBA", blend_type=tur)
    for sok, v in ((n.inputs[0], f), (n.inputs[6], a), (n.inputs[7], b)):
        if hasattr(v, "is_linked"):
            nt.links.new(v, sok)
        else:
            sok.default_value = v
    return n.outputs[2]


def _mat(nt, op, *a, clamp=False):
    n = _dugum(nt, "ShaderNodeMath", operation=op, use_clamp=clamp)
    for i, v in enumerate(a):
        if hasattr(v, "is_linked"):
            nt.links.new(v, n.inputs[i])
        else:
            n.inputs[i].default_value = v
    return n.outputs[0]


def _rampa(nt, f, duraklar):
    n = _dugum(nt, "ShaderNodeValToRGB")
    e = n.color_ramp.elements
    while len(e) < len(duraklar):
        e.new(0.5)
    for el, (p, c) in zip(e, duraklar):
        el.position, el.color = p, c
    nt.links.new(f, n.inputs[0])
    return n.outputs[0]


TABAN = 8


def gurultu_dizisi(boy=1024, taban=TABAN, egim=1.55, tohum=7):
    """Kenarları birbirine eklenen çok ölçekli gürültü (0-1, ortalama 0.5). Fourier süzgeciyle üretilir."""
    r = np.random.default_rng(tohum)
    f = np.fft.rfft2(r.normal(size=(boy, boy)))
    k = np.hypot(np.fft.fftfreq(boy)[:, None] * boy, np.fft.rfftfreq(boy)[None] * boy)
    g = np.where(k >= taban * 0.45, (np.maximum(k, 1e-6) / taban) ** -egim, 0) * np.clip(1.6 - k / (taban * 40), 0, 1)
    a = np.fft.irfft2(f * np.minimum(g, 1.4), s=(boy, boy))
    return np.clip(0.5 + 0.125 * (a - a.mean()) / a.std(), 0, 1).astype(np.float32)


def resim(ad, dizi, veri=True, hdr=False):
    """numpy dizisinden (h,w) ya da (h,w,3) Blender resmi."""
    im = bpy.data.images.get(ad)
    if im:
        return im
    h, w = dizi.shape[:2]
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = dizi[..., None] if dizi.ndim == 2 else dizi
    im = bpy.data.images.new(ad, w, h, float_buffer=True)
    im.colorspace_settings.name = "Non-Color" if veri else "Linear Rec.709"
    im.pixels.foreach_set(px.ravel())
    im.pack()
    return im


def _gurultu(nt, vek, olcek, detay=4, pur=0.55, ad=None, duz=False):
    """Gürültü dokusu. Hesaplamalı doku yerine hazır resimden okunur: render ~2 kat hızlanır.
    duz=True: yalnız XY düzleminden (zemin, deniz); yoksa üç eksenden."""
    im = resim("gurultu", gurultu_dizisi())
    m = _dugum(nt, "ShaderNodeMapping", **({"name": ad} if ad else {}))
    m.inputs["Scale"].default_value = (olcek / TABAN,) * 3
    if vek is None:
        vek = _dugum(nt, "ShaderNodeTexCoord").outputs["Object"]
    nt.links.new(vek, m.inputs["Vector"])
    n = _dugum(nt, "ShaderNodeTexImage", image=im, projection="FLAT" if duz else "BOX", interpolation="Linear")
    if not duz:
        n.projection_blend = 0.25
    nt.links.new(m.outputs[0], n.inputs[0])
    return n.outputs[0]


def sis_grubu():
    """Uzaklaştıkça havanın rengine karışma (hacim ışını hesaplamadan). Değerleri çekim ayarlar."""
    g = bpy.data.node_groups.get("SIS")
    if g:
        return g
    g = bpy.data.node_groups.new("SIS", "ShaderNodeTree")
    g.interface.new_socket("Shader", in_out="INPUT", socket_type="NodeSocketShader")
    g.interface.new_socket("Shader", in_out="OUTPUT", socket_type="NodeSocketShader")
    gi, go = _dugum(g, "NodeGroupInput"), _dugum(g, "NodeGroupOutput")
    cam = _dugum(g, "ShaderNodeCameraData")
    yog = _dugum(g, "ShaderNodeValue", name="YOGUNLUK")
    yog.outputs[0].default_value = 0.004
    enb = _dugum(g, "ShaderNodeValue", name="ENCOK")
    enb.outputs[0].default_value = 0.9
    f = _mat(g, "SUBTRACT", 1.0, _mat(g, "EXPONENT", _mat(g, "MULTIPLY", _mat(g, "MULTIPLY", cam.outputs["View Distance"], yog.outputs[0]), -1.0)))
    f = _mat(g, "MINIMUM", f, enb.outputs[0])
    lp = _dugum(g, "ShaderNodeLightPath")
    f = _mat(g, "MULTIPLY", f, lp.outputs["Is Camera Ray"])
    em = _dugum(g, "ShaderNodeEmission", name="RENK")
    mx = _dugum(g, "ShaderNodeMixShader")
    g.links.new(f, mx.inputs[0])
    g.links.new(gi.outputs[0], mx.inputs[1])
    g.links.new(em.outputs[0], mx.inputs[2])
    g.links.new(mx.outputs[0], go.inputs[0])
    return g


def sis(renk, yogunluk, guc=1.0, encok=0.92):
    g = sis_grubu()
    g.nodes["RENK"].inputs["Color"].default_value = renk
    g.nodes["RENK"].inputs["Strength"].default_value = guc
    g.nodes["YOGUNLUK"].outputs[0].default_value = yogunluk
    g.nodes["ENCOK"].outputs[0].default_value = encok


def malzeme(ad, renk=(0.8, 0.8, 0.8, 1), puruz=0.6, metal=0.0, kumas=0.0, nesne_rengi=False, kabart=None, leke=0.0,
            leke_olcek=3.0, kat=0.0, isima=0.0, saydam=0.0, kur=None):
    """Genel malzeme. kabart=(ölçek, güç) gürültü kabartması; leke: renk oynaması; kur(nt, bsdf, koord) özel düğümler."""
    if ad in MAT:
        return MAT[ad]
    m = bpy.data.materials.new(ad)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = _dugum(nt, "ShaderNodeOutputMaterial")
    b = _dugum(nt, "ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = renk
    b.inputs["Roughness"].default_value = puruz
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = kat
    if kumas:
        b.inputs["Sheen Weight"].default_value = kumas
        b.inputs["Specular IOR Level"].default_value = 0.25
    if isima:
        b.inputs["Emission Color"].default_value = renk
        b.inputs["Emission Strength"].default_value = isima
    tc = _dugum(nt, "ShaderNodeTexCoord")
    ana = None
    if nesne_rengi:
        oi = _dugum(nt, "ShaderNodeObjectInfo")
        ana = oi.outputs["Color"]
    if leke:
        g = _gurultu(nt, tc.outputs["Object"], leke_olcek)
        koyu = _karisim(nt, 1.0, ana if ana is not None else renk, (1 - leke, 1 - leke, 1 - leke, 1), "MULTIPLY")
        ana = _karisim(nt, g, koyu, ana if ana is not None else renk)
    if ana is not None:
        nt.links.new(ana, b.inputs["Base Color"])
    if kabart:
        g = _gurultu(nt, tc.outputs["Object"], kabart[0], 3)
        bp = _dugum(nt, "ShaderNodeBump")
        bp.inputs["Strength"].default_value = kabart[1]
        bp.inputs["Distance"].default_value = 0.02
        nt.links.new(g, bp.inputs["Height"])
        nt.links.new(bp.outputs[0], b.inputs["Normal"])
    if kur:
        kur(nt, b, tc)
    son = b.outputs[0]
    if saydam:
        tr = _dugum(nt, "ShaderNodeBsdfTranslucent")
        tr.inputs["Color"].default_value = renk
        if b.inputs["Base Color"].is_linked:
            nt.links.new(b.inputs["Base Color"].links[0].from_socket, tr.inputs["Color"])
        mx = _dugum(nt, "ShaderNodeMixShader")
        mx.inputs[0].default_value = saydam
        nt.links.new(b.outputs[0], mx.inputs[1])
        nt.links.new(tr.outputs[0], mx.inputs[2])
        son = mx.outputs[0]
    s = _dugum(nt, "ShaderNodeGroup")
    s.node_tree = sis_grubu()
    nt.links.new(son, s.inputs[0])
    nt.links.new(s.outputs[0], out.inputs["Surface"])
    m.cycles.emission_sampling = "NONE"   # sis katmanı ışık kaynağı sayılmasın (yoksa render 2 kat yavaşlar)
    MAT[ad] = m
    return m


def m_kumas():
    return malzeme("kumas", nesne_rengi=True, puruz=0.85, kumas=0.12, leke=0.22, leke_olcek=5, kabart=(38, 0.25))


def m_ten():
    return malzeme("ten", srgb("#C98B5E"), 0.5, leke=0.06)


def m_kece():
    return malzeme("kece", srgb("#F1EADB"), 0.9, kumas=0.5, leke=0.10, leke_olcek=9, kabart=(60, 0.3))


def m_altin():
    return malzeme("altin", srgb("#F0B23C"), 0.28, 1.0, kabart=(40, 0.12))


def m_celik():
    return malzeme("celik", srgb("#C9CDD2"), 0.30, 1.0, leke=0.15, kabart=(25, 0.1))


def m_deri(ad="deri", renk="#5B2F18"):
    return malzeme(ad, srgb(renk), 0.55, leke=0.25, kabart=(45, 0.3))


def m_halat():
    return malzeme("halat", srgb("#B08B57"), 0.9, leke=0.3, leke_olcek=20, kabart=(60, 0.5))


def m_zirh():
    """Pul zırh: üst üste binen metal pullar."""
    def kur(nt, b, tc):
        mp = _dugum(nt, "ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (26, 22, 1)
        nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
        br = _dugum(nt, "ShaderNodeTexBrick")
        br.inputs["Scale"].default_value = 1.0
        br.inputs["Mortar Size"].default_value = 0.09
        br.inputs["Mortar Smooth"].default_value = 1.0
        br.inputs["Color1"].default_value = srgb("#9AA0A8")
        br.inputs["Color2"].default_value = srgb("#6C7078")
        br.inputs["Mortar"].default_value = srgb("#15161A")
        br.inputs["Brick Width"].default_value, br.inputs["Row Height"].default_value = 1.0, 1.0
        nt.links.new(mp.outputs[0], br.inputs["Vector"])
        nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
        bp = _dugum(nt, "ShaderNodeBump", invert=True)
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.8, 0.02
        nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return malzeme("zirh", puruz=0.32, metal=0.95, kur=kur)


def m_tahta(ad="tahta", acik="#A9713F", koyu="#5C3518", serit=0, puruz=0.55, yag=0.0, eksen=0):
    """Ahşap damarı; serit>0 ise UV'nin V yönünde o kadar kaplama tahtası ve aralık çizgisi."""
    def kur(nt, b, tc):
        mp = _dugum(nt, "ShaderNodeMapping")
        mp.inputs["Scale"].default_value = [0.35 if i == eksen else 5 for i in range(3)]   # damar bu eksende uzar
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        g = _gurultu(nt, mp.outputs[0], 2.2, 6, 0.65)
        renk = _rampa(nt, g, [(0.30, srgb(koyu)), (0.62, srgb(acik)), (0.80, srgb(koyu))])
        yuk = g
        if serit:
            sx = _dugum(nt, "ShaderNodeSeparateXYZ")
            nt.links.new(tc.outputs["UV"], sx.inputs[0])
            v = _mat(nt, "MULTIPLY", sx.outputs[1], float(serit))
            fr = _mat(nt, "FRACT", v)
            cizgi = _mat(nt, "LESS_THAN", _mat(nt, "ABSOLUTE", _mat(nt, "SUBTRACT", fr, 0.5)), 0.44)
            wn = _dugum(nt, "ShaderNodeTexWhiteNoise", noise_dimensions="1D")
            nt.links.new(_mat(nt, "FLOOR", v), wn.inputs["W"])
            ton = _mat(nt, "ADD", 0.72, _mat(nt, "MULTIPLY", wn.outputs[0], 0.42))
            cb = _dugum(nt, "ShaderNodeCombineColor")
            for i in range(3):
                nt.links.new(ton, cb.inputs[i])
            renk = _karisim(nt, 1.0, renk, cb.outputs[0], "MULTIPLY")
            renk = _karisim(nt, cizgi, srgb("#1E0F06"), renk)
            yuk = _mat(nt, "ADD", _mat(nt, "MULTIPLY", g, 0.25), cizgi)
        nt.links.new(renk, b.inputs["Base Color"])
        bp = _dugum(nt, "ShaderNodeBump")
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.55, 0.03
        nt.links.new(yuk, bp.inputs["Height"])
        nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return malzeme(ad, puruz=puruz, kat=yag, kur=kur)


def m_boya(ad, renk, puruz=0.45):
    return malzeme(ad, srgb(renk), puruz, leke=0.18, leke_olcek=4, kabart=(18, 0.15))


def m_demir():
    def kur(nt, b, tc):
        g = _gurultu(nt, tc.outputs["Object"], 6, 6, 0.65)
        nt.links.new(_rampa(nt, g, [(0.40, srgb("#3A3D42")), (0.56, srgb("#5A4A3E")), (0.70, srgb("#8A4B26"))]), b.inputs["Base Color"])
        bp = _dugum(nt, "ShaderNodeBump")
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.6, 0.03
        nt.links.new(g, bp.inputs["Height"])
        nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return malzeme("demir", puruz=0.38, metal=0.85, kur=kur, kat=0.35)


def m_yelken():
    def kur(nt, b, tc):
        sx = _dugum(nt, "ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["UV"], sx.inputs[0])
        fr = _mat(nt, "FRACT", _mat(nt, "MULTIPLY", sx.outputs[0], 9.0))
        dikis = _mat(nt, "LESS_THAN", _mat(nt, "ABSOLUTE", _mat(nt, "SUBTRACT", fr, 0.5)), 0.475)
        g = _gurultu(nt, tc.outputs["Object"], 0.9, 5)
        renk = _rampa(nt, g, [(0.35, srgb("#D9C7A0")), (0.65, srgb("#F6ECD6"))])
        nt.links.new(_karisim(nt, dikis, srgb("#B49A6C"), renk), b.inputs["Base Color"])
    return malzeme("yelken", puruz=0.9, kumas=0.2, saydam=0.35, kur=kur)


def m_sur():
    """İstanbul surları: beyaz kesme taş sıraları, aralarda kırmızı tuğla kuşakları."""
    def kur(nt, b, tc):
        geo = _dugum(nt, "ShaderNodeNewGeometry")
        sx = _dugum(nt, "ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Position"], sx.inputs[0])
        cb = _dugum(nt, "ShaderNodeCombineXYZ")
        nt.links.new(_mat(nt, "ADD", sx.outputs[0], sx.outputs[1]), cb.inputs[0])
        nt.links.new(sx.outputs[2], cb.inputs[1])

        def tugla(c1, c2, harc, w, h):
            br = _dugum(nt, "ShaderNodeTexBrick")
            br.inputs["Scale"].default_value = 1.0
            br.inputs["Brick Width"].default_value, br.inputs["Row Height"].default_value = w, h
            br.inputs["Mortar Size"].default_value = 0.03 if h > 0.2 else 0.02
            br.inputs["Mortar Smooth"].default_value = 0.4
            for k, v in (("Color1", c1), ("Color2", c2), ("Mortar", harc)):
                br.inputs[k].default_value = srgb(v)
            nt.links.new(cb.outputs[0], br.inputs["Vector"])
            return br
        tas_, tug = tugla("#D8C8A6", "#BDA985", "#8E7B5E", 0.95, 0.5), tugla("#B0573A", "#964327", "#CDB690", 0.42, 0.13)
        kusak = _mat(nt, "GREATER_THAN", _mat(nt, "FRACT", _mat(nt, "DIVIDE", sx.outputs[2], 3.0)), 0.74)
        renk = _karisim(nt, kusak, tas_.outputs["Color"], tug.outputs["Color"])
        g = _gurultu(nt, geo.outputs["Position"], 0.45, 6, 0.65)
        renk = _karisim(nt, _rampa(nt, g, [(0.35, (0, 0, 0, 1)), (0.75, (0.75, 0.75, 0.75, 1))]), renk, srgb("#7D6B4C"), "MULTIPLY")
        nt.links.new(renk, b.inputs["Base Color"])
        h = _karisim(nt, kusak, tas_.outputs["Fac"], tug.outputs["Fac"])
        bp = _dugum(nt, "ShaderNodeBump", invert=True)
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.7, 0.05
        nt.links.new(h, bp.inputs["Height"])
        nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return malzeme("sur", puruz=0.85, kur=kur)


def m_toprak(ad="cim", yol=False):
    """Çimenli yamaç; yol=True ise |y|<yaklaşık 4 m şeridi toprak."""
    def kur(nt, b, tc):
        geo = _dugum(nt, "ShaderNodeNewGeometry")
        P = geo.outputs["Position"]
        g1, g2 = _gurultu(nt, P, 0.12, duz=True), _gurultu(nt, P, 1.4, duz=True)
        cim = _rampa(nt, g1, [(0.32, srgb("#4F6B22")), (0.55, srgb("#7E8F35")), (0.75, srgb("#A89A4A"))])
        cim = _karisim(nt, _mat(nt, "MULTIPLY", g2, 0.5), cim, srgb("#3E5518"))
        if yol:
            sx = _dugum(nt, "ShaderNodeSeparateXYZ")
            nt.links.new(P, sx.inputs[0])
            d = _mat(nt, "ADD", _mat(nt, "ABSOLUTE", sx.outputs[1]), _mat(nt, "MULTIPLY", _mat(nt, "SUBTRACT", g2, 0.5), 3.2))
            f = _mat(nt, "SUBTRACT", 1.0, _mat(nt, "DIVIDE", _mat(nt, "SUBTRACT", d, 4.0), 1.6), clamp=True)
            top = _rampa(nt, _gurultu(nt, P, 2.6, duz=True), [(0.3, srgb("#6E4D2B")), (0.6, srgb("#A57C4A")), (0.8, srgb("#C39A64"))])
            cim = _karisim(nt, f, cim, top)
        nt.links.new(cim, b.inputs["Base Color"])
        bp = _dugum(nt, "ShaderNodeBump")
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.8, 0.12
        nt.links.new(_gurultu(nt, P, 5.0, duz=True), bp.inputs["Height"])
        nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return malzeme(ad, puruz=0.95, kur=kur)


def m_deniz():
    """Dalgalı su: farklı yönlere kayan üç gürültü katmanı. Zamanı deniz_zamani() ilerletir."""
    def kur(nt, b, tc):
        P = _dugum(nt, "ShaderNodeNewGeometry").outputs["Position"]
        a, c, d = (_gurultu(nt, P, o, ad=ad, duz=True) for ad, o in (("DENIZ_1", 0.22), ("DENIZ_2", 0.62), ("DENIZ_3", 2.1)))
        h = _mat(nt, "ADD", _mat(nt, "ADD", a, _mat(nt, "MULTIPLY", c, 0.55)), _mat(nt, "MULTIPLY", d, 0.16))
        bp = _dugum(nt, "ShaderNodeBump", name="DENIZ_B")
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.6, 1.5
        nt.links.new(h, bp.inputs["Height"])
        nt.links.new(bp.outputs[0], b.inputs["Normal"])
        nt.links.new(_rampa(nt, _mat(nt, "MULTIPLY", h, 0.6), [(0.34, srgb("#0B4358")), (0.66, srgb("#1C7F88"))]), b.inputs["Base Color"])
    return malzeme("deniz", puruz=0.10, kur=kur)


def deniz_zamani(t):
    m = MAT.get("deniz")
    if m:
        for ad, (vx, vy) in (("DENIZ_1", (0.030, 0.018)), ("DENIZ_2", (-0.050, 0.060)), ("DENIZ_3", (0.16, -0.12))):
            m.node_tree.nodes[ad].inputs["Location"].default_value = (vx * t, vy * t, 0)


def m_bayrak():
    """Kırmızı zemin, beyaz hilal (yıldız yok: 1453). Resim numpy ile çizilir."""
    if "bayrak" in MAT:
        return MAT["bayrak"]
    W, H = 512, 340
    y, x = np.mgrid[0:H, 0:W].astype(float)
    r, cx, cy = 88.0, 205.0, H / 2
    ic = np.clip(r - np.hypot(x - cx, y - cy) + 0.5, 0, 1) * np.clip(np.hypot(x - cx - 30, y - cy) - r * 0.8 + 0.5, 0, 1)
    k, bz = np.array(srgb("#C8102E")[:3]), np.array(srgb("#FBF5E9")[:3])
    img = np.ones((H, W, 4), np.float32)
    img[..., :3] = k + (bz - k) * ic[..., None]
    im = resim("bayrak", img[..., :3])

    def kur(nt, b, tc):
        t = _dugum(nt, "ShaderNodeTexImage", image=im)
        nt.links.new(tc.outputs["UV"], t.inputs[0])
        nt.links.new(t.outputs[0], b.inputs["Base Color"])
    return malzeme("bayrak", puruz=0.7, kumas=0.3, saydam=0.25, kur=kur)
