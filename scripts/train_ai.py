"""
train_ai.py
Huấn luyện 2 mạng nơ-ron CNN nhẹ bằng PyTorch:
1. RankNet: Nhận diện Số trên (13 classes: A, 2, ..., K)
2. SuitNet: Nhận diện Chất dưới (4 classes: clubs, diamonds, hearts, spades)
Lưu trọng số mô hình vào thư mục models/
"""

import json
import os
import time
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, random_split
from torchvision import datasets, transforms

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
MODELS_DIR = "models"
os.makedirs(MODELS_DIR, exist_ok=True)


class CardPatchCNN(nn.Module):
    """Mạng CNN gọn nhẹ tối ưu inference dưới 1ms trên CPU."""
    def __init__(self, num_classes: int):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(3, 32, kernel_size=3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),  # 16x16

            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),  # 8x8

            nn.Conv2d(64, 128, kernel_size=3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.AdaptiveAvgPool2d((4, 4)),  # 4x4
        )
        self.classifier = nn.Sequential(
            nn.Dropout(0.2),
            nn.Linear(128 * 4 * 4, 128),
            nn.ReLU(inplace=True),
            nn.Linear(128, num_classes),
        )

    def forward(self, x):
        x = self.features(x)
        x = x.view(x.size(0), -1)
        return self.classifier(x)


def train_single_model(
    data_dir: str,
    model_name: str,
    epochs: int = 12,
    batch_size: int = 32,
    lr: float = 1e-3,
):
    print(f"\n==========================================")
    print(f"[*] Bắt đầu huấn luyện mô hình: {model_name.upper()}")
    print(f"[*] Thiết bị tính toán: {DEVICE}")
    print(f"==========================================")

    transform = transforms.Compose([
        transforms.Resize((32, 32)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.5, 0.5, 0.5], std=[0.5, 0.5, 0.5]),
    ])

    full_dataset = datasets.ImageFolder(data_dir, transform=transform)
    classes = full_dataset.classes
    num_classes = len(classes)
    print(f"-> Số lớp ({num_classes}): {classes}")
    print(f"-> Tổng số lượng ảnh: {len(full_dataset)}")

    # Chia 85% Train, 15% Validation
    val_size = int(0.15 * len(full_dataset))
    train_size = len(full_dataset) - val_size
    train_dataset, val_dataset = random_split(
        full_dataset,
        [train_size, val_size],
        generator=torch.Generator().manual_seed(42),
    )

    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)

    model = CardPatchCNN(num_classes=num_classes).to(DEVICE)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)

    best_val_acc = 0.0
    model_save_path = os.path.join(MODELS_DIR, f"{model_name}_cnn.pth")
    classes_save_path = os.path.join(MODELS_DIR, f"{model_name}_classes.json")

    t_start = time.time()
    for epoch in range(1, epochs + 1):
        # 1. Train loop
        model.train()
        train_loss, train_correct = 0.0, 0
        for images, labels in train_loader:
            images, labels = images.to(DEVICE), labels.to(DEVICE)
            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()

            train_loss += loss.item() * images.size(0)
            preds = outputs.argmax(dim=1)
            train_correct += (preds == labels).sum().item()

        train_acc = (train_correct / train_size) * 100.0

        # 2. Validation loop
        model.eval()
        val_loss, val_correct = 0.0, 0
        with torch.no_grad():
            for images, labels in val_loader:
                images, labels = images.to(DEVICE), labels.to(DEVICE)
                outputs = model(images)
                loss = criterion(outputs, labels)
                val_loss += loss.item() * images.size(0)
                preds = outputs.argmax(dim=1)
                val_correct += (preds == labels).sum().item()

        val_acc = (val_correct / val_size) * 100.0

        if val_acc >= best_val_acc:
            best_val_acc = val_acc
            torch.save(model.state_dict(), model_save_path)

        print(
            f"Epoch [{epoch:02d}/{epochs:02d}] "
            f"- Train Acc: {train_acc:.2f}% "
            f"- Val Acc: {val_acc:.2f}% (Best: {best_val_acc:.2f}%)"
        )

    # Lưu danh sách nhãn lớp
    with open(classes_save_path, "w", encoding="utf-8") as f:
        json.dump(classes, f, indent=2)

    total_time = time.time() - t_start
    print(f"[+] Hoàn tất huấn luyện trong {total_time:.1f}s!")
    print(f"[+] Mô hình tối ưu nhất ({best_val_acc:.2f}%) đã lưu tại: {model_save_path}")
    print(f"[+] Danh sách nhãn lưu tại: {classes_save_path}")


def main():
    # 1. Huấn luyện nhận diện Số trên (Ranks - 13 lớp)
    train_single_model(
        data_dir="data/dataset_train/ranks",
        model_name="rank",
        epochs=12,
        batch_size=32,
        lr=1e-3,
    )

    # 2. Huấn luyện nhận diện Chất dưới (Suits - 4 lớp)
    train_single_model(
        data_dir="data/dataset_train/suits",
        model_name="suit",
        epochs=10,
        batch_size=32,
        lr=1e-3,
    )


if __name__ == "__main__":
    main()
