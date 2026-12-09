"""Ölçüm: baloncuk doluluk oranı, sınıflandırma ve debug çizimi."""
import cv2
import numpy as np

SCALE = 0.5  # align.py ile aynı olmalı

# Eşikler: geliştirme verisindeki oran dağılımına bakarak seçildi
T_LO = 0.10
T_HI = 0.25


def bubble_radius(layout):
    return int((layout["bubble_radius"] + 4) * SCALE)


def fill_ratios(warped, layout, aydinlik_duzelt=True):
    """Her baloncuk için doluluk oranı (satır tabanı çıkarılmış)."""
    gray = cv2.cvtColor(warped, cv2.COLOR_BGR2GRAY)

    # Arka plan aydınlatmasını kestir ve böl: gölge/gradyan düzelir
    if aydinlik_duzelt:
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61))
        bg = cv2.morphologyEx(gray, cv2.MORPH_CLOSE, k)
        norm = cv2.divide(gray, bg, scale=255)
    else:
        norm = gray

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
    """Soru başına: harf, 'çoklu', 'belirsiz' veya 'boş'."""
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