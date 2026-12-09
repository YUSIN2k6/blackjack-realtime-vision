# TỔNG HỢP QUY TRÌNH XÂY DỰNG HỆ THỐNG NHẬN DIỆN BÀI BLACKJACK THỜI GIAN THỰC

---

## 1. Chuẩn bị Dữ liệu & Huấn luyện Mô hình AI (Training Pipeline)

Hệ thống sử dụng **2 hướng tiếp cận song song** để tối ưu cả tốc độ trên Web Game 2D lẫn khả năng tổng quát trên video/camera thực tế:

### A. Nhánh 1: OpenCV + 2 Mạng CNN Nhẹ (`RankNet` & `SuitNet`) — Tối ưu cho Web Game 2D (30 FPS)
1. **Sinh dữ liệu (`prepare_dataset.py`):**
   - Cắt góc trên-trái của 52 lá bài thành 2 vùng độc lập: **Số trên (Rank - 13 lớp: `2..10, J, Q, K, A`)** và **Chất dưới (Suit - 4 lớp: `clubs, diamonds, hearts, spades`)**.
   - Áp dụng tăng cường dữ liệu (Data Augmentation) để chống nhiễu viền và lệch sáng.
2. **Huấn luyện (`train_ai.py`):**
   - Kiến trúc `CardPatchCNN` (3 tầng Conv2d + BatchNorm + MaxPool + AdaptiveAvgPool + Linear).
   - Lưu trọng số tại `models/rank_cnn.pth` và `models/suit_cnn.pth` (kèm `rank_classes.json`, `suit_classes.json`).

### B. Nhánh 2: YOLOv8n (`train_yolo.py`) — Tối ưu cho Video Thực Tế / Bài Nghiêng / Chồng Lá
1. **Dữ liệu (`data/Playing Cards.v1i.yolov8`):**
   - Bộ dữ liệu 10.100 ảnh (52 lớp bài) từ Roboflow Universe (`7.070 train / 2.020 valid / 1.010 test`).
2. **Huấn luyện trên GPU RTX 4060 (`30 epochs`, `imgsz=640`):**
   - Kết quả Validation trên 2.020 ảnh (8.080 lá bài): **Precision = 99.8%**, **Recall = 99.9%**, **mAP@50 = 100%**, **mAP@50-95 = 95.3%**.
   - Tốc độ suy luận: **~5.0 ms/ảnh** trên GPU, lưu tại `models/yolo_cards.pt`.

---

## 2. Quy Trình Nhận Diện Thời Gian Thực (`src/capture.py` & `src/detector.py`)

1. **Chụp màn hình tốc độ cao (`src/capture.py`):**
   - Dùng thư viện `mss` (Singleton) chụp trực tiếp màn hình Desktop ở tốc độ **30 FPS**.
2. **Phát hiện & Phân loại lá bài (`src/detector.py`):**
   - **Chế độ `OpenCV + CNN`:**
     - Chuyển ảnh xám, tách ngưỡng trắng (`thresh > 185`) để tìm contour lá bài theo tỷ lệ kích thước tương đối màn hình (`4.5%–25%` chiều rộng, `8.5%–45%` chiều cao, độ đặc `extent >= 0.65`).
     - Phân biệt bài ngửa và bài úp (`card_back` của Dealer dựa trên vùng tối/không có nền trắng góc trên-trái).
     - Gom toàn bộ góc lá bài chạy **Batch Inference** qua `RankNet` và `SuitNet` trong 1 lần.
   - **Chế độ `YOLOv8`:**
     - Chạy `yolo_cards.pt` ở độ phân giải `imgsz=1280`, `conf=0.25`.
     - Tự động loại bỏ góc ngược trùng lặp của cùng 1 lá bài (`< 220 px`), giữ lại góc có độ tự tin cao nhất.
3. **Ổn định theo thời gian (Temporal Stabilization):**
   - Theo dõi vị trí lá bài qua các khung hình, tự động chuyển đổi nhanh khi sang ván mới (`mismatch >= 2` hoặc `score > 0.75`), giữ ổn định khi YOLO hụt thoáng qua (`missed <= 5`), và tự xóa bộ nhớ khi bàn trống.
   - Phân chia tự động **Dealer** (nửa trên màn hình) và **Player** (nửa dưới màn hình).

---

## 3. Tính Điểm & Tư Vấn Xác Suất Chiến Thuật (`src/game_logic.py` & `src/strategy.py`)

1. **Đánh giá tay bài (`src/game_logic.py`):**
   - Tính tổng điểm, tự động xử lý **Át mềm/cứng (Soft/Hard Ace)**, nhận biết **Bust (>21)**, **Blackjack (21 với 2 lá)** và **5-Card Charlie (5 lá <= 21)**.
2. **Tính % xác suất hành động (`src/strategy.py`):**
   - Mô phỏng theo **bộ bài 1-Deck (52 lá)** có trừ đi các lá bài đã lộ trên bàn của Dealer và Player.
   - Áp dụng **Quy hoạch động (Dynamic Programming)** tính giá trị kỳ vọng (EV) của 3 lựa chọn **`STAND`**, **`HIT`**, **`DOUBLE`** theo đúng luật: *Dealer dừng ở mọi 17, kiểm tra Natural Blackjack (Peek), và 5-Card Charlie thắng*.
   - Quy đổi sang **tỷ lệ % khuyến nghị (tổng 100%)**, tô xanh lựa chọn tối ưu nhất.

---

## 4. Hiển Thị Trực Quan & Tương Tác (`src/main.py` & `src/overlay.py`)

1. **App chính (Window Mode):**
   - Xem trước màn hình 30 FPS, kéo thả chuột trực tiếp trên màn hình xem trước để đặt vị trí bảng HUD `DEALER / PLAYER / ADVICE (%)`, chỉnh **Cỡ chữ**, chuyển đổi **AI (`OpenCV + CNN` ⇄ `YOLOv8`)**, và quay video demo 30 FPS.
2. **Kính Trong Suốt Xuyên Thấu (`Shift + F1`):**
   - Ẩn cửa sổ app chính, hiển thị thuần khung bài + chữ thông số `DEALER`, `PLAYER`, `ADVICE (%)` lên thẳng màn hình chơi.
   - **Click-Through (`WS_EX_TRANSPARENT`):** Bấm chuột xuyên qua lớp kính xuống trình duyệt bình thường.
   - **Chống tự che (`WDA_EXCLUDEFROMCAPTURE`):** Bộ chụp màn hình `mss` không nhìn thấy lớp kính trong suốt, giúp AI không bao giờ bị viền xanh che mất lá bài.
   - **Phím tắt toàn cục:** `Shift + F1` (Bật/Tắt Kính), `Shift + F2` (Quay/Dừng Video), `Shift + F3` (Làm mới bộ nhớ AI), `ESC` (Thoát kính).
