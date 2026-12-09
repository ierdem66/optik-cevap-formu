"""Değerlendirme: labels.csv'deki fotoğrafları okuyucuyla okur, etiketle karşılaştırır.

Kullanım (repo kökünde):
    python tools/evaluate.py                          # geliştirme kümesi (varsayılan)
    python tools/evaluate.py --t_lo 0.10 --t_hi 0.25  # eşik denemesi
    python tools/evaluate.py --kume test              # SADECE final için

Etiket: "-" boş, tek harf tek işaret, iki harf (AB) çoklu işaret.
Tahmin "belirsiz" ise yanlış sayılır ama ayrıca raporlanır.
"""
import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from align import warp                                      # noqa: E402
from measure import T_HI, T_LO, classify, fill_ratios      # noqa: E402
from reader import load_layout, read_image                 # noqa: E402


def etiket_sinifi(s):
    if s == "-":
        return "boş"
    return "çoklu" if len(s) > 1 else s


def prf(kayitlar, sinif):
    """Bir sınıf için kesinlik, duyarlılık ve F1."""
    tp = sum(1 for k in kayitlar if k["gercek"] == sinif and k["tahmin"] == sinif)
    fp = sum(1 for k in kayitlar if k["gercek"] != sinif and k["tahmin"] == sinif)
    fn = sum(1 for k in kayitlar if k["gercek"] == sinif and k["tahmin"] != sinif)
    kesin = tp / (tp + fp) if tp + fp else 0.0
    duyar = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * kesin * duyar / (kesin + duyar) if kesin + duyar else 0.0
    return tp, fp, fn, kesin, duyar, f1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kume", default="gelistirme", choices=["gelistirme", "test"])
    ap.add_argument("--t_lo", type=float, default=T_LO)
    ap.add_argument("--t_hi", type=float, default=T_HI)
    ap.add_argument("--aydinlik_yok", action="store_true",
                    help="aydınlatma düzeltmesini kapat (deney için)")
    a = ap.parse_args()

    if a.kume == "test":
        print("UYARI: Test kümesi. Bu sonuçlara bakarak eşik değiştirme!\n")

    layout = load_layout()
    with open(ROOT / "data" / "labels.csv", encoding="utf-8") as f:
        satirlar = [r for r in csv.DictReader(f) if r["kume"] == a.kume]
    print(f"Küme: {a.kume}, {len(satirlar)} fotoğraf, t_lo={a.t_lo}, t_hi={a.t_hi}\n")

    kayitlar, hatali = [], []
    for r in satirlar:
        img = read_image(ROOT / "data" / r["dosya"])
        if img is None:
            hatali.append((r["dosya"], "dosya okunamadı"))
            tahmin = {q: "hata" for q in range(1, 11)}
        else:
            try:
                ratios = fill_ratios(warp(img, layout), layout,
                                     aydinlik_duzelt=not a.aydinlik_yok)
                tahmin = classify(ratios, t_lo=a.t_lo, t_hi=a.t_hi)
            except ValueError as e:
                hatali.append((r["dosya"], str(e)))
                tahmin = {q: "hata" for q in range(1, 11)}
        for q in range(1, 11):
            kayitlar.append({
                "dosya": r["dosya"], "duzen": r["duzen_id"], "kosul": r["kosul"],
                "soru": q, "etiket": r[f"q{q}"],
                "gercek": etiket_sinifi(r[f"q{q}"]), "tahmin": tahmin[q]})

    n = len(kayitlar)
    dogru = sum(1 for k in kayitlar if k["gercek"] == k["tahmin"])
    belirsiz = sum(1 for k in kayitlar if k["tahmin"] == "belirsiz")
    print(f"GENEL: {dogru}/{n} soru doğru (%{100 * dogru / n:.1f}), "
          f"belirsiz: {belirsiz}, okunamayan fotoğraf: {len(hatali)}")
    for d, e in hatali:
        print("  OKUNAMADI:", d, "-", e)

    print("\nSINIF BAZLI (kesinlik / duyarlılık / F1)")
    for s in ("boş", "çoklu"):
        tp, fp, fn, p, rc, f1 = prf(kayitlar, s)
        print(f"  {s:6s} TP={tp} FP={fp} FN={fn}  P={p:.2f}  R={rc:.2f}  F1={f1:.2f}")
    tek = [k for k in kayitlar if len(k["gercek"]) == 1]
    tek_d = sum(1 for k in tek if k["gercek"] == k["tahmin"])
    print(f"  tek işaret: {tek_d}/{len(tek)} doğru")

    print("\nKOŞUL BAZLI doğruluk")
    grup = defaultdict(lambda: [0, 0])
    for k in kayitlar:
        grup[k["kosul"]][1] += 1
        grup[k["kosul"]][0] += k["gercek"] == k["tahmin"]
    for kosul, (d, t) in sorted(grup.items()):
        print(f"  {kosul:14s} {d}/{t}  (%{100 * d / t:.1f})")

    yanlis = [k for k in kayitlar if k["gercek"] != k["tahmin"]]
    print(f"\nYANLIŞ SORULAR ({len(yanlis)} adet, ilk 40):")
    for k in yanlis[:40]:
        print(f"  {k['dosya']:22s} q{k['soru']:<2d} gerçek={k['etiket']:3s} tahmin={k['tahmin']}")

    ek = "_aydinliksiz" if a.aydinlik_yok else ""
    cikti = ROOT / "results" / f"evaluate_{a.kume}{ek}.csv"
    cikti.parent.mkdir(exist_ok=True)
    with open(cikti, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(kayitlar[0].keys()))
        w.writeheader()
        w.writerows(kayitlar)
    print(f"\nAyrıntılı sonuç: {cikti.relative_to(ROOT)}")


if __name__ == "__main__":
    main()