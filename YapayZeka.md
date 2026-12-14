# Yapay zekâ kullanım kaydı

Proje 12 – Optik Cevap Formu Okuyucu

Bu kayıt, paylaşılan geçmiş sohbet ve 14 Aralık 2026 tarihli ChatGPT görüşmesi üzerinden hazırlanmıştır. Önceki görüşmenin kesin başlangıç ve bitiş tarihleri ile araç/model bilgisi belirli olmadığı için tahmini bilgi kesinmiş gibi yazılmamıştır. Öğrenci değerlendirmeleri ve katılımcı bilgileri ekip tarafından tamamlanacaktır.

## Oturum 1 — Aralık 2026 

### Oturum bilgileri

- Katılan öğrenci veya öğrenciler: İrem Erdem, Yavuz Mehmet Alkan
- Kullanılan araç ve biliniyorsa model: Paylaşılan yapay zekâ sohbeti; araç/model kesin olarak belirlenemedi.
- Çalışmanın amacı: Form okuyucunun tasarlanması, kodun geliştirilmesi, veri hazırlama, hata ayıklama, karşılaştırmalı deneyler ve proje belgeleri.
- İlgili uygulama commit’i veya pull request: `6b99b6e`, `c44079d`, `2391626`, `804aef2`, `1a7aa33`, `4e88bba`, `90b798a`, `5c1ed31` (paylaşılan terminal kayıtlarından; ekip ilgili PR'ları ekleyecek).

### Yapay zekâ katkısı

| İş | Katkı türü | İlgili dosya veya fonksiyon | Uygulama durumu |
|---|---|---|---|
| OMR işlem zincirinin açıklanması, sabit form şablonu ve koordinatların belirlenmesi | Kavram açıklama, yöntem önerisi, kod üretimi | `src/make_template.py`, `data/form_layout.json` | Kod önerildi; şablon ve koordinat dosyası mevcut. |
| Köşe işaretlerinin tespiti, form yönü ve homografi | Kod üretimi, hata ayıklama | `src/align.py`, `find_markers`, `warp` | Dosyaya uygulandı ve geliştirme verisinde test edildi. |
| Doluluk ölçümü, aydınlatma düzeltmesi ve iki eşikli karar | Kod üretimi, yöntem önerisi | `src/measure.py`, `fill_ratios`, `classify` | Dosyaya uygulandı ve geliştirme verisinde test edildi. |
| Dosya yolu ve görüntü okuma sorunları, kodun modüllere ayrılması | Hata ayıklama, kod üretimi | `src/reader.py`, `src/align.py`, `src/measure.py` | Dosyaya uygulandı; çalıştırma ve commit kayıtları mevcut. |
| Etiket oluşturma ve düzen bazında veri ayrımı | Test hazırlama, kod üretimi | `tools/make_labels.py`, `data/labels.csv` | 100 kayıt oluşturuldu. |
| Doğruluk, kesinlik, duyarlılık ve F1 hesabı; köşe bulucu ve aydınlatma deneyleri | Test hazırlama, kod üretimi, sonuç yorumlama | `tools/evaluate.py`, `tools/debug_markers.py`, `results/` | Dosyaya uygulandı ve geliştirme deneyleri çalıştırıldı. |
| Git/GitHub işlemleri, bağımlılıklar ve veri açıklaması | Dokümantasyon | `README.md`, `data/README.md`, `requirements.txt`, `.gitignore` | Komutlar ve belge taslakları verildi; commit kayıtları mevcut. |
| Literatür araştırması ve ilk tablo taslağı | Literatür desteği | `Literatur.md` | Kaynaklar önerildi, taslak oluşturuldu; son düzenleme ikinci görüşmede yapıldı. |

### Yöntem ve ders kapsamına uygunluk

- Sabit şablon, gri tonlama, Gaussian filtreleme, uyarlamalı eşikleme, kontur analizi ve geometrik aday seçimi kullanıldı. Dört referans işaretinden homografi hesaplanarak form düzeltildi.
- Morfolojik kapama ile aydınlatma kestirimi, Otsu eşikleme, dairesel maske içinde piksel sayımı ve satır tabanı düzeltmesi önerildi ve uygulandı. Doluluk eşikleri geliştirme verisine göre seçildi.
- İlk öneride konturla her baloncuğu arama yaklaşımı vardı; sabit şablon bilgisi nedeniyle koordinat tabanlı ölçüme geçildi. İlk kare filtresi eğik çekimlerde yetersiz kaldığı için dörtgen aday yaklaşımı geliştirildi.
- Literatürde öğrenilen sınıflandırıcılar incelendi, fakat proje algoritmasına CNN, OCR, SVM veya başka öğrenilen bir sınıflandırıcı eklenmedi.

### Literatür taramasına yapay zekâ katkısı

| Kaynak veya arama konusu | Yapay zekânın yaptığı işlem | Erişim ve doğrulama durumu | Literatur.md dosyasına katkı |
|---|---|---|---|
| Hernández-Mier vd.; Küçükkara ve Tümer; Saengtongsrikamon vd.; Neupane | Kaynak bulma, yöntem ve sonuç özeti | İlk aşamada özet/arama sonucu; sonraki yanıtta tam metin erişimi bildirildi. Öğrenci doğrulaması bu kayıtta teyit edilmemiştir. | Önerildi, ilk taslak oluşturuldu. |
| Afifi ve Hussain | Kaynak bulma ve öğrenen yöntemlerle karşılaştırma | Özet okunduğu bildirildi; ilk taslakta ayrıntılar açık bırakıldı. | Önerildi. |

### Doğrulama ve açık sorunlar

- Geliştirme kümesinde 70 fotoğraf ve 700 soru değerlendirildi. Eski köşe bulucu 140/700 (%20), yeni köşe bulucu 677/700 (%96,71) doğru sonuç verdi. Aydınlatma düzeltmesi kapalıyken 663/700 (%94,71) elde edildi.
- Güncel geliştirme sonuçlarında bir fotoğraf okunamadı, 12 tahmin belirsizdi. İlk oturumda test fotoğrafları henüz ayrı bir çekim oturumu içermiyordu.
- İlk okuyucu taslağında dosya yolu, fotoğraf argümanı ve form boyutu/şık sayısı ile ilgili uyarlamalar gerekti. İlk kod önerilerinin hepsi nihai sürümde kullanılmadı.
- GitHub'daki bütün PR incelemeleri ve kaynakların öğrenciler tarafından okunması bu kayıtla bağımsız olarak doğrulanmış değildir.

### Öğrencinin dolduracağı bölüm

- Yapay zekâ çıktısında neyi değiştirdik veya reddettik, neden?
İlk önerilen köşe tespit yönteminin yetersiz kalması nedeniyle farklı bir köşe tespit yöntemi kullandık. Doluluk eşiklerini geliştirme verisindeki sonuçlara göre belirledik.
- Hangi kodu ve sonucu kendimiz kontrol ettik?
Form okuyucu ve değerlendirme kodlarını kendi bilgisayarımızda çalıştırdık. Geliştirme ve test sonuçlarını, yanlış okunan soruları ve örnek görüntüleri kontrol ettik.
- Önerilen kaynaklardan hangilerini kendimiz okuyup doğruladık?
Her kaynağı özenle okuyup doğruladık.
- Yapay zekânın kaynak bilgisi veya yorumunda hangi düzeltmeleri yaptık?
Literatür metnini sadeleştirdik ve projemizde kullanılan klasik görüntü işleme yöntemlerine uygun şekilde düzenledik.
- Bu oturumda ne öğrendik?
Perspektif düzeltme, eşikleme, piksel doluluk oranı ve referans işareti tespiti yöntemlerini öğrendik. Ayrıca geliştirme ve test verilerinin ayrı tutulmasının önemini anladık.
- Kaydı kontrol eden öğrenciler:
İrem Erdem, Yavuz Mehmet Alkan

## Oturum 2 — 14 Aralık 2026

### Oturum bilgileri

- Katılan öğrenci veya öğrenciler: İrem Erdem, Yavuz Mehmet Alkan
- Kullanılan araç ve biliniyorsa model: ChatGPT, GPT-6.2.
- Çalışmanın amacı: Literatür dosyasının tamamlanması, proje kontrolü, ikinci test oturumu, final testi, hata analizi ve teslim belgeleri.
- İlgili uygulama commit’i veya pull request: `641712b` (literatür), `13a6760` (test oturumu), `f02eb1c` (final rapor); ekip son dokümantasyon commit'ini ve PR bağlantılarını ekleyecek.

### Yapay zekâ katkısı

| İş | Katkı türü | İlgili dosya veya fonksiyon | Uygulama durumu |
|---|---|---|---|
| Beş kaynağın tabloya alınması, kaynak bilgilerinin karşılaştırılması ve metnin sadeleştirilmesi | Literatür desteği, dokümantasyon | `Literatur.md` | Dosya hazırlandı ve repoya eklendi. Öğrenci kaynak kontrolü ayrıca yapılmalıdır. |
| ZIP içindeki kod, etiket ve deney sonuçlarının incelenmesi | Hata ayıklama, sonuç yorumlama | `src/`, `tools/`, `data/labels.csv`, `results/` | Paylaşılan örnekler ve CSV dosyaları incelendi; tüm fotoğraflar mevcut değildi. |
| Yeni test çekim oturumunun planlanması | Test hazırlama | `data/labels.csv`, `tools/make_labels.py`, `data/README.md` | L19 için beş yeni fotoğraf çekildiği ve dosyaların değiştirildiği kullanıcı tarafından bildirildi. Etiket kodu çalıştırıldı; 100 satır üretildi. |
| Final test komutu ve sonuçların yorumlanması | Test hazırlama, sonuç yorumlama | `tools/evaluate.py`, `results/evaluate_test.csv` | Test kullanıcı bilgisayarında çalıştırıldı; terminal ve CSV sonuçları paylaşıldı. |
| Başarısız L19 görüntüsünün incelenmesi ve örnek ara çıktılar | Hata ayıklama, sonuç yorumlama | `src/align.py`, `results/ornekler/` | Paylaşılan WebP kopyasında köşe tespit hatası yeniden üretildiği bildirildi; örnek görseller hazırlandı. |
| Final raporu ve README güncellemesi, Git işlemlerinin açıklanması | Dokümantasyon | `Rapor.md`, `README.md`, `YapayZeka.md` | Rapor repoya eklendi; README ve bu kayıt teslim için hazırlandı. Temiz kurulum henüz doğrulanmadı. |

### Yöntem ve ders kapsamına uygunluk

- Mevcut klasik görüntü işleme yöntemi korundu. Testten önce yalnızca yeni çekim ve etiket oturumu bilgileri güncellendi; okuyucu algoritmasına veya eşiklere müdahale edilmedi.
- Testte kullanılan eşikler `T_LO=0.10`, `T_HI=0.25` olarak sabit tutuldu. Başarısız fotoğraf testten çıkarılmadı ve test sonrasında parametre değiştirilmesi önerilmedi.
- Öğrenen yöntemler yalnızca literatür karşılaştırmasında yer aldı; çalışma zamanında yapay zekâ ile görüntü yorumlama yapılmadı.

### Literatür taramasına yapay zekâ katkısı

| Kaynak veya arama konusu | Yapay zekânın yaptığı işlem | Erişim ve doğrulama durumu | Literatur.md dosyasına katkı |
|---|---|---|---|
| Hernández-Mier vd. (2025) | Künye, yöntem ve deney sonuçlarını özetleme; oranı yeniden hesaplama | Önceki yanıt tam metin kontrolü yapıldığını bildiriyor. %99,95 bildirimi ile verilen sayılardan hesaplanan yaklaşık %99,92 farkı not edildi. | Dosyaya eklendi. |
| Küçükkara ve Tümer (2018) | DOI, yöntem ve tarayıcı verisi hakkında özet | Önceki yanıt tam metin kontrolü yapıldığını bildiriyor; öğrencinin kaynağı okuması ayrıca gerekli. | Dosyaya eklendi. |
| Afifi ve Hussain (2019) | Dergi künyesi ve öğrenen yöntemlerin karşılaştırılması | Dergi kaydı ve erişilebilir ön baskı üzerinden inceleme yapıldığı bildirildi; yayımlanan tam metin ile ön baskı aynı sürüm olarak gösterilmedi. | Dosyaya eklendi. |
| Saengtongsrikamon vd. (2009) | Künye, tarayıcı deneyleri, sınırlılık özeti | Önceki yanıt tam metin kontrolü yapıldığını bildiriyor; arşiv ile PDF arasındaki sayı bilgisi farkı not edildi. | Dosyaya eklendi. |
| Neupane (2012) | Proje raporu, yöntem ve sonuç incelemesi | Önceki yanıt tam metin kontrolü yapıldığını bildiriyor; 4644/4646 oranının yaklaşık %99,96 olduğu not edildi. | Dosyaya eklendi. |

### Doğrulama ve açık sorunlar

- Test terminal çıktısı: 30 fotoğraf, 287/300 doğru (%95,67), 2 belirsiz tahmin, 1 okunamayan fotoğraf. Boş F1 yaklaşık 0,955; çoklu işaret F1 yaklaşık 0,958.
- L19_DIKEY görüntüsünde dört köşe işareti bulunamadı. Paylaşılan WebP kopyasındaki desenli koyu arka planın dış kontur tespitine etkisi olası neden olarak incelendi. Orijinal JPG üzerindeki aday sayısı ayrıca ölçülmedi.
- Yeni oturumda beş görüntüden 40/50 soru doğru okundu. Işık/açı kategorileri eski dosya adlarıyla kesin eşleşmediği için ikinci oturum ayrı `oturum2` koşulu olarak kaydedildi.
- Yapay zekâ ilk olarak 30 test fotoğrafının yeniden çekilmesini önermişti. Yönergede en az bir yeni çekim oturumu istendiği için yalnızca L19'un beş fotoğrafının yeniden çekilmesi tercih edildi.
- Tam veri setinin bulut erişimi, temiz klondan tekrar çalıştırma ve öğrencilerin kişisel kaynak doğrulaması ekip tarafından kontrol edilmelidir. Görsel dosya adlarının rapordaki bağlantılarla eşleşmesi de son kontrolde doğrulanacaktır.

### Öğrencinin dolduracağı bölüm

- Yapay zekâ çıktısında neyi değiştirdik veya reddettik, neden?
30 test fotoğrafının tamamını yeniden çekmek yerine yalnızca L19 formunun fotoğraflarını yeniden çektik. Böylece yeni çekim oturumu şartını veri ayrımını bozmadan karşıladık.
- Hangi kodu ve sonucu kendimiz kontrol ettik?
Etiket oluşturma ve değerlendirme kodlarını çalıştırdık. Final testinde 300 sorudan 287'sinin doğru okunduğunu ve %95,67 doğruluk elde edildiğini gördük.
- Önerilen kaynaklardan hangilerini kendimiz okuyup doğruladık?
Literatür kaynaklarının doğrulanmasında yapay zekâ desteği aldık.
- Yapay zekânın kaynak bilgisi veya yorumunda hangi düzeltmeleri yaptık?
Literatür metnini daha anlaşılır hale getirdik ve projemizle ilgili yöntemlere odaklandık.
- Bu oturumda ne öğrendik?
Farklı çekim koşullarının köşe tespitini etkileyebildiğini, test sonuçlarının nasıl değerlendirildiğini ve test sonrasında algoritmanın eşik değerlerinin değiştirilmemesi gerektiğini öğrendik.
- Kaydı kontrol eden öğrenciler: İrem Erdem, Yavuz Mehmet Alkan
