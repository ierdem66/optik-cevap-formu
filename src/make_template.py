"""Optik cevap formu şablonu üretici.

Çıktılar:
  form_template.png  - A4, 300 dpi, yazdırılabilir form
  form_layout.json   - işaret merkezleri ve yarıçapı (üstten görünüm piksel koordinatları)

Kullanım:
  python make_template.py
"""
import json
import numpy as np
import cv2

DPI = 300
W, H = 2480, 3508            # A4 @ 300 dpi
MARGIN = 150                 # köşe işaretlerinin kenar boşluğu
MARKER = 120                 # köşe karesi kenarı
N_QUESTIONS = 10
CHOICES = "ABCDE"
BUBBLE_R = 38                # şık dairesi yarıçapı
ROW_PITCH = 230              # sorular arası dikey mesafe
COL_PITCH = 260              # şıklar arası yatay mesafe
TOP = 700                    # ilk sorunun y konumu
LEFT = 650                   # A şıkkının x konumu


def draw_markers(img):
    """Dört köşeye siyah kare. Sağ-alt köşe, içinde beyaz nokta ile farklı (yön referansı)."""
    corners = {
        "tl": (MARGIN, MARGIN),
        "tr": (W - MARGIN - MARKER, MARGIN),
        "bl": (MARGIN, H - MARGIN - MARKER),
        "br": (W - MARGIN - MARKER, H - MARGIN - MARKER),
    }
    for name, (x, y) in corners.items():
        cv2.rectangle(img, (x, y), (x + MARKER, y + MARKER), 0, -1)
        if name == "br":
            c = (x + MARKER // 2, y + MARKER // 2)
            cv2.circle(img, c, MARKER // 5, 255, -1)
    return corners


def main():
    img = np.full((H, W), 255, np.uint8)
    corners = draw_markers(img)

    cv2.putText(img, "CEVAP FORMU", (LEFT, 420), cv2.FONT_HERSHEY_SIMPLEX, 3, 0, 6)
    cv2.putText(img, "Kalem ile daireyi tamamen doldurun.", (LEFT, 520),
                cv2.FONT_HERSHEY_SIMPLEX, 1.4, 0, 3)

    bubbles = []
    for q in range(N_QUESTIONS):
        y = TOP + q * ROW_PITCH
        cv2.putText(img, f"{q + 1}.", (LEFT - 260, y + 18),
                    cv2.FONT_HERSHEY_SIMPLEX, 2, 0, 4)
        for c, letter in enumerate(CHOICES):
            x = LEFT + c * COL_PITCH
            cv2.circle(img, (x, y), BUBBLE_R, 0, 4)
            cv2.putText(img, letter, (x - 18, y - BUBBLE_R - 18),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.1, 0, 3)
            bubbles.append({"q": q + 1, "choice": letter, "x": x, "y": y})

    cv2.imwrite("form_template.png", img)
    layout = {
        "size": [W, H],
        "bubble_radius": BUBBLE_R,
        "marker_corners_topleft": corners,
        "marker_size": MARKER,
        "bubbles": bubbles,
    }
    with open("form_layout.json", "w") as f:
        json.dump(layout, f, indent=2)
    print("Yazıldı: form_template.png, form_layout.json")


if __name__ == "__main__":
    main()