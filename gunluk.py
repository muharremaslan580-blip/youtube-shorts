#!/usr/bin/env python3
"""Günlük yayın yardımcısı.

    python3 gunluk.py durum                 # kaç bilgi kaldı, son yüklenenler
    python3 gunluk.py plan                  # hangi gün hangi video çıkacak (sira.json + bilgideki "gun"), 3D videosu hazır mı
    python3 gunluk.py hazirla [--yeniden] [--zorla] [--hemen]   # sıradaki bilgiyi seç, videoyu üret, linke koy
    python3 gunluk.py bitir <id> <youtube_video_id> [yayın günü]   # kaydı yaz, GitHub'a gönder
    python3 gunluk.py depola                # biten 3D videoların yedeğini GitHub'a koy

`hazirla` son satırda YouTube'a yükleme için gereken her şeyi JSON olarak yazar
(video_url, title, description, tags, category_id, made_for_kids, privacy_status, publish_at); "gun" videonun
yayın günü, "kaydet" yüklemeden sonra çalıştırılacak komuttur.
Videolar her gün İstanbul saatiyle 08:00'de yayına girer ama bir gün önceden, 11:12'de yüklenir: gizli (private)
durur, YouTube onu publish_at saatinde kendisi açar. Böylece Windsor o an yüklemezse sabaha kadar yeniden denenir.
Sabah 11:00'den önce o günün videosu hâlâ yoksa hedef o gündür (08:00 geçtiyse publish_at boş gelir, video hemen
herkese açık yüklenir); 11:00'den sonra yeni hak hep ertesi günün videosuna gider, kaçan gün boş kalır.
`--hemen` bugünün videosunu hemen yayınlar (yarınki videonun hakkını kullanır).
Video daha önce üretilmişse onu kullanır; `--yeniden` ile baştan üretir. Bilginin hazır 3D videosu varsa
(uc_boyut/*.json içinde "yerine": id, out/ altında mp4) emojili sürüm yerine o yüklenir.
Bilgi kalmadıysa 3 koduyla çıkar: o zaman facts/ klasörüne yeni bir bilgi yazılmalı.
Yarının videosu da yüklüyse 4 koduyla çıkar (`--zorla` ile yine de hazırlar).
Windsor'un ücretsiz planı ABD Pasifik saatine göre günde 1 YouTube yüklemesine izin verir (sayaç
İstanbul'da kışın 11:00'de, yazın 10:00'da sıfırlanır). O günün hakkı kullanıldıysa 5 koduyla çıkar.
11:12'deki çalışma her gün yeni bir Pasifik gününün başına düşer; araya fazladan (ör. deneme) yükleme
girerse ertesi sabahın hakkını yer ve o sabah video çıkmaz. Windsor'un bütün kullanıcılarla ortak kapasitesi de
gün sonunda dolabiliyor (31 Aralık 2026, 07:42); günün başında yüklemenin bir sebebi de bu.
Microsoft sesi alınamazsa edge-tts güncellenip bir kez daha denenir; yine olmazsa video üretilmez
(yedek ses kullanılmaz), ertesi gün yeniden denenir.

Video, GitHub'daki tek bir `video-temp` dalına her gün üzerine yazılarak konur; eski videolar
dalda birikmez (bu ortamda dal silme izni yok, üzerine yazma var). Yayınlanmamış hazır 3D videolar da
aynı dalın hazir/ klasöründe durur: bilgisayar sıfırlanıp out/ kaybolursa `hazirla` videoyu oradan alır.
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
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.abspath(__file__))
PUBLISHED = os.path.join(ROOT, "published.json")
ORDER = os.path.join(ROOT, "sira.json")
TEMP_BRANCH = "video-temp"
TZ = ZoneInfo("Europe/Istanbul")
PUBLISH_HOUR = 8  # her gün bu saatte (İstanbul) yayına girer
SCHEDULE_MARGIN = datetime.timedelta(minutes=5)  # yükleme bu kadar sürebilir; geçmiş saate zamanlanmasın
PACIFIC = ZoneInfo("America/Los_Angeles")  # Windsor'un günlük yükleme sayacı bu saatle gece yarısı sıfırlanır
WINDSOR_DAILY_LIMIT = 1  # ücretsiz plan; ücretli plana geçilirse artırılabilir


def simdi(tz=TZ):
    return datetime.datetime.now(tz)


def today():
    return simdi().date().isoformat()


def pacific_day():
    return simdi(PACIFIC).date().isoformat()


def windsor_reset():
    """Windsor sayacının bir sonraki sıfırlanma anı, İstanbul saatiyle."""
    nxt = simdi(PACIFIC).date() + datetime.timedelta(days=1)
    return datetime.datetime(nxt.year, nxt.month, nxt.day, tzinfo=PACIFIC).astimezone(TZ)


def publish_time(day):
    """O günün 08:00'i (İstanbul) en az 5 dakika ilerideyse o an, değilse None (hemen yayınla)."""
    target = datetime.datetime(day.year, day.month, day.day, PUBLISH_HOUR, tzinfo=TZ)
    return target if simdi() + SCHEDULE_MARGIN <= target else None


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


def fact_id(path):
    return os.path.splitext(os.path.basename(path))[0]


def publish_order():
    """sira.json: yayın sırası (id listesi). Listede olmayan bilgiler dosya adı sırasıyla sona kalır."""
    if os.path.exists(ORDER):
        with open(ORDER, encoding="utf-8") as f:
            return json.load(f)
    return []


def fact_files():
    order = publish_order()
    rank = {fid: i for i, fid in enumerate(order)}
    files = sorted(glob.glob(os.path.join(ROOT, "facts", "*.json")))
    return sorted(files, key=lambda p: rank.get(fact_id(p), len(order)))


def pinned_day(path):
    """Özel gün videosu: bilgideki "gun" (YYYY-AA-GG) gelmeden yayınlanmaz, o gün gelince öne geçer."""
    with open(path, encoding="utf-8") as f:
        gun = json.load(f).get("gun")
    if not gun:
        return None
    try:
        return datetime.date.fromisoformat(gun)
    except (TypeError, ValueError):
        print(f"UYARI: {fact_id(path)} içindeki 'gun' okunamadı, tarihsiz sayılıyor: {gun}")
        return None


def next_fact(day=None, done=None):
    day = day or datetime.date.fromisoformat(today())
    if done is None:
        done = {p["fact_id"] for p in load_published()}
    waiting = [(p, pinned_day(p)) for p in fact_files() if fact_id(p) not in done]
    due = [p for p, gun in waiting if gun and gun <= day]
    undated = [p for p, gun in waiting if not gun]
    for path in due + undated:
        return fact_id(path), path
    return None, None


def next_publish_day():
    """Videosu olmayan ilk yayın günü. Pasifik'te yeni gün başladıysa (11:00'den sonra) yarından, başlamadıysa bugünden bakar:
    yeni günün tek hakkı yarının videosu içindir, kaçan bir günü doldurmak ertesi sabahı boş bırakır."""
    dolu = {p["date"] for p in load_published()}
    day = datetime.date.fromisoformat(today())
    if pacific_day() >= today():
        day += datetime.timedelta(days=1)
    while day.isoformat() in dolu:
        day += datetime.timedelta(days=1)
    return day


def yayin_gunu(hemen=False, zorla=False):
    """Şimdi yapılacak yüklemenin yayın günü. Yarın da doluysa 4, Windsor hakkı kullanıldıysa 5 koduyla çıkar."""
    pub, bugun = load_published(), datetime.date.fromisoformat(today())
    day = bugun if hemen else next_publish_day()
    if hemen:
        engel = next((p for p in pub if p["date"] == today()), None)
    else:
        engel = pub[-1] if day > bugun + datetime.timedelta(days=1) else None
    if engel and not zorla:
        print(f"ZATEN YÜKLENDİ: {engel['date']} {engel['fact_id']} ({engel.get('url', '')})")
        sys.exit(4)
    if sum(p.get("pacific_day") == pacific_day() for p in pub) >= WINDSOR_DAILY_LIMIT:
        print(f"WINDSOR LİMİTİ: günlük yükleme hakkı kullanıldı; yeni hak İstanbul saatiyle "
              f"{windsor_reset():%d.%m.%Y %H:%M}'de açılır.")
        sys.exit(5)
    return day


def yukleme_satiri(fid, video, meta, day, hemen=False):
    """Videoyu linke koyar, Windsor'a verilecek her şeyi tek satır JSON olarak yazar."""
    url = push_video(video)
    when = None if hemen else publish_time(day)
    out = {"fact_id": fid, "video_url": url, "title": meta["title"], "description": meta["description"],
           "tags": meta["tags"], "category_id": meta["category_id"], "made_for_kids": meta["made_for_kids"],
           "privacy_status": "private" if when else "public",
           "publish_at": when.isoformat() if when else None, "duration": meta.get("duration"), "gun": day.isoformat(),
           "kaydet": f"python3 gunluk.py bitir {fid} <video_id> {day}"}
    print(json.dumps(out, ensure_ascii=False))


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


def mktree(satirlar):
    return subprocess.run(["git", "-C", ROOT, "mktree"], input="".join(s + "\n" for s in satirlar),
                          capture_output=True, text=True, check=True).stdout.strip()


def uc_boyut_konulari():
    """Yayınlanmamış 3D konular: {video id: yerini aldığı bilgi}."""
    done = {p["fact_id"] for p in load_published()}
    out = {}
    for path in glob.glob(os.path.join(ROOT, "uc_boyut", "*.json")):
        with open(path, encoding="utf-8") as f:
            b = json.load(f)
        if b.get("yerine") and b["yerine"] not in done:
            out[b["id"]] = b["yerine"]
    return out


def uc_boyut_yolu(vid):
    return os.path.join(ROOT, "out", vid, vid + ".mp4")


def depo_guncelle():
    """video-temp dalının GitHub'daki halini öğrenir; ağ yoksa bildiğiyle devam eder."""
    git("fetch", "-q", "origin", f"+refs/heads/{TEMP_BRANCH}:refs/remotes/origin/{TEMP_BRANCH}", check=False)


def hazir_agaci(yeni=()):
    """hazir/ klasörünün satırları: dalda zaten duranlar + `yeni` listesindeki videolar; yayınlananlar çıkar.
    Günün videosu da burada kalır: yükleme olmazsa ertesi gün üzerine yazılınca yedeği kaybolmasın (aynı dosya, ek yer tutmaz)."""
    depo_guncelle()
    konular, satir = uc_boyut_konulari(), {}
    for s in git("ls-tree", f"refs/remotes/origin/{TEMP_BRANCH}:hazir", check=False).splitlines():
        satir[s.split("\t", 1)[1][:-4]] = s
    for vid in yeni:
        satir[vid] = f"100644 blob {git('hash-object', '-w', uc_boyut_yolu(vid))}\t{vid}.mp4"
    return [satir[v] for v in sorted(satir) if v in konular]


def depodan_al(vid):
    """out/ içinde olmayan hazır videoyu video-temp dalından geri getirir."""
    depo_guncelle()
    for yol in (f"hazir/{vid}.mp4", f"{vid}.mp4"):
        ref = f"refs/remotes/origin/{TEMP_BRANCH}:{yol}"
        if subprocess.run(["git", "-C", ROOT, "cat-file", "-e", ref], capture_output=True).returncode == 0:
            hedef = uc_boyut_yolu(vid)
            os.makedirs(os.path.dirname(hedef), exist_ok=True)
            with open(hedef + ".yarim", "wb") as f:
                subprocess.run(["git", "-C", ROOT, "cat-file", "blob", ref], stdout=f, check=True)
            os.replace(hedef + ".yarim", hedef)
            print(f"3D video depodan alındı: {vid}", flush=True)
            return True
    return False


def dala_koy(satirlar, mesaj, stamp):
    """Verilen dosyaları video-temp dalına tek commit olarak yazar (üzerine); commit adını döndürür."""
    env = dict(os.environ, GIT_AUTHOR_DATE=stamp, GIT_COMMITTER_DATE=stamp)
    commit = subprocess.run(["git", "-C", ROOT, "commit-tree", mktree(satirlar), "-m", mesaj],
                            capture_output=True, text=True, check=True, env=env).stdout.strip()
    git_push("-f", "origin", f"{commit}:refs/heads/{TEMP_BRANCH}")
    return commit


def push_video(path):
    """Videoyu geçici dala koyar (üzerine yazarak); değişmez raw linkini döndürür."""
    name = os.path.basename(path)
    satirlar = [f"100644 blob {git('hash-object', '-w', path)}\t{name}"]
    try:  # dalda duran yedekler yerinde kalsın; burada yeni yedek gönderilmez ki günün videosu beklemesin
        hazir = hazir_agaci()
        if hazir:
            satirlar.append(f"040000 tree {mktree(hazir)}\thazir")
    except (Exception, SystemExit) as e:
        print(f"UYARI: yedek klasörü korunamadı: {str(e)[-300:]}", flush=True)
    # Tarih dosyadan alınır: aynı video tekrar gönderilirse aynı commit çıkar, push boşa gider.
    commit = dala_koy(satirlar, f"video: {name}", f"{int(os.path.getmtime(path))} +0000")
    owner, repo = owner_repo()
    url = f"https://raw.githubusercontent.com/{owner}/{repo}/{commit}/{name}"
    for _ in range(10):  # raw sunucusunun dosyayı görmesini bekle
        r = subprocess.run(["curl", "-sfIL", "-o", "/dev/null", "-w", "%{http_code}", url],
                           capture_output=True, text=True)
        if r.stdout.startswith("200"):
            return url
        time.sleep(3)
    raise SystemExit(f"video linkine ulaşılamadı: {url}")


def uc_boyutlu(fid):
    """Bilginin yerine çıkacak hazır 3D video (uc_boyut/*.json içinde "yerine": fid): (mp4, yükleme bilgisi). Yoksa None."""
    for path in glob.glob(os.path.join(ROOT, "uc_boyut", "*.json")):
        with open(path, encoding="utf-8") as f:
            b = json.load(f)
        video = uc_boyut_yolu(b["id"])
        if b.get("yerine") != fid:
            continue
        if not os.path.exists(video) and not depodan_al(b["id"]):
            print(f"UYARI: {fid} için 3D video ({b['id']}) çizilmemiş; emojili sürüm hazırlanıyor", flush=True)
            continue
        ensure_deps()
        import make_short as ms
        sure = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                              capture_output=True, text=True, check=True).stdout
        return video, {"title": b["title"], "description": ms.build_description(b).split("\n\nEmoji görselleri:")[0],  # 3D videoda emoji yok
                       "tags": b.get("tags", []), "category_id": "27", "made_for_kids": False, "duration": round(float(sure), 2)}
    return None


def cmd_durum():
    pub = load_published()
    done = {x["fact_id"] for x in pub}
    left = [p for p in fact_files() if os.path.splitext(os.path.basename(p))[0] not in done]
    print(f"yüklenen: {len(pub)}, sırada bekleyen bilgi: {len(left)}")
    for p in pub[-5:]:
        print(f"  {p['date']}  {p['fact_id']}  {p.get('url', '')}")
    if left:
        day = next_publish_day()
        print(f"sıradaki: {day:%d.%m.%Y}", next_fact(day)[0])


def cmd_depola():
    """Biten 3D videoları video-temp dalının hazir/ klasörüne koyar; daldaki günün videosu yerinde kalır."""
    eski = set(hazir_agaci())
    yeni = [v for v in sorted(uc_boyut_konulari()) if os.path.exists(uc_boyut_yolu(v))]
    yeni = [v for v in yeni if not any(s.endswith(f" {git('hash-object', uc_boyut_yolu(v))}\t{v}.mp4") for s in eski)]
    hazir = sorted(eski)
    for i in range(0, max(1, len(yeni)), 2):  # ikişer ikişer: tek seferde yüzlerce MB gönderilmesin
        hazir = hazir_agaci(yeni=yeni[i:i + 2])
        satirlar = [s for s in git("ls-tree", f"refs/remotes/origin/{TEMP_BRANCH}", check=False).splitlines() if not s.startswith("040000")]
        if hazir:
            satirlar.append(f"040000 tree {mktree(hazir)}\thazir")
        if not satirlar or mktree(satirlar) == git("rev-parse", "-q", "--verify", f"refs/remotes/origin/{TEMP_BRANCH}^{{tree}}", check=False):
            continue
        dala_koy(satirlar, "hazır videolar", f"{int(time.time())} +0000")
        print("  depoya kondu:", ", ".join(yeni[i:i + 2]) or "yayınlananlar çıkarıldı", flush=True)
    var = {s.split("\t", 1)[1][:-4] for s in hazir}
    print(f"depoda {len(var)} hazır 3D video:", ", ".join(sorted(var)))
    for vid, fid in sorted(uc_boyut_konulari().items(), key=lambda x: x[1]):
        if vid not in var:
            print(f"  çizilmemiş: {vid} ({fid})")


def cmd_plan():
    done = {x["fact_id"] for x in load_published()}
    names = ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"]
    depo_guncelle()
    konu = {fid: vid for vid, fid in uc_boyut_konulari().items()}
    depoda = {s.split("\t", 1)[1][:-4] for s in git("ls-tree", f"refs/remotes/origin/{TEMP_BRANCH}:hazir", check=False).splitlines()}

    def ucd(fid):
        vid = konu.get(fid)
        if not vid:
            return "3D yok"
        return "3D hazır" if vid in depoda or os.path.exists(uc_boyut_yolu(vid)) else "3D çizilmemiş"

    def show(day, path, note=""):
        with open(path, encoding="utf-8") as f:
            title = json.load(f)["title"]
        print(f"{day:%d.%m.%Y} {names[day.weekday()]}  {fact_id(path):26s} {ucd(fact_id(path)):13s}  {title}{note}")

    day = next_publish_day()
    while True:
        fid, path = next_fact(day, done)
        if not fid:
            break
        show(day, path, "  [güne sabit]" if pinned_day(path) else "")
        done.add(fid)
        day += datetime.timedelta(days=1)
    files = fact_files()
    for path in files:
        if fact_id(path) not in done:
            show(pinned_day(path), path, "  [güne sabit, gününü bekliyor]")
    for fid in set(publish_order()) - {fact_id(p) for p in files}:
        print(f"UYARI: sira.json içindeki '{fid}' facts/ klasöründe yok")


def cmd_hazirla(yeniden=False, zorla=False, hemen=False):
    day = yayin_gunu(hemen, zorla)
    fid, path = next_fact(day)
    if not fid:
        print("BİLGİ BİTTİ: facts/ klasörüne yeni bir bilgi dosyası yazılmalı (README'deki kurallarla).")
        sys.exit(3)
    print(f"sıradaki bilgi: {fid}, yayın günü {day:%d.%m.%Y}", flush=True)
    hazir = uc_boyutlu(fid)
    video, meta = hazir or emojili(fid, path, yeniden)
    if hazir:
        print(f"hazır 3D video kullanılıyor: {os.path.basename(video)}", flush=True)
    yukleme_satiri(fid, video, meta, day, hemen)


def emojili(fid, path, yeniden=False):
    """Emojili videoyu üretir (daha önce üretilmişse onu kullanır): (mp4, yükleme bilgisi)."""
    meta_path = os.path.join(ROOT, "out", fid, "meta.json")
    video = os.path.join(ROOT, "out", fid, f"{fid}.mp4")
    # bilgi dosyası ya da video formatı (üretici, şablon) videodan yeniyse yeniden üret
    inputs = (path, os.path.join(ROOT, "make_short.py"), os.path.join(ROOT, "assets", "template.html"))
    fresh = (os.path.exists(meta_path) and os.path.exists(video)
             and os.path.getmtime(video) >= max(os.path.getmtime(p) for p in inputs))
    if fresh and not yeniden:
        print("daha önce üretilmiş video kullanılıyor", flush=True)
    else:
        ensure_deps()
        cmd = [sys.executable, os.path.join(ROOT, "make_short.py"), path, "--no-fallback"]
        if subprocess.run(cmd).returncode != 0:
            # Microsoft sesi bazen kütüphanenin yeni sürümünü ister: güncelleyip bir kez daha dene.
            print("üretim başarısız; edge-tts güncellenip yeniden deneniyor", flush=True)
            subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "edge-tts"])
            subprocess.run(cmd, check=True)
    with open(meta_path, encoding="utf-8") as f:
        return video, json.load(f)


def cmd_bitir(fid, video_id, gun=None):
    """gun: videonun yayına girdiği gün (hazirla'nın "gun" alanı); verilmezse videosu olmayan ilk gün."""
    pub = load_published()
    if not any(p["fact_id"] == fid for p in pub):
        day = datetime.date.fromisoformat(gun) if gun else next_publish_day()
        pub.append({"fact_id": fid, "video_id": video_id, "url": f"https://youtube.com/shorts/{video_id}",
                    "date": day.isoformat(), "pacific_day": pacific_day()})
        with open(PUBLISHED, "w", encoding="utf-8") as f:
            json.dump(pub, f, ensure_ascii=False, indent=1)
            f.write("\n")
    git("prune", "--expire=now")  # GitHub'a giden videonun yerel git kopyası yer kaplamasın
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
    elif cmd == "plan":
        cmd_plan()
    elif cmd == "depola":
        cmd_depola()
    elif cmd == "hazirla":
        cmd_hazirla(yeniden="--yeniden" in sys.argv[2:], zorla="--zorla" in sys.argv[2:], hemen="--hemen" in sys.argv[2:])
    elif cmd == "bitir" and len(sys.argv) in (4, 5):
        cmd_bitir(*sys.argv[2:])
    else:
        print(__doc__)
        sys.exit(1)
