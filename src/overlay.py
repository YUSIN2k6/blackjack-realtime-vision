import cv2
import numpy as np

SUIT_SHORT = {
    "hearts": "H",
    "diamonds": "D",
    "spades": "S",
    "clubs": "C",
    "hidden": "?",
}


def format_card_label(rank: str, suit: str) -> str:
    if rank in ("?", "card_back", "hidden") or suit in ("hidden", "?"):
        return "[?]"
    s = SUIT_SHORT.get(suit.lower(), suit[:1].upper())
    return f"{rank} {s}".strip()


def draw_overlay(
    frame: np.ndarray,
    det_result: dict,
    p_hand: dict,
    advice: dict,
    hud_pos: tuple[int, int] = (16, 16),
    hud_font_size: int = 13,
) -> np.ndarray:
    vis = frame.copy()
    fh, fw = vis.shape[:2]
    detections = det_result.get("detections", [])

    for det in detections:
        x, y, w, h = det["box"]
        is_hidden = det.get("is_hidden", False) or det["rank"] == "?"

        # Lá bài ngửa: Khung xanh lá neon; Lá bài úp: Khung vàng hổ phách sang trọng
        color = (10, 130, 220) if is_hidden else (0, 255, 120)
        label = "[?]" if is_hidden else format_card_label(det["rank"], det["suit"])

        # Khung chữ nhật bao quanh lá bài
        cv2.rectangle(vis, (x, y), (x + w, y + h), color, 3)

        # Nhãn số + chất to rõ ngay phía trên khung
        (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.85, 2)
        ty1 = max(2, y - th - 10)
        cv2.rectangle(vis, (x, ty1), (x + tw + 10, ty1 + th + 8), (10, 15, 28), -1)
        cv2.putText(vis, label, (x + 5, ty1 + th + 2), cv2.FONT_HERSHEY_SIMPLEX, 0.85, color, 2)

    dealer_str = ", ".join(
        format_card_label(c.split("_of_")[0], c.split("_of_")[1]) if "_of_" in c else "[?]"
        for c in det_result.get("dealer_cards", [])
    ) or "None"
    player_str = ", ".join(
        format_card_label(c.split("_of_")[0], c.split("_of_")[1]) if "_of_" in c else "[?]"
        for c in det_result.get("player_cards", [])
    ) or "None"

    player_score = p_hand.get("total", 0)
    probs = advice.get("probs", {"HIT": 0, "STAND": 0, "DOUBLE": 0})
    best_action = advice.get("action", "WAIT")

    # Tỷ lệ khung HUD và cỡ chữ theo hud_font_size (mặc định 13 -> scale 0.75, khung 504x189)
    ratio = max(0.75, min(2.0, hud_font_size / 13.0))
    box_w = min(fw - 16, int(504 * ratio))
    box_h = min(fh - 16, int(189 * ratio))
    hx = max(0, min(fw - box_w, int(hud_pos[0])))
    hy = max(0, min(fh - box_h, int(hud_pos[1])))
    x1, y1, x2, y2 = hx, hy, hx + box_w, hy + box_h

    hud_bg = vis.copy()
    cv2.rectangle(hud_bg, (x1, y1), (x2, y2), (13, 20, 36), -1)
    cv2.addWeighted(hud_bg, 0.72, vis, 0.28, 0, vis)
    cv2.rectangle(vis, (x1, y1), (x2, y2), (245, 185, 39), 2)

    font = cv2.FONT_HERSHEY_SIMPLEX
    f_scale = 0.75 * ratio
    thickness = 2 if ratio < 1.35 else 3
    cv2.putText(vis, f"DEALER: {dealer_str}", (x1 + int(14 * ratio), y1 + int(34 * ratio)), font, f_scale, (255, 255, 255), thickness, cv2.LINE_AA)
    cv2.putText(vis, f"PLAYER ({player_score}): {player_str}", (x1 + int(14 * ratio), y1 + int(68 * ratio)), font, f_scale, (255, 255, 255), thickness, cv2.LINE_AA)
    cv2.putText(vis, "ADVICE:", (x1 + int(14 * ratio), y1 + int(104 * ratio)), font, f_scale, (39, 185, 245), thickness, cv2.LINE_AA)

    sorted_actions = sorted(
        [("HIT", probs.get("HIT", 0)), ("STAND", probs.get("STAND", 0)), ("DOUBLE", probs.get("DOUBLE", 0))],
        key=lambda item: item[1],
        reverse=True,
    )

    for idx, (act_name, pct_val) in enumerate(sorted_actions):
        y_pos = y1 + int((104 + idx * 32) * ratio)
        is_top = (act_name == best_action) and (pct_val > 0)
        text_color = (0, 255, 120) if is_top else (200, 210, 225)
        cv2.putText(vis, f"{act_name} ({pct_val}%)", (x1 + int(125 * ratio), y_pos), font, f_scale, text_color, thickness, cv2.LINE_AA)

    return vis