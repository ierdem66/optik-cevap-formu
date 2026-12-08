# Optik Cevap Formu Okuyucu

Digital Image Processing dersi dönem projesi (Proje 12: Optik cevap formu okuyucu).

Telefonla çekilmiş 10 soruluk, 5 şıklı bir cevap formunun fotoğrafından her soru için
cevabı çıkarır: işaretli şık (A-E), boş, çoklu işaret veya belirsiz.
Yalnızca klasik görüntü işleme kullanılır (derin öğrenme, OCR ve öğrenen sınıflandırıcı yoktur).

## Ekip

| Ad | GitHub |
|---|---|
| Irem Erdem | ierdem66 |
| [Yavuz Mehmet Alkan] | [ymehmetalkan] |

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

Python 3.10 ile denenmiştir.

```
pip install -r requirements.txt
```

## Çalıştırma

Tek fotoğraf (repo kökünden):

```
python src/reader.py data/L04_DIKEY.jpg
```

Çıktılar `results/warped.png` (düzleştirilmiş form) ve `results/debug.png` (baloncuk işaretleri) dosyalarına yazılır.
Terminalde her sorunun sonucu ve doluluk oranları görünür.

Etiketli kümeyi değerlendirme (geliştirme kümesi):

```
python tools/evaluate.py
```

Köşe bulucuyu görsel denetleme:

```
python tools/debug_markers.py L04_AYDINLIKSOL.jpg
```

## Veri

100 fotoğraf (20 cevap düzeni × 5 koşul). Dosyalar boyut nedeniyle repoda değildir.
İndirme bağlantısı: [https://1drv.ms/f/c/de9e313a9a9bb7ca/IgBG-zmmbM9bQpheTNm-z17BAUHkNkaBqbul9IxDMMCOlGw?e=12JLE8]

Ayrıntılar: `data/README.md`. Etiketler: `data/labels.csv`.

## Sonuçlar

Geliştirme kümesi (L04-L17, 70 fotoğraf, 700 soru):

| Köşe bulucu | Doğruluk | Okunamayan fotoğraf |
|---|---|---|
| v1 (kare filtresi) | %20,0 | 56 |
| v2 (dışbükey dörtgen, çözünürlük normalleştirme) | %96,7 | 1 |

v2 için boş sınıfı F1 = 1,00, çoklu sınıfı F1 = 1,00.
Test kümesi (L18-L23) sonuçları: [final çalıştırmadan sonra DOLDUR]

## Bilinen sınırlamalar

- Aşırı eğik çekimde köşe işaretlerinden biri kaçabilir (örnek: `L08_LOSSAG.jpg`).
- Hafif doldurulmuş veya silinmiş işaretler "belirsiz" çıkabilir.
- Form düzeni sabittir (10 soru, 5 şık); farklı bir form için şablon yeniden üretilmelidir.
- Tüm fotoğraflar tek çekim gecesinde çekilmiştir.