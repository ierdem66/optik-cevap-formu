# Proje 12 – Optik Cevap Formu Okuyucu

## 1. Problem ve amaç

Bu projede 10 soruluk, her sorusu A–E olmak üzere beş seçenekli bir cevap formunu telefonla çekilen fotoğraftan okumayı amaçladık. Sistem tek işaretli, boş, çoklu işaretli ve belirsiz cevapları birbirinden ayırmaktadır. Özel bir optik okuyucu yerine Python, OpenCV ve NumPy ile klasik görüntü işleme yöntemleri kullandık. Derin öğrenme, OCR veya öğrenen bir sınıflandırıcı kullanılmadı.

## 2. Yöntem

- **Şablon:** `src/make_template.py` ile A4 boyutunda (2480 × 3508 piksel) bir form ve baloncuk koordinatlarını içeren JSON dosyası oluşturuldu. Dört köşeye siyah kare, sağ alt kareye yön belirlemek için beyaz nokta eklendi.
- **Köşe tespiti:** `src/align.py` görüntüyü gri tonlamaya çevirir ve uzun kenarı en fazla 2000 piksel olacak şekilde ölçekler. 5 × 5 Gaussian filtre ve uyarlamalı eşikleme (blok boyutu 51, C=10) sonrasında dış konturlar bulunur. Alan, dışbükeylik ve dörtgen olma koşullarıyla adaylar süzülür. Benzer alanlı adaylardan geniş alana yayılan, koyu dörtgen grubu seçilir. Beyaz noktalı kare ile formun yönü belirlenir.
- **Perspektif düzeltme:** Bulunan dört nokta şablondaki referans noktalarıyla eşleştirilir. Homografi ile görüntü 1240 × 1754 piksel boyutuna dönüştürülür. Böylece eğik fotoğraflarda da baloncukların şablondaki yerleri kullanılabilir.
- **Aydınlatma ve doluluk:** `src/measure.py` içinde 61 × 61 eliptik çekirdekle morfolojik kapama yapılarak arka plan aydınlatması kestirilir. Gri görüntü bu arka plana bölünür. Gaussian filtre ve ters Otsu eşiklemesinden sonra her baloncuğun dairesel maskesindeki beyaz piksel oranı bulunur. Basılı çemberlerin etkisini azaltmak için her satırın medyan doluluğu çıkarılır; negatif değerler sıfıra çekilir.
- **Karar:** Geliştirme kümesinde belirlenen alt eşik 0,10, üst eşik 0,25'tir. Üst eşiği geçen birden fazla seçenek varsa çoklu işaret; tek seçenek varsa ve başka belirsiz seçenek yoksa ilgili harf döndürülür. Alt eşiğin üzerinde fakat üst eşiği geçmeyen seçenekler varsa ve birden fazla kesin dolu seçenek yoksa cevap belirsiz olarak işaretlenir. Diğer durumda cevap boştur.

Literatürdeki klasik OMR yaklaşımlarından eşikleme, geometrik hizalama ve piksel yoğunluğu ölçümünü örnek aldık. Ayrıntılı kaynak karşılaştırması `Literatur.md` dosyasındadır.

## 3. Veri seti ve deney düzeni

20 farklı cevap düzenini (L04–L23) fiziksel formlara işaretledik. Her düzen için beş gerçek fotoğraf bulunur. İlk oturumda dik, sağa ve sola eğik çekimler ile aydınlık ve loş ışık koşulları kullanıldı. Veri setinde boş, tek işaretli, çift işaretli, silik ve silinmiş cevap örnekleri yer almaktadır. Etiketler `data/labels.csv` dosyasındadır. Silinti örneklerinde silme sonrasında kalan son cevap etiketlenmiştir.

| Küme | Formlar | Fotoğraf | Soru | Oturum |
|---|---|---:|---:|---|
| Geliştirme | L04–L17 | 70 | 700 | 1 |
| Final test | L18–L23 | 30 | 300 | 1 ve 2 |
| Toplam | 20 düzen | 100 | 1000 | 2 |

İlk çekim 7–8 Aralık 2026 gecesinde yapıldı. Yeni oturum şartı için 14 Aralık 2026 tarihinde L19 formu farklı zemin ve açılarda yeniden çekildi. Eski beş L19 fotoğrafı, cevapları değişmeyen yeni fotoğraflarla değiştirildi. Testte 25 ilk oturum ve 5 ikinci oturum fotoğrafı bulunmaktadır. Yeni fotoğrafların eski koşul kodlarıyla birebir eşleşmesi doğrulanmadığı için L19 kayıtları `oturum2` olarak ayrı değerlendirilmiştir. Aynı cevap düzeni iki kümeye dağılmamıştır. Eşikler ve yöntemler geliştirme kümesinde seçildi; final testi sabit parametrelerle gerçekleştirildi. İlk ekran denemelerine ait üç görüntü veri setine ve ölçümlere dahil değildir.

## 4. Başarı ölçütleri

Soru doğruluğu, doğru tahmin sayısının toplam soru sayısına bölünmesiyle hesaplandı. Köşe bulunamayan fotoğrafın on sorusu ve belirsiz tahminler yanlış sayıldı. İki veya daha fazla işaret içeren etiketler değerlendirmede `çoklu` sınıfına dönüştürülür; çoklu işarette tam harf kombinasyonu doğruluğu ölçülmemektedir.

Boş ve çoklu sınıfları için ayrı ayrı kesinlik P = TP / (TP + FP), duyarlılık R = TP / (TP + FN) ve F1 = 2PR / (P + R) hesaplandı.

## 5. Geliştirme deneyleri

İki karşılaştırma aynı 70 fotoğraflık geliştirme kümesinde yapılmıştır.

| Deney | Yöntem | Doğru / toplam | Doğruluk | Okunamayan fotoğraf | Boş F1 | Çoklu F1 |
|---|---|---:|---:|---:|---:|---:|
| Köşe bulucu | V1 (eski kare filtresi) | 140/700 | %20,00 | 56 | 0,333 | 0,333 |
| Köşe bulucu | V2 (dışbükey dörtgen ve ölçek normalleştirme) | 677/700 | %96,71 | 1 | 0,995 | 1,000 |
| Aydınlatma | Düzeltme kapalı | 663/700 | %94,71 | 1 | 0,966 | 0,935 |
| Aydınlatma | Düzeltme açık (son yöntem) | 677/700 | %96,71 | 1 | 0,995 | 1,000 |

V1 ve V2 karşılaştırması kayıtlı eski ve yeni sürüm sonuçları üzerinden yapılmıştır; bu karşılaştırma yalnızca tek bir eşik parametresinin etkisini izole eden deney değildir. V2 ile eğik çekimlerde dörtgen adaylarını seçme başarısı arttı. Aydınlatma düzeltmesi açıkken 14 soru daha doğru okundu ve doğruluk 2 yüzde puan yükseldi. Bu nedenle son yöntemde V2 ve aydınlatma düzeltmesi kullanıldı.

| Geliştirme koşulu | Doğru / toplam | Doğruluk |
|---|---:|---:|
| Dik aydınlık | 140/140 | %100,00 |
| Sağa eğik aydınlık | 139/140 | %99,29 |
| Sola eğik aydınlık | 129/140 | %92,14 |
| Sağa eğik loş | 130/140 | %92,86 |
| Sola eğik loş | 139/140 | %99,29 |

Deney kayıtları: `results/evaluate_gelistirme_v1_eski_kose_bulucu.csv`, `results/evaluate_gelistirme_aydinliksiz.csv` ve `results/evaluate_gelistirme.csv`.

## 6. Final test sonuçları

Son yöntem `python tools/evaluate.py --kume test` komutuyla çalıştırıldı. Eşikler 0,10 ve 0,25 olarak sabit tutuldu.

| Ölçüm | Sonuç |
|---|---:|
| Genel doğruluk | 287/300 (%95,67) |
| Yanlış soru (belirsiz ve okunamayan dahil) | 13 |
| Belirsiz cevap | 2 |
| Okunamayan fotoğraf | 1/30 |
| Tek işaretli sorularda doğru | 222/230 (%96,52) |

| Sınıf | TP | FP | FN | Kesinlik | Duyarlılık | F1 |
|---|---:|---:|---:|---:|---:|---:|
| Boş | 42 | 1 | 3 | 0,977 | 0,933 | 0,955 |
| Çoklu | 23 | 0 | 2 | 1,000 | 0,920 | 0,958 |

| Test koşulu | Doğru / toplam | Doğruluk |
|---|---:|---:|
| Dik aydınlık | 49/50 | %98 |
| Sağa eğik aydınlık | 50/50 | %100 |
| Sola eğik aydınlık | 48/50 | %96 |
| Sağa eğik loş | 50/50 | %100 |
| Sola eğik loş | 50/50 | %100 |
| İkinci oturum (L19) | 40/50 | %80 |

Ayrıntılı sonuçlar: [evaluate_test.csv](results/evaluate_test.csv). Geliştirme ve final test doğrulukları arasında yaklaşık 1,05 yüzde puan fark vardır. Bu sonuç mevcut veri üzerinde yöntemin benzer performans gösterdiğini belirtir; farklı form tasarımları veya geniş ölçekli gerçek sınavlar için genel başarı garantisi vermez.

## 7. Hata analizi ve ileri hedef

| Örnek | Hata | Açıklama |
|---|---|---|
| L19_DIKEY.jpg | 10 soru okunamadı | Dört köşe işareti bulunamadı, homografi uygulanamadı. |
| L18_DIKEY.jpg, soru 1 | E → belirsiz | Doluluk değerleri kesin tek şık kararı için yeterli olmadı. |
| L21_AYDINLIKSOL.jpg, soru 2 | A → boş | İşaret doluluk eşiğini geçmedi. |
| L21_AYDINLIKSOL.jpg, soru 4 | B → belirsiz | Kesin tek şık kararı üretilemedi. |
| L08_LOSSAG.jpg (geliştirme) | 10 soru okunamadı | Köşe tespit hatası. |

L19_DIKEY görüntüsünün paylaşılan WebP kopyasında aynı kodla hata tekrar üretildi. Uyarlamalı eşiklemeden sonra `RETR_EXTERNAL` ile elde edilen 27 dış kontur içinden yalnızca bir dörtgen aday filtreleri geçti. Bu büyük aday görüntünün büyük kısmını çevrelemektedir. Desenli koyu arka plan ve dış kontur hiyerarşisi nedeniyle formun gerçek köşe işaretleri dış kontur listesinde ayrı adaylar olarak seçilememiş olabilir. Bu açıklama WebP kopyasındaki ara çıktılara dayanır; orijinal JPG üzerindeki aday sayısı ayrıca ölçülmemiştir.

- [Başarısız örnek girdi](results/ornekler/L19_DIKEY_girdi.webp)
- [Uyarlamalı eşikleme çıktısı](results/ornekler/L19_DIKEY_esikleme.png)
- [En büyük dış kontur (kırmızı)](results/ornekler/L19_DIKEY_dis_kontur.png)
- [Başarılı L19 örneği](results/ornekler/L19_basarili_girdi.webp) → [hizalama](results/ornekler/L19_basarili_hizalama.png) → [doluluk işaretleri](results/ornekler/L19_basarili_sonuc.png)

Başarılı örnek de paylaşılan WebP kopyasıyla, aynı algoritma kullanılarak üretilmiştir. Bu görseller ek hata analizi içindir; resmi test CSV'sini değiştirmez. Sonuç görselinde yeşil dolu, turuncu belirsiz, gri boş baloncukları gösterir.

İleri hedef kapsamında silinti ve farklı kalemlerle işaretlenmiş cevaplara karşı iki eşikli belirsizlik kararı uygulanmıştır. Geliştirme kümesinde 12, testte 2 belirsiz tahmin oluştu. Ancak bağımsız belirsizlik etiketi bulunmadığından silinti veya kalem türü başına ayrı bir başarı oranı hesaplanmamıştır. Bu özellik kesin bir cevap vermek yerine şüpheli işaretleri kullanıcıya bildirmeyi amaçlamaktadır.

## 8. Sınırlamalar ve sonuç

Sistem sabit form şablonuna ve görünür köşe işaretlerine bağlıdır. Desenli arka planlar, çok eğik çekimler ve zayıf işaretler hataya neden olabilir. İkinci oturum yalnızca bir farklı cevap düzeni içerdiğinden yeni çekimlere ilişkin sonuç sınırlıdır. Gelecekte form bölgesinin arka plandan daha güvenilir ayrılması, silinti örneklerinin ayrı etiketlenmesi ve yeni oturum sayısının artırılması denenebilir. Bu değişiklikler mevcut final testi sonrasında uygulanmamıştır.

Sonuç olarak klasik görüntü işleme kullanarak temel hedefi gerçekleştirdik. 30 test fotoğrafında 300 sorunun 287'si doğru okundu. Başarısız görüntü dahil edilerek %95,67 doğruluk elde edildi. Geliştirme deneyleri köşe tespiti ve aydınlatma düzeltmesinin sistem için önemli olduğunu gösterdi.

## 9. Ekip katkıları

| Ekip üyesi | GitHub | Görev alanı |
|---|---|---|
| İrem Erdem | ierdem66 | Form şablonu, veri çekimi ve hizalama (Issue #1 ve #3). |
| Yavuz Mehmet Alkan | ymehmetalkan | Doluluk ölçümü, değerlendirme ve yöntem deneyleri (Issue #2 ve #6); etiket kontrolü. |

Görev alanları mevcut proje açıklaması ve görev paylaşımı kayıtlarına dayanmaktadır. Her üyenin gerçekleştirdiği somut değişiklikler ve PR bağlantıları ekipçe kontrol edilerek bu bölüme eklenmelidir.

## 10. Tekrarlanabilir çalıştırma

Repo kökünde `pip install -r requirements.txt` komutuyla bağımlılıklar kurulur. Veri seti `data/README.md` içindeki bağlantıdan indirilerek `data/` klasörüne yerleştirilir.

```bash
python src/reader.py data/ekran_denemesi/ornek1.jpeg
python tools/evaluate.py --kume gelistirme
python tools/evaluate.py --kume gelistirme --aydinlik_yok
python tools/evaluate.py --kume test
```

Test sonuçlarına göre eşikler yeniden belirlenmemelidir. Yapay zekâ desteği `YapayZeka.md` dosyasında ayrıca kaydedilir.
