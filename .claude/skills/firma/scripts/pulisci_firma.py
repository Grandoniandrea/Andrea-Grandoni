"""Trasforma la foto di una firma su carta in un PNG trasparente pulito.

Uso: python -I pulisci_firma.py <foto.jpg> <firma.png>

Toglie lo sfondo e le ombre (normalizza la luce), tiene solo l'inchiostro,
scarta puntini e segni spuri che toccano il bordo, ritaglia attorno alla firma.
"""
import sys
import numpy as np
import cv2


def main(src, out):
    g = cv2.imread(src, cv2.IMREAD_GRAYSCALE)
    if g is None:
        sys.exit(f"Non riesco ad aprire {src}")
    g = g.astype(np.float32)
    H, W = g.shape
    k = max(15, (min(H, W) // 12) | 1)
    bg = cv2.GaussianBlur(cv2.dilate(g, np.ones((k, k), np.uint8)), (0, 0), k / 1.6)
    norm = np.clip(g / np.maximum(bg, 1), 0, 1)        # 1 = carta, meno di 1 = inchiostro
    ink = np.clip((0.88 - norm) / 0.38, 0, 1)

    mask = (ink > 0.25).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(mask, 8)
    if n <= 1:
        sys.exit("Nessun tratto trovato: rifai la foto con penna scura e piu' luce")
    aree = st[1:, 4]
    big = aree.max()
    keep = np.zeros_like(mask)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a < max(30, big * 0.004):
            continue                                    # puntini e rumore
        tocca_bordo = x <= 2 or y <= 2 or x + w >= W - 2 or y + h >= H - 2
        if tocca_bordo and a < big * 0.15:
            continue                                    # segni tagliati dal bordo della foto
        keep[lab == i] = 1
    keep = cv2.dilate(keep, np.ones((5, 5), np.uint8))
    alpha = (ink * keep * 255).astype(np.uint8)

    ys, xs = np.where(alpha > 20)
    pad = 15
    y0, y1 = max(ys.min() - pad, 0), min(ys.max() + pad, H)
    x0, x1 = max(xs.min() - pad, 0), min(xs.max() + pad, W)
    rgba = np.zeros((H, W, 4), np.uint8)
    rgba[..., 0:3] = (20, 15, 10)                       # BGR: nero-blu da penna
    rgba[..., 3] = alpha
    cv2.imwrite(out, rgba[y0:y1, x0:x1])

    # anteprima su bianco accanto al file, per controllarla a occhio
    crop = rgba[y0:y1, x0:x1].astype(np.float32)
    a = crop[..., 3:4] / 255.0
    prev = (crop[..., :3] * a + 255 * (1 - a)).astype(np.uint8)
    prev_path = out.rsplit(".", 1)[0] + "_anteprima.png"
    cv2.imwrite(prev_path, prev)
    print(f"Firma salvata: {out} ({x1 - x0}x{y1 - y0} px)")
    print(f"Anteprima su bianco: {prev_path}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
