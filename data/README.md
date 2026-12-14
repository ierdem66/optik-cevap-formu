# Veri açıklaması

## Kim, nasıl, hangi koşullarda üretti

- Form: `data/form_template.png` (A4, 10 soru, 5 şık). `src/make_template.py` ile üretildi,
  baloncuk konumları `data/form_layout.json` dosyasındadır.
- Formlar yazıcıdan A4 ve %100 ölçekte basıldı, 20 kâğıt kalemle elle dolduruldu
  (kalem türleri: tükenmez, kurşun, jel/keçeli; kullanılan tükenmez kalem lacivert mürekkeplidir).
- Her kâğıdın 5 fotoğrafı veri setinde yer alır: 20 düzen × 5 fotoğraf = 100 fotoğraf.
- İlk çekim oturumu 7-8 Aralık 2026 gecesi İrem Erdem tarafından iPhone 17 Pro Max ile yapıldı.
- İkinci çekim oturumunda (14 Aralık 2026) L19 test formu, cevapları değiştirilmeden farklı zeminlerde ve açılarda yeniden fotoğraflandı. Eski beş L19 fotoğrafının yerine yeni beş fotoğraf konuldu. Veri setinde ilk oturumdan 95, ikinci oturumdan 5 fotoğraf bulunur.
- İlk oturum fotoğrafları 5712×4284 piksel, JPEG biçimindedir. Telefondan bilgisayara aktarılırken HEIC formatından JPEG formatına dönüştürüldü. İkinci oturum için de JPEG dosyaları kullanılır.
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

Yukarıdaki koşul kodları ilk oturumu tanımlar. L19 için eski dosya adları korunmuştur; yeni fotoğraflardaki ışık ve yön koşullarının eski kodlarla birebir eşleştiği doğrulanmadığından `kosul` alanı `oturum2` olarak kaydedilir. İkinci oturum farklı arka planlar, üstten/eğik çekimler ve yatay yönelim içerir; koşul bazlı değerlendirmede ayrı grup olarak gösterilir.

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
- `oturum`: ilk çekim için `1`, L19 ikinci çekimi için `2`.
- `kosul`: ilk oturumun beş koşulundan biri veya `oturum2`.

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

Test kümesinde ilk oturumdan 25, ikinci oturumdan 5 fotoğraf vardır. Geliştirme kümesinde yalnızca ilk oturum fotoğrafları bulunur. İkinci oturum tek bir cevap düzenini içerdiği için yeni çekim koşullarına ilişkin genelleme sınırlıdır.

## Ekran denemesi

`data/ekran_denemesi/` altındaki 3 fotoğraf (`ornek1-3.jpeg`) bir ekrandan çekilmiştir
(dalga/moiré desenli). İlk kod denemeleri içindir, `labels.csv`'ye dahil değildir ve
geliştirme/test kümesinde sayılmaz.
Cevapları: ornek1 `B C D E C E A B C D`, ornek2 `A B C D E D C B C D`, ornek3 hepsi `A`.