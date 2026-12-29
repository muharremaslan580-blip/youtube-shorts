# Türkçe "İlginç Bilgiler" YouTube Shorts

Her gün bir ilginç bilgiyi 20-25 saniyelik dikey videoya (1080x1920) çevirip YouTube'a yükler.

- **Ses:** Microsoft'un doğal Türkçe sesi (varsayılan `tr-TR-EmelNeural`, kelime kelime zamanlamalı).
  Bu ses resmi bir API değil, Edge tarayıcısının sesli okuma hizmetini kullanır; çalışmazsa video
  otomatik olarak yedek açık kaynak sesle (Piper "fettah", CC0) üretilir.
- **Görüntü:** Animasyonlu arka plan, 3D emoji görseller (Microsoft Fluent Emoji, MIT lisansı),
  büyük sayı kartları, sarı vurgulu kalın altyazılar. İlk cümle ilk karede kocaman yazıyla ekranda;
  kapanış yok, video son cümleden hemen sonra başa döner.
- **Müzik ve efektler:** Kodla üretilir, telif sorunu yoktur.

## Kullanım

```bash
bash bootstrap.sh                                   # yeni makinede bir kez
python3 make_short.py facts/002-ahtapot.json --check    # dosyayı ve emojileri kontrol et
python3 dinle.py facts/002-ahtapot.json                 # seslendirmeyi Whisper'a dinletip kontrol et
python3 make_short.py facts/002-ahtapot.json            # videoyu üret -> out/002-ahtapot/
python3 gunluk.py durum                             # kaç bilgi kaldı
python3 gunluk.py plan                              # hangi gün hangi video çıkacak
python3 gunluk.py hazirla                           # sıradaki bilgiyi üret, linke koy
python3 gunluk.py bitir 002-ahtapot <video_id>      # yüklendi olarak kaydet
```

Sesi değiştirmek için: `--voice tr-TR-AhmetNeural`.

## Günlük akış

Her sabah 07:40'ta (İstanbul) otomatik çalışır; video 08:00'de yayına girer:

1. `gunluk.py hazirla`: `published.json` içinde olmayan ilk bilgiyi seçer (önce günü gelmiş özel gün videosu, sonra `sira.json` sırası), videoyu üretir, videoyu
   GitHub'daki geçici `video-temp` dalına (üzerine yazarak) koyar ve herkese açık linki yazar. O gün
   zaten yükleme yapıldıysa 4 koduyla, bilgi kalmadıysa 3 koduyla çıkar.
2. Windsor.ai YouTube bağlantısı, `upload_video` ile o linkten videoyu gizli yükler ve `publish_at`
   ile 08:00'e zamanlar; YouTube o saatte kendisi herkese açar. 08:00 geçtiyse (ör. görev gecikti)
   `publish_at` boş gelir ve video hemen herkese açık yüklenir.
3. `gunluk.py bitir`: yüklemeyi `published.json`'a yazar ve GitHub'a gönderir.

Windsor'un ücretsiz planı ABD Pasifik saatine göre günde 1 YouTube yüklemesine izin verir; sayaç
İstanbul'da kışın 11:00'de, yazın 10:00'da sıfırlanır. Sabah 07:40'taki çalışma her gün ayrı bir
Pasifik gününe düşer. Araya elle ya da deneme amaçlı yükleme yapma: ertesi sabahın hakkını yer ve o
sabah video çıkmaz. Hak kullanılmışsa `hazirla` 5 koduyla çıkar (`published.json`'daki `pacific_day`).

Eski videolar GitHub'da birikmez: geçici dal her gün yeni videoyla üzerine yazılır. Microsoft sesi
alınamazsa edge-tts güncellenip bir kez daha denenir; yine olmazsa o gün video üretilmez.

## Yeni bilgi yazma kuralları

Her bilgi `facts/NNN-kisa-ad.json` dosyasıdır. Yayın sırası `sira.json`'daki id listesidir; orada
olmayan bilgiler dosya adı sırasıyla en sona kalır. Türk tarihi, Türkiye ve futbol videolarını diğer
konularla dönüşümlü diz. Özel gün videosuna `"gun"` yaz: o tarihten önce yayınlanmaz, günü gelince
sıranın önüne geçer (ör. `031-takvim-585`, 1 Ocak); `sira.json`'a eklemen gerekmez.

```json
{
  "id": "016-ornek",                 // dosya adıyla aynı
  "gun": "2027-03-18",               // yalnız özel gün videolarında (YYYY-AA-GG)
  "theme": "space",                  // festive, space, ocean, nature, history, science, warm, bjk, fb, gs, turk (Türk tarihi)
  "kicker": "🚀 UZAY",               // üstteki küçük etiket
  "title": "Kısa, Merak Uyandıran Başlık! 🪐 #shorts",   // en fazla 100 karakter, < > yok
  "scenes": [
    {"text": "İlk sahne: tek cümlelik, şaşırtıcı iddia!", "emoji": "Ringed planet"},
    {"text": "Açıklama cümlesi.", "emoji": "Sun", "big": "243 GÜN", "small": "kısa etiket"}
  ],
  "description": "1-3 cümlelik özet.",
  "tags": ["..."], "hashtags": ["#shorts", "..."],
  "sources": ["Güvenilir kaynak adı"]
}
```

- **Doğruluk her şeyden önce gelir.** Sadece ansiklopedilerde, NASA/NOAA/UNESCO, bakanlık ya da
  müze sitelerinde yer alan, iyi bilinen bilgileri kullan. Tartışmalı ya da "efsane" niteliğindeki
  iddiaları kullanma; emin olmadığın sayıyı "yaklaşık" de ya da hiç kullanma.
- **Kısa ve vurucu:** toplam 45-55 kelime (20-25 saniye), 5-7 sahne, her sahne bir ya da iki kısa
  cümle. İlk sahne en çarpıcı bilgi, en fazla 6 kelime (~2 saniye): ilk karede kocaman yazıyla
  görünür. Kapanış ("takip et") yok; son sahne merakı kapatan vurucu cümle olsun, video başa döner.
  Sebep (ilk videoların verileri): izleyicilerin yarısından fazlası ilk saniyelerde kaydırıyordu,
  kalanların çoğu da "takip et" kapanışında çıkıyordu. `--check` uzun ilk cümleyi ve 55 kelimeyi
  geçen metni yakalar.
- Doğal, akıcı, konuşma dilinde Türkçe yaz. Sayılar rakamla yazılabilir (ses doğru okur),
  sıra sayılarını yazıyla yaz ("on altıncı yüzyıl").
- **Sayıdan sonra nokta koyma.** Ses bunu sıra sayısı okur: "Yıl 1941." → "bin dokuz yüz kırk
  birinci". "Yıl 1941, Beşiktaş..." yaz. `--check` bunu yakalar. Skorları yazıyla yaz ("bir sıfır").
- Binlik noktalı sayının hemen ardından virgül gelirse ses "nokta" okur: "yaklaşık 6.000, ..." →
  "altı nokta sıfır sıfır sıfır". "6 bin" yaz (`--check` yakalar).
- Sahne "P" ile başlarsa ilk ses bazen zayıf çıkıyor ("Paketin" → "faketin", "Pembe" → "hem be"). Başa bir
  kelime ekle: "Ve paketin...", "Bu pembe renk...".
- Yabancı kelime ve zor ses dizilerinden kaçın. Emel bazı kelimeleri bozuyor: "Audace" → "odacı",
  "padişah" → "fadişah", "rakip" → "rekip", "Kartal lakabı" → "kartallığa kabı", "Üstelik" →
  "üsterik" ("Ayrıca" yaz), cümle başında "Hindi de" → "şimdi de" ("Sonra hindi de" yaz).
  Cümle başında ilk ses sık sık bozuluyor: "Kurayı" → "burayı", "Okyanusun" → "o kenosun",
  "Avrupalılar" → "avrupadırlar", "Venüs'te" → "ve niste"; kelimeyi cümlenin ortasına al. Ayrıca
  "tırnaklarımızın" → "tüneklerimizin" ("bir tırnağın" temiz), "yününe" → "yönüne" ("yumuşacık
  yününe" temiz), "içi boş" → "içi borç" ("içleri boş" temiz), "sığar" → "sar". Yabancı özel adları
  (Telstar, Stonehenge, Pickles) bozuk okuyor, kullanma. "Üçgen kelimesini Atatürk türetti" →
  "ata türktüretti" ("Üçgen kelimesi Atatürk'ün buluşu" temiz). Böyle yerlerde cümleyi değiştir.
- **Yumuşak l:** Emel çıplak "kartal"ı ince l ile, "kartel" gibi okuyor. Ekli hâlleri kalın
  çıkıyor: "Kara Kartallar", "kartaldır", "kartaldan". Bazen bağlam da yumuşatıyor: "Bal nem
  çekerse" ince, "Bal, nem çekerse" kalın. Whisper bunu duymaz; `dinle.py` sesten ölçüp uyarır.
- **Yazdıktan sonra dinlet:** `python3 dinle.py facts/<dosya>.json`. Her sahneyi Emel'e okutup
  Whisper'a dinletir, farklı duyulan kelimeleri ve ince okunan l'leri ("YUMUŞAK L") listeler.
  Yazım farklarını ("klübün", "fener bahçe") geç; anlamı değişen kelime ya da yumuşak l varsa
  cümleyi değiştirip tekrar dinlet.
- `emoji`: Microsoft Fluent Emoji adı (İngilizce, ör. "Octopus", "Classical building") ya da
  emoji karakteri. `--check` her emojiyi doğrular; "YOK" görürsen başka bir ad seç
  (`assets/fluent3d.txt` tam listedir). Fluent görseli anlatımla çelişirse (ör. 3D futbol
  topu mavi-beyaz) depodaki kendi PNG'ni ver: `"emoji": "assets/custom/soccer_ball_bw.png"`.
- `big`/`small`: isteğe bağlı büyük kart. Sayı varsa ekranda sayarak büyür (yıllar sayılmaz).
- Konuları çeşitlendir (uzay, hayvanlar, tarih, Türkiye, bilim, yiyecek) ve daha önce
  yüklenenleri (`published.json`) tekrarlama.
- Hashtag: konunun ana hashtag'ini başlığa da koy ("... 🦅 #beşiktaş #karakartal #shorts").
  Açıklamada Türkçe karakterli ve karaktersiz hâli birlikte olsun (#beşiktaş #besiktas), lakapları
  da ekle (#karakartal, #cimbom). 6-8 hashtag yeter; 60'ı geçerse YouTube hepsini yok sayar.

## Konu fikirleri (kaynakları tutuyor, henüz yazılmadı)

Kullanıcı Türk tarihi ve Türk savaş tarihi istiyor; yeni bilgi yazarken önce bunlardan seç
(`turk` teması, "📜 TÜRK TARİHİ" / "⚔️ SAVAŞ TARİHİ" etiketi). Yazınca listeden sil.

- Ertuğrul gemisi: 1890'da Japon köylüler 69 denizciyi kurtardı; 1985'te Türk Hava Yolları Tahran'da
  mahsur kalan 215 Japon'u aldı (95 yıl sonra).
- Kanuni'nin ölümü: 1566 Zigetvar kuşatmasında öldü, ordudan 40 günden fazla saklandı (kaynaklarda 42
  ya da 48 gün; kesin sayı verme).
- Piri Reis haritası: 1513'te çizildi, 1929'da Topkapı Sarayı'nda bulundu, Kolomb'un kayıp haritasından
  izler taşıyor.
- Orhun Yazıtları: Türkçenin en eski metinlerini 1893'te Danimarkalı Vilhelm Thomsen çözdü.
- Kadınların milletvekili seçme hakkı: Türkiye 1934, Fransa 1944, İsviçre 1971.
- Kut'ül Amare (1916): İngilizlerin 2 milyon sterlinlik teklifi reddedildi, yaklaşık 13 bin asker
  teslim oldu.
- Malazgirt (1071): Alp Arslan esir aldığı imparatoru serbest bıraktı; onu sonra Bizanslılar kör etti.
- Nusret mayın gemisi: 18 Mart (Çanakkale Zaferi) günü için sakla (`"gun": "2027-03-18"`). Mayın sayısı kaynaklarda
  26 ya da 20; Bouvet, Irresistible ve Ocean battı.

## 3D videolar (`uc_boyut/`)

Emojili günlük formatın yanında, yüzsüz figürlü 3D hikâyeler için ayrı bir üretici. Günlük otomasyon 3D video çizmez ama hazır
olanı kullanır (aşağıda "Yayın").

```bash
python3 -m venv cache/bpy-venv && cache/bpy-venv/bin/pip install bpy pillow     # bir kez; Blender, ~1 GB
python3 uc_boyut/uret.py uc_boyut/fatih-gemiler.json                     # hepsi: kare, yazı, ses, birleştirme
python3 uc_boyut/uret.py uc_boyut/fatih-gemiler.json --adim yazi,ses,birlestir   # kareler durur, gerisi yenilenir
```

Çıktı `out/<id>/<id>.mp4` (1080x1920, 24 kare/sn). 22-24 saniyelik video 4 çekirdekte yaklaşık 45 dakikada çizilir; yarıda
kalırsa aynı komut çizilmiş kareleri atlayıp sürdürür.

- `yapi.py` ağ ve malzemeler, `varlik.py` hazır parçalar (yeniçeri, Bizanslı, Fatih, kadırga, zincir, sur, Ayasofya, Galata,
  çadır, tuğ, sancak, ağaç), `sahne.py` gök, ışık ve kamera, `cekimler.py` çekimler, `ses.py` müzik ve sahne sesleri,
  `yazi/` başlık ve alt yazılar, `birlestir.py` renk, ışık ve son video.
- İç mekân ve gizem sahneleri: `kutuphane.py` (açık/kapalı kitap, dönen yaprak, mum, kütüphane, pencere, kukuletalı kâtip, takım
  elbiseli adam, uydurma bitkiler, uçan harfler, şifre makinesi, ışık huzmesi), `el_yazmasi.py` (sayfa ve kara tahta resimleri;
  hepsi çizimdir, gerçek el yazmasından görüntü yok), `voynich.py` çekimler, `voynich_ses.py` müzik ve sesler.
- Yeni konu: bir JSON (metin + `cekimler` listesi) ve çekim başına bir `c_<ad>(sure)` işlevi olan bir dosya (`voynich.py` gibi).
  Kesmeler seslendirmenin kelime zamanlarından hesaplanır (`"sahne"`, istenirse `"kelime"`). JSON'daki öteki ayarlar `uret.py`
  başında yazar.
- Yayın, sıradaki bir bilginin 3D hâliyse: JSON'a `"yerine": "<bilgi id>"` yaz ve videoyu önceden çiz. O bilginin günü gelince
  `gunluk.py hazirla` emojili sürüm yerine `out/` altındaki 3D videoyu verir, gerisi her günkü gibi.
- Yayın, sırada olmayan bir konuysa: `python3 uc_boyut/uret.py <json> --adim yayin` videoyu yükleme linkine koyar ve Windsor'a
  verilecek bilgiyi yazar. Yükledikten sonra `python3 gunluk.py bitir <id> <video_id>`: o günün otomatik görevi "zaten yüklendi"
  deyip durur, sıradaki videolar bir gün kayar.
- Önce küçük önizleme: `cd uc_boyut && ../cache/bpy-venv/bin/python cekimler.py tepe /tmp/on --sure 3 --kare 0,36,71 --gen 288`.
  Her çekimin ilk ve son karesine bak: kamera duvara, askere girmesin.
- Aynı düzlemde üst üste binen iki yüzey simsiyah çıkar; birini 20 cm kaydır.
- Malzemelerde `emission_sampling = "NONE"` kalsın; kalkarsa sis katmanı ışık sayılır ve çizim iki kat yavaşlar.
- Kapalı mekânda `"ornek": 3` yeter: 5 ile arasında gözle görülür fark yok, çizim 1,7 kat hızlanır.

## Lisanslar

- Emoji görselleri: [Microsoft Fluent Emoji](https://github.com/microsoft/fluentui-emoji) (MIT)
- Yazı tipleri: Montserrat ve 3D başlıklarda Anton (SIL Open Font License)
- Yedek ses: Piper "fettah" (veri seti CC0), [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) ile
