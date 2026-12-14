"""Düzen tablosundan data/labels.csv üretir (data/ içinde bulunan L*.jpg dosyaları için).

Kullanım (repo kökünde):
    python tools/make_labels.py
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

# Düzen -> 10 sorunun cevabı. "-" boş, "AB" çift işaret.
# Silinti olan sorularda SONUNDA bıraktığın cevap yazılır.
DUZEN = {
    "L04": "A B C D E A B C D E",
    "L05": "E D C B A E D C B A",
    "L06": "B B B B B B B B B B",
    "L07": "C A E B D C A E B D",
    "L08": "D C B A E D C B A E",
    "L09": "A - C - E - B - D -",
    "L10": "- B - D - A - C - E",
    "L11": "- - - - - - - - - -",
    "L12": "A B AB D E CD A B C D",
    "L13": "AB C D BC E A DE B C A",
    "L14": "A B C D E A B C D AB",
    "L15": "C D E A B C D E A B",
    "L16": "B A D C E B A D C E",
    "L17": "A C B E D A C B E D",
    "L18": "E E D D C C B B A A",
    "L19": "A - AB C - E D - B CD",
    "L20": "B C A D - E AB C D A",
    "L21": "D A E B C D A - B E",
    "L22": "C C A A - - E E AB B",
    "L23": "A B - D CE A - C D E",
}
TEST = {"L18", "L19", "L20", "L21", "L22", "L23"}
KOSUL = {"DIKEY": "dik_aydinlik", "AYDINLIKSOL": "sol_aydinlik",
         "AYDINLIKSAG": "sag_aydinlik", "LOSSOL": "sol_los", "LOSSAG": "sag_los"}

rows = []
for f in sorted(DATA.glob("L*_*.jpg")):
    duzen, kod = f.stem.split("_", 1)
    if duzen not in DUZEN or kod not in KOSUL:
        print("Atlandı (tanınmayan ad):", f.name)
        continue
    # L19 fotoğrafları ikinci oturumda yenilendi; dosya adları korundu.
    oturum = 2 if duzen == "L19" else 1
    kosul = "oturum2" if oturum == 2 else KOSUL[kod]
    rows.append([f.name, oturum, duzen, "test" if duzen in TEST else "gelistirme",
                 kosul] + DUZEN[duzen].split())

with open(DATA / "labels.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["dosya", "oturum", "duzen_id", "kume", "kosul"] + [f"q{i}" for i in range(1, 11)])
    w.writerows(rows)
print(f"{len(rows)} satır yazıldı: data/labels.csv")