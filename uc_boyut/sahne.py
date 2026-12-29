"""Gökyüzü, ışık, kamera ve render ayarları."""
import math

import bpy
import numpy as np
from mathutils import Vector

from yapi import _dugum, ekle, gurultu_dizisi, resim, srgb


def render_ayar(gen=720, yuk=1280, ornek=5, gurultu=0.08, is_parcacigi=0):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    c = s.cycles
    c.device = "CPU"
    c.samples, c.use_adaptive_sampling, c.adaptive_threshold, c.adaptive_min_samples = ornek, True, gurultu, min(3, ornek)
    c.use_denoising, c.denoiser = True, "OPENIMAGEDENOISE"
    c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    for k, v in (("denoising_prefilter", "FAST"), ("denoising_quality", "BALANCED")):
        try:
            setattr(c, k, v)
        except (TypeError, AttributeError):
            pass
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 2, 1, 1, 1, 24
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 4.0
    s.render.use_persistent_data = True
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = gen, yuk, 100
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.compression = 15
    if is_parcacigi:
        s.render.threads_mode, s.render.threads = "FIXED", is_parcacigi
    s.view_settings.view_transform = "Khronos PBR Neutral"   # canlı renkler


def _oku(g, x, y):
    """Tekrarlı 2B diziden yumuşak (bilinear) okuma."""
    n = g.shape[0]
    x, y = (x % 1) * n, (y % 1) * n
    i, j = x.astype(int) % n, y.astype(int) % n
    fx, fy = x - np.floor(x), y - np.floor(y)
    i1, j1 = (i + 1) % n, (j + 1) % n
    return (g[i, j] * (1 - fx) + g[i1, j] * fx) * (1 - fy) + (g[i, j1] * (1 - fx) + g[i1, j1] * fx) * fy


def gok(gunes_az, gunes_yuk, ufuk, orta, tepe, gunes_renk="#FFD9A0", gunes_guc=4.5, gok_guc=1.0, bulut=0.6, esik=0.50,
        bulut_isik="#FFF6E6", bulut_golge="#B9B6BE", hale=1.0, yumusak=1.6, kay=0.0, W=3072):
    """Gökyüzü: numpy ile çizilen 360° resim (renk geçişi, güneşe göre ışıklanan bulutlar, güneş halesi) + güneş lambası.
    Açılar derece; az +X'ten saat yönünün tersine."""
    az, yu = math.radians(gunes_az), math.radians(gunes_yuk)
    yon = np.array([math.cos(yu) * math.cos(az), math.cos(yu) * math.sin(az), math.sin(yu)])
    H = W // 2
    fi = (0.5 - (np.arange(W) + 0.5) / W) * 2 * math.pi
    te = ((np.arange(H) + 0.5) / H - 0.5) * math.pi
    te, fi = np.meshgrid(te, fi, indexing="ij")
    x, y, z = np.cos(te) * np.cos(fi), np.cos(te) * np.sin(fi), np.sin(te)
    R = {k: np.array(srgb(v)[:3], np.float32) for k, v in dict(u=ufuk, o=orta, t=tepe, g=gunes_renk, bi=bulut_isik, bg=bulut_golge).items()}
    zk = np.clip(z, 0, 1)[..., None]
    ren = R["u"] + (R["o"] - R["u"]) * np.clip(zk / 0.22, 0, 1) ** 0.9
    ren = ren + (R["t"] - ren) * np.clip((zk - 0.10) / 0.62, 0, 1) ** 0.85
    if bulut:
        g = gurultu_dizisi(1024, 5, 1.75, 31)
        k = 0.115 / (np.clip(z, 0.0, 1) + 0.16)
        px, py = x * k + kay, y * k + 0.37
        n = _oku(g, px, py)
        n2 = _oku(g, px + yon[0] * 0.012, py + yon[1] * 0.012)
        yog = np.clip((n - esik) / 0.13, 0, 1)
        yog = yog * yog * (3 - 2 * yog) * np.clip((z - 0.015) / 0.12, 0, 1) * bulut
        isk = np.clip(0.62 + (n - n2) * 9 - (n - esik) * 1.2, 0, 1)[..., None]
        ren = ren + (R["bg"] + (R["bi"] - R["bg"]) * isk - ren) * yog[..., None]
    d = np.clip(x * yon[0] + y * yon[1] + z * yon[2], 0, 1)
    h = hale * (0.22 * d ** 5 + 0.55 * d ** 40 + 1.6 * d ** 420 + 6.0 * d ** 5000)
    ren = np.minimum(ren + h[..., None] * R["g"], 6.0)
    im = resim("gokyuzu", ren.astype(np.float32), veri=False)
    w = bpy.data.worlds.new("gok")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out, bg = _dugum(nt, "ShaderNodeOutputWorld"), _dugum(nt, "ShaderNodeBackground")
    t = _dugum(nt, "ShaderNodeTexEnvironment", image=im)
    nt.links.new(t.outputs[0], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = gok_guc
    nt.links.new(bg.outputs[0], out.inputs[0])
    w.cycles.sampling_method = "NONE"
    l = bpy.data.lights.new("gunes", "SUN")
    l.energy, l.angle, l.color = gunes_guc, math.radians(yumusak), srgb(gunes_renk)[:3]
    o = ekle(bpy.data.objects.new("gunes", l))
    o.rotation_euler = (-Vector(yon)).to_track_quat("-Z", "Y").to_euler()
    return yon


def alan_isigi(yer, hedef, guc, boy, renk="#FFFFFF"):
    l = bpy.data.lights.new("dolgu", "AREA")
    l.energy, l.size, l.color = guc, boy, srgb(renk)[:3]
    o = ekle(bpy.data.objects.new("dolgu", l))
    o.location = yer
    o.rotation_euler = (Vector(hedef) - Vector(yer)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False
    return o


class Kamera:
    def __init__(self, odak=35, net=None, diyafram=0):
        d = bpy.data.cameras.new("kamera")
        d.sensor_fit, d.sensor_height, d.lens = "VERTICAL", 36, odak
        d.clip_start, d.clip_end = 0.05, 4000
        self.o = ekle(bpy.data.objects.new("kamera", d))
        bpy.context.scene.camera = self.o
        self.d = d
        if diyafram:
            d.dof.use_dof, d.dof.aperture_fstop = True, diyafram

    def bak(self, yer, hedef, egik=0.0, odak=None, net=None):
        self.o.location = yer
        q = (Vector(hedef) - Vector(yer)).to_track_quat("-Z", "Y")
        e = q.to_matrix().to_4x4()
        from mathutils import Matrix
        self.o.rotation_euler = (e @ Matrix.Rotation(egik, 4, "Z")).to_euler()
        if odak:
            self.d.lens = odak
        if net is not None:
            self.d.dof.focus_distance = net


def el_titremesi(t, guc=0.02, faz=0.0):
    """Elde kamera hissi: yavaş, düzensiz küçük sapma."""
    return np.array([math.sin(t * 1.9 + faz) + 0.5 * math.sin(t * 3.7 + 1 + faz), math.sin(t * 2.3 + 2 + faz) + 0.5 * math.sin(t * 4.1 + faz),
                     math.sin(t * 1.6 + 4 + faz) + 0.5 * math.sin(t * 3.3 + 3 + faz)]) * guc
