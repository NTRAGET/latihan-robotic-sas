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


state = {
    "frame": None,
    "hsv_frame": None,
    "hsv_val": None,
    "bgr_val": None,
    "pos": None,
}


def klik_piksel(event, x, y, flags, param):
    if event == cv2.EVENT_LBUTTONDOWN and state["hsv_frame"] is not None:
        state["pos"] = (x, y)
        state["bgr_val"] = state["frame"][y, x].tolist()
        state["hsv_val"] = state["hsv_frame"][y, x].tolist()
        print("HSV:", state["hsv_val"], "BGR:", state["bgr_val"])


def demo1():
    cap = buka_kamera(index=0)
    cv2.namedWindow("Demo 1")
    cv2.setMouseCallback("Demo 1", klik_piksel)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        state["frame"] = frame
        state["hsv_frame"] = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        if state["pos"] is not None and state["hsv_val"] is not None:
            x, y = state["pos"]
            b, g, r = state["bgr_val"]
            h, s, v = state["hsv_val"]

            cv2.circle(frame, (x, y), 7, (0, 255, 255), 2)
            teks_hsv = f"HSV: [{h}, {s}, {v}]"
            teks_bgr = f"BGR: [{b}, {g}, {r}]"

            cv2.rectangle(frame, (10, 10), (290, 80), (0, 0, 0), -1)
            cv2.putText(
                frame,
                teks_hsv,
                (20, 40),
                cv2.FONT_HERSHEY_COMPLEX,
                0.7,
                (0, 255, 0),
                2,
            )
            cv2.putText(
                frame,
                teks_bgr,
                (20, 70),
                cv2.FONT_HERSHEY_COMPLEX,
                0.7,
                (0, 255, 0),
                1,
            )
        else:
            cv2.putText(
                frame,
                "klik benda pada layar untuk cek",
                (15, 35),
                cv2.FONT_HERSHEY_COMPLEX,
                0.65,
                (0, 255, 255),
                2,
            )

        cv2.imshow("Demo 1", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            cap.release()
            tutup_jendela()
            break


def demo_2():
    cap = buka_kamera(0)
    cv2.namedWindow("Kalibrasi HSV")
    cv2.resizeWindow("Kalibrasi HSV", 420, 200)

    cv2.createTrackbar("H min", "Kalibrasi HSV", 90, 179, lambda x: None)
    cv2.createTrackbar("H max", "Kalibrasi HSV", 130, 179, lambda x: None)
    cv2.createTrackbar("S min", "Kalibrasi HSV", 100, 255, lambda x: None)
    cv2.createTrackbar("S max", "Kalibrasi HSV", 255, 255, lambda x: None)
    cv2.createTrackbar("V min", "Kalibrasi HSV", 70, 255, lambda x: None)
    cv2.createTrackbar("V max", "Kalibrasi HSV", 255, 255, lambda x: None)

    kernel = np.ones((5, 5), np.uint8)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        blurred = cv2.GaussianBlur(frame, (11, 11), 0)
        hsv = cv2.cvtColor(blurred, cv2.COLOR_BGR2HSV)

        lower = np.array([
            cv2.getTrackbarPos("H min", "Kalibrasi HSV"),
            cv2.getTrackbarPos("S min", "Kalibrasi HSV"),
            cv2.getTrackbarPos("V min", "Kalibrasi HSV"),
        ])

        upper = np.array([
            cv2.getTrackbarPos("H max", "Kalibrasi HSV"),
            cv2.getTrackbarPos("S max", "Kalibrasi HSV"),
            cv2.getTrackbarPos("V max", "Kalibrasi HSV"),
        ])

        raw_mask = cv2.inRange(hsv, lower, upper)

        clean_mask = cv2.erode(raw_mask, kernel, iterations=1)
        clean_mask = cv2.dilate(clean_mask, kernel, iterations=2)

        isolation = cv2.bitwise_and(blurred, blurred, mask=clean_mask)

        cv2.imshow("Kamera Asli", frame)
        cv2.imshow("Clean Mask", clean_mask)
        cv2.imshow("Isolations", isolation)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            cap.release()
            tutup_jendela()
            break


def demo_3():
    cap = buka_kamera(0)
    cv2.namedWindow("Kontrol Deteksi")

    cv2.createTrackbar("H min", "Kontrol Deteksi", 36, 179, lambda x: None)
    cv2.createTrackbar("H max", "Kontrol Deteksi", 89, 179, lambda x: None)
    cv2.createTrackbar("S min", "Kontrol Deteksi", 80, 255, lambda x: None)
    cv2.createTrackbar("V min", "Kontrol Deteksi", 70, 255, lambda x: None)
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
            f"total object terdeteksi : {jumlah_object}",
            (15, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 0),
            2,
        )

        cv2.imshow("deteksi objek", frame)
        cv2.imshow("mask", mask)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            cap.release()
            tutup_jendela()
            break


demo_3()