import cv2
import numpy as np


def buka_kamera(index=0):
    cap = cv2.VideoCapture(index)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    return cap


def tutup_jendela():
    cv2.destroyAllWindows()
    cv2.waitKey(1)


# (nama, warna_kotak_bgr, [(h_min, s_min, v_min, h_max, s_max, v_max), ...])
WARNA = [
    ("Merah", (0, 0, 255), [(0, 100, 70, 10, 255, 255), (170, 100, 70, 179, 255, 255)]),
    ("Hijau", (0, 255, 0), [(36, 80, 70, 85, 255, 255)]),
    ("Biru", (255, 0, 0), [(90, 100, 70, 130, 255, 255)]),
    ("Kuning", (0, 255, 255), [(18, 100, 100, 34, 255, 255)]),
]

cap = buka_kamera(0)
cv2.namedWindow("Kontrol Deteksi")
cv2.createTrackbar("Min Area", "Kontrol Deteksi", 1500, 10000, lambda x: None)

karnel = np.ones((5, 5), np.uint8)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    blur = cv2.GaussianBlur(frame, (11, 11), 0)
    hsv = cv2.cvtColor(blur, cv2.COLOR_BGR2HSV)
    min_area = cv2.getTrackbarPos("Min Area", "Kontrol Deteksi")

    jumlah_objek = 0
    mask_total = np.zeros(hsv.shape[:2], dtype=np.uint8)

    for nama, bgr, rentang_list in WARNA:
        mask = np.zeros(hsv.shape[:2], dtype=np.uint8)
        for h_min, s_min, v_min, h_max, s_max, v_max in rentang_list:
            mask |= cv2.inRange(
                hsv, np.array([h_min, s_min, v_min]), np.array([h_max, s_max, v_max])
            )

        mask = cv2.erode(mask, karnel, iterations=1)
        mask = cv2.dilate(mask, karnel, iterations=2)
        mask_total |= mask

        contours, _ = cv2.findContours(
            mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )

        for contour in contours:
            area = cv2.contourArea(contour)
            if area > min_area:
                jumlah_objek += 1
                x, y, w, h = cv2.boundingRect(contour)
                cv2.rectangle(frame, (x, y), (x + w, y + h), bgr, 3)
                cv2.putText(
                    frame, nama, (x, max(y - 8, 20)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, bgr, 2
                )

    cv2.putText(
        frame,
        f"Total Objek Terdeteksi:{jumlah_objek}",
        (15, 35),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255, 255, 0),
        2,
    )

    cv2.imshow("Deteksi Objek", frame)
    cv2.imshow("Mask", mask_total)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        cap.release()
        tutup_jendela()
        break