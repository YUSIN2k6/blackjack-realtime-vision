"""
detector.py
Hệ thống nhận diện lá bài tốc độ cao tích hợp AI Deep Learning (Batch Inference):
- Nhận diện Số trên (Rank CNN): 13 nhãn ('A', '2', ..., 'K')
- Nhận diện Chất dưới (Suit CNN): 4 nhãn ('clubs', 'diamonds', 'hearts', 'spades')
- Tự động nhận biết lá bài úp (Hole Card / Card Back)
- Tối ưu phản hồi tức thì (< 30ms) ngay khi lá bài vừa xuất hiện trên bàn.
"""

import json
import os
import cv2
import numpy as np
import torch
import torch.nn as nn

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


class CardPatchCNN(nn.Module):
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


def _nms(detections: list[dict], iou_thresh: float = 0.25) -> list[dict]:
    if not detections:
        return []
    detections = sorted(detections, key=lambda d: d["score"], reverse=True)
    kept = []
    for det in detections:
        x1, y1, w1, h1 = det["box"]
        overlap = False
        for k in kept:
            x2, y2, w2, h2 = k["box"]
            ix1, iy1 = max(x1, x2), max(y1, y2)
            ix2, iy2 = min(x1 + w1, x2 + w2), min(y1 + h1, y2 + h2)
            inter = max(0, ix2 - ix1) * max(0, iy2 - iy1)
            union = w1 * h1 + w2 * h2 - inter
            if union > 0 and (inter / union) > iou_thresh:
                overlap = True
                break
        if not overlap:
            kept.append(det)
    return kept


class CardDetector:
    def __init__(self, models_dir: str = "models"):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        if not os.path.isabs(models_dir):
            models_dir = os.path.join(PROJECT_ROOT, models_dir)
        self.models_dir = models_dir

        rank_cls_path = os.path.join(models_dir, "rank_classes.json")
        suit_cls_path = os.path.join(models_dir, "suit_classes.json")
        rank_model_path = os.path.join(models_dir, "rank_cnn.pth")
        suit_model_path = os.path.join(models_dir, "suit_cnn.pth")

        if not os.path.exists(rank_model_path) or not os.path.exists(suit_model_path):
            raise FileNotFoundError(f"Chưa tìm thấy mô hình AI trong thư mục: {models_dir}")

        with open(rank_cls_path, "r", encoding="utf-8") as f:
            self.rank_classes = json.load(f)
        with open(suit_cls_path, "r", encoding="utf-8") as f:
            self.suit_classes = json.load(f)

        # Nạp mô hình PyTorch vào GPU/CPU
        self.rank_model = CardPatchCNN(num_classes=len(self.rank_classes)).to(self.device)
        self.rank_model.load_state_dict(torch.load(rank_model_path, map_location=self.device))
        self.rank_model.eval()

        self.suit_model = CardPatchCNN(num_classes=len(self.suit_classes)).to(self.device)
        self.suit_model.load_state_dict(torch.load(suit_model_path, map_location=self.device))
        self.suit_model.eval()

        self.tracked_cards = []
        self.mode = "cnn"  # "cnn" (OpenCV + CNN) hoặc "yolo" (YOLOv8)
        self.yolo_model = None
        self.yolo_model_path = os.path.join(models_dir, "yolo_cards.pt")

    def set_mode(self, mode: str) -> str:
        """Chuyển đổi giữa chế độ 'cnn' (OpenCV + CNN) và 'yolo' (YOLOv8)."""
        mode = mode.lower()
        if mode == "yolo":
            if self.yolo_model is None:
                if not os.path.exists(self.yolo_model_path):
                    raise FileNotFoundError(f"Chưa tìm thấy model YOLO tại: {self.yolo_model_path}")
                from ultralytics import YOLO
                self.yolo_model = YOLO(self.yolo_model_path)
            self.mode = "yolo"
        else:
            self.mode = "cnn"
        self.tracked_cards = []
        return self.mode

    @staticmethod
    def _parse_yolo_label(cls_name: str) -> tuple[str, str, str]:
        suit_map = {"C": "clubs", "D": "diamonds", "H": "hearts", "S": "spades"}
        s_char = cls_name[-1].upper()
        r_name = cls_name[:-1].upper()
        s_name = suit_map.get(s_char, "spades")
        return r_name, s_name, f"{r_name}_of_{s_name}"

    def _detect_yolo_raw(self, frame: np.ndarray) -> list[dict]:
        if self.yolo_model is None:
            return []
        dev = 0 if self.device.type == "cuda" else "cpu"
        results = self.yolo_model.predict(frame, imgsz=1280, conf=0.25, iou=0.45, verbose=False, device=dev)
        raw_dets = []
        for r in results:
            if r.boxes is None:
                continue
            names = r.names
            for box in r.boxes:
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                conf = float(box.conf[0].item())
                cls_id = int(box.cls[0].item())
                cls_name = str(names[cls_id])
                r_name, s_name, label = self._parse_yolo_label(cls_name)
                raw_dets.append({
                    "label": label,
                    "rank": r_name,
                    "suit": s_name,
                    "score": conf,
                    "box": (int(x1), int(y1), max(1, int(x2 - x1)), max(1, int(y2 - y1))),
                    "is_hidden": False,
                })
        dets = _nms(raw_dets, iou_thresh=0.35)
        # Loại bỏ góc ngược của cùng 1 lá bài (2 góc trùng nhãn nằm gần nhau trong phạm vi 1 lá bài)
        dets.sort(key=lambda d: d["score"], reverse=True)
        filtered = []
        for d in dets:
            cx = d["box"][0] + d["box"][2] / 2
            cy = d["box"][1] + d["box"][3] / 2
            is_dup_corner = any(
                f["label"] == d["label"]
                and ((cx - (f["box"][0] + f["box"][2] / 2)) ** 2 + (cy - (f["box"][1] + f["box"][3] / 2)) ** 2) ** 0.5 < 220
                for f in filtered
            )
            if not is_dup_corner:
                filtered.append(d)
        return filtered

    def detect(self, frame: np.ndarray) -> dict:
        """
        Nhận diện tức thì theo chế độ đang chọn ('cnn' hoặc 'yolo').
        """
        fh, fw = frame.shape[:2]
        if self.mode == "yolo":
            detections = self._detect_yolo_raw(frame)
            if not detections and not self.tracked_cards:
                return {"detections": [], "dealer_cards": [], "player_cards": []}
        else:
            detections = self._detect_cnn_raw(frame, fh, fw)
            if detections is None:
                return {"detections": [], "dealer_cards": [], "player_cards": []}

        return self._track_and_split(detections, fh)

    def _detect_cnn_raw(self, frame: np.ndarray, fh: int, fw: int) -> list[dict] | None:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY) if frame.ndim == 3 else frame

        # Ngưỡng 185 tách biệt triệt để lá bài thật khỏi các khung vẽ overlay (xanh lá ~148, vàng hổ phách ~135)
        # Sử dụng RETR_LIST để tìm toàn bộ lá bài ngay cả khi cửa sổ trình duyệt có viền sáng hoặc taskbar
        _, thresh = cv2.threshold(gray, 185, 255, cv2.THRESH_BINARY)
        cnts, _ = cv2.findContours(thresh, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)

        raw_candidates = []
        for c in cnts:
            x, y, w, h = cv2.boundingRect(c)
            aspect = h / float(w) if w > 0 else 0
            bbox_area = w * h
            # Lọc chính xác lá bài thật (kích thước chuẩn ~230x320px), loại bỏ hoàn toàn các khung nhỏ vẽ chân dung bên trong lá hình K, Q, J
            if bbox_area > 45000 and 1.10 <= aspect <= 1.80 and w > 180 and h > 220:
                raw_candidates.append((x, y, w, h, bbox_area))

        # Giữ lại khung viền lớn nhất của lá bài (loại bỏ các khung nhỏ lồng bên trong hình vẽ lá bài)
        raw_candidates.sort(key=lambda b: b[4], reverse=True)
        card_candidates = []
        for cand in raw_candidates:
            x1, y1, w1, h1, _ = cand
            cx, cy = x1 + w1 / 2, y1 + h1 / 2
            is_inside = False
            for k in card_candidates:
                kx, ky, kw, kh = k
                if kx <= cx <= kx + kw and ky <= cy <= ky + kh:
                    is_inside = True
                    break
            if not is_inside:
                card_candidates.append((x1, y1, w1, h1))

        # Nếu không có lá bài nào trên bàn (giữa hai ván hoặc vừa bấm chia bài), tự động xóa sạch bộ nhớ theo dõi ván cũ
        if not card_candidates:
            self.tracked_cards = []
            return None

        raw_dets = []
        up_card_indices = []
        t_ranks = []
        t_suits = []

        # 2. Phân loại lá bài úp và trích xuất đặc trưng bài ngửa
        for idx, (x, y, w, h) in enumerate(card_candidates):
            cx1, cy1 = x + int(w * 0.03), y + int(h * 0.03)
            cx2, cy2 = x + int(w * 0.25), y + int(h * 0.38)
            corner_bgr = frame[cy1:cy2, cx1:cx2]
            if corner_bgr.shape[0] < 10 or corner_bgr.shape[1] < 10:
                continue

            # Kiểm tra bài úp dựa trên độ sáng góc bài
            corner_gray_mean = cv2.cvtColor(corner_bgr, cv2.COLOR_BGR2GRAY).mean()
            if corner_gray_mean < 165:
                raw_dets.append({
                    "label": "card_back",
                    "rank": "?",
                    "suit": "hidden",
                    "score": 1.0,
                    "box": (x, y, w, h),
                    "is_hidden": True,
                })
                continue

            ch = corner_bgr.shape[0]
            rank_bgr = corner_bgr[0 : int(ch * 0.36), :]
            suit_bgr = corner_bgr[int(ch * 0.36) : int(ch * 0.85), :]

            rank_rgb = cv2.cvtColor(cv2.resize(rank_bgr, (32, 32)), cv2.COLOR_BGR2RGB)
            suit_rgb = cv2.cvtColor(cv2.resize(suit_bgr, (32, 32)), cv2.COLOR_BGR2RGB)

            t_r = torch.from_numpy(rank_rgb).permute(2, 0, 1).unsqueeze(0).float() / 127.5 - 1.0
            t_s = torch.from_numpy(suit_rgb).permute(2, 0, 1).unsqueeze(0).float() / 127.5 - 1.0

            t_ranks.append(t_r)
            t_suits.append(t_s)
            up_card_indices.append((x, y, w, h))

        # 3. Suy luận AI đồng thời toàn bộ các lá bài (Batch Inference siêu tốc)
        if t_ranks:
            batch_rank = torch.cat(t_ranks, dim=0).to(self.device)
            batch_suit = torch.cat(t_suits, dim=0).to(self.device)

            with torch.no_grad():
                r_outs = torch.softmax(self.rank_model(batch_rank), dim=1)
                s_outs = torch.softmax(self.suit_model(batch_suit), dim=1)

                r_scores, r_indices = torch.max(r_outs, dim=1)
                s_scores, s_indices = torch.max(s_outs, dim=1)

            for i, (x, y, w, h) in enumerate(up_card_indices):
                r_name = self.rank_classes[r_indices[i].item()]
                s_name = self.suit_classes[s_indices[i].item()]
                conf = float((r_scores[i].item() + s_scores[i].item()) / 2.0)
                label = f"{r_name}_of_{s_name}"

                raw_dets.append({
                    "label": label,
                    "rank": r_name,
                    "suit": s_name,
                    "score": conf,
                    "box": (x, y, w, h),
                    "is_hidden": False,
                })

        return _nms(raw_dets, iou_thresh=0.2)

    def _track_and_split(self, detections: list[dict], fh: int) -> dict:
        # 4. Ổn định hoá nhãn theo thời gian (Temporal Stabilization) tránh rung lắc, đổi số liên tục
        new_tracked = []
        used_trk_ids = set()
        for det in detections:
            x, y, w, h = det["box"]
            matched = None
            matched_idx = -1
            best_dist = 45
            for idx, trk in enumerate(self.tracked_cards):
                if idx in used_trk_ids:
                    continue
                tx, ty = trk["box"][:2]
                dist = ((x - tx) ** 2 + (y - ty) ** 2) ** 0.5
                if dist < best_dist:
                    best_dist = dist
                    matched = trk
                    matched_idx = idx
            if matched_idx >= 0:
                used_trk_ids.add(matched_idx)

            if matched:
                if det.get("is_hidden", False) or det["rank"] == "?":
                    label, rank, suit, score = "card_back", "?", "hidden", 1.0
                    mismatches = 0
                elif det["label"] != matched["label"]:
                    mismatches = matched.get("mismatches", 0) + 1
                    # Khi sang ván mới hoặc lá bài thay đổi: nếu nhận diện được bài mới với độ tự tin cao (>0.75) hoặc khác liên tiếp >= 2 frame -> cập nhật ngay
                    if mismatches >= 2 or det["score"] > 0.75:
                        label, rank, suit, score = det["label"], det["rank"], det["suit"], det["score"]
                        mismatches = 0
                    else:
                        label, rank, suit, score = matched["label"], matched["rank"], matched["suit"], matched["score"]
                else:
                    label, rank, suit, score = det["label"], det["rank"], det["suit"], max(det["score"], matched["score"])
                    mismatches = 0

                new_tracked.append({
                    "label": label,
                    "rank": rank,
                    "suit": suit,
                    "score": score,
                    "box": (x, y, w, h),
                    "is_hidden": (rank == "?" or suit == "hidden"),
                    "hits": matched["hits"] + 1,
                    "mismatches": mismatches,
                    "missed": 0,
                })
            else:
                new_tracked.append({
                    "label": det["label"],
                    "rank": det["rank"],
                    "suit": det["suit"],
                    "score": det["score"],
                    "box": (x, y, w, h),
                    "is_hidden": det.get("is_hidden", False),
                    "hits": 1,
                    "mismatches": 0,
                    "missed": 0,
                })

        # Giữ lại các lá bài ở chế độ YOLO nếu bị hụt tối đa 5 frame liên tiếp để chống nhấp nháy
        if self.mode == "yolo":
            for idx, trk in enumerate(self.tracked_cards):
                if idx not in used_trk_ids:
                    missed = trk.get("missed", 0) + 1
                    if missed <= 5:
                        trk_copy = dict(trk)
                        trk_copy["missed"] = missed
                        new_tracked.append(trk_copy)

        self.tracked_cards = new_tracked
        final_detections = self.tracked_cards

        mid_y = fh * 0.48
        dealer = sorted([d for d in final_detections if (d["box"][1] + d["box"][3] / 2) < mid_y], key=lambda d: d["box"][0])
        player = sorted([d for d in final_detections if (d["box"][1] + d["box"][3] / 2) >= mid_y], key=lambda d: d["box"][0])

        return {
            "detections": final_detections,
            "dealer_cards": [d["label"] for d in dealer],
            "player_cards": [d["label"] for d in player],
        }
