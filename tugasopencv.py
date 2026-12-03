import cv2
import numpy as np


def tutupjendela():
    cv2.destroyAllWindows()
    cv2.waitKey(1)

def bukakamera(index = 0) :
        cap = cv2.VideoCapture(index)
        
        # if not cap.isOpened():
        #     raise RuntimeError(
        #         'tdk bisa buka kamera'
        #     )
        return cap

cap = bukakamera(0)

cv2.namedWindow("Kontrol Warna 1")
cv2.namedWindow("Kontrol Warna 2")

cv2.createTrackbar("H Min", "Kontrol Warna 1", 36, 179, lambda x: None)
cv2.createTrackbar("H Max", "Kontrol Warna 1", 85, 179, lambda x: None)
cv2.createTrackbar("S Min", "Kontrol Warna 1", 80, 255, lambda x: None)
cv2.createTrackbar("V Min", "Kontrol Warna 1", 70, 255, lambda x: None)
cv2.createTrackbar("Min Area", "Kontrol Warna 1", 1500, 10000, lambda x: None)

cv2.createTrackbar("H Min", "Kontrol Warna 2", 95, 179, lambda x: None)
cv2.createTrackbar("H Max", "Kontrol Warna 2", 130, 179, lambda x: None)
cv2.createTrackbar("S Min", "Kontrol Warna 2", 80, 255, lambda x: None)
cv2.createTrackbar("V Min", "Kontrol Warna 2", 70, 255, lambda x: None)
cv2.createTrackbar("Min Area", "Kontrol Warna 2", 1500, 10000, lambda x: None)

kernel = np.ones((5, 5), np.uint8)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    blurred = cv2.GaussianBlur(frame, (11, 11), 0)
    hsv = cv2.cvtColor(blurred, cv2.COLOR_BGR2HSV)

    h1_min = cv2.getTrackbarPos("H Min", "Kontrol Warna 1")
    h1_max = cv2.getTrackbarPos("H Max", "Kontrol Warna 1")
    s1_min = cv2.getTrackbarPos("S Min", "Kontrol Warna 1")
    v1_min = cv2.getTrackbarPos("V Min", "Kontrol Warna 1")
    min_area1 = cv2.getTrackbarPos("Min Area", "Kontrol Warna 1")

    h2_min = cv2.getTrackbarPos("H Min", "Kontrol Warna 2")
    h2_max = cv2.getTrackbarPos("H Max", "Kontrol Warna 2")
    s2_min = cv2.getTrackbarPos("S Min", "Kontrol Warna 2")
    v2_min = cv2.getTrackbarPos("V Min", "Kontrol Warna 2")
    min_area2 = cv2.getTrackbarPos("Min Area", "Kontrol Warna 2")

    mask1 = cv2.inRange(hsv, np.array([h1_min, s1_min, v1_min]), np.array([h1_max, 255, 255]))
    mask1 = cv2.erode(mask1, kernel, iterations=1)
    mask1 = cv2.dilate(mask1, kernel, iterations=2)

    mask2 = cv2.inRange(hsv, np.array([h2_min, s2_min, v2_min]), np.array([h2_max, 255, 255]))
    mask2 = cv2.erode(mask2, kernel, iterations=1)
    mask2 = cv2.dilate(mask2, kernel, iterations=2)

    contours1, _ = cv2.findContours(mask1, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    jumlah_warna1 = 0
    for contour in contours1:
        if cv2.contourArea(contour) > min_area1:
            jumlah_warna1 += 1
            x, y, w, h = cv2.boundingRect(contour)
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 3)
            cv2.putText(frame, "Warna 1", (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    contours2, _ = cv2.findContours(mask2, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    jumlah_warna2 = 0
    for contour in contours2:
        if cv2.contourArea(contour) > min_area2:
            jumlah_warna2 += 1
            x, y, w, h = cv2.boundingRect(contour)
            # Kotak Biru (BGR: 255, 0, 0) + Label
            cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 3)
            cv2.putText(frame, "Warna 2", (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)

    cv2.putText(frame, f"Warna 1: {jumlah_warna1} | Warna 2: {jumlah_warna2}", (15, 35),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)

    mask_gabungan = cv2.bitwise_or(mask1, mask2)

    cv2.imshow("Deteksi Objek", frame)
    cv2.imshow("Mask Gabungan", mask_gabungan)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        cap.release()
        tutupjendela()
        break
    