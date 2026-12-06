import json
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SCALE = 0.5  # 2480x3508 yerine 1240x1754'e düzelt (hız için)

# Eşikler: geliştirme verisindeki oran dağılımına bakarak ayarlanacak
T_LO = 0.10
T_HI = 0.25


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


def order_points(pts):
    """tl, tr, br, bl sırası."""
    s = pts.sum(axis=1)
    d = np.diff(pts, axis=1).ravel()  # y - x
    return np.float32([pts[np.argmin(s)], pts[np.argmin(d)],
                       pts[np.argmax(s)], pts[np.argmax(d)]])


def find_markers(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    th = cv2.adaptiveThreshold(blur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                               cv2.THRESH_BINARY_INV, 51, 10)
    cnts, _ = cv2.findContours(th, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cands = []
    for c in cnts:
        area = cv2.contourArea(c)
        x, y, w, h = cv2.boundingRect(c)
        if area < 300 or h == 0 or not (0.8 < w / h < 1.25) or area / (w * h) < 0.85:
            continue
        cands.append((area, (x + w / 2, y + h / 2)))
    cands = sorted(cands, reverse=True)[:4]
    if len(cands) < 4:
        raise ValueError("4 köşe işareti bulunamadı")

    side = np.mean([np.sqrt(c[0]) for c in cands])
    pts = order_points(np.float32([c[1] for c in cands]))

    # Yön: beyaz noktalı işaret sağ-alt (index 2) olmalı
    r = max(2, int(side * 0.1))
    bright = []
    for (x, y) in pts:
        x, y = int(x), int(y)
        patch = gray[max(0, y - r):y + r, max(0, x - r):x + r]
        bright.append(patch.mean())
    idx = int(np.argmax(bright))
    return np.roll(pts, (2 - idx) % 4, axis=0)


def warp(img, layout):
    W, H = layout["size"]
    s = layout["marker_size"]
    c = layout["marker_corners_topleft"]
    ctr = lambda k: (c[k][0] + s / 2, c[k][1] + s / 2)
    dst = np.float32([ctr("tl"), ctr("tr"), ctr("br"), ctr("bl")]) * SCALE
    Hm = cv2.getPerspectiveTransform(find_markers(img), dst)
    return cv2.warpPerspective(img, Hm, (int(W * SCALE), int(H * SCALE)))


def bubble_radius(layout):
    return int((layout["bubble_radius"] + 4) * SCALE)


def fill_ratios(warped, layout):
    gray = cv2.cvtColor(warped, cv2.COLOR_BGR2GRAY)

    # Arka plan aydınlatmasını kestir ve böl: gölge/gradyan düzelir
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61))
    bg = cv2.morphologyEx(gray, cv2.MORPH_CLOSE, k)
    norm = cv2.divide(gray, bg, scale=255)

    th = cv2.threshold(cv2.GaussianBlur(norm, (5, 5), 0), 0, 255,
                       cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)[1]

    r = bubble_radius(layout)
    raw = {}
    for b in layout["bubbles"]:
        mask = np.zeros_like(th)
        cv2.circle(mask, (int(b["x"] * SCALE), int(b["y"] * SCALE)), r, 255, -1)
        raw[(b["q"], b["choice"])] = (
            cv2.countNonZero(cv2.bitwise_and(th, mask)) / cv2.countNonZero(mask))

    # Satır tabanını (basılı çember çizgisi) çıkar
    ratios = {}
    for q in sorted({key[0] for key in raw}):
        keys = [key for key in raw if key[0] == q]
        base = float(np.median([raw[key] for key in keys]))
        for key in keys:
            ratios[key] = max(0.0, raw[key] - base)
    return ratios


def classify(ratios, n_q=10, choices="ABCDE", t_lo=T_LO, t_hi=T_HI):
    out = {}
    for q in range(1, n_q + 1):
        row = [ratios[(q, ch)] for ch in choices]
        dolu = [ch for ch, v in zip(choices, row) if v > t_hi]
        belirsiz = [ch for ch, v in zip(choices, row) if t_lo < v <= t_hi]
        if len(dolu) > 1:
            out[q] = "çoklu"
        elif len(dolu) == 1 and not belirsiz:
            out[q] = dolu[0]
        elif belirsiz:
            out[q] = "belirsiz"
        else:
            out[q] = "boş"
    return out


def draw_debug(warped, layout, ratios, t_lo=T_LO, t_hi=T_HI):
    """Yeşil=dolu, turuncu=belirsiz, gri=boş."""
    dbg = warped.copy()
    r = bubble_radius(layout)
    for b in layout["bubbles"]:
        v = ratios[(b["q"], b["choice"])]
        color = (0, 200, 0) if v > t_hi else (0, 165, 255) if v > t_lo else (160, 160, 160)
        cv2.circle(dbg, (int(b["x"] * SCALE), int(b["y"] * SCALE)), r, color, 2)
    return dbg


if __name__ == "__main__":
    img_path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data" / "ornek3.jpeg"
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