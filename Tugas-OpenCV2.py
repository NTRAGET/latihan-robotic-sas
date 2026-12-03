import cv2
import numpy as np

daftar_warna = [
    {"nama": "Merah",  "wrn": [(0, 10), (170, 179)], "bgr": (0, 0, 255)},
    {"nama": "Kuning", "wrn": [(20, 35)],            "bgr": (0, 255, 255)},
    {"nama": "Hijau",  "wrn": [(36, 85)],            "bgr": (0, 255, 0)},
    {"nama": "Biru",   "wrn": [(100, 130)],          "bgr": (255, 0, 0)},
    {"nama": "Oranye", "wrn": [(11, 19)],            "bgr": (0, 165, 255)},
    {"nama": "Pink",   "wrn": [(145, 169)],          "bgr": (180, 105, 255)},
]

kernel = np.ones((5, 5), np.uint8)

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
if not cap.isOpened():
    raise RuntimeError("Kamera Ga bisa di buka mas")

cv2.namedWindow("kontrol Deteksi")
cv2.createTrackbar("S MIN", "kontrol Deteksi", 80, 255, lambda x: None)
cv2.createTrackbar("V MIN", "kontrol Deteksi", 70, 255, lambda x: None)
cv2.createTrackbar("MIN AREA", "kontrol Deteksi", 1500, 10000, lambda x: None)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    blurred = cv2.GaussianBlur(frame, (11, 11), 0)
    hsv = cv2.cvtColor(blurred, cv2.COLOR_BGR2HSV)

    s_min = cv2.getTrackbarPos("S MIN", "kontrol Deteksi")
    v_min = cv2.getTrackbarPos("V MIN", "kontrol Deteksi")
    min_area = cv2.getTrackbarPos("MIN AREA", "kontrol Deteksi")

    total_objek = 0
    mask_total = np.zeros(frame.shape[:2], np.uint8)

    for warna in daftar_warna:
        mask = np.zeros(hsv.shape[:2], np.uint8)
        for h_min, h_max in warna["wrn"]:
            bagian = cv2.inRange(
                hsv,
                np.array([h_min, s_min, v_min]),
                np.array([h_max, 255, 255]),
            )
            mask = cv2.bitwise_or(mask, bagian)

        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        mask_total = cv2.bitwise_or(mask_total, mask)

        kontur_list, _ = cv2.findContours(
            mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )

        for kontur in kontur_list:
            if cv2.contourArea(kontur) > min_area:
                total_objek += 1
                x, y, w, h = cv2.boundingRect(kontur)
                pusat_x = x + (w // 2)
                pusat_y = y + (h // 2)

                cv2.rectangle(frame, (x, y), (x + w, y + h), warna["bgr"], 3)
                cv2.circle(frame, (pusat_x, pusat_y), 5, warna["bgr"], -1)
                cv2.putText(
                    frame,
                    f"{warna['nama']} ({pusat_x}, {pusat_y})",
                    (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    warna["bgr"],
                    2,
                )

    isolasi = cv2.bitwise_and(blurred, blurred, mask=mask_total)

    cv2.putText(
        frame,
        f"Objek Terdeteksi: {total_objek}",
        (15, 35),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255, 255, 0),
        2,
    )

    cv2.imshow("Deteksi Objek", frame)
    cv2.imshow("Mask", mask_total)
    cv2.imshow("Isolasi", isolasi)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
cv2.waitKey(1)