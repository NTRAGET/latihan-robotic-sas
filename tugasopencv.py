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


def demo_multi_warna():
  cap = buka_kamera(0)
  cv2.namedWindow("kontrol deteksi")
  cv2.createTrackbar("Min Area", "kontrol deteksi", 1500, 10000, lambda x: None)

  daftar_warna = {
      "Merah": {
          "ranges": [
              (np.array([0, 120, 70]), np.array([10, 255, 255])),
              (np.array([170, 120, 70]), np.array([179, 255, 255])),
          ],
          "box_color": (0, 0, 255),
      },
      "Hijau": {
          "ranges": [(np.array([36, 80, 70]), np.array([85, 255, 255]))],
          "box_color": (0, 255, 0),
      },
      "Biru": {
          "ranges": [(np.array([90, 100, 70]), np.array([130, 255, 255]))],
          "box_color": (255, 0, 0),
      },
      "Kuning": {
          "ranges": [(np.array([20, 100, 100]), np.array([35, 255, 255]))],
          "box_color": (0, 255, 255),
      },
  }

  kernel = np.ones((5, 5), np.uint8)

  while True:
    ret, frame = cap.read()
    if not ret:
      break

    frame = cv2.flip(frame, 1)
    blurred = cv2.GaussianBlur(frame, (11, 11), 0)
    hsv = cv2.cvtColor(blurred, cv2.COLOR_BGR2HSV)

    minarea = cv2.getTrackbarPos("Min Area", "kontrol deteksi")

    # 1. Ubah menjadi kanvas 1 channel (hitam-putih)
    mask_tampil = np.zeros(hsv.shape[:2], dtype=np.uint8)

    cv2.rectangle(frame, (10, 10), (240, 145), (0, 0, 0), -1)

    posisi_y_teks = 35
    total_semua = 0

    for nama_warna, info in daftar_warna.items():
      mask_gabungan = np.zeros(hsv.shape[:2], dtype=np.uint8)

      for lower, upper in info["ranges"]:
        mask_sementara = cv2.inRange(hsv, lower, upper)
        mask_gabungan = cv2.bitwise_or(mask_gabungan, mask_sementara)

      mask_gabungan = cv2.erode(mask_gabungan, kernel, iterations=1)
      mask_gabungan = cv2.dilate(mask_gabungan, kernel, iterations=2)

      # 2. Gabungkan semua objek yang terdeteksi menjadi putih (255)
      mask_tampil = cv2.bitwise_or(mask_tampil, mask_gabungan)

      warna_kotak = info["box_color"]
      contours, _ = cv2.findContours(
          mask_gabungan, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
      )

      jumlah_per_warna = 0

      for contour in contours:
        if cv2.contourArea(contour) > minarea:
          jumlah_per_warna += 1
          x, y, w, h = cv2.boundingRect(contour)

          cv2.rectangle(frame, (x, y), (x + w, y + h), warna_kotak, 3)
          cv2.putText(
              frame,
              f"{nama_warna} #{jumlah_per_warna}",
              (x, y - 10),
              cv2.FONT_HERSHEY_SIMPLEX,
              0.6,
              warna_kotak,
              2,
          )

      total_semua += jumlah_per_warna

      cv2.putText(
          frame,
          f"{nama_warna}: {jumlah_per_warna}",
          (20, posisi_y_teks),
          cv2.FONT_HERSHEY_SIMPLEX,
          0.65,
          warna_kotak,
          2,
      )
      posisi_y_teks += 25

    cv2.putText(
        frame,
        f"Total Semua: {total_semua}",
        (20, posisi_y_teks + 5),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (255, 255, 255),
        2,
    )

    cv2.imshow("deteksi multi warna", frame)
    cv2.imshow("mask multi warna", mask_tampil)

    if cv2.waitKey(1) & 0xFF == ord("c"):
      cap.release()
      tutup_jendela()
      break


demo_multi_warna()
