"""Hizalama: köşe işaretlerini bulma ve formu şablon düzenine getirme."""
import cv2
import numpy as np

SCALE = 0.5  # 2480x3508 yerine 1240x1754'e düzelt (hız için)


def order_points(pts):
    """tl, tr, br, bl sırası."""
    s = pts.sum(axis=1)
    d = np.diff(pts, axis=1).ravel()  # y - x
    return np.float32([pts[np.argmin(s)], pts[np.argmin(d)],
                       pts[np.argmax(s)], pts[np.argmax(d)]])


def find_markers(img):
    """4 köşe karesini bulur; beyaz noktalı olanı sağ-alta gelecek şekilde döndürür."""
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
    """Fotoğrafı şablon koordinatlarına (SCALE ile küçültülmüş) düzleştirir."""
    W, H = layout["size"]
    s = layout["marker_size"]
    c = layout["marker_corners_topleft"]
    ctr = lambda k: (c[k][0] + s / 2, c[k][1] + s / 2)
    dst = np.float32([ctr("tl"), ctr("tr"), ctr("br"), ctr("bl")]) * SCALE
    Hm = cv2.getPerspectiveTransform(find_markers(img), dst)
    return cv2.warpPerspective(img, Hm, (int(W * SCALE), int(H * SCALE)))