import cv2
import numpy as np


def buka_kamera(index=0):
    cap = cv2.VideoCapture(index)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    if not cap.isOpened():
        raise RuntimeError("Tidak bisa membuka kamera")
    return cap


def tutup_jendela():
    cv2.destroyAllWindows()
    cv2.waitKey(1)


# Preset warna: tombol -> (nama, H min, H max, S min, V min)
# Tekan tombol 1-4 untuk memuat preset ke trackbar, lalu fine-tune manual.
PRESET = {
    ord("1"): ("Pink", 140, 168, 70, 120),
    ord("2"): ("Merah", 0, 8, 120, 70),
    ord("3"): ("Hijau", 36, 80, 80, 70),
    ord("4"): ("Biru", 100, 119, 120, 60),
}


def demo_3():
    cap = buka_kamera(0)
    cv2.namedWindow("Kontrol Deteksi")

    # Default = Pink
    nama_warna = "Pink"
    cv2.createTrackbar("H min", "Kontrol Deteksi", 140, 179, lambda x: None)
    cv2.createTrackbar("H max", "Kontrol Deteksi", 168, 179, lambda x: None)
    cv2.createTrackbar("S min", "Kontrol Deteksi", 70, 255, lambda x: None)
    cv2.createTrackbar("V min", "Kontrol Deteksi", 120, 255, lambda x: None)
    cv2.createTrackbar("Min Area", "Kontrol Deteksi", 1500, 10000, lambda x: None)

    kernel = np.ones((5, 5), np.uint8)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        blurred = cv2.GaussianBlur(frame, (11, 11), 0)
        hsv = cv2.cvtColor(blurred, cv2.COLOR_BGR2HSV)

        h_min = cv2.getTrackbarPos("H min", "Kontrol Deteksi")
        h_max = cv2.getTrackbarPos("H max", "Kontrol Deteksi")
        s_min = cv2.getTrackbarPos("S min", "Kontrol Deteksi")
        v_min = cv2.getTrackbarPos("V min", "Kontrol Deteksi")
        min_area = cv2.getTrackbarPos("Min Area", "Kontrol Deteksi")

        mask = cv2.inRange(
            hsv, np.array([h_min, s_min, v_min]), np.array([h_max, 255, 255])
        )
        mask = cv2.erode(mask, kernel, iterations=1)
        mask = cv2.dilate(mask, kernel, iterations=2)

        contours, _ = cv2.findContours(
            mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )
        jumlah_object = 0

        for contour in contours:
            area = cv2.contourArea(contour)
            if area > min_area:
                jumlah_object += 1
                x, y, w, h = cv2.boundingRect(contour)

                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 3)
                cv2.putText(
                    frame,
                    nama_warna,
                    (x, max(y - 8, 15)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.65,
                    (0, 255, 0),
                    2,
                )

        cv2.putText(
            frame,
            f"total object {nama_warna} terdeteksi : {jumlah_object}",
            (15, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 0),
            2,
        )
        cv2.putText(
            frame,
            "tekan 1-4 ganti warna | q keluar",
            (15, 465),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (255, 255, 255),
            1,
        )

        cv2.imshow("deteksi objek", frame)
        cv2.imshow("mask", mask)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            cap.release()
            tutup_jendela()
            break
        elif key in PRESET:
            nama_warna, hmin, hmax, smin, vmin = PRESET[key]
            cv2.setTrackbarPos("H min", "Kontrol Deteksi", hmin)
            cv2.setTrackbarPos("H max", "Kontrol Deteksi", hmax)
            cv2.setTrackbarPos("S min", "Kontrol Deteksi", smin)
            cv2.setTrackbarPos("V min", "Kontrol Deteksi", vmin)


demo_3()