import math
import os
import sys
from functools import lru_cache

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

try:
    from src.game_logic import parse_rank
except ImportError:
    from game_logic import parse_rank

# Xác suất rút bài cơ sở cho các bước đệ quy sâu
BASE_CARD_PROBS = [(v, 1.0 / 13.0) for v in range(2, 10)] + [(10, 4.0 / 13.0), (11, 1.0 / 13.0)]


def _rank_to_val(rank: str) -> int:
    if rank == "A":
        return 11
    if rank in ("K", "Q", "J", "10"):
        return 10
    return int(rank) if rank.isdigit() else 0


def _build_1deck_probs(player_cards: list[str], dealer_cards: list[str]) -> tuple[tuple[int, float], ...]:
    """Tính xác suất rút bài chính xác trên 1 bộ bài 52 lá sau khi trừ đi các lá đã lộ trên bàn."""
    counts = {v: 4 for v in range(2, 10)}
    counts[10] = 16
    counts[11] = 4

    for c in list(player_cards) + list(dealer_cards):
        if c not in ("card_back", "card_blank", "?", "hidden"):
            val = _rank_to_val(parse_rank(c))
            if val in counts and counts[val] > 0:
                counts[val] -= 1

    total_rem = sum(counts.values())
    if total_rem <= 0:
        return tuple(BASE_CARD_PROBS)
    return tuple((v, counts[v] / total_rem) for v in sorted(counts.keys()) if counts[v] > 0)


def dealer_upcard_value(dealer_cards: list[str]) -> int:
    for card in dealer_cards:
        if card not in ("card_back", "card_blank", "?", "hidden"):
            return _rank_to_val(parse_rank(card))
    return 0


def _add_card(total: int, is_soft: bool, val: int) -> tuple[int, bool]:
    new_total = total + val
    new_soft = is_soft or (val == 11)
    if new_total > 21 and new_soft:
        new_total -= 10
        new_soft = False
    return new_total, new_soft


@lru_cache(maxsize=None)
def _dealer_draw_dist(total: int, is_soft: bool) -> tuple[float, ...]:
    """Phân phối xác suất điểm cuối của Dealer (luật Dealer dừng ở mọi 17)."""
    if total > 21:
        return (0.0, 0.0, 0.0, 0.0, 0.0, 1.0)
    if total >= 17:
        res = [0.0] * 6
        res[total - 17] = 1.0
        return tuple(res)

    acc = [0.0] * 6
    for val, prob in BASE_CARD_PROBS:
        nt, ns = _add_card(total, is_soft, val)
        sub = _dealer_draw_dist(nt, ns)
        for i in range(6):
            acc[i] += prob * sub[i]
    return tuple(acc)


def _dealer_dist_1deck(d_val: int, deck_probs: tuple[tuple[int, float], ...]) -> tuple[float, ...]:
    """Phân phối điểm cuối của Dealer theo bộ bài 1 deck hiện tại + luật Peek Natural Blackjack."""
    if d_val == 10:
        filtered = [(v, p) for v, p in deck_probs if v != 11]
    elif d_val == 11:
        filtered = [(v, p) for v, p in deck_probs if v != 10]
    else:
        filtered = list(deck_probs)

    s_p = sum(p for _, p in filtered)
    hole_probs = [(v, p / s_p) for v, p in filtered] if s_p > 0 else BASE_CARD_PROBS

    acc = [0.0] * 6
    for val, prob in hole_probs:
        nt, ns = _add_card(d_val, d_val == 11, val)
        sub = _dealer_draw_dist(nt, ns)
        for i in range(6):
            acc[i] += prob * sub[i]
    return tuple(acc)


def _stand_ev(p_total: int, p_len: int, d_val: int, deck_probs: tuple[tuple[int, float], ...]) -> float:
    if p_total > 21:
        return -1.0
    if p_len >= 5:
        return 1.0  # Luật 5-Card Charlie tự động thắng
    dd = _dealer_dist_1deck(d_val, deck_probs)
    win = dd[5] + sum(dd[i] for i, d_score in enumerate((17, 18, 19, 20, 21)) if p_total > d_score)
    loss = sum(dd[i] for i, d_score in enumerate((17, 18, 19, 20, 21)) if p_total < d_score)
    return win - loss


@lru_cache(maxsize=None)
def _future_best_ev(p_total: int, p_soft: bool, p_len: int, d_val: int) -> float:
    if p_total >= 21 or p_len >= 5:
        return _stand_ev(p_total, p_len, d_val, tuple(BASE_CARD_PROBS))
    stand_v = _stand_ev(p_total, p_len, d_val, tuple(BASE_CARD_PROBS))
    hit_v = 0.0
    for val, prob in BASE_CARD_PROBS:
        nt, ns = _add_card(p_total, p_soft, val)
        if nt > 21:
            hit_v += prob * (-1.0)
        elif p_len + 1 >= 5:
            hit_v += prob * 1.0
        else:
            hit_v += prob * _future_best_ev(nt, ns, p_len + 1, d_val)
    return max(stand_v, hit_v)


def _hit_ev(p_total: int, p_soft: bool, p_len: int, d_val: int, deck_probs: tuple[tuple[int, float], ...]) -> float:
    if p_total >= 21 or p_len >= 5:
        return _stand_ev(p_total, p_len, d_val, deck_probs)
    ev = 0.0
    for val, prob in deck_probs:
        nt, ns = _add_card(p_total, p_soft, val)
        if nt > 21:
            ev += prob * (-1.0)
        elif p_len + 1 >= 5:
            ev += prob * 1.0
        else:
            ev += prob * _future_best_ev(nt, ns, p_len + 1, d_val)
    return ev


def _double_ev(p_total: int, p_soft: bool, p_len: int, d_val: int, deck_probs: tuple[tuple[int, float], ...]) -> float | None:
    if p_len != 2:
        return None
    ev = 0.0
    for val, prob in deck_probs:
        nt, _ = _add_card(p_total, p_soft, val)
        ev += prob * (2.0 * _stand_ev(nt, 3, d_val, deck_probs))
    return ev


def _evs_to_probs(evs: dict[str, float], best_action: str, temp: float = 0.22) -> dict[str, int]:
    """Chuyển đổi giá trị kỳ vọng (EV) của các nước đi sang tỷ lệ % khuyến nghị (tổng 100%)."""
    max_ev = max(evs.values())
    exps = {k: math.exp((v - max_ev) / temp) for k, v in evs.items()}
    total_exp = sum(exps.values())

    ints = {k: int(round(100.0 * exps[k] / total_exp)) for k in evs}
    diff = 100 - sum(ints.values())
    ints[best_action] += diff

    for k in list(ints.keys()):
        if k != best_action and ints[best_action] <= ints[k] and ints[k] > 0:
            ints[best_action] += 1
            ints[k] -= 1

    return {
        "HIT": ints.get("HIT", 0),
        "STAND": ints.get("STAND", 0),
        "DOUBLE": ints.get("DOUBLE", 0),
    }


def recommend_action(player_hand: dict, dealer_cards: list[str]) -> dict:
    cards = player_hand["cards"]
    total = player_hand["total"]
    is_soft = player_hand["is_soft"]
    d_val = dealer_upcard_value(dealer_cards)
    p_len = len(cards)

    if not cards or d_val == 0:
        return {
            "action": "WAIT",
            "reason": "Waiting for cards on table",
            "probs": {"HIT": 0, "STAND": 0, "DOUBLE": 0},
        }
    if player_hand["is_bust"]:
        return {
            "action": "BUST",
            "reason": "Bust! Vượt quá 21 điểm",
            "probs": {"HIT": 0, "STAND": 0, "DOUBLE": 0},
        }
    if player_hand["is_blackjack"] or player_hand["is_charlie"] or total == 21:
        return {
            "action": "STAND",
            "reason": "Đạt điểm tối ưu (21 / 5-Card Charlie)",
            "probs": {"HIT": 0, "STAND": 100, "DOUBLE": 0},
        }

    deck_probs = _build_1deck_probs(cards, dealer_cards)
    evs: dict[str, float] = {
        "HIT": _hit_ev(total, is_soft, p_len, d_val, deck_probs),
    }
    # Chỉ cho phép STAND khi đạt từ 16 điểm trở lên
    if total >= 16:
        evs["STAND"] = _stand_ev(total, p_len, d_val, deck_probs)
    d_ev = _double_ev(total, is_soft, p_len, d_val, deck_probs)
    if d_ev is not None:
        evs["DOUBLE"] = d_ev

    best_action = max(evs, key=evs.get)
    probs = _evs_to_probs(evs, best_action)

    return {
        "action": best_action,
        "reason": f"Player {total} ({'Soft' if is_soft else 'Hard'}) vs Dealer {d_val} [1-Deck]",
        "probs": probs,
    }
