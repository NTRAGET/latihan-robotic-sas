import cv2
import numpy as np

def buka_kamera(index=0):
    cap = cv2.VideoCapture(index)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    if not cap.isOpened():
        raise RuntimeError('Tidak bisa buka kamera')
    return cap

def tutup_jendela():
    cv2.destroyAllWindows()
    cv2.waitKey(1)


RENTANG_WARNA = {
    "MERAH": [
        (np.array([170, 100, 70]), np.array([179, 255, 255])),
    ],
    "HIJAU": [
        (np.array([40, 100, 70]), np.array([85,  255, 255])),
    ],
    "BIRU": [
        (np.array([90, 100, 70]), np.array([130, 255, 255])),
    ],
}

WARNA_BGR = {
    "MERAH": (0, 0, 255),
    "HIJAU": (0, 255, 0),
    "BIRU":  (255, 0, 0),
    "SEMUA": (255, 255, 255),
}

def buat_mask_warna(hsv, nama_warna):
    """Gabungkan semua range milik satu warna jadi satu mask."""
    mask_total = None
    for lower, upper in RENTANG_WARNA[nama_warna]:
        m = cv2.inRange(hsv, lower, upper)
        mask_total = m if mask_total is None else cv2.bitwise_or(mask_total, m)
    return mask_total

def main():
    cap = buka_kamera(0)
    kernel = np.ones((5, 5), np.uint8)

    window = "Deteksi Warna"
    cv2.namedWindow(window)
    cv2.createTrackbar("MIN AREA", window, 1500, 10000, lambda x: None)

    state = {"mode": "SEMUA"}
    tombol = {}

    def gambar_tombol(frame):
        tombol.clear()
        labels = ["MERAH", "HIJAU", "BIRU", "SEMUA"]
        x, y, w, h = 10, 10, 100, 35
        for label in labels:
            aktif = (state["mode"] == label)
            warna_bg   = WARNA_BGR[label] if aktif else (60, 60, 60)
            warna_teks = (0, 0, 0) if aktif else (200, 200, 200)
            cv2.rectangle(frame, (x, y), (x + w, y + h), warna_bg, -1)
            cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 255, 255), 1)
            cv2.putText(frame, label, (x + 10, y + 25),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, warna_teks, 2)
            tombol[label] = (x, y, x + w, y + h)
            x += w + 10

    def klik(event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN:
            for label, (x1, y1, x2, y2) in tombol.items():
                if x1 <= x <= x2 and y1 <= y <= y2:
                    state["mode"] = label
                    print(f"Mode -> {label}")
                    return

    cv2.setMouseCallback(window, klik)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        blurred = cv2.GaussianBlur(frame, (11, 11), 0)
        hsv = cv2.cvtColor(blurred, cv2.COLOR_BGR2HSV)

        min_area = cv2.getTrackbarPos("MIN AREA", window)

        if state["mode"] == "SEMUA":
            daftar_warna = ["MERAH", "HIJAU", "BIRU"]
        else:
            daftar_warna = [state["mode"]]

        mask_gabungan = np.zeros(hsv.shape[:2], dtype=np.uint8)
        jumlah_total = 0

        for nama in daftar_warna:
            mask = buat_mask_warna(hsv, nama)
            mask = cv2.erode(mask, kernel, iterations=1)
            mask = cv2.dilate(mask, kernel, iterations=2)
            mask_gabungan = cv2.bitwise_or(mask_gabungan, mask)

            contours, _ = cv2.findContours(
                mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
            )
            for contour in contours:
                if cv2.contourArea(contour) > min_area:
                    jumlah_total += 1
                    x, y, w, h = cv2.boundingRect(contour)
                    cv2.rectangle(frame, (x, y), (x + w, y + h),
                                  WARNA_BGR[nama], 3)
                    cv2.putText(frame, nama, (x, y - 8),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                                WARNA_BGR[nama], 2)

        gambar_tombol(frame)
        cv2.putText(frame, f"Total objek: {jumlah_total}", (15, 85),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

        cv2.imshow(window, frame)
        cv2.imshow("Mask", mask_gabungan)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('1'):
            state["mode"] = "MERAH"
        elif key == ord('2'):
            state["mode"] = "HIJAU"
        elif key == ord('3'):
            state["mode"] = "BIRU"
        elif key == ord('4'):
            state["mode"] = "SEMUA"

    cap.release()
    tutup_jendela()

main()