"""Komut satırı girişi: fotoğrafı okur, hizalar, ölçer, sonucu yazdırır.

Kullanım (repo kökünde):
    python src/reader.py data/ornek1.jpeg
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

from align import warp
from measure import T_HI, T_LO, classify, draw_debug, fill_ratios

ROOT = Path(__file__).resolve().parent.parent


def read_image(path):
    """Türkçe karakterli yollarda da çalışan okuma."""
    data = np.fromfile(str(path), dtype=np.uint8)
    if data.size == 0:
        return None
    return cv2.imdecode(data, cv2.IMREAD_COLOR)


def write_image(path, img):
    """Türkçe karakterli yollarda da çalışan yazma."""
    ok, buf = cv2.imencode(Path(path).suffix, img)
    if ok:
        buf.tofile(str(path))


def load_layout(path=None):
    path = path or (ROOT / "data" / "form_layout.json")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


if __name__ == "__main__":
    img_path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data" / "L04_LOSSAG.jpg"
    if not img_path.exists():
        sys.exit(f"Dosya yok: {img_path}")
    img = read_image(img_path)
    if img is None:
        sys.exit(f"Görüntü okunamadı: {img_path}")

    layout = load_layout()
    results_dir = ROOT / "results"
    results_dir.mkdir(exist_ok=True)

    w = warp(img, layout)
    ratios = fill_ratios(w, layout)
    write_image(results_dir / "warped.png", w)
    write_image(results_dir / "debug.png", draw_debug(w, layout, ratios))

    for q, ans in classify(ratios).items():
        print(f"{q:2d}. soru: {ans}")

    print(f"\nDoluluk oranları (A B C D E)   t_lo={T_LO}  t_hi={T_HI}")
    for q in range(1, 11):
        print(f"{q:2d}:", "  ".join(f"{ratios[(q, ch)]:.2f}" for ch in "ABCDE"))