import cv2
import numpy as np

def tutup_jendela():
    cv2.destroyAllWindows()
    cv2.waitKey(1)

def demo_1(tampilkan):

    kanvas = np.ones(shape=(400, 600, 3), dtype= np.uint8) * 240

    cv2.circle(kanvas, (130, 150), 60, (255, 0, 0), -1)#circle biru
    cv2.circle(kanvas, (480, 150), 60, (0, 220, 255), -1)#circle kuning
    cv2.circle(kanvas, (300, 300), 60, (0, 0, 255), -1)#circle merah
    cv2.rectangle(kanvas, (250, 90), (370, 210), (50, 200, 50), -1)#rectangle hijau
    cv2.putText(
        kanvas, 
        "Bootcamp openCV day 6",
        (150, 385),
        cv2.FONT_HERSHEY_COMPLEX,
        0.8,
        (30, 30, 30),
        2
    ) #text bootcamp

    nama_file = "gambar1.png"
    cv2.imwrite(nama_file, kanvas)

    gambar = cv2.imread(nama_file, cv2.IMREAD_COLOR)
    if gambar is None:
        raise FileNotFoundError("file tidak ditemukan")

    if tampilkan:
        cv2.imshow("Hasil Gambar", gambar)
        cv2.waitKey(0)
        tutup_jendela()

    return gambar

def demo_2():
    gambar = demo_1(tampilkan=False)

    gambarKecil = cv2.resize(gambar, (300, 200))
    cv2.imshow("Gambar Kecil", gambarKecil)

    potonganLingkaran = gambar [70:230, 50:210]
    cv2.imshow("Potongan Lingkaran", potonganLingkaran)

    abu = cv2.cvtColor(gambar, cv2.COLOR_BGR2GRAY)
    cv2.imshow("grey", abu)

    hsv = cv2.cvtColor(gambar, cv2.COLOR_BGR2HSV)
    cv2.imshow("hsv", hsv)

    luv = cv2.cvtColor(gambar, cv2.COLOR_BGR2LUV)
    cv2.imshow("luv", luv)

    lab = cv2.cvtColor(gambar, cv2.COLOR_BGR2LAB)
    cv2.imshow("lab", lab)

    cv2.waitKey (0)
    tutup_jendela()

def demo_3() :
    kanvas = np.zeros((400, 500, 3), dtype= np.uint8)
    #membuat line
    cv2.line(kanvas, (40, 40), (460, 40), (255, 0, 0), 3)
    #membuat kotak
    cv2.rectangle(kanvas, (100, 90), (400, 290), (0, 255, 0), 5)#rectangle hijau
    #lingakarn merah
    cv2.circle(kanvas, (250, 190), 50, (0, 0, 255), -1)#circle merah
    cv2.imshow("Anotasi", kanvas)

    cv2.waitKey(0)
    tutup_jendela()

def demo_4 ():
    demo_1 (tampilkan=False)
    gambar_gray = cv2.imread("gambar1.png", cv2.IMREAD_GRAYSCALE)
    cv2.imshow("grayscale", gambar_gray)

    blur = cv2.GaussianBlur (gambar_gray, (5, 5), 0)
    cv2.imshow("blur", blur)

    _, biner = cv2.threshold(blur, 180, 225, cv2.THRESH_BINARY_INV) #_. itu treshold, 180 (klo gambar < 180 bakal dibuang)
    cv2.imshow("binary thresh", blur)

    cv2.waitKey(0)
    tutup_jendela()

kamera = cv2.VideoCapture(0)
if not kamera.isOpened:
    print("Kamera Error")

while True:
    ret, frame = kamera.read()
    if not ret:
        break

    cv2.imshow("Frame", frame)
    if cv2.waitKey(1) & 0xFF == ord ('x'):
        break

kamera.release()
tutup_jendela 

class DetektorWarna:
    def __init__(seld, nama_warna, batar_bawah, batas_atas, luas_minimal):
        self.nama_warna = nama_warna
        self.batas_bawah = batas_bawah
        self.batas_atas = batas_atas
        self.luas_minimal = luas_minimal
        self.kernel = np.ones((5,5), np.uint8)

    def proses_frame(self, frame):
        hasil = frame.copy()

        #haluskan blur
        blur = cv2.GaussianBlur(hasil, (7, 7), 0)
        #ubah ke hsv
        hsv = cv2.cvtColor(blur, cv2.COLOR_BGR2HSV)
        #filter/masking warna
        mask = cv2.inRange(hsv, self.batas_atas, self.batas_bawah)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, self.kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, self.kernel)

        kontur_list, _ = cv2.findContours(
            mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE
        )

        for kontur in kontur_list:
            luas = cv2.contourArea(kontur)
            if luas > self.luas_minimal:
                x, y, w, h = cv2.boundingRect (kontur)
                pusat_x = x + w 
                pusat_y = y + h

                cv2.rectangle(hasil, (x,y), (x+w, y+h), (0, 255, 0), 0)
                cv2.circle (hasil, (pusat_x), (pusat_y), 5 (0,0,255), -1)
                cv2.putText(
                    hasil,
                    f"{self.nama_warna}({pusat_x}, {pusat_y})",
                    (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),
                    2
                )

        return hasil, mask
           
