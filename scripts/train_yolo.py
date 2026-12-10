"""
train_yolo.py
Huấn luyện mô hình YOLOv8n nhận diện 52 lá bài (hỗ trợ bài nghiêng góc, xếp chồng, video YouTube).
"""

import os
import shutil
from ultralytics import YOLO

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_YAML = os.path.join(PROJECT_ROOT, "data", "Playing Cards.v1i.yolov8", "data.yaml")
OUTPUT_MODEL = os.path.join(PROJECT_ROOT, "models", "yolo_cards.pt")


def main():
    os.makedirs(os.path.join(PROJECT_ROOT, "models"), exist_ok=True)
    model = YOLO("yolov8n.pt")  # Tải trọng số nền YOLOv8n siêu nhẹ

    results = model.train(
        data=DATA_YAML,
        epochs=30,
        imgsz=640,
        batch=16,
        device=0,  # Chạy trực tiếp trên GPU RTX 4060
        project=os.path.join(PROJECT_ROOT, "runs_yolo"),
        name="cards_yolov8n",
        exist_ok=True,
    )

    best_pt = os.path.join(PROJECT_ROOT, "runs_yolo", "cards_yolov8n", "weights", "best.pt")
    if os.path.exists(best_pt):
        shutil.copy2(best_pt, OUTPUT_MODEL)
        print(f"\n[OK] Đã lưu model YOLOv8 tốt nhất tại: {OUTPUT_MODEL}")
    else:
        print("\n[WARN] Không tìm thấy best.pt, kiểm tra thư mục runs_yolo/cards_yolov8n/weights/")


if __name__ == "__main__":
    main()
