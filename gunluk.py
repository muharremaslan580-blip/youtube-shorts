#!/usr/bin/env python3
"""Günlük yayın yardımcısı.

    python3 gunluk.py durum                 # kaç bilgi kaldı, son yüklenenler
    python3 gunluk.py hazirla [--yeniden]   # sıradaki bilgiyi seç, videoyu üret, geçici linke koy
    python3 gunluk.py bitir <id> <youtube_video_id>   # kaydı yaz, geçici videoyu sil, GitHub'a gönder

`hazirla` son satırda YouTube'a yükleme için gereken her şeyi JSON olarak yazar
(video_url, title, description, tags, category_id, made_for_kids, privacy_status).
Video daha önce üretilmişse onu kullanır; `--yeniden` ile baştan üretir.
Bilgi kalmadıysa 3 koduyla çıkar: o zaman facts/ klasörüne yeni bir bilgi yazılmalı.
"""
import datetime
import glob
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
PUBLISHED = os.path.join(ROOT, "published.json")
TEMP_BRANCH = "video-temp"


def git(*args, check=True):
    r = subprocess.run(["git", "-C", ROOT, *args], capture_output=True, text=True)
    if check and r.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} başarısız:\n{r.stderr.strip()}")
    return r.stdout.strip()


def git_push(*args):
    """git push'u ağ hatalarına karşı birkaç kez dener; izin hatasında hemen durur."""
    err = ""
    for attempt in range(4):
        r = subprocess.run(["git", "-C", ROOT, "push", *args], capture_output=True, text=True)
        if r.returncode == 0:
            return
        err = r.stderr.strip()
        if "403" in err or "GitHub access" in err:
            break
        print(f"  push denemesi {attempt + 1}/4 başarısız: {err[-300:]}", flush=True)
        time.sleep(2 ** (attempt + 1))
    raise SystemExit(f"GitHub'a gönderilemedi (git push {' '.join(args)}):\n{err[-600:]}")


def load_published():
    if os.path.exists(PUBLISHED):
        with open(PUBLISHED, encoding="utf-8") as f:
            return json.load(f)
    return []


def fact_files():
    return sorted(glob.glob(os.path.join(ROOT, "facts", "*.json")))


def next_fact():
    done = {p["fact_id"] for p in load_published()}
    for path in fact_files():
        fid = os.path.splitext(os.path.basename(path))[0]
        if fid not in done:
            return fid, path
    return None, None


def owner_repo():
    url = git("remote", "get-url", "origin")
    m = re.search(r"([^/:]+)/([^/]+?)(?:\.git)?/?$", url)
    if not m:
        raise SystemExit(f"origin adresinden depo adı okunamadı: {url}")
    return m.group(1), m.group(2)


def ensure_deps():
    missing = [m for m in ("edge_tts", "numpy") if importlib.util.find_spec(m) is None]
    if missing or not shutil.which("ffmpeg"):
        print(f"eksikler kuruluyor: {', '.join(missing) or 'ffmpeg'}", flush=True)
        subprocess.run(["bash", os.path.join(ROOT, "bootstrap.sh")], check=True)


def push_temp_video(path):
    """Videoyu, çalışma klasörüne dokunmadan tek dosyalık geçici bir dala koyar; raw linkini döndürür."""
    name = os.path.basename(path)
    blob = git("hash-object", "-w", path)
    tree = subprocess.run(["git", "-C", ROOT, "mktree"], input=f"100644 blob {blob}\t{name}\n",
                          capture_output=True, text=True, check=True).stdout.strip()
    commit = git("commit-tree", tree, "-m", f"geçici video: {name}")
    git_push("-f", "origin", f"{commit}:refs/heads/{TEMP_BRANCH}")
    owner, repo = owner_repo()
    url = f"https://raw.githubusercontent.com/{owner}/{repo}/{commit}/{name}"
    for _ in range(10):  # raw sunucusunun dosyayı görmesini bekle
        r = subprocess.run(["curl", "-sfIL", "-o", "/dev/null", "-w", "%{http_code}", url],
                           capture_output=True, text=True)
        if r.stdout.startswith("200"):
            return url
        time.sleep(3)
    raise SystemExit(f"geçici video linkine ulaşılamadı: {url}")


def cmd_durum():
    pub = load_published()
    done = {x["fact_id"] for x in pub}
    left = [p for p in fact_files() if os.path.splitext(os.path.basename(p))[0] not in done]
    print(f"yüklenen: {len(pub)}, sırada bekleyen bilgi: {len(left)}")
    for p in pub[-5:]:
        print(f"  {p['date']}  {p['fact_id']}  {p.get('url', '')}")
    if left:
        print("sıradaki:", os.path.basename(left[0]))


def cmd_hazirla(yeniden=False):
    fid, path = next_fact()
    if not fid:
        print("BİLGİ BİTTİ: facts/ klasörüne yeni bir bilgi dosyası yazılmalı (README'deki kurallarla).")
        sys.exit(3)
    print(f"sıradaki bilgi: {fid}", flush=True)
    meta_path = os.path.join(ROOT, "out", fid, "meta.json")
    video = os.path.join(ROOT, "out", fid, f"{fid}.mp4")
    fresh = (os.path.exists(meta_path) and os.path.exists(video)
             and os.path.getmtime(video) >= os.path.getmtime(path))
    if fresh and not yeniden:
        print("daha önce üretilmiş video kullanılıyor", flush=True)
    else:
        ensure_deps()
        subprocess.run([sys.executable, os.path.join(ROOT, "make_short.py"), path], check=True)
    with open(meta_path, encoding="utf-8") as f:
        meta = json.load(f)
    url = push_temp_video(video)
    out = {"fact_id": fid, "video_url": url, "title": meta["title"], "description": meta["description"],
           "tags": meta["tags"], "category_id": meta["category_id"], "made_for_kids": meta["made_for_kids"],
           "privacy_status": "public", "duration": meta["duration"]}
    print(json.dumps(out, ensure_ascii=False))


def cmd_bitir(fid, video_id):
    pub = load_published()
    if not any(p["fact_id"] == fid for p in pub):
        pub.append({"fact_id": fid, "video_id": video_id, "url": f"https://youtube.com/shorts/{video_id}",
                    "date": datetime.date.today().isoformat()})
        with open(PUBLISHED, "w", encoding="utf-8") as f:
            json.dump(pub, f, ensure_ascii=False, indent=1)
            f.write("\n")
    subprocess.run(["git", "-C", ROOT, "push", "-q", "origin", "--delete", TEMP_BRANCH], capture_output=True)
    git("prune", "--expire=now")  # geçici videonun yerel kopyası da gitsin
    git("add", "published.json", "facts")
    if git("diff", "--cached", "--name-only"):
        msg = f"Yayınlandı: {fid}"
        trailer = git("config", "--get", "shorts.trailer", check=False)
        if trailer:
            msg += "\n\n" + trailer
        git("commit", "-q", "-m", msg)
    git_push("-u", "origin", "HEAD")
    print(f"kaydedildi: {fid} -> https://youtube.com/shorts/{video_id}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "durum":
        cmd_durum()
    elif cmd == "hazirla":
        cmd_hazirla(yeniden="--yeniden" in sys.argv[2:])
    elif cmd == "bitir" and len(sys.argv) == 4:
        cmd_bitir(sys.argv[2], sys.argv[3])
    else:
        print(__doc__)
        sys.exit(1)
