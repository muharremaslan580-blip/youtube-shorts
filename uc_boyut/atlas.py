"""Ekran içinde oynayan kısa film: bir çekim Blender'da küçük çizilir, kareleri tek resimde (C sütun x R satır) toplanır. Televizyon, termal kamera gibi ekranlar bunu oynatır."""
import os
import subprocess

from PIL import Image

from cizim import KLASOR

BURASI = os.path.dirname(os.path.abspath(__file__))
BPY = os.path.join(os.path.dirname(BURASI), "cache", "bpy-venv", "bin", "python")


def atlas(ad, betik, cekim, C=6, R=4, w=480, h=360, isle=None, ornek=4, zorla=False):
    """betik'teki cekim'in C*R karesini çizer; isle(resim, i) → işlenmiş resim. Dosya varsa yeniden çizmez."""
    yol = os.path.join(KLASOR, ad + ".png")
    if os.path.exists(yol) and not zorla:
        return
    k = os.path.join(KLASOR, ad)
    os.makedirs(k, exist_ok=True)
    with open(os.path.join(k, "log.txt"), "w") as f:
        subprocess.run([BPY, betik, cekim, k, "--sure", str(C * R / 24), "--gen", str(w), "--ornek", str(ornek), "--is", "1", "--kare", ",".join(map(str, range(C * R)))], cwd=BURASI, check=True, stdout=f, stderr=f)
    im = Image.new("RGB", (C * w, R * h))
    for i in range(C * R):
        q = Image.open(os.path.join(k, f"{cekim}_{i:04d}.png")).convert("RGB").resize((w, h), Image.LANCZOS)
        im.paste(isle(q, i) if isle else q, (i % C * w, i // C * h))
    im.save(yol)
