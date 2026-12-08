"""Köşe bulucuyu görsel olarak denetler: adayları ve seçilen 4 köşeyi çizer.

Kullanım (repo kökünde):
    python tools/debug_markers.py L04_AYDINLIKSOL.jpg L05_LOSSAG.jpg
Çıktı: results/marker_debug/<ad>.png  (sarı = aday, kırmızı = seçilen köşe, numara = sıra)
"""
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from align import _kare_adaylari, find_markers  # noqa: E402
from reader import read_image, write_image      # noqa: E402

out_dir = ROOT / "results" / "marker_debug"
out_dir.mkdir(parents=True, exist_ok=True)

for ad in sys.argv[1:]:
    img = read_image(ROOT / "data" / ad)
    if img is None:
        print(ad, ": okunamadı")
        continue
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    adaylar = _kare_adaylari(gray)
    dbg = img.copy()
    kalin = max(3, img.shape[1] // 400)
    for a in adaylar:
        r = int(np.sqrt(a["area"]) * 0.8)
        cv2.circle(dbg, (int(a["c"][0]), int(a["c"][1])), r, (0, 255, 255), kalin)
    try:
        pts = find_markers(img)
        for i, (x, y) in enumerate(pts):
            cv2.circle(dbg, (int(x), int(y)), kalin * 5, (0, 0, 255), kalin)
            cv2.putText(dbg, str(i), (int(x) + 20, int(y) - 20), cv2.FONT_HERSHEY_SIMPLEX,
                        kalin / 1.5, (0, 0, 255), kalin)
        durum = "4 köşe bulundu (0=sol-üst,1=sağ-üst,2=sağ-alt(beyaz noktalı),3=sol-alt olmalı)"
    except ValueError as e:
        durum = f"HATA: {e}"
    print(f"{ad}: {len(adaylar)} aday, {durum}, boyut={img.shape[1]}x{img.shape[0]}")
    k = 1600 / img.shape[1]
    write_image(out_dir / (Path(ad).stem + ".png"), cv2.resize(dbg, None, fx=k, fy=k))