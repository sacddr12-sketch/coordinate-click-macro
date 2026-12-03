import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import time

import pyautogui
from pynput import mouse, keyboard

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0

class ClickMacroApp:
    def __init__(self, root):
        self.root = root
        self.root.title("좌표 클릭 매크로")
        self.root.geometry("590x540")
        self.root.minsize(530, 470)
        self.points = []
        self.popup_image_path = None
        self.stop_event = threading.Event()
        self.run_event = threading.Event()
        self.run_event.set()
        self.running = False
        self.paused = False
        self.capturing = False
        self._build_ui()
        self.hotkey_listener = keyboard.Listener(on_press=self._on_key)
        self.hotkey_listener.daemon = True
        self.hotkey_listener.start()
        self.root.protocol("WM_DELETE_WINDOW", self._close)

    def _build_ui(self):
        outer = ttk.Frame(self.root, padding=14)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="좌표 클릭 매크로", font=("맑은 고딕", 17, "bold")).pack(anchor="w")
        ttk.Label(outer, text="화면에서 클릭할 위치를 차례대로 저장하고 반복 실행합니다.").pack(anchor="w", pady=(2, 12))

        lf = ttk.LabelFrame(outer, text="클릭 순서", padding=8)
        lf.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(lf, columns=("order", "x", "y"), show="headings", height=9)
        for col, title, width in (("order", "순서", 70), ("x", "X 좌표", 160), ("y", "Y 좌표", 160)):
            self.tree.heading(col, text=title)
            self.tree.column(col, width=width, anchor="center")
        self.tree.pack(side="left", fill="both", expand=True)
        sb = ttk.Scrollbar(lf, orient="vertical", command=self.tree.yview)
        sb.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=sb.set)

        controls = ttk.Frame(outer)
        controls.pack(fill="x", pady=8)
        ttk.Button(controls, text="+ 화면에서 좌표 추가", command=self.capture_point).pack(side="left")
        ttk.Button(controls, text="선택 삭제", command=self.delete_point).pack(side="left", padx=5)
        ttk.Button(controls, text="위로 ↑", command=lambda: self.move_point(-1)).pack(side="left", padx=5)
        ttk.Button(controls, text="아래로 ↓", command=lambda: self.move_point(1)).pack(side="left")

        popup = ttk.Frame(outer)
        popup.pack(fill="x", pady=(0, 8))
        ttk.Button(popup, text="팝업 이미지 등록", command=self.choose_popup_image).pack(side="left")
        self.popup_label_var = tk.StringVar(value="팝업 감지: 사용 안 함")
        ttk.Label(popup, textvariable=self.popup_label_var).pack(side="left", padx=8)

        settings = ttk.LabelFrame(outer, text="실행 설정", padding=10)
        settings.pack(fill="x", pady=(2, 8))
        row = ttk.Frame(settings)
        row.pack(fill="x")
        ttk.Label(row, text="반복 횟수 (0 = 무한)").pack(side="left")
        self.repeat_var = tk.StringVar(value="10")
        ttk.Entry(row, textvariable=self.repeat_var, width=9).pack(side="left", padx=(8, 20))
        ttk.Label(row, text="좌표 사이 간격 (초)").pack(side="left")
        self.delay_var = tk.StringVar(value="0.5")
        ttk.Entry(row, textvariable=self.delay_var, width=9).pack(side="left", padx=8)

        actions = ttk.Frame(outer)
        actions.pack(fill="x", pady=8)
        self.start_btn = ttk.Button(actions, text="▶ 시작", command=self.start_macro)
        self.start_btn.pack(side="left", fill="x", expand=True)
        self.pause_btn = ttk.Button(actions, text="Ⅱ 일시정지", command=self.toggle_pause, state="disabled")
        self.pause_btn.pack(side="left", fill="x", expand=True, padx=6)
        self.stop_btn = ttk.Button(actions, text="■ 정지", command=self.stop_macro, state="disabled")
        self.stop_btn.pack(side="left", fill="x", expand=True)

        self.status_var = tk.StringVar(value="대기 중 | F12: 긴급 정지")
        ttk.Label(outer, textvariable=self.status_var, wraplength=540).pack(anchor="w", pady=(8, 0))
        ttk.Label(outer, text="※ 좌표 저장 시 해당 위치에 실제 클릭이 한 번 발생합니다.").pack(anchor="w", pady=(5, 0))

    def refresh_tree(self):
        self.tree.delete(*self.tree.get_children())
        for i, (x, y) in enumerate(self.points, 1):
            self.tree.insert("", "end", values=(i, x, y))

    def capture_point(self):
        if self.running or self.capturing:
            return
        self.capturing = True
        self.status_var.set("원하는 화면 위치를 클릭하세요. ESC로 취소할 수 있습니다.")
        self.root.withdraw()

        def listen():
            result = {"point": None}
            finished = threading.Event()
            def on_click(x, y, button, pressed):
                if pressed:
                    result["point"] = (int(x), int(y))
                    finished.set()
                    return False
            def on_press(key):
                if key == keyboard.Key.esc:
                    finished.set()
                    return False
            ml = mouse.Listener(on_click=on_click)
            kl = keyboard.Listener(on_press=on_press)
            ml.start()
            kl.start()
            finished.wait()
            ml.stop()
            kl.stop()
            self.root.after(0, lambda: self._finish_capture(result["point"]))
        threading.Thread(target=listen, daemon=True).start()

    def _finish_capture(self, point):
        self.capturing = False
        self.root.deiconify()
        self.root.lift()
        if point:
            self.points.append(point)
            self.refresh_tree()
            self.status_var.set(f"좌표 저장 완료: X={point[0]}, Y={point[1]}")
        else:
            self.status_var.set("좌표 선택 취소됨.")

    def delete_point(self):
        sel = self.tree.selection()
        if sel:
            self.points.pop(self.tree.index(sel[0]))
            self.refresh_tree()

    def move_point(self, direction):
        sel = self.tree.selection()
        if not sel:
            return
        old = self.tree.index(sel[0])
        new = old + direction
        if 0 <= new < len(self.points):
            self.points[old], self.points[new] = self.points[new], self.points[old]
            self.refresh_tree()
            self.tree.selection_set(self.tree.get_children()[new])

    def choose_popup_image(self):
        path = filedialog.askopenfilename(
            title="감지할 팝업 이미지 선택",
            filetypes=[("이미지 파일", "*.png *.jpg *.jpeg *.bmp")]
        )
        if path:
            self.popup_image_path = path
            self.popup_label_var.set("팝업 감지: 이미지 등록됨")
            self.status_var.set("팝업 이미지 등록 완료. 해당 이미지가 화면에 나타나면 정지합니다.")

    def popup_detected(self):
        if not self.popup_image_path:
            return False
        try:
            return pyautogui.locateOnScreen(self.popup_image_path, confidence=0.86) is not None
        except Exception:
            return False

    def start_macro(self):
        if self.running:
            return
        if not self.points:
            messagebox.showwarning("좌표 없음", "먼저 화면에서 좌표를 추가하세요.")
            return
        try:
            repeats = int(self.repeat_var.get())
            delay = float(self.delay_var.get())
            if repeats < 0 or delay < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("입력 오류", "반복 횟수는 0 이상의 정수, 간격은 0 이상의 숫자로 입력하세요.")
            return
        self.stop_event.clear()
        self.run_event.set()
        self.running = True
        self.paused = False
        self.start_btn.configure(state="disabled")
        self.pause_btn.configure(state="normal", text="Ⅱ 일시정지")
        self.stop_btn.configure(state="normal")
        threading.Thread(target=self.run_macro, args=(list(self.points), repeats, delay), daemon=True).start()

    def run_macro(self, points, repeats, delay):
        cycle = 0
        popup_stop = False
        try:
            while not self.stop_event.is_set() and (repeats == 0 or cycle < repeats):
                for x, y in points:
                    while not self.run_event.wait(0.1):
                        if self.stop_event.is_set():
                            break
                    if self.stop_event.is_set():
                        break
                    if self.popup_detected():
                        popup_stop = True
                        self.stop_event.set()
                        break
                    pyautogui.click(x, y)
                    elapsed = 0.0
                    while elapsed < delay and not self.stop_event.is_set():
                        if not self.run_event.wait(0.1):
                            continue
                        step = min(0.2, delay - elapsed)
                        time.sleep(step)
                        elapsed += step
                        if self.popup_detected():
                            popup_stop = True
                            self.stop_event.set()
                            break
                    if self.stop_event.is_set():
                        break
                if self.stop_event.is_set():
                    break
                cycle += 1
                self.root.after(0, lambda c=cycle: self.status_var.set(f"실행 중 | 완료 반복: {c}" + ("" if repeats == 0 else f" / {repeats}")))
        except pyautogui.FailSafeException:
            self.root.after(0, lambda: self.status_var.set("마우스를 화면 왼쪽 위 모서리로 이동해 긴급 정지했습니다."))
        except Exception as exc:
            self.root.after(0, lambda e=str(exc): messagebox.showerror("실행 오류", e))
        finally:
            self.root.after(0, lambda: self.finish_macro(popup_stop))

    def finish_macro(self, popup_stop=False):
        self.running = False
        self.paused = False
        self.start_btn.configure(state="normal")
        self.pause_btn.configure(state="disabled", text="Ⅱ 일시정지")
        self.stop_btn.configure(state="disabled")
        if popup_stop:
            self.status_var.set("팝업창 감지! 매크로를 자동 정지했습니다.")
        elif not self.status_var.get().startswith("마우스를"):
            self.status_var.set("매크로 정지됨.")

    def toggle_pause(self):
        if not self.running:
            return
        if self.paused:
            self.paused = False
            self.run_event.set()
            self.pause_btn.configure(text="Ⅱ 일시정지")
            self.status_var.set("매크로 재개")
        else:
            self.paused = True
            self.run_event.clear()
            self.pause_btn.configure(text="▶ 재개")
            self.status_var.set("일시정지됨")

    def stop_macro(self):
        self.stop_event.set()
        self.run_event.set()
        self.status_var.set("정지 요청됨...")

    def _on_key(self, key):
        if key == keyboard.Key.f12 and self.running:
            self.root.after(0, self.stop_macro)

    def _close(self):
        self.stop_event.set()
        self.run_event.set()
        try:
            self.hotkey_listener.stop()
        except Exception:
            pass
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = ClickMacroApp(root)
    root.mainloop()
