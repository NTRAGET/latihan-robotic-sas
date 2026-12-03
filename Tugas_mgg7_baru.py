import cv2
import numpy as np


def buka_kamera(index=0):
    cap = cv2.VideoCapture(index)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    if not cap.isOpened():
        raise RuntimeError("Tidak Bisa Membuka Kamera")

    return cap


def tutup_jendela():
    cv2.destroyAllWindows()
    cv2.waitKey(1)


# Klasifikasi warna berdasarkan nilai Hue
def deteksi_nama_warna(h, s, v):

    if v < 50:
        return "Hitam"

    if s < 35:
        if v > 200:
            return "Putih"
        elif v > 100:
            return "Abu-abu"
        else:
            return "Gelap"

    if h <= 5 or h >= 175:
        return "Merah"
    elif h <= 15:
        return "Merah-Oranye"
    elif h <= 25:
        return "Oranye"
    elif h <= 35:
        return "Kuning"
    elif h <= 45:
        return "Kuning-Hijau"
    elif h <= 85:
        return "Hijau"
    elif h <= 95:
        return "Hijau-Cyan"
    elif h <= 105:
        return "Cyan"
    elif h <= 115:
        return "Biru-Cyan"
    elif h <= 130:
        return "Biru"
    elif h <= 140:
        return "Biru-Ungu"
    elif h <= 155:
        return "Ungu"
    elif h <= 165:
        return "Magenta"
    else:
        return "Merah-Magenta"


kernel = np.ones((5, 5), np.uint8)


def proses_deteksi(frame, min_area):

    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # Mask untuk mengabaikan warna yang terlalu gelap
    mask = cv2.inRange(
        hsv,
        np.array([0, 35, 50]),
        np.array([179, 255, 255])
    )

    # Membersihkan noise
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

    kontur_list, _ = cv2.findContours(
        mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    total_objek = 0

    for kontur in kontur_list:

        luas = cv2.contourArea(kontur)

        if luas > min_area:

            x, y, w, h = cv2.boundingRect(kontur)

            # Mengambil nilai HSV rata-rata dari objek
            roi = hsv[y:y+h, x:x+w]
            roi_mask = mask[y:y+h, x:x+w]

            nilai = cv2.mean(roi, mask=roi_mask)

            hue = int(nilai[0])
            saturation = int(nilai[1])
            value = int(nilai[2])

            nama = deteksi_nama_warna(
                hue,
                saturation,
                value
            )

            pusat_x = x + w // 2
            pusat_y = y + h // 2

            # Menggambar kotak objek
            cv2.rectangle(
                frame,
                (x, y),
                (x+w, y+h),
                (255, 255, 255),
                2
            )

            # Titik tengah
            cv2.circle(
                frame,
                (pusat_x, pusat_y),
                5,
                (0, 255, 255),
                -1
            )

            # Nama warna dan koordinat
            cv2.putText(
                frame,
                f"{nama} ({pusat_x},{pusat_y})",
                (x, y-10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (255, 255, 255),
                2
            )

            total_objek += 1

    return frame, mask, total_objek


def jalankan():

    cap = buka_kamera(0)

    cv2.namedWindow("Kontrol")

    cv2.createTrackbar(
        "MIN AREA",
        "Kontrol",
        1000,
        10000,
        lambda x: None
    )

    while True:

        ret, frame = cap.read()

        if not ret:
            break

        frame = cv2.flip(frame, 1)

        # Menghaluskan gambar
        frame = cv2.GaussianBlur(
            frame,
            (11, 11),
            0
        )

        min_area = cv2.getTrackbarPos(
            "MIN AREA",
            "Kontrol"
        )

        hasil, mask, total = proses_deteksi(
            frame,
            min_area
        )

        cv2.putText(
            hasil,
            f"Total Objek: {total}",
            (15, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 255),
            2
        )

        cv2.imshow("Deteksi Semua Warna", hasil)
        cv2.imshow("Mask", mask)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    tutup_jendela()


if __name__ == "__main__":
    jalankan()