import tkinter as tk
from tkinter import ttk
import time
import threading
import platform
import os

class PomodoroTimer:
    DEFAULTS = {
        "work": 25 * 60,
        "short_break": 5 * 60,
        "long_break": 15 * 60,
        "sessions_before_long": 4,
    }

    def __init__(self, root):
        self.root = root
        self.root.title("Pomodoro Timer")
        self.root.geometry("380x420")
        self.root.resizable(False, False)
        self.root.configure(bg="#1e1e2e")

        self.running = False
        self.paused = False
        self.remaining = self.DEFAULTS["work"]
        self.mode = "work"
        self.completed_sessions = 0
        self.after_id = None
        self.always_on_top = tk.BooleanVar(value=False)

        self._build_ui()
        self._update_display()

    def _build_ui(self):
        # --- Mode label ---
        self.mode_label = tk.Label(
            self.root, text="WORK", font=("Segoe UI", 16, "bold"),
            fg="#f38ba8", bg="#1e1e2e"
        )
        self.mode_label.pack(pady=(30, 0))

        # --- Timer display ---
        self.timer_var = tk.StringVar(value="25:00")
        self.timer_label = tk.Label(
            self.root, textvariable=self.timer_var,
            font=("Segoe UI", 56, "bold"),
            fg="#cdd6f4", bg="#1e1e2e"
        )
        self.timer_label.pack(pady=(10, 10))

        # --- Progress bar ---
        style = ttk.Style()
        style.theme_use("default")
        style.configure(
            "red.Horizontal.TProgressbar",
            troughcolor="#313244", background="#f38ba8", bordercolor="#313244"
        )
        style.configure(
            "green.Horizontal.TProgressbar",
            troughcolor="#313244", background="#a6e3a1", bordercolor="#313244"
        )
        style.configure(
            "blue.Horizontal.TProgressbar",
            troughcolor="#313244", background="#89b4fa", bordercolor="#313244"
        )
        self.progress = ttk.Progressbar(
            self.root, style="red.Horizontal.TProgressbar",
            length=300, mode="determinate"
        )
        self.progress.pack(pady=(0, 10))

        # --- Session counter ---
        self.session_var = tk.StringVar(value="Pomodoros: 0 / 4")
        self.session_label = tk.Label(
            self.root, textvariable=self.session_var,
            font=("Segoe UI", 11), fg="#a6adc8", bg="#1e1e2e"
        )
        self.session_label.pack(pady=(0, 15))

        # --- Buttons ---
        btn_frame = tk.Frame(self.root, bg="#1e1e2e")
        btn_frame.pack(pady=5)

        self.start_btn = tk.Button(
            btn_frame, text="Start", command=self.start,
            font=("Segoe UI", 11), width=8,
            bg="#a6e3a1", fg="#1e1e2e", activebackground="#94d89d",
            relief="flat", cursor="hand2"
        )
        self.start_btn.pack(side="left", padx=4)

        self.pause_btn = tk.Button(
            btn_frame, text="Pause", command=self.pause, state="disabled",
            font=("Segoe UI", 11), width=8,
            bg="#f9e2af", fg="#1e1e2e", activebackground="#f0d68a",
            relief="flat", cursor="hand2"
        )
        self.pause_btn.pack(side="left", padx=4)

        self.skip_btn = tk.Button(
            btn_frame, text="Skip", command=self.skip,
            font=("Segoe UI", 11), width=8,
            bg="#89b4fa", fg="#1e1e2e", activebackground="#74a8f5",
            relief="flat", cursor="hand2"
        )
        self.skip_btn.pack(side="left", padx=4)

        # --- Reset button ---
        self.reset_btn = tk.Button(
            self.root, text="Reset", command=self.reset,
            font=("Segoe UI", 11), width=28,
            bg="#f38ba8", fg="#1e1e2e", activebackground="#eb7090",
            relief="flat", cursor="hand2"
        )
        self.reset_btn.pack(pady=5)

        # --- Always on top checkbox ---
        self.top_cb = tk.Checkbutton(
            self.root, text="Always on Top", variable=self.always_on_top,
            command=self._toggle_always_on_top,
            font=("Segoe UI", 10), fg="#a6adc8", bg="#1e1e2e",
            selectcolor="#313244", activebackground="#1e1e2e",
            activeforeground="#cdd6f4", cursor="hand2"
        )
        self.top_cb.pack(pady=(10, 0))

    def _sec_to_str(self, sec):
        m, s = divmod(sec, 60)
        return f"{m:02d}:{s:02d}"

    def _update_display(self):
        self.timer_var.set(self._sec_to_str(self.remaining))

        if self.mode == "work":
            total = self.DEFAULTS["work"]
            self.mode_label.config(text="WORK", fg="#f38ba8")
            self.progress.configure(style="red.Horizontal.TProgressbar")
        elif self.mode == "short_break":
            total = self.DEFAULTS["short_break"]
            self.mode_label.config(text="SHORT BREAK", fg="#a6e3a1")
            self.progress.configure(style="green.Horizontal.TProgressbar")
        else:
            total = self.DEFAULTS["long_break"]
            self.mode_label.config(text="LONG BREAK", fg="#89b4fa")
            self.progress.configure(style="blue.Horizontal.TProgressbar")

        elapsed = total - self.remaining
        self.progress["value"] = (elapsed / total) * 100
        self.session_var.set(
            f"Pomodoros: {self.completed_sessions} / {self.DEFAULTS['sessions_before_long']}"
        )

        mode_display = self.mode.replace("_", " ").title()
        self.root.title(f"{mode_display} - {self._sec_to_str(self.remaining)} — Pomodoro")

    def _tick(self):
        if not self.running:
            return
        if self.remaining > 0:
            self.remaining -= 1
            self._update_display()
            self.after_id = self.root.after(1000, self._tick)
        else:
            self.running = False
            self.after_id = None
            self._play_sound()
            self._advance_mode()

    def _advance_mode(self):
        if self.mode == "work":
            self.completed_sessions += 1
            if self.completed_sessions >= self.DEFAULTS["sessions_before_long"]:
                self.mode = "long_break"
                self.completed_sessions = 0
            else:
                self.mode = "short_break"
        elif self.mode in ("short_break", "long_break"):
            self.mode = "work"

        self.remaining = self.DEFAULTS[self.mode]
        self._update_display()
        self._set_button_state("stopped")

    def _play_sound(self):
        if platform.system() == "Windows":
            import winsound
            for _ in range(3):
                winsound.Beep(880, 200)
        else:
            os.system("printf '\a'")

    def start(self):
        if self.paused:
            self.paused = False
        self.running = True
        self._set_button_state("running")
        self._tick()

    def pause(self):
        self.running = False
        self.paused = True
        if self.after_id:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        self._set_button_state("paused")

    def skip(self):
        was_running = self.running
        self.running = False
        if self.after_id:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        self._advance_mode()
        if was_running:
            self.start()

    def reset(self):
        self.running = False
        self.paused = False
        if self.after_id:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        self.remaining = self.DEFAULTS[self.mode]
        self._update_display()
        self._set_button_state("stopped")

    def _set_button_state(self, state):
        if state == "running":
            self.start_btn.config(state="disabled")
            self.pause_btn.config(state="normal")
        elif state == "paused":
            self.start_btn.config(text="Resume", state="normal")
            self.pause_btn.config(state="disabled")
        else:  # stopped
            self.start_btn.config(text="Start", state="normal")
            self.pause_btn.config(state="disabled")

    def _toggle_always_on_top(self):
        self.root.attributes("-topmost", self.always_on_top.get())


if __name__ == "__main__":
    root = tk.Tk()
    app = PomodoroTimer(root)
    root.mainloop()
