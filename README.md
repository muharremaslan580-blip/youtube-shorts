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
python3 gunluk.py hazirla                           # yarın sabahın videosunu hazırla, linke koy
python3 gunluk.py bitir 002-ahtapot <video_id> <gün>    # yüklendi olarak kaydet (gün: yayın günü, YYYY-AA-GG)
python3 gunluk.py depola                            # biten 3D videoları GitHub'da yedekle
```

Sesi değiştirmek için: `--voice tr-TR-AhmetNeural`.

## Günlük akış

Videolar her gün 08:00'de (İstanbul) yayına girer. Otomatik görev her gün 11:12'de çalışır ve **ertesi sabahın** videosunu yükler:

1. `gunluk.py hazirla`: videosu olmayan ilk yayın gününü bulur, `published.json` içinde olmayan ilk bilgiyi seçer (önce günü gelmiş özel gün
   videosu, sonra `sira.json` sırası), hazır 3D videoyu alır ya da videoyu üretir, GitHub'daki geçici `video-temp` dalına (üzerine yazarak) koyar
   ve herkese açık linki yazar. Yarının videosu zaten yüklüyse 4 koduyla, bilgi kalmadıysa 3 koduyla çıkar.
2. Windsor.ai YouTube bağlantısı, `upload_video` ile o linkten videoyu gizli yükler ve `publish_at`
   ile ertesi gün 08:00'e zamanlar; YouTube o saatte kendisi herkese açar.
3. `hazirla`'nın yazdığı `kaydet` komutu (`gunluk.py bitir <id> <video_id> <yayın günü>`): yüklemeyi `published.json`'a yazar ve GitHub'a gönderir.

Windsor'un ücretsiz planı ABD Pasifik saatine göre günde 1 YouTube yüklemesine izin verir; sayaç
İstanbul'da kışın 11:00'de, yazın 10:00'da sıfırlanır. Araya elle ya da deneme amaçlı yükleme yapma: ertesi sabahın
hakkını yer ve o sabah video çıkmaz. Hak kullanılmışsa `hazirla` 5 koduyla çıkar (`published.json`'daki `pacific_day`).

Windsor'un bütün kullanıcılarla ortak bir kapasitesi de var ve Pasifik gününün sonunda dolabiliyor: 31 Aralık 2026'da 07:42'deki yükleme bu yüzden
olmadı, o gün boş geçti. Günün başında (11:12) yüklemek bu riski azaltır; yine de olmazsa ertesi sabah 07:50'ye kadar yeniden denenir.
O da olmazsa 11:00'den önceki ilk başarılı deneme videoyu hemen yayınlar. Tamamen kaçan gün boş kalır: onu sonradan doldurmak ertesi sabahın hakkını
yer. Kullanıcı "şimdi yayınla" derse `hazirla --hemen` (bunun bedelini söyleyerek).

Eski videolar GitHub'da birikmez: geçici dal her gün yeni videoyla üzerine yazılır (yalnız henüz yayınlanmamış 3D videoların yedeği kalır). Microsoft sesi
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

Günlük videoların 3D hâlleri: yüzlü nesneler, hayvanlar ve küçük insanlar, her 1-2 saniyede yeni bir çekim, konuya özel müzik. Her şey
koddan çizilir, hazır model, görüntü ya da ses kaydı yok. Günlük görev hazır 3D videoyu kendisi kullanır (aşağıda "Yayın"); `gunluk.py plan`
önümüzdeki günlerden birinde "3D hazır" demiyorsa o video çizilir.

```bash
python3 -m venv cache/bpy-venv && cache/bpy-venv/bin/pip install bpy pillow     # bir kez; Blender, ~1 GB (bpy 5.3.1, Python 3.13 ile yazıldı)
python3 uc_boyut/uret.py uc_boyut/kelebek.json                           # hepsi: kare, yazı, ses, birleştirme
python3 uc_boyut/uret.py uc_boyut/kelebek.json --adim yazi,ses,birlestir # kareler durur, gerisi yenilenir
python3 uc_boyut/denetle.py zaman uc_boyut/kelebek.json                  # kelime ve çekim zamanları
python3 uc_boyut/denetle.py onizle uc_boyut/kelebek.json kanca:5,30 dil  # küçük kareler, gerçek yazılarla
python3 uc_boyut/denetle.py ses uc_boyut/kelebek.json                    # düzey, anlaşılırlık, Whisper
python3 uc_boyut/denetle.py video uc_boyut/kelebek.json                  # bitmiş videonun kontrolü
python3 gunluk.py depola                                                 # biten videoları GitHub'da yedekle
```

Çıktı `out/<id>/<id>.mp4` (1080x1920, 24 kare/sn). 20-24 saniyelik video (460-580 kare) 4 çekirdekte 20-30 dakikada çizilir; yarıda
kalırsa aynı komut çizilmiş kareleri atlayıp sürdürür. Tek çekimi yeniden çizmek için `out/<id>/kare/<çekim>_*.png` dosyalarını kaldır.

### Yeni 3D video, adım adım

1. `facts/` altındaki bilgi hazır ve dinletilmiş olsun; `uc_boyut/<konu>.json` aynı cümleleri kullanır. Fazladan alanlar: `yerine` (yerini
   aldığı bilgi), `sahneler` (çekim dosyası), `ses` (müzik modülü), `hazirlik` (varsa önce çalışacak resim betiği), `ornek` (3 yeter).
2. `cekimler`: 13-18 çekim, her biri 0,7-2,3 saniye. `sahne` cümlenin sırası, `kelime` kesmenin geldiği kelime (o cümlede kaçıncı, 0'dan).
   `baslik` en fazla iki kısa satır, `boy` 116-190, `vurus` ve `parla` kesmedeki sarsıntı ve flaş. İlk çekim en güçlü görüntü olsun.
3. `denetle.py zaman` ile kelime anlarını al; sahnedeki olayı (çarpma, patlama, ünlem) kelimeye denk getir.
4. Çekim dosyası: her çekim bir `c_<ad>(sure)` işlevi, sahneyi kurar ve `kare(t)` döndürür. Sonda `CEKIM = {...}` ve `main(CEKIM)`. Örnek:
   `kelebek.py`, `ay.py`, `lale.py`. Yeni nesneleri konunun takım dosyasına koy ki sonraki videolar da kullansın.
5. `<konu>_ses.py`: `muzik(sure, kes)` ve `efekt(sure, kes, an)`; sonda `karistir = karistirici(muzik, efekt, .27, .55)`. Örnek: `kelebek_ses.py`.
6. `denetle.py onizle` ile her çekimin başına, ortasına, sonuna bak; `denetle.py ses` ile ölç; sonra `uret.py`, en son `denetle.py video`.

### Kadraj ve görüntü

- Mercek 35 iken görünen yükseklik ≈ 1,03 x uzaklık, genişlik ≈ 0,58 x uzaklık. Kamera -Y'den +Y'ye bakar; insanlar ve dört ayaklılar +X'e
  bakar (kameraya dönmesi için `don=-π/2`), yüzlü nesneler zaten kameraya bakar.
- Yazıların yeri sabit: tek satır başlık üstten %10-20, iki satır %10-30, `alt` satırı %21, alt yazı %62-73. Yüzler ve asıl nesne %30-62 arasında
  kalsın. Eller, uçuşan parçalar ve pankartlar yüzü örtmesin. Kamera hedefini alçaltmak görüntüyü yukarı taşır.
- Aynı düzlemde üst üste binen iki yüzey simsiyah çıkar; birini kaydır. Işıma 1'i geçince renk beyaza döner. Tam metal altın yeşile çalar
  (metal .5-.7 ve hafif ışıma).
- Malzemeler adla saklanır: farklı renk için farklı ad ver. Köşe sayısı bir çekim boyunca sabit kalmalı. `emission_sampling = "NONE"` kalsın.
- Gerçek kişiler gerçekçi yüzle çizilmez; Atatürk yalnız arkadan, sade ve saygılı. Marka logosu, gerçek el yazması ya da kulüp görüntüsü yok.

### Ses

- Her cümlede konuşma, 300-4000 Hz'de müzik ve efektin toplamından en az 3 dB (iyisi 8+) yüksek olsun; zayıf kelimenin üstündeki efekti kıs.
- Telefon hoparlörü 200 Hz altını duyurmaz: ezgi ve vurma 200 Hz üstünde de enerji taşısın. Bitmiş ses -14 ± 1 LUFS.
- `beste.py`: çalgılar (`ud`, `kanun`, `marimba`, `klarnet`, `pirinc`...), vurma harfleri, 100'e yakın efekt; `ezgi`, `akor`, `ritim` çekim adına
  göre yerleştirir. `akor` içinde "." yok, kısa `sicrama` süresi en az .35.

### Takımlar

| Dosya | İçinde ne var |
|---|---|
| `yapi`, `sahne`, `ortak`, `kutuphane` | ağ ve malzeme; gök, ışık, kamera; kabartma yazı, uçuşan parça, patlama, zıplama; iç mekân, kitap, masa, büyüteç |
| `karakter`, `maskot`, `canli`, `emoji` | her nesneye takılan yüz, kol, eldiven; tüylü keçi, kedi, tavşan; yumuşak gövdeli hayvanlar; kabartma emoji, telefon |
| `ev`, `okul`, `yetmisler`, `londra`, `fabrika` | insanlar (`ev.Kisi`), yatak odası, saat, takvim; sınıf; 70'ler salonu, televizyon; 1966 Londrası; araba fabrikası |
| `varlik`, `antik`, `hellen`, `yeralti`, `bahce` | Osmanlı ve Bizans; Göbeklitepe çağı; Eski Yunan; Kapadokya ve yeraltı şehri; lale, sultan, tüccar, Hollanda |
| `gezegen`, `gokcisim`, `uzaytakim` | dokulu gezegenler, astronot; yüzlü Satürn, Dünya, Ay; Ay yüzeyi, lazer, teleskop, bilim insanı |
| `okyanus`, `resif`, `kutup`, `firtina` | dağ, deniz, balina, tekne; denizatı ve mercan; kutup ayısı, kar, güneş; yıldırım, yağmur, terazi, kronometre |
| `kus`, `kovan`, `meyve`, `bocek` | flamingo, yavru, karides, İzmir; arı, bal, mikrop, mezar; yüzlü çilek, muz, üzüm; kelebek, tırtıl, dev dil, çiçek |
| `futbol`, `otomobil`, `harita_cizim`, `atlas` | kupa, tribün, top; parçalanan araba, motor; gerçek kıyı çizgili harita; ekran içinde film |
| `<konu>_cizim` | düz resimler (duvar kâğıdı, takvim, tabela): `cizim.py` araçlarıyla `cache/cizim/` altına çizilir |

Her dosyanın başında tek satırlık özeti, işlevlerin başında kullanımı yazar: `python3 -c "import ast,sys;print(ast.get_docstring(ast.parse(open(sys.argv[1]).read())))" uc_boyut/bocek.py`.

### Yayın

- Sıradaki bir bilginin 3D hâli: JSON'daki `"yerine": "<bilgi id>"` yeter. O bilginin günü gelince `gunluk.py hazirla` emojili sürüm yerine
  `out/` altındaki 3D videoyu verir; orada yoksa GitHub'daki yedekten alır; yedekte de yoksa emojili sürümü üretir, gün boş geçmez.
- Biten her videodan sonra `python3 gunluk.py depola`: yayınlanmamış videolar `video-temp` dalının `hazir/` klasöründe durur, yayınlanan çıkar.
- Sırada olmayan bir konu: `python3 uc_boyut/uret.py <json> --adim yayin` videoyu yükleme linkine koyar ve Windsor'a verilecek bilgiyi yazar.
  Yükledikten sonra yazdığı `kaydet` komutunu çalıştır: otomatik görev "zaten yüklendi" deyip durur, sıradakiler bir gün kayar.

## Lisanslar

- Emoji görselleri: [Microsoft Fluent Emoji](https://github.com/microsoft/fluentui-emoji) (MIT)
- Yazı tipleri: Montserrat ve 3D başlıklarda Anton (SIL Open Font License)
- Yedek ses: Piper "fettah" (veri seti CC0), [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) ile
