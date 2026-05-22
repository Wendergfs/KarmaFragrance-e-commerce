import cv2

def smart_crop(frame, bbox, padding=0.15):
    h, w, _ = frame.shape
    x1, y1, x2, y2 = bbox

    bw, bh = x2 - x1, y2 - y1
    pad_w, pad_h = int(bw * padding), int(bh * padding)

    cx1 = max(0, x1 + pad_w)
    cy1 = max(0, y1 + pad_h)
    cx2 = min(w, x2 - pad_w)
    cy2 = min(h, y2 - pad_h)

    crop = frame[cy1:cy2, cx1:cx2]
    if crop.size == 0:
        return None

    crop = cv2.resize(crop, None, fx=1.5, fy=1.5)
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    gray = cv2.equalizeHist(gray)

    return gray
