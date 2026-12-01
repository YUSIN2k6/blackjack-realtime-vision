"""
prepare_dataset.py
Tự động trích xuất và sinh dữ liệu huấn luyện:
- Số trên (Rank): 13 nhãn ('A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K')
- Chất dưới (Suit): 4 nhãn ('clubs', 'diamonds', 'hearts', 'spades')
Áp dụng Data Augmentation (xoay nhẹ, co giãn, đổi độ sáng) để tạo bộ dữ liệu đa dạng.
"""

import os
import random
import cv2
import numpy as np

RANKS = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]
SUITS = ["clubs", "diamonds", "hearts", "spades"]

TARGET_SIZE = (32, 32)
OUTPUT_BASE = "data/dataset_train"
SOURCE_DIRS = [
    "data/cards_2d_web",
    "web_game/blackjack/cards_dataset",
    "blackjack/cards_dataset",
    "data/cards_vn_traditional",
]


def augment_patch(img: np.ndarray, num_variations: int = 15) -> list[np.ndarray]:
    """Tạo các biến thể ảnh: xoay nhẹ, đổi độ sáng, co giãn để AI học không bị overfitting."""
    variants = [img]
    h, w = img.shape[:2]

    for _ in range(num_variations):
        # 1. Xoay nhẹ từ -8 độ đến +8 độ
        angle = random.uniform(-8.0, 8.0)
        M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1.0)
        rotated = cv2.warpAffine(img, M, (w, h), borderMode=cv2.BORDER_REPLICATE)

        # 2. Thay đổi độ sáng và tương phản
        alpha = random.uniform(0.85, 1.15)  # tương phản
        beta = random.randint(-25, 25)      # độ sáng
        bright = cv2.convertScaleAbs(rotated, alpha=alpha, beta=beta)

        # 3. Thêm nhiễu hoặc làm mờ nhẹ ngẫu nhiên
        if random.random() > 0.6:
            bright = cv2.GaussianBlur(bright, (3, 3), 0)

        variants.append(bright)

    return variants


def extract_rank_and_suit(card_bgr: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Cắt góc trên-trái và tách đôi thành: Số (Rank - trên) và Chất (Suit - dưới)."""
    h, w = card_bgr.shape[:2]

    # Vùng góc trên bên trái
    cx1, cy1 = int(w * 0.03), int(h * 0.03)
    cx2, cy2 = int(w * 0.25), int(h * 0.38)
    corner = card_bgr[cy1:cy2, cx1:cx2]

    ch, cw = corner.shape[:2]
    # Nửa trên: Số (Rank)
    rank_crop = corner[0 : int(ch * 0.36), :]
    # Nửa dưới: Chất (Suit)
    suit_crop = corner[int(ch * 0.36) : int(ch * 0.85), :]

    # Resize về kích thước chuẩn 32x32 cho mạng CNN
    rank_resized = cv2.resize(rank_crop, TARGET_SIZE, interpolation=cv2.INTER_AREA)
    suit_resized = cv2.resize(suit_crop, TARGET_SIZE, interpolation=cv2.INTER_AREA)

    return rank_resized, suit_resized


def main():
    ranks_dir = os.path.join(OUTPUT_BASE, "ranks")
    suits_dir = os.path.join(OUTPUT_BASE, "suits")

    # Tạo các thư mục nhãn
    for r in RANKS:
        os.makedirs(os.path.join(ranks_dir, r), exist_ok=True)
    for s in SUITS:
        os.makedirs(os.path.join(suits_dir, s), exist_ok=True)

    rank_counts = {r: 0 for r in RANKS}
    suit_counts = {s: 0 for s in SUITS}

    processed_stems = set()

    for folder in SOURCE_DIRS:
        if not os.path.isdir(folder):
            continue
        print(f"[*] Đang quét nguồn: {folder}")
        for fname in sorted(os.listdir(folder)):
            if not fname.lower().endswith(".png"):
                continue
            stem = fname[:-4]
            if "_of_" not in stem:
                continue

            parts = stem.split("_of_")
            rank, suit = parts[0].strip().upper(), parts[1].strip().lower()

            if rank not in RANKS or suit not in SUITS:
                continue

            img_path = os.path.join(folder, fname)
            img = cv2.imread(img_path)
            if img is None:
                continue

            # Cắt Số trên và Chất dưới
            try:
                rank_img, suit_img = extract_rank_and_suit(img)
            except Exception as e:
                print(f"Lỗi cắt {img_path}: {e}")
                continue

            # Sinh dữ liệu tăng cường (Augmentation)
            rank_variants = augment_patch(rank_img, num_variations=18)
            suit_variants = augment_patch(suit_img, num_variations=18)

            src_tag = os.path.basename(folder)
            for idx, r_var in enumerate(rank_variants):
                out_name = f"{src_tag}_{rank}_{suit}_{idx:02d}.png"
                out_path = os.path.join(ranks_dir, rank, out_name)
                cv2.imwrite(out_path, r_var)
                rank_counts[rank] += 1

            for idx, s_var in enumerate(suit_variants):
                out_name = f"{src_tag}_{suit}_{rank}_{idx:02d}.png"
                out_path = os.path.join(suits_dir, suit, out_name)
                cv2.imwrite(out_path, s_var)
                suit_counts[suit] += 1

    print("\n[+] ĐÃ HOÀN THÀNH TẠO DATASET HUẤN LUYỆN:")
    print("--- SỐ TRÊN (RANKS - 13 lớp) ---")
    total_ranks = 0
    for r in RANKS:
        print(f"  Nhãn '{r}': {rank_counts[r]} ảnh")
        total_ranks += rank_counts[r]
    print(f"-> Tổng cộng ảnh Rank: {total_ranks}")

    print("\n--- CHẤT DƯỚI (SUITS - 4 lớp) ---")
    total_suits = 0
    for s in SUITS:
        print(f"  Nhãn '{s}': {suit_counts[s]} ảnh")
        total_suits += suit_counts[s]
    print(f"-> Tổng cộng ảnh Suit: {total_suits}")


if __name__ == "__main__":
    main()
