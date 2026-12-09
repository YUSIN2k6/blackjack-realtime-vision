import ctypes
from datetime import datetime
import os
import sys
import threading
import time
import tkinter as tk

# Tự động bổ sung thư mục gốc dự án vào sys.path
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import cv2
from PIL import Image, ImageTk

try:
    from src.capture import capture_screen, load_image
    from src.detector import CardDetector
    from src.game_logic import evaluate_hand
    from src.strategy import recommend_action
    from src.overlay import draw_overlay, format_card_label
except ImportError:
    from capture import capture_screen, load_image
    from detector import CardDetector
    from game_logic import evaluate_hand
    from strategy import recommend_action
    from overlay import draw_overlay, format_card_label

OUTPUT_DIR = os.path.join(PROJECT_ROOT, "data", "real_captures")
TARGET_FPS = 30.0
FRAME_INTERVAL_SEC = 1.0 / TARGET_FPS
UI_INTERVAL_MS = max(10, int(1000.0 / TARGET_FPS))

# Thiết lập DPI awareness cho Windows để đảm bảo toạ độ màn hình đồng nhất 100%
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

# Windows User32 API phục vụ Kính Trong Suốt xuyên thấu (Click-Through)
user32 = ctypes.windll.user32
GWL_EXSTYLE = -20
WS_EX_LAYERED = 0x00080000
WS_EX_TRANSPARENT = 0x00000020
WDA_EXCLUDEFROMCAPTURE = 0x00000011
VK_SHIFT = 0x10
VK_F1 = 0x70
VK_F2 = 0x71
VK_F3 = 0x72
VK_ESC = 0x1B


def process_frame(detector: CardDetector, frame, hud_pos: tuple[int, int] = (16, 16)):
    det_result = detector.detect(frame)
    p_hand = evaluate_hand(det_result["player_cards"])
    advice = recommend_action(p_hand, det_result["dealer_cards"])
    vis = draw_overlay(frame, det_result, p_hand, advice, hud_pos=hud_pos)
    return det_result, p_hand, advice, vis


def _create_video_writer(frame_shape, fps: float = TARGET_FPS) -> tuple[cv2.VideoWriter, str]:
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = os.path.join(OUTPUT_DIR, f"vision_rec_{ts}.mp4")
    h, w = frame_shape[:2]
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(out_path, fourcc, max(1.0, fps), (w, h))
    return writer, out_path


class VisionDesktopApp:
    def __init__(self, root: tk.Tk, detector: CardDetector):
        self.root = root
        self.detector = detector
        self.root.title("Blackjack Real-time Vision - 30 FPS Smooth Engine")
        self.root.geometry("1340x820")
        self.root.configure(bg="#0b101d")

        self.recording = False
        self.writer = None
        self.rec_path = None
        self.rec_start_time = 0.0
        self.rec_frames_written = 0
        self._rec_lock = threading.Lock()

        
        
        # Chế độ Kính Trong Suốt & Bảng HUD nổi di chuyển + tùy chỉnh được
        self.overlay_mode = False
        self.overlay_win = None
        self.overlay_canvas = None
        self.hud_win = None
        self.hud_collapsed = False
        self.hud_show_settings = False
        self.hud_pos = [20, 60]
        self.hud_width = 490
        self.hud_height = 265
        self.hud_font_size = 13
        self._hud_drag_offset = (0, 0)
        self._hud_widgets = {}



        self.toolbar_win = None
        self._tb_btn_rec = None
        self._tb_btn_refresh = None
        self._tb_fps_label = None
        self._is_refreshing = False

        self._photo = None
        self._after_id = None
        self._stop_event = threading.Event()
        self._frame_lock = threading.Lock()
        self._latest_vis = None
        self._latest_det = None
        self._latest_phand = None
        self._latest_advice = None
        self._last_error = None

        # Debounce phím tắt toàn cục
        self._last_key_time = 0.0

        # FPS metrics
        self._frame_count = 0
        self._fps_start_time = time.time()
        self._current_fps = 30.0

        top_bar = tk.Frame(root, bg="#0d1424", padx=14, pady=10)
        top_bar.pack(fill=tk.X)

        self.btn_record = tk.Button(
            top_bar,
            text="QUAY",
            command=self.start_recording,
            bg="#00c853",
            fg="#0b101d",
            activebackground="#00e676",
            font=("Segoe UI", 11, "bold"),
            padx=18,
            pady=6,
            relief=tk.FLAT,
            cursor="hand2",
        )
        self.btn_record.pack(side=tk.LEFT, padx=(0, 8))

        self.btn_stop = tk.Button(
            top_bar,
            text="DỪNG",
            command=self.stop_recording,
            bg="#d50000",
            fg="#ffffff",
            activebackground="#ff1744",
            font=("Segoe UI", 11, "bold"),
            padx=18,
            pady=6,
            relief=tk.FLAT,
            state=tk.DISABLED,
            cursor="hand2",
        )
        self.btn_stop.pack(side=tk.LEFT, padx=(0, 8))

        # NÚT LÀM MỚI (Shift+F3)
        self.btn_refresh = tk.Button(
            top_bar,
            text="🔄 LÀM MỚI (Shift+F3)",
            command=self.refresh_vision,
            bg="#0284c7",
            fg="#ffffff",
            activebackground="#0369a1",
            font=("Segoe UI", 11, "bold"),
            padx=14,
            pady=6,
            relief=tk.FLAT,
            cursor="hand2",
        )
        self.btn_refresh.pack(side=tk.LEFT, padx=(0, 12))

        # NÚT BẬT KÍNH TRONG SUỐT (Shift+F1)
        self.btn_overlay = tk.Button(
            top_bar,
            text="BẬT KÍNH TRONG SUỐT (Shift+F1)",
            command=self.toggle_overlay,
            bg="#f5b927",
            fg="#0b101d",
            activebackground="#ffd700",
            font=("Segoe UI", 11, "bold"),
            padx=16,
            pady=6,
            relief=tk.FLAT,
            cursor="hand2",
        )
        self.btn_overlay.pack(side=tk.LEFT, padx=(0, 8))

        # NÚT CHUYỂN CHẾ ĐỘ AI (OpenCV+CNN <-> YOLOv8)
        self.btn_mode = tk.Button(
            top_bar,
            text="AI: OpenCV + CNN",
            command=self.toggle_detector_mode,
            bg="#7c3aed",
            fg="#ffffff",
            activebackground="#6d28d9",
            font=("Segoe UI", 11, "bold"),
            padx=14,
            pady=6,
            relief=tk.FLAT,
            cursor="hand2",
        )
        self.btn_mode.pack(side=tk.LEFT, padx=(0, 12))

        self.status_label = tk.Label(
            top_bar,
            text="Trạng thái: Sẵn sàng (Shift+F1 để bật Kính Trong Suốt)",
            bg="#0d1424",
            fg="#f5b927",
            font=("Segoe UI", 11, "bold"),
        )
        self.status_label.pack(side=tk.LEFT)

        self.fps_label = tk.Label(
            top_bar,
            text="FPS: 30.0",
            bg="#0d1424",
            fg="#00e5ff",
            font=("Segoe UI", 11, "bold"),
        )
        self.fps_label.pack(side=tk.RIGHT, padx=10)

        # Thanh tinh chỉnh cỡ chữ & hướng dẫn kéo thả trực tiếp trong app chính
        hud_bar = tk.Frame(root, bg="#10182b", padx=14, pady=6)
        hud_bar.pack(fill=tk.X)

        tk.Label(
            hud_bar,
            text="💡 Kéo thả trực tiếp khung DEALER/PLAYER trên màn hình bên dưới để chọn vị trí",
            bg="#10182b",
            fg="#f5b927",
            font=("Segoe UI", 10, "bold"),
        ).pack(side=tk.LEFT, padx=(0, 16))

        self._add_app_slider(hud_bar, "Cỡ chữ:", 10, 28, self.hud_font_size, self._on_hud_font_change)

        self._preview_scale = 1.0
        self._preview_drag_start = None
        self.canvas_label = tk.Label(root, bg="#080d18", cursor="fleur")
        self.canvas_label.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        self.canvas_label.bind("<ButtonPress-1>", self._on_preview_drag_start)
        self.canvas_label.bind("<B1-Motion>", self._on_preview_drag_motion)

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        # Worker luồng chụp và xử lý đạt chuẩn 30 FPS
        self._worker = threading.Thread(target=self._capture_worker, daemon=True)
        self._worker.start()

        self._after_id = self.root.after(UI_INTERVAL_MS, self._render_ui)

    def _capture_worker(self):
        while not self._stop_event.is_set():
            loop_start = time.time()
            try:
                frame = capture_screen()
                det_result, p_hand, advice, vis = process_frame(self.detector, frame, hud_pos=tuple(self.hud_pos))

                # Ghi video thời gian thực chuẩn 1:1 đồng bộ theo đồng hồ máy tính
                if self.recording:
                    with self._rec_lock:
                        if self.writer is None:
                            self.writer, self.rec_path = _create_video_writer(vis.shape, fps=TARGET_FPS)
                            self.rec_start_time = time.time()
                            self.rec_frames_written = 0

                        if self.writer is not None:
                            now = time.time()
                            expected_frames = int((now - self.rec_start_time) * TARGET_FPS)
                            to_write = expected_frames - self.rec_frames_written
                            if 0 < to_write <= 15:
                                rec_frame = vis.copy()
                                cv2.circle(rec_frame, (35, 35), 10, (0, 0, 255), -1)
                                cv2.putText(
                                    rec_frame,
                                    f"REC {TARGET_FPS:.0f}FPS",
                                    (54, 42),
                                    cv2.FONT_HERSHEY_SIMPLEX,
                                    0.7,
                                    (0, 0, 255),
                                    2,
                                )
                                for _ in range(to_write):
                                    self.writer.write(rec_frame)
                                    self.rec_frames_written += 1

                with self._frame_lock:
                    self._latest_vis = vis
                    self._latest_det = det_result
                    self._latest_phand = p_hand
                    self._latest_advice = advice
                    self._last_error = None
            except Exception as exc:
                with self._frame_lock:
                    self._last_error = str(exc)

            # Điều tiết chu kỳ vòng lặp đạt chuẩn 30 FPS mượt mà
            elapsed = time.time() - loop_start
            sleep_needed = FRAME_INTERVAL_SEC - elapsed
            if sleep_needed > 0.001:
                time.sleep(sleep_needed)
            else:
                time.sleep(0.001)

    def toggle_detector_mode(self):
        """Chuyển đổi qua lại giữa chế độ OpenCV + CNN và YOLOv8."""
        new_mode = "yolo" if self.detector.mode == "cnn" else "cnn"
        try:
            active_mode = self.detector.set_mode(new_mode)
            if active_mode == "yolo":
                self.btn_mode.config(text="AI: YOLOv8 (Tổng quát)", bg="#ec4899", activebackground="#db2777")
                self.status_label.config(text="Trạng thái: Đã chuyển sang AI YOLOv8", fg="#f472b6")
            else:
                self.btn_mode.config(text="AI: OpenCV + CNN", bg="#7c3aed", activebackground="#6d28d9")
                self.status_label.config(text="Trạng thái: Đã chuyển sang AI OpenCV + CNN", fg="#a78bfa")
        except Exception as exc:
            self.status_label.config(text=f"Lỗi bật YOLOv8: {exc}", fg="#ff4d4d")

    def toggle_overlay(self):
        """Chuyển đổi qua lại giữa Chế độ Cửa Sổ và Kính Trong Suốt (F1)."""
        if not self.overlay_mode:
            self.enter_overlay_mode()
        else:
            self.exit_overlay_mode()




    def _create_floating_hud(self):
        """Tạo bảng HUD nổi trong suốt hoàn toàn phần nền (chỉ hiện chữ & viền)."""
        if self.hud_win is not None:
            try:
                self.hud_win.destroy()
            except Exception:
                pass

        self.hud_win = tk.Toplevel(self.root)
        self.hud_win.overrideredirect(True)
        self.hud_win.attributes("-topmost", True)
        
        # Dùng màu khóa #010203 để làm nền trong suốt 100% và bỏ hoàn toàn viền khung bao
        self.hud_win.attributes("-transparentcolor", "#010203")
        self.hud_win.configure(bg="#010203", highlightthickness=0)

        self._build_hud_content()

    def _build_hud_content(self):
        """Vẽ nội dung bảng HUD với nền chữ trong suốt 100%."""
        for child in self.hud_win.winfo_children():
            child.destroy()
        self._hud_widgets.clear()

        trans_bg = "#010203"  # Màu khóa trong suốt hoàn toàn của Windows
        x, y = self.hud_pos

        if self.hud_collapsed:
            # TRẠNG THÁI THU GỌN: Thanh dọc nhỏ gọn (36x130)
            w, h = 36, 130
            self.hud_win.geometry(f"{w}x{h}+{x}+{y}")

            container = tk.Frame(self.hud_win, bg="#0d1424", cursor="fleur")
            container.pack(fill=tk.BOTH, expand=True)

            btn_expand = tk.Button(
                container,
                text="▶\nH\nU\nD",
                command=self._toggle_hud_collapse,
                bg="#0d1424",
                fg="#00e5ff",
                activebackground="#16223b",
                activeforeground="#ffffff",
                font=("Segoe UI", 9, "bold"),
                relief=tk.FLAT,
                bd=0,
                cursor="hand2",
            )
            btn_expand.pack(fill=tk.BOTH, expand=True, pady=4)
            self._bind_hud_drag(container)
        else:
            # TRẠNG THÁI MỞ RỘNG
            settings_extra_h = 128 if self.hud_show_settings else 0
            w = self.hud_width
            h = self.hud_height + settings_extra_h
            self.hud_win.geometry(f"{w}x{h}+{x}+{y}")

            # Thanh điều khiển mảnh phía trên (giữ nền tối để nắm chuột kéo thả & bấm nút)
            header = tk.Frame(self.hud_win, bg="#0b1220", height=28, cursor="fleur")
            header.pack(fill=tk.X)
            header.pack_propagate(False)

            lbl_drag = tk.Label(
                header,
                text="  ✥ AI HUD (Kéo)",
                bg="#0b1220",
                fg="#00e5ff",
                font=("Segoe UI", 9, "bold"),
                cursor="fleur",
            )
            lbl_drag.pack(side=tk.LEFT)

            btn_collapse = tk.Button(
                header,
                text="◀ Thu gọn",
                command=self._toggle_hud_collapse,
                bg="#16223b",
                fg="#00e5ff",
                activebackground="#2a3f6b",
                activeforeground="#ffffff",
                font=("Segoe UI", 8, "bold"),
                padx=8,
                relief=tk.FLAT,
                bd=0,
                cursor="hand2",
            )
            btn_collapse.pack(side=tk.RIGHT, padx=(3, 5), pady=3)

            btn_settings = tk.Button(
                header,
                text="⚙ Tùy chỉnh",
                command=self._toggle_hud_settings,
                bg="#f5b927" if self.hud_show_settings else "#16223b",
                fg="#0b101d" if self.hud_show_settings else "#f5b927",
                activebackground="#ffd700",
                activeforeground="#0b101d",
                font=("Segoe UI", 8, "bold"),
                padx=8,
                relief=tk.FLAT,
                bd=0,
                cursor="hand2",
            )
            btn_settings.pack(side=tk.RIGHT, padx=3, pady=3)

            # Khu vực Tùy chỉnh (chỉ hiện khi bấm ⚙ Tùy chỉnh)
            if self.hud_show_settings:
                settings_box = tk.Frame(self.hud_win, bg="#10182b", padx=12, pady=6)
                settings_box.pack(fill=tk.X)

                self._add_hud_slider(settings_box, "Rộng khung:", 340, 800, self.hud_width, self._on_hud_width_change)
                self._add_hud_slider(settings_box, "Cao khung:", 160, 480, self.hud_height, self._on_hud_height_change)
                self._add_hud_slider(settings_box, "Cỡ chữ:", 9, 24, self.hud_font_size, self._on_hud_font_change)

            # Thân bảng HUD: NỀN TRONG SUỐT HOÀN TOÀN (#010203)
            f_size = self.hud_font_size
            hud_font = ("Segoe UI", f_size, "bold")

            body = tk.Frame(self.hud_win, bg=trans_bg, padx=12, pady=8, cursor="fleur")
            body.pack(fill=tk.BOTH, expand=True)

            lbl_dealer = tk.Label(
                body, text="DEALER: None", bg=trans_bg, fg="#ffffff",
                font=hud_font, anchor="w", cursor="fleur"
            )
            lbl_dealer.pack(fill=tk.X, pady=(0, 4))

            lbl_player = tk.Label(
                body, text="PLAYER (0): None", bg=trans_bg, fg="#ffffff",
                font=hud_font, anchor="w", cursor="fleur"
            )
            lbl_player.pack(fill=tk.X, pady=(0, 8))

            # Khu vực ADVICE 3 dòng %
            adv_frame = tk.Frame(body, bg=trans_bg, cursor="fleur")
            adv_frame.pack(fill=tk.BOTH, expand=True)

            lbl_adv_title = tk.Label(
                adv_frame, text="ADVICE:", bg=trans_bg, fg="#f5b927",
                font=hud_font, anchor="nw", width=8, cursor="fleur"
            )
            lbl_adv_title.pack(side=tk.LEFT, anchor="n")

            probs_col = tk.Frame(adv_frame, bg=trans_bg, cursor="fleur")
            probs_col.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

            prob_labels = []
            for default_txt in ("HIT (0%)", "STAND (0%)", "DOUBLE (0%)"):
                lbl = tk.Label(
                    probs_col, text=default_txt, bg=trans_bg, fg="#e2e8f0",
                    font=hud_font, anchor="w", cursor="fleur"
                )
                lbl.pack(fill=tk.X, pady=1)
                prob_labels.append(lbl)

            self._hud_widgets = {
                "dealer": lbl_dealer,
                "player": lbl_player,
                "adv_title": lbl_adv_title,
                "probs": prob_labels,
            }

            for widget in (header, lbl_drag, body, lbl_dealer, lbl_player, adv_frame, lbl_adv_title, probs_col, *prob_labels):
                self._bind_hud_drag(widget)

    def _add_hud_slider(self, parent, label_text, min_val, max_val, current_val, callback):
        row = tk.Frame(parent, bg="#10182b")
        row.pack(fill=tk.X, pady=2)

        lbl = tk.Label(
            row, text=label_text, bg="#10182b", fg="#cbd5e1",
            font=("Segoe UI", 9, "bold"), width=11, anchor="w"
        )
        lbl.pack(side=tk.LEFT)

        val_lbl = tk.Label(
            row, text=str(current_val), bg="#10182b", fg="#00e5ff",
            font=("Segoe UI", 9, "bold"), width=4, anchor="e"
        )
        val_lbl.pack(side=tk.RIGHT)

        def _on_slide(val_str):
            v = int(float(val_str))
            val_lbl.config(text=str(v))
            callback(v)

        scale = tk.Scale(
            row,
            from_=min_val,
            to=max_val,
            orient=tk.HORIZONTAL,
            showvalue=False,
            bg="#10182b",
            fg="#f5b927",
            troughcolor="#1e2d4d",
            activebackground="#f5b927",
            highlightthickness=0,
            bd=0,
            sliderlength=14,
            command=_on_slide,
        )
        scale.set(current_val)
        scale.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=6)

    def _add_app_slider(self, parent, label_text, min_val, max_val, current_val, callback):
        tk.Label(
            parent, text=label_text, bg="#10182b", fg="#cbd5e1",
            font=("Segoe UI", 9, "bold"),
        ).pack(side=tk.LEFT, padx=(6, 2))
        val_lbl = tk.Label(
            parent, text=str(current_val), bg="#10182b", fg="#00e5ff",
            font=("Segoe UI", 9, "bold"), width=4, anchor="e",
        )
        scale = tk.Scale(
            parent, from_=min_val, to=max_val, orient=tk.HORIZONTAL,
            bg="#10182b", fg="#ffffff", troughcolor="#1e293b",
            highlightthickness=0, showvalue=False, length=120, sliderlength=14,
            command=lambda v, vl=val_lbl, cb=callback: (vl.config(text=str(int(float(v)))), cb(int(float(v)))),
        )
        scale.set(current_val)
        scale.pack(side=tk.LEFT, padx=(0, 2))
        val_lbl.pack(side=tk.LEFT, padx=(0, 10))

    def _on_preview_drag_start(self, event):
        self._preview_drag_start = (event.x, event.y, self.hud_pos[0], self.hud_pos[1])

    def _on_preview_drag_motion(self, event):
        if self._preview_drag_start is None:
            return
        sx, sy, orig_x, orig_y = self._preview_drag_start
        scale = self._preview_scale if self._preview_scale > 0 else 1.0
        dx = int((event.x - sx) / scale)
        dy = int((event.y - sy) / scale)
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.hud_pos[0] = max(0, min(sw - 300, orig_x + dx))
        self.hud_pos[1] = max(0, min(sh - 180, orig_y + dy))

    def _on_hud_width_change(self, new_w: int):
        self.hud_width = new_w
        if self.hud_win is not None and not self.hud_collapsed:
            extra_h = 128 if self.hud_show_settings else 0
            x, y = self.hud_pos
            self.hud_win.geometry(f"{self.hud_width}x{self.hud_height + extra_h}+{x}+{y}")

    def _on_hud_height_change(self, new_h: int):
        self.hud_height = new_h
        if self.hud_win is not None and not self.hud_collapsed:
            extra_h = 128 if self.hud_show_settings else 0
            x, y = self.hud_pos
            self.hud_win.geometry(f"{self.hud_width}x{self.hud_height + extra_h}+{x}+{y}")

    def _on_hud_font_change(self, new_size: int):
        self.hud_font_size = new_size
        if self.hud_win is not None and not self.hud_collapsed and self._hud_widgets:
            new_font = ("Segoe UI", new_size, "bold")
            self._hud_widgets["dealer"].config(font=new_font)
            self._hud_widgets["player"].config(font=new_font)
            self._hud_widgets["adv_title"].config(font=new_font)
            for lbl in self._hud_widgets["probs"]:
                lbl.config(font=new_font)

    def _toggle_hud_settings(self):
        self.hud_show_settings = not self.hud_show_settings
        if self.hud_win is not None:
            self._build_hud_content()

    def _bind_hud_drag(self, widget):
        widget.bind("<ButtonPress-1>", self._on_hud_drag_start)
        widget.bind("<B1-Motion>", self._on_hud_drag_motion)

    def _on_hud_drag_start(self, event):
        self._hud_drag_offset = (
            event.x_root - self.hud_win.winfo_x(),
            event.y_root - self.hud_win.winfo_y(),
        )

    def _on_hud_drag_motion(self, event):
        if self.hud_win is None:
            return
        new_x = event.x_root - self._hud_drag_offset[0]
        new_y = event.y_root - self._hud_drag_offset[1]
        self.hud_pos = [new_x, new_y]
        self.hud_win.geometry(f"+{new_x}+{new_y}")

    def _toggle_hud_collapse(self):
        self.hud_collapsed = not self.hud_collapsed
        if self.hud_win is not None:
            self._build_hud_content()

    def enter_overlay_mode(self):
        """Bật lớp kính trong suốt đè lên toàn màn hình, click xuyên thấu xuống Chrome."""
        self.overlay_mode = True
        self.root.withdraw()  # Ẩn cửa sổ cồng kềnh

        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()

        # 1. Cửa sổ Kính Trong Suốt toàn màn hình
        self.overlay_win = tk.Toplevel(self.root)
        self.overlay_win.overrideredirect(True)
        self.overlay_win.geometry(f"{sw}x{sh}+0+0")
        self.overlay_win.attributes("-topmost", True)
        self.overlay_win.attributes("-transparentcolor", "#010203")
        self.overlay_win.configure(bg="#010203")

        self.overlay_canvas = tk.Canvas(self.overlay_win, bg="#010203", highlightthickness=0)
        self.overlay_canvas.pack(fill=tk.BOTH, expand=True)

        self.overlay_win.update()
        # Áp dụng Windows WS_EX_TRANSPARENT để click chuột xuyên thấu xuống trình duyệt
        # Lưu ý quan trọng: Chỉ can thiệp vào hwnd_parent (top-level wrapper của Windows).
        # Tuyệt đối không can thiệp hwnd_child vì Windows sẽ làm mất ColorKey và biến màn hình thành màu đen!
        hwnd_parent = user32.GetParent(self.overlay_win.winfo_id()) or self.overlay_win.winfo_id()
        cur_style = user32.GetWindowLongW(hwnd_parent, GWL_EXSTYLE)
        user32.SetWindowLongW(hwnd_parent, GWL_EXSTYLE, cur_style | WS_EX_TRANSPARENT)
        # Ẩn lớp kính khỏi bộ chụp màn hình (mss) để YOLO/CNN không tự nhìn thấy viền xanh của chính mình
        try:
            user32.SetWindowDisplayAffinity(hwnd_parent, WDA_EXCLUDEFROMCAPTURE)
        except Exception:
            pass

    def exit_overlay_mode(self):
        """Tắt kính trong suốt và đưa lại giao diện cửa sổ bình thường."""
        self.overlay_mode = False
        if self.overlay_win:
            try:
                self.overlay_win.destroy()
            except Exception:
                pass
            self.overlay_win = None
            self.overlay_canvas = None

        if self.toolbar_win:
            try:
                self.toolbar_win.destroy()
            except Exception:
                pass
            self.toolbar_win = None
            self._tb_btn_rec = None
            self._tb_btn_refresh = None
            self._tb_fps_label = None

        if self.hud_win:
          try:
              self.hud_win.destroy()
          except Exception:
              pass
          self.hud_win = None
          self._hud_widgets.clear()

        self.root.deiconify()  # Hiện lại cửa sổ chính

    def refresh_vision(self):
        """Làm mới bộ nhớ AI: chớp đen màn hình trong chốc lát rồi hiện lại trong suốt và quét lại từ đầu."""
        self._is_refreshing = True
        self.detector.tracked_cards = []
        with self._frame_lock:
            self._latest_det = None
            self._latest_phand = None
            self._latest_advice = None

        if self.overlay_mode and self.overlay_canvas is not None:
            self.overlay_canvas.delete("all")
            sw = self.root.winfo_screenwidth()
            sh = self.root.winfo_screenheight()
            self.overlay_canvas.create_rectangle(0, 0, sw, sh, fill="#050811")
            self.overlay_canvas.create_text(
                sw // 2,
                sh // 2,
                text="🔄 ĐÃ LÀM MỚI BỘ NHỚ NHẬN DIỆN",
                fill="#00e5ff",
                font=("Segoe UI", 22, "bold"),
            )
        else:
            self.status_label.config(text="Trạng thái: Đã làm mới bộ nhớ nhận diện!", fg="#00e5ff")

        # Sau 220ms kết thúc hiệu ứng chớp đen và trở lại kính trong suốt
        self.root.after(220, self._finish_refresh)

    def _finish_refresh(self):
        self._is_refreshing = False
        if self.overlay_mode and self.overlay_canvas is not None:
            self.overlay_canvas.delete("all")

    def toggle_recording(self):
        if not self.recording:
            self.start_recording()
        else:
            self.stop_recording()

    def start_recording(self):
        if not self.recording:
            self.recording = True
            self.rec_start_time = time.time()
            self.rec_frames_written = 0
            self.btn_record.config(state=tk.DISABLED)
            self.btn_stop.config(state=tk.NORMAL)
            self.status_label.config(text=f"Trạng thái: ĐANG QUAY ({int(TARGET_FPS)} FPS chuẩn thời gian thực)...", fg="#ff4d4d")
            if self._tb_btn_rec:
                self._tb_btn_rec.config(text="⏹ DỪNG (Shift+F2)", bg="#d50000")

    def stop_recording(self):
        if self.recording:
            self.recording = False
            with self._rec_lock:
                if self.writer is not None:
                    self.writer.release()
                    self.writer = None
            saved_msg = f"Đã lưu: {os.path.basename(self.rec_path)}" if self.rec_path else "Đã dừng quay"
            self.status_label.config(text=f"Trạng thái: {saved_msg}", fg="#00e676")
            self.btn_record.config(state=tk.NORMAL)
            self.btn_stop.config(state=tk.DISABLED)
            if self._tb_btn_rec:
                self._tb_btn_rec.config(text="🔴 QUAY (Shift+F2)", bg="#00c853")

    def _render_ui(self):
        # 1. Kiểm tra phím tắt toàn cục (Shift+F1, Shift+F2, Shift+F3, ESC)
        now = time.time()
        if now - self._last_key_time > 0.4:
            shift_pressed = bool(user32.GetAsyncKeyState(VK_SHIFT) & 0x8000)

            # Phím Shift + F1: Bật/Tắt kính trong suốt
            if shift_pressed and (user32.GetAsyncKeyState(VK_F1) & 0x8000):
                self._last_key_time = now
                self.toggle_overlay()
            # Phím Shift + F2: Bật/Tắt quay
            elif shift_pressed and (user32.GetAsyncKeyState(VK_F2) & 0x8000):
                self._last_key_time = now
                self.toggle_recording()
            # Phím Shift + F3: Làm mới bộ nhớ nhận diện (chớp đen màn hình rồi hiện lại)
            elif shift_pressed and (user32.GetAsyncKeyState(VK_F3) & 0x8000):
                self._last_key_time = now
                self.refresh_vision()
            # Phím ESC: Thoát kính trong suốt nếu đang bật
            elif self.overlay_mode and (user32.GetAsyncKeyState(VK_ESC) & 0x8000):
                self._last_key_time = now
                self.exit_overlay_mode()

        # Nếu đang trong hiệu ứng chớp đen làm mới màn hình thì tạm dừng vẽ đè lên
        if self._is_refreshing:
            if self.root.winfo_exists():
                self._after_id = self.root.after(UI_INTERVAL_MS, self._render_ui)
            return

        with self._frame_lock:
            vis = None if self._latest_vis is None else self._latest_vis.copy()
            det_result = self._latest_det
            p_hand = self._latest_phand
            advice = self._latest_advice
            err = self._last_error

        # Cập nhật FPS thực tế mỗi 1 giây
        self._frame_count += 1
        fps_dur = now - self._fps_start_time
        if fps_dur >= 1.0:
            self._current_fps = self._frame_count / fps_dur
            fps_str = f"FPS: {self._current_fps:.1f}"
            self.fps_label.config(text=fps_str)
            if self._tb_fps_label:
                self._tb_fps_label.config(text=fps_str)
            self._frame_count = 0
            self._fps_start_time = now

        # 2. VẼ LÊN MÀN HÌNH THEO CHẾ ĐỘ HIỆN TẠI
        if self.overlay_mode and self.overlay_canvas is not None:
            # ========================================================
            # CHẾ ĐỘ KÍNH TRONG SUỐT (Vẽ khung đè trực tiếp lên bàn chơi)
            # ========================================================
            self.overlay_canvas.delete("all")

            dealer_str = "None"
            player_str = "None"

            if det_result:
                # Vẽ khung Bounding Box bám theo từng lá bài trên màn hình
                for det in det_result.get("detections", []):
                    x, y, w, h = det["box"]
                    is_hidden = det.get("is_hidden", False) or det["rank"] == "?"

                    color = "#d97706" if is_hidden else "#00e676"
                    label = "[?]" if is_hidden else format_card_label(det["rank"], det["suit"])

                    # Khung viền lá bài nổi trên bàn chơi (nới rộng lề ở chế độ YOLO để khung xanh không che mất góc bài)
                    pad = 10 if self.detector.mode == "yolo" else 4
                    self.overlay_canvas.create_rectangle(x - pad, y - pad, x + w + pad, y + h + pad, outline=color, width=3)
                    # Nhãn bài nổi phía trên lá bài
                    self.overlay_canvas.create_rectangle(x - pad, y - pad - 28, x - pad + 65, y - pad, fill="#0d1424", outline=color, width=1)
                    self.overlay_canvas.create_text(
                        x - pad + 8,
                        y - pad - 14,
                        anchor="w",
                        text=label,
                        fill=color,
                        font=("Segoe UI", 11, "bold"),
                    )

                dealer_str = ", ".join(
                    format_card_label(c.split("_of_")[0], c.split("_of_")[1]) if "_of_" in c else "[?]"
                    for c in det_result.get("dealer_cards", [])
                ) or "None"
                player_str = ", ".join(
                    format_card_label(c.split("_of_")[0], c.split("_of_")[1]) if "_of_" in c else "[?]"
                    for c in det_result.get("player_cards", [])
                ) or "None"

            p_total = p_hand.get("total", 0) if p_hand else 0
            probs = advice.get("probs", {"HIT": 0, "STAND": 0, "DOUBLE": 0}) if advice else {"HIT": 0, "STAND": 0, "DOUBLE": 0}
            best_action = advice.get("action", "WAIT") if advice else "WAIT"

            # Vẽ trực tiếp thông tin Dealer, Player, HIT/STAND/DOUBLE (%) lên kính trong suốt (không nút, không thanh kéo)
            import tkinter.font as tkfont
            hx, hy = self.hud_pos
            f_sz = self.hud_font_size
            hud_font = ("Segoe UI", f_sz, "bold")
            font_obj = tkfont.Font(family="Segoe UI", size=f_sz, weight="bold")
            line_h = int(font_obj.metrics("linespace") * 1.15)
            adv_x = hx + font_obj.measure("ADVICE:  ")

            self.overlay_canvas.create_text(
                hx, hy, anchor="nw", text=f"DEALER: {dealer_str}",
                fill="#ffffff", font=hud_font,
            )
            self.overlay_canvas.create_text(
                hx, hy + line_h, anchor="nw", text=f"PLAYER ({p_total}): {player_str}",
                fill="#ffffff", font=hud_font,
            )
            self.overlay_canvas.create_text(
                hx, hy + line_h * 2, anchor="nw", text="ADVICE:",
                fill="#f5b927", font=hud_font,
            )

            sorted_actions = sorted(
                [("HIT", probs.get("HIT", 0)), ("STAND", probs.get("STAND", 0)), ("DOUBLE", probs.get("DOUBLE", 0))],
                key=lambda item: item[1],
                reverse=True,
            )
            for idx, (act_name, pct_val) in enumerate(sorted_actions):
                is_top = (act_name == best_action) and (pct_val > 0)
                col = "#00e676" if is_top else "#bec8d7"
                self.overlay_canvas.create_text(
                    adv_x, hy + line_h * (2 + idx), anchor="nw",
                    text=f"{act_name} ({pct_val}%)", fill=col, font=hud_font,
                )

        elif not self.overlay_mode:
            # ========================================================
            # CHẾ ĐỘ CỬA SỔ XEM TRƯỚC BÌNH THƯỜNG
            # ========================================================
            if err:
                self.status_label.config(text=f"Lỗi khung hình: {err}", fg="#ff4d4d")
            elif vis is not None:
                if self.recording:
                    cv2.circle(vis, (35, 35), 10, (0, 0, 255), -1)
                    cv2.putText(
                        vis,
                        f"REC {TARGET_FPS:.0f}FPS",
                        (54, 42),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (0, 0, 255),
                        2,
                    )
                elif "ĐANG QUAY" not in self.status_label.cget("text") and "Đã lưu:" not in self.status_label.cget("text"):
                    self.status_label.config(text="Trạng thái: Sẵn sàng (Shift+F1 để bật Kính Trong Suốt)", fg="#f5b927")

                cw = max(640, self.canvas_label.winfo_width())
                ch = max(360, self.canvas_label.winfo_height())
                fh, fw = vis.shape[:2]
                scale = min(cw / fw, ch / fh)
                self._preview_scale = scale
                nw, nh = max(1, int(fw * scale)), max(1, int(fh * scale))
                resized = cv2.resize(vis, (nw, nh), interpolation=cv2.INTER_AREA)

                rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
                img_pil = Image.fromarray(rgb)
                self._photo = ImageTk.PhotoImage(image=img_pil)
                self.canvas_label.config(image=self._photo)

        if self.root.winfo_exists():
            self._after_id = self.root.after(UI_INTERVAL_MS, self._render_ui)

    def on_close(self):
        self._stop_event.set()
        if self._after_id is not None:
            try:
                self.root.after_cancel(self._after_id)
            except Exception:
                pass
        with self._rec_lock:
            if self.writer is not None:
                self.writer.release()
                self.writer = None
        self.exit_overlay_mode()
        self.root.destroy()


def run_on_image(image_path: str) -> None:
    detector = CardDetector()
    frame = load_image(image_path)
    _, _, _, vis = process_frame(detector, frame)
    cv2.imshow("Blackjack Real-time Vision - 30 FPS", vis)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


def run_realtime() -> None:
    detector = CardDetector()
    root = tk.Tk()
    app = VisionDesktopApp(root, detector)
    try:
        root.mainloop()
    except KeyboardInterrupt:
        app.on_close()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        run_on_image(sys.argv[1])
    else:
        run_realtime()
