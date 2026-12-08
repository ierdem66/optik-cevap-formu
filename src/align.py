"""Hizalama: köşe işaretlerini bulma ve formu şablon düzenine getirme."""
from itertools import combinations

import cv2
import numpy as np

SCALE = 0.5  # 2480x3508 yerine 1240x1754'e düzelt (hız için)


def order_points(pts):
    """Noktaları ağırlık merkezine göre saat yönünde sıralar (kâğıt dönük/eğik olabilir)."""
    c = pts.mean(axis=0)
    ang = np.arctan2(pts[:, 1] - c[1], pts[:, 0] - c[0])
    return np.float32(pts[np.argsort(ang)])


def _kare_adaylari(gray_tam, calisma_boyu=2000):
    """Koyu, dışbükey, dörtgene benzeyen şekilleri döndürür (eğik çekimde yamuk olabilir).

    Fotoğraf telefondan 24 MP gelebilir. Eşik parametreleri piksel cinsinden olduğu için
    önce uzun kenarı calisma_boyu piksele indiriyoruz; sonuçlar orijinal koordinata çevrilir.
    """
    olcek = min(1.0, calisma_boyu / max(gray_tam.shape))
    gray = (cv2.resize(gray_tam, None, fx=olcek, fy=olcek, interpolation=cv2.INTER_AREA)
            if olcek < 1.0 else gray_tam)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    th = cv2.adaptiveThreshold(blur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                               cv2.THRESH_BINARY_INV, 51, 10)
    cnts, _ = cv2.findContours(th, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    min_alan = 0.00005 * gray.shape[0] * gray.shape[1]
    adaylar = []
    for c in cnts:
        area = cv2.contourArea(c)
        if area < min_alan:
            continue
        hull = cv2.convexHull(c)
        hull_area = cv2.contourArea(hull)
        if hull_area == 0 or area / hull_area < 0.90:      # dışbükey, dolu şekil
            continue
        peri = cv2.arcLength(hull, True)
        poly = cv2.approxPolyDP(hull, 0.04 * peri, True)
        if len(poly) != 4:                                    # dörtgen
            continue
        rect = cv2.minAreaRect(c)
        w, h = rect[1]
        if min(w, h) == 0 or max(w, h) / min(w, h) > 4.0:    # çok uzun/ince olanları ele
            continue
        M = cv2.moments(c)
        cx, cy = M["m10"] / M["m00"], M["m01"] / M["m00"]
        # Koyuluk: şeklin içindeki ortalama gri değer düşük olmalı
        mask = np.zeros(gray.shape, np.uint8)
        cv2.drawContours(mask, [c], -1, 255, -1)
        koyu = cv2.mean(gray, mask=mask)[0]
        adaylar.append({"area": area / olcek ** 2, "c": (cx / olcek, cy / olcek), "koyu": koyu})
    return adaylar


def find_markers(img):
    """4 köşe karesini bulur; beyaz noktalı olanı sağ-alta gelecek şekilde döndürür."""
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    adaylar = _kare_adaylari(gray)

    # Köşe işaretleri aynı boyda ve aynı koyulukta: alanı benzer olan dörtlüyü seç,
    # en geniş yayılanı al (köşeler birbirinden uzak olmalı).
    adaylar = sorted(adaylar, key=lambda a: -a["area"])[:12]
    en_iyi, en_iyi_skor = None, -1
    for dortlu in combinations(adaylar, 4):
        alanlar = [a["area"] for a in dortlu]
        if max(alanlar) / min(alanlar) > 8.0:               # perspektifte uzak/yakın farkı
            continue
        pts = np.float32([a["c"] for a in dortlu])
        hull_area = cv2.contourArea(cv2.convexHull(pts))
        skor = hull_area / (1 + np.mean([a["koyu"] for a in dortlu])) / (max(alanlar) / min(alanlar))
        if skor > en_iyi_skor:
            en_iyi, en_iyi_skor = dortlu, skor
    if en_iyi is None:
        raise ValueError("4 köşe işareti bulunamadı")

    pts = order_points(np.float32([a["c"] for a in en_iyi]))

    # Yön: beyaz noktalı işaret sağ-alt olmalı. Noktalı karenin ortası daha parlak.
    parlak = []
    for (x, y) in pts:
        a = min(en_iyi, key=lambda a: (a["c"][0] - x) ** 2 + (a["c"][1] - y) ** 2)
        r = max(2, int(np.sqrt(a["area"]) * 0.1))
        x, y = int(x), int(y)
        patch = gray[max(0, y - r):y + r, max(0, x - r):x + r]
        parlak.append(patch.mean())
    idx = int(np.argmax(parlak))
    # order_points: saat yönünde ama başlangıç noktası belirsiz. Hedef sıra: tl, tr, br, bl.
    # Parlak köşe hedefte index 2 olmalı.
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