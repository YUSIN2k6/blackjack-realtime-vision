# HỆ THỐNG THỊ GIÁC MÁY TÍNH NHẬN DIỆN BÀI BLACKJACK THỜI GIAN THỰC & TRỢ LÝ CHIẾN THUẬT AI (30 FPS)

> **Đồ Án Môn Học:** Thị Giác Máy Tính (Computer Vision)  
> **Ngôn ngữ & Công nghệ:** Python 3.10+, PyTorch (Deep Learning CNN), OpenCV, Tkinter, MSS, HTML5/CSS3/JavaScript  
> **Tốc độ xử lý:** Chuẩn 30.0 FPS mượt mà (Inference time ~12ms/frame)

---

## 📌 MỤC LỤC
1. [Giới thiệu Đồ Án](#1-giới-thiệu-đồ-án)
2. [Hướng dẫn Khởi Động (Mở Cái Gì Trước?)](#2-hướng-dẫn-khởi-động-mở-cái-gì-trước)
3. [Các Tính Năng Chính Khi Chạy](#3-các-tính-năng-chính-khi-chạy)
4. [Cấu Trúc Thư Mục Dự Án](#4-cấu-trúc-thư-mục-dự-án)
5. [Quy Trình Tự Huấn Luyện AI (Tùy Chọn)](#5-quy-trình-tự-huấn-luyện-ai-tùy-chọn)
6. [Xử Lý Lỗi Thường Gặp](#6-xử-lý-lỗi-thường-gặp)

---

## 1. GIỚI THIỆU ĐỒ ÁN

Hệ thống kết hợp giữa **Môi trường Giả lập Bàn chơi Casino Blackjack (Web Engine)** và **Hệ thống AI Thị giác Máy tính Real-time (Computer Vision Assistant)**:
- Tự động phát hiện vị trí các lá bài trên bàn nỉ tối màu.
- Ứng dụng **2 chế độ AI chuyển đổi trực tiếp** ngay trên app:
  - **`AI: OpenCV + CNN`:** Siêu nhẹ 30 FPS, phân rã góc lá bài cho **Số trên (Rank - 13 lớp)** và **Chất dưới (Suit - 4 lớp)**, tối ưu cho Web Game 2D.
  - **`AI: YOLOv8 (Tổng quát)`:** Nhận diện trực tiếp 52 lá bài bằng `YOLOv8n` (`mAP@50 = 100%`), hỗ trợ bài nghiêng góc, xếp chồng, video YouTube/camera thực tế, kèm lọc bỏ góc ngược trùng lặp.
- Tự động tính điểm (xử lý Soft/Hard Ace, 5-Card Charlie, Blackjack tự nhiên).
- Tính toán **tỷ lệ % xác suất khuyến nghị (`HIT`, `STAND`, `DOUBLE`)** theo **bộ bài 1-Deck (52 lá)** có trừ các lá bài đã lộ trên bàn, kết hợp luật Dealer dừng ở mọi 17, Peek và 5-Card Charlie.
- Quay video demo chất lượng cao 30 FPS để nộp báo cáo.

---

## 2. HƯỚNG DẪN KHỞI ĐỘNG (MỞ CÁI GÌ TRƯỚC?)

Để hệ thống hoạt động chính xác nhất, bạn hãy mở theo **thứ tự 2 bước** sau:

### 🔹 BƯỚC 1: Mở Bàn Cược Blackjack (Mở trước)
1. Vào thư mục dự án: `d:\HocTap\NAM1\NAM3\ThiGiacMayTinh\Code\DAMH\`
2. Nhấp đúp chuột mở file: **`index.html`** (hoặc [web_game/blackjack/index.html](web_game/blackjack/index.html)) bằng trình duyệt **Google Chrome** hoặc **Microsoft Edge**.
3. Bàn chơi Blackjack sẽ hiện lên với số dư mặc định **$100,000.00** và đầy đủ âm thanh sòng bạc sống động.
4. *Mẹo:* Bạn nên để cửa sổ trình duyệt chiếm khoảng 1/2 màn hình hoặc toàn màn hình để dễ quan sát.

---

### 🔹 BƯỚC 2: Mở Ứng Dụng AI Thị Giác Máy Tính (Mở sau)
1. Mở cửa sổ **Terminal** hoặc **PowerShell** tại thư mục dự án:
   ```powershell
   cd D:\HocTap\NAM1\NAM3\ThiGiacMayTinh\Code\DAMH
   ```
2. Chạy lệnh:
   ```powershell
   python src/main.py
   ```
3. Cửa sổ ứng dụng **"Blackjack Real-time Vision - 30 FPS Smooth Engine"** sẽ xuất hiện:
   - Góc trên bên phải hiển thị chỉ số thời gian thực: **`FPS: 30.0`**.
   - Màn hình trực tiếp hiển thị khung hình quét Desktop với độ trễ cực thấp (< 30ms).

---

## 3. CÁC TÍNH NĂNG CHÍNH KHI CHẠY

### ✨ Chế độ 1: Kính Trong Suốt Đè Trực Tiếp Lên Màn Hình (HUD Xuyên Thấu - `Shift + F1`)
Đây là tính năng giúp bạn chơi game trực tiếp trên trình duyệt mà không bị bất kỳ thanh công cụ hay nút bấm nào che khuất:
- Bấm nút **`BẬT KÍNH TRONG SUỐT (Shift+F1)`** hoặc ấn tổ hợp phím **`Shift + F1`**:
  - Cửa sổ Python sẽ ẩn đi, chỉ để lại lớp kính vô hình phủ lên màn hình: **hiển thị thuần khung bài, nhãn bài và thông số `DEALER`, `PLAYER`, `ADVICE (HIT / STAND / DOUBLE %)`** ngay tại vị trí bạn đã kéo thả đặt sẵn trong app chính.
  - **Click chuột xuyên thấu (Click-Through):** Chuột click xuyên qua kính xuống trình duyệt hoàn toàn bình thường.
  - **Phím tắt toàn cục khi đang bật kính:**
    - **`Shift + F1`** (hoặc **`ESC`**): Thoát Kính Trong Suốt và quay lại cửa sổ app chính.
    - **`Shift + F2`**: Bật / Dừng quay video 30 FPS.
    - **`Shift + F3`**: Làm mới bộ nhớ AI (chớp đen ~200ms báo hiệu rồi quét lại sạch sẽ từ đầu).

---

### ✨ Chế độ 2: Cửa Sổ App Chính (Window Mode & Tinh Chỉnh HUD)
- Hiển thị trực tiếp màn hình kèm khung Bounding Box và bảng gợi ý AI.
- **Kéo thả vị trí trực tiếp:** Nhấn giữ chuột trái và kéo trực tiếp trên màn hình xem trước trong app để đặt khung `DEALER / PLAYER / ADVICE` vào vị trí đẹp nhất.
- **Tùy chỉnh cỡ chữ:** Dùng thanh trượt **`Cỡ chữ`** ngay trên thanh tinh chỉnh trong app chính.
- Đầy đủ các nút điều khiển: **`QUAY`**, **`DỪNG`**, **`🔄 LÀM MỚI (Shift+F3)`**, **`BẬT KÍNH TRONG SUỐT (Shift+F1)`**, **`AI: OpenCV + CNN` ⇄ `AI: YOLOv8`**.

```
DEALER: 10 D, [?]
PLAYER (17): 7 H, K C
ADVICE:  STAND (65%)
         HIT (32%)
         DOUBLE (3%)
```

1. **Nhận diện tự động & Bắt dính tức thì (< 30ms):**
   - Khi bài vừa chia, AI bắt dính ngay lập tức.
   - Phân biệt rõ ràng bài ngửa (khung xanh lá `00e676`) và bài úp của Dealer (khung vàng kim `[?]`).
2. **Bảng HUD Trợ lý AI Thông Minh:**
   - Đánh giá bài ngửa Dealer (bỏ qua bài úp).
   - Tính toán Soft/Hard Hand, 5-Card Charlie và đưa ra lời khuyên tối ưu xác suất toán học.
3. **Quay Video Báo Cáo Chuẩn 30 FPS:**
   - Hệ thống tự động đồng bộ thời gian thực 1:1, không bị tua nhanh khi xem lại video mp4.

---

## 4. CẤU TRÚC THƯ MỤC DỰ ÁN

```
DAMH/
├── index.html                  # File chuyển hướng nhanh mở bàn chơi Web
├── README.md                   # File tài liệu hướng dẫn này
├── requirements.txt            # Thư viện phụ thuộc (OpenCV, PyTorch, MSS, Pillow)
├── prepare_dataset.py          # Script tự động cắt và sinh dataset Số & Chất
├── train_ai.py                 # Script huấn luyện 2 mạng CNN PyTorch (RankNet & SuitNet)
├── train_yolo.py               # Script huấn luyện YOLOv8n (tập dữ liệu tải từ GitHub Releases)
│
├── models/                     # Thư mục chứa trọng số AI đã huấn luyện
│   ├── rank_cnn.pth            # Model nhận diện 13 Số trên (A -> K)
│   ├── rank_classes.json       # Danh sách 13 nhãn số
│   ├── suit_cnn.pth            # Model nhận diện 4 Chất dưới (Bích, Chuồn, Rô, Cơ)
│   ├── suit_classes.json       # Danh sách 4 nhãn chất
│   └── yolo_cards.pt           # Model YOLOv8n nhận diện 52 lá bài (tổng quát)
│
├── src/                        # Mã nguồn ứng dụng Python Thị Giác Máy Tính
│   ├── main.py                 # Ứng dụng Desktop Tkinter chính + Luồng 30 FPS
│   ├── capture.py              # Bộ chụp màn hình tốc độ cao (Singleton MSS)
│   ├── detector.py             # Bộ nhận diện bài tích hợp Deep Learning CNN
│   ├── game_logic.py           # Tính điểm Blackjack, Át mềm/cứng, 5-Card Charlie
│   ├── strategy.py             # Tính toán xác suất 1-Deck (52 lá) & gợi ý HIT/STAND/DOUBLE (%)
│   └── overlay.py              # Vẽ khung bài và bảng HUD hiển thị kết quả
│
├── web_game/blackjack/         # Bàn cược Blackjack HTML5/CSS3/JS
│   ├── index.html              # Bàn nỉ xanh đen sòng bạc VIP 96vw
│   ├── style.css               # Phong cách Casino hiện đại
│   ├── blackjack.js            # Engine chia bài, dealer AI, âm thanh sòng bạc
│   └── cards_dataset/          # Bộ 56 lá bài chất lượng cao
│
└── data/
    ├── dataset_train/          # Dữ liệu ảnh đã trích xuất để train AI
    │   ├── ranks/              # 2,964 ảnh nhãn số (A, 2, ..., K)
    │   └── suits/              # 2,964 ảnh nhãn chất (clubs, diamonds, hearts, spades)
    └── real_captures/          # Thư mục tự động lưu video sau khi bấm QUAY
```

---

## 5. QUY TRÌNH TỰ HUẤN LUYỆN AI (TÙY CHỌN)

Nếu bạn muốn huấn luyện lại mô hình hoặc thêm dữ liệu bài mới:

1. **Bước 1 - Cắt và sinh dữ liệu huấn luyện:**
   ```powershell
   python prepare_dataset.py
   ```
   *Hệ thống sẽ tự động quét các ảnh bài, cắt vùng số trên & chất dưới, áp dụng Data Augmentation và sinh gần 6,000 ảnh chuẩn.*

2. **Bước 2 - Huấn luyện mạng CNN bằng PyTorch:**
   ```powershell
   python train_ai.py
   ```
   *Mô hình sẽ tự động chạy trên GPU (CUDA) hoặc CPU, đạt độ chính xác 100% trong khoảng 40-50 giây và cập nhật thẳng vào thư mục `models/`.*

---

## 6. XỬ LÝ LỖI THƯỜNG GẶP

| Hiện tượng | Nguyên nhân | Cách khắc phục |
| :--- | :--- | :--- |
| `ModuleNotFoundError: No module named 'src'` | Chạy python từ sai thư mục | File `src/main.py` đã được bổ sung cơ chế tự sửa đường dẫn. Bạn chỉ cần chạy đúng lệnh: `python src/main.py`. |
| Màn hình hiển thị bị giật hoặc đơ | Phiên bản cũ quét template 8 giây/frame | Đã được nâng cấp toàn diện sang CNN AI và bộ nhớ đệm `mss.MSS()`. Tốc độ hiện tại đạt hơn 80 FPS, cam kết mượt mà 30 FPS. |
| Không tìm thấy file model trong `models/` | Chưa huấn luyện model | Chỉ cần chạy lệnh `python train_ai.py` một lần để tự động tạo lại các file `.pth`. |
| Trình duyệt không có âm thanh khi mở web | Trình duyệt chặn autoplay | Nhấp chuột bất kỳ vào bàn cược (ví dụ bấm nút chip `+10` hoặc `DEAL`) để kích hoạt hệ thống âm thanh. |

---

*Chúc bạn hoàn thành xuất sắc buổi báo cáo Đồ án Môn học Thị Giác Máy Tính!*
