import cv2
import mss
import numpy as np

# Singleton instance giúp tái sử dụng kết nối màn hình, giảm thời gian chụp từ ~250ms xuống ~30ms
_SCT = None


def get_sct() -> mss.mss:
    global _SCT
    if _SCT is None:
        _SCT = mss.mss()
    return _SCT


def capture_screen(region: dict | None = None) -> np.ndarray:
    """Chụp màn hình hiện tại với tốc độ cao phục vụ 30 FPS (trả về ảnh BGR cho OpenCV)."""
    sct = get_sct()
    monitor = region if region else sct.monitors[1]
    raw = sct.grab(monitor)
    # Tối ưu hóa chuyển đổi bộ nhớ trực tiếp không cấp phát thừa
    arr = np.frombuffer(raw.raw, dtype=np.uint8).reshape((raw.height, raw.width, 4))
    return cv2.cvtColor(arr, cv2.COLOR_BGRA2BGR)


def load_image(path: str) -> np.ndarray:
    img = cv2.imread(path)
    if img is None:
        raise FileNotFoundError(f"Không đọc được ảnh: {path}")
    return img
