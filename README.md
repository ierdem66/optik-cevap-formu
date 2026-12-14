# Optik Cevap Formu Okuyucu

Digital Image Processing dersi dönem projesi (Proje 12: Optik cevap formu okuyucu).

Telefonla çekilmiş 10 soruluk, 5 şıklı bir cevap formunun fotoğrafından her soru için
cevabı çıkarır: işaretli şık (A-E), boş, çoklu işaret veya belirsiz.
Yalnızca klasik görüntü işleme kullanılır (derin öğrenme, OCR ve öğrenen sınıflandırıcı yoktur).

## Ekip

| Ad | GitHub |
|---|---|
| İrem Erdem | ierdem66 |
| Yavuz Mehmet Alkan | ymehmetalkan |

Ekip iki kişiden oluşmaktadır.

## Yöntem özeti

1. **Köşe işareti bulma** (`src/align.py`): Gri tonlama, uyarlamalı eşikleme ve kontur analiziyle
   koyu, dışbükey dörtgen adayları bulunur. Alanı ve koyuluğu uygun dörtlü seçilir.
   Sağ alttaki beyaz noktalı köşe, kâğıdın hangi yöne döndüğünü belirler.
2. **Perspektif düzeltme** (`src/align.py`): Dört köşeden homografi hesaplanır, form şablon düzenine getirilir.
3. **Doluluk ölçümü** (`src/measure.py`): Arka plan aydınlatması morfolojik kapamayla kestirilip bölünür,
   Otsu eşiği uygulanır. Her baloncuk için doluluk oranı hesaplanır, satırın taban değeri çıkarılır.
4. **Sınıflandırma** (`src/measure.py`): `T_LO=0.10` ve `T_HI=0.25` eşikleriyle boş / belirsiz / dolu / çoklu kararı verilir.

Form şablonu `src/make_template.py` ile üretilir (`data/form_template.png`, `data/form_layout.json`).

## Kurulum

Python 3.10 ile denenmiştir. Python 3.10 kullanılması önerilir (NumPy 1.26.4 ile uyumluluk için).

```
pip install -r requirements.txt
```

## Çalıştırma

Tek fotoğraf (repo kökünden):

```
python src/reader.py data/ekran_denemesi/ornek1.jpeg
```

Çıktılar `results/warped.png` (düzleştirilmiş form) ve `results/debug.png` (baloncuk işaretleri) dosyalarına yazılır.
Terminalde her sorunun sonucu ve doluluk oranları görünür.

Tam veri seti indirildikten sonra etiketli kümeleri değerlendirme:

```
python tools/evaluate.py --kume gelistirme
python tools/evaluate.py --kume gelistirme --aydinlik_yok
python tools/evaluate.py --kume test
```

Köşe bulucuyu görsel denetleme:

```
python tools/debug_markers.py L04_AYDINLIKSOL.jpg
```

## Veri

100 fotoğraf (20 cevap düzeni × 5 fotoğraf). Geliştirme: 70 fotoğraf (L04–L17); test: 30 fotoğraf (L18–L23). L19 test formunun 5 fotoğrafı ikinci bir çekim oturumunda yeniden çekilmiştir. Tam veri seti boyut nedeniyle repoda değildir; `data/ekran_denemesi/` altında örnek fotoğraflar bulunmaktadır.
İndirme bağlantısı: [OneDrive veri seti](https://1drv.ms/f/c/de9e313a9a9bb7ca/IgBG-zmmbM9bQpheTNm-z17BAUHkNkaBqbul9IxDMMCOlGw?e=12JLE8). İndirilen 100 JPG dosyasını doğrudan `data/` klasörüne yerleştirin.

Ayrıntılar: `data/README.md`. Etiketler: `data/labels.csv`.

## Sonuçlar

Geliştirme kümesi (L04-L17, 70 fotoğraf, 700 soru):

| Köşe bulucu | Doğruluk | Okunamayan fotoğraf |
|---|---|---|
| v1 (kare filtresi) | %20,0 | 56 |
| v2 (dışbükey dörtgen, çözünürlük normalleştirme) | %96,7 | 1 |

v2 için boş sınıfı F1 = 0,995, çoklu sınıfı F1 = 1,000.

| Aydınlatma düzeltmesi (v2) | Doğru / toplam | Doğruluk |
|---|---:|---:|
| Kapalı | 663/700 | %94,71 |
| Açık | 677/700 | %96,71 |

Final test kümesi (L18–L23, 30 fotoğraf, 300 soru):

| Ölçüm | Sonuç |
|---|---:|
| Doğruluk | 287/300 (%95,67) |
| Boş cevap F1 | 0,955 |
| Çoklu işaret F1 | 0,958 |
| Belirsiz tahmin | 2 |
| Okunamayan fotoğraf | 1/30 |

Final testinde eşikler değiştirilmemiştir. Okunamayan formun 10 sorusu da hata olarak hesaba katılmıştır.
Ayrıntılar: [Rapor.md](Rapor.md), [test sonuçları](results/evaluate_test.csv), [geliştirme sonuçları](results/evaluate_gelistirme.csv).

## Örnek çıktı

Aşağıdaki görseller, ikinci oturumdan paylaşılan bir fotoğrafın WebP kopyasında üretilmiştir.

[Orijinal görüntü kopyası](results/ornekler/L19_basarili_girdi.webp) → [Hizalama](results/ornekler/L19_basarili_hizalama.png) → [Sonuç](results/ornekler/L19_basarili_sonuc.png)

![Örnek optik okuma sonucu](results/ornekler/L19_basarili_sonuc.png)

Başarısız örnek: [L19_DIKEY](results/ornekler/L19_DIKEY_girdi.webp) ve [eşikleme çıktısı](results/ornekler/L19_DIKEY_esikleme.png).

## Bilinen sınırlamalar

- Aşırı eğik çekimde köşe işaretlerinden biri kaçabilir (örnek: `L08_LOSSAG.jpg`).
- Hafif doldurulmuş veya silinmiş işaretler "belirsiz" çıkabilir.
- Form düzeni sabittir (10 soru, 5 şık); farklı bir form için şablon yeniden üretilmelidir.
- Desenli koyu arka plan köşe tespitini engelleyebilir (örnek: `L19_DIKEY.jpg`).
- İkinci çekim oturumu yalnızca bir cevap düzeninden oluşur.
- Silinti ve kalem türü için ayrı doğruluk ölçümü yapılmamıştır.

Literatür: [Literatur.md](Literatur.md). Yapay zekâ kullanım kaydı: [YapayZeka.md](YapayZeka.md).
