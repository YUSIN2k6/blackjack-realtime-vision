RANK_VALUES = {
    "2": 2, "3": 3, "4": 4, "5": 5, "6": 6,
    "7": 7, "8": 8, "9": 9, "10": 10,
    "J": 10, "Q": 10, "K": 10, "A": 11,
}


def parse_rank(card_name: str) -> str:
    return card_name.split("_of_", 1)[0] if "_of_" in card_name else card_name


def evaluate_hand(cards: list[str]) -> dict:
    total = 0
    aces = 0
    for c in cards:
        r = parse_rank(c)
        total += RANK_VALUES.get(r, 0)
        if r == "A":
            aces += 1

    while total > 21 and aces > 0:
        total -= 10
        aces -= 1

    return {
        "cards": cards,
        "total": total,
        "is_soft": aces > 0 and total <= 21,
        "is_bust": total > 21,
        "is_blackjack": len(cards) == 2 and total == 21,
        "is_charlie": len(cards) >= 5 and total <= 21,
    }