import os

folder = r"data/cards_vn_traditional"
rank_map = {
    "ace": "A",
    "jack": "J",
    "queen": "Q",
    "king": "K",
}

count = 0
for fname in os.listdir(folder):
    if not fname.lower().endswith(".png"):
        continue
    stem = fname[:-4]
    if " of " not in stem.lower():
        continue
    parts = stem.lower().split(" of ", 1)
    raw_rank = parts[0].strip()
    suit = parts[1].strip()
    rank = rank_map.get(raw_rank, raw_rank.upper())
    new_name = f"{rank}_of_{suit}.png"

    old_path = os.path.join(folder, fname)
    new_path = os.path.join(folder, new_name)
    if old_path != new_path:
        os.rename(old_path, new_path)
        count += 1

print(f"Đã đổi tên {count} file.")