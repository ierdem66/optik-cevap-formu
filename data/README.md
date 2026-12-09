# Veri açıklaması

## Kim, nasıl, hangi koşullarda üretti

- Form: `data/form_template.png` (A4, 10 soru, 5 şık). `src/make_template.py` ile üretildi,
  baloncuk konumları `data/form_layout.json` dosyasındadır.
- Formlar yazıcıdan A4 ve %100 ölçekte basıldı, 20 kâğıt kalemle elle dolduruldu
  (kalem türleri: tükenmez, kurşun, jel/keçeli; kullanılan tükenmez kalem lacivert mürekkeplidir).
- Her kâğıt 5 koşulda telefonla çekildi: 20 düzen × 5 koşul = 100 fotoğraf.
- Çekimler 7-8 Aralık 2026 gecesi tek oturumda yapıldı. Çekim: İrem Erdem tarafından iPhone 17 Pro Max ile yapıldı.
- Fotoğraf boyutu 5712×4284 piksel, JPEG. Telefondan bilgisayara aktarılırken fotoğrafların formatı HEIC'ten JPEG'e dönüştürüldü.
- Fotoğraflarda kişi yüzü yoktur.
- Boyut nedeniyle (yaklaşık 311 MB) fotoğraflar repoda değildir. Şu adresten indirilebilir:
  https://1drv.ms/f/c/de9e313a9a9bb7ca/IgBG-zmmbM9bQpheTNm-z17BAUHkNkaBqbul9IxDMMCOlGw?e=12JLE8
  İndirdikten sonra `data/` klasörüne koyun.

## Çekim koşulları

| Dosya adındaki kod | Koşul |
|---|---|
| `DIKEY` | Aydınlık, telefon tam üstten dik |
| `AYDINLIKSOL` | Aydınlık, sola yatık |
| `AYDINLIKSAG` | Aydınlık, sağa yatık |
| `LOSSOL` | Loş ışık, sola yatık |
| `LOSSAG` | Loş ışık, sağa yatık |

Dosya adı biçimi: `L04_DIKEY.jpg` (düzen kodu + koşul).

## Cevap düzenleri

20 farklı düzen (L04-L23). L01-L03 numaraları kullanılmadı (ekran fotoğrafları için ayrıldı,
bkz. aşağıdaki "Ekran denemesi").
Düzenlerde şunlar bulunur: tam dolu, yarısı boş, tamamen boş, çift işaret, yarım doldurma,
silinti (L17: 3 soru, L18: 2 soru, kurşun kalem) ve karışık düzenler.
Her düzenin cevapları `tools/make_labels.py` içindeki tabloda tanımlıdır.

## Etiket biçimi: `labels.csv`

Sütunlar: `dosya, oturum, duzen_id, kume, kosul, q1 ... q10`

- `q1..q10`: o sorudaki doğru cevap.
  - Tek harf (`A`-`E`): tek işaret
  - `-`: boş soru
  - İki harf (`AB`): çift işaret
  - Silinti olan sorularda etikete silme sonrası bırakılan **son cevap** yazıldı.
- `kume`: `gelistirme` veya `test`.
- `oturum`: şu an hepsi `1` (tek çekim oturumu).

Etiketler kâğıtlar doldurulurken uygulanan düzenden (`tools/make_labels.py`) üretildi.
Etiket kontrolü: Yavuz Mehmet Alkan tarafından kontrol edildi.

## Geliştirme ve test ayrımı

Ayrım düzen bazındadır; aynı düzenin hiçbir fotoğrafı iki kümeye dağılmaz.

| Küme | Düzenler | Fotoğraf |
|---|---|---|
| Geliştirme (%70) | L04-L17 | 70 |
| Test (%30) | L18-L23 | 30 |

Eşikler (`T_LO`, `T_HI`) ve yöntem seçimleri yalnızca geliştirme kümesine bakılarak belirlenmelidir.
Test kümesi yalnızca son değerlendirmede çalıştırılır:
`python tools/evaluate.py --kume test`

**Sınırlama:** Test fotoğrafları da geliştirme fotoğraflarıyla aynı gece çekildi,
ayrı bir çekim oturumu değildir.

## Ekran denemesi

`data/ekran_denemesi/` altındaki 3 fotoğraf (`ornek1-3.jpeg`) bir ekrandan çekilmiştir
(dalga/moiré desenli). İlk kod denemeleri içindir, `labels.csv`'ye dahil değildir ve
geliştirme/test kümesinde sayılmaz.
Cevapları: ornek1 `B C D E C E A B C D`, ornek2 `A B C D E D C B C D`, ornek3 hepsi `A`.